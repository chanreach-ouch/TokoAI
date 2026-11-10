"""Kill an actual ARQ process after its durable generation checkpoint."""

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
from sqlalchemy import select
from sqlalchemy.engine import make_url

import test_durable_messaging as durable
from app.models import InboundTurn, Conversation
from app.services import inbound, outbox

payment_database = durable.payment_database
commerce = durable.commerce
messaging = durable.messaging


@pytest.mark.asyncio
async def test_killed_real_arq_worker_recovers_to_review_without_generation_replay(
    messaging, monkeypatch
):
    dsn = os.getenv("TOKOAI_TEST_REDIS_URL")
    if not dsn:
        pytest.skip("Requires explicitly configured disposable Redis database 15")
    url = make_url(dsn)
    assert url.host in {"127.0.0.1", "localhost"} and url.database == "15"
    sessions, _, shops, _ = messaging
    receipt, _ = await durable.event(messaging)
    await durable.ready(messaging)
    marker = uuid.uuid4().hex
    queue, started = "crash:" + marker, "crash-started:" + marker
    pool = await create_pool(RedisSettings.from_dsn(dsn))
    schema = sessions.kw["bind"].get_execution_options()["schema_translate_map"][None]
    env = {
        **os.environ,
        "TOKOAI_CRASH_SCHEMA": schema,
        "TOKOAI_CRASH_QUEUE": queue,
        "TOKOAI_CRASH_STARTED": started,
    }
    child = await asyncio.create_subprocess_exec(
        sys.executable,
        str(Path(__file__).parent / "helpers/crash_worker.py"),
        env=env,
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.DEVNULL,
    )
    job = None
    try:
        job = await pool.enqueue_job(
            "process_inbound_lane",
            str(shops[0][0]),
            receipt["buyer_id"],
            _queue_name=queue,
        )
        async with asyncio.timeout(45):
            while not await pool.exists(started):
                assert child.returncode is None, (
                    "Disposable ARQ child exited before checkpoint"
                )
                await asyncio.sleep(0.1)
        child.kill()
        await child.wait()
        async with sessions.begin() as session:
            turn = (
                await session.execute(
                    select(InboundTurn).where(InboundTurn.shop_id == shops[0][0])
                )
            ).scalar_one()
            assert (
                turn.generation_started
                and turn.quota_reserved
                and turn.status == "processing"
            )
            turn.lease_until = outbox.now() - timedelta(seconds=1)
        model = AsyncMock()
        monkeypatch.setattr("app.agent.rag.run_agent", model)
        assert (
            await inbound.run_lane(shops[0][0], receipt["buyer_id"])
            == "review_required"
        )
        model.assert_not_awaited()
        async with sessions() as session:
            conv = (
                await session.execute(
                    select(Conversation).where(Conversation.shop_id == shops[0][0])
                )
            ).scalar_one()
            assert conv.is_human_takeover
    finally:
        if child.returncode is None:
            child.kill()
            await child.wait()
        keys = [queue, queue + ":health-check", started]
        if job:
            keys.extend(
                [
                    "arq:job:" + job.job_id,
                    "arq:in-progress:" + job.job_id,
                    "arq:retry:" + job.job_id,
                ]
            )
        await pool.delete(*keys)  # only keys belonging to this unique test
        await pool.aclose()
