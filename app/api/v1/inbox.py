from fastapi import APIRouter, Depends, HTTPException, Request, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_
from sqlalchemy.orm import selectinload
from pydantic import BaseModel, Field
from app.core.tenancy import authorized_shop, account
import uuid

from app.core.db import get_db
from app.core.auth import get_current_seller, get_current_owner, verify_token
from app.models import OutboundMessage, InboundTurn, InboundEvent, Message, MessageAttachment
from app.integrations.messaging.contracts import CHANNELS, ProviderError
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
        .where(Conversation.shop_id == shop.id, Conversation.seller_id == shop.owner_id, Conversation.channel.in_(CHANNELS))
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
            "unread_count": conv.unread_count,
            "assigned_to": str(conv.assigned_to) if conv.assigned_to else None,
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
        .where(Conversation.id == conversation_id, Conversation.shop_id == shop.id, Conversation.seller_id == shop.owner_id, Conversation.channel.in_(CHANNELS))
        .options(selectinload(Conversation.messages))
    )
    conv = result.scalar_one_or_none()
    
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
        
    msgs = sorted(conv.messages, key=lambda m: (m.created_at, m.id))
    
    c_stmt = select(Customer).where(Customer.platform_id == conv.customer_platform_id, Customer.shop_id == shop.id, Customer.platform_source == conv.channel)
    c_res = await db.execute(c_stmt)
    cust = c_res.scalars().first()
    
    deliveries = (await db.execute(select(OutboundMessage).where(OutboundMessage.shop_id == shop.id,
        OutboundMessage.conversation_id == conv.id))).scalars().all()
    delivery = {d.message_id: {"outbox_id": str(d.id), "status": d.status, "error_code": d.error_code,
        "attempts": d.attempts, "next_attempt_at": d.available_at if d.status == "retryable" else None,
        "provider_message_id": d.provider_message_id, "delivered": d.delivered_at is not None,
        "delivered_at": d.delivered_at, "read_at": d.read_at,
        "review_required": d.status == "review_required", "reviewed_at": d.reviewed_at,
        "automatic_retry": d.status == "retryable"} for d in deliveries}
    turns = (await db.execute(select(InboundTurn).where(InboundTurn.shop_id == shop.id,
        InboundTurn.conversation_id == conv.id).order_by(InboundTurn.created_at.desc()).limit(20))).scalars().all()
    attachments = (await db.execute(select(MessageAttachment, InboundEvent.message_id).join(InboundEvent,
        InboundEvent.id == MessageAttachment.event_id).join(Message, Message.id == InboundEvent.message_id)
        .where(MessageAttachment.shop_id == shop.id, InboundEvent.shop_id == shop.id,
            Message.conversation_id == conv.id))).all()
    assets = {}
    for asset, message_id in attachments:
        assets.setdefault(message_id, []).append({"id": str(asset.id), "kind": asset.kind, "status": asset.status,
            "content_type": asset.content_type, "size": asset.size, "error_code": asset.error_code,
            "path": f"/seller/inbox/{conv.id}/attachments/{asset.id}"})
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
        "assigned_to": str(conv.assigned_to) if conv.assigned_to else None,
        "unread_count": conv.unread_count,
        "automation_turns": [{"id": str(t.id), "status": t.status, "error_code": t.error_code} for t in turns],
        "takeover_reason": conv.takeover_reason,
        "last_bargain_at": conv.last_bargain_at,
        "bargain_offered_price": conv.bargain_offered_price,
        "messages": [
            {
                "id": str(m.id),
                "role": m.role,
                "is_draft": m.is_draft,
                "delivery_status": "read" if delivery.get(m.id, {}).get("read_at") else "delivered" if delivery.get(m.id, {}).get("delivered_at") else m.delivery_status,
                "delivery": delivery.get(m.id),
                "content": m.content,
                "provider_edited_at": m.provider_edited_at,
                "provider_deleted": m.provider_deleted,
                "attachments": [] if m.provider_deleted else assets.get(m.id, []),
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
        Conversation.channel.in_(CHANNELS))
        .with_for_update().execution_options(populate_existing=True))).scalar_one_or_none()
    if not conv:
        raise HTTPException(404, "Conversation not found")
    actor = await account(db, actor_id)
    if actor.role == "AGENT" and conv.assigned_to and conv.assigned_to != actor.id:
        raise HTTPException(403, "This conversation is assigned to another staff member")
    return shop, conv


class TakeoverRequest(BaseModel):
    enabled: bool | None = None


@router.post("/{conversation_id}/takeover", summary="Change human takeover")
async def toggle_takeover(conversation_id: uuid.UUID, req: TakeoverRequest | None = None,
    seller_id: str = Depends(get_current_seller), db: AsyncSession = Depends(get_db), payload: dict = Depends(verify_token)):
    async with db.begin():
        shop, conv = await locked_conversation(db, seller_id, conversation_id)
        actor = await account(db, seller_id)
        if payload.get("ver", 0) != (actor.token_version or 0):
            raise HTTPException(401, "Session revoked")
        enabled = req.enabled if req and req.enabled is not None else not conv.is_human_takeover
        if not enabled:
            from app.services.channels import require_connection
            try:
                await require_connection(db, conv, check_reply_window=True)
            except ProviderError:
                raise HTTPException(409, "Channel validation or messaging-window review is required before resuming AI") from None
            unresolved = (await db.execute(select(OutboundMessage.id).where(OutboundMessage.shop_id == shop.id,
                OutboundMessage.conversation_id == conv.id, OutboundMessage.status == "review_required",
                OutboundMessage.reviewed_at.is_(None)).limit(1))).scalar_one_or_none()
            if unresolved:
                raise HTTPException(409, "Owner review of the uncertain submission is required before resuming AI")
        if conv.is_human_takeover != enabled:
            conv.is_human_takeover = enabled
            conv.takeover_reason = "MANUAL_TAKEOVER" if enabled else None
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
        from app.services.channels import require_connection
        try:
            await require_connection(db, conv, check_reply_window=True)
        except ProviderError:
            raise HTTPException(409, "Outbound channel binding is unavailable or its reply window has closed") from None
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


