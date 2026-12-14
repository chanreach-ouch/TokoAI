from typing import Literal
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt
from app.core.db import get_db
from app.core.auth import get_superadmin
from app.models.seller import Seller
from app.models.shop import Shop

router = APIRouter()


class ShopStatus(BaseModel):
    is_active: StrictBool


class SellerPlanUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    subscription_tier: Literal["FREE", "STARTER", "PRO", "ENTERPRISE"]
    ai_message_limit: StrictInt = Field(..., ge=1, le=100000)
    reset_usage: StrictBool = False


@router.put("/shops/{shop_id}/status", summary="Suspend or reactivate a shop")
async def set_shop_status(shop_id: uuid.UUID, req: ShopStatus,
    admin_id: str = Depends(get_superadmin), db: AsyncSession = Depends(get_db)):
    async with db.begin():
        initial = (await db.execute(select(Shop).where(Shop.id == shop_id))).scalar_one_or_none()
        if not initial or not initial.owner_id:
            raise HTTPException(404, "Shop not found")
        owner = (await db.execute(select(Seller).where(Seller.id == initial.owner_id)
            .with_for_update().execution_options(populate_existing=True))).scalar_one_or_none()
        if not owner:
            raise HTTPException(409, "Shop owner requires reconciliation")
        shop = (await db.execute(select(Shop).where(Shop.id == shop_id, Shop.owner_id == owner.id)
            .with_for_update().execution_options(populate_existing=True))).scalar_one_or_none()
        if not shop:
            raise HTTPException(409, "Shop membership changed")
        shop.is_active = req.is_active
        owner.automation_version = (owner.automation_version or 0) + 1
    return {"shop_id": str(shop_id), "is_active": req.is_active}

@router.get("/sellers", summary="Get all platform sellers")
async def get_all_sellers(admin_id: str = Depends(get_superadmin), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Seller).order_by(Seller.created_at.desc()))
    sellers = result.scalars().all()
    shops = (await db.execute(select(Shop))).scalars().all()
    shop_by_owner = {sh.owner_id: sh for sh in shops if sh.owner_id is not None}
    shop_by_id = {sh.id: sh for sh in shops}

    enriched = []
    for s in sellers:
        shop = (
            shop_by_owner.get(s.id)
            if s.role == "OWNER"
            else (shop_by_id.get(s.shop_id) if s.shop_id else None)
        )
        enriched.append(
            {
                "id": str(s.id),
                "email": s.email,
                "role": s.role,
                "created_at": s.created_at,
                "is_active": s.is_active,
                "bot_tone": s.bot_tone,
                "ai_token_usage": s.ai_token_usage,
                "ai_message_limit": s.ai_message_limit,
                "subscription_tier": s.subscription_tier,
                "is_superadmin": s.is_superadmin,
                "shop_id": str(shop.id) if shop else None,
                "shop_name": shop.name if shop else None,
                "shop_is_active": shop.is_active if shop else None,
            }
        )
    return enriched


@router.patch("/sellers/{seller_id}/plan", summary="Update owner subscription tier and AI message quota")
async def update_seller_plan(
    seller_id: uuid.UUID,
    req: SellerPlanUpdate,
    admin_id: str = Depends(get_superadmin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Seller)
        .where(Seller.id == seller_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    seller = result.scalar_one_or_none()
    if not seller:
        raise HTTPException(status_code=404, detail="Seller not found")
    if seller.role != "OWNER":
        raise HTTPException(
            status_code=409,
            detail="Subscription plans and AI quotas belong to shop owner accounts",
        )

    seller.subscription_tier = req.subscription_tier
    seller.ai_message_limit = req.ai_message_limit
    if req.reset_usage:
        seller.ai_token_usage = 0
    await db.commit()

    return {
        "id": str(seller.id),
        "email": seller.email,
        "subscription_tier": seller.subscription_tier,
        "ai_message_limit": seller.ai_message_limit,
        "ai_token_usage": seller.ai_token_usage,
        "message": f"Updated plan to {seller.subscription_tier} ({seller.ai_message_limit} AI messages)",
    }

@router.post("/sellers/{seller_id}/toggle-suspend", summary="Suspend or reactivate a seller")
@router.post("/sellers/{seller_id}/toggle-status", summary="Suspend or reactivate a seller (alias)")
async def toggle_suspend_seller(seller_id: uuid.UUID, admin_id: str = Depends(get_superadmin), db: AsyncSession = Depends(get_db)):
    # Prevent admin from suspending themselves
    if str(seller_id) == admin_id:
        raise HTTPException(status_code=400, detail="Cannot suspend your own admin account")
        
    result = await db.execute(select(Seller).where(Seller.id == seller_id).with_for_update())
    seller = result.scalar_one_or_none()
    
    if not seller:
        raise HTTPException(status_code=404, detail="Seller not found")
        
    seller.is_active = not seller.is_active
    seller.token_version = (seller.token_version or 0) + 1
    seller.automation_version = (seller.automation_version or 0) + 1
    await db.commit()
    
    return {
        "status": "success",
        "is_active": seller.is_active,
        "message": f"Seller account {'reactivated' if seller.is_active else 'suspended'}"
    }
