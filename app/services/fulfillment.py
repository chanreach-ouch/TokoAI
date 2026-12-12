"""Locked, idempotent merchant attestations; no invented provider contract."""

import asyncio
import hashlib
import json
import re
from datetime import datetime, timezone
from decimal import Decimal
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field, StrictBool
from sqlalchemy import Float, String, and_, cast, exists, func, or_, select
from sqlalchemy.exc import IntegrityError

from app.core.tenancy import lock_operating_shop
from app.integrations.logistics import CarrierResult, DisabledCarrierAdapter
from app.models import (
    CODCollection,
    Customer,
    FulfillmentAction,
    Order,
    PaymentTransaction,
    Shipment,
    User,
)
from app.services.orders import OrderError, money
from app.services.payments import PaymentError, require_settled_payment, SETTLED_STATUS


class FulfillmentCommand(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    action: Literal[
        "prepare", "dispatch", "deliver", "fail", "request_carrier", "collect_cod"
    ]
    carrier: Literal["MANUAL", "J&T", "VET"] = "MANUAL"
    tracking_number: str | None = Field(
        default=None,
        min_length=1,
        max_length=128,
        pattern=r"^[A-Za-z0-9][A-Za-z0-9 ._/-]*$",
    )
    note: str = Field(min_length=1, max_length=500)
    handover_confirmed: StrictBool = False
    delivery_confirmed: StrictBool = False
    funds_received: StrictBool = False
    amount: Decimal | None = Field(
        default=None, gt=0, max_digits=10, decimal_places=2, allow_inf_nan=False
    )
    currency: Literal["USD"] = "USD"
    collection_reference: str | None = Field(
        default=None,
        min_length=1,
        max_length=128,
        pattern=r"^[A-Za-z0-9][A-Za-z0-9._:/-]*$",
    )


def now():
    return datetime.now(timezone.utc)


def valid_payment(order, payment):
    data = payment.raw_payload or {}
    try:
        amount_matches = money(payment.amount_usd) == money(order.total_amount_usd)
    except OrderError:
        return False
    return (
        payment.status == SETTLED_STATUS
        and amount_matches
        and data.get("source") == "OWNER_ATTESTATION"
        and data.get("currency") == "USD"
        and data.get("buyer_id") == order.user_id
    )


def payment_state(order, payments, collection):
    if order.payment_method == "COD":
        return (
            "OWNER_ATTESTED_COD"
            if collection and collection.amount_usd == order.total_amount_usd
            else "UNCOLLECTED"
        )
    settled = [p for p in payments if p.status == SETTLED_STATUS]
    return (
        "OWNER_ATTESTED_KHQR"
        if len(settled) == 1 and valid_payment(order, settled[0])
        else "UNVERIFIED"
        if payments or order.status in {"PAID", "SHIPPED"}
        else "UNPAID"
    )


def settled_orders_clause(shop_id):
    """Financial reports use evidence, never CONFIRMED/SHIPPED status strings."""
    bank = exists(
        select(PaymentTransaction.id).where(
            PaymentTransaction.shop_id == shop_id,
            PaymentTransaction.order_id == Order.id,
            PaymentTransaction.status == SETTLED_STATUS,
            PaymentTransaction.amount_usd > 0,
            PaymentTransaction.amount_usd == cast(Order.total_amount_usd, Float),
            PaymentTransaction.raw_payload["source"].as_string() == "OWNER_ATTESTATION",
            PaymentTransaction.raw_payload["currency"].as_string() == "USD",
            PaymentTransaction.raw_payload["buyer_id"].as_string()
            == cast(Order.user_id, String),
        )
    )
    bank_count = (
        select(func.count(PaymentTransaction.id))
        .where(
            PaymentTransaction.shop_id == shop_id,
            PaymentTransaction.order_id == Order.id,
            PaymentTransaction.status == SETTLED_STATUS,
        )
        .scalar_subquery()
    )
    cod = exists(
        select(CODCollection.id).where(
            CODCollection.shop_id == shop_id,
            CODCollection.order_id == Order.id,
            CODCollection.amount_usd == Order.total_amount_usd,
            CODCollection.source == "OWNER_ATTESTATION",
            CODCollection.currency == "USD",
        )
    )
    return and_(
        Order.shop_id == shop_id,
        Order.status != "CANCELLED",
        or_(
            and_(Order.payment_method == "KHQR", bank, bank_count == 1),
            and_(Order.payment_method == "COD", cod),
        ),
    )


async def order_views(session, shop_id, orders):
    ids = [o.id for o in orders]
    if not ids:
        return []
    shipments = (
        (
            await session.execute(
                select(Shipment).where(
                    Shipment.shop_id == shop_id, Shipment.order_id.in_(ids)
                )
            )
        )
        .scalars()
        .all()
    )
    collections = (
        (
            await session.execute(
                select(CODCollection).where(
                    CODCollection.shop_id == shop_id, CODCollection.order_id.in_(ids)
                )
            )
        )
        .scalars()
        .all()
    )
    payments = (
        (
            await session.execute(
                select(PaymentTransaction).where(
                    PaymentTransaction.shop_id == shop_id,
                    PaymentTransaction.order_id.in_(ids),
                )
            )
        )
        .scalars()
        .all()
    )
    parcel_map, cod_map = (
        {s.order_id: s for s in shipments},
        {c.order_id: c for c in collections},
    )
    output = []
    for order in orders:
        parcel, collection = parcel_map.get(order.id), cod_map.get(order.id)
        data = {
            column.name: getattr(order, column.name)
            for column in Order.__table__.columns
        }
        data.update(
            order_status=order.order_state,
            payment_status=payment_state(
                order, [p for p in payments if p.order_id == order.id], collection
            ),
            shipment_status=parcel.status
            if parcel
            else "LEGACY_UNKNOWN"
            if order.tracking_number or order.waybill_url or order.status == "SHIPPED"
            else "NONE",
            cod_status=("OWNER_ATTESTED" if collection else "UNCOLLECTED")
            if order.payment_method == "COD"
            else "NOT_APPLICABLE",
            carrier_enabled=False,
            shipment=None
            if not parcel
            else {
                "id": str(parcel.id),
                "status": parcel.status,
                "mode": parcel.mode,
                "carrier": parcel.carrier,
                "tracking_number": parcel.tracking_number,
                "tracking_source": "MERCHANT_ENTERED"
                if parcel.tracking_number
                else None,
                "provider_verified": False,
                "error_code": parcel.error_code,
                "dispatched_at": parcel.dispatched_at,
                "delivered_at": parcel.delivered_at,
            },
        )
        # Retained legacy links are evidence only. Never use them as a new label.
        data["legacy_shipping_unverified"] = bool(
            order.tracking_number or order.waybill_url or order.logistics_provider
        )
        output.append(data)
    return output


async def eligible(session, order):
    item = order.items or {}
    if order.status not in {"PENDING", "CONFIRMED", "PAID"} or order.stock_released:
        raise HTTPException(409, "This order cannot enter fulfillment")
    if (
        not order.action_key
        or not order.request_fingerprint
        or item.get("inventory_version") != 1
        or type(item.get("qty")) is not int
        or item["qty"] <= 0
    ):
        raise HTTPException(
            409,
            "Legacy or invalid reservation requires reconciliation before fulfillment",
        )
    if order.tracking_number or order.waybill_url or order.logistics_provider:
        raise HTTPException(
            409,
            "Legacy shipping evidence requires review; no replacement shipment will be created",
        )
    if (
        not re.fullmatch(r"0[1-9][0-9]{7,8}", order.customer_phone or "")
        or len((order.delivery_address or "").strip()) < 5
    ):
        raise HTTPException(409, "Real buyer phone and delivery address are required")
    if order.payment_method == "COD":
        if order.status != "CONFIRMED":
            raise HTTPException(
                409, "Confirm the COD order before preparing fulfillment"
            )
    elif order.payment_method == "KHQR":
        await require_settled_payment(session, order)
    else:
        raise HTTPException(409, "Unsupported payment method")


async def collect_cod(session, shop, actor, order, parcel, command):
    if (
        order.payment_method != "COD"
        or parcel.status != "DELIVERED"
        or not command.funds_received
    ):
        raise HTTPException(
            409, "COD collection requires delivered goods and explicit receipt of funds"
        )
    if (
        command.amount != money(order.total_amount_usd)
        or not command.collection_reference
    ):
        raise HTTPException(
            409,
            "Confirm the exact full USD amount and a per-parcel collection reference",
        )
    previous = (
        await session.execute(
            select(CODCollection).where(
                CODCollection.shop_id == shop.id, CODCollection.order_id == order.id
            )
        )
    ).scalar_one_or_none()
    if previous:
        if (
            previous.reference != command.collection_reference
            or previous.amount_usd != command.amount
        ):
            raise HTTPException(
                409,
                "COD is already collected; reconciliation is required for different evidence",
            )
        return
    buyer = (
        await session.execute(
            select(User).where(User.id == order.user_id, User.shop_id == shop.id)
        )
    ).scalar_one_or_none()
    if not buyer or buyer.channel not in {"tiktok", "messenger", "instagram", "telegram"}:
        raise HTTPException(409, "Buyer identity requires reconciliation")
    customer = (
        await session.execute(
            select(Customer)
            .where(
                Customer.shop_id == shop.id,
                Customer.platform_source == buyer.channel,
                Customer.platform_id == buyer.tiktok_open_id,
            )
            .with_for_update()
            .execution_options(populate_existing=True)
        )
    ).scalar_one_or_none()
    if not customer or buyer.customer_id not in {None, customer.id}:
        raise HTTPException(409, "Customer attribution requires reconciliation")
    buyer.customer_id = customer.id
    session.add(
        CODCollection(
            shop_id=shop.id,
            order_id=order.id,
            shipment_id=parcel.id,
            actor_id=actor.id,
            carrier=parcel.carrier,
            reference=command.collection_reference,
            amount_usd=command.amount,
            currency="USD",
            source="OWNER_ATTESTATION",
        )
    )
    await (
        session.flush()
    )  # Unique reference conflict must roll back every financial effect.
    customer.lifetime_value_usd = float(
        Decimal(str(customer.lifetime_value_usd or 0)) + command.amount
    )
    customer.buyer_tier = (
        "VIP"
        if customer.lifetime_value_usd >= 100 or (customer.total_orders or 0) >= 3
        else "RETURNING"
    )


async def execute(
    session,
    *,
    actor_id,
    order_id,
    command_id,
    command,
    token_version=None,
    adapter=None,
):
    digest = hashlib.sha256(
        json.dumps([order_id, command.model_dump(mode="json")], sort_keys=True).encode()
    ).hexdigest()
    try:
        async with session.begin():
            shop, actor = await lock_operating_shop(
                session,
                actor_id,
                owner_only=command.action == "collect_cod",
                token_version=token_version,
            )
            order = (
                await session.execute(
                    select(Order)
                    .where(Order.shop_id == shop.id, Order.id == order_id)
                    .with_for_update()
                    .execution_options(populate_existing=True)
                )
            ).scalar_one_or_none()
            if not order:
                raise HTTPException(404, "Order not found")
            prior = (
                await session.execute(
                    select(FulfillmentAction).where(
                        FulfillmentAction.shop_id == shop.id,
                        FulfillmentAction.command_id == command_id,
                    )
                )
            ).scalar_one_or_none()
            if prior:
                if (
                    prior.order_id != order_id
                    or prior.request_hash != digest
                    or prior.actor_id != actor.id
                ):
                    raise HTTPException(
                        409,
                        "Fulfillment request ID already used for a different command",
                    )
                return {**prior.result, "idempotent": True}
            parcel = (
                await session.execute(
                    select(Shipment)
                    .where(Shipment.shop_id == shop.id, Shipment.order_id == order_id)
                    .with_for_update()
                    .execution_options(populate_existing=True)
                )
            ).scalar_one_or_none()
            if command.action in {"prepare", "request_carrier"}:
                await eligible(session, order)
                if parcel and (
                    parcel.status != "FAILED"
                    or parcel.dispatched_at
                    or parcel.error_code
                    not in {
                        "carrier_disabled",
                        "rate_limited",
                        "unavailable",
                        "invalid_request",
                        "manual_preparation_failed",
                    }
                ):
                    raise HTTPException(
                        409,
                        "An existing shipment cannot be replaced or silently retried",
                    )
                if not parcel:
                    parcel = Shipment(
                        shop_id=shop.id,
                        order_id=order.id,
                        status="PREPARED",
                        mode="MANUAL",
                        carrier=command.carrier,
                    )
                    session.add(parcel)
                parcel.carrier, parcel.tracking_number = (
                    command.carrier,
                    command.tracking_number,
                )
                if command.action == "prepare":
                    parcel.status, parcel.mode, parcel.error_code = (
                        "PREPARED",
                        "MANUAL",
                        None,
                    )
                    parcel.prepared_at, order.order_state = now(), "CONFIRMED"
                else:
                    if command.carrier == "MANUAL":
                        raise HTTPException(
                            422, "Choose J&T or VET for a carrier booking request"
                        )
                    try:
                        async with asyncio.timeout(10):
                            outcome = (
                                await (adapter or DisabledCarrierAdapter()).book(
                                    shop_id=shop.id,
                                    order_id=order.id,
                                    carrier=command.carrier,
                                    command_id=str(command_id),
                                )
                            ).validated()
                    except Exception:
                        outcome = CarrierResult("ambiguous", "booking_outcome_unknown")
                    parcel.mode, parcel.error_code, parcel.tracking_number = (
                        "PROVIDER_DISABLED",
                        outcome.code,
                        None,
                    )
                    parcel.status = (
                        "REVIEW_REQUIRED" if outcome.kind == "ambiguous" else "FAILED"
                    )
            else:
                if (
                    not parcel
                    or parcel.mode != "MANUAL"
                    or order.status == "CANCELLED"
                    or order.stock_released
                ):
                    raise HTTPException(409, "A current manual shipment is required")
                if command.action == "dispatch":
                    if parcel.status != "PREPARED" or not command.handover_confirmed:
                        raise HTTPException(
                            409,
                            "Dispatch requires a prepared parcel and explicit physical handover",
                        )
                    await eligible(session, order)
                    parcel.status, parcel.dispatched_at, order.status = (
                        "DISPATCHED",
                        now(),
                        "SHIPPED",
                    )
                elif command.action == "deliver":
                    if parcel.status != "DISPATCHED" or not command.delivery_confirmed:
                        raise HTTPException(
                            409,
                            "Delivery requires a dispatched parcel and explicit delivery evidence",
                        )
                    parcel.status, parcel.delivered_at = "DELIVERED", now()
                elif command.action == "fail":
                    if parcel.status not in {"PREPARED", "DISPATCHED"}:
                        raise HTTPException(
                            409, "Failure cannot replace this shipment state"
                        )
                    parcel.status = (
                        "REVIEW_REQUIRED" if parcel.dispatched_at else "FAILED"
                    )
                    parcel.error_code = (
                        "manual_delivery_outcome_unknown"
                        if parcel.dispatched_at
                        else "manual_preparation_failed"
                    )
                else:
                    await collect_cod(session, shop, actor, order, parcel, command)
            await session.flush()
            view = (await order_views(session, shop.id, [order]))[0]
            result = {
                "order_id": order.id,
                "shipment_id": str(parcel.id),
                "shipment_status": parcel.status,
                "mode": parcel.mode,
                "order_status": order.order_state,
                "payment_status": view["payment_status"],
                "cod_status": view["cod_status"],
                "error_code": parcel.error_code,
                "carrier_enabled": False,
                "provider_verified": False,
                "idempotent": False,
            }
            session.add(
                FulfillmentAction(
                    shop_id=shop.id,
                    order_id=order.id,
                    shipment_id=parcel.id,
                    actor_id=actor.id,
                    command_id=command_id,
                    request_hash=digest,
                    action=command.action,
                    evidence=command.model_dump(mode="json"),
                    result=result,
                )
            )
            return result
    except IntegrityError as exc:
        raise HTTPException(
            409, "Fulfillment or collection reference conflicts with an existing record"
        ) from exc
    except (OrderError, PaymentError) as exc:
        raise HTTPException(409, str(exc)) from exc
