"""Transactional outbound intent, fenced attempts and conservative recovery."""
import asyncio
import hashlib
import json
import math
import random
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import select, or_, and_

from app.core.db import AsyncSessionLocal
from app.core.tenancy import account, authorized_shop
from app.models import Conversation, Message, OutboundMessage, DeliveryAttempt, Shop, Seller
from app.services.delivery import DisabledAdapter, DeliveryResult

MAX_ATTEMPTS = 5


def now():
    return datetime.now(timezone.utc)


def backoff(attempt, retry_after=0):
    floor = min(300, 2 ** min(attempt, 8))
    requested = retry_after if isinstance(retry_after, (int, float)) and math.isfinite(retry_after) else 0
    return timedelta(seconds=max(min(3600, max(0, requested)), floor + random.uniform(0, floor * .25)))


def fingerprint(conversation_id, text):
    return hashlib.sha256(json.dumps([str(conversation_id), text], ensure_ascii=False).encode()).hexdigest()


async def lock_for_review(session, shop_id, conversation_id):
    shop = (await session.execute(select(Shop).where(Shop.id == shop_id))).scalar_one()
    await session.execute(select(Seller).where(Seller.id == shop.owner_id).with_for_update())
    await session.execute(select(Shop).where(Shop.id == shop_id).with_for_update())
    return (await session.execute(select(Conversation).where(Conversation.shop_id == shop_id,
        Conversation.id == conversation_id).with_for_update().execution_options(populate_existing=True))).scalar_one()


def pause_for_review(conv, reason):
    if not conv.is_human_takeover:
        conv.policy_version += 1
        conv.is_human_takeover, conv.takeover_reason = True, reason


async def enqueue(session, *, shop_id, conversation, text, command_key, source, owner,
                  actor=None, trust_mode=None, faq_question=None):
    """Caller holds owner/shop/conversation locks and owns the transaction."""
    from app.integrations.messaging.contracts import CAPABILITIES
    maximum = CAPABILITIES.get(conversation.channel, {}).get("max_text") or 4000
    if not isinstance(text, str) or not text.strip() or len(text.encode("utf-16-le")) // 2 > maximum:
        raise HTTPException(422, "Reply exceeds this channel's supported text limit")
    hashed = fingerprint(conversation.id, text)
    existing = (await session.execute(select(OutboundMessage).where(
        OutboundMessage.shop_id == shop_id, OutboundMessage.command_key == command_key))).scalar_one_or_none()
    if existing:
        if existing.request_hash != hashed or existing.source != source or existing.actor_id != (actor.id if actor else None):
            raise HTTPException(409, "Reply request ID already used for different content")
        return existing
    message = Message(conversation_id=conversation.id, role="ai" if source == "ai" else "human_agent",
                      content=text, delivery_status="pending", is_draft=False)
    conversation.updated_at = now()
    session.add(message)
    await session.flush()
    record = OutboundMessage(shop_id=shop_id, channel=conversation.channel, buyer_id=conversation.customer_platform_id,
        conversation_id=conversation.id, message_id=message.id, command_key=command_key, request_hash=hashed,
        source=source, actor_id=actor.id if actor else None, actor_version=(actor.token_version or 0) if actor else None,
        owner_version=owner.automation_version or 0, conversation_version=conversation.policy_version or 0,
        trust_mode=trust_mode or owner.ai_trust_mode, faq_question=faq_question)
    session.add(record)
    if conversation.connection_id:
        from app.services.channels import require_connection
        connection = await require_connection(session, conversation, check_reply_window=True)
        record.connection_id, record.connection_version = connection.id, connection.version
    await session.flush()
    return record


