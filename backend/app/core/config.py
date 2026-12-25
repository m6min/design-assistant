"""Application settings loaded from environment / .env."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    app_env: str = "development"
    cors_origins: str = "http://localhost:8000,http://localhost:8080"
    database_url: str = "postgresql+psycopg://design:design@localhost:5432/design_assistant"

    llm_provider: str = "fake"
    llm_model: str = ""
    llm_api_key: str = ""

    embedding_model: str = ""
    retriever: str = "fake"  # fake | hybrid

    max_input_code_kb: int = 30
    self_ping_url: str = ""

    daily_request_limit: int = 100
    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
