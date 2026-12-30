from datetime import timedelta, timezone
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

SERVICE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = SERVICE_DIR / "data"
PROFILE_DIR = DATA_DIR / "profiles"
DB_PATH = SERVICE_DIR / "idol.db"
TOKEN_TTL_SECONDS = 60 * 60
PHOTO_DIR = SERVICE_DIR / "photos"
PHOTO_TIMEOUT = 180
KST = timezone(timedelta(hours=9))


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=next((p / ".env" for p in SERVICE_DIR.parents if (p / ".env").is_file()), None),
        env_file_encoding="utf-8", extra="ignore", env_ignore_empty=True,
    )
    upstage_api_key: SecretStr | None = None
