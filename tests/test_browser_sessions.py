import hashlib
from unittest.mock import AsyncMock, patch

import httpx
import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from starlette.requests import Request
from starlette.responses import Response

from app.config import settings
from app.core.auth import create_access_token, verify_token, get_signing_key
from app.core.browser_session import (
    COOKIE,
    proof,
    validate_session_config,
    set_session_cookie,
    cookie_name,
)
from app.main import app

IDENTITY = "00000000-0000-4000-8000-000000000001"


def cookie_request(token, method="POST", **headers):
    entries = {
        "cookie": f"{COOKIE}={token}",
        "origin": settings.FRONTEND_URL,
        **headers,
    }
    return Request(
        {
            "type": "http",
            "method": method,
            "headers": [(k.encode(), v.encode()) for k, v in entries.items()],
        }
    )


def test_cookie_mutations_require_session_bound_csrf_and_exact_origin():
    token = create_access_token({"sub": IDENTITY})
    csrf = proof(token, get_signing_key())
    assert (
        verify_token(None, cookie_request(token, **{"x-csrf-token": csrf}))["sub"]
        == IDENTITY
    )
    for headers in [
        {},
        {"x-csrf-token": csrf, "origin": "https://evil.invalid"},
        {"x-csrf-token": csrf, "origin": settings.FRONTEND_URL + ".evil.invalid"},
        {"x-csrf-token": hashlib.sha256(b"guess").hexdigest()},
        {
            "x-csrf-token": proof(
                create_access_token({"sub": IDENTITY}), get_signing_key()
            )
        },
    ]:
        with pytest.raises(HTTPException) as denied:
            verify_token(None, cookie_request(token, **headers))
        assert denied.value.status_code == 403
    assert verify_token(None, cookie_request(token, method="GET"))["sub"] == IDENTITY
    assert (
        verify_token(HTTPAuthorizationCredentials(scheme="Bearer", credentials=token))[
            "sub"
        ]
        == IDENTITY
    )


def test_production_cookie_configuration_fails_closed(monkeypatch):
    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(settings, "SESSION_COOKIE_SECURE", False)
    with pytest.raises(RuntimeError):
        validate_session_config()
    monkeypatch.setattr(settings, "SESSION_COOKIE_SECURE", True)
    monkeypatch.setattr(settings, "FRONTEND_URL", "https://shop.example.invalid")
    validate_session_config()
    response = Response()
    set_session_cookie(response, "fixture", 2000000000)
    assert cookie_name() == "__Host-tokoai_session"
    assert "Secure" in response.headers["set-cookie"]
    assert "Domain=" not in response.headers["set-cookie"]


@pytest.mark.asyncio
async def test_browser_login_does_not_return_jwt_and_uses_private_cookie():
    token = create_access_token({"sub": IDENTITY})
    with patch(
        "app.api.v1.auth.login", AsyncMock(return_value={"access_token": token})
    ):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            denied = await client.post(
                "/api/v1/auth/browser-login",
                json={"email": "test@example.invalid", "password": "unused"},
                headers={"Origin": "https://evil.invalid"},
            )
            assert denied.status_code == 403
            response = await client.post(
                "/api/v1/auth/browser-login",
                json={"email": "test@example.invalid", "password": "unused"},
                headers={"Origin": settings.FRONTEND_URL},
            )
            assert response.status_code == 200 and token not in response.text
            cookie = response.headers["set-cookie"]
            assert (
                "HttpOnly" in cookie
                and "SameSite=strict" in cookie
                and "Path=/" in cookie
            )
            assert response.headers["cache-control"] == "no-store"
