"""
Behavior Detection Module
=========================
Detects potential ADHD-related behaviors in text and categorizes them.
This helps provide more targeted responses based on the behavior type.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Set
import re


class BehaviorType(str, Enum):
    """Enum representing different ADHD behavior categories."""

    HYPERACTIVITY = "hyperactivity"
    INATTENTION = "inattention"
    IMPULSIVITY = "impulsivity"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class BehaviorAnalysis:
    """Simple container for prompt preprocessing results."""

    behavior_type: BehaviorType
    matched_keywords: List[str]
    is_medical: bool


BEHAVIOR_KEYWORDS: Dict[BehaviorType, Set[str]] = {
    BehaviorType.HYPERACTIVITY: {
        "restless",
        "fidgety",
        "fidgeting",
        "can't sit still",
        "constantly moving",
        "tapping",
        "wiggling",
        "out of seat",
        "leaves seat",
    },
    BehaviorType.INATTENTION: {
        "distracted",
        "daydreaming",
        "zoning out",
        "loses focus",
        "can't focus",
        "trouble focusing",
        "not paying attention",
        "forgetful",
        "misses instructions",
    },
    BehaviorType.IMPULSIVITY: {
        "interrupting",
        "interrupts",
        "blurting out",
        "blurts out",
        "calling out",
        "answers before question finished",
        "can't wait",
        "acts without thinking",
        "speaking out of turn",
    },
}


MEDICAL_KEYWORDS = {
    "diagnose",
    "diagnosis",
    "does this mean they have adhd",
    "medication",
    "medicine",
    "adderall",
    "ritalin",
    "vyvanse",
    "prescribe",
    "dosage",
    "dose",
    "treatment",
    "cure",
    "therapist",
    "psychiatrist",
    "should they take",
}


def _find_matches(text: str, keywords: Set[str]) -> List[str]:
    """Return the matched keywords in the order they appear in the set scan."""
    text_lower = text.lower()
    matches: List[str] = []

    for keyword in keywords:
        pattern = r"\b" + re.escape(keyword) + r"\b"
        if re.search(pattern, text_lower):
            matches.append(keyword)

    return matches


def is_medical_question(text: str) -> bool:
    """Detect diagnosis, medication, or treatment questions."""
    return bool(_find_matches(text, MEDICAL_KEYWORDS))


def analyze_behavior(text: str) -> BehaviorAnalysis:
    """
    Preprocess user input into simple prompt-ready context.

    This keeps the implementation modular while making it easy for the
    AI service to inject classroom-relevant behavior context.
    """
    match_map: Dict[BehaviorType, List[str]] = {}

    for behavior_type, keywords in BEHAVIOR_KEYWORDS.items():
        matches = _find_matches(text, keywords)
        if matches:
            match_map[behavior_type] = matches

    if match_map:
        behavior_type = max(match_map, key=lambda item: len(match_map[item]))
        matched_keywords = match_map[behavior_type]
    else:
        behavior_type = BehaviorType.UNKNOWN
        matched_keywords = []

    return BehaviorAnalysis(
        behavior_type=behavior_type,
        matched_keywords=matched_keywords,
        is_medical=is_medical_question(text),
    )


def detect_behavior_type(text: str) -> BehaviorType:
    """Backward-compatible helper for callers that only need the type."""
    return analyze_behavior(text).behavior_type


def get_behavior_context(behavior_type: BehaviorType) -> str:
    """Get additional classroom context for the detected behavior type."""
    contexts = {
        BehaviorType.HYPERACTIVITY: (
            "The student may need movement, shorter task segments, or a way "
            "to stay physically engaged without disrupting the room."
        ),
        BehaviorType.INATTENTION: (
            "The student may struggle to sustain focus, follow long verbal "
            "instructions, or keep track of multistep academic tasks."
        ),
        BehaviorType.IMPULSIVITY: (
            "The student may respond quickly before pausing, interrupt peers, "
            "or have trouble waiting for turns during discussions."
        ),
        BehaviorType.UNKNOWN: (
            "Keep the guidance broad, classroom-focused, and practical."
        ),
    }

    return contexts.get(behavior_type, contexts[BehaviorType.UNKNOWN])


def get_behavior_suggestions(behavior_type: BehaviorType) -> List[str]:
    """Get quick classroom-ready suggestions for the detected behavior type."""
    suggestions = {
        BehaviorType.HYPERACTIVITY: [
            "Build in short movement breaks during longer class sessions.",
            "Offer note-taking, whiteboard work, or other active participation roles.",
            "Use shorter instruction chunks before independent work.",
            "Allow discreet movement tools when appropriate.",
        ],
        BehaviorType.INATTENTION: [
            "Give written directions in addition to verbal instructions.",
            "Break larger tasks into smaller checkpoints.",
            "Highlight the most important next step clearly.",
            "Check for understanding before moving on.",
        ],
        BehaviorType.IMPULSIVITY: [
            "Set clear participation rules and rehearse them consistently.",
            "Use think time before calling for responses.",
            "Redirect interruptions briefly and calmly.",
            "Offer structured turn-taking during discussion.",
        ],
        BehaviorType.UNKNOWN: [
            "Keep routines consistent and expectations clear.",
            "Use short instructions and visible task steps.",
            "Offer multiple ways to participate and ask for help.",
            "Coordinate with campus support services when needed.",
        ],
    }

    return suggestions.get(behavior_type, suggestions[BehaviorType.UNKNOWN])
