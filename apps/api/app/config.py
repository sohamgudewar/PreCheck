from functools import lru_cache

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "PreCheck API"
    app_version: str = "0.1.0"
    environment: str = "development"
    database_url: str = "sqlite:///./precheck.db"
    allowed_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @model_validator(mode="after")
    def validate_production_origins(self) -> "Settings":
        if self.environment.lower() == "production":
            origins = self.cors_origins
            if not origins or "*" in origins or any("localhost" in origin or "127.0.0.1" in origin for origin in origins):
                raise ValueError("Production requires explicit non-local ALLOWED_ORIGINS")
        return self

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
