"""Host-only browser sessions; Bearer API clients keep their existing contract."""

import hashlib
import hmac
from datetime import datetime, timezone
from urllib.parse import urlsplit

from fastapi import HTTPException

from app.config import settings

COOKIE = "tokoai_session"
COOKIE_PATH = "/"
SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}


def cookie_name():
    return "__Host-" + COOKIE if settings.SESSION_COOKIE_SECURE else COOKIE


def validate_session_config():
    origin = urlsplit(settings.FRONTEND_URL)
    if (
        origin.scheme not in {"http", "https"}
        or not origin.netloc
        or origin.username
        or origin.password
        or origin.query
        or origin.fragment
        or origin.path not in {"", "/"}
    ):
        raise RuntimeError("FRONTEND_URL must be one explicit trusted origin")
    if settings.APP_ENV in {"production", "staging"} and (
        not settings.SESSION_COOKIE_SECURE or origin.scheme != "https"
    ):
        raise RuntimeError(
            "Production browser sessions require HTTPS and Secure cookies"
        )


def require_origin(request):
    if request.headers.get("origin") != settings.FRONTEND_URL.rstrip("/"):
        raise HTTPException(403, "Trusted browser origin is required")
    if request.headers.get("sec-fetch-site") == "cross-site":
        raise HTTPException(403, "Cross-site browser authentication is not supported")


def proof(token, key, purpose="csrf"):
    return hmac.new(
        key.encode(), (purpose + ":" + token).encode(), hashlib.sha256
    ).hexdigest()


def verify_csrf(request, token, key):
    if request.method not in SAFE_METHODS:
        require_origin(request)
        supplied = request.headers.get("x-csrf-token", "")
        if (
            len(supplied) != 64
            or not supplied.isascii()
            or not hmac.compare_digest(supplied, proof(token, key))
        ):
            raise HTTPException(403, "Invalid or missing CSRF token")


def set_session_cookie(response, token, expiration):
    response.set_cookie(
        cookie_name(),
        token,
        httponly=True,
        secure=settings.SESSION_COOKIE_SECURE,
        samesite="strict",
        path=COOKIE_PATH,
        expires=datetime.fromtimestamp(expiration, timezone.utc),
        max_age=max(0, expiration - int(datetime.now(timezone.utc).timestamp())),
    )
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"


def clear_session_cookie(response):
    response.delete_cookie(
        cookie_name(),
        path=COOKIE_PATH,
        httponly=True,
        secure=settings.SESSION_COOKIE_SECURE,
        samesite="strict",
    )
    response.headers["Cache-Control"] = "no-store"
