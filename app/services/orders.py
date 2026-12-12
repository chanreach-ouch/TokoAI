"""Deterministic checkout and cancellation. All effects share the caller's transaction."""

import copy
from decimal import Decimal, InvalidOperation
import hashlib
import json
import re
from typing import Annotated, Literal
import uuid

from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.agent.tools.address_parser import MAJOR_PROVINCES, PHNOM_PENH_DISTRICTS, REMOTE_PROVINCES
from app.agent.tools.khqr_generator import generate_khqr_payload
from app.core.tenancy import account, authorized_shop, lock_operating_shop
from app.models import Conversation, Customer, Order, PaymentTransaction, Product, Shop, User


class OrderError(ValueError):
    pass


class Checkout(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    sku: Annotated[str, Field(min_length=1, max_length=128)]
    quantity: Annotated[int, Field(strict=True, ge=1, le=100)]
    payment_method: Literal["KHQR", "COD"] = "KHQR"
    customer_phone: Annotated[str, Field(min_length=8, max_length=32)]
    delivery_address: Annotated[str, Field(min_length=5, max_length=1000)]
    delivery_city: Annotated[str, Field(min_length=2, max_length=100)]
    size: str | None = None
    color: str | None = None
    variant_options: dict[str, str] | None = None
    variant_sku: str | None = None
    expected_unit_price: Annotated[Decimal | None, Field(gt=0, decimal_places=2, allow_inf_nan=False)] = None

    @field_validator("customer_phone")
    @classmethod
    def phone(cls, value):
        value = re.sub(r"[\s-]", "", value)
        if value.startswith("+855"):
            value = "0" + value[4:]
        if not re.fullmatch(r"0[1-9][0-9]{7,8}", value):
            raise ValueError("A valid Cambodian phone number is required")
        return value


def money(value):
    try:
        amount = Decimal(str(value))
        valid = amount.is_finite() and 0 < amount <= Decimal("99999999.99") and amount == amount.quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError, TypeError):
        valid = False
    if not valid:
        raise OrderError("Invalid catalog price; merchant reconciliation required")
    return amount


def delivery_fee(city):
    text = city.lower()
    def matches(aliases):
        return any(re.search(r"(?<!\w)" + re.escape(a.lower()) + r"(?!\w)", text) for a in aliases)
    if matches(REMOTE_PROVINCES):
        return Decimal("3.00")
    if matches(MAJOR_PROVINCES):
        return Decimal("2.50")
    if matches(PHNOM_PENH_DISTRICTS):
        return Decimal("1.50")
    raise OrderError("A supported delivery city/province must be specified")


def variant_identity(variant):
    if not isinstance(variant, dict):
        raise OrderError("Invalid variant catalog")
    return {k: str(v).strip().casefold() for k, v in variant.items() if k != "stock" and v is not None}


def choose_variant(product, request):
    variants = copy.deepcopy(product.variants or [])
    selectors = {k: v.casefold() for k, v in (request.variant_options or {}).items()}
    for key, value in [("size", request.size), ("color", request.color), ("sku", request.variant_sku)]:
        if value:
            normalized = value.strip().casefold()
            if key in selectors and selectors[key] != normalized:
                raise OrderError("Conflicting variant selections")
            selectors[key] = normalized
    if not isinstance(variants, list):
        raise OrderError("Invalid variant catalog")
    if not variants:
        if selectors:
            raise OrderError("This product has no matching variant")
        return variants, None
    identities = [variant_identity(v) for v in variants]
    if len({json.dumps(i, sort_keys=True) for i in identities}) != len(identities):
        raise OrderError("Ambiguous variant catalog; merchant must reconcile it")
    matched = [i for i, identity in enumerate(identities) if selectors and all(identity.get(k) == v for k, v in selectors.items())]
    if len(matched) != 1:
        raise OrderError("Select one exact available variant")
    index = matched[0]
    stock = variants[index].get("stock")
    if type(stock) is not int or stock < request.quantity:
        raise OrderError("Selected variant is unavailable or out of stock")
    return variants, index


