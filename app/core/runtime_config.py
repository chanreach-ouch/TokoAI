"""Reject test controls outside an explicitly selected test runtime."""

import os
import base64
import json
import ipaddress
import re
from urllib.parse import unquote, urlsplit

from sqlalchemy.engine import make_url


def validate_test_controls(app_env, environment=None):
    environment = os.environ if environment is None else environment
    test_prefixes = ("TOKOAI_TEST_", "TOKOAI_CRASH_")
    test_flags = {
        "TOKOAI_CI_NETWORK",
        "TOKOAI_SYNTHETIC_ONLY",
        "TOKOAI_SIMULATOR_ENABLED",
        "TOKOAI_KEEP_TEST_SCHEMAS",
        "TOKOAI_RUNTIME_FIXTURE",
    }
    active = any(
        value not in {"", "0", "false", "False"}
        and (name in test_flags or name.startswith(test_prefixes))
        for name, value in environment.items()
    )
    if app_env != "test" and active:
        raise RuntimeError("Test-only runtime controls require APP_ENV=test")


def production_errors(config, environment=None):
    """Return field codes only. Never include submitted values or credentials."""
    if config.APP_ENV not in {"staging", "production"}:
        return []
    environment = os.environ if environment is None else environment
    errors = []

    def secret(value):
        return value.get_secret_value() if value else ""

    def strong(value):
        return (
            len(value.encode()) >= 32
            and value.isascii()
            and len(set(value)) >= 8
            and not re.search(
                r"change.?me|example|placeholder|synthetic|fixture", value, re.I
            )
        )

    jwt = secret(config.JWT_SECRET_KEY)
    metrics = secret(config.OPS_METRICS_TOKEN)
    if not strong(jwt):
        errors.append("JWT_SECRET_KEY")
    if not strong(metrics) or metrics == jwt:
        errors.append("OPS_METRICS_TOKEN")
    if not config.GEMINI_API_KEY.strip() or config.GEMINI_API_KEY in {jwt, metrics}:
        errors.append("GEMINI_API_KEY")
    try:
        raw = secret(config.MESSAGING_CREDENTIAL_KEYS)
        if len(raw) > 8192:
            raise ValueError()
        ring = json.loads(raw)
        if not isinstance(ring, dict) or not 1 <= len(ring) <= 10:
            raise ValueError()
        decoded = []
        for name, value in ring.items():
            if not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", name) or not isinstance(
                value, str
            ):
                raise ValueError()
            key = base64.b64decode(value, altchars=b"-_", validate=True)
            if (
                len(key) != 32
                or len(set(key)) < 8
                or key in {jwt.encode(), metrics.encode()}
            ):
                raise ValueError()
            decoded.append(key)
        if config.MESSAGING_ACTIVE_KEY not in ring or len(set(decoded)) != len(decoded):
            raise ValueError()
    except (ValueError, TypeError, KeyError):
        errors.append("MESSAGING_CREDENTIAL_KEYS")
    try:
        origin = urlsplit(config.FRONTEND_URL)
        if (
            origin.scheme != "https"
            or not origin.hostname
            or origin.username
            or origin.password
            or origin.query
            or origin.fragment
            or origin.path not in {"", "/"}
            or "*" in origin.netloc
            or not config.SESSION_COOKIE_SECURE
        ):
            raise ValueError()
        origin.port
    except ValueError:
        errors.append("FRONTEND_URL/SESSION_COOKIE_SECURE")
    hosts = config.API_ALLOWED_HOSTS
    if not hosts or any(
        not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]{0,252}", h) or ".." in h
        for h in hosts
    ):
        errors.append("API_ALLOWED_HOSTS")
    try:
        db = make_url(config.DATABASE_URL)
        if (
            db.drivername != "postgresql+asyncpg"
            or not db.host
            or not db.database
            or not db.username
            or not db.password
            or db.query != {"ssl": "verify-full"}
        ):
            raise ValueError()
    except Exception:
        errors.append("DATABASE_URL_TLS")
    try:
        redis = urlsplit(config.REDIS_URL)
        if (
            redis.scheme != "rediss"
            or not redis.hostname
            or not redis.username
            or unquote(redis.username) == "default"
            or not redis.password
            or redis.query
            or redis.fragment
            or not re.fullmatch(r"/\d+", redis.path)
        ):
            raise ValueError()
        redis.port
    except ValueError:
        errors.append("REDIS_URL_TLS_ACL")
    if not config.UPLOAD_ROOT.is_absolute():
        errors.append("UPLOAD_ROOT")
    if not config.READINESS_REQUIRE_WORKER:
        errors.append("READINESS_REQUIRE_WORKER")
    proxy = environment.get("FORWARDED_ALLOW_IPS", "")
    try:
        if not proxy:
            raise ValueError()
        for value in proxy.split(","):
            ipaddress.ip_address(value.strip())
    except ValueError:
        errors.append("FORWARDED_ALLOW_IPS")
    if environment.get("DEBUG", "").lower() not in {"", "0", "false"}:
        errors.append("DEBUG")
    return errors


def validate_runtime(config, environment=None):
    validate_test_controls(config.APP_ENV, environment)
    errors = production_errors(config, environment)
    if errors:
        raise RuntimeError("Unsafe deployment configuration: " + ", ".join(errors))
