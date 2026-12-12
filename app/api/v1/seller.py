import uuid
from typing import Optional, Literal, Annotated
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, ConfigDict, Field
from app.core.db import get_db
from app.models.shop import Shop
from app.models.seller_persona import SellerPersonaProfile
from app.core.auth import get_current_owner
from app.core.auth import verify_token
from app.core.tenancy import authorized_shop, account
from app.services.persona_learner import (
    extract_seller_persona_from_transcripts,
    save_learned_persona,
)
from app.services import ai_budget

router = APIRouter()


class ShopCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True, extra="forbid", hide_input_in_errors=True
    )
    tiktok_page_id: str | None = Field(default=None, min_length=1, max_length=256)
    name: str = Field(min_length=1, max_length=200)
    bakong_merchant_id: str | None = None
    facebook_page_id: str | None = None


@router.post("/shop", summary="Create or update shop")
async def create_or_update_shop(
    shop: ShopCreate,
    db: AsyncSession = Depends(get_db),
    seller_id: str = Depends(get_current_owner),
    payload: dict = Depends(verify_token),
):
    try:
        owner = await account(db, seller_id, owner_only=True, lock=True)
        if payload.get("ver", 0) != (owner.token_version or 0):
            raise HTTPException(401, "Session revoked")
        owned = (
            (
                await db.execute(
                    select(Shop).where(Shop.owner_id == uuid.UUID(seller_id))
                )
            )
            .scalars()
            .all()
        )
        if len(owned) > 1 or (owned and owned[0].tiktok_page_id != shop.tiktok_page_id):
            raise HTTPException(
                409, "One shop per owner; update the existing integration instead"
            )
        existing_shop = owned[0] if owned else None
        if shop.tiktok_page_id and existing_shop is None:
            conflict = (
                await db.execute(
                    select(Shop.id).where(Shop.tiktok_page_id == shop.tiktok_page_id)
                )
            ).scalar_one_or_none()
            if conflict:
                raise HTTPException(409, "Page identifier is unavailable")

        if existing_shop:
            if str(existing_shop.owner_id) != seller_id:
                raise HTTPException(
                    status_code=403, detail="Shop belongs to another user"
                )
            await authorized_shop(
                db, seller_id, existing_shop.id, owner_only=True, lock=True
            )

            existing_shop.name = shop.name
            existing_shop.owner_id = uuid.UUID(seller_id)
            if shop.bakong_merchant_id:
                existing_shop.bakong_merchant_id = shop.bakong_merchant_id
            if shop.facebook_page_id:
                existing_shop.facebook_page_id = shop.facebook_page_id
            owner.automation_version = (owner.automation_version or 0) + 1
            await db.commit()
            return {
                "status": "success",
                "message": "Shop updated",
                "shop_id": existing_shop.id,
            }

        new_shop = Shop(
            tiktok_page_id=shop.tiktok_page_id,
            owner_id=uuid.UUID(seller_id),
            name=shop.name,
            bakong_merchant_id=shop.bakong_merchant_id,
            facebook_page_id=shop.facebook_page_id,
        )
        db.add(new_shop)
        await db.commit()
        await db.refresh(new_shop)
        return {"status": "success", "message": "Shop created", "shop_id": new_shop.id}
    except HTTPException:
        await db.rollback()
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Shop save was not confirmed; review existing configuration before retrying",
        ) from e


class IntegrationsUpdate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True, extra="forbid", hide_input_in_errors=True
    )
    tiktok_page_id: str | None = Field(default=None, min_length=1, max_length=256)
    bakong_merchant_id: str | None = Field(default=None, max_length=256)
    facebook_page_id: str | None = None


def integration_view(shop):
    return {
        "shop_exists": shop is not None,
        "shop_id": str(shop.id) if shop else None,
        "shop_name": shop.name if shop else None,
        "tiktok_page_id": (shop.tiktok_page_id or "") if shop else "",
        "bakong_merchant_id": (shop.bakong_merchant_id or "") if shop else "",
        "facebook_page_id": (shop.facebook_page_id or "") if shop else "",
        "tiktok": {
            "configured": bool(
                shop
                and shop.tiktok_page_id
                and not shop.tiktok_page_id.startswith("temp_")
            ),
            "connection_verified": False,
            "delivery_enabled": False,
            "status": "PROVIDER_DISABLED",
        },
        "bakong": {
            "configured": bool(shop and shop.bakong_merchant_id),
            "connection_verified": False,
            "verification_enabled": False,
            "status": "MANUAL_ATTESTATION_ONLY",
        },
        "facebook": {
            "connection_verified": False,
            "delivery_enabled": False,
            "status": "DISABLED",
        },
        "carrier": {"booking_enabled": False, "status": "MANUAL_ONLY"},
    }