async def create_order(session, *, shop_id, buyer_platform_id, action_key, request: Checkout, channel="tiktok", policy_ticket=None):
    if not re.fullmatch(r"[A-Za-z0-9:_-]{1,128}", action_key or ""):
        raise OrderError("A trusted checkout action ID is required")
    if not buyer_platform_id or len(buyer_platform_id) > 256:
        raise OrderError("Invalid buyer identity")
    from app.integrations.messaging.contracts import CHANNELS
    if channel not in CHANNELS:
        raise OrderError("Unsupported checkout channel")
    identity = {"buyer": buyer_platform_id, **request.model_dump(mode="json")}
    fingerprint = hashlib.sha256(json.dumps({"channel": channel, **identity}, sort_keys=True).encode()).hexdigest()
    try:
        async with session.begin():
            initial = (await session.execute(select(Shop).where(Shop.id == shop_id))).scalar_one_or_none()
            if not initial or not initial.owner_id:
                raise OrderError("Shop is unavailable")
            shop = await authorized_shop(session, initial.owner_id, shop_id, owner_only=True, lock=True)
            owner = await account(session, shop.owner_id, owner_only=True)
            convs = (await session.execute(select(Conversation).where(
                Conversation.seller_id == shop.owner_id, Conversation.shop_id == shop.id, Conversation.channel == channel,
                Conversation.customer_platform_id == buyer_platform_id,
            ).with_for_update().execution_options(populate_existing=True))).scalars().all()
            if len(convs) != 1 or convs[0].is_human_takeover:
                raise OrderError("Checkout requires an active unpaused conversation")
            from app.services.channels import require_connection
            from app.integrations.messaging.contracts import ProviderError
            try:
                await require_connection(session, convs[0], check_reply_window=True)
            except ProviderError:
                raise OrderError("Checkout channel is unavailable") from None
            if not owner.ai_enabled:
                raise OrderError("Shop automation is paused")
            if policy_ticket is not None:
                from app.services.automation import policy
                await policy(session, shop.id, buyer_platform_id, channel, lock=True, expected=policy_ticket)
            if owner.ai_trust_mode != "AUTOPILOT":
                raise OrderError("This shop requires merchant approval before creating orders")
            existing = (await session.execute(select(Order).where(
                Order.shop_id == shop.id, Order.action_key == action_key,
            ))).scalar_one_or_none()
            if existing:
                legacy_hash = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
                legacy_user = (await session.execute(select(User.id).where(User.id == existing.user_id,
                    User.shop_id == shop.id, User.channel == channel, User.tiktok_open_id == buyer_platform_id))).scalar_one_or_none()
                compatible_legacy = channel == "tiktok" and legacy_user is not None and existing.request_fingerprint == legacy_hash
                if legacy_user is None:
                    raise OrderError("Checkout action belongs to a different qualified buyer")
                if existing.request_fingerprint != fingerprint and not compatible_legacy:
                    raise OrderError("Checkout action was already used with different details")
                if existing.stock_released or existing.status == "CANCELLED":
                    raise OrderError("Cancelled checkout action cannot be reused")
                return existing
            products = (await session.execute(select(Product).where(
                Product.seller_id == shop.owner_id, Product.sku == request.sku,
            ).with_for_update().execution_options(populate_existing=True))).scalars().all()
            if len(products) != 1:
                raise OrderError("SKU is missing or ambiguous; select an exact catalog SKU")
            product = products[0]
            price = money(product.price)
            if request.expected_unit_price is not None and request.expected_unit_price != price:
                raise OrderError("Requested price differs from the authorized catalog price")
            conv = convs[0]
            if conv.bargain_pending_product_id == product.id and conv.last_bargain_at and conv.bargain_offered_price is not None and Decimal(str(conv.bargain_offered_price)) < price:
                raise OrderError("Negotiated prices require a validated merchant quote before checkout")
            if type(product.stock) is not int or product.stock < request.quantity:
                raise OrderError("Product is out of stock")
            variants, index = choose_variant(product, request)
            fee = delivery_fee(request.delivery_city)
            total = price * request.quantity + fee
            if total > Decimal("99999999.99"):
                raise OrderError("Order total exceeds the supported limit")
            if request.payment_method == "KHQR" and not shop.bakong_merchant_id:
                raise OrderError("Shop merchant account is not configured")
            try:
                qr = generate_khqr_payload(float(total), merchant_id=shop.bakong_merchant_id, account_name=shop.name) if request.payment_method == "KHQR" else None
            except ValueError as exc:
                raise OrderError("Invalid merchant QR configuration") from exc
            users = (await session.execute(select(User).where(
                User.shop_id == shop.id, User.channel == channel, User.tiktok_open_id == buyer_platform_id,
            ))).scalars().all()
            customers = (await session.execute(select(Customer).where(
                Customer.shop_id == shop.id, Customer.platform_source == channel, Customer.platform_id == buyer_platform_id,
            ).with_for_update().execution_options(populate_existing=True))).scalars().all()
            if len(users) > 1 or len(customers) != 1:
                raise OrderError("Buyer identity requires reconciliation")
            user = users[0] if users else User(shop_id=shop.id, channel=channel, tiktok_open_id=buyer_platform_id)
            if user.customer_id is not None and user.customer_id != customers[0].id:
                raise OrderError("Buyer CRM link requires reconciliation")
            user.customer_id = customers[0].id
            if not users:
                session.add(user)
            user.phone_number, user.delivery_address = request.customer_phone, request.delivery_address
            await session.flush()
            selected = variant_identity(variants[index]) if index is not None else None
            product.stock -= request.quantity
            if index is not None:
                variants[index]["stock"] -= request.quantity
                product.variants = variants
            order = Order(
                shop_id=shop.id, user_id=user.id, action_key=action_key, request_fingerprint=fingerprint,
                stock_released=False, status="PENDING", payment_method=request.payment_method,
                total_amount_usd=total, delivery_fee_usd=fee, customer_phone=request.customer_phone,
                delivery_address=request.delivery_address, khqr_string=qr,
                items={"inventory_version": 1, "product_id": str(product.id), "variant": selected,
                       "sku": product.sku, "name": product.name, "qty": request.quantity,
                       "unit_price": str(price), "size": request.size, "color": request.color},
            )
            session.add(order)
            customer = customers[0]
            customer.phone, customer.shipping_address = request.customer_phone, request.delivery_address
            customer.total_orders = (customer.total_orders or 0) + 1
            customer.last_purchased_skus = list(dict.fromkeys([*(customer.last_purchased_skus or []), product.sku]))
            if request.size:
                customer.preferred_sizes_variants = {**(customer.preferred_sizes_variants or {}), "preferred_size": request.size}
            await session.flush()
            return order
    except IntegrityError as exc:
        raise OrderError("Checkout conflicts with an existing action or buyer identity") from exc


