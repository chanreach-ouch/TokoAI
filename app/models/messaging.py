"""Durable inbound turns and provider-neutral outbound intent/attempt history."""
import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, ForeignKey, ForeignKeyConstraint, UniqueConstraint, CheckConstraint, Index, BigInteger
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base


def now():
    return datetime.now(timezone.utc)


class InboundTurn(Base):
    __tablename__ = "inbound_turns"
    __table_args__ = (
        UniqueConstraint("id", "shop_id", "channel", "buyer_id", name="uq_turn_identity"),
        ForeignKeyConstraint(["conversation_id", "shop_id", "channel", "buyer_id"],
            ["conversations.id", "conversations.shop_id", "conversations.channel", "conversations.customer_platform_id"], name="fk_turn_conversation"),
        CheckConstraint("status IN ('pending','processing','completed','retryable','failed','blocked','review_required')", name="ck_turn_status"),
        Index("ix_turn_recovery", "shop_id", "status", "available_at"),
    )
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    shop_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("shops.id"), nullable=False)
    channel: Mapped[str] = mapped_column(String, nullable=False)
    buyer_id: Mapped[str] = mapped_column(String(256), nullable=False)
    conversation_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    status: Mapped[str] = mapped_column(String, default="pending")
    attempts: Mapped[int] = mapped_column(default=0)
    run_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    lease_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    generation_started: Mapped[bool] = mapped_column(default=False)
    quota_reserved: Mapped[bool] = mapped_column(default=False)
    owner_version: Mapped[int | None] = mapped_column(nullable=True)
    conversation_version: Mapped[int | None] = mapped_column(nullable=True)
    trust_mode: Mapped[str | None] = mapped_column(String, nullable=True)
    error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    available_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class InboundEvent(Base):
    __tablename__ = "inbound_events"
    __table_args__ = (
        UniqueConstraint("shop_id", "channel", "buyer_id", "provider_event_id", name="uq_inbound_event"),
        UniqueConstraint("id", "shop_id", "channel", name="uq_event_tenant"),
        ForeignKeyConstraint(["connection_id", "shop_id", "channel"],
            ["channel_connections.id", "channel_connections.shop_id", "channel_connections.provider"], name="fk_inbound_connection_tenant"),
        ForeignKeyConstraint(["turn_id", "shop_id", "channel", "buyer_id"],
            ["inbound_turns.id", "inbound_turns.shop_id", "inbound_turns.channel", "inbound_turns.buyer_id"], name="fk_event_turn_identity"),
        Index("ix_inbound_pending", "shop_id", "channel", "buyer_id", "turn_id", "created_at"),
    )
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    shop_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("shops.id"), nullable=False)
    channel: Mapped[str] = mapped_column(String, nullable=False)
    buyer_id: Mapped[str] = mapped_column(String(256), nullable=False)
    provider_event_id: Mapped[str] = mapped_column(String(256), nullable=False)
    provider_message_id: Mapped[str | None] = mapped_column(String(256), nullable=True)
    connection_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    connection_version: Mapped[int | None] = mapped_column(nullable=True)
    provider_occurred_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    provider_sequence: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    payload_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    payload: Mapped[dict] = mapped_column(JSONB, nullable=False)
    legacy_review_required: Mapped[bool] = mapped_column(default=False)
    turn_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    message_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("messages.id"), nullable=True, unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class OutboundMessage(Base):
    __tablename__ = "outbound_messages"
    __table_args__ = (
        UniqueConstraint("id", "shop_id", name="uq_outbound_tenant"),
        UniqueConstraint("shop_id", "command_key", name="uq_outbound_command"),
        ForeignKeyConstraint(["conversation_id", "shop_id", "channel", "buyer_id"],
            ["conversations.id", "conversations.shop_id", "conversations.channel", "conversations.customer_platform_id"], name="fk_outbound_conversation"),
        ForeignKeyConstraint(["message_id", "conversation_id"], ["messages.id", "messages.conversation_id"], name="fk_outbound_message"),
        CheckConstraint("status IN ('pending','sending','sent','failed','retryable','blocked','review_required')", name="ck_outbound_status"),
        CheckConstraint("source IN ('ai','manual')", name="ck_outbound_source"),
        CheckConstraint("status <> 'sent' OR provider_message_id IS NOT NULL", name="ck_outbound_acceptance"),
        CheckConstraint("source <> 'manual' OR (actor_id IS NOT NULL AND actor_version IS NOT NULL)", name="ck_manual_actor"),
        ForeignKeyConstraint(["connection_id", "shop_id", "channel"],
            ["channel_connections.id", "channel_connections.shop_id", "channel_connections.provider"], name="fk_outbound_connection_tenant"),
        Index("ix_outbound_ready", "shop_id", "status", "available_at"),
    )
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    shop_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("shops.id"), nullable=False)
    channel: Mapped[str] = mapped_column(String, nullable=False)
    buyer_id: Mapped[str] = mapped_column(String(256), nullable=False)
    conversation_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    message_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False, unique=True)
    command_key: Mapped[str] = mapped_column(String(128), nullable=False)
    request_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    source: Mapped[str] = mapped_column(String, nullable=False)
    actor_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("sellers.id"), nullable=True)
    actor_version: Mapped[int | None] = mapped_column(nullable=True)
    owner_version: Mapped[int] = mapped_column(nullable=False)
    conversation_version: Mapped[int] = mapped_column(nullable=False)
    trust_mode: Mapped[str] = mapped_column(String, nullable=False)
    faq_question: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String, default="pending")
    attempts: Mapped[int] = mapped_column(default=0)
    claim_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    lease_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    provider_message_id: Mapped[str | None] = mapped_column(String(256), nullable=True)
    connection_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    connection_version: Mapped[int | None] = mapped_column(nullable=True)
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reviewed_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("sellers.id"), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    available_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class DeliveryAttempt(Base):
    __tablename__ = "delivery_attempts"
    __table_args__ = (
        UniqueConstraint("outbound_id", "attempt_number", name="uq_delivery_attempt"),
        ForeignKeyConstraint(["outbound_id", "shop_id"], ["outbound_messages.id", "outbound_messages.shop_id"], name="fk_attempt_tenant"),
    )
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    outbound_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    shop_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("shops.id"), nullable=False)
    attempt_number: Mapped[int] = mapped_column(nullable=False)
    claim_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    status: Mapped[str] = mapped_column(String, default="sending")
    error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    provider_message_id: Mapped[str | None] = mapped_column(String(256), nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
