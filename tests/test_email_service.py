import httpx
import pytest

from app.config import settings
from app.services.email import send_email


@pytest.mark.asyncio
async def test_email_disabled_by_default_never_claims_sent(monkeypatch):
    monkeypatch.setattr(settings, "EMAIL_PROVIDER", "disabled")
    result = await send_email(
        to_email="owner@example.invalid",
        subject="Verify your email",
        text_body="Click link",
    )
    assert result.status == "disabled"
    assert result.provider == "disabled"


@pytest.mark.asyncio
async def test_email_resend_uses_mock_transport_and_handles_acceptance(monkeypatch):
    from pydantic import SecretStr

    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["auth"] = request.headers.get("Authorization")
        return httpx.Response(200, json={"id": "msg_test_123"})

    monkeypatch.setattr(settings, "EMAIL_PROVIDER", "resend")
    monkeypatch.setattr(settings, "RESEND_API_KEY", SecretStr("re_test_key_123"))
    monkeypatch.setattr(settings, "EMAIL_FROM", "no-reply@tokoai.kh")

    result = await send_email(
        to_email="owner@example.invalid",
        subject="Reset password",
        text_body="Reset link",
        transport=httpx.MockTransport(handler),
    )
    assert result.status == "sent"
    assert captured["url"] == "https://api.resend.com/emails"
    assert captured["auth"] == "Bearer re_test_key_123"


@pytest.mark.asyncio
async def test_email_resend_fails_cleanly_on_provider_error(monkeypatch):
    from pydantic import SecretStr

    monkeypatch.setattr(settings, "EMAIL_PROVIDER", "resend")
    monkeypatch.setattr(settings, "RESEND_API_KEY", SecretStr("re_test_key_123"))

    result = await send_email(
        to_email="owner@example.invalid",
        subject="Reset password",
        text_body="Reset link",
        transport=httpx.MockTransport(lambda _: httpx.Response(422, json={"message": "bad"})),
    )
    assert result.status == "failed"
    assert result.provider == "resend"
