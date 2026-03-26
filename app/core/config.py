"""
Configuration Module
====================
Handles all application settings using environment variables.
This keeps sensitive data (like API keys) separate from the code.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Using Pydantic's BaseSettings allows automatic loading from:
    - Environment variables
    - .env files
    - Default values
    """
    
    # Groq API Configuration
    # API key is optional at startup - validated when AI service is initialized
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    
    # Application Settings
    app_name: str = "ADHD Awareness Chatbot"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # API Settings
    api_prefix: str = "/api/v1"
    max_question_length: int = 2000  # Maximum characters in a question
    
    # AI Response Settings
    max_output_tokens: int = 1024
    temperature: float = 0.7  # Balance between creativity and consistency
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": False,
    }


@lru_cache()
def get_settings() -> Settings:
    """
    Get application settings (cached).
    
    Using lru_cache ensures settings are only loaded once,
    improving performance for subsequent calls.
    
    Returns:
        Settings: Application settings instance
    """
    return Settings()


# Convenience export
settings = get_settings()