@router.get("/integrations", summary="Get shop integrations")
async def get_integrations(
    db: AsyncSession = Depends(get_db), seller_id: str = Depends(get_current_owner)
):
    result = await db.execute(select(Shop).where(Shop.owner_id == uuid.UUID(seller_id)))
    shop = result.scalar_one_or_none()
    if shop:
        await authorized_shop(db, seller_id, shop.id, owner_only=True)
    return integration_view(shop)


@router.post("/integrations", summary="Update shop integrations")
async def update_integrations(
    data: IntegrationsUpdate,
    db: AsyncSession = Depends(get_db),
    seller_id: str = Depends(get_current_owner),
    payload: dict = Depends(verify_token),
):
    owner = await account(db, seller_id, owner_only=True, lock=True)
    if payload.get("ver", 0) != (owner.token_version or 0):
        raise HTTPException(401, "Session revoked")
    result = await db.execute(select(Shop).where(Shop.owner_id == uuid.UUID(seller_id)))
    shop = result.scalar_one_or_none()

    if shop:
        shop = await authorized_shop(db, seller_id, shop.id, owner_only=True, lock=True)
        if data.tiktok_page_id is not None:
            if not data.tiktok_page_id.strip() or len(data.tiktok_page_id) > 256:
                raise HTTPException(422, "A valid TikTok page identifier is required")
            conflict = (
                await db.execute(
                    select(Shop.id).where(
                        Shop.tiktok_page_id == data.tiktok_page_id, Shop.id != shop.id
                    )
                )
            ).scalar_one_or_none()
            if conflict:
                raise HTTPException(409, "Page identifier is unavailable")
            shop.tiktok_page_id = data.tiktok_page_id.strip()
        if data.bakong_merchant_id is not None:
            shop.bakong_merchant_id = data.bakong_merchant_id
        if data.facebook_page_id is not None:
            shop.facebook_page_id = data.facebook_page_id
        owner.automation_version = (owner.automation_version or 0) + 1
        await db.commit()
    else:
        raise HTTPException(
            409, "Create your shop with its name before saving integration settings"
        )

    return {"status": "success", **integration_view(shop)}


# ==============================================================================
# MODULE 1: Historical Seller Persona Cloning & First-Message Hook Endpoints
# ==============================================================================


class IngestHistoryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    transcripts: str = Field(min_length=1, max_length=20000)


class PersonaUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    selling_signature_summary: str | None = Field(default=None, max_length=1000)
    opening_hooks: list[Annotated[str, Field(max_length=200)]] | None = Field(
        default=None, max_length=3
    )
    persuasion_tactics: list[Annotated[str, Field(max_length=200)]] | None = Field(
        default=None, max_length=4
    )
    avg_reply_length_chars: int | None = Field(default=None, ge=40, le=500)
    avg_voice_duration_sec: float | None = Field(
        default=None, ge=0, le=120, allow_inf_nan=False
    )
    preferred_reply_modality: (
        Literal["TEXT_ONLY", "VOICE_AND_TEXT", "ADAPTIVE"] | None
    ) = None


@router.post(
    "/shops/{shop_id}/ingest-history",
    summary="Ingest historical transcripts to clone seller persona",
)
async def ingest_chat_history(
    shop_id: uuid.UUID,
    payload: IngestHistoryRequest,
    db: AsyncSession = Depends(get_db),
    seller_id: str = Depends(get_current_owner),
    auth_payload: dict = Depends(verify_token),
):
    shop = await authorized_shop(db, seller_id, shop_id, owner_only=True)

    if not payload.transcripts.strip():
        raise HTTPException(status_code=400, detail="Transcripts cannot be empty")

    # Extract persona features via Gemini 2.5 Flash
    budget = await ai_budget.reserve(db, seller_id, auth_payload.get("ver", 0))
    await ai_budget.check(db, budget)
    await db.commit()
    try:
        learned_persona = await extract_seller_persona_from_transcripts(
            payload.transcripts
        )
    except ValueError:
        raise HTTPException(
            503, "Persona extraction unavailable; existing profile preserved"
        ) from None
    await ai_budget.check(db, budget)
    owner = await account(db, seller_id, owner_only=True)
    owner.automation_version = (owner.automation_version or 0) + 1

    # Save into SellerPersonaProfile
    profile = await save_learned_persona(
        shop.id,
        learned_persona,
        raw_transcripts=payload.transcripts[:20000],
        session=db,
    )

    return {
        "status": "success",
        "message": "Historical seller persona cloned successfully",
        "persona": {
            "selling_signature_summary": profile.selling_signature_summary,
            "opening_hooks": profile.opening_hooks,
            "persuasion_tactics": profile.persuasion_tactics,
            "avg_reply_length_chars": profile.avg_reply_length_chars,
            "avg_voice_duration_sec": profile.avg_voice_duration_sec,
            "preferred_reply_modality": profile.preferred_reply_modality,
        },
    }


