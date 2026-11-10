import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Numeric, Integer, ForeignKey, DateTime, Boolean, UniqueConstraint, ForeignKeyConstraint, Index, CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base

class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    shop_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("shops.id"), nullable=False, index=True)
    action_key: Mapped[str | None] = mapped_column(String(128), nullable=True)
    request_fingerprint: Mapped[str | None] = mapped_column(String(64), nullable=True)
    stock_released: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    # Independent business lifecycle; historical status is retained for compatibility.
    order_state: Mapped[str] = mapped_column(String, default="PENDING", server_default="LEGACY_UNKNOWN")
    __table_args__ = (
        UniqueConstraint("shop_id", "action_key", name="uq_orders_shop_action"),
        UniqueConstraint("id", "shop_id", name="uq_order_tenant_binding"),
        ForeignKeyConstraint(["user_id", "shop_id"], ["users.id", "users.shop_id"], name="fk_order_buyer_tenant"),
        Index("ix_orders_user_shop", "user_id", "shop_id"),
        CheckConstraint("order_state IN ('PENDING','CONFIRMED','CANCELLED','LEGACY_UNKNOWN')", name="ck_order_state"),
    )
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    items: Mapped[dict] = mapped_column(JSONB, nullable=False)
    total_amount_usd: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False, default="PENDING") # PENDING, PAID, CONFIRMED, SHIPPED, CANCELLED
    payment_method: Mapped[str] = mapped_column(String, nullable=False, default="KHQR") # KHQR, COD
    delivery_fee_usd: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=0.0)
    customer_phone: Mapped[str | None] = mapped_column(String, nullable=True)
    delivery_address: Mapped[str | None] = mapped_column(String, nullable=True)
    khqr_string: Mapped[str | None] = mapped_column(String, nullable=True)
    khqr_md5: Mapped[str | None] = mapped_column(String, nullable=True)
    
    # Logistics
    tracking_number: Mapped[str | None] = mapped_column(String, nullable=True)
    waybill_url: Mapped[str | None] = mapped_column(String, nullable=True)
    logistics_provider: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
