import uuid
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, ForeignKey, UniqueConstraint, ForeignKeyConstraint, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base

class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("shop_id", "channel", "tiktok_open_id", name="uq_buyer_identity"),
        UniqueConstraint("id", "shop_id", name="uq_user_tenant_binding"),
        ForeignKeyConstraint(["customer_id", "shop_id", "channel", "tiktok_open_id"],
            ["customers.id", "customers.shop_id", "customers.platform_source", "customers.platform_id"],
            name="fk_user_customer_identity"),
        CheckConstraint("customer_id IS NULL OR channel IS NOT NULL", name="ck_user_link_channel"),
        CheckConstraint("channel IS NULL OR channel IN ('tiktok', 'messenger', 'instagram', 'telegram')", name="ck_user_channel"),
    )
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    shop_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("shops.id"), nullable=False, index=True)
    customer_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    channel: Mapped[str | None] = mapped_column(String, nullable=True, default="tiktok")
    tiktok_open_id: Mapped[str] = mapped_column(String, index=True, nullable=False)
    phone_number: Mapped[str | None] = mapped_column(String, nullable=True)
    delivery_address: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
