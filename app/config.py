from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from typing import Literal
import os

class Settings(BaseSettings):
    APP_ENV: Literal["development", "test", "staging", "production"] = "development"
    FRONTEND_URL: str = "http://localhost:3000"
    SESSION_COOKIE_SECURE: bool = False
    OPS_METRICS_TOKEN: SecretStr | None = None
    READINESS_REQUIRE_WORKER: bool = True
    # Authentication fails closed when no secure signing key is configured.
    JWT_SECRET_KEY: SecretStr | None = None
    UPLOAD_ROOT: Path = Path("var/media")
    MEDIA_ALLOWED_HOSTS: list[str] = []
    DATABASE_URL: str
    REDIS_URL: str = "redis://localhost:6379/0"
    GEMINI_API_KEY: str = "mock_gemini_api_key"
    TIKTOK_APP_SECRET: str = ""
    TIKTOK_ACCESS_TOKEN: str = ""
    BAKONG_MERCHANT_ID: str = ""
    BAKONG_ACCOUNT_NAME: str = "TOKOAI STORE"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore", hide_input_in_errors=True,
        secrets_dir=os.getenv("TOKOAI_SECRETS_DIR") or None)

settings = Settings()
