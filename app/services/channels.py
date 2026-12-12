"""Current-owner channel configuration. Identity proof is not provider cutover."""
from datetime import datetime, timezone, timedelta
import uuid
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator
from sqlalchemy import select, func

from app.config import settings
from app.core.tenancy import lock_operating_shop
from app.integrations.messaging.client import ProviderClient
from app.integrations.messaging.contracts import CAPABILITIES, Provider, ProviderError
from app.models import ChannelConnection, ChannelAudit, Conversation, OutboundMessage, Message, InboundEvent
from app.services.channel_secrets import seal, unseal


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    access_token: SecretStr = Field(max_length=4096)
    app_secret: SecretStr | None = Field(default=None, max_length=512)
    verify_token: SecretStr | None = Field(default=None, max_length=256)
    webhook_secret: SecretStr | None = Field(default=None, max_length=256)

    def clear_values(self):
        return {name: value.get_secret_value() for name in self.__class__.model_fields
            if (value := getattr(self, name)) is not None}


class ChannelCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    provider: Provider
    account_id: str = Field(pattern=r"^[0-9]{1,32}$")
    label: str = Field(min_length=1, max_length=100)
    credentials: Credentials
    webhook_mode: Literal["merchant", "platform"] = "merchant"
    expires_at: datetime | None = None

    @field_validator("expires_at")
    @classmethod
    def future_expiry(cls, value):
        if value is not None and (value.tzinfo is None or value <= datetime.now(timezone.utc)):
            raise ValueError("A future timezone-aware expiry is required")
        return value


