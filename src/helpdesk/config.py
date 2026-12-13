from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import PostgresDsn, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: PostgresDsn
    db_echo: bool = False
    jwt_secret: SecretStr
    jwt_ttl_minutes: int = 30
    environment: Literal["dev", "test", "prod"] = "dev"

    app_name: str = "Helpdesk"

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env", extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
