"""Atomic advisory Redis buffering. Durable ingress uses services/inbound.py.

These helpers never establish business completion or replace PostgreSQL recovery.
"""
import asyncio
import hashlib
import json
import uuid
from app.core.redis import redis_pool

DEBOUNCE_WINDOW_SEC = 2.5
DEBOUNCE_BUFFER_TTL = 300
PUSH = """
if redis.call('LLEN', KEYS[1]) >= 100 then return redis.error_reply('buffer_full') end
redis.call('RPUSH', KEYS[1], ARGV[1])
redis.call('EXPIRE', KEYS[1], ARGV[3])
redis.call('SET', KEYS[2], ARGV[2], 'EX', 10)
return 1
"""
DRAIN = """
if redis.call('GET', KEYS[2]) ~= ARGV[1] then return {} end
local items = redis.call('LRANGE', KEYS[1], 0, -1)
redis.call('DEL', KEYS[1], KEYS[2])
return items
"""


def keys(shop_id, sender_id):
    identity = hashlib.sha256(json.dumps([shop_id, sender_id]).encode()).hexdigest()
    return ['debounce_buffer:' + identity, 'debounce_ts:' + identity]


async def push_and_debounce(shop_id, sender_id, message_item):
    nonce = str(uuid.uuid4())
    pair = keys(shop_id, sender_id)
    await redis_pool.eval(PUSH, 2, *pair, json.dumps(message_item), nonce, DEBOUNCE_BUFFER_TTL)
    await asyncio.sleep(DEBOUNCE_WINDOW_SEC)
    values = await redis_pool.eval(DRAIN, 2, *pair, nonce)
    return [json.loads(item) for item in values] if values else None