class ChannelRotate(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    expected_version: int = Field(ge=1)
    credentials: Credentials
    expires_at: datetime | None = None
    _future = field_validator("expires_at")(ChannelCreate.future_expiry.__func__)


class ChannelVersion(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    expected_version: int = Field(ge=1)


def public(row):
    expiry = row.expires_at
    expired = expiry is not None and expiry <= datetime.now(timezone.utc)
    return {"id": str(row.id), "provider": row.provider, "account_id": row.external_account_id,
        "label": row.label, "status": "expired" if expired and row.status != "disconnected" else row.status,
        "version": row.version, "identity_verified": row.status == "verified" and row.identity_confirmed and not expired,
        "credential_present": bool(row.encrypted_credentials), "expires_at": expiry, "verified_at": row.verified_at,
        "webhook_mode": row.webhook_mode, "inbound_enabled": row.inbound_enabled and not expired,
        "delivery_enabled": False, "sandbox_verified": False, "error_code": row.error_code,
        "webhook_path": f"/api/v1/webhooks/messaging/meta/{row.provider}" if row.webhook_mode == "platform" else f"/api/v1/webhooks/messaging/{row.id}",
        "notice": "Identity validation does not activate a webhook or live delivery. Operator sandbox/cutover review is required."}


def effective_credentials(row):
    value = unseal(row.encrypted_credentials, shop_id=row.shop_id, object_id=row.id, provider=row.provider)
    if row.webhook_mode == "platform":
        secret, verify = settings.META_WEBHOOK_APP_SECRET, settings.META_WEBHOOK_VERIFY_TOKEN
        if not secret or not verify:
            raise ProviderError("platform_webhook_unconfigured")
        value.update(app_secret=secret.get_secret_value(), verify_token=verify.get_secret_value())
    return value


def validate_configuration(provider, mode, values):
    import re
    if provider not in CAPABILITIES or not values.get("access_token"):
        raise ProviderError("invalid_credentials")
    if provider == "telegram":
        if mode != "merchant" or not re.fullmatch(r"[0-9]{1,32}:[A-Za-z0-9_-]{30,128}", values["access_token"]) or not re.fullmatch(r"[A-Za-z0-9_-]{32,256}", values.get("webhook_secret", "")):
            raise ProviderError("invalid_credentials")
    elif provider in {"messenger", "instagram"}:
        if mode == "platform":
            if values.get("app_secret") or values.get("verify_token"):
                raise ProviderError("platform_secrets_are_operator_managed")
            if not settings.META_WEBHOOK_APP_SECRET or not settings.META_WEBHOOK_VERIFY_TOKEN:
                raise ProviderError("platform_webhook_unconfigured")
        elif not values.get("app_secret") or len(values.get("verify_token", "")) < 32:
            raise ProviderError("invalid_credentials")
    if any(any(c in value for c in "\r\n\x00") for value in values.values()):
        raise ProviderError("invalid_credentials")


async def locked(session, actor_id, connection_id, token_version):
    shop, actor = await lock_operating_shop(session, actor_id, owner_only=True, token_version=token_version)
    row = (await session.execute(select(ChannelConnection).where(ChannelConnection.id == connection_id,
        ChannelConnection.shop_id == shop.id).with_for_update().execution_options(populate_existing=True))).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "Channel not found")
    return shop, actor, row


def audit(session, row, actor, action):
    session.add(ChannelAudit(shop_id=row.shop_id, connection_id=row.id, provider=row.provider,
        actor_id=actor.id, action=action, version=row.version))


async def configure(session, actor_id, request, token_version):
    shop, actor = await lock_operating_shop(session, actor_id, owner_only=True, token_version=token_version)
    values = request.credentials.clear_values()
    validate_configuration(request.provider, request.webhook_mode, values)
    if (await session.execute(select(ChannelConnection.id).where(ChannelConnection.shop_id == shop.id,
            ChannelConnection.provider == request.provider))).scalar_one_or_none():
        raise HTTPException(409, "This provider already has a channel. Rotate its credentials; account replacement requires reconciliation.")
    row = ChannelConnection(id=uuid.uuid4(), shop_id=shop.id, provider=request.provider,
        external_account_id=request.account_id, label=request.label.strip(), webhook_mode=request.webhook_mode,
        expires_at=request.expires_at, status="configured", identity_confirmed=False, inbound_enabled=False, version=1)
    if not row.label:
        raise HTTPException(422, "A channel label is required")
    row.encrypted_credentials = seal(values, shop_id=shop.id, object_id=row.id, provider=row.provider)
    session.add(row)
    await session.flush()
    audit(session, row, actor, "configured")
    return public(row)


async def verify_identity(session, actor_id, connection_id, token_version, *, client_factory=None):
    _, actor, row = await locked(session, actor_id, connection_id, token_version)
    if row.status == "disconnected" or not row.encrypted_credentials:
        raise HTTPException(409, "Rotate credentials before validating this disconnected channel")
    if row.expires_at and row.expires_at <= datetime.now(timezone.utc):
        raise HTTPException(409, "The supplied credential expiry has passed")
    values = effective_credentials(row)
    client = (client_factory or ProviderClient)(row.provider, row.external_account_id, values)
    try:
        proof = await client.validate_credentials()
    except ProviderError as error:
        row.error_code = error.code
        # Failed/unknown proof cannot silently leave previously enabled ingress.
        row.status, row.inbound_enabled = "error", False
        row.version += 1
        await pause_connection(session, row)
        audit(session, row, actor, "validation_rejected")
        return public(row)
    if proof != {"account_id": row.external_account_id, "provider": row.provider}:
        raise ProviderError("credentials_or_account_rejected")
    row.status, row.identity_confirmed, row.error_code = "verified", True, None
    row.verified_at = datetime.now(timezone.utc)
    # Do not change inbound_enabled, subscribe an app or register a webhook.
    await session.flush()  # Global confirmed account uniqueness resolves races.
    audit(session, row, actor, "identity_verified")
    return public(row)


async def pause_connection(session, row):
    conversations = (await session.execute(select(Conversation).where(Conversation.shop_id == row.shop_id,
        Conversation.connection_id == row.id).with_for_update())).scalars().all()
    for conversation in conversations:
        conversation.is_human_takeover, conversation.takeover_reason = True, "CHANNEL_REVIEW"
        conversation.policy_version += 1
    pending = (await session.execute(select(OutboundMessage).where(OutboundMessage.shop_id == row.shop_id,
        OutboundMessage.connection_id == row.id, OutboundMessage.status.in_(["pending", "retryable"]))
        .with_for_update())).scalars().all()
    for out in pending:
        out.status, out.error_code = "blocked", "channel_configuration_changed"
        message = (await session.execute(select(Message).where(Message.conversation_id == out.conversation_id,
            Message.id == out.message_id))).scalar_one()
        message.delivery_status = "blocked"


async def rotate(session, actor_id, connection_id, request, token_version):
    _, actor, row = await locked(session, actor_id, connection_id, token_version)
    if row.version != request.expected_version:
        raise HTTPException(409, "Channel changed; reload before rotating credentials")
    values = request.credentials.clear_values()
    validate_configuration(row.provider, row.webhook_mode, values)
    row.encrypted_credentials = seal(values, shop_id=row.shop_id, object_id=row.id, provider=row.provider)
    row.version += 1
    row.status, row.inbound_enabled, row.error_code, row.verified_at = "configured", False, None, None
    row.expires_at, row.disconnected_at = request.expires_at, None
    await pause_connection(session, row)
    audit(session, row, actor, "credentials_rotated")
    return public(row)


async def disconnect(session, actor_id, connection_id, expected_version, token_version):
    _, actor, row = await locked(session, actor_id, connection_id, token_version)
    if row.status != "disconnected":
        if row.version != expected_version:
            raise HTTPException(409, "Channel changed; reload before disconnecting")
        row.version += 1
        row.status, row.inbound_enabled, row.encrypted_credentials = "disconnected", False, None
        row.disconnected_at, row.error_code = datetime.now(timezone.utc), None
        await pause_connection(session, row)
        audit(session, row, actor, "locally_disconnected")
    return {**public(row), "remote_revoked": False,
        "notice": "Disconnected locally. Revoke the token and remove the webhook in the provider console; no remote revocation was performed."}


async def require_connection(session, conversation, *, expected_version=None, check_reply_window=False):
    if conversation.connection_id is None:
        if conversation.channel == "tiktok":
            return None  # Preserve the previously reviewed legacy TikTok boundary.
        raise ProviderError("channel_binding_required")
    row = (await session.execute(select(ChannelConnection).where(ChannelConnection.id == conversation.connection_id,
        ChannelConnection.shop_id == conversation.shop_id, ChannelConnection.provider == conversation.channel)
        .execution_options(populate_existing=True))).scalar_one_or_none()
    if not row or row.status != "verified" or not row.identity_confirmed or not row.inbound_enabled or not row.encrypted_credentials or (row.expires_at and row.expires_at <= datetime.now(timezone.utc)) or (expected_version is not None and row.version != expected_version):
        raise ProviderError("channel_unavailable")
    # Retired/unavailable encryption keys or missing shared-app secrets must
    # fence queued model/tool work as well as future webhook/media requests.
    effective_credentials(row)
    if check_reply_window and row.provider in {"messenger", "instagram"}:
        latest = (await session.execute(select(func.max(InboundEvent.provider_occurred_at)).where(
            InboundEvent.shop_id == conversation.shop_id, InboundEvent.connection_id == row.id,
            InboundEvent.channel == row.provider, InboundEvent.buyer_id == conversation.customer_platform_id))).scalar_one()
        now = datetime.now(timezone.utc)
        if latest is None or not now - timedelta(hours=24) < latest <= now:
            raise ProviderError("standard_messaging_window_closed")
    return row
