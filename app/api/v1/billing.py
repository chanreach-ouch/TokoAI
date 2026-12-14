"""SaaS subscription billing API routes (owner invoices, Stripe webhook, admin approval)."""

from __future__ import annotations

from typing import Literal
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_owner, get_superadmin
from app.core.db import get_db
from app.models.billing import SubscriptionInvoice
from app.models.seller import Seller
from app.models.shop import Shop
from app.services.billing import (
    approve_invoice,
    cancel_invoice,
    create_invoice,
    list_plans,
    process_stripe_webhook,
    reject_invoice,
    serialize_invoice,
    submit_bank_payment,
)

router = APIRouter()


class CreateInvoiceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    target_tier: Literal["STARTER", "PRO", "ENTERPRISE"]
    billing_months: StrictInt = Field(default=1, ge=1, le=12)
    payment_method: Literal["BAKONG_KHQR", "STRIPE"] = "BAKONG_KHQR"


class SubmitBankPaymentRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    bank_name: str = Field(..., min_length=1, max_length=80)
    payment_reference: str = Field(
        ...,
        min_length=1,
        max_length=128,
        pattern=r"^[A-Za-z0-9][A-Za-z0-9._:/-]*$",
    )
    merchant_note: str | None = Field(default=None, max_length=500)


class ApproveInvoiceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reset_usage: StrictBool = True


class RejectInvoiceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    reason: str = Field(..., min_length=1, max_length=500)


@router.get("/plans", summary="List SaaS subscription plans and current owner quota")
async def get_plans(
    owner_id: str = Depends(get_current_owner),
    db: AsyncSession = Depends(get_db),
):
    seller = (
        await db.execute(select(Seller).where(Seller.id == uuid.UUID(owner_id)))
    ).scalar_one_or_none()
    if not seller:
        raise HTTPException(status_code=404, detail="Seller not found")

    catalog = list_plans()
    return {
        **catalog,
        "current_subscription": {
            "subscription_tier": seller.subscription_tier,
            "ai_token_usage": seller.ai_token_usage,
            "ai_message_limit": seller.ai_message_limit,
            "subscription_expires_at": (
                seller.subscription_expires_at.isoformat()
                if seller.subscription_expires_at
                else None
            ),
        },
    }


@router.get("/invoices", summary="List subscription invoices for the authenticated owner")
async def list_owner_invoices(
    owner_id: str = Depends(get_current_owner),
    db: AsyncSession = Depends(get_db),
):
    owner_uuid = uuid.UUID(owner_id)
    invoices = (
        await db.execute(
            select(SubscriptionInvoice)
            .where(SubscriptionInvoice.seller_id == owner_uuid)
            .order_by(SubscriptionInvoice.created_at.desc())
        )
    ).scalars().all()
    return [serialize_invoice(inv) for inv in invoices]


@router.post("/invoices", summary="Create a Bakong KHQR or Stripe subscription invoice")
async def create_owner_invoice(
    req: CreateInvoiceRequest,
    owner_id: str = Depends(get_current_owner),
    db: AsyncSession = Depends(get_db),
):
    result = await create_invoice(
        db,
        owner_id=uuid.UUID(owner_id),
        target_tier=req.target_tier,
        billing_months=req.billing_months,
        payment_method=req.payment_method,
    )
    return {
        "invoice": serialize_invoice(result["invoice"]),
        "checkout_url": result["checkout_url"],
    }


@router.post(
    "/invoices/{invoice_id}/submit-payment",
    summary="Submit bank transfer reference for a Bakong KHQR subscription invoice",
)
async def submit_owner_bank_payment(
    invoice_id: uuid.UUID,
    req: SubmitBankPaymentRequest,
    owner_id: str = Depends(get_current_owner),
    db: AsyncSession = Depends(get_db),
):
    invoice = await submit_bank_payment(
        db,
        owner_id=uuid.UUID(owner_id),
        invoice_id=invoice_id,
        bank_name=req.bank_name,
        payment_reference=req.payment_reference,
        merchant_note=req.merchant_note,
    )
    return serialize_invoice(invoice)


