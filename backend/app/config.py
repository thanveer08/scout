"""
Application configuration using Pydantic Settings.
Reads from environment variables and .env file.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache
import os


# Absolute default SQLite path resolving to backend/ai_scout.db regardless of process cwd
DEFAULT_DB_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "ai_scout.db")).replace("\\", "/")


class Settings(BaseSettings):
    """Central configuration for the AI Scout application."""

    # --- Application ---
    app_name: str = "AI Scout"
    app_version: str = "1.0.0"
    debug: bool = False

    # --- Database ---
    database_url: str = f"sqlite:///{DEFAULT_DB_FILE}"

    # --- Authentication ---
    secret_key: str = "dev-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440  # 24 hours

    # --- Gemini API ---
    gemini_api_key: str = ""

    # --- CORS ---
    cors_origins: str = "http://localhost:3000,http://localhost:8080,http://127.0.0.1:5500"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance — avoids re-reading .env on every request."""
    return Settings()
