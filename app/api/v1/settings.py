from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from app.core.db import get_db
from app.core.auth import get_current_owner
from app.models.seller import Seller, AITrustMode
from app.core.tenancy import account
import uuid

router = APIRouter()

class SettingsUpdate(BaseModel):
    bot_tone: str | None = None
    is_active: bool | None = None  # Legacy UI alias for AI pause, never account status.
    ai_enabled: bool | None = None
    ai_trust_mode: AITrustMode | None = None

@router.get("", summary="Get seller settings")
async def get_settings(seller_id: str = Depends(get_current_owner), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Seller).where(Seller.id == uuid.UUID(seller_id)))
    seller = result.scalar_one_or_none()
    
    if not seller:
        raise HTTPException(status_code=404, detail="Seller not found")
        
    return {
        "bot_tone": seller.bot_tone,
        "is_active": seller.ai_enabled,
        "ai_enabled": seller.ai_enabled,
        "account_active": seller.is_active,
        "ai_trust_mode": seller.ai_trust_mode,
        "ai_token_usage": seller.ai_token_usage,
        "ai_message_limit": seller.ai_message_limit,
        "subscription_tier": seller.subscription_tier
    }

@router.post("", summary="Update seller settings")
async def update_settings(req: SettingsUpdate, seller_id: str = Depends(get_current_owner), db: AsyncSession = Depends(get_db)):
    seller = await account(db, seller_id, owner_only=True, lock=True)
    if req.ai_enabled is not None and req.is_active is not None and req.ai_enabled != req.is_active:
        raise HTTPException(422, "Conflicting AI pause settings")
    if req.bot_tone is not None:
        if req.bot_tone not in {"Friendly", "Professional", "Aggressive Sales", "Persuasive", "Casual", "Playful"}:
            raise HTTPException(422, "Unsupported bot tone")
        seller.bot_tone = req.bot_tone
    enabled = req.ai_enabled if req.ai_enabled is not None else req.is_active
    if enabled is not None:
        seller.ai_enabled = enabled
    if req.ai_trust_mode is not None:
        seller.ai_trust_mode = req.ai_trust_mode.value
    seller.automation_version = (seller.automation_version or 0) + 1
    await db.commit()

    return {"status": "success", "message": "Settings updated successfully"}

class SimulationRequest(BaseModel):
    message: str
    bot_tone: str | None = None
    image_url: str | None = None

from app.agent.rag import generate_agent_reply
from app.models.shop import Shop

@router.post("/simulate", summary="Simulate agent reply for testing")
async def simulate_reply(
    req: SimulationRequest,
    seller_id: str = Depends(get_current_owner),
    db: AsyncSession = Depends(get_db)
):
    from app.core.tenancy import authorized_shop
    from app.services.automation import AutomationBlocked
    shop = await authorized_shop(db, seller_id, owner_only=True)
    shop_id = str(shop.id)
    
    try:
        reply = await generate_agent_reply(
            message_text=req.message, session=db, shop_id=shop.id,
            sender_id=f"sim-{seller_id[:8]}", image_url=req.image_url,
        )
    except AutomationBlocked as exc:
        raise HTTPException(409, str(exc)) from exc
    
    return {
        "reply": reply,
        "shop_id": shop_id,
        "input": req.message
    }