@router.get("/shops/{shop_id}/persona", summary="Get cloned seller persona profile")
async def get_shop_persona(
    shop_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    seller_id: str = Depends(get_current_owner),
):
    await authorized_shop(db, seller_id, shop_id, owner_only=True)
    stmt = select(SellerPersonaProfile).where(SellerPersonaProfile.shop_id == shop_id)
    res = await db.execute(stmt)
    profile = res.scalar_one_or_none()

    if not profile:
        return {
            "selling_signature_summary": "Friendly boutique admin with warm spoken Khmer.",
            "opening_hooks": ["សួស្តីបង! ម៉ូដនេះទើបមកដល់ក្តៅៗ សាច់ស្អាតខ្លាំងណា៎បង ✨"],
            "persuasion_tactics": [
                "ពន្យល់ពីគុណភាពសាច់ក្រណាត់ធានាជូន",
                "Free Delivery បើទិញ ២ ឡើងទៅ",
            ],
            "avg_reply_length_chars": 95,
            "avg_voice_duration_sec": 12.0,
            "preferred_reply_modality": "ADAPTIVE",
            "is_trained": False,
        }

    return {
        "id": str(profile.id),
        "shop_id": str(profile.shop_id),
        "selling_signature_summary": profile.selling_signature_summary,
        "opening_hooks": profile.opening_hooks or [],
        "persuasion_tactics": profile.persuasion_tactics or [],
        "avg_reply_length_chars": profile.avg_reply_length_chars,
        "avg_voice_duration_sec": profile.avg_voice_duration_sec,
        "preferred_reply_modality": profile.preferred_reply_modality,
        "is_trained": bool(profile.selling_signature_summary),
    }


@router.put("/shops/{shop_id}/persona", summary="Update cloned seller persona profile")
async def update_shop_persona(
    shop_id: uuid.UUID,
    payload: PersonaUpdateRequest,
    db: AsyncSession = Depends(get_db),
    seller_id: str = Depends(get_current_owner),
    auth_payload: dict = Depends(verify_token),
):
    await authorized_shop(db, seller_id, shop_id, owner_only=True, lock=True)
    owner = await account(db, seller_id, owner_only=True)
    if auth_payload.get("ver", 0) != (owner.token_version or 0):
        raise HTTPException(401, "Session revoked")
    stmt = select(SellerPersonaProfile).where(SellerPersonaProfile.shop_id == shop_id)
    res = await db.execute(stmt)
    profile = res.scalar_one_or_none()

    if not profile:
        profile = SellerPersonaProfile(shop_id=shop_id)
        db.add(profile)

    if payload.selling_signature_summary is not None:
        profile.selling_signature_summary = payload.selling_signature_summary
    if payload.opening_hooks is not None:
        profile.opening_hooks = payload.opening_hooks
    if payload.persuasion_tactics is not None:
        profile.persuasion_tactics = payload.persuasion_tactics
    if payload.avg_reply_length_chars is not None:
        profile.avg_reply_length_chars = payload.avg_reply_length_chars
    if payload.avg_voice_duration_sec is not None:
        profile.avg_voice_duration_sec = payload.avg_voice_duration_sec
    if payload.preferred_reply_modality is not None:
        profile.preferred_reply_modality = payload.preferred_reply_modality

    owner.automation_version = (owner.automation_version or 0) + 1
    await db.commit()
    return {"status": "success", "message": "Persona profile updated"}


# ==============================================================================
# MODULE 2: Voice Configuration & Smart Escalation Rules
# ==============================================================================


class VoiceSettingsUpdate(BaseModel):
    voice_clone_enabled: bool
    voice_model_id: Optional[str] = "khmer_boutique_female_v1"
    max_voice_seconds: Optional[int] = 30
    preferred_reply_modality: Optional[str] = "ADAPTIVE"


