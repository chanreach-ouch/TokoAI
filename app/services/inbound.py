"""PostgreSQL owns ingestion, immutable batches and crash recovery; Redis wakes it."""
import asyncio
import hashlib
import json
import uuid
from dataclasses import replace
from datetime import timedelta
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field, StrictStr, field_validator
from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert

from app.core.db import AsyncSessionLocal
from app.core.tenancy import authorized_shop, account
from app.models import Shop, InboundEvent, InboundTurn, Conversation, Customer, Message
from app.services.automation import AutomationBlocked, policy, check, take_over, finish
from app.services.outbox import now, backoff

QUIET_SECONDS = 2.5
MAX_ATTEMPTS = 5


class InboundReviewRequired(AutomationBlocked):
    pass


class AttachmentPayload(BaseModel):
    url: str | None = Field(default=None, max_length=4096)


class Attachment(BaseModel):
    type: str = Field(max_length=32)
    url: str | None = Field(default=None, max_length=4096)
    payload: AttachmentPayload | None = None


class InboundPayload(BaseModel):
    model_config = ConfigDict(extra="ignore")
    channel: Literal["tiktok"] = "tiktok"
    message_id: StrictStr = Field(min_length=1, max_length=256)
    sender_id: StrictStr = Field(min_length=1, max_length=256)
    recipient_id: StrictStr = Field(min_length=1, max_length=256)
    text: str = Field(default="", max_length=8000)
    image_url: str | None = Field(default=None, max_length=4096)
    media_url: str | None = Field(default=None, max_length=4096)
    audio_url: str | None = Field(default=None, max_length=4096)
    attachments: list[Attachment] = Field(default_factory=list, max_length=5)

    @field_validator("text", "attachments", mode="before")
    @classmethod
    def empty_media_fields(cls, value, info):
        return ("" if info.field_name == "text" else []) if value is None else value


async def ingest(session, raw, *, legacy=False):
    if len(raw) > 65536:
        raise HTTPException(413, "Inbound event exceeds size limit")
    try:
        payload = InboundPayload.model_validate_json(raw)
    except ValueError as exc:
        raise HTTPException(422, "Unsupported normalized inbound event") from exc
    data = payload.model_dump(mode="json")
    digest = hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    async with session.begin():
        shop = (await session.execute(select(Shop).where(Shop.tiktok_page_id == payload.recipient_id))).scalar_one_or_none()
        if not shop or not shop.owner_id:
            raise HTTPException(404, "Unknown channel binding")
        event_id = uuid.uuid4()
        result = await session.execute(insert(InboundEvent).values(id=event_id, shop_id=shop.id,
            channel="tiktok", buyer_id=payload.sender_id, provider_event_id=payload.message_id,
            payload_hash=digest, payload=data, legacy_review_required=legacy).on_conflict_do_nothing(constraint="uq_inbound_event").returning(InboundEvent.id))
        inserted = result.scalar_one_or_none()
        event = (await session.execute(select(InboundEvent).where(InboundEvent.shop_id == shop.id,
            InboundEvent.channel == "tiktok", InboundEvent.buyer_id == payload.sender_id,
            InboundEvent.provider_event_id == payload.message_id))).scalar_one()
        if event.payload_hash != digest:
            raise HTTPException(409, "Event identity reused with different content")
        return {"event_id": str(event.id), "shop_id": str(shop.id), "buyer_id": payload.sender_id, "duplicate": inserted is None}


async def notify(receipt):
    from app.core.redis import redis_pool, get_arq_pool
    try:
        async with asyncio.timeout(1):
            # Advisory only: never suppress DB ingestion/recovery using this marker.
            fresh = await redis_pool.set("msg:" + receipt["event_id"], "1", nx=True, ex=86400)
            if fresh:
                pool = await get_arq_pool()
                await pool.enqueue_job("process_inbound_lane", receipt["shop_id"], receipt["buyer_id"],
                                       _defer_by=timedelta(seconds=QUIET_SECONDS), _job_id="lane:" + receipt["shop_id"] + ":" + hashlib.sha256(receipt["buyer_id"].encode()).hexdigest())
        return True
    except Exception:
        return False  # Durable PostgreSQL pending rows are recovered by cron/startup.


