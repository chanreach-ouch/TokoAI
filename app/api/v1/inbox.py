from fastapi import APIRouter, Depends, HTTPException, Request, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from pydantic import BaseModel, Field
from app.core.tenancy import authorized_shop, account
import uuid

from app.core.db import get_db
from app.core.auth import get_current_seller, get_current_owner, verify_token
from app.models import OutboundMessage, InboundTurn
from app.services.outbox import enqueue, fingerprint, now
from app.core.rate_limit import limiter
from app.models.chat import Conversation
from app.models.customer import Customer

router = APIRouter()

@router.get("", summary="Get all active conversations with telemetry & escalation badges")
async def get_conversations(seller_id: str = Depends(get_current_seller), db: AsyncSession = Depends(get_db)):
    shop = await authorized_shop(db, seller_id)
    result = await db.execute(
        select(Conversation)
        .where(Conversation.shop_id == shop.id, Conversation.seller_id == shop.owner_id, Conversation.channel.in_(["tiktok", "messenger", "instagram"]))
        .options(selectinload(Conversation.messages))
        .order_by(Conversation.updated_at.desc())
    )
    conversations = result.scalars().all()
    
    customer_ids = [c.customer_platform_id for c in conversations]
    customers_map = {}
    if customer_ids:
        c_stmt = select(Customer).where(Customer.shop_id == shop.id, Customer.platform_id.in_(customer_ids))
        c_res = await db.execute(c_stmt)
        for cust in c_res.scalars().all():
            customers_map[(cust.platform_source, cust.platform_id)] = cust
    deliveries = (await db.execute(select(OutboundMessage).where(OutboundMessage.shop_id == shop.id,
        OutboundMessage.conversation_id.in_([c.id for c in conversations])))).scalars().all() if conversations else []
    delivery_map = {d.message_id: d for d in deliveries}
    
    response = []
    for conv in conversations:
        msgs = sorted(conv.messages, key=lambda m: m.created_at)
        last_msg_obj = msgs[-1] if msgs else None
        last_message = last_msg_obj.content if last_msg_obj else "No messages yet"
        last_media_type = last_msg_obj.media_type if last_msg_obj else "text"
        last_delivery = delivery_map.get(last_msg_obj.id) if last_msg_obj else None
        
        cust = customers_map.get((conv.channel, conv.customer_platform_id))
        
        response.append({
            "id": str(conv.id),
            "customer_id": conv.customer_platform_id,
            "channel": conv.channel,
            "customer_name": cust.name if (cust and cust.name) else f"Buyer @{conv.customer_platform_id[:8]}",
            "customer_phone": cust.phone if cust else None,
            "customer_address": cust.shipping_address if cust else None,
            "customer_orders": cust.total_orders if cust else 0,
            "customer_ltv": cust.lifetime_value_usd if cust else 0.0,
            "buyer_tier": cust.buyer_tier if cust else "NEW",
            "communication_style_notes": cust.communication_style_notes if cust else None,
            "is_human_takeover": conv.is_human_takeover,
            "takeover_reason": conv.takeover_reason,
            "last_bargain_at": conv.last_bargain_at,
            "bargain_offered_price": conv.bargain_offered_price,
            "last_message": last_message,
            "last_media_type": last_media_type,
            "last_delivery_status": last_msg_obj.delivery_status if last_msg_obj else None,
            "last_delivery_error": last_delivery.error_code if last_delivery else None,
            "updated_at": conv.updated_at
        })
        
    return response

