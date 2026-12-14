"""SaaS subscription billing service (Bakong KHQR manual verification + optional Stripe)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import hmac
import json
import re
import secrets
import time
from typing import Any
import uuid

from fastapi import HTTPException
import httpx
from pydantic import SecretStr
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.tools.khqr_generator import generate_khqr_payload
from app.config import settings
from app.core.tenancy import account
from app.models.billing import SubscriptionInvoice
from app.models.seller import Seller
from app.models.shop import Shop

MONEY_QUANTUM = Decimal("0.01")
PAYMENT_REFERENCE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]*$")
STRIPE_CHECKOUT_SESSIONS_URL = "https://api.stripe.com/v1/checkout/sessions"
STRIPE_SIGNATURE_TOLERANCE_SECONDS = 300


class BillingError(HTTPException):
    """Domain HTTP error raised by subscription billing operations."""

    def __init__(self, status_code: int, detail: str):
        super().__init__(status_code=status_code, detail=detail)


@dataclass(frozen=True)
class PlanDefinition:
    tier: str
    name: str
    monthly_usd: Decimal
    ai_message_limit: int
    description: str
    features: tuple[str, ...]


SAAS_PLANS: dict[str, PlanDefinition] = {
    "FREE": PlanDefinition(
        tier="FREE",
        name="Free",
        monthly_usd=Decimal("0.00"),
        ai_message_limit=50,
        description="Starter sandbox for evaluating AI sales replies and catalog setup.",
        features=(
            "50 AI work units per month",
            "1 shop workspace",
            "Manual KHQR & COD order tracking",
        ),
    ),
    "STARTER": PlanDefinition(
        tier="STARTER",
        name="Starter",
        monthly_usd=Decimal("19.00"),
        ai_message_limit=1000,
        description="For growing Cambodian social shops handling daily customer chats.",
        features=(
            "1,000 AI work units per month",
            "Spoken Khmer & Romanized Khmer replies",
            "Catalog inventory & FAQ automation",
        ),
    ),
    "PRO": PlanDefinition(
        tier="PRO",
        name="Pro",
        monthly_usd=Decimal("49.00"),
        ai_message_limit=5000,
        description="For active merchants running high-volume messaging and team inbox workflows.",
        features=(
            "5,000 AI work units per month",
            "Team staff agents & human takeover",
            "Merchant analytics & fulfillment tracking",
        ),
    ),
    "ENTERPRISE": PlanDefinition(
        tier="ENTERPRISE",
        name="Enterprise",
        monthly_usd=Decimal("129.00"),
        ai_message_limit=25000,
        description="High-capacity quota for established brands and multi-agent operations.",
        features=(
            "25,000 AI work units per month",
            "Priority onboarding & billing reconciliation",
            "Full AI sales, CRM, and reporting suite",
        ),
    ),
}

PAID_TIERS = frozenset({"STARTER", "PRO", "ENTERPRISE"})
VALID_PAYMENT_METHODS = frozenset({"BAKONG_KHQR", "STRIPE"})


def _secret_value(secret: SecretStr | str | None) -> str:
    if secret is None:
        return ""
    if isinstance(secret, SecretStr):
        return secret.get_secret_value().strip()
    return str(secret).strip()


def _billing_account_name() -> str:
    return (settings.TOKOAI_BILLING_ACCOUNT_NAME or "").strip() or "TOKOAI CAMBODIA"


def _stripe_price_for_tier(target_tier: str) -> str:
    mapping = {
        "STARTER": settings.STRIPE_PRICE_STARTER,
        "PRO": settings.STRIPE_PRICE_PRO,
        "ENTERPRISE": settings.STRIPE_PRICE_ENTERPRISE,
    }
    return (mapping.get(target_tier) or "").strip()


def _generate_invoice_number(now: datetime) -> str:
    return f"INV-{now.strftime('%Y%m')}-{secrets.token_hex(3).upper()}"


def _to_uuid(value: uuid.UUID | str, *, detail: str = "Invalid identifier") -> uuid.UUID:
    if isinstance(value, uuid.UUID):
        return value
    try:
        return uuid.UUID(str(value))
    except (ValueError, TypeError, AttributeError) as exc:
        raise BillingError(400, detail) from exc


def _normalize_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _apply_subscription_upgrade(
    seller: Seller,
    invoice: SubscriptionInvoice,
    *,
    now: datetime,
    reset_usage: bool = True,
) -> None:
    current_expiry = _normalize_utc(seller.subscription_expires_at)
    base_expiry = max(now, current_expiry) if current_expiry is not None else now
    seller.subscription_tier = invoice.target_tier
    seller.ai_message_limit = invoice.target_message_limit
    seller.subscription_expires_at = base_expiry + timedelta(days=30 * invoice.billing_months)
    if reset_usage:
        seller.ai_token_usage = 0


def serialize_plan(plan: PlanDefinition) -> dict[str, Any]:
    return {
        "tier": plan.tier,
        "name": plan.name,
        "monthly_usd": float(plan.monthly_usd),
        "ai_message_limit": plan.ai_message_limit,
        "description": plan.description,
        "features": list(plan.features),
    }


def serialize_invoice(
    invoice: SubscriptionInvoice,
    *,
    include_admin_fields: bool = False,
    seller_email: str | None = None,
    shop_name: str | None = None,
    reviewer_email: str | None = None,
) -> dict[str, Any]:
    data: dict[str, Any] = {
        "id": str(invoice.id),
        "seller_id": str(invoice.seller_id),
        "shop_id": str(invoice.shop_id) if invoice.shop_id else None,
        "invoice_number": invoice.invoice_number,
        "target_tier": invoice.target_tier,
        "target_message_limit": invoice.target_message_limit,
        "amount_usd": float(invoice.amount_usd),
        "currency": invoice.currency,
        "billing_months": invoice.billing_months,
        "payment_method": invoice.payment_method,
        "status": invoice.status,
        "khqr_payload": invoice.khqr_payload,
        "bank_name": invoice.bank_name,
        "payment_reference": invoice.payment_reference,
        "merchant_note": invoice.merchant_note,
        "stripe_checkout_session_id": invoice.stripe_checkout_session_id,
        "reviewed_by": str(invoice.reviewed_by) if invoice.reviewed_by else None,
        "reviewed_at": invoice.reviewed_at.isoformat() if invoice.reviewed_at else None,
        "rejection_reason": invoice.rejection_reason,
        "paid_at": invoice.paid_at.isoformat() if invoice.paid_at else None,
        "created_at": invoice.created_at.isoformat() if invoice.created_at else None,
    }
    if include_admin_fields:
        data["seller_email"] = seller_email
        data["shop_name"] = shop_name
        data["reviewer_email"] = reviewer_email
    return data


def list_plans() -> dict[str, Any]:
    bakong_id = (settings.TOKOAI_BILLING_BAKONG_ID or "").strip()
    stripe_key = _secret_value(settings.STRIPE_SECRET_KEY)
    return {
        "plans": [serialize_plan(SAAS_PLANS[tier]) for tier in ("FREE", "STARTER", "PRO", "ENTERPRISE")],
        "bakong_khqr_configured": bool(bakong_id),
        "stripe_configured": bool(stripe_key),
        "billing_account_name": _billing_account_name(),
        "billing_bakong_id": bakong_id or None,
    }


async def create_invoice(
    db: AsyncSession,
    owner_id: uuid.UUID | str,
    target_tier: str,
    billing_months: int,
    payment_method: str,
    transport: httpx.AsyncBaseTransport | None = None,
) -> dict[str, Any]:
    tier = (target_tier or "").strip().upper()
    if tier not in PAID_TIERS:
        raise BillingError(422, "Target plan must be one of STARTER, PRO, or ENTERPRISE")
    if isinstance(billing_months, bool) or not isinstance(billing_months, int) or not (1 <= billing_months <= 12):
        raise BillingError(422, "Billing duration must be between 1 and 12 months")
    method = (payment_method or "").strip().upper()
    if method not in VALID_PAYMENT_METHODS:
        raise BillingError(422, "Payment method must be BAKONG_KHQR or STRIPE")

    stripe_key = _secret_value(settings.STRIPE_SECRET_KEY)
    if method == "STRIPE" and not stripe_key:
        raise BillingError(
            503,
            "Stripe card checkout is not configured yet. Use Bakong KHQR / bank transfer invoice instead.",
        )

    plan = SAAS_PLANS[tier]
    amount_usd = (plan.monthly_usd * billing_months).quantize(MONEY_QUANTUM)

    owner = await account(db, owner_id, owner_only=True)
    shops = (
        await db.execute(select(Shop).where(Shop.owner_id == owner.id))
    ).scalars().all()
    if len(shops) > 1:
        raise BillingError(409, "One shop per owner; reconcile shop configuration")
    shop_id = shops[0].id if shops else None

    now = datetime.now(timezone.utc)
    invoice_id = uuid.uuid4()
    invoice_number = _generate_invoice_number(now)
    khqr_payload: str | None = None
    stripe_session_id: str | None = None
    checkout_url: str | None = None

    if method == "BAKONG_KHQR":
        bakong_id = (settings.TOKOAI_BILLING_BAKONG_ID or "").strip()
        if bakong_id:
            khqr_payload = generate_khqr_payload(
                float(amount_usd),
                merchant_id=bakong_id,
                account_name=_billing_account_name(),
            )
    else:
        frontend_base = settings.FRONTEND_URL.rstrip("/")
        form_data: dict[str, str] = {
            "mode": "payment",
            "client_reference_id": str(invoice_id),
            "success_url": f"{frontend_base}/dashboard/billing?checkout=success&invoice={invoice_id}",
            "cancel_url": f"{frontend_base}/dashboard/billing?checkout=cancelled&invoice={invoice_id}",
            "metadata[invoice_id]": str(invoice_id),
            "metadata[invoice_number]": invoice_number,
            "metadata[seller_id]": str(owner.id),
            "metadata[target_tier]": tier,
            "metadata[billing_months]": str(billing_months),
            "line_items[0][quantity]": str(billing_months),
        }
        if owner.stripe_customer_id:
            form_data["customer"] = owner.stripe_customer_id
        else:
            form_data["customer_email"] = owner.email

        price_id = _stripe_price_for_tier(tier)
        if price_id:
            form_data["line_items[0][price]"] = price_id
        else:
            unit_cents = int((plan.monthly_usd * 100).to_integral_value())
            form_data["line_items[0][price_data][currency]"] = "usd"
            form_data["line_items[0][price_data][unit_amount]"] = str(unit_cents)
            form_data["line_items[0][price_data][product_data][name]"] = (
                f"TokoAI {plan.name} Plan ({plan.ai_message_limit:,} AI units/mo)"
            )

        try:
            async with httpx.AsyncClient(timeout=15.0, transport=transport) as client:
                response = await client.post(
                    STRIPE_CHECKOUT_SESSIONS_URL,
                    headers={"Authorization": f"Bearer {stripe_key}"},
                    data=form_data,
                )
        except httpx.HTTPError as exc:
            raise BillingError(
                502,
                "Stripe checkout could not be reached. Please try Bakong KHQR or retry shortly.",
            ) from exc

        if response.status_code >= 400:
            raise BillingError(
                502,
                "Stripe checkout session could not be created. Please use Bakong KHQR or contact support.",
            )

        try:
            payload = response.json()
        except ValueError as exc:
            raise BillingError(502, "Unexpected response from Stripe checkout.") from exc

        stripe_session_id = payload.get("id")
        checkout_url = payload.get("url")
        if not isinstance(stripe_session_id, str) or not stripe_session_id or not isinstance(checkout_url, str) or not checkout_url:
            raise BillingError(502, "Stripe checkout response was missing session details.")

    invoice = SubscriptionInvoice(
        id=invoice_id,
        seller_id=owner.id,
        shop_id=shop_id,
        invoice_number=invoice_number,
        target_tier=tier,
        target_message_limit=plan.ai_message_limit,
        amount_usd=amount_usd,
        currency="USD",
        billing_months=billing_months,
        payment_method=method,
        status="PENDING_PAYMENT",
        khqr_payload=khqr_payload,
        stripe_checkout_session_id=stripe_session_id,
        created_at=now,
    )
    db.add(invoice)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise BillingError(409, "Could not create invoice due to a conflicting record; please retry.") from exc

    return {"invoice": invoice, "checkout_url": checkout_url}


async def submit_bank_payment(
    db: AsyncSession,
    owner_id: uuid.UUID | str,
    invoice_id: uuid.UUID | str,
    bank_name: str,
    payment_reference: str,
    merchant_note: str | None = None,
) -> SubscriptionInvoice:
    owner = await account(db, owner_id, owner_only=True)
    inv_uuid = _to_uuid(invoice_id, detail="Invalid invoice identifier")

    clean_bank = (bank_name or "").strip()
    if not clean_bank or len(clean_bank) > 80:
        raise BillingError(422, "Bank name must be between 1 and 80 characters")

    clean_ref = (payment_reference or "").strip()
    if not clean_ref or len(clean_ref) > 128 or not PAYMENT_REFERENCE_RE.match(clean_ref):
        raise BillingError(
            422,
            "Payment reference must start with an alphanumeric character and contain only letters, digits, or . _ : / -",
        )

    clean_note = (merchant_note or "").strip() or None
    if clean_note is not None and len(clean_note) > 500:
        raise BillingError(422, "Merchant note must be 500 characters or fewer")

    invoice = (
        await db.execute(
            select(SubscriptionInvoice)
            .where(
                SubscriptionInvoice.id == inv_uuid,
                SubscriptionInvoice.seller_id == owner.id,
            )
            .with_for_update()
            .execution_options(populate_existing=True)
        )
    ).scalar_one_or_none()
    if not invoice:
        raise BillingError(404, "Invoice not found")

    if invoice.payment_method != "BAKONG_KHQR":
        raise BillingError(
            409,
            "Bank transfer references can only be submitted for Bakong KHQR invoices",
        )
    if invoice.status not in {"PENDING_PAYMENT", "REJECTED"}:
        raise BillingError(
            409,
            f"Cannot submit bank payment reference while invoice status is {invoice.status}",
        )

    invoice.bank_name = clean_bank
    invoice.payment_reference = clean_ref
    invoice.merchant_note = clean_note
    invoice.status = "SUBMITTED"
    invoice.rejection_reason = None

    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise BillingError(
            409,
            "This bank payment reference is already recorded on an active or paid invoice",
        ) from exc

    return invoice


async def cancel_invoice(
    db: AsyncSession,
    owner_id: uuid.UUID | str,
    invoice_id: uuid.UUID | str,
) -> SubscriptionInvoice:
    owner = await account(db, owner_id, owner_only=True)
    inv_uuid = _to_uuid(invoice_id, detail="Invalid invoice identifier")

    invoice = (
        await db.execute(
            select(SubscriptionInvoice)
            .where(
                SubscriptionInvoice.id == inv_uuid,
                SubscriptionInvoice.seller_id == owner.id,
            )
            .with_for_update()
            .execution_options(populate_existing=True)
        )
    ).scalar_one_or_none()
    if not invoice:
        raise BillingError(404, "Invoice not found")

    if invoice.status != "PENDING_PAYMENT":
        raise BillingError(409, "Only invoices awaiting payment can be cancelled")

    invoice.status = "CANCELLED"
    await db.commit()
    return invoice


async def approve_invoice(
    db: AsyncSession,
    admin_id: uuid.UUID | str,
    invoice_id: uuid.UUID | str,
    reset_usage: bool = True,
) -> tuple[SubscriptionInvoice, Seller]:
    admin_uuid = _to_uuid(admin_id, detail="Invalid administrator identifier")
    inv_uuid = _to_uuid(invoice_id, detail="Invalid invoice identifier")

    invoice = (
        await db.execute(
            select(SubscriptionInvoice)
            .where(SubscriptionInvoice.id == inv_uuid)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
    ).scalar_one_or_none()
    if not invoice:
        raise BillingError(404, "Invoice not found")
    if invoice.status == "PAID":
        raise BillingError(409, "Invoice has already been paid and approved")
    if invoice.status == "CANCELLED":
        raise BillingError(409, "Cancelled invoices cannot be approved")

    seller = (
        await db.execute(
            select(Seller)
            .where(Seller.id == invoice.seller_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
    ).scalar_one_or_none()
    if not seller:
        raise BillingError(404, "Invoice owner account not found")
    if seller.role != "OWNER":
        raise BillingError(409, "Subscription plans belong to shop owner accounts")

    now = datetime.now(timezone.utc)
    invoice.status = "PAID"
    invoice.reviewed_by = admin_uuid
    invoice.reviewed_at = now
    invoice.paid_at = now
    invoice.rejection_reason = None

    _apply_subscription_upgrade(seller, invoice, now=now, reset_usage=reset_usage)
    await db.commit()
    return invoice, seller


async def reject_invoice(
    db: AsyncSession,
    admin_id: uuid.UUID | str,
    invoice_id: uuid.UUID | str,
    reason: str,
) -> SubscriptionInvoice:
    admin_uuid = _to_uuid(admin_id, detail="Invalid administrator identifier")
    inv_uuid = _to_uuid(invoice_id, detail="Invalid invoice identifier")

    clean_reason = (reason or "").strip()
    if not clean_reason or len(clean_reason) > 500:
        raise BillingError(422, "Rejection reason must be between 1 and 500 characters")

    invoice = (
        await db.execute(
            select(SubscriptionInvoice)
            .where(SubscriptionInvoice.id == inv_uuid)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
    ).scalar_one_or_none()
    if not invoice:
        raise BillingError(404, "Invoice not found")
    if invoice.status != "SUBMITTED":
        raise BillingError(409, "Only submitted invoices awaiting review can be rejected")

    now = datetime.now(timezone.utc)
    invoice.status = "REJECTED"
    invoice.reviewed_by = admin_uuid
    invoice.reviewed_at = now
    invoice.rejection_reason = clean_reason

    await db.commit()
    return invoice


def verify_stripe_signature(
    raw_body: bytes,
    sig_header: str,
    secret: str,
    *,
    tolerance_seconds: int = STRIPE_SIGNATURE_TOLERANCE_SECONDS,
    now_ts: int | None = None,
) -> bool:
    if not sig_header or not secret:
        return False

    timestamp: int | None = None
    v1_signatures: list[str] = []

    for part in sig_header.split(","):
        key, sep, value = part.strip().partition("=")
        if not sep:
            continue
        if key == "t":
            try:
                timestamp = int(value)
            except ValueError:
                return False
        elif key == "v1" and value:
            v1_signatures.append(value)

    if timestamp is None or not v1_signatures:
        return False

    current_ts = int(time.time()) if now_ts is None else int(now_ts)
    if abs(current_ts - timestamp) > tolerance_seconds:
        return False

    signed_payload = f"{timestamp}.".encode("utf-8") + raw_body
    expected_sig = hmac.new(
        secret.encode("utf-8"),
        signed_payload,
        hashlib.sha256,
    ).hexdigest()

    return any(hmac.compare_digest(expected_sig, candidate) for candidate in v1_signatures)


async def process_stripe_webhook(
    db: AsyncSession,
    raw_body: bytes,
    sig_header: str,
    *,
    now_ts: int | None = None,
) -> dict[str, Any]:
    webhook_secret = _secret_value(settings.STRIPE_WEBHOOK_SECRET)
    if not webhook_secret:
        raise BillingError(503, "Stripe webhook verification secret is not configured")

    if not verify_stripe_signature(raw_body, sig_header, webhook_secret, now_ts=now_ts):
        raise BillingError(401, "Invalid Stripe webhook signature")

    try:
        event = json.loads(raw_body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BillingError(400, "Invalid webhook JSON payload") from exc

    if not isinstance(event, dict):
        raise BillingError(400, "Invalid webhook event envelope")

    event_type = event.get("type")
    if event_type != "checkout.session.completed":
        return {"status": "ignored", "event_type": event_type}

    data_obj = event.get("data")
    session_obj = data_obj.get("object") if isinstance(data_obj, dict) else None
    if not isinstance(session_obj, dict):
        raise BillingError(400, "Missing checkout session object")

    if session_obj.get("payment_status") != "paid":
        return {"status": "ignored", "reason": "payment_not_paid"}

    checkout_session_id = session_obj.get("id")
    if not isinstance(checkout_session_id, str) or not checkout_session_id.strip():
        raise BillingError(400, "Missing checkout session identifier")

    metadata = session_obj.get("metadata") if isinstance(session_obj.get("metadata"), dict) else {}
    meta_invoice_id = metadata.get("invoice_id") or session_obj.get("client_reference_id")

    invoice = (
        await db.execute(
            select(SubscriptionInvoice)
            .where(SubscriptionInvoice.stripe_checkout_session_id == checkout_session_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
    ).scalar_one_or_none()

    if not invoice and meta_invoice_id:
        try:
            parsed_inv_id = uuid.UUID(str(meta_invoice_id))
        except ValueError:
            parsed_inv_id = None
        if parsed_inv_id is not None:
            candidate = (
                await db.execute(
                    select(SubscriptionInvoice)
                    .where(
                        SubscriptionInvoice.id == parsed_inv_id,
                        SubscriptionInvoice.stripe_checkout_session_id == checkout_session_id,
                    )
                    .with_for_update()
                    .execution_options(populate_existing=True)
                )
            ).scalar_one_or_none()
            invoice = candidate

    if not invoice:
        return {"status": "ignored", "reason": "invoice_not_found"}

    if meta_invoice_id and str(invoice.id) != str(meta_invoice_id):
        raise BillingError(409, "Checkout session metadata does not match invoice")

    if invoice.payment_method != "STRIPE":
        raise BillingError(409, "Invoice payment method does not match Stripe webhook")

    amount_total = session_obj.get("amount_total")
    if isinstance(amount_total, int):
        expected_cents = int((Decimal(str(invoice.amount_usd)) * 100).to_integral_value())
        if amount_total != expected_cents:
            raise BillingError(409, "Stripe paid amount does not match invoice total")

    if invoice.status == "PAID":
        return {
            "status": "already_paid",
            "invoice_id": str(invoice.id),
            "idempotent": True,
        }

    if invoice.status == "CANCELLED":
        raise BillingError(409, "Cancelled invoice received payment; manual reconciliation required")

    seller = (
        await db.execute(
            select(Seller)
            .where(Seller.id == invoice.seller_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
    ).scalar_one_or_none()
    if not seller:
        raise BillingError(404, "Invoice owner account not found")

    now = datetime.now(timezone.utc)
    invoice.status = "PAID"
    invoice.paid_at = now
    invoice.reviewed_at = now
    invoice.rejection_reason = None

    stripe_customer = session_obj.get("customer")
    if isinstance(stripe_customer, str) and stripe_customer.strip() and not seller.stripe_customer_id:
        seller.stripe_customer_id = stripe_customer.strip()[:128]

    _apply_subscription_upgrade(seller, invoice, now=now, reset_usage=True)
    await db.commit()

    return {
        "status": "paid",
        "invoice_id": str(invoice.id),
        "subscription_tier": seller.subscription_tier,
        "idempotent": False,
    }
