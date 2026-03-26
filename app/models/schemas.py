"""
Pydantic Models Module
======================
Defines request and response schemas for the API.
These models provide automatic validation, serialization, and documentation.
"""

from datetime import UTC, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AskRequest(BaseModel):
    """Request model for the /ask endpoint."""

    question: str = Field(
        ...,
        description="The professor's question about student behavior or ADHD-related concerns",
        examples=[
            "My student keeps fidgeting during lectures. How can I help?",
            "A student in my class frequently interrupts during discussions. What strategies work?",
        ],
        min_length=10,
        max_length=2000,
    )

    @field_validator("question")
    @classmethod
    def question_must_not_be_empty(cls, value: str) -> str:
        """Ensure the question is not just whitespace."""
        if not value or not value.strip():
            raise ValueError("Question cannot be empty or just whitespace")
        return value.strip()


class AskResponse(BaseModel):
    """Response model for the /ask endpoint."""

    answer: str = Field(
        ...,
        description="The AI-generated response with guidance for the professor",
        examples=[
            "1. Explanation\nThe student may be struggling to sustain attention during lecture."
        ],
    )
    behavior_detected: Optional[str] = Field(
        default=None,
        description="The type of behavior detected in the question (if any)",
        examples=["hyperactivity", "inattention", "impulsivity"],
    )
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        description="When the response was generated",
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "answer": (
                    "1. Explanation\n"
                    "The student may be having trouble staying physically regulated during long lectures.\n\n"
                    "2. Action steps\n"
                    "- Build in brief movement opportunities.\n"
                    "- Give a note-taking or participation role.\n"
                    "- Break lectures into shorter segments.\n\n"
                    "3. Extra tip\n"
                    "Preview when students will be expected to sit and when they can move.\n\n"
                    "4. Disclaimer\n"
                    "This is general classroom guidance, not a medical diagnosis or medication advice. "
                    "For medical concerns, direct the student to a qualified healthcare professional and your institution's support services."
                ),
                "behavior_detected": "hyperactivity",
                "timestamp": "2024-01-15T10:30:00Z",
            }
        }
    )


class ErrorResponse(BaseModel):
    """Standard error response model."""

    error: str = Field(
        ...,
        description="A human-readable error message",
    )
    detail: Optional[str] = Field(
        default=None,
        description="Additional details about the error",
    )
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        description="When the error occurred",
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "error": "Invalid request",
                "detail": "Question must be between 10 and 2000 characters",
                "timestamp": "2024-01-15T10:30:00Z",
            }
        }
    )


class HealthResponse(BaseModel):
    """Response model for the health check endpoint."""

    status: str = Field(
        default="healthy",
        description="The health status of the API",
    )
    version: str = Field(
        ...,
        description="The current version of the API",
    )
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        description="When the health check was performed",
    )
