"""Authoritative automation policy and epochs, shared by worker, tools and send."""
from dataclasses import dataclass
import uuid
from fastapi import HTTPException
from sqlalchemy import select

from app.core.db import AsyncSessionLocal
from app.core.tenancy import authorized_shop, account
from app.models import Conversation, Shop, Message


class AutomationBlocked(ValueError):
    pass


@dataclass(frozen=True)
class PolicyTicket:
    shop_id: uuid.UUID
    conversation_id: uuid.UUID
    owner_id: uuid.UUID
    buyer_id: str
    channel: str
    mode: str
    owner_version: int
    conversation_version: int
    turn_id: uuid.UUID | None = None
    run_id: uuid.UUID | None = None
    connection_id: uuid.UUID | None = None
    connection_version: int | None = None


async def policy(session, shop_id, buyer_id, channel="tiktok", *, lock=False, expected=None):
    initial = (await session.execute(select(Shop).where(Shop.id == shop_id))).scalar_one_or_none()
    from app.integrations.messaging.contracts import CHANNELS, ProviderError
    if not initial or not initial.owner_id or channel not in CHANNELS:
        raise AutomationBlocked("Unsupported or unavailable channel/shop")
    try:
        shop = await authorized_shop(session, initial.owner_id, shop_id, owner_only=True, lock=lock)
        owner = await account(session, shop.owner_id, owner_only=True)
    except HTTPException as exc:
        raise AutomationBlocked("Inactive shop account") from exc
    query = select(Conversation).where(Conversation.shop_id == shop.id,
        Conversation.seller_id == owner.id, Conversation.channel == channel,
        Conversation.customer_platform_id == buyer_id).execution_options(populate_existing=True)
    if lock:
        query = query.with_for_update()
    conversations = (await session.execute(query)).scalars().all()
    if len(conversations) != 1:
        raise AutomationBlocked("Conversation identity requires reconciliation")
    conv = conversations[0]
    try:
        from app.services.channels import require_connection
        connection = await require_connection(session, conv, check_reply_window=True)
    except ProviderError as error:
        raise AutomationBlocked(error.code) from None
    if not owner.ai_enabled or conv.is_human_takeover or owner.ai_trust_mode not in {"CAUTIOUS", "BALANCED", "AUTOPILOT"}:
        raise AutomationBlocked("Automation is paused")
    from app.models import OutboundMessage
    unresolved = (await session.execute(select(OutboundMessage.id).where(OutboundMessage.shop_id == shop.id,
        OutboundMessage.conversation_id == conv.id, OutboundMessage.status == "review_required",
        OutboundMessage.reviewed_at.is_(None)).limit(1))).scalar_one_or_none()
    if unresolved:
        raise AutomationBlocked("An uncertain submission requires owner review before automation")
    ticket = PolicyTicket(shop.id, conv.id, owner.id, buyer_id, channel, owner.ai_trust_mode,
                          owner.automation_version or 0, conv.policy_version or 0,
                          expected.turn_id if expected else None, expected.run_id if expected else None)
    if connection:
        from dataclasses import replace
        ticket = replace(ticket, connection_id=connection.id, connection_version=connection.version)
    if expected is not None and expected != ticket:
        raise AutomationBlocked("Automation policy changed during processing")
    if ticket.turn_id:
        from app.models import InboundTurn
        from datetime import datetime, timezone
        turn = (await session.execute(select(InboundTurn).where(InboundTurn.shop_id == shop.id,
            InboundTurn.id == ticket.turn_id, InboundTurn.channel == channel, InboundTurn.buyer_id == buyer_id)
            .execution_options(populate_existing=True))).scalar_one_or_none()
        if not turn or turn.status != "processing" or turn.run_id != ticket.run_id or not turn.lease_until or turn.lease_until <= datetime.now(timezone.utc):
            raise AutomationBlocked("Inbound turn lease is no longer authorized")
    return ticket


async def check(ticket, *, tool=False):
    if ticket is None:
        raise AutomationBlocked("A trusted automation context is required")
    async with AsyncSessionLocal() as session:
        await policy(session, ticket.shop_id, ticket.buyer_id, ticket.channel, expected=ticket)
    if tool and ticket.mode != "AUTOPILOT":
        raise AutomationBlocked("This trust mode permits drafts only")


