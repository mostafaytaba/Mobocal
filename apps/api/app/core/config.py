from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Mobocal API"
    environment: str = "dev"
    api_v1_prefix: str = "/api/v1"

    database_url: str = "postgresql+asyncpg://mobocal:mobocal@postgres:5432/mobocal"
    redis_url: str = "redis://redis:6379/0"
    cache_ttl_seconds: int = 300

    jwt_secret: str = "insecure-dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 720

    admin_email: str = "admin@mobocal.local"
    admin_password: str = "admin12345"

    cors_origins: str = "*"

    compare_max_items: int = 4
    score_weights: dict[str, float] = {"performance": 0.4, "camera": 0.3, "battery": 0.3}

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
