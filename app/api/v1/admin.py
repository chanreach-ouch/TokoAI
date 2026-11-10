from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.db import get_db
from app.core.auth import get_superadmin
from app.models.seller import Seller
import uuid
from pydantic import BaseModel, StrictBool
from app.models.shop import Shop

router = APIRouter()


class ShopStatus(BaseModel):
    is_active: StrictBool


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
    
    return [
        {
            "id": str(s.id),
            "email": s.email,
            "created_at": s.created_at,
            "is_active": s.is_active,
            "bot_tone": s.bot_tone,
            "ai_token_usage": s.ai_token_usage,
            "is_superadmin": s.is_superadmin
        } for s in sellers
    ]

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
