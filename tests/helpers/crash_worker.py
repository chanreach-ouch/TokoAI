"""Disposable real ARQ crash probe; never calls a model or provider."""

import asyncio
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from arq import create_pool
from arq.connections import RedisSettings
from arq.worker import Worker
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine


async def main():
    from app.services import inbound, outbox, automation
    from app.worker import tasks
    from app.agent import rag

    dsn = os.environ["TOKOAI_TEST_POSTGRES_URL"]
    url = make_url(dsn)
    schema = os.environ["TOKOAI_CRASH_SCHEMA"]
    if (
        url.database != "tokoai_payment_test"
        or url.host not in {"localhost", "127.0.0.1"}
        or not re.fullmatch(r"payment_test_[0-9a-f]{32}", schema)
    ):
        raise RuntimeError("Disposable database required")
    redis_url = os.environ["TOKOAI_TEST_REDIS_URL"]
    redis_target = make_url(redis_url)
    if (
        redis_target.host not in {"localhost", "127.0.0.1"}
        or redis_target.database != "15"
    ):
        raise RuntimeError("Disposable Redis required")
    engine = create_async_engine(dsn)
    sessions = async_sessionmaker(
        engine.execution_options(schema_translate_map={None: schema}),
        expire_on_commit=False,
    )
    for module in (inbound, outbox, automation, tasks):
        module.AsyncSessionLocal = sessions
    pool = await create_pool(RedisSettings.from_dsn(redis_url))

    async def checkpoint(*args, **kwargs):
        await pool.set(os.environ["TOKOAI_CRASH_STARTED"], "1", ex=120)
        await asyncio.Event().wait()

    rag.run_agent = checkpoint
    worker = Worker(
        [tasks.process_inbound_lane],
        redis_pool=pool,
        queue_name=os.environ["TOKOAI_CRASH_QUEUE"],
        handle_signals=False,
        log_results=False,
        keep_result=0,
        poll_delay=0.05,
    )
    await worker.async_run()


if __name__ == "__main__":
    asyncio.run(main())