@router.get("/shops/{shop_id}/voice-settings", summary="Get shop voice AI settings")
async def get_voice_settings(
    shop_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    seller_id: str = Depends(get_current_owner),
):
    stmt = select(Shop).where(Shop.id == shop_id, Shop.owner_id == uuid.UUID(seller_id))
    res = await db.execute(stmt)
    shop = res.scalar_one_or_none()
    if not shop:
        raise HTTPException(status_code=404, detail="Shop not found")

    return {
        "voice_clone_enabled": bool(shop.voice_clone_enabled),
        "voice_model_id": shop.voice_model_id or "khmer_boutique_female_v1",
        "max_voice_seconds": shop.max_voice_seconds or 30,
        "preferred_reply_modality": shop.preferred_reply_modality or "ADAPTIVE",
    }


@router.put("/shops/{shop_id}/voice-settings", summary="Update shop voice AI settings")
async def update_voice_settings(
    shop_id: uuid.UUID,
    payload: VoiceSettingsUpdate,
    db: AsyncSession = Depends(get_db),
    seller_id: str = Depends(get_current_owner),
):
    stmt = select(Shop).where(Shop.id == shop_id, Shop.owner_id == uuid.UUID(seller_id))
    res = await db.execute(stmt)
    shop = res.scalar_one_or_none()
    if not shop:
        raise HTTPException(status_code=404, detail="Shop not found")

    shop.voice_clone_enabled = payload.voice_clone_enabled
    shop.voice_model_id = payload.voice_model_id
    shop.max_voice_seconds = payload.max_voice_seconds
    shop.preferred_reply_modality = payload.preferred_reply_modality
    await db.commit()

    return {"status": "success", "message": "Voice AI settings updated"}


class EscalationRulesUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    bulk_order_threshold_qty: int | None = Field(default=10, ge=2, le=100)
    bulk_order_threshold_usd: float | None = Field(
        default=100, gt=0, le=100000, allow_inf_nan=False
    )
    escalate_on_complaint: Optional[bool] = True
    custom_trigger_keywords: list[Annotated[str, Field(max_length=64)]] | None = Field(
        default=None, max_length=50
    )


@router.get(
    "/shops/{shop_id}/escalation-rules", summary="Get shop human escalation rules"
)
async def get_escalation_rules(
    shop_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    seller_id: str = Depends(get_current_owner),
):
    stmt = select(Shop).where(Shop.id == shop_id, Shop.owner_id == uuid.UUID(seller_id))
    res = await db.execute(stmt)
    shop = res.scalar_one_or_none()
    if not shop:
        raise HTTPException(status_code=404, detail="Shop not found")

    rules = shop.escalation_rules or {
        "bulk_order_threshold_qty": 10,
        "bulk_order_threshold_usd": 100.0,
        "escalate_on_complaint": True,
        "custom_trigger_keywords": [
            "refund",
            "fake",
            "broken",
            "complaint",
            "ខូច",
            "បោក",
            "ជួប admin",
        ],
    }
    return rules


@router.put(
    "/shops/{shop_id}/escalation-rules", summary="Update shop human escalation rules"
)
async def update_escalation_rules(
    shop_id: uuid.UUID,
    payload: EscalationRulesUpdate,
    db: AsyncSession = Depends(get_db),
    seller_id: str = Depends(get_current_owner),
    auth_payload: dict = Depends(verify_token),
):
    shop = await authorized_shop(db, seller_id, shop_id, owner_only=True, lock=True)
    owner = await account(db, seller_id, owner_only=True)
    if auth_payload.get("ver", 0) != (owner.token_version or 0):
        raise HTTPException(401, "Session revoked")

    current_rules = dict(shop.escalation_rules or {})
    if payload.bulk_order_threshold_qty is not None:
        current_rules["bulk_order_threshold_qty"] = payload.bulk_order_threshold_qty
        if "ai_preferences" in current_rules:
            preferences = dict(current_rules["ai_preferences"])
            preferences["bulk_handoff_quantity"] = payload.bulk_order_threshold_qty
            current_rules["ai_preferences"] = preferences
    if payload.bulk_order_threshold_usd is not None:
        current_rules["bulk_order_threshold_usd"] = payload.bulk_order_threshold_usd
    if payload.escalate_on_complaint is not None:
        current_rules["escalate_on_complaint"] = payload.escalate_on_complaint
    if payload.custom_trigger_keywords is not None:
        current_rules["custom_trigger_keywords"] = payload.custom_trigger_keywords

    shop.escalation_rules = current_rules
    owner.automation_version = (owner.automation_version or 0) + 1
    await db.commit()
    return {
        "status": "success",
        "message": "Escalation rules updated",
        "rules": shop.escalation_rules,
    }
