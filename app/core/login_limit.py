"""Shared Redis limits; never trust user supplied forwarding headers."""
import hashlib
import asyncio
from fastapi import HTTPException, Request
from app.core.redis import redis_pool

SCRIPT = """
local blocked = 0
for i, key in ipairs(KEYS) do
  local n = redis.call('INCR', key)
  if n == 1 then redis.call('EXPIRE', key, ARGV[#KEYS + 1]) end
  if n > tonumber(ARGV[i]) then blocked = 1 end
end
return blocked
"""


async def check_login_limit(request: Request, email: str):
    ip = request.client.host if request.client else "unknown"
    keys = ["auth:ip:" + hashlib.sha256(ip.encode()).hexdigest(),
            "auth:account:" + hashlib.sha256(email.strip().casefold().encode()).hexdigest()]
    try:
        # No process-local fallback: every API replica observes the same budget.
        async with asyncio.timeout(2):
            blocked = await redis_pool.eval(SCRIPT, len(keys), *keys, 60, 10, 300)
    except Exception as exc:
        raise HTTPException(503, "Login protection temporarily unavailable", headers={"Retry-After": "30"}) from exc
    if blocked:
        raise HTTPException(429, "Too many authentication attempts", headers={"Retry-After": "300"})
