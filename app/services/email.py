"""Pluggable async email delivery (Disabled by default, Resend API, or SMTP).

Never blocks the event loop, never logs secrets or raw reset/verify links, and
never pretends an email was sent when EMAIL_PROVIDER is disabled or unconfigured.
"""
import asyncio
from dataclasses import dataclass
from email.message import EmailMessage
import logging
import smtplib

import httpx

from app.config import settings

logger = logging.getLogger(__name__)
RESEND_API_URL = "https://api.resend.com/emails"


@dataclass(frozen=True)
class EmailDeliveryResult:
    status: str  # "sent" | "disabled" | "failed"
    provider: str
    detail: str


def _send_smtp_sync(
    *,
    host: str,
    port: int,
    username: str,
    password: str,
    use_tls: bool,
    sender: str,
    recipient: str,
    subject: str,
    text_body: str,
) -> None:
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.set_content(text_body)
    with smtplib.SMTP(host, port, timeout=12) as server:
        server.ehlo()
        if use_tls:
            server.starttls()
            server.ehlo()
        if username:
            server.login(username, password)
        server.send_message(msg)


async def send_email(
    *,
    to_email: str,
    subject: str,
    text_body: str,
    transport: httpx.AsyncBaseTransport | None = None,
) -> EmailDeliveryResult:
    provider = (settings.EMAIL_PROVIDER or "disabled").strip().lower()
    sender = (settings.EMAIL_FROM or "no-reply@tokoai.kh").strip()

    if provider == "disabled":
        return EmailDeliveryResult(
            status="disabled",
            provider="disabled",
            detail="Email delivery is disabled in this environment (configure EMAIL_PROVIDER=resend or smtp).",
        )

    if provider == "resend":
        api_key = settings.RESEND_API_KEY.get_secret_value().strip() if settings.RESEND_API_KEY else ""
        if not api_key:
            return EmailDeliveryResult(
                status="disabled",
                provider="resend",
                detail="Resend API key is not configured.",
            )
        try:
            async with httpx.AsyncClient(timeout=12.0, transport=transport) as client:
                resp = await client.post(
                    RESEND_API_URL,
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "from": sender,
                        "to": [to_email],
                        "subject": subject,
                        "text": text_body,
                    },
                )
            if 200 <= resp.status_code < 300:
                return EmailDeliveryResult(status="sent", provider="resend", detail="Accepted by Resend")
            logger.warning("Resend email delivery rejected with status %s", resp.status_code)
            return EmailDeliveryResult(
                status="failed",
                provider="resend",
                detail=f"Resend rejected delivery ({resp.status_code}).",
            )
        except Exception:
            logger.warning("Resend email delivery failed")
            return EmailDeliveryResult(
                status="failed",
                provider="resend",
                detail="Resend delivery request failed.",
            )

    if provider == "smtp":
        host = (settings.SMTP_HOST or "").strip()
        if not host:
            return EmailDeliveryResult(
                status="disabled",
                provider="smtp",
                detail="SMTP host is not configured.",
            )
        password = settings.SMTP_PASSWORD.get_secret_value() if settings.SMTP_PASSWORD else ""
        try:
            await asyncio.to_thread(
                _send_smtp_sync,
                host=host,
                port=int(settings.SMTP_PORT or 587),
                username=(settings.SMTP_USERNAME or "").strip(),
                password=password,
                use_tls=bool(settings.SMTP_USE_TLS),
                sender=sender,
                recipient=to_email,
                subject=subject,
                text_body=text_body,
            )
            return EmailDeliveryResult(status="sent", provider="smtp", detail="Sent via SMTP")
        except Exception:
            logger.warning("SMTP email delivery failed")
            return EmailDeliveryResult(
                status="failed",
                provider="smtp",
                detail="SMTP delivery request failed.",
            )

    return EmailDeliveryResult(
        status="disabled",
        provider=provider,
        detail="Unsupported email provider configured.",
    )
