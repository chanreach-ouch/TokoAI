"""Redis jobs are notifications. PostgreSQL records own completion and recovery."""
import asyncio
import hashlib
import uuid
from sqlalchemy import select, or_
from app.core.db import AsyncSessionLocal
from app.models import Shop, InboundEvent, InboundTurn, OutboundMessage
from app.services import inbound, outbox


async def process_tiktok_message(ctx, raw_payload):
    # Preserve old raw jobs, but never replay their model/business actions: their
    # previous Redis marker cannot prove whether effects were already committed.
    async with AsyncSessionLocal() as session:
        receipt = await inbound.ingest(session, raw_payload, legacy=True)
    await asyncio.sleep(inbound.QUIET_SECONDS)
    return await inbound.run_lane(receipt['shop_id'], receipt['buyer_id'], sessions=AsyncSessionLocal)


async def process_inbound_lane(ctx, shop_id, buyer_id, channel="tiktok"):
    return await inbound.run_lane(shop_id, buyer_id, channel=channel, sessions=AsyncSessionLocal)


async def dispatch_outbound(ctx, shop_id, outbound_id):
    return await outbox.dispatch(uuid.UUID(shop_id), uuid.UUID(outbound_id))


async def recover_messaging(ctx):
    # Bounded control-plane enumeration, followed by tenant-scoped data queries.
    cursor = ctx.get('messaging_shop_cursor')
    async with AsyncSessionLocal() as session:
        query = select(Shop.id).order_by(Shop.id).limit(50)
        if cursor:
            query = query.where(Shop.id > cursor)
        shops = (await session.execute(query)).scalars().all()
    ctx['messaging_shop_cursor'] = shops[-1] if shops else None
    queued = 0
    for shop_id in shops:
        from app.services.channel_events import recover_receipts
        async with AsyncSessionLocal() as session, session.begin():
            await recover_receipts(session, shop_id)
        await outbox.recover_sending(shop_id)
        async with AsyncSessionLocal() as session:
            buyers = set((await session.execute(select(InboundEvent.channel, InboundEvent.buyer_id).where(InboundEvent.shop_id == shop_id,
                InboundEvent.turn_id.is_(None)).distinct().limit(50))).all())
            buyers.update((await session.execute(select(InboundTurn.channel, InboundTurn.buyer_id).where(InboundTurn.shop_id == shop_id,
                or_(InboundTurn.status.in_(['pending','retryable']) & (InboundTurn.available_at <= outbox.now()),
                    (InboundTurn.status == 'processing') & (InboundTurn.lease_until <= outbox.now())))
                .distinct().limit(50))).all())
            sends = (await session.execute(select(OutboundMessage.id).where(OutboundMessage.shop_id == shop_id,
                OutboundMessage.status.in_(['pending','retryable']), OutboundMessage.available_at <= outbox.now())
                .order_by(OutboundMessage.created_at).limit(50))).scalars().all()
        try:
            for channel, buyer in sorted(buyers):
                key = hashlib.sha256(buyer.encode()).hexdigest()
                await ctx['redis'].enqueue_job('process_inbound_lane', str(shop_id), buyer, channel, _job_id=f'lane:{shop_id}:{channel}:{key}')
                queued += 1
            for outbound_id in sends:
                await ctx['redis'].enqueue_job('dispatch_outbound', str(shop_id), str(outbound_id), _job_id=f'outbound:{outbound_id}')
                queued += 1
        except Exception:
            # Pending DB rows survive Redis outages; a later scan resumes them.
            ctx['messaging_shop_cursor'] = cursor
            return {'status': 'notification_unavailable', 'queued': queued}
    return {'status': 'scanned', 'queued': queued}


async def abandoned_bargain_followup(ctx):
    return {'status': 'disabled', 'reason': 'Follow-up approval/provider contract not implemented'}


async def abandoned_cart_followup(ctx):
    return {'status': 'disabled', 'reason': 'Follow-up approval/provider contract not implemented'}
