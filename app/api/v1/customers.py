from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from app.core.db import get_db
from app.core.auth import get_current_seller
from app.models.customer import Customer
from app.models import Order, User
from app.services.merchant_reporting import receipt_rows
from datetime import datetime, timezone

router = APIRouter(prefix="/seller/customers", tags=["Customers"])

def detect_carrier(phone: str | None) -> str:
    if not phone:
        return "Unknown"
    clean = phone.replace(" ", "").replace("-", "")
    if clean.startswith("+855"):
        clean = "0" + clean[4:]
    
    smart_prefixes = ("010", "015", "016", "069", "070", "081", "086", "087", "093", "096", "098")
    cellcard_prefixes = ("011", "012", "014", "017", "061", "076", "077", "078", "079", "085", "089", "092")
    metfone_prefixes = ("060", "066", "067", "068", "071", "088", "090", "097")
    
    for p in smart_prefixes:
        if clean.startswith(p):
            return "Smart"
    for p in cellcard_prefixes:
        if clean.startswith(p):
            return "Cellcard"
    for p in metfone_prefixes:
        if clean.startswith(p):
            return "Metfone"
            
    return "Unknown"

@router.get("", summary="List all customers for the authenticated seller's shop")
async def get_customers(
    q: str = Query(None, description="Search query by name or phone"),
    seller_id: str = Depends(get_current_seller),
    db: AsyncSession = Depends(get_db)
):
    from app.core.tenancy import authorized_shop
    shop = await authorized_shop(db, seller_id)
    query = select(Customer).where(Customer.shop_id == shop.id)
    if q and q.strip():
        search_pattern = f"%{q.strip()}%"
        query = query.where(
            or_(
                Customer.name.ilike(search_pattern),
                Customer.phone.ilike(search_pattern),
                Customer.platform_id.ilike(search_pattern),
                Customer.shipping_address.ilike(search_pattern)
            )
        )
        
    query = query.order_by(Customer.last_active_at.desc().nulls_last(), Customer.id)
    result = await db.execute(query)
    customers = result.scalars().all()

    receipts = receipt_rows(shop.id)
    recorded_orders = dict((await db.execute(select(User.customer_id, func.count(Order.id))
        .join(Order, Order.user_id == User.id).where(User.shop_id == shop.id,
            Order.shop_id == shop.id, Order.status != "CANCELLED", User.customer_id.is_not(None))
        .group_by(User.customer_id))).all())
    funds = dict((await db.execute(select(User.customer_id, func.sum(receipts.c.amount_usd))
        .join(receipts, receipts.c.user_id == User.id).where(User.shop_id == shop.id,
            User.customer_id.is_not(None), receipts.c.received_at <= datetime.now(timezone.utc))
        .group_by(User.customer_id))).all())
    
    now = datetime.now(timezone.utc)
    
    records = []
    for c in customers:
        # Calculate humanized last active
        diff = now - c.last_active_at if c.last_active_at else None
        if diff:
            if diff.days > 0:
                last_active_str = f"{diff.days}d ago"
            elif diff.seconds >= 3600:
                last_active_str = f"{diff.seconds // 3600}h ago"
            elif diff.seconds >= 60:
                last_active_str = f"{diff.seconds // 60}m ago"
            else:
                last_active_str = "just now"
        else:
            last_active_str = "unknown" if c.last_active_at is None else "just now"
            
        ltv = float(funds.get(c.id, 0))
        orders_count = recorded_orders.get(c.id, 0)
        is_vip = ltv >= 100.0
        
        records.append({
            "id": str(c.id),
            "name": c.name or f"Customer {c.platform_id[-4:]}",
            "phone": c.phone,
            "carrier": detect_carrier(c.phone),
            "landmark": c.shipping_address,
            "platform": "TikTok messaging" if c.platform_source == "tiktok" else c.platform_source.capitalize(),
            "orders": orders_count,
            "ltv": ltv,
            "lastActive": last_active_str,
            "isVIP": is_vip,
            "metrics_source": "OWNER_ATTESTED_RECEIPTS",
            "carrier_source": "PHONE_PREFIX_ESTIMATE"
        })
        
    return records
