"""Read-only merchant reports from tenant-qualified receipt and turn evidence."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import String, case, cast, exists, func, literal, select, union_all
from sqlalchemy.orm import aliased

from app.models import CODCollection, Conversation, Customer, InboundTurn, Order, PaymentTransaction, Product, Seller, User
from app.services.fulfillment import settled_orders_clause
from app.services.payments import SETTLED_STATUS

KH_TIME = timezone(timedelta(hours=7))


def receipt_rows(shop_id):
    """A legacy PAID string or OCR result never becomes financial evidence.

    Attribution means AI-assisted checkout, not a delivered automated reply.
    Unknown provenance stays unattributed rather than being called human sales.
    """
    assisted = exists(select(InboundTurn.id).join(User, User.id == Order.user_id).where(
        InboundTurn.shop_id == shop_id, User.shop_id == shop_id,
        InboundTurn.channel == User.channel, InboundTurn.buyer_id == User.tiktok_open_id,
        InboundTurn.generation_started.is_(True), InboundTurn.trust_mode == "AUTOPILOT",
        Order.action_key == literal("turn:") + func.replace(cast(InboundTurn.id, String), "-", ""),
    )).correlate(Order)
    common = [Order.id.label("order_id"), Order.user_id.label("user_id"),
              Order.total_amount_usd.label("amount_usd"), assisted.label("ai_assisted")]
    bank_receipt, cod_receipt = aliased(PaymentTransaction), aliased(CODCollection)
    bank = select(*common, bank_receipt.created_at.label("received_at"),
        bank_receipt.bank_ref_id.label("reference"), literal("OWNER_ATTESTED_KHQR").label("source"),
    ).join(bank_receipt, bank_receipt.order_id == Order.id).where(
        Order.shop_id == shop_id, bank_receipt.shop_id == shop_id,
        bank_receipt.status == SETTLED_STATUS, Order.payment_method == "KHQR",
        settled_orders_clause(shop_id),
    )
    cod = select(*common, cod_receipt.created_at.label("received_at"),
        cod_receipt.reference.label("reference"), literal("OWNER_ATTESTED_COD").label("source"),
    ).join(cod_receipt, cod_receipt.order_id == Order.id).where(
        Order.shop_id == shop_id, cod_receipt.shop_id == shop_id,
        Order.payment_method == "COD", settled_orders_clause(shop_id),
    )
    return union_all(bank, cod).cte("merchant_receipts")


async def merchant_summary(session, shop, *, now=None):
    now = now or datetime.now(timezone.utc)
    receipts = receipt_rows(shop.id)
    fields = receipts.c
    aggregate = (await session.execute(select(
        func.coalesce(func.sum(fields.amount_usd), 0).label("funds"), func.count().label("count"),
        func.coalesce(func.sum(case((fields.ai_assisted, fields.amount_usd), else_=0)), 0).label("ai_funds"),
        func.count().filter(fields.ai_assisted).label("ai_count"),
        func.count().filter(fields.source == "OWNER_ATTESTED_KHQR").label("bank_count"),
        func.count().filter(fields.source == "OWNER_ATTESTED_COD").label("cod_count"),
    ).select_from(receipts).where(fields.received_at <= now))).mappings().one()
    order_counts = (await session.execute(select(
        func.count().label("total"),
        func.count().filter(Order.order_state.in_(["PENDING", "CONFIRMED"]), ~settled_orders_clause(shop.id)).label("pending"),
        func.count().filter(Order.payment_method == "COD", Order.status != "CANCELLED", ~settled_orders_clause(shop.id)).label("cod"),
        func.count().filter(Order.order_state == "LEGACY_UNKNOWN").label("legacy"),
    ).select_from(Order).where(Order.shop_id == shop.id))).mappings().one()
    owner = (await session.execute(select(Seller).where(Seller.id == shop.owner_id))).scalar_one()
    chats = (await session.execute(select(func.count()).select_from(Conversation).where(
        Conversation.shop_id == shop.id, Conversation.seller_id == shop.owner_id))).scalar_one()
    products = (await session.execute(select(func.count()).select_from(Product).where(Product.seller_id == shop.owner_id))).scalar_one()
    customers = (await session.execute(select(func.count()).select_from(Customer).where(Customer.shop_id == shop.id))).scalar_one()
    today = now.astimezone(KH_TIME).date()
    first_day = today - timedelta(days=29)
    start = datetime.combine(first_day, datetime.min.time(), tzinfo=KH_TIME)
    local_day = func.date(func.timezone("Asia/Phnom_Penh", fields.received_at))
    daily = (await session.execute(select(local_day.label("day"),
        func.sum(fields.amount_usd).label("total"),
        func.sum(case((fields.ai_assisted, fields.amount_usd), else_=0)).label("ai"),
    ).where(fields.received_at >= start, fields.received_at <= now).group_by(local_day))).mappings().all()
    days = {row["day"]: row for row in daily}
    series = []
    for offset in range(30):
        day = first_day + timedelta(days=offset)
        row = days.get(day)
        total, ai = (row["total"], row["ai"]) if row else (Decimal(0), Decimal(0))
        series.append({"date": day.isoformat(), "attested_usd": float(total),
                       "ai_assisted_usd": float(ai), "unattributed_usd": float(total - ai)})
    return {
        "as_of": now.isoformat(), "timezone": "Asia/Phnom_Penh", "evidence": "OWNER_ATTESTATION",
        "total_sales_usd": float(aggregate["funds"]), "total_sales_khr": round(aggregate["funds"] * 4100),
        "display_khr_per_usd": 4100, "exchange_rate_verified": False,
        "paid_orders": aggregate["count"], "total_orders": order_counts["total"],
        "pending_orders": order_counts["pending"], "cod_uncollected_orders": order_counts["cod"],
        "legacy_orders": order_counts["legacy"], "owner_attested_bank_receipts": aggregate["bank_count"],
        "owner_attested_cod_receipts": aggregate["cod_count"], "bank_verified_receipts": 0,
        "ai_assisted_receipts": aggregate["ai_count"], "ai_assisted_sales_usd": float(aggregate["ai_funds"]),
        "total_chats": chats, "total_products": products, "total_customers": customers,
        "conversion_rate_pct": None,  # No reliable conversation-to-order funnel is recorded.
        # Legacy field remains an alias for message quota, never model token telemetry.
        "tokens_used": owner.ai_token_usage, "ai_messages_used": owner.ai_token_usage,
        "ai_message_limit": owner.ai_message_limit, "ai_enabled": owner.ai_enabled,
        "ai_trust_mode": owner.ai_trust_mode, "subscription_tier": owner.subscription_tier,
        "daily_receipts": series,
        "attribution_note": "AI-assisted requires a matching tenant/channel/buyer generation turn. Other receipts have unknown provenance.",
    }


async def payment_report(session, shop, *, skip=0, limit=50, now=None):
    now = now or datetime.now(timezone.utc)
    receipts = receipt_rows(shop.id)
    rows = (await session.execute(select(receipts).where(receipts.c.received_at <= now)
        .order_by(receipts.c.received_at.desc(), receipts.c.order_id.desc()).offset(skip).limit(limit))).mappings().all()
    return {"summary": await merchant_summary(session, shop, now=now), "data": [dict(row) for row in rows]}


async def business_intelligence(session, shop):
    now = datetime.now(timezone.utc)
    receipts = receipt_rows(shop.id)
    rows = (await session.execute(select(Order.items, receipts.c.received_at, receipts.c.amount_usd)
        .join(receipts, receipts.c.order_id == Order.id).where(Order.shop_id == shop.id,
            receipts.c.received_at >= now - timedelta(days=30), receipts.c.received_at <= now))).all()
    products = (await session.execute(select(Product).where(Product.seller_id == shop.owner_id))).scalars().all()
    product_ids = {str(product.id) for product in products}
    sold, week = {}, {}
    funds = Decimal(0)
    unassigned = 0
    for items, received_at, amount in rows:
        funds += amount
        product_id = items.get("product_id") if isinstance(items, dict) else None
        qty = items.get("qty") if isinstance(items, dict) else None
        if product_id not in product_ids or type(qty) is not int or not 1 <= qty <= 100:
            unassigned += 1
            continue
        sold[product_id] = sold.get(product_id, 0) + qty
        if received_at >= now - timedelta(days=7):
            week[product_id] = week.get(product_id, 0) + qty
    forecasts = []
    for product in products:
        velocity = week.get(str(product.id), 0) / 7
        days = round(product.stock / velocity, 1) if velocity > 0 else None
        status = "OUT_OF_STOCK" if product.stock == 0 else "CRITICAL_RESTOCK" if days is not None and days <= 5 else "LOW_STOCK" if days is not None and days <= 10 else "NO_SALES_HISTORY" if days is None else "HEALTHY"
        cost = product.cost_price_usd if product.cost_price_usd and product.cost_price_usd > 0 else None
        forecasts.append({
            "product_id": str(product.id), "sku": product.sku, "name": product.name,
            "current_stock": product.stock, "retail_price_usd": product.price,
            "cost_price_usd": cost, "min_negotiation_price": product.min_negotiation_price,
            "unit_margin_usd": round(product.price - cost, 2) if cost is not None else None,
            "unit_margin_pct": round((product.price - cost) / product.price * 100, 1) if cost is not None and product.price > 0 else None,
            "daily_velocity": round(velocity, 2), "units_sold_30d": sold.get(str(product.id), 0),
            "days_until_stockout": days, "stock_status": status,
            "recommended_reorder_qty": max(product.reorder_threshold or 0, int(velocity * 14)) if status in {"OUT_OF_STOCK", "CRITICAL_RESTOCK"} else 0,
        })
    summary = await merchant_summary(session, shop, now=now)
    # Order snapshots have no historical cost. Today's catalog cost cannot prove
    # historical COGS; shipping fees are also included in the receipt amount.
    return {
        "products_forecast": forecasts,
        "pnl_summary": {"gross_revenue_usd": float(funds), "gross_revenue_khr": round(funds * 4100),
            "total_cogs_usd": None if rows else 0, "gross_profit_usd": None if rows else 0,
            "gross_margin_pct": None, "cost_basis": "HISTORICAL_COST_UNAVAILABLE"},
        "critical_stockouts_count": sum(p["stock_status"] in {"OUT_OF_STOCK", "CRITICAL_RESTOCK"} for p in forecasts),
        "drop_off_metrics": {"cart_abandoned": None, "payment_pending": summary["pending_orders"], "bargain_exit": None},
        "unattributed_product_receipts": unassigned,
        "notice": "Last 30 days of owner-attested funds, including delivery fees. Forecasts estimate future demand from exact product snapshots; unknown costs and drop-off reasons are not inferred.",
    }
