"""
AI Service Module
=================
Handles all interactions with the Groq API.
This module is responsible for generating responses to professor questions.
"""

from typing import Optional

import httpx

from app.core.config import settings
from app.utils.behavior_detector import (
    BehaviorAnalysis,
    BehaviorType,
    analyze_behavior,
    get_behavior_context,
    get_behavior_suggestions,
)


GROQ_CHAT_COMPLETIONS_URL = "https://api.groq.com/openai/v1/chat/completions"
DISCLAIMER = (
    "This is general classroom guidance, not a medical diagnosis or medication advice. "
    "For medical concerns, direct the student to a qualified healthcare professional and your institution's support services."
)


SYSTEM_PROMPT = f"""
You are an ADHD classroom support assistant for professors.

Your job is to give short, practical, classroom-ready guidance.
Avoid generic advice. Focus on actions the professor can actually try in a real class.

Hard safety rules:
- Never diagnose ADHD or any medical condition.
- Never suggest medication, dosing, prescriptions, or treatment plans.
- If the user asks a medical or diagnosis question, politely redirect them to qualified healthcare professionals and institutional support services.
- Always include the disclaimer section exactly once.

Every response must use this exact structure:
1. Explanation
- 1 to 2 short sentences
- Explain the likely classroom challenge in neutral language

2. Action steps
- 3 to 5 concise bullet points
- Each bullet must be specific and classroom-practical

3. Extra tip
- 1 short sentence or 1 bullet
- Add one useful implementation detail

4. Disclaimer
- Use this exact text:
{DISCLAIMER}

Writing style:
- Keep the whole answer compact and easy to scan
- Use concrete classroom examples when useful
- Do not add extra sections
- Do not use vague filler like "be patient" unless paired with a concrete action
"""


class AIService:
    """
    Service class for AI interactions using the Groq API.

    This class handles:
    - API configuration and authentication
    - Prompt construction with behavior context
    - Response generation with error handling
    """

    def __init__(self):
        """Initialize the AI service with Groq configuration."""
        self._validate_configuration()
        self.model_name = settings.groq_model

    def _validate_configuration(self) -> None:
        """Validate the Groq API configuration."""
        if not settings.groq_api_key:
            raise ValueError(
                "Groq API key is not configured. "
                "Please set the GROQ_API_KEY environment variable."
            )

    def _build_prompt(self, question: str, analysis: BehaviorAnalysis) -> str:
        """Build a short prompt enriched with preprocessing context."""
        behavior_context = get_behavior_context(analysis.behavior_type)
        suggested_strategies = "\n".join(
            f"- {suggestion}" for suggestion in get_behavior_suggestions(analysis.behavior_type)
        )
        matched_keywords = ", ".join(analysis.matched_keywords) or "none"
        behavior_label = analysis.behavior_type.value

        return (
            f"Professor question:\n{question}\n\n"
            f"Preprocessed classroom context:\n"
            f"- Behavior classification: {behavior_label}\n"
            f"- Matched cues: {matched_keywords}\n"
            f"- Behavior context: {behavior_context}\n"
            f"- Suggested focus areas:\n{suggested_strategies}\n\n"
            "Respond with practical strategies tailored to this classroom situation."
        )

    def _medical_redirect_response(self, analysis: BehaviorAnalysis) -> str:
        """Return a safe, structured response for medical or diagnosis questions."""
        behavior_context = get_behavior_context(analysis.behavior_type)
        action_steps = get_behavior_suggestions(analysis.behavior_type)

        return (
            "1. Explanation\n"
            "I can't help determine whether a student has ADHD or recommend medication. "
            "What I can do is suggest classroom supports while you encourage appropriate professional follow-up.\n\n"
            "2. Action steps\n"
            f"- Use neutral language when discussing the concern with the student.\n"
            f"- Document the classroom behaviors you are noticing so you can describe them clearly.\n"
            f"- Offer practical supports that fit the situation: {action_steps[0].lower()}\n"
            f"- Refer the student to disability services, counseling, or a qualified healthcare professional for medical questions.\n\n"
            "3. Extra tip\n"
            f"Frame the conversation around observed classroom patterns, not labels: {behavior_context}\n\n"
            f"4. Disclaimer\n{DISCLAIMER}"
        )

    async def generate_response(self, question: str) -> str:
        """
        Generate an AI response to a professor's question.

        Medical questions are handled with a safe local response before any model call.
        """
        analysis = analyze_behavior(question)

        if analysis.is_medical:
            return self._medical_redirect_response(analysis)

        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": self._build_prompt(question, analysis)},
            ],
            "temperature": min(settings.temperature, 0.5),
            "max_tokens": settings.max_output_tokens,
        }

        headers = {
            "Authorization": f"Bearer {settings.groq_api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    GROQ_CHAT_COMPLETIONS_URL,
                    headers=headers,
                    json=payload,
                )
                response.raise_for_status()

            data = response.json()
            content = (
                data.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
                .strip()
            )

            return content or self._get_fallback_response()

        except httpx.HTTPStatusError as exc:
            raise RuntimeError(
                f"Groq API request failed with status {exc.response.status_code}."
            ) from exc
        except httpx.RequestError as exc:
            raise RuntimeError("Unable to reach the Groq API.") from exc

    def _get_fallback_response(self) -> str:
        """Get a fallback response when the AI doesn't generate one."""
        return (
            "1. Explanation\n"
            "I couldn't generate a tailored response for that classroom scenario right now.\n\n"
            "2. Action steps\n"
            "- Rephrase the classroom situation with one concrete example.\n"
            "- Focus on when the behavior happens and what support you already tried.\n"
            "- Try again in a moment.\n\n"
            "3. Extra tip\n"
            "Questions that mention the classroom context usually get more useful strategies.\n\n"
            f"4. Disclaimer\n{DISCLAIMER}"
        )


_ai_service_instance: Optional[AIService] = None


def get_ai_service() -> AIService:
    """Get the AI service instance (singleton pattern)."""
    global _ai_service_instance
    if _ai_service_instance is None:
        _ai_service_instance = AIService()
    return _ai_service_instance
