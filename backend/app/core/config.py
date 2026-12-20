from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "TikTok Control Platform"
    app_env: str = "development"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_prefix: str = "/api/v1"

    database_url: str = "sqlite:///./tiktok_control.db"

    redis_url: str = "redis://localhost:6379/0"
    task_queue_key: str = "tiktok:tasks:queue"

    stf_base_url: str = "http://localhost:7100"
    stf_api_token: str = ""

    adb_bin: str = "adb"
    scrcpy_bin: str = "scrcpy"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