@router.get("/{conversation_id}", summary="Get full chat history with voice audio notes and buyer telemetry")
async def get_conversation_history(conversation_id: uuid.UUID, seller_id: str = Depends(get_current_seller), db: AsyncSession = Depends(get_db)):
    shop = await authorized_shop(db, seller_id)
    result = await db.execute(
        select(Conversation)
        .where(Conversation.id == conversation_id, Conversation.shop_id == shop.id, Conversation.seller_id == shop.owner_id, Conversation.channel.in_(["tiktok", "messenger", "instagram"]))
        .options(selectinload(Conversation.messages))
    )
    conv = result.scalar_one_or_none()
    
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
        
    msgs = sorted(conv.messages, key=lambda m: m.created_at)
    
    c_stmt = select(Customer).where(Customer.platform_id == conv.customer_platform_id, Customer.shop_id == shop.id, Customer.platform_source == conv.channel)
    c_res = await db.execute(c_stmt)
    cust = c_res.scalars().first()
    
    deliveries = (await db.execute(select(OutboundMessage).where(OutboundMessage.shop_id == shop.id,
        OutboundMessage.conversation_id == conv.id))).scalars().all()
    delivery = {d.message_id: {"outbox_id": str(d.id), "status": d.status, "error_code": d.error_code,
        "attempts": d.attempts, "next_attempt_at": d.available_at if d.status == "retryable" else None,
        "provider_message_id": d.provider_message_id, "delivered": False,
        "review_required": d.status == "review_required", "reviewed_at": d.reviewed_at,
        "automatic_retry": d.status == "retryable"} for d in deliveries}
    turns = (await db.execute(select(InboundTurn).where(InboundTurn.shop_id == shop.id,
        InboundTurn.conversation_id == conv.id).order_by(InboundTurn.created_at.desc()).limit(20))).scalars().all()
    return {
        "id": str(conv.id),
        "customer_id": conv.customer_platform_id,
            "channel": conv.channel,
        "customer_name": cust.name if (cust and cust.name) else f"Buyer @{conv.customer_platform_id[:8]}",
        "customer_phone": cust.phone if cust else None,
        "customer_address": cust.shipping_address if cust else None,
        "customer_orders": cust.total_orders if cust else 0,
        "customer_ltv": cust.lifetime_value_usd if cust else 0.0,
        "buyer_tier": cust.buyer_tier if cust else "NEW",
        "communication_style_notes": cust.communication_style_notes if cust else None,
        "preferred_sizes_variants": cust.preferred_sizes_variants if cust else {},
        "last_purchased_skus": cust.last_purchased_skus if cust else [],
        "is_human_takeover": conv.is_human_takeover,
        "automation_turns": [{"id": str(t.id), "status": t.status, "error_code": t.error_code} for t in turns],
        "takeover_reason": conv.takeover_reason,
        "last_bargain_at": conv.last_bargain_at,
        "bargain_offered_price": conv.bargain_offered_price,
        "messages": [
            {
                "id": str(m.id),
                "role": m.role,
                "is_draft": m.is_draft,
                "delivery_status": m.delivery_status,
                "delivery": delivery.get(m.id),
                "content": m.content,
                "media_type": getattr(m, "media_type", "text") or "text",
                "media_url": getattr(m, "media_url", None),
                "audio_duration_sec": getattr(m, "audio_duration_sec", None),
                "transcription": getattr(m, "transcription", None),
                "created_at": m.created_at
            } for m in msgs
        ]
    }

async def locked_conversation(db, actor_id, conversation_id):
    shop = await authorized_shop(db, actor_id)
    # Same lock order as checkout and automated send: owner, shop, conversation.
    await account(db, shop.owner_id, owner_only=True, lock=True)
    shop = await authorized_shop(db, actor_id, shop.id, lock=True)
    conv = (await db.execute(select(Conversation).where(Conversation.id == conversation_id,
        Conversation.shop_id == shop.id, Conversation.seller_id == shop.owner_id,
        Conversation.channel.in_(["tiktok", "messenger", "instagram"]))
        .with_for_update().execution_options(populate_existing=True))).scalar_one_or_none()
    if not conv:
        raise HTTPException(404, "Conversation not found")
    return shop, conv


class TakeoverRequest(BaseModel):
    enabled: bool | None = None


