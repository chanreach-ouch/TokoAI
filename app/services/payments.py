"""Owner-attested settlement only. No bank-verification contract is implemented."""

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, field_validator
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.customer import Customer
from app.models.order import Order
from app.models.payment_transaction import PaymentTransaction
from app.models.seller import Seller
from app.models.shop import Shop
from app.models.user import User

SETTLED_STATUS = "MANUALLY_CONFIRMED"
MONEY = Decimal("0.01")


class PaymentError(Exception):
    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class ManualPaymentConfirmation(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    buyer_id: Annotated[int, Field(strict=True, gt=0)]
    merchant_id: Annotated[str, Field(min_length=1, max_length=128)]
    amount: Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2, allow_inf_nan=False)]
    # Orders have authoritative USD totals only. Do not invent an FX contract.
    currency: Literal["USD"]
    bank_name: Annotated[str, Field(min_length=1, max_length=80)]
    transaction_reference: Annotated[str, Field(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9][A-Za-z0-9._:/-]*$")]
    funds_received: StrictBool

    @field_validator("funds_received")
    @classmethod
    def require_explicit_attestation(cls, value: bool) -> bool:
        if not value:
            raise ValueError("Confirm funds in the merchant's bank account before settling")
        return value


class SettlementResult(BaseModel):
    payment_id: uuid.UUID
    order_id: int
    payment_status: str
    order_status: str
    idempotent: bool


def _money(value) -> Decimal:
    amount = Decimal(str(value))
    if not amount.is_finite() or amount <= 0 or amount != amount.quantize(MONEY):
        raise PaymentError(409, "Order has an invalid payment total; reconciliation required")
    return amount


def _result(payment: PaymentTransaction, order: Order, replay: bool) -> SettlementResult:
    return SettlementResult(
        payment_id=payment.id, order_id=order.id, payment_status=payment.status,
        order_status=order.status, idempotent=replay,
    )


async def confirm_manual_payment(
    session: AsyncSession,
    *,
    actor_id: uuid.UUID,
    shop_id: uuid.UUID,
    order_id: int,
    confirmation: ManualPaymentConfirmation,
) -> SettlementResult:
    """Atomically attest a full USD payment with fresh owner authorization.

    The caller supplies a clean session. This service owns its transaction and
    locks account -> shop -> order -> customer. The unique bank reference rejects
    cross-shop reuse without revealing another merchant's transaction.
    """
    try:
        async with session.begin():
            actor = (await session.execute(
                select(Seller).where(Seller.id == actor_id).with_for_update()
                .execution_options(populate_existing=True)
            )).scalar_one_or_none()
            if not actor or not actor.is_active or actor.role != "OWNER":
                raise PaymentError(403, "An active shop owner must confirm payment")

            shop = (await session.execute(
                select(Shop).where(Shop.id == shop_id, Shop.owner_id == actor_id).with_for_update()
                .execution_options(populate_existing=True)
            )).scalar_one_or_none()
            if not shop:
                raise PaymentError(404, "Shop not found")
            if not shop.is_active:
                raise PaymentError(403, "Shop is suspended or disabled")
            if not shop.bakong_merchant_id or confirmation.merchant_id != shop.bakong_merchant_id:
                raise PaymentError(409, "Merchant account does not match the shop")

            # Refresh existing ORM objects after acquiring the row lock.
            order = (await session.execute(
                select(Order).where(Order.id == order_id, Order.shop_id == shop_id)
                .with_for_update().execution_options(populate_existing=True)
            )).scalar_one_or_none()
            if not order:
                raise PaymentError(404, "Order not found")
            if order.user_id != confirmation.buyer_id:
                raise PaymentError(409, "Buyer does not match the order")
            if order.payment_method != "KHQR" or _money(order.total_amount_usd) != confirmation.amount:
                raise PaymentError(409, "Payment method or amount does not match the order")

            buyer = (await session.execute(
                select(User).where(User.id == order.user_id, User.shop_id == shop_id)
                .execution_options(populate_existing=True)
            )).scalar_one_or_none()
            if not buyer or buyer.channel not in {"tiktok", "messenger", "instagram", "telegram"}:
                raise PaymentError(409, "Order buyer cannot be resolved in this shop")

            existing = (await session.execute(
                select(PaymentTransaction).where(
                    PaymentTransaction.shop_id == shop_id,
                    PaymentTransaction.bank_ref_id == confirmation.transaction_reference,
                )
            )).scalar_one_or_none()
            if existing:
                data = existing.raw_payload or {}
                if (
                    existing.status != SETTLED_STATUS
                    or existing.order_id != order.id
                    or _money(existing.amount_usd) != confirmation.amount
                    or existing.bank_name != confirmation.bank_name
                    or data.get("buyer_id") != confirmation.buyer_id
                    or data.get("merchant_id") != confirmation.merchant_id
                    or data.get("currency") != confirmation.currency
                    or data.get("source") != "OWNER_ATTESTATION"
                    or order.status not in {"PAID", "SHIPPED"}
                ):
                    raise PaymentError(409, "Transaction reference cannot be reused")
                return _result(existing, order, True)

            prior = (await session.execute(
                select(PaymentTransaction).where(
                    PaymentTransaction.shop_id == shop_id,
                    PaymentTransaction.order_id == order.id,
                    PaymentTransaction.status == SETTLED_STATUS,
                )
            )).scalar_one_or_none()
            if prior or order.status not in {"PENDING", "PENDING_FOLLOWED_UP"}:
                raise PaymentError(409, "Order cannot transition to paid; reconciliation required")

            customers = (await session.execute(
                select(Customer).where(
                    Customer.shop_id == shop_id,
                    Customer.platform_source == buyer.channel, Customer.platform_id == buyer.tiktok_open_id
                ).with_for_update().execution_options(populate_existing=True)
            )).scalars().all()
            if len(customers) != 1:
                raise PaymentError(409, "Order customer identity is missing or ambiguous")
            customer = customers[0]
            if buyer.customer_id is not None and buyer.customer_id != customer.id:
                raise PaymentError(409, "Buyer CRM link requires reconciliation")
            buyer.customer_id = customer.id

            payment = PaymentTransaction(
                id=uuid.uuid4(), shop_id=shop_id, order_id=order.id,
                bank_name=confirmation.bank_name,
                bank_ref_id=confirmation.transaction_reference,
                amount_usd=float(confirmation.amount), status=SETTLED_STATUS,
                raw_payload={
                    "source": "OWNER_ATTESTATION",
                    "confirmed_by": str(actor_id),
                    "confirmed_at": datetime.now(timezone.utc).isoformat(),
                    "buyer_id": buyer.id,
                    "merchant_id": confirmation.merchant_id,
                    "currency": confirmation.currency,
                },
            )
            session.add(payment)
            # Detect reference conflicts before any other financial effects.
            await session.flush()
            order.status = "PAID"
            customer.lifetime_value_usd = float(
                Decimal(str(customer.lifetime_value_usd or 0)) + confirmation.amount
            )
            # total_orders already counts placed orders; never count settlement again.
            customer.buyer_tier = (
                "VIP" if customer.lifetime_value_usd >= 100 or (customer.total_orders or 0) >= 3
                else "RETURNING"
            )
            return _result(payment, order, False)
    except IntegrityError as exc:
        # The transaction rolls back all effects on a reference-uniqueness race.
        raise PaymentError(409, "Payment conflicts with an existing transaction") from exc


async def require_settled_payment(session: AsyncSession, order: Order) -> None:
    """A status string or legacy OCR VERIFIED row cannot authorize shipment."""
    payments = (await session.execute(
        select(PaymentTransaction).where(
            PaymentTransaction.shop_id == order.shop_id,
            PaymentTransaction.order_id == order.id,
            PaymentTransaction.status == SETTLED_STATUS,
        )
    )).scalars().all()
    if len(payments) != 1:
        raise PaymentError(409, "A confirmed full payment is required before fulfillment")
    payment = payments[0]
    evidence = payment.raw_payload or {}
    if (
        _money(payment.amount_usd) != _money(order.total_amount_usd)
        or evidence.get("source") != "OWNER_ATTESTATION"
        or evidence.get("currency") != "USD"
        or evidence.get("buyer_id") != order.user_id
    ):
        raise PaymentError(409, "Payment attribution requires reconciliation before fulfillment")
