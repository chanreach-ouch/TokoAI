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
    MESSAGING_CREDENTIAL_KEYS: SecretStr | None = None
    MESSAGING_ACTIVE_KEY: str = ""
    META_WEBHOOK_APP_SECRET: SecretStr | None = None
    META_WEBHOOK_VERIFY_TOKEN: SecretStr | None = None
    READINESS_REQUIRE_WORKER: bool = True
    API_ALLOWED_HOSTS: list[str] = []
    DATABASE_TLS_CA_FILE: Path | None = None
    REDIS_TLS_CA_FILE: Path | None = None
    # Authentication fails closed when no secure signing key is configured.
    JWT_SECRET_KEY: SecretStr | None = None
    UPLOAD_ROOT: Path = Path("var/media")
    MEDIA_ALLOWED_HOSTS: list[str] = []
    DATABASE_URL: str
    REDIS_URL: str = "redis://localhost:6379/0"
    GEMINI_API_KEY: str = ""
    TIKTOK_APP_SECRET: str = ""
    TIKTOK_ACCESS_TOKEN: str = ""
    BAKONG_MERCHANT_ID: str = ""
    BAKONG_ACCOUNT_NAME: str = "TOKOAI STORE"

    # Pluggable Email Delivery (disabled by default locally; no fabricated sends)
    EMAIL_PROVIDER: Literal["disabled", "resend", "smtp"] = "disabled"
    EMAIL_FROM: str = "no-reply@tokoai.kh"
    RESEND_API_KEY: SecretStr | None = None
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: SecretStr | None = None
    SMTP_USE_TLS: bool = True

    # SaaS Subscription Billing (Bakong KHQR invoice + optional Stripe Checkout)
    TOKOAI_BILLING_BAKONG_ID: str = ""
    TOKOAI_BILLING_ACCOUNT_NAME: str = "TOKOAI CAMBODIA"
    STRIPE_SECRET_KEY: SecretStr | None = None
    STRIPE_WEBHOOK_SECRET: SecretStr | None = None
    STRIPE_PRICE_STARTER: str = ""
    STRIPE_PRICE_PRO: str = ""
    STRIPE_PRICE_ENTERPRISE: str = ""

    model_config = SettingsConfigDict(env_file=None if os.getenv("APP_ENV") in {"production", "staging"} or os.getenv("TOKOAI_NO_DOTENV") == "1" else ".env", extra="ignore", hide_input_in_errors=True,
        secrets_dir=os.getenv("TOKOAI_SECRETS_DIR") or None)

settings = Settings()
