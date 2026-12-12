"""Verified channel events enter the existing PostgreSQL ledger, never a second queue."""
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
import uuid

from fastapi import HTTPException
from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert

from app.core.tenancy import authorized_shop
from app.integrations.messaging.contracts import ProviderError
from app.models import Shop, ChannelConnection, InboundEvent, InboundTurn, Conversation, Message, MessageAttachment, ProviderReceipt, OutboundMessage
from app.services.channel_secrets import seal
from app.services.outbox import pause_for_review


def digest(event):
    data = asdict(event)
    data["occurred_at"] = event.occurred_at.isoformat()
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


async def available(session, row, *, expected_version=None):
    owner_id = (await session.execute(select(Shop.owner_id).where(Shop.id == row.shop_id))).scalar_one()
    shop = await authorized_shop(session, owner_id, row.shop_id, owner_only=True, lock=True)
    row = (await session.execute(select(ChannelConnection).where(ChannelConnection.id == row.id,
        ChannelConnection.shop_id == shop.id).with_for_update().execution_options(populate_existing=True))).scalar_one()
    if row.status != "verified" or not row.identity_confirmed or not row.inbound_enabled or not row.encrypted_credentials or (row.expires_at and row.expires_at <= datetime.now(timezone.utc)) or (expected_version is not None and row.version != expected_version):
        raise HTTPException(409, "Channel ingress is not enabled or its configuration changed")
    return shop, row


async def reserve_receipt(session, row, event, hashed):
    now = datetime.now(timezone.utc)
    added = (await session.execute(insert(ProviderReceipt).values(id=uuid.uuid4(), shop_id=row.shop_id,
        connection_id=row.id, provider=row.provider, buyer_id=event.buyer_id,
        event_key=event.event_id, kind=event.kind, provider_message_id=event.message_id,
        payload_hash=hashed, text=event.text, occurred_at=event.occurred_at, sequence=event.sequence,
        applied_at=now if event.kind == "message" else None,
        resolution="ingested" if event.kind == "message" else None, created_at=now)
        .on_conflict_do_nothing(constraint="uq_provider_receipt_event").returning(ProviderReceipt.id))).scalar_one_or_none()
    receipt = (await session.execute(select(ProviderReceipt).where(ProviderReceipt.shop_id == row.shop_id,
        ProviderReceipt.connection_id == row.id, ProviderReceipt.event_key == event.event_id))).scalar_one()
    if receipt.payload_hash != hashed or receipt.kind != event.kind or receipt.buyer_id != event.buyer_id:
        raise HTTPException(409, "Provider event identity was reused with different content")
    return receipt, added


async def persist(session, row, events, *, expected_version=None):
    """Caller owns the transaction; authenticate first, then lock owner/shop/channel."""
    shop, row = await available(session, row, expected_version=expected_version)
    receipts = []
    for event in events:
        if event.account_id != row.external_account_id:
            raise ProviderError("recipient_mismatch")
        hashed = digest(event)
        ledger, added = await reserve_receipt(session, row, event, hashed)
        if event.kind != "message":
            await apply_receipt(session, ledger)
            receipts.append({"event_id": str(ledger.id), "duplicate": added is None, "kind": event.kind})
            continue
        if added is None:
            existing = (await session.execute(select(InboundEvent).where(InboundEvent.shop_id == shop.id,
                InboundEvent.connection_id == row.id, InboundEvent.channel == row.provider,
                InboundEvent.buyer_id == event.buyer_id, InboundEvent.provider_event_id == event.event_id))).scalar_one_or_none()
            if existing is None or existing.payload_hash != hashed:
                raise HTTPException(409, "Provider ledger requires reconciliation; input was not replayed")
            receipts.append({"event_id": str(existing.id), "shop_id": str(shop.id), "buyer_id": event.buyer_id,
                "channel": row.provider, "duplicate": True, "kind": "message"})
            continue
        previous = (await session.execute(select(func.max(InboundEvent.provider_occurred_at)).join(InboundTurn,
            InboundTurn.id == InboundEvent.turn_id).where(InboundEvent.shop_id == shop.id,
            InboundEvent.channel == row.provider, InboundEvent.buyer_id == event.buyer_id,
            InboundTurn.status.in_(["completed", "processing", "review_required"])))).scalar_one()
        late = previous is not None and event.occurred_at < previous
        event_id = uuid.uuid4()
        attachment_ids = [uuid.uuid4() for _ in event.attachments]
        data = {"channel": row.provider, "message_id": event.message_id, "sender_id": event.buyer_id,
            "recipient_id": event.account_id, "text": event.text, "attachments": [],
            "attachment_ids": [str(identity) for identity in attachment_ids]}
        inserted = (await session.execute(insert(InboundEvent).values(id=event_id, shop_id=shop.id,
            channel=row.provider, buyer_id=event.buyer_id, provider_event_id=event.event_id,
            provider_message_id=event.message_id, connection_id=row.id, connection_version=row.version,
            provider_occurred_at=event.occurred_at, provider_sequence=event.sequence,
            payload_hash=hashed, payload=data, legacy_review_required=late,
            created_at=datetime.now(timezone.utc)).on_conflict_do_nothing(constraint="uq_inbound_event")
            .returning(InboundEvent.id))).scalar_one_or_none()
        saved = (await session.execute(select(InboundEvent).where(InboundEvent.shop_id == shop.id,
            InboundEvent.channel == row.provider, InboundEvent.buyer_id == event.buyer_id,
            InboundEvent.provider_event_id == event.event_id))).scalar_one()
        if saved.payload_hash != hashed or saved.connection_id != row.id:
            raise HTTPException(409, "Provider event identity was reused with different content")
        if inserted:
            for identity, source in zip(attachment_ids, event.attachments):
                session.add(MessageAttachment(id=identity, shop_id=shop.id, connection_id=row.id,
                    provider=row.provider, event_id=saved.id, kind=str(source.get("kind", "unsupported"))[:32],
                    encrypted_source=seal(source, shop_id=shop.id, object_id=identity, provider=row.provider, purpose="attachment")))
        receipts.append({"event_id": str(saved.id), "shop_id": str(shop.id), "buyer_id": event.buyer_id,
            "channel": row.provider, "duplicate": inserted is None, "kind": "message"})
    await session.flush()
    # Control updates may precede their original message/provider acceptance.
    await reconcile(session, shop.id, row.id)
    return receipts