async def authorize(session, row):
    """Locks match takeover/settings/checkout; retained across actual submission."""
    from app.services.automation import AutomationBlocked, PolicyTicket, policy
    initial = (await session.execute(select(Shop).where(Shop.id == row.shop_id))).scalar_one_or_none()
    if not initial or not initial.owner_id:
        raise AutomationBlocked("Shop unavailable")
    owner = await account(session, initial.owner_id, owner_only=True, lock=True)
    await authorized_shop(session, owner.id, row.shop_id, owner_only=True, lock=True)
    conv = (await session.execute(select(Conversation).where(Conversation.shop_id == row.shop_id,
        Conversation.id == row.conversation_id, Conversation.channel == row.channel,
        Conversation.customer_platform_id == row.buyer_id, Conversation.seller_id == owner.id)
        .with_for_update().execution_options(populate_existing=True))).scalar_one_or_none()
    if not conv:
        raise AutomationBlocked("Conversation/channel unavailable")
    from app.integrations.messaging.contracts import ProviderError
    from app.services.channels import require_connection
    try:
        connection = await require_connection(session, conv, expected_version=row.connection_version, check_reply_window=True)
    except ProviderError as error:
        raise AutomationBlocked(error.code) from None
    if (connection.id if connection else None) != row.connection_id:
        raise AutomationBlocked("Outbound channel binding changed")
    unresolved = (await session.execute(select(OutboundMessage.id).where(OutboundMessage.shop_id == row.shop_id,
        OutboundMessage.conversation_id == row.conversation_id, OutboundMessage.status == "review_required",
        OutboundMessage.reviewed_at.is_(None), OutboundMessage.id != row.id).limit(1))).scalar_one_or_none()
    if unresolved:
        raise AutomationBlocked("An earlier submission requires owner review")
    if row.source == "manual":
        actor = await account(session, row.actor_id, lock=True)
        await authorized_shop(session, actor.id, row.shop_id)
        if (actor.token_version or 0) != row.actor_version or (owner.automation_version or 0) != row.owner_version or not conv.is_human_takeover or conv.policy_version != row.conversation_version:
            raise AutomationBlocked("Manual reply authorization changed")
    else:
        ticket = PolicyTicket(row.shop_id, row.conversation_id, owner.id, row.buyer_id, row.channel,
                              row.trust_mode, row.owner_version, row.conversation_version,
                              connection_id=row.connection_id, connection_version=row.connection_version)
        await policy(session, row.shop_id, row.buyer_id, row.channel, expected=ticket)
        if row.trust_mode == "CAUTIOUS":
            raise AutomationBlocked("Draft mode cannot send")
        if row.trust_mode == "BALANCED":
            from app.models.faq import FAQ
            rows = (await session.execute(select(FAQ).where(FAQ.seller_id == owner.id))).scalars().all()
            matches = [f for f in rows if " ".join(f.question.split()).casefold() == " ".join((row.faq_question or "").split()).casefold()]
            text = (await session.execute(select(Message.content).where(Message.conversation_id == conv.id, Message.id == row.message_id))).scalar_one()
            if len(matches) != 1 or matches[0].answer != text:
                raise AutomationBlocked("Stored FAQ changed")


async def set_status(session, row, status, code=None):
    row.status, row.error_code = status, code
    message = (await session.execute(select(Message).where(Message.id == row.message_id,
        Message.conversation_id == row.conversation_id))).scalar_one()
    message.delivery_status = status


