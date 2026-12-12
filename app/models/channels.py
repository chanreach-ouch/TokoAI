"""Tenant-bound channel identities and immutable provider control receipts."""
import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint, Index, Integer, String, Text, UniqueConstraint, text, BigInteger
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


def now():
    return datetime.now(timezone.utc)


class ChannelConnection(Base):
    __tablename__ = "channel_connections"
    __table_args__ = (
        UniqueConstraint("shop_id", "provider", name="uq_channel_shop_provider"),
        Index("uq_channel_external_account", "provider", "external_account_id", unique=True,
            postgresql_where=text("identity_confirmed")),
        UniqueConstraint("id", "shop_id", "provider", name="uq_channel_tenant_provider"),
        CheckConstraint("provider IN ('tiktok','messenger','instagram','telegram')", name="ck_channel_provider"),
        CheckConstraint("status IN ('configured','verified','error','disconnected')", name="ck_channel_status"),
        CheckConstraint("NOT inbound_enabled OR (status = 'verified' AND identity_confirmed)", name="ck_channel_ingress_verified"),
        CheckConstraint("version >= 1", name="ck_channel_version"),
        CheckConstraint("webhook_mode IN ('merchant','platform')", name="ck_channel_webhook_mode"),
    )
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    shop_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("shops.id"), nullable=False, index=True)
    provider: Mapped[str] = mapped_column(String(16), nullable=False)
    external_account_id: Mapped[str] = mapped_column(String(256), nullable=False)
    label: Mapped[str] = mapped_column(String(100), nullable=False)
    webhook_mode: Mapped[str] = mapped_column(String(16), default="merchant", server_default="merchant")
    encrypted_credentials: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(16), default="configured", server_default="configured")
    version: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    identity_confirmed: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    # Deliberately not exposed as a writable API field. A reviewed operator cutover
    # and sandbox proof are required; saving/verifying tokens never registers hooks.
    inbound_enabled: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    disconnected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class ChannelAudit(Base):
    __tablename__ = "channel_audits"
    __table_args__ = (ForeignKeyConstraint(["connection_id", "shop_id", "provider"],
        ["channel_connections.id", "channel_connections.shop_id", "channel_connections.provider"], name="fk_channel_audit_tenant"),)
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    shop_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("shops.id"), nullable=False, index=True)
    connection_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    provider: Mapped[str] = mapped_column(String(16), nullable=False)
    actor_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("sellers.id"), nullable=False)
    action: Mapped[str] = mapped_column(String(32), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class ProviderReceipt(Base):
    __tablename__ = "provider_receipts"
    __table_args__ = (
        UniqueConstraint("connection_id", "event_key", name="uq_provider_receipt_event"),
        ForeignKeyConstraint(["connection_id", "shop_id", "provider"],
            ["channel_connections.id", "channel_connections.shop_id", "channel_connections.provider"], name="fk_receipt_connection_tenant"),
        CheckConstraint("kind IN ('message','edited','deleted','delivery','read','handoff')", name="ck_receipt_kind"),
        Index("ix_receipt_unapplied", "shop_id", "connection_id", "applied_at"),
    )
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    shop_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("shops.id"), nullable=False)
    connection_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    provider: Mapped[str] = mapped_column(String(16), nullable=False)
    buyer_id: Mapped[str] = mapped_column(String(256), nullable=False)
    event_key: Mapped[str] = mapped_column(String(256), nullable=False)
    kind: Mapped[str] = mapped_column(String(16), nullable=False)
    provider_message_id: Mapped[str | None] = mapped_column(String(256), nullable=True)
    payload_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    text: Mapped[str] = mapped_column(Text, default="")
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    sequence: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    applied_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    resolution: Mapped[str | None] = mapped_column(String(32), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class MessageAttachment(Base):
    __tablename__ = "message_attachments"
    __table_args__ = (
        ForeignKeyConstraint(["connection_id", "shop_id", "provider"],
            ["channel_connections.id", "channel_connections.shop_id", "channel_connections.provider"], name="fk_attachment_connection_tenant"),
        ForeignKeyConstraint(["event_id", "shop_id", "provider"], ["inbound_events.id", "inbound_events.shop_id", "inbound_events.channel"], name="fk_attachment_event_tenant"),
        CheckConstraint("status IN ('pending','available','blocked')", name="ck_attachment_status"),
        Index("ix_attachment_event", "shop_id", "event_id"),
    )
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    shop_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("shops.id"), nullable=False)
    connection_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    provider: Mapped[str] = mapped_column(String(16), nullable=False)
    event_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    kind: Mapped[str] = mapped_column(String(32), nullable=False)
    encrypted_source: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(16), default="pending", server_default="pending")
    storage_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    content_type: Mapped[str | None] = mapped_column(String(80), nullable=True)
    size: Mapped[int | None] = mapped_column(Integer, nullable=True)
    error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
