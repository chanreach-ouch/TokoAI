"""Merchant-attested parcel lifecycle. No provider success is inferred."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


def now():
    return datetime.now(timezone.utc)


class Shipment(Base):
    __tablename__ = "shipments"
    __table_args__ = (
        UniqueConstraint("order_id", "shop_id", name="uq_shipment_order"),
        UniqueConstraint("id", "order_id", "shop_id", name="uq_shipment_binding"),
        ForeignKeyConstraint(
            ["order_id", "shop_id"],
            ["orders.id", "orders.shop_id"],
            name="fk_shipment_order_tenant",
        ),
        CheckConstraint(
            "status IN ('PREPARED','DISPATCHED','DELIVERED','FAILED','REVIEW_REQUIRED','CANCELLED')",
            name="ck_shipment_status",
        ),
        CheckConstraint(
            "mode IN ('MANUAL','PROVIDER_DISABLED')", name="ck_shipment_mode"
        ),
        Index("ix_shipment_shop_status", "shop_id", "status"),
    )
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    shop_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("shops.id"), nullable=False)
    order_id: Mapped[int] = mapped_column(nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False)
    mode: Mapped[str] = mapped_column(String, nullable=False)
    carrier: Mapped[str] = mapped_column(String(32), nullable=False)
    tracking_number: Mapped[str | None] = mapped_column(String(128), nullable=True)
    error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    prepared_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    dispatched_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    delivered_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class FulfillmentAction(Base):
    __tablename__ = "fulfillment_actions"
    __table_args__ = (
        UniqueConstraint("shop_id", "command_id", name="uq_fulfillment_command"),
        ForeignKeyConstraint(
            ["shipment_id", "order_id", "shop_id"],
            ["shipments.id", "shipments.order_id", "shipments.shop_id"],
            name="fk_fulfillment_shipment_tenant",
        ),
        Index("ix_fulfillment_order", "shop_id", "order_id", "created_at"),
    )
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    shop_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("shops.id"), nullable=False)
    order_id: Mapped[int] = mapped_column(nullable=False)
    shipment_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    actor_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("sellers.id"), nullable=False
    )
    command_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    request_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    action: Mapped[str] = mapped_column(String(32), nullable=False)
    evidence: Mapped[dict] = mapped_column(JSONB, nullable=False)
    result: Mapped[dict] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class CODCollection(Base):
    __tablename__ = "cod_collections"
    __table_args__ = (
        UniqueConstraint("order_id", "shop_id", name="uq_cod_order"),
        UniqueConstraint("shipment_id", name="uq_cod_shipment"),
        UniqueConstraint("carrier", "reference", name="uq_cod_carrier_reference"),
        ForeignKeyConstraint(
            ["shipment_id", "order_id", "shop_id"],
            ["shipments.id", "shipments.order_id", "shipments.shop_id"],
            name="fk_cod_shipment_tenant",
        ),
        CheckConstraint(
            "amount_usd > 0 AND currency = 'USD' AND source = 'OWNER_ATTESTATION'",
            name="ck_cod_attestation",
        ),
        Index("ix_cod_shop_order", "shop_id", "order_id"),
    )
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    shop_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("shops.id"), nullable=False)
    order_id: Mapped[int] = mapped_column(nullable=False)
    shipment_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    actor_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("sellers.id"), nullable=False
    )
    carrier: Mapped[str] = mapped_column(String(32), nullable=False)
    reference: Mapped[str] = mapped_column(String(128), nullable=False)
    amount_usd: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    source: Mapped[str] = mapped_column(String(32), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
