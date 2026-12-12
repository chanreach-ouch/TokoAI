import redis.asyncio as aioredis
from app.config import settings
from arq import create_pool
from app.core.transport import arq_settings, redis_options

redis_pool = aioredis.from_url(settings.REDIS_URL, decode_responses=True, **redis_options(settings))

_arq_pool = None

async def get_arq_pool():
    global _arq_pool
    if not _arq_pool:
        _arq_pool = await create_pool(arq_settings(settings))
    return _arq_pool


async def close_pools():
    global _arq_pool
    if _arq_pool is not None:
        await _arq_pool.aclose()
        _arq_pool = None
    await redis_pool.aclose()
