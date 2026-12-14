import uuid
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class AccountToken(Base):
    """Single-use hashed tokens for email verification and password resets."""

    __tablename__ = "account_tokens"
    __table_args__ = (
        CheckConstraint(
            "purpose IN ('email_verify','password_reset')",
            name="ck_account_token_purpose",
        ),
        Index("ix_account_tokens_seller_purpose", "seller_id", "purpose"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    seller_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("sellers.id"), nullable=False, index=True
    )
    purpose: Mapped[str] = mapped_column(String(24), nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class SubscriptionInvoice(Base):
    """SaaS subscription upgrade invoice supporting Bakong KHQR approval and optional Stripe."""

    __tablename__ = "subscription_invoices"
    __table_args__ = (
        CheckConstraint(
            "target_tier IN ('STARTER','PRO','ENTERPRISE')",
            name="ck_sub_invoice_tier",
        ),
        CheckConstraint(
            "target_message_limit >= 1 AND target_message_limit <= 100000",
            name="ck_sub_invoice_limit",
        ),
        CheckConstraint("amount_usd > 0", name="ck_sub_invoice_amount"),
        CheckConstraint("currency = 'USD'", name="ck_sub_invoice_currency"),
        CheckConstraint(
            "billing_months >= 1 AND billing_months <= 24",
            name="ck_sub_invoice_months",
        ),
        CheckConstraint(
            "payment_method IN ('BAKONG_KHQR','STRIPE')",
            name="ck_sub_invoice_method",
        ),
        CheckConstraint(
            "status IN ('PENDING_PAYMENT','SUBMITTED','PAID','REJECTED','CANCELLED')",
            name="ck_sub_invoice_status",
        ),
        Index(
            "uq_sub_invoice_active_payment_ref",
            "payment_reference",
            unique=True,
            postgresql_where=text(
                "payment_reference IS NOT NULL AND status IN ('SUBMITTED','PAID')"
            ),
        ),
        Index("ix_sub_invoices_seller_created", "seller_id", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    seller_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("sellers.id"), nullable=False, index=True
    )
    shop_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("shops.id"), nullable=True
    )
    invoice_number: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    target_tier: Mapped[str] = mapped_column(String(24), nullable=False)
    target_message_limit: Mapped[int] = mapped_column(Integer, nullable=False)
    amount_usd: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), nullable=False, default="USD", server_default="USD")
    billing_months: Mapped[int] = mapped_column(Integer, nullable=False, default=1, server_default="1")
    payment_method: Mapped[str] = mapped_column(String(24), nullable=False)
    status: Mapped[str] = mapped_column(
        String(24), nullable=False, default="PENDING_PAYMENT", server_default="PENDING_PAYMENT"
    )
    khqr_payload: Mapped[str | None] = mapped_column(Text, nullable=True)
    bank_name: Mapped[str | None] = mapped_column(String(80), nullable=True)
    payment_reference: Mapped[str | None] = mapped_column(String(128), nullable=True)
    merchant_note: Mapped[str | None] = mapped_column(String(500), nullable=True)
    stripe_checkout_session_id: Mapped[str | None] = mapped_column(
        String(128), unique=True, nullable=True
    )
    reviewed_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("sellers.id"), nullable=True
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    rejection_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
