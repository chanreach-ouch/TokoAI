from app.services.orders import OrderError, change_order_status
from app.core.tenancy import authorized_shop
from fastapi import APIRouter, Depends, HTTPException, Header, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel
from typing import Literal
from app.core.db import get_db
from app.models.order import Order
from app.core.auth import get_current_seller, verify_token
from app.services.fulfillment import FulfillmentCommand, execute, order_views
import uuid

router = APIRouter()

class OrderStatusUpdate(BaseModel):
    # Payment and shipment have dedicated confirmation/booking paths.
    status: Literal["PENDING", "CONFIRMED", "CANCELLED"]

@router.get("/", summary="List all orders for the seller's shops")
async def list_orders(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: AsyncSession = Depends(get_db), 
    seller_id: str = Depends(get_current_seller)
):
    shop = await authorized_shop(db, seller_id)
    shop_ids = [shop.id]
    
    if not shop_ids:
        return {"data": [], "total": 0}
        
    count_result = await db.execute(select(func.count(Order.id)).where(Order.shop_id.in_(shop_ids)))
    total = count_result.scalar()
    
    order_result = await db.execute(
        select(Order)
        .where(Order.shop_id.in_(shop_ids))
        .order_by(Order.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    orders = order_result.scalars().all()
    
    return {"data": await order_views(db, shop.id, orders), "total": total}

@router.patch("/{order_id}", summary="Update order status")
async def update_order_status(
    order_id: int, 
    update: OrderStatusUpdate, 
    db: AsyncSession = Depends(get_db), 
    seller_id: str = Depends(get_current_seller), payload: dict = Depends(verify_token)
):
    try:
        order = await change_order_status(db, actor_id=seller_id, order_id=order_id, status=update.status, token_version=payload.get("ver", 0))
    except OrderError as exc:
        raise HTTPException(409, str(exc)) from exc
    return {"status": "success", "message": "Order updated", "new_status": order.status}

class WaybillRequest(BaseModel):
    provider: Literal["J&T", "VET"]


def fulfillment_response(result):
    if result["mode"] == "PROVIDER_DISABLED":
        raise HTTPException(503 if result["error_code"] != "booking_outcome_unknown" else 409, {
            "message": "Carrier booking is disabled. Use manual fulfillment." if result["error_code"] == "carrier_disabled"
                else "Booking did not succeed. Review the recorded outcome before retrying.",
            **result,
        })
    return result


@router.post("/{order_id}/fulfillment", summary="Record an authorized, idempotent manual fulfillment action")
async def fulfillment_action(order_id: int, command: FulfillmentCommand,
    command_id: uuid.UUID = Header(alias="Idempotency-Key"),
    seller_id: str = Depends(get_current_seller), payload: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)):
    result = await execute(db, actor_id=seller_id, order_id=order_id, command_id=command_id,
        command=command, token_version=payload.get("ver", 0))
    return fulfillment_response(result)


@router.post("/{order_id}/waybill", summary="Record a disabled carrier request; never invent tracking or dispatch")
async def generate_waybill(order_id: int, req: WaybillRequest,
    command_id: uuid.UUID = Header(alias="Idempotency-Key"),
    seller_id: str = Depends(get_current_seller), payload: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)):
    result = await execute(db, actor_id=seller_id, order_id=order_id, command_id=command_id,
        command=FulfillmentCommand(action="request_carrier", carrier=req.provider, note="Legacy waybill booking request"),
        token_version=payload.get("ver", 0))
    return fulfillment_response(result)
