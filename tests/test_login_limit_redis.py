"""Optional real Redis Lua/concurrency check; never flush a database."""
import asyncio
import hashlib
import os
import uuid
from urllib.parse import urlparse

import pytest
import redis.asyncio as redis
from fastapi import HTTPException
from starlette.requests import Request


@pytest.mark.asyncio
async def test_real_redis_atomic_account_budget_and_expiry(monkeypatch):
    from app.core import login_limit
    dsn = os.getenv('TOKOAI_TEST_REDIS_URL')
    if not dsn:
        pytest.skip('Requires an explicitly configured disposable localhost Redis database 15')
    parsed = urlparse(dsn)
    if parsed.hostname not in {'localhost', '127.0.0.1'} or parsed.path != '/15':
        pytest.fail('Refusing to test login limits outside disposable localhost Redis database 15')
    client = redis.from_url(dsn, decode_responses=True)
    marker = uuid.uuid4().hex
    email = f'{marker}@example.invalid'
    hosts = [f'test-{marker}-{i}' for i in range(11)]
    keys = ['auth:account:' + hashlib.sha256(email.encode()).hexdigest(),
            *['auth:ip:' + hashlib.sha256(host.encode()).hexdigest() for host in hosts]]
    monkeypatch.setattr(login_limit, 'redis_pool', client)
    try:
        requests = [Request({'type': 'http', 'client': (host, 1), 'headers': []}) for host in hosts]
        results = await asyncio.gather(*(login_limit.check_login_limit(r, email) for r in requests), return_exceptions=True)
        assert sum(r is None for r in results) == 10
        assert sum(isinstance(r, HTTPException) and r.status_code == 429 for r in results) == 1
        assert 0 < await client.ttl(keys[0]) <= 300
    finally:
        # Keys are derived only from this fresh UUID, never other test/application data.
        await client.delete(*keys)
        await client.aclose()


@pytest.mark.asyncio
async def test_real_redis_debounce_drain_is_atomic_tenant_scoped_and_bounded():
    from app.core import debouncer
    dsn = os.getenv('TOKOAI_TEST_REDIS_URL')
    if not dsn:
        pytest.skip('Requires an explicitly configured disposable localhost Redis database 15')
    parsed = urlparse(dsn)
    if parsed.hostname not in {'localhost', '127.0.0.1'} or parsed.path != '/15':
        pytest.fail('Refusing to test debounce outside disposable localhost Redis database 15')
    client = redis.from_url(dsn, decode_responses=True)
    marker = uuid.uuid4().hex
    pair = debouncer.keys(marker, 'same-buyer')
    other = debouncer.keys(marker + '-other-shop', 'same-buyer')
    try:
        await client.eval(debouncer.PUSH, 2, *other, '{"other":true}', 'other', 300)
        await client.eval(debouncer.PUSH, 2, *pair, '{"first":true}', 'old', 300)
        await client.eval(debouncer.PUSH, 2, *pair, '{"second":true}', 'current', 300)
        assert await client.eval(debouncer.DRAIN, 2, *pair, 'old') == []
        drains = await asyncio.gather(*(client.eval(debouncer.DRAIN, 2, *pair, 'current') for _ in range(2)))
        assert sorted(map(len, drains)) == [0, 2]
        assert await client.llen(other[0]) == 1
        for i in range(100):
            await client.eval(debouncer.PUSH, 2, *pair, str(i), 'bound', 300)
        with pytest.raises(redis.ResponseError, match='buffer_full'):
            await client.eval(debouncer.PUSH, 2, *pair, 'extra', 'bound', 300)
        assert await client.llen(pair[0]) == 100
        assert 0 < await client.ttl(pair[0]) <= 300
    finally:
        await client.delete(*pair, *other)
        await client.aclose()