class AssignmentRequest(BaseModel):
    assigned_to: uuid.UUID | None = None


@router.post("/{conversation_id}/assignment")
async def assign_conversation(conversation_id: uuid.UUID, req: AssignmentRequest,
        actor_id: str = Depends(get_current_owner), payload: dict = Depends(verify_token), db: AsyncSession = Depends(get_db)):
    async with db.begin():
        owner = await account(db, actor_id, owner_only=True, lock=True)
        if payload.get("ver", 0) != (owner.token_version or 0):
            raise HTTPException(401, "Session revoked")
        assigned = await account(db, req.assigned_to, lock=True) if req.assigned_to else None
        shop, conv = await locked_conversation(db, actor_id, conversation_id)
        if req.assigned_to:
            if assigned.role != "AGENT" or assigned.shop_id != shop.id:
                raise HTTPException(404, "Active staff member not found in this shop")
        if conv.assigned_to != req.assigned_to:
            conv.assigned_to = req.assigned_to
            conv.is_human_takeover, conv.takeover_reason = True, "STAFF_ASSIGNMENT"
            conv.policy_version += 1
        return {"assigned_to": str(conv.assigned_to) if conv.assigned_to else None, "is_human_takeover": conv.is_human_takeover}


class ReadRequest(BaseModel):
    through_message_id: uuid.UUID


@router.post("/{conversation_id}/read")
async def mark_read(conversation_id: uuid.UUID, req: ReadRequest, actor_id: str = Depends(get_current_seller),
        payload: dict = Depends(verify_token), db: AsyncSession = Depends(get_db)):
    async with db.begin():
        # Reading a shared shop inbox does not grant another assignee's send rights.
        from app.core.tenancy import lock_operating_shop
        shop, _ = await lock_operating_shop(db, actor_id, token_version=payload.get("ver", 0))
        conv = (await db.execute(select(Conversation).where(Conversation.id == conversation_id,
            Conversation.shop_id == shop.id, Conversation.seller_id == shop.owner_id,
            Conversation.channel.in_(CHANNELS)).with_for_update())).scalar_one_or_none()
        if conv is None:
            raise HTTPException(404, "Conversation not found")
        message = (await db.execute(select(Message).where(Message.id == req.through_message_id,
            Message.conversation_id == conv.id, Message.role == "user"))).scalar_one_or_none()
        if message is None:
            raise HTTPException(404, "Inbound message not found")
        cursor = (message.created_at, message.id)
        if conv.read_through_at is None or cursor > (conv.read_through_at, conv.read_through_id):
            conv.read_through_at, conv.read_through_id = cursor
            conv.unread_count = (await db.execute(select(func.count(Message.id)).where(Message.conversation_id == conv.id,
                Message.role == "user", or_(Message.created_at > message.created_at,
                    and_(Message.created_at == message.created_at, Message.id > message.id))))).scalar_one()
        return {"unread_count": conv.unread_count}


@router.get("/{conversation_id}/attachments/{attachment_id}")
@limiter.limit("30/minute")
async def private_attachment(request: Request, conversation_id: uuid.UUID, attachment_id: uuid.UUID,
        actor_id: str = Depends(get_current_seller), payload: dict = Depends(verify_token), db: AsyncSession = Depends(get_db)):
    from fastapi.responses import Response
    from app.core.tenancy import lock_operating_shop
    from app.services import channel_media
    from app.services.channels import require_connection
    from app.models import ChannelConnection
    error = None
    async with db.begin():
        shop, _ = await lock_operating_shop(db, actor_id, token_version=payload.get("ver", 0))
        found = (await db.execute(select(MessageAttachment, Conversation, Message).join(InboundEvent,
            InboundEvent.id == MessageAttachment.event_id).join(Message, Message.id == InboundEvent.message_id)
            .join(Conversation, Conversation.id == Message.conversation_id).where(MessageAttachment.id == attachment_id,
                MessageAttachment.shop_id == shop.id, InboundEvent.shop_id == shop.id,
                Conversation.id == conversation_id, Conversation.shop_id == shop.id,
                Conversation.seller_id == shop.owner_id))).one_or_none()
        if found is None:
            raise HTTPException(404, "Attachment not found")
        attachment, conversation, message = found
        if message.provider_deleted:
            raise HTTPException(410, "The sender deleted this message")
        if attachment.status == "available":
            try:
                data, mime = await channel_media.read(shop.owner_id, attachment)
            except ProviderError as failed:
                error = failed.code
        else:
            try:
                connection = await require_connection(db, conversation)
                if not isinstance(connection, ChannelConnection):
                    raise ProviderError("attachment_channel_unavailable")
                data, mime = await channel_media.materialize(db, shop, connection, attachment)
            except ProviderError as failed:
                attachment.status, attachment.error_code = "blocked", failed.code
                error = failed.code
    if error:
        raise HTTPException(409, error)
    return Response(data, media_type=mime, headers={"Cache-Control": "private, no-store",
        "Content-Disposition": 'inline; filename="attachment"', "X-Content-Type-Options": "nosniff"})
