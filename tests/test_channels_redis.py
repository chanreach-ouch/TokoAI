"""Real ARQ crash recovery for a newly bound Telegram lane; synthetic services only."""
import asyncio
from datetime import timedelta
import os
from pathlib import Path
import sys
import uuid
from unittest.mock import AsyncMock

from arq import create_pool
from arq.connections import RedisSettings
import pytest
from sqlalchemy import select, update
from sqlalchemy.engine import make_url

import test_channels_postgres as fixtures
from app.config import settings
from app.models import InboundEvent, InboundTurn, Conversation, Seller, OutboundMessage
from app.services import inbound, outbox

payment_database = fixtures.payment_database
channel_client = fixtures.channel_client


@pytest.mark.asyncio
async def test_bound_channel_real_worker_crash_never_replays_generation(channel_client, monkeypatch):
    redis_url = os.getenv('TOKOAI_TEST_REDIS_URL')
    if not redis_url:
        pytest.skip('Requires fresh isolated Redis database 15 and PostgreSQL')
    target = make_url(redis_url)
    assert target.host in {'localhost', '127.0.0.1'} and target.database == '15'
    client, sessions, owners, shops = channel_client
    row, secret = await fixtures.configured(client, owners[0])
    await fixtures.activate_fixture(sessions, row['id'], pause=False)
    async with sessions.begin() as session:
        await session.execute(update(Seller).where(Seller.id == owners[0]).values(ai_enabled=True, ai_trust_mode='AUTOPILOT'))
    assert (await fixtures.webhook(client, row, secret, fixtures.update_body())).status_code == 200
    async with sessions.begin() as session:
        await session.execute(update(InboundEvent).where(InboundEvent.shop_id == shops[0][0]).values(created_at=outbox.now()-timedelta(seconds=20)))
    marker = uuid.uuid4().hex
    queue, started = 'crash:'+marker, 'crash-started:'+marker
    pool = await create_pool(RedisSettings.from_dsn(redis_url))
    env = {**os.environ, 'TOKOAI_CRASH_SCHEMA':sessions.kw['bind'].get_execution_options()['schema_translate_map'][None],
        'TOKOAI_CRASH_QUEUE':queue, 'TOKOAI_CRASH_STARTED':started,
        'MESSAGING_ACTIVE_KEY':settings.MESSAGING_ACTIVE_KEY,
        'MESSAGING_CREDENTIAL_KEYS':settings.MESSAGING_CREDENTIAL_KEYS.get_secret_value()}
    child = await asyncio.create_subprocess_exec(sys.executable, str(Path(__file__).parent/'helpers/crash_worker.py'),
        env=env, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
    job = None
    try:
        job = await pool.enqueue_job('process_inbound_lane', str(shops[0][0]), '20002', 'telegram', _queue_name=queue)
        async with asyncio.timeout(20):
            while not await pool.get(started):
                assert child.returncode is None, 'Fresh ARQ child exited before generation checkpoint'
                await asyncio.sleep(.1)
        child.kill()  # Only the child created above; this is the intentional crash fault.
        await child.wait()
        async with sessions.begin() as session:
            turn = (await session.execute(select(InboundTurn).where(InboundTurn.shop_id == shops[0][0], InboundTurn.channel == 'telegram'))).scalar_one()
            assert turn.generation_started and turn.quota_reserved and turn.status == 'processing'
            turn.lease_until = outbox.now()-timedelta(seconds=1)
        model = AsyncMock()
        monkeypatch.setattr('app.agent.rag.run_agent', model)
        assert await inbound.run_lane(shops[0][0], '20002', channel='telegram', sessions=sessions) == 'review_required'
        model.assert_not_awaited()
        async with sessions() as session:
            conv = (await session.execute(select(Conversation).where(Conversation.shop_id == shops[0][0], Conversation.channel == 'telegram'))).scalar_one()
            assert conv.is_human_takeover
            assert not (await session.execute(select(OutboundMessage.id).where(OutboundMessage.shop_id == shops[0][0]))).scalars().all()
    finally:
        if child.returncode is None:
            child.kill()
            await child.wait()
        keys = [queue, queue+':health-check', started]
        if job:
            keys += ['arq:job:'+job.job_id, 'arq:in-progress:'+job.job_id, 'arq:retry:'+job.job_id]
        await pool.delete(*keys)
        await pool.aclose()