async def apply_receipt(session, receipt):
    if receipt.applied_at is not None:
        return
    now = datetime.now(timezone.utc)
    if receipt.kind in {"delivery", "read"}:
        if receipt.provider_message_id is None:
            receipt.resolution, receipt.applied_at = "unmapped_watermark", now
            return  # Local enqueue timestamps are never provider delivery proof.
        rows = (await session.execute(select(OutboundMessage).where(OutboundMessage.shop_id == receipt.shop_id,
            OutboundMessage.connection_id == receipt.connection_id, OutboundMessage.channel == receipt.provider,
            OutboundMessage.buyer_id == receipt.buyer_id, OutboundMessage.provider_message_id == receipt.provider_message_id,
            OutboundMessage.status == "sent").with_for_update())).scalars().all()
        if len(rows) != 1:
            return
        out = rows[0]
        out.delivered_at = min(out.delivered_at or receipt.occurred_at, receipt.occurred_at)
        if receipt.kind == "read":
            out.read_at = max(out.read_at or receipt.occurred_at, receipt.occurred_at)
        receipt.resolution, receipt.applied_at = "matched_provider_id", now
        return
    conversation = (await session.execute(select(Conversation).where(Conversation.shop_id == receipt.shop_id,
        Conversation.connection_id == receipt.connection_id, Conversation.channel == receipt.provider,
        Conversation.customer_platform_id == receipt.buyer_id).with_for_update())).scalar_one_or_none()
    if conversation is None:
        if receipt.kind != "handoff":
            return
        owner_id = (await session.execute(select(Shop.owner_id).where(Shop.id == receipt.shop_id))).scalar_one()
        conversation = Conversation(shop_id=receipt.shop_id, seller_id=owner_id, channel=receipt.provider,
            connection_id=receipt.connection_id, customer_platform_id=receipt.buyer_id)
        session.add(conversation)
        await session.flush()
    if receipt.kind in {"edited", "deleted"}:
        event = (await session.execute(select(InboundEvent).where(InboundEvent.shop_id == receipt.shop_id,
            InboundEvent.connection_id == receipt.connection_id, InboundEvent.channel == receipt.provider,
            InboundEvent.buyer_id == receipt.buyer_id, InboundEvent.provider_message_id == receipt.provider_message_id)
            .with_for_update())).scalar_one_or_none()
        if event is None:
            return
        event.legacy_review_required = True  # Never replay original business effects after an edit.
        if event.message_id is None:
            return
        message = (await session.execute(select(Message).where(Message.id == event.message_id,
            Message.conversation_id == conversation.id).with_for_update())).scalar_one()
        newer = message.provider_edited_at is None or (receipt.occurred_at, receipt.sequence or 0) >= (message.provider_edited_at, message.provider_edit_sequence or 0)
        if not message.provider_deleted and (receipt.kind == "deleted" or newer):
            message.content = "[Message deleted by sender]" if receipt.kind == "deleted" else receipt.text
            message.provider_deleted = receipt.kind == "deleted"
            message.provider_edited_at = receipt.occurred_at
            message.provider_edit_sequence = receipt.sequence
    pause_for_review(conversation, "PROVIDER_HANDOFF" if receipt.kind == "handoff" else "PROVIDER_MESSAGE_CHANGED")
    pending = (await session.execute(select(OutboundMessage).where(OutboundMessage.shop_id == receipt.shop_id,
        OutboundMessage.conversation_id == conversation.id, OutboundMessage.status.in_(["pending", "retryable"]))
        .with_for_update())).scalars().all()
    for out in pending:
        out.status, out.error_code = "blocked", "provider_conversation_changed"
        message = (await session.execute(select(Message).where(Message.conversation_id == conversation.id,
            Message.id == out.message_id))).scalar_one()
        message.delivery_status = "blocked"
    receipt.resolution, receipt.applied_at = "history_preserved_review", now


async def reconcile(session, shop_id, connection_id=None):
    query = select(ProviderReceipt).where(ProviderReceipt.shop_id == shop_id, ProviderReceipt.applied_at.is_(None))
    if connection_id is not None:
        query = query.where(ProviderReceipt.connection_id == connection_id)
    receipts = (await session.execute(query.order_by(func.coalesce(ProviderReceipt.last_checked_at, ProviderReceipt.created_at), ProviderReceipt.id).limit(100)
        .with_for_update())).scalars().all()
    for receipt in receipts:
        await apply_receipt(session, receipt)
        receipt.last_checked_at = datetime.now(timezone.utc)


async def recover_receipts(session, shop_id):
    """Bounded projection recovery, including paused accounts; never runs AI/sends."""
    from app.models import Seller
    owner_id = (await session.execute(select(Shop.owner_id).where(Shop.id == shop_id))).scalar_one_or_none()
    if owner_id is None:
        return
    await session.execute(select(Seller).where(Seller.id == owner_id).with_for_update())
    await session.execute(select(Shop).where(Shop.id == shop_id).with_for_update())
    await reconcile(session, shop_id)
