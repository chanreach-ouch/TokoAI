from arq.connections import RedisSettings
from arq.cron import cron
from app.config import settings
from app.worker.tasks import process_tiktok_message, process_inbound_lane, dispatch_outbound, recover_messaging
from app.api.v1.operations import WORKER_HEALTH_KEY, database_ready
from app.core.observability import configure_logging
import logging
import json
from pathlib import Path
import asyncio

LOGGING_CONFIG = json.loads((Path(__file__).parents[1] / "core/logging.json").read_text(encoding="utf-8"))


async def startup(ctx):
    configure_logging()
    from app.core.auth import get_signing_key
    get_signing_key()
    from app.core.runtime_config import validate_test_controls
    validate_test_controls(settings.APP_ENV)
    async with asyncio.timeout(5):
        if not await database_ready():
            raise RuntimeError("Worker schema is not ready; reviewed migrations are required")
    logging.getLogger(__name__).info("worker_started", extra={"safe_event": "worker_started"})


async def shutdown(ctx):
    from app.core.db import engine
    from app.core.redis import close_pools
    await close_pools()
    await engine.dispose()
    logging.getLogger(__name__).info("worker_stopped", extra={"safe_event": "worker_stopped"})

class WorkerSettings:
    on_startup = startup
    on_shutdown = shutdown
    log_results = False
    health_check_interval = 10
    health_check_key = WORKER_HEALTH_KEY
    functions = [process_tiktok_message, process_inbound_lane, dispatch_outbound]
    # PostgreSQL, not ARQ result retention, is the authoritative completion ledger.
    keep_result = 0
    max_jobs = 10
    job_timeout = 300
    cron_jobs = [cron(recover_messaging, second=set(range(0, 60, 5)), run_at_startup=True)]
    redis_settings = RedisSettings.from_dsn(settings.REDIS_URL)