async def take_over(ticket, reason, *, sessions=None):
    async with (sessions or AsyncSessionLocal)() as session, session.begin():
        await policy(session, ticket.shop_id, ticket.buyer_id, ticket.channel, lock=True, expected=ticket)
        conv = (await session.execute(select(Conversation).where(Conversation.shop_id == ticket.shop_id,
            Conversation.id == ticket.conversation_id))).scalar_one()
        conv.is_human_takeover = True
        conv.takeover_reason = reason[:128]
        conv.policy_version += 1


async def record_bargain(ticket, sku, bid):
    from datetime import datetime, timezone
    from app.models import Product
    from app.services.orders import money, OrderError
    try:
        offered = money(bid)
    except OrderError:
        return {"status": "rejected", "reason": "Invalid offer"}
    async with AsyncSessionLocal() as session, session.begin():
        await policy(session, ticket.shop_id, ticket.buyer_id, ticket.channel, lock=True, expected=ticket)
        if ticket.mode != "AUTOPILOT":
            raise AutomationBlocked("Negotiation requires AUTOPILOT")
        products = (await session.execute(select(Product).where(Product.seller_id == ticket.owner_id,
            Product.sku == sku))).scalars().all()
        if len(products) != 1:
            return {"status": "rejected", "reason": "Exact unambiguous SKU required"}
        product = products[0]
        conv = (await session.execute(select(Conversation).where(Conversation.shop_id == ticket.shop_id,
            Conversation.id == ticket.conversation_id))).scalar_one()
        conv.last_bargain_at = datetime.now(timezone.utc)
        conv.bargain_pending_product_id, conv.bargain_offered_price = product.id, float(offered)
        return {"status": "merchant_quote_required", "catalog_price": str(money(product.price)),
                "message_to_user": "No discounted price is authorized. The merchant must approve a validated quote before checkout."}


async def finish(ticket, text, *, faq=False, faq_question=None):
    """Atomically save a draft or outbox intent and complete a fenced input turn.

    The dispatcher independently rechecks current policy under the same locks
    through actual submission. Enqueueing never asserts provider acceptance.
    """
    from app.services.outbox import enqueue
    async with AsyncSessionLocal() as session, session.begin():
        await policy(session, ticket.shop_id, ticket.buyer_id, ticket.channel, lock=True, expected=ticket)
        draft = ticket.mode == "CAUTIOUS" or (ticket.mode == "BALANCED" and not faq)
        if ticket.mode == "BALANCED" and faq:
            from app.models.faq import FAQ
            faqs = (await session.execute(select(FAQ).where(FAQ.seller_id == ticket.owner_id))).scalars().all()
            matches = [f for f in faqs if " ".join(f.question.split()).casefold() == " ".join((faq_question or "").split()).casefold()]
            if len(matches) != 1 or matches[0].answer != text:
                raise AutomationBlocked("Stored FAQ changed or is ambiguous")
        status = "draft"
        if not draft:
            owner = await account(session, ticket.owner_id, owner_only=True)
            conv = (await session.execute(select(Conversation).where(Conversation.shop_id == ticket.shop_id,
                Conversation.id == ticket.conversation_id))).scalar_one()
            key = "ai:" + str(ticket.turn_id or uuid.uuid4())
            await enqueue(session, shop_id=ticket.shop_id, conversation=conv, text=text, command_key=key,
                          source="ai", owner=owner, trust_mode=ticket.mode, faq_question=faq_question)
            status = "pending"
        else:
            session.add(Message(conversation_id=ticket.conversation_id, role="ai", content=text,
                                is_draft=True, delivery_status="draft"))
        if ticket.turn_id:
            from app.models import InboundTurn
            turn = (await session.execute(select(InboundTurn).where(InboundTurn.shop_id == ticket.shop_id,
                InboundTurn.id == ticket.turn_id).with_for_update())).scalar_one()
            turn.status, turn.error_code = "completed", None
        return status
