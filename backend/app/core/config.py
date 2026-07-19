"""
Application configuration.

All environment variables are loaded here using pydantic-settings.
This is the ONLY place in the codebase that reads from the environment.
All other modules receive settings through FastAPI dependency injection.

Usage:
    from app.core.config import get_settings

    settings = get_settings()
    print(settings.app_name)
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    pydantic-settings will:
    - Read values from a .env file automatically (if present).
    - Validate types and raise a clear error on startup if required vars are missing.
    - Override .env values with actual environment variables (useful in Docker/CI).
    """

    # --- Application ---
    app_name: str = "DevMate AI"
    app_version: str = "0.1.0"
    debug: bool = False

    # --- API ---
    # Allowed CORS origins. Use "*" for local development only.
    # Example for production: "https://devmate.example.com"
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    # --- Gemini AI (Sprint 2) ---
    gemini_api_key: str = ""

    # --- MongoDB (Sprint 3) ---
    mongodb_uri: str = ""
    database_name: str = "devmate-ai"

    model_config = SettingsConfigDict(
        env_file=".env",          # Load from .env file in the working directory
        env_file_encoding="utf-8",
        case_sensitive=False,     # GEMINI_API_KEY and gemini_api_key are equivalent
        extra="ignore",           # Ignore unknown env vars rather than raising an error
    )


@lru_cache
def get_settings() -> Settings:
    """
    Return a cached Settings instance.

    lru_cache ensures the .env file is read only once per process lifetime.
    In tests, call get_settings.cache_clear() to reset between test cases.
    """
    return Settings()