async def claim_turn(shop_id, buyer_id, sessions):
    async with sessions() as session, session.begin():
        turn = (await session.execute(select(InboundTurn).where(InboundTurn.shop_id == shop_id,
            InboundTurn.channel == "tiktok", InboundTurn.buyer_id == buyer_id,
            InboundTurn.status.in_(["pending", "retryable", "processing"]))
            .order_by(InboundTurn.created_at).with_for_update())).scalars().first()
        if turn and turn.status == "processing":
            if turn.lease_until and turn.lease_until > now():
                return None
            if turn.generation_started:
                turn.status, turn.error_code = "review_required", "generation_interrupted"
                return turn.id, None
        if turn and turn.available_at > now():
            return None
        if not turn:
            latest = (await session.execute(select(func.max(InboundEvent.created_at)).where(InboundEvent.shop_id == shop_id,
                InboundEvent.channel == "tiktok", InboundEvent.buyer_id == buyer_id, InboundEvent.turn_id.is_(None)))).scalar_one()
            events = (await session.execute(select(InboundEvent).where(InboundEvent.shop_id == shop_id,
                InboundEvent.channel == "tiktok", InboundEvent.buyer_id == buyer_id, InboundEvent.turn_id.is_(None))
                .order_by(InboundEvent.created_at, InboundEvent.id).limit(10).with_for_update())).scalars().all()
            if not events or (latest + timedelta(seconds=QUIET_SECONDS) > now() and events[0].created_at + timedelta(seconds=10) > now()):
                return None
            # Do not collapse distinct voice/image events into a single selected
            # media item. Remaining events stay pending for the next durable turn.
            selected, media_count = [], 0
            for event in events:
                has_media = any(media(event.payload))
                if has_media and media_count:
                    break
                selected.append(event)
                media_count += int(has_media)
            turn = InboundTurn(shop_id=shop_id, buyer_id=buyer_id, channel="tiktok")
            session.add(turn)
            await session.flush()
            for event in selected:
                event.turn_id = turn.id
        if turn.attempts >= MAX_ATTEMPTS:
            turn.status, turn.error_code = "failed", "attempts_exhausted"
            return None
        turn.status, turn.run_id = "processing", uuid.uuid4()
        turn.lease_until, turn.error_code = now() + timedelta(minutes=5), None
        turn.attempts += 1
        return turn.id, turn.run_id


def media(data):
    image, audio = data.get("image_url") or data.get("media_url"), data.get("audio_url")
    for att in data.get("attachments") or []:
        url = (att.get("payload") or {}).get("url") or att.get("url")
        if "audio" in att["type"].lower():
            audio = url
        if "image" in att["type"].lower():
            image = url
    return image, audio


async def prepare_turn(shop_id, turn_id, run_id, sessions):
    async with sessions() as session, session.begin():
        shop = (await session.execute(select(Shop).where(Shop.id == shop_id))).scalar_one()
        shop = await authorized_shop(session, shop.owner_id, shop_id, owner_only=True, lock=True)
        turn = (await session.execute(select(InboundTurn).where(InboundTurn.id == turn_id,
            InboundTurn.shop_id == shop_id).with_for_update().execution_options(populate_existing=True))).scalar_one()
        if turn.status != "processing" or turn.run_id != run_id:
            raise AutomationBlocked("Turn claim changed")
        conv = (await session.execute(select(Conversation).where(Conversation.shop_id == shop_id,
            Conversation.seller_id == shop.owner_id, Conversation.channel == "tiktok",
            Conversation.customer_platform_id == turn.buyer_id).with_for_update())).scalar_one_or_none()
        if not conv:
            conv = Conversation(shop_id=shop_id, seller_id=shop.owner_id, channel="tiktok", customer_platform_id=turn.buyer_id)
            session.add(conv)
            await session.flush()
        turn.conversation_id = conv.id
        events = (await session.execute(select(InboundEvent).where(InboundEvent.shop_id == shop_id,
            InboundEvent.turn_id == turn_id).order_by(InboundEvent.created_at, InboundEvent.id))).scalars().all()
        texts, image, audio = [], None, None
        for event in events:
            data = event.payload
            im, au = media(data)
            image, audio = image or im, audio or au
            if data["text"]:
                texts.append(data["text"])
            if not event.message_id:
                message = Message(conversation_id=conv.id, role="user", content=data["text"] or "Customer sent media",
                    media_type="audio" if au else "image" if im else "text", media_url=au or im)
                session.add(message)
                await session.flush()
                event.message_id = message.id
                conv.updated_at = max(conv.updated_at or event.created_at, event.created_at)
        customer = (await session.execute(select(Customer).where(Customer.shop_id == shop_id,
            Customer.platform_source == "tiktok", Customer.platform_id == turn.buyer_id))).scalar_one_or_none()
        if not customer:
            session.add(Customer(shop_id=shop_id, platform_source="tiktok", platform_id=turn.buyer_id))
        else:
            customer.last_active_at = now()
        return turn.buyer_id, "\n".join(texts), image, audio, shop.escalation_rules or {}


