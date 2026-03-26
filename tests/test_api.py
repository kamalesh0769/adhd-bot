"""
API Tests
=========
Unit and integration tests for the ADHD Awareness Chatbot API.
"""

import os
import sys
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app


client = TestClient(app)


class TestHealthEndpoint:
    """Tests for the health check endpoint."""

    def test_health_check_returns_healthy(self):
        response = client.get("/api/v1/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
        assert "timestamp" in data


class TestRootEndpoint:
    """Tests for the root endpoint."""

    def test_root_returns_api_info(self):
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "docs" in data


class TestAskEndpoint:
    """Tests for the /ask endpoint."""

    def test_ask_with_valid_question(self):
        with patch("main.get_ai_service") as mock_service:
            mock_ai = AsyncMock()
            mock_ai.generate_response = AsyncMock(
                return_value=(
                    "1. Explanation\n"
                    "Test response.\n\n"
                    "2. Action steps\n"
                    "- Strategy one\n"
                    "- Strategy two\n\n"
                    "3. Extra tip\n"
                    "Preview transitions.\n\n"
                    "4. Disclaimer\n"
                    "This is general classroom guidance, not a medical diagnosis or medication advice."
                )
            )
            mock_service.return_value = mock_ai

            response = client.post(
                "/api/v1/ask",
                json={"question": "My student keeps fidgeting during lectures."},
            )

            assert response.status_code == 200
            data = response.json()
            assert "answer" in data
            assert "timestamp" in data
            assert data["behavior_detected"] == "hyperactivity"

    def test_ask_with_empty_question(self):
        response = client.post("/api/v1/ask", json={"question": ""})
        assert response.status_code == 422

    def test_ask_with_short_question(self):
        response = client.post("/api/v1/ask", json={"question": "hi"})
        assert response.status_code == 422

    def test_ask_with_whitespace_question(self):
        response = client.post("/api/v1/ask", json={"question": "   "})
        assert response.status_code == 422

    def test_ask_with_long_question(self):
        long_question = "a" * 3000
        response = client.post("/api/v1/ask", json={"question": long_question})
        assert response.status_code == 422

    def test_ask_missing_question_field(self):
        response = client.post("/api/v1/ask", json={})
        assert response.status_code == 422


class TestBehaviorDetection:
    """Tests for behavior detection functionality."""

    def test_hyperactivity_detection(self):
        from app.utils.behavior_detector import BehaviorType, detect_behavior_type

        result = detect_behavior_type("My student is restless and keeps fidgeting.")
        assert result == BehaviorType.HYPERACTIVITY

    def test_inattention_detection(self):
        from app.utils.behavior_detector import BehaviorType, detect_behavior_type

        result = detect_behavior_type("The student seems distracted and daydreaming.")
        assert result == BehaviorType.INATTENTION

    def test_impulsivity_detection(self):
        from app.utils.behavior_detector import BehaviorType, detect_behavior_type

        result = detect_behavior_type("My student keeps interrupting and blurts out answers.")
        assert result == BehaviorType.IMPULSIVITY

    def test_unknown_detection(self):
        from app.utils.behavior_detector import BehaviorType, detect_behavior_type

        result = detect_behavior_type("How can I be a better professor?")
        assert result == BehaviorType.UNKNOWN

    def test_behavior_analysis_returns_keywords(self):
        from app.utils.behavior_detector import BehaviorType, analyze_behavior

        result = analyze_behavior("The student is distracted and daydreaming in class.")
        assert result.behavior_type == BehaviorType.INATTENTION
        assert "distracted" in result.matched_keywords
        assert result.is_medical is False


class TestMedicalSafety:
    """Tests for medical safety handling."""

    @pytest.mark.asyncio
    async def test_medical_question_is_redirected_without_model_call(self):
        from app.services.ai_service import AIService

        service = AIService()

        with patch("httpx.AsyncClient.post") as mock_post:
            response = await service.generate_response(
                "Does this mean the student has ADHD and should they take medication?"
            )

        assert "qualified healthcare professional" in response
        assert "not a medical diagnosis or medication advice" in response
        mock_post.assert_not_called()


class TestBehaviorSuggestions:
    """Tests for behavior suggestions."""

    def test_get_suggestions_returns_list(self):
        from app.utils.behavior_detector import BehaviorType, get_behavior_suggestions

        suggestions = get_behavior_suggestions(BehaviorType.HYPERACTIVITY)
        assert isinstance(suggestions, list)
        assert len(suggestions) > 0

    def test_all_behavior_types_have_suggestions(self):
        from app.utils.behavior_detector import BehaviorType, get_behavior_suggestions

        for behavior_type in BehaviorType:
            suggestions = get_behavior_suggestions(behavior_type)
            assert len(suggestions) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
