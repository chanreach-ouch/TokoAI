from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, ConfigDict, Field, model_validator
from typing import Literal
from app.core.db import get_db
from app.core.auth import get_current_owner
from app.models.seller import Seller, AITrustMode
from app.models.shop import Shop
from app.agent.rag import generate_agent_reply
from app.core.tenancy import account
from app.core.auth import verify_token
from app.agent.preferences import AIPreferences, read_preferences
import uuid

router = APIRouter()


class SettingsUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    bot_tone: str | None = None
    is_active: bool | None = None  # Legacy UI alias for AI pause, never account status.
    ai_enabled: bool | None = None
    ai_trust_mode: AITrustMode | None = None
    ai_preferences: AIPreferences | None = None


@router.get("", summary="Get seller settings")
async def get_settings(
    seller_id: str = Depends(get_current_owner), db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Seller).where(Seller.id == uuid.UUID(seller_id)))
    seller = result.scalar_one_or_none()

    if not seller:
        raise HTTPException(status_code=404, detail="Seller not found")

    shops = (
        (await db.execute(select(Shop).where(Shop.owner_id == seller.id)))
        .scalars()
        .all()
    )
    preferences = read_preferences(shops[0]) if len(shops) == 1 else AIPreferences()
    return {
        "bot_tone": seller.bot_tone,
        "is_active": seller.ai_enabled,
        "ai_enabled": seller.ai_enabled,
        "account_active": seller.is_active,
        "ai_trust_mode": seller.ai_trust_mode,
        "ai_token_usage": seller.ai_token_usage,
        "ai_message_limit": seller.ai_message_limit,
        "subscription_tier": seller.subscription_tier,
        "ai_preferences": preferences.model_dump(),
        "preview_mode": "deterministic_no_live_model",
    }


@router.post("", summary="Update seller settings")
async def update_settings(
    req: SettingsUpdate,
    seller_id: str = Depends(get_current_owner),
    db: AsyncSession = Depends(get_db),
    payload: dict = Depends(verify_token),
):
    seller = await account(db, seller_id, owner_only=True, lock=True)
    if payload.get("ver", 0) != (seller.token_version or 0):
        raise HTTPException(401, "Session revoked")
    shops = (
        (
            await db.execute(
                select(Shop).where(Shop.owner_id == seller.id).with_for_update()
            )
        )
        .scalars()
        .all()
    )
    if len(shops) > 1:
        raise HTTPException(409, "Shop configuration requires reconciliation")
    shop = shops[0] if shops else None
    if (
        req.ai_enabled is not None
        and req.is_active is not None
        and req.ai_enabled != req.is_active
    ):
        raise HTTPException(422, "Conflicting AI pause settings")
    if req.bot_tone is not None:
        if req.bot_tone not in {
            "Friendly",
            "Professional",
            "Aggressive Sales",
            "Persuasive",
            "Casual",
            "Playful",
        }:
            raise HTTPException(422, "Unsupported bot tone")
        seller.bot_tone = req.bot_tone
    enabled = req.ai_enabled if req.ai_enabled is not None else req.is_active
    if enabled and shop is not None and not shop.is_active:
        raise HTTPException(403, "Shop is suspended")
    if req.ai_preferences is not None:
        if shop is None:
            raise HTTPException(409, "Create the shop before changing AI preferences")
        rules = dict(shop.escalation_rules or {})
        rules["ai_preferences"] = req.ai_preferences.model_dump()
        rules["bulk_order_threshold_qty"] = req.ai_preferences.bulk_handoff_quantity
        shop.escalation_rules = rules
    if enabled is not None:
        seller.ai_enabled = enabled
    if req.ai_trust_mode is not None:
        seller.ai_trust_mode = req.ai_trust_mode.value
    seller.automation_version = (seller.automation_version or 0) + 1
    await db.commit()

    return {"status": "success", "message": "Settings updated successfully"}


class PreviewTurn(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    role: Literal["user", "assistant"]
    text: str = Field(min_length=1, max_length=1000)


class SimulationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    message: str = Field(min_length=1, max_length=8000)
    bot_tone: str | None = None
    image_url: str | None = None
    history: list[PreviewTurn] = Field(default_factory=list, max_length=24)

    @model_validator(mode="after")
    def bounded_history(self):
        if sum(len(turn.text) for turn in self.history) > 16000:
            raise ValueError("Preview history must be at most 16000 characters")
        return self


@router.post("/simulate", summary="Simulate agent reply for testing")
async def simulate_reply(
    req: SimulationRequest,
    seller_id: str = Depends(get_current_owner),
    db: AsyncSession = Depends(get_db),
):
    from app.core.tenancy import authorized_shop
    from app.services.automation import AutomationBlocked

    shop = await authorized_shop(db, seller_id, owner_only=True)
    shop_id = str(shop.id)

    try:
        reply = await generate_agent_reply(
            message_text=req.message,
            session=db,
            shop_id=shop.id,
            sender_id=f"sim-{seller_id[:8]}",
            image_url=req.image_url,
            preview_history=[turn.model_dump() for turn in req.history],
        )
    except AutomationBlocked as exc:
        raise HTTPException(409, str(exc)) from exc

    return {
        "mode": "deterministic_preview",
        "live_model_used": False,
        "history_persisted": False,
        "business_actions_allowed": False,
        "reply": reply,
        "shop_id": shop_id,
        "input": req.message,
    }
