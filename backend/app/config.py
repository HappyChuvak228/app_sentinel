from dataclasses import dataclass
import os
from pathlib import Path
import secrets

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def _secret_key() -> str:
    configured = os.getenv("APP_SECRET_KEY", "")
    if not configured or configured.startswith("change-this-"):
        return secrets.token_urlsafe(48)
    return configured


@dataclass(frozen=True)
class Settings:
    secret_key: str = _secret_key()
    admin_username: str = os.getenv("APP_ADMIN_USERNAME", "admin")
    admin_password: str = os.getenv("APP_ADMIN_PASSWORD", "admin123")
    second_admin_username: str = os.getenv("APP_SECOND_ADMIN_USERNAME", "admin2")
    second_admin_password: str = os.getenv("APP_SECOND_ADMIN_PASSWORD", "admin123")
    superadmin_username: str = os.getenv("APP_SUPERADMIN_USERNAME", "superadmin")
    superadmin_password: str = os.getenv("APP_SUPERADMIN_PASSWORD", "super123")
    database_path: str = os.getenv(
        "APP_DATABASE_PATH", str(Path(__file__).resolve().parents[1] / "appmonitor.db")
    )
    token_expire_minutes: int = int(os.getenv("APP_TOKEN_EXPIRE_MINUTES", "60"))
    check_timeout_seconds: float = float(os.getenv("APP_CHECK_TIMEOUT_SECONDS", "8"))
    scheduler_poll_seconds: int = int(os.getenv("APP_SCHEDULER_POLL_SECONDS", "5"))
    enable_scheduler: bool = os.getenv("APP_ENABLE_SCHEDULER", "true").lower() == "true"


settings = Settings()
