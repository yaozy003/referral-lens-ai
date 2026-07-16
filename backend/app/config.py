from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ReferralLens"
    api_prefix: str = "/api/v1"
    database_url: str = "sqlite:///./clinical_referrals.db"
    storage_dir: Path = Field(default=Path("./storage"))
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    ai_provider: str = "local"
    azure_foundry_endpoint: str | None = None
    azure_foundry_api_key: str | None = None
    azure_foundry_model: str | None = None
    bedrock_model_id: str | None = None
    aws_region: str = "ap-southeast-2"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    return settings