@router.post("/{conversation_id}/takeover", summary="Change human takeover")
async def toggle_takeover(conversation_id: uuid.UUID, req: TakeoverRequest | None = None,
    seller_id: str = Depends(get_current_seller), db: AsyncSession = Depends(get_db)):
    async with db.begin():
        shop, conv = await locked_conversation(db, seller_id, conversation_id)
        enabled = req.enabled if req and req.enabled is not None else not conv.is_human_takeover
        if not enabled:
            unresolved = (await db.execute(select(OutboundMessage.id).where(OutboundMessage.shop_id == shop.id,
                OutboundMessage.conversation_id == conv.id, OutboundMessage.status == "review_required",
                OutboundMessage.reviewed_at.is_(None)).limit(1))).scalar_one_or_none()
            if unresolved:
                raise HTTPException(409, "Owner review of the uncertain submission is required before resuming AI")
        conv.is_human_takeover = enabled
        conv.takeover_reason = "MANUAL_TAKEOVER" if conv.is_human_takeover else None
        conv.policy_version += 1
        result = {"status": "success", "is_human_takeover": conv.is_human_takeover, "takeover_reason": conv.takeover_reason}
    return result


class ReplyRequest(BaseModel):
    content: str = Field(min_length=1, max_length=4000)


@router.post("/{conversation_id}/reply", status_code=202, summary="Save an idempotent human reply to the durable outbox")
@limiter.limit("20/minute")
async def send_manual_reply(request: Request, conversation_id: uuid.UUID, req: ReplyRequest,
    seller_id: str = Depends(get_current_seller), db: AsyncSession = Depends(get_db),
    idempotency_key: uuid.UUID | None = Header(default=None), payload: dict = Depends(verify_token)):
    async with db.begin():
        shop, conv = await locked_conversation(db, seller_id, conversation_id)
        if conv.channel != "tiktok":
            raise HTTPException(409, "Outbound adapter is unavailable for this channel")
        if not idempotency_key:
            raise HTTPException(400, "A UUID Idempotency-Key header is required")
        if not req.content.strip():
            raise HTTPException(422, "Reply content cannot be blank")
        actor = await account(db, seller_id, lock=True)
        if payload.get("ver", 0) != (actor.token_version or 0):
            raise HTTPException(401, "Session revoked")
        owner = await account(db, shop.owner_id, owner_only=True)
        key = f"manual:{actor.id}:{idempotency_key}"
        existing = (await db.execute(select(OutboundMessage).where(OutboundMessage.shop_id == shop.id,
            OutboundMessage.command_key == key))).scalar_one_or_none()
        if existing:
            if existing.request_hash != fingerprint(conv.id, req.content):
                raise HTTPException(409, "Reply request ID already used for different content")
            record = existing
        else:
            if not conv.is_human_takeover:
                conv.policy_version += 1
            conv.is_human_takeover, conv.takeover_reason = True, "MANUAL_TAKEOVER"
            record = await enqueue(db, shop_id=shop.id, conversation=conv, text=req.content,
                                   command_key=key, source="manual", owner=owner, actor=actor)
        result = {"status": record.status, "outbox_id": str(record.id), "message_id": str(record.message_id),
                  "is_human_takeover": conv.is_human_takeover, "delivery_enabled": False,
                  "notice": "Reply saved. Live delivery is disabled pending provider verification."}
    return result


@router.post("/{conversation_id}/delivery/{outbound_id}/acknowledge", summary="Record owner review without resending or asserting delivery")
async def acknowledge_delivery(conversation_id: uuid.UUID, outbound_id: uuid.UUID,
    seller_id: str = Depends(get_current_owner), db: AsyncSession = Depends(get_db), payload: dict = Depends(verify_token)):
    async with db.begin():
        actor = await account(db, seller_id, owner_only=True, lock=True)
        if payload.get("ver", 0) != (actor.token_version or 0):
            raise HTTPException(401, "Session revoked")
        shop, conv = await locked_conversation(db, seller_id, conversation_id)
        row = (await db.execute(select(OutboundMessage).where(OutboundMessage.shop_id == shop.id,
            OutboundMessage.conversation_id == conv.id, OutboundMessage.id == outbound_id).with_for_update())).scalar_one_or_none()
        if not row:
            raise HTTPException(404, "Delivery record not found")
        if row.status != "review_required":
            raise HTTPException(409, "This record does not require ambiguous-send review")
        row.reviewed_by, row.reviewed_at = uuid.UUID(seller_id), now()
    return {"status": "review_required", "review_recorded": True, "resent": False, "delivered": False}
