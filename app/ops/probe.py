"""Container probe; a failure never contacts or enables a provider."""

import asyncio
import sys

from app.api.v1.operations import WORKER_HEALTH_KEY, readiness
from app.core.redis import redis_pool
from app.core.db import engine


async def main():
    try:
        async with asyncio.timeout(9):
            if sys.argv[1:] == ["worker"]:
                healthy = bool(await redis_pool.exists(WORKER_HEALTH_KEY))
            else:
                healthy = all((await readiness()).values())
        return 0 if healthy else 1
    except Exception:
        return 1
    finally:
        await redis_pool.aclose()
        await engine.dispose()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
