from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment / `.env`."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "KitchenHub"
    app_env: str = "development"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"

    # Default to a local path under the repo for tests/dev; production uses /Users/Shared.
    database_url: str = "sqlite:///./data/kitchenhub.db"
    cors_origins: str = "http://localhost:4200,http://127.0.0.1:4200"

    host: str = "0.0.0.0"
    port: int = 8000

    # Optional cloud LLM (disabled unless key is set). Local tools always work.
    ai_provider: str = "none"
    ai_api_key: str = ""
    ai_api_base: str = ""
    alexa_enabled: bool = False

    @property
    def cloud_ai_enabled(self) -> bool:
        return bool(self.ai_api_key.strip()) and self.ai_provider not in {"", "none"}

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def sqlite_path(self) -> Path | None:
        if not self.database_url.startswith("sqlite:///"):
            return None
        raw = self.database_url.removeprefix("sqlite:///")
        return Path(raw)


@lru_cache
def get_settings() -> Settings:
    return Settings()
