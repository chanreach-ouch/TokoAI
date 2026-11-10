import uuid
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, patch

import jwt
import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from fastapi.testclient import TestClient
from pydantic import SecretStr
from starlette.requests import Request

from test_payments import api_client, auth_header, world
from app.config import settings
from app.core.auth import create_access_token, get_signing_key, verify_password, verify_token
from app.core.login_limit import check_login_limit
from app.main import app


@pytest.mark.parametrize("case", ["suspended", "deleted", "unknown_role", "revoked", "unassigned_staff", "suspended_owner"])
def test_authoritative_account_and_membership(api_client, world, case):
    actor = world.owner
    if case == "suspended": actor.is_active = False
    if case == "deleted": world.db.rows.remove(actor)
    if case == "unknown_role": actor.role = "ADMIN"
    if case == "revoked": actor.token_version = 1
    if case == "unassigned_staff":
        actor = world.staff
        actor.shop_id = uuid.uuid4()
    if case == "suspended_owner":
        actor = world.staff
        world.owner.is_active = False
    assert api_client.get('/api/v1/auth/me', headers=auth_header(actor)).status_code in {401, 403, 409}


def test_stale_owner_and_admin_claims_do_not_authorize(api_client, world):
    forged_role = create_access_token({"sub": str(world.staff.id), "role": "OWNER", "is_superadmin": True})
    headers = {"Authorization": "Bearer " + forged_role}
    for path in ['/api/v1/admin/sellers', '/api/v1/seller/settings', '/api/v1/products']:
        assert api_client.get(path, headers=headers).status_code == 403
    world.owner.is_superadmin = True
    # Current privileges, even if absent in an older token, come from the DB.
    assert api_client.get('/api/v1/admin/sellers', headers=auth_header(world.owner)).status_code == 200
    world.owner.is_superadmin = False
    assert api_client.get('/api/v1/admin/sellers', headers=auth_header(world.owner)).status_code == 403


def test_logout_revokes_old_tokens_but_new_login_version_works(api_client, world):
    world.db.commit = AsyncMock()
    headers = auth_header(world.owner)
    assert api_client.get('/api/v1/auth/me', headers=headers).status_code == 200
    assert api_client.post('/api/v1/auth/logout', headers=headers).json()['scope'] == 'all_sessions'
    assert api_client.get('/api/v1/auth/me', headers=headers).status_code == 401
    token = create_access_token({"sub": str(world.owner.id), "ver": world.owner.token_version})
    assert api_client.get('/api/v1/auth/me', headers={"Authorization": "Bearer " + token}).status_code == 200


@pytest.mark.parametrize("claims", [{}, {"sub": "not-a-uuid", "exp": 9999999999},
    {"sub": str(uuid.uuid4())}, {"sub": str(uuid.uuid4()), "exp": 1},
    {"sub": str(uuid.uuid4()), "exp": 9999999999, "ver": True}])
def test_invalid_token_claims(api_client, claims):
    token = jwt.encode(claims, get_signing_key(), algorithm='HS256')
    assert api_client.get('/api/v1/auth/me', headers={"Authorization": "Bearer " + token}).status_code == 401
    assert api_client.get('/api/v1/auth/me', headers={"Authorization": "Bearer malformed"}).status_code == 401


def test_startup_rejects_missing_signing_configuration(monkeypatch):
    monkeypatch.setattr(settings, 'JWT_SECRET_KEY', None)
    with pytest.raises(HTTPException, match='503'):
        with TestClient(app):
            pass


@pytest.mark.parametrize("active,role,expected", [(False, 'OWNER', 403), (True, 'OWNER', 200), (True, 'AGENT', 403)])
def test_login_checks_account_before_issuing_token(api_client, world, active, role, expected):
    world.owner.email = 'seller@example.invalid'
    world.owner.is_active, world.owner.role = active, role
    with patch('app.api.v1.auth.check_login_limit', AsyncMock()), patch('app.api.v1.auth.verify_password', return_value=True):
        response = api_client.post('/api/v1/auth/login', json={"email": world.owner.email, "password": "SafePassword123!"})
    assert response.status_code == expected


@pytest.mark.asyncio
async def test_shared_login_limiter_is_private_and_fails_closed():
    request = Request({"type": "http", "client": ("192.0.2.4", 123), "headers": [(b'x-forwarded-for', b'fake')]})
    with patch('app.core.login_limit.redis_pool.eval', AsyncMock(return_value=1)) as limit:
        with pytest.raises(HTTPException) as error:
            await check_login_limit(request, 'private@example.invalid')
        assert error.value.status_code == 429 and error.value.headers['Retry-After'] == '300'
        assert 'private@example.invalid' not in str(limit.call_args)
        assert 'fake' not in str(limit.call_args)
    with patch('app.core.login_limit.redis_pool.eval', AsyncMock(side_effect=ConnectionError)):
        with pytest.raises(HTTPException) as error:
            await check_login_limit(request, 'private@example.invalid')
        assert error.value.status_code == 503


def test_password_edge_cases_fail_safely():
    assert not verify_password('x', 'malformed-hash')
    assert not verify_password('x' * 73, '$2b$12$invalid')


def test_legacy_seed_credentials_cannot_login(api_client, world):
    world.owner.email = 'legacy@example.invalid'
    with patch('app.api.v1.auth.check_login_limit', AsyncMock()), patch('app.api.v1.auth.verify_password', return_value=True):
        response = api_client.post('/api/v1/auth/login', json={'email': world.owner.email, 'password': 'admin123'})
    assert response.status_code == 403 and 'reset' in response.json()['detail']


def test_ai_pause_cannot_change_account_status_or_staff_permissions(api_client, world):
    world.db.commit = AsyncMock()
    response = api_client.post('/api/v1/seller/settings', json={'is_active': False}, headers=auth_header(world.owner))
    assert response.status_code == 200 and world.owner.is_active and not world.owner.ai_enabled
    assert api_client.get('/api/v1/auth/me', headers=auth_header(world.owner)).status_code == 200
    assert api_client.post('/api/v1/seller/settings', json={'ai_enabled': True}, headers=auth_header(world.staff)).status_code == 403


@pytest.mark.asyncio
async def test_unused_hmac_helper_cannot_bypass_signatures_in_development(monkeypatch):
    from app.core.security import verify_tiktok_hmac
    request = Request({'type': 'http'})
    request._body = b'{}'
    monkeypatch.setattr(settings, 'TIKTOK_APP_SECRET', 'dev_secret_key_123')
    with pytest.raises(HTTPException) as error:
        await verify_tiktok_hmac(request, 'dev')
    assert error.value.status_code == 503