@router.post(
    "/invoices/{invoice_id}/cancel",
    summary="Cancel an unpaid subscription invoice",
)
async def cancel_owner_invoice(
    invoice_id: uuid.UUID,
    owner_id: str = Depends(get_current_owner),
    db: AsyncSession = Depends(get_db),
):
    invoice = await cancel_invoice(
        db,
        owner_id=uuid.UUID(owner_id),
        invoice_id=invoice_id,
    )
    return serialize_invoice(invoice)


@router.post(
    "/stripe/webhook",
    summary="Verify and process Stripe checkout completion webhooks",
)
async def stripe_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    raw_body = await request.body()
    sig_header = request.headers.get("stripe-signature", "")
    return await process_stripe_webhook(db, raw_body=raw_body, sig_header=sig_header)


@router.get(
    "/admin/invoices",
    summary="List all platform subscription invoices for superadmin review",
)
async def list_admin_invoices(
    admin_id: str = Depends(get_superadmin),
    db: AsyncSession = Depends(get_db),
):
    invoices = (
        await db.execute(
            select(SubscriptionInvoice).order_by(SubscriptionInvoice.created_at.desc())
        )
    ).scalars().all()
    sellers = (await db.execute(select(Seller))).scalars().all()
    shops = (await db.execute(select(Shop))).scalars().all()

    seller_by_id = {s.id: s for s in sellers}
    shop_by_id = {sh.id: sh for sh in shops}
    shop_by_owner = {sh.owner_id: sh for sh in shops if sh.owner_id is not None}

    enriched = []
    for inv in invoices:
        seller = seller_by_id.get(inv.seller_id)
        shop = (
            shop_by_id.get(inv.shop_id)
            if inv.shop_id is not None
            else shop_by_owner.get(inv.seller_id)
        )
        reviewer = seller_by_id.get(inv.reviewed_by) if inv.reviewed_by else None
        enriched.append(
            serialize_invoice(
                inv,
                include_admin_fields=True,
                seller_email=seller.email if seller else None,
                shop_name=shop.name if shop else None,
                reviewer_email=reviewer.email if reviewer else None,
            )
        )
    return enriched


@router.post(
    "/admin/invoices/{invoice_id}/approve",
    summary="Approve a subscription invoice and atomically upgrade the merchant owner",
)
async def approve_admin_invoice(
    invoice_id: uuid.UUID,
    req: ApproveInvoiceRequest | None = None,
    admin_id: str = Depends(get_superadmin),
    db: AsyncSession = Depends(get_db),
):
    reset_usage = req.reset_usage if req is not None else True
    invoice, seller = await approve_invoice(
        db,
        admin_id=uuid.UUID(admin_id),
        invoice_id=invoice_id,
        reset_usage=reset_usage,
    )
    return {
        "invoice": serialize_invoice(invoice),
        "seller": {
            "id": str(seller.id),
            "email": seller.email,
            "subscription_tier": seller.subscription_tier,
            "ai_message_limit": seller.ai_message_limit,
            "ai_token_usage": seller.ai_token_usage,
            "subscription_expires_at": (
                seller.subscription_expires_at.isoformat()
                if seller.subscription_expires_at
                else None
            ),
        },
        "message": f"Approved {invoice.invoice_number} and upgraded {seller.email} to {seller.subscription_tier}.",
    }


@router.post(
    "/admin/invoices/{invoice_id}/reject",
    summary="Reject a submitted subscription invoice with a reason",
)
async def reject_admin_invoice(
    invoice_id: uuid.UUID,
    req: RejectInvoiceRequest,
    admin_id: str = Depends(get_superadmin),
    db: AsyncSession = Depends(get_db),
):
    invoice = await reject_invoice(
        db,
        admin_id=uuid.UUID(admin_id),
        invoice_id=invoice_id,
        reason=req.reason,
    )
    return {
        "invoice": serialize_invoice(invoice),
        "message": f"Rejected {invoice.invoice_number}.",
    }
