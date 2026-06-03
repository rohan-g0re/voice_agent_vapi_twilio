from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DB_PATH = PROJECT_ROOT / "ramgrows_voice.db"


@dataclass(frozen=True)
class Settings:
    database_path: str
    deepseek_api_key: str | None
    deepseek_base_url: str
    deepseek_model: str
    deepseek_fallback_model: str
    deepseek_timeout_seconds: float
    business_phone: str | None
    staff_alert_phone: str | None
    twilio_account_sid: str | None
    twilio_auth_token: str | None
    twilio_from_phone: str | None
    frontend_origin: str

    @property
    def twilio_configured(self) -> bool:
        return all(
            [
                self.staff_alert_phone,
                self.twilio_account_sid,
                self.twilio_auth_token,
                self.twilio_from_phone,
            ]
        )


def load_settings() -> Settings:
    return Settings(
        database_path=os.getenv("DATABASE_PATH", str(DEFAULT_DB_PATH)),
        deepseek_api_key=os.getenv("DEEPSEEK_API_KEY"),
        deepseek_base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        deepseek_model=os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash"),
        deepseek_fallback_model=os.getenv("DEEPSEEK_FALLBACK_MODEL", "deepseek-v4-pro"),
        deepseek_timeout_seconds=float(os.getenv("DEEPSEEK_TIMEOUT_SECONDS", "45")),
        business_phone=os.getenv("BUSINESS_PHONE"),
        staff_alert_phone=os.getenv("STAFF_ALERT_PHONE"),
        twilio_account_sid=os.getenv("TWILIO_ACCOUNT_SID"),
        twilio_auth_token=os.getenv("TWILIO_AUTH_TOKEN"),
        twilio_from_phone=os.getenv("TWILIO_FROM_PHONE"),
        frontend_origin=os.getenv("FRONTEND_ORIGIN", "http://localhost:3000"),
    )
