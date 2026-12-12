"""Bounded NORMAL stop/restart rehearsal, only for the runtime-owned Redis.

The host operator stops/starts the exact labeled container between stages.
The script never controls Docker, cleans a queue or connects to original data.
"""

import argparse
import asyncio
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import time
import uuid

import httpx
from sqlalchemy import select, update, text, func

from scripts.pilot.common import guard, install_external_stubs


async def run(stage):
    guard()
    install_external_stubs()
    from app.core.db import AsyncSessionLocal, engine
    from app.core.redis import close_pools
    from app.models import InboundEvent, InboundTurn, OutboundMessage
    from app.main import app
    from arq import create_pool
    from arq.connections import RedisSettings
    from arq.worker import Worker
    from app.worker import tasks

    root = Path("/app/.venv/redis-fault")
    root.mkdir(exist_ok=True)
    actor = json.loads(
        Path("/app/.venv/pilot/merchant-state-private.json").read_text()
    )[0]
    run_id = os.environ["TOKOAI_PILOT_RUN"]
    key = "pilot9:" + run_id
    buyer = "998899"
    async with AsyncSessionLocal() as session:
        assert (
            await session.scalar(text("SELECT run_id FROM synthetic_pilot_guard"))
            == run_id
        )
    started = time.perf_counter()
    result = {
        "stage": stage,
        "owned_run": run_id,
        "normal_restart_only": True,
        "original_services_used": False,
    }
    try:
        if stage == "prepare":
            pool = await create_pool(
                RedisSettings.from_dsn(os.environ["TOKOAI_TEST_REDIS_URL"])
            )
            try:
                async with pool.pipeline(transaction=True) as transaction:
                    transaction.set(key + ":raw", 1)
                    transaction.incr(key + ":raw")
                    await transaction.execute()
                job = await pool.enqueue_job(
                    "process_inbound_lane",
                    actor["shop_id"],
                    buyer,
                    "telegram",
                    _queue_name=key + ":queue",
                    _job_id=key + ":job",
                )
                assert job and await pool.get(key + ":raw") == b"2"
                result.update(
                    {"raw_transaction_value": 2, "pending_arq_job_created": True}
                )
            finally:
                await pool.aclose()
        elif stage == "outage":
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app, client=("127.9.9.1", 12345)),
                base_url="http://pilot.test",
            ) as client:
                login = await client.post(
                    "/api/v1/auth/login",
                    json={"email": actor["email"], "password": actor["password"]},
                )
                assert login.status_code == 503
                source = "price " + actor["profile"]["product"]["sku"]
                body = {
                    "update_id": 2510000,
                    "message": {
                        "message_id": 2510000,
                        "date": int(datetime.now(timezone.utc).timestamp()),
                        "from": {"id": int(buyer), "is_bot": False},
                        "chat": {"id": int(buyer), "type": "private"},
                        "text": source,
                    },
                }
                response = await client.post(
                    actor["channel"]["webhook_path"],
                    headers={
                        "X-Telegram-Bot-Api-Secret-Token": actor["webhook_secret"]
                    },
                    json=body,
                )
                assert response.status_code == 200
                async with AsyncSessionLocal() as session:
                    event = (
                        await session.execute(
                            select(InboundEvent).where(
                                InboundEvent.shop_id == uuid.UUID(actor["shop_id"]),
                                InboundEvent.channel == "telegram",
                                InboundEvent.buyer_id == buyer,
                            )
                        )
                    ).scalar_one()
                    assert event.payload["text"] == source and event.turn_id is None
            result.update(
                {
                    "login_http": 503,
                    "webhook_http": 200,
                    "postgres_input_retained_without_notification": True,
                }
            )
        elif stage == "recover":
            pool = await create_pool(
                RedisSettings.from_dsn(os.environ["TOKOAI_TEST_REDIS_URL"])
            )
            try:
                assert await pool.get(key + ":raw") == b"2"
                assert await pool.zscore(key + ":queue", key + ":job") is not None
                async with AsyncSessionLocal.begin() as session:
                    await session.execute(
                        update(InboundEvent)
                        .where(
                            InboundEvent.shop_id == uuid.UUID(actor["shop_id"]),
                            InboundEvent.buyer_id == buyer,
                            InboundEvent.turn_id.is_(None),
                        )
                        .values(
                            created_at=datetime.now(timezone.utc)
                            - timedelta(seconds=20)
                        )
                    )
                worker = Worker(
                    [tasks.process_inbound_lane],
                    redis_pool=pool,
                    queue_name=key + ":queue",
                    burst=True,
                    handle_signals=False,
                    log_results=False,
                    keep_result=30,
                    poll_delay=0.05,
                    max_jobs=1,
                )
                worker_start = time.perf_counter()
                async with asyncio.timeout(20):
                    await worker.async_run()
                elapsed = (time.perf_counter() - worker_start) * 1000
                async with AsyncSessionLocal() as session:
                    turn = (
                        await session.execute(
                            select(InboundTurn).where(
                                InboundTurn.shop_id == uuid.UUID(actor["shop_id"]),
                                InboundTurn.channel == "telegram",
                                InboundTurn.buyer_id == buyer,
                            )
                        )
                    ).scalar_one()
                    assert turn.status == "completed"
                    count = await session.scalar(
                        select(func.count())
                        .select_from(OutboundMessage)
                        .where(
                            OutboundMessage.shop_id == uuid.UUID(actor["shop_id"]),
                            OutboundMessage.buyer_id == buyer,
                        )
                    )
                    assert count == 1
                assert (
                    await tasks.process_inbound_lane(
                        {}, actor["shop_id"], buyer, "telegram"
                    )
                    == "waiting"
                )
                result.update(
                    {
                        "raw_transaction_retained": True,
                        "pending_arq_job_retained": True,
                        "real_arq_worker_completed": True,
                        "worker_elapsed_ms": round(elapsed, 3),
                        "outbox_effects": count,
                        "replay_result": "waiting",
                    }
                )
            finally:
                await pool.aclose()
        else:
            raise ValueError("Unknown fault stage")
        result["status"] = "PASS"
    except Exception as error:
        result.update(status="FAIL", failure=type(error).__name__)
        raise
    finally:
        result["elapsed_ms"] = round((time.perf_counter() - started) * 1000, 3)
        with (root / (stage + ".json")).open("x") as stream:
            json.dump(result, stream, indent=2)
        await close_pools()
        await engine.dispose()
        print(json.dumps(result), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--stage", choices=["prepare", "outage", "recover"], required=True
    )
    asyncio.run(run(parser.parse_args().stage))
