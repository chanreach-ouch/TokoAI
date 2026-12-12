"""Observe actual owned Redis outage/restart without controlling Docker or queues."""

import argparse
import asyncio
from datetime import timedelta
import json
import os
from pathlib import Path

import httpx

from scripts.pilot.common import guard, install_external_stubs


async def main(stage):
    guard()
    install_external_stubs()
    from app.main import app
    from app.config import settings
    from app.core.redis import get_arq_pool, redis_pool, close_pools
    from app.core.db import engine
    from app.api.v1.operations import WORKER_HEALTH_KEY

    key = "release10:" + os.environ["TOKOAI_PILOT_RUN"]
    result = {
        "stage": stage,
        "scope": "owned normal Redis restart only",
        "simulated_only": True,
    }
    try:
        if stage == "prepare":
            async with redis_pool.pipeline(transaction=True) as tx:
                tx.set(key, 1)
                tx.incr(key)
                await tx.execute()
            pool = await get_arq_pool()
            job = await pool.enqueue_job(
                "synthetic_release_probe", _job_id=key, _defer_by=timedelta(days=1)
            )
            assert job is not None
            result.update(transaction_value=2, pending_job_queued=True)
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://pilot.test"
        ) as client:
            live = await client.get("/health/live")
            ready = await client.get("/health/ready")
            metrics = await client.get(
                "/internal/metrics",
                headers={
                    "Authorization": "Bearer "
                    + settings.OPS_METRICS_TOKEN.get_secret_value()
                },
            )
            assert live.status_code == 200
            result.update(
                liveness=200, readiness=ready.status_code, metrics=metrics.status_code
            )
            if stage == "outage":
                assert ready.status_code == metrics.status_code == 503
                assert (
                    ready.json()["checks"]["database"]
                    and not ready.json()["checks"]["redis"]
                )
                response = await client.post(
                    "/api/v1/auth/login",
                    json={
                        "email": "outage@example.invalid",
                        "password": "unused-synthetic",
                    },
                )
                assert response.status_code == 503
                result["login_fail_closed"] = 503
            else:
                assert ready.status_code == metrics.status_code == 200
                if stage == "recover":
                    assert await redis_pool.get(key) == "2"
                    assert await redis_pool.zscore("arq:queue", key) is not None
                    result.update(
                        raw_transaction_retained=True, pending_arq_job_retained=True
                    )
                    result["worker_marker_present"] = bool(
                        await redis_pool.exists(WORKER_HEALTH_KEY)
                    )
        result["status"] = "PASS"
    finally:
        await close_pools()
        await engine.dispose()
    output = Path("/app/.venv/dependencies")
    output.mkdir(exist_ok=True)
    with (output / (stage + ".json")).open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--stage", choices=["prepare", "outage", "recover"], required=True
    )
    asyncio.run(main(parser.parse_args().stage))
