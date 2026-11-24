"""Bot konfiguratsiyasi - environment-dan o'qiladi."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # ---------- Bot ----------
    bot_token: str = Field(..., alias="BOT_TOKEN")
    bot_username: str = Field("", alias="BOT_USERNAME")

    use_local_api: bool = Field(False, alias="USE_LOCAL_API")
    local_api_url: str = Field("http://127.0.0.1:8081", alias="LOCAL_API_URL")
    local_api_files_dir: str = Field("/var/lib/telegram-bot-api", alias="LOCAL_API_FILES_DIR")

    admin_ids_raw: str = Field("", alias="ADMIN_IDS")

    # ---------- SaverAPI ----------
    saverapi_base_url: str = Field("https://saverapi.net", alias="SAVERAPI_BASE_URL")
    saverapi_key: str = Field(..., alias="SAVERAPI_KEY")
    # YouTube: faylni qayta yuklamasdan, tayyor Telegram file_id orqali yuborish.
    # BOT_USERNAME to'ldirilgan bo'lishi shart.
    youtube_file_id: bool = Field(True, alias="YOUTUBE_FILE_ID")
    youtube_file_id_wait: int = Field(120, alias="YOUTUBE_FILE_ID_WAIT")

    # ---------- Postgres ----------
    postgres_host: str = Field("localhost", alias="POSTGRES_HOST")
    postgres_port: int = Field(5432, alias="POSTGRES_PORT")
    postgres_user: str = Field("botuser", alias="POSTGRES_USER")
    postgres_password: str = Field("botpassword", alias="POSTGRES_PASSWORD")
    postgres_db: str = Field("saverbot", alias="POSTGRES_DB")

    # ---------- Redis ----------
    redis_host: str = Field("localhost", alias="REDIS_HOST")
    redis_port: int = Field(6379, alias="REDIS_PORT")
    redis_db: int = Field(0, alias="REDIS_DB")
    redis_password: str = Field("", alias="REDIS_PASSWORD")

    # ---------- Misc ----------
    default_language: str = Field("uz", alias="DEFAULT_LANGUAGE")
    download_dir: str = Field("./downloads", alias="DOWNLOAD_DIR")
    log_level: str = Field("INFO", alias="LOG_LEVEL")
    timezone: str = Field("Asia/Tashkent", alias="TIMEZONE")
    max_upload_size: int = Field(52_428_800, alias="MAX_UPLOAD_SIZE")

    @property
    def admin_ids(self) -> List[int]:
        if not self.admin_ids_raw:
            return []
        return [int(x.strip()) for x in self.admin_ids_raw.split(",") if x.strip().isdigit()]

    @property
    def postgres_dsn(self) -> str:
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def postgres_dsn_sync(self) -> str:
        return (
            f"postgresql+psycopg2://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def redis_url(self) -> str:
        auth = f":{self.redis_password}@" if self.redis_password else ""
        return f"redis://{auth}{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @property
    def download_path(self) -> Path:
        p = Path(self.download_dir)
        if not p.is_absolute():
            p = BASE_DIR / p
        p.mkdir(parents=True, exist_ok=True)
        return p

    @field_validator("default_language")
    @classmethod
    def _check_lang(cls, v: str) -> str:
        if v not in ("uz", "ru", "en"):
            raise ValueError("default_language must be one of uz/ru/en")
        return v


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]


settings = get_settings()