async def dispatch(shop_id, outbound_id, *, adapter=None):
    from app.services.automation import AutomationBlocked
    adapter = adapter or DisabledAdapter()
    claim = uuid.uuid4()
    # Persist sending before external I/O. A crash after this commit is ambiguous;
    # recovery NEVER blindly repeats it, even if the actual request never started.
    async with AsyncSessionLocal() as session, session.begin():
        initial = (await session.execute(select(OutboundMessage).where(OutboundMessage.shop_id == shop_id,
            OutboundMessage.id == outbound_id))).scalar_one_or_none()
        if not initial:
            return "missing"
        try:
            await authorize(session, initial)
        except (AutomationBlocked, HTTPException):
            row = (await session.execute(select(OutboundMessage).where(OutboundMessage.shop_id == shop_id,
                OutboundMessage.id == outbound_id).with_for_update())).scalar_one()
            if row.status in {"pending", "retryable"}:
                await set_status(session, row, "blocked", "authorization_changed")
            return row.status
        row = (await session.execute(select(OutboundMessage).where(OutboundMessage.shop_id == shop_id,
            OutboundMessage.id == outbound_id).with_for_update().execution_options(populate_existing=True))).scalar_one()
        if row.status not in {"pending", "retryable"} or row.available_at > now():
            return row.status
        older = (await session.execute(select(OutboundMessage.id).where(OutboundMessage.shop_id == shop_id,
            OutboundMessage.conversation_id == row.conversation_id, OutboundMessage.status.in_(["pending", "sending", "retryable"]),
            or_(OutboundMessage.created_at < row.created_at,
                and_(OutboundMessage.created_at == row.created_at, OutboundMessage.id < row.id))).limit(1))).scalar_one_or_none()
        if older:
            return "waiting"
        if row.attempts >= MAX_ATTEMPTS:
            await set_status(session, row, "failed", "attempts_exhausted")
            return row.status
        row.attempts += 1
        row.claim_id, row.lease_until = claim, now() + timedelta(seconds=60)
        await set_status(session, row, "sending")
        session.add(DeliveryAttempt(outbound_id=row.id, shop_id=shop_id, attempt_number=row.attempts, claim_id=claim))
    async with AsyncSessionLocal() as session, session.begin():
        initial = (await session.execute(select(OutboundMessage).where(OutboundMessage.shop_id == shop_id,
            OutboundMessage.id == outbound_id))).scalar_one()
        try:
            await authorize(session, initial)
        except (AutomationBlocked, HTTPException):
            row = (await session.execute(select(OutboundMessage).where(OutboundMessage.shop_id == shop_id,
                OutboundMessage.id == outbound_id).with_for_update())).scalar_one()
            if row.status == "sending" and row.claim_id == claim:
                await set_status(session, row, "blocked", "authorization_changed")
                attempt = (await session.execute(select(DeliveryAttempt).where(DeliveryAttempt.shop_id == shop_id,
                    DeliveryAttempt.outbound_id == row.id, DeliveryAttempt.claim_id == claim))).scalar_one()
                attempt.status, attempt.error_code, attempt.finished_at = "rejected", "authorization_changed", now()
            return row.status
        row = (await session.execute(select(OutboundMessage).where(OutboundMessage.shop_id == shop_id,
            OutboundMessage.id == outbound_id).with_for_update().execution_options(populate_existing=True))).scalar_one()
        if row.status != "sending" or row.claim_id != claim or row.lease_until <= now():
            return row.status
        message = (await session.execute(select(Message).where(Message.id == row.message_id,
            Message.conversation_id == row.conversation_id))).scalar_one()
        if fingerprint(row.conversation_id, message.content) != row.request_hash:
            await set_status(session, row, "blocked", "content_changed")
            attempt = (await session.execute(select(DeliveryAttempt).where(DeliveryAttempt.shop_id == shop_id,
                DeliveryAttempt.outbound_id == row.id, DeliveryAttempt.claim_id == claim))).scalar_one()
            attempt.status, attempt.error_code, attempt.finished_at = "rejected", "content_changed", now()
            return row.status
        try:
            async with asyncio.timeout(10):
                result = (await adapter.send(shop_id=shop_id, channel=row.channel, recipient_id=row.buyer_id,
                                            text=message.content, command_id=str(row.id))).validated()
        except Exception:
            result = DeliveryResult("ambiguous", "transport_outcome_unknown")
        attempt = (await session.execute(select(DeliveryAttempt).where(DeliveryAttempt.shop_id == shop_id,
            DeliveryAttempt.outbound_id == row.id, DeliveryAttempt.claim_id == claim))).scalar_one()
        attempt.status, attempt.error_code, attempt.finished_at = result.kind, result.code, now()
        attempt.provider_message_id = result.provider_message_id if result.kind == "accepted" else None
        if result.kind == "accepted":
            row.provider_message_id = result.provider_message_id
            await set_status(session, row, "sent")  # Provider acceptance, NEVER delivery/read confirmation.
            if row.connection_id:
                from app.services.channel_events import reconcile
                await session.flush()
                await reconcile(session, shop_id, row.connection_id)
        elif result.kind == "ambiguous":
            await set_status(session, row, "review_required", result.code)
            conv = (await session.execute(select(Conversation).where(Conversation.shop_id == shop_id,
                Conversation.id == row.conversation_id))).scalar_one()
            pause_for_review(conv, "DELIVERY_REVIEW")
        elif result.kind == "rejected" and result.retryable and row.attempts < MAX_ATTEMPTS:
            row.available_at = now() + backoff(row.attempts, result.retry_after)
            await set_status(session, row, "retryable", result.code)
        else:
            await set_status(session, row, "failed", result.code)
        return row.status


async def recover_sending(shop_id):
    async with AsyncSessionLocal() as session:
        records = (await session.execute(select(OutboundMessage.id, OutboundMessage.conversation_id).where(
            OutboundMessage.shop_id == shop_id, OutboundMessage.status == "sending", OutboundMessage.lease_until <= now()).limit(100))).all()
    count = 0
    for outbound_id, conversation_id in records:
        async with AsyncSessionLocal() as session, session.begin():
            conv = await lock_for_review(session, shop_id, conversation_id)
            row = (await session.execute(select(OutboundMessage).where(OutboundMessage.shop_id == shop_id,
                OutboundMessage.id == outbound_id).with_for_update().execution_options(populate_existing=True))).scalar_one()
            if row.status != "sending" or row.lease_until > now():
                continue
            await set_status(session, row, "review_required", "sender_interrupted")
            pause_for_review(conv, "DELIVERY_REVIEW")
            attempt = (await session.execute(select(DeliveryAttempt).where(DeliveryAttempt.shop_id == shop_id,
                DeliveryAttempt.outbound_id == row.id, DeliveryAttempt.claim_id == row.claim_id))).scalar_one_or_none()
            if attempt and attempt.status == "sending":
                attempt.status, attempt.error_code, attempt.finished_at = "ambiguous", "sender_interrupted", now()
            count += 1
    return count