async def execute_turn(shop_id, turn_id, run_id, sessions):
    from app.agent.rag import run_agent
    from app.services.voice_service import transcribe_khmer_voice_note
    from app.models.faq import FAQ
    buyer, text, image, audio, rules = await prepare_turn(shop_id, turn_id, run_id, sessions)
    async with sessions() as session:
        legacy = (await session.execute(select(InboundEvent.id).where(InboundEvent.shop_id == shop_id,
            InboundEvent.turn_id == turn_id, InboundEvent.legacy_review_required.is_(True)).limit(1))).scalar_one_or_none()
        if legacy:
            raise InboundReviewRequired("Legacy raw jobs have no trustworthy completion record")
    # Incoming history commits even when AI is paused/taken over.
    async with sessions() as session, session.begin():
        current = await policy(session, shop_id, buyer, lock=True)
        ticket = replace(current, turn_id=turn_id, run_id=run_id)
        await policy(session, shop_id, buyer, expected=ticket)
        turn = (await session.execute(select(InboundTurn).where(InboundTurn.shop_id == shop_id,
            InboundTurn.id == turn_id).with_for_update())).scalar_one()
        if turn.owner_version is not None and (turn.owner_version, turn.conversation_version, turn.trust_mode) != (ticket.owner_version, ticket.conversation_version, ticket.mode):
            raise AutomationBlocked("Turn policy changed since capture")
        turn.owner_version, turn.conversation_version, turn.trust_mode = ticket.owner_version, ticket.conversation_version, ticket.mode
    keywords = rules.get("custom_trigger_keywords") or []
    if rules.get("escalate_on_complaint", True):
        keywords = [*keywords, "refund", "complaint", "scam", "broken"]
    if any(str(k).casefold() in text.casefold() for k in keywords if k):
        await take_over(ticket, "CUSTOMER_REQUEST")
        raise AutomationBlocked("Human escalation activated")
    # Fence potentially expensive/side-effecting work durably BEFORE it starts.
    # Crash after this checkpoint is review-only, never a blind model/tool replay.
    async with sessions() as session, session.begin():
        await policy(session, shop_id, buyer, lock=True, expected=ticket)
        turn = (await session.execute(select(InboundTurn).where(InboundTurn.shop_id == shop_id,
            InboundTurn.id == turn_id).with_for_update())).scalar_one()
        owner = await account(session, ticket.owner_id, owner_only=True)
        if not turn.quota_reserved:
            if owner.ai_token_usage >= owner.ai_message_limit:
                raise AutomationBlocked("Quota exhausted")
            owner.ai_token_usage += 1
            turn.quota_reserved = True
        turn.generation_started = True
    if audio:
        await check(ticket)
        transcript, duration = await transcribe_khmer_voice_note(audio_url=audio)
        await check(ticket)
        if transcript:
            text = f"[Voice note]: {transcript}\n{text}"
            async with sessions() as session, session.begin():
                await policy(session, shop_id, buyer, lock=True, expected=ticket)
                events = (await session.execute(select(InboundEvent).where(InboundEvent.shop_id == shop_id,
                    InboundEvent.turn_id == turn_id))).scalars().all()
                for event in events:
                    if media(event.payload)[1] == audio:
                        message = (await session.execute(select(Message).where(Message.conversation_id == ticket.conversation_id,
                            Message.id == event.message_id))).scalar_one()
                        message.transcription, message.audio_duration_sec = transcript, duration
                        message.content = f"[Voice note]: {transcript}\n{event.payload['text']}".strip()
                        break
    async with sessions() as session:
        await policy(session, shop_id, buyer, expected=ticket)
        faqs = (await session.execute(select(FAQ).where(FAQ.seller_id == ticket.owner_id))).scalars().all()
        matches = [f.answer for f in faqs if " ".join(f.question.split()).casefold() == " ".join(text.split()).casefold()]
        faq = ticket.mode == "BALANCED" and not image and not audio and len(matches) == 1
    reply = matches[0] if faq else await run_agent(buyer, shop_id, text, [], image_url=image,
        action_id="turn:" + turn_id.hex, policy_ticket=ticket)
    await check(ticket)
    if not reply or not reply.strip():
        raise ValueError("Empty model reply")
    await finish(ticket, reply.strip(), faq=faq, faq_question=text)