async def change_order_status(session, *, actor_id, order_id, status, token_version=None):
    async with session.begin():
        shop, _ = await lock_operating_shop(session, actor_id, token_version=token_version)
        order = (await session.execute(select(Order).where(
            Order.id == order_id, Order.shop_id == shop.id,
        ).with_for_update().execution_options(populate_existing=True))).scalar_one_or_none()
        if not order:
            raise OrderError("Order not found in this shop")
        if status not in {"PENDING", "CONFIRMED", "CANCELLED"}:
            raise OrderError("Unsupported order transition")
        if order.status == status:
            return order
        if status == "CONFIRMED":
            if order.status != "PENDING" or order.payment_method != "COD":
                raise OrderError("Only pending COD orders can be confirmed by this action")
            order.status = status
            order.order_state = "CONFIRMED"
            return order
        if status != "CANCELLED" or order.status not in {"PENDING", "PENDING_FOLLOWED_UP", "CONFIRMED"}:
            raise OrderError("Order cannot be reopened or transitioned from its current state")
        from app.models import Shipment, CODCollection
        shipment = (await session.execute(select(Shipment).where(Shipment.shop_id == shop.id,
            Shipment.order_id == order.id).with_for_update())).scalar_one_or_none()
        collection = (await session.execute(select(CODCollection.id).where(CODCollection.shop_id == shop.id,
            CODCollection.order_id == order.id))).scalar_one_or_none()
        if collection or order.tracking_number or order.waybill_url or order.logistics_provider or (shipment and (
                shipment.dispatched_at or shipment.status not in {"PREPARED", "FAILED"})):
            raise OrderError("Dispatched, uncertain or legacy fulfillment requires return/refund reconciliation")
        payments = (await session.execute(select(PaymentTransaction).where(
            PaymentTransaction.shop_id == shop.id, PaymentTransaction.order_id == order.id,
            PaymentTransaction.status.in_(["MANUALLY_CONFIRMED", "VERIFIED"]),
        ))).scalars().all()
        if payments:
            raise OrderError("Settled orders require a separate refund/reconciliation workflow")
        item = order.items or {}
        qty = item.get("qty")
        if item.get("inventory_version") != 1 or type(qty) is not int or qty <= 0 or order.stock_released:
            raise OrderError("Legacy or invalid reservation requires manual reconciliation")
        try:
            product_id = uuid.UUID(item["product_id"])
        except (ValueError, KeyError, TypeError) as exc:
            raise OrderError("Invalid reservation identity") from exc
        product = (await session.execute(select(Product).where(
            Product.id == product_id, Product.seller_id == shop.owner_id,
        ).with_for_update().execution_options(populate_existing=True))).scalar_one_or_none()
        if not product or type(product.stock) is not int or product.stock < 0:
            raise OrderError("Reserved product requires reconciliation")
        variants = copy.deepcopy(product.variants or [])
        if item.get("variant") is not None:
            indexes = [i for i, v in enumerate(variants) if variant_identity(v) == item["variant"]]
            if len(indexes) != 1 or type(variants[indexes[0]].get("stock")) is not int or variants[indexes[0]]["stock"] < 0:
                raise OrderError("Reserved variant requires reconciliation")
            variants[indexes[0]]["stock"] += qty
            product.variants = variants
        elif variants:
            raise OrderError("Reservation does not identify the current variants")
        product.stock += qty
        order.stock_released, order.status = True, "CANCELLED"
        order.order_state = "CANCELLED"
        if shipment:
            shipment.status = "CANCELLED"
        return order