async def run_lane(shop_id, buyer_id, *, sessions=None):
    sessions = sessions or AsyncSessionLocal
    shop_id = uuid.UUID(str(shop_id))
    lane_key = int.from_bytes(hashlib.sha256(f"{shop_id}:tiktok:{buyer_id}".encode()).digest()[:8], "big", signed=True)
    # A separate connection holds only a transaction-scoped advisory lock. It
    # never holds account/conversation rows during model I/O, so takeover can act.
    async with sessions() as lane, lane.begin():
        if not (await lane.execute(select(func.pg_try_advisory_xact_lock(lane_key)))).scalar_one():
            return "busy"
        claim = await claim_turn(shop_id, buyer_id, sessions)
        if not claim:
            return "waiting"
        turn_id, run_id = claim
        if run_id is None:
            from app.services.outbox import lock_for_review, pause_for_review
            async with sessions() as session, session.begin():
                turn = (await session.execute(select(InboundTurn).where(InboundTurn.shop_id == shop_id,
                    InboundTurn.id == turn_id))).scalar_one()
                if turn.conversation_id:
                    conv = await lock_for_review(session, shop_id, turn.conversation_id)
                    pause_for_review(conv, "PROCESSING_REVIEW")
            return "review_required"
        try:
            await execute_turn(shop_id, turn_id, run_id, sessions)
        except Exception as exc:
            async with sessions() as session, session.begin():
                initial = (await session.execute(select(InboundTurn).where(InboundTurn.shop_id == shop_id,
                    InboundTurn.id == turn_id))).scalar_one()
                conv = None
                if (initial.generation_started or isinstance(exc, InboundReviewRequired)) and initial.conversation_id:
                    from app.services.outbox import lock_for_review
                    conv = await lock_for_review(session, shop_id, initial.conversation_id)
                turn = (await session.execute(select(InboundTurn).where(InboundTurn.shop_id == shop_id,
                    InboundTurn.id == turn_id).with_for_update())).scalar_one()
                if turn.run_id != run_id or turn.status == "completed":
                    return turn.status
                if turn.generation_started or isinstance(exc, InboundReviewRequired):
                    turn.status = "review_required"
                    turn.error_code = "legacy_ingestion_unknown" if isinstance(exc, InboundReviewRequired) else "generation_outcome_unknown"
                    if conv:
                        from app.services.outbox import pause_for_review
                        pause_for_review(conv, "PROCESSING_REVIEW")
                elif isinstance(exc, (AutomationBlocked, HTTPException)):
                    turn.status, turn.error_code = "blocked", "authorization_or_policy_changed"
                else:
                    turn.status = "retryable" if turn.attempts < MAX_ATTEMPTS else "failed"
                    turn.error_code, turn.available_at = "pre_generation_failure", now() + backoff(turn.attempts)
                return turn.status
        return "completed"
