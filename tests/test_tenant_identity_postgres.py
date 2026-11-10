import uuid
from unittest.mock import AsyncMock

import httpx
import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from test_payments_postgres import payment_database, attempt
from app.models import Conversation, Customer, User, Seller, Shop
from app.core.auth import create_access_token, get_auth_db
from app.core.db import get_db
from app.main import app
from app.services.media import store_image
from test_security_media import picture
from app.config import settings


@pytest.fixture
async def tenant_client(payment_database):
    sessions, owners, shops = payment_database
    ids = []
    async with sessions.begin() as session:
        for i in range(2):
            user = (await session.execute(select(User).where(User.id == shops[i][1], User.shop_id == shops[i][0]))).scalar_one()
            user.tiktok_open_id = 'shared-buyer'
            customer = (await session.execute(select(Customer).where(Customer.shop_id == shops[i][0]))).scalar_one()
            customer.platform_id, customer.name, customer.phone = 'shared-buyer', f'Tenant {i}', f'private-{i}'
            conv = Conversation(shop_id=shops[i][0], seller_id=owners[i], channel='tiktok', customer_platform_id='shared-buyer')
            session.add(conv)
            await session.flush()
            ids.append(conv.id)
        session.add(Customer(shop_id=shops[0][0], platform_id='shared-buyer', platform_source='messenger', name='Messenger buyer', phone='messenger-private'))
        messenger = Conversation(shop_id=shops[0][0], seller_id=owners[0], channel='messenger', customer_platform_id='shared-buyer')
        session.add(messenger)
        # Unknown historical identity must not silently enter either channel.
        session.add(Conversation(seller_id=owners[0], customer_platform_id='shared-buyer'))
        staff = Seller(id=uuid.uuid4(), email='staff@example.invalid', hashed_password='unused', role='AGENT', shop_id=shops[0][0])
        session.add(staff)
        await session.flush()
        staff_id, messenger_id = staff.id, messenger.id
    async def db():
        async with sessions() as session:
            yield session
    previous = dict(app.dependency_overrides)
    app.dependency_overrides[get_db] = db
    app.dependency_overrides[get_auth_db] = db
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='http://test') as client:
            yield client, ids, staff_id, messenger_id
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)


def headers(identity, **claims):
    return {'Authorization': 'Bearer ' + create_access_token({'sub': str(identity), **claims})}


@pytest.mark.asyncio
async def test_inbox_enrichment_and_staff_scope_are_shop_and_channel_bound(payment_database, tenant_client):
    _, owners, _ = payment_database
    client, ids, staff_id, messenger_id = tenant_client
    for actor in [owners[0], staff_id]:
        auth = headers(actor, role='OWNER', shop_id=str(uuid.uuid4()))
        response = await client.get('/api/v1/seller/inbox', headers=auth)
        assert response.status_code == 200
        assert {r['id'] for r in response.json()} == {str(ids[0]), str(messenger_id)}
        response = await client.get(f'/api/v1/seller/inbox/{ids[0]}', headers=auth)
        assert response.json()['customer_phone'] == 'private-0'
        response = await client.get(f'/api/v1/seller/inbox/{messenger_id}', headers=auth)
        assert response.json()['customer_phone'] == 'messenger-private'
        for suffix in ['', '/takeover', '/reply']:
            url = f'/api/v1/seller/inbox/{ids[1]}{suffix}'
            response = await client.get(url, headers=auth) if not suffix else await client.post(url, headers=auth, json={'content': 'unauthorized'})
            assert response.status_code == 404
    response = await client.get(f'/api/v1/seller/inbox/{ids[1]}', headers=headers(owners[1]))
    assert response.json()['customer_phone'] == 'private-1'


@pytest.mark.asyncio
async def test_payment_crm_update_does_not_credit_other_channel(payment_database, tenant_client):
    sessions, owners, shops = payment_database
    await attempt(sessions, owners[0], shops[0], 'TENANT-CHANNEL')
    async with sessions() as session:
        rows = (await session.execute(select(Customer).where(Customer.shop_id == shops[0][0]))).scalars().all()
        assert {r.platform_source: r.lifetime_value_usd for r in rows} == {'tiktok': 100, 'messenger': 0}
        other = (await session.execute(select(Customer).where(Customer.shop_id == shops[1][0]))).scalar_one()
        assert other.lifetime_value_usd == 0


@pytest.mark.asyncio
async def test_private_media_uses_current_membership_and_never_public_url(payment_database, tenant_client, tmp_path, monkeypatch):
    sessions, owners, shops = payment_database
    client, _, staff_id, _ = tenant_client
    monkeypatch.setattr(settings, 'UPLOAD_ROOT', tmp_path)
    asset, _, _ = store_image(owners[0], picture(), 'image/png', 'safe.png')
    url = f'/api/v1/products/images/{asset}'
    assert (await client.get(url)).status_code == 401
    assert (await client.get(url, headers=headers(owners[1]))).status_code == 404
    assert (await client.get(url, headers=headers(staff_id))).status_code == 200
    async with sessions.begin() as session:
        staff = (await session.execute(select(Seller).where(Seller.id == staff_id))).scalar_one()
        staff.shop_id = shops[1][0]
    assert (await client.get(url, headers=headers(staff_id, shop_id=str(shops[0][0])))).status_code == 404
    assert (await client.get(url + '?token=fake')).status_code == 401
    assert (await client.get(f'/static/uploads/{asset}.png')).status_code == 404
    response = await client.get(url, headers=headers(owners[0]))
    assert response.status_code == 200 and response.headers['cache-control'] == 'private, no-store'
    assert str(tmp_path) not in response.text


@pytest.mark.asyncio
async def test_database_rejects_duplicate_identity_and_second_owner_shop(payment_database, tenant_client):
    sessions, owners, shops = payment_database
    for row in [Customer(shop_id=shops[0][0], platform_source='tiktok', platform_id='shared-buyer'),
                Conversation(shop_id=shops[0][0], seller_id=owners[0], channel='tiktok', customer_platform_id='shared-buyer'),
                User(shop_id=shops[0][0], channel='tiktok', tiktok_open_id='shared-buyer'),
                Shop(owner_id=owners[0], name='Second shop', tiktok_page_id='second')]:
        with pytest.raises(IntegrityError):
            async with sessions.begin() as session:
                session.add(row)


@pytest.mark.asyncio
async def test_real_staff_invite_login_and_session_revocation(payment_database, tenant_client, monkeypatch):
    sessions, owners, shops = payment_database
    client, _, staff_id, _ = tenant_client
    monkeypatch.setattr('app.api.v1.auth.check_login_limit', AsyncMock())
    request = {'email': 'new-staff@example.invalid', 'password': 'NewStaffPassword12!'}
    assert (await client.post('/api/v1/auth/invite', headers=headers(staff_id, role='OWNER'), json=request)).status_code == 403
    assert (await client.post('/api/v1/auth/invite', headers=headers(owners[0]), json={**request, 'shop_id': str(shops[1][0])})).status_code == 404
    invited = await client.post('/api/v1/auth/invite', headers=headers(owners[0]), json=request)
    assert invited.status_code == 200
    login = await client.post('/api/v1/auth/login', json=request)
    assert login.status_code == 200
    auth = {'Authorization': 'Bearer ' + login.json()['access_token']}
    me = await client.get('/api/v1/auth/me', headers=auth)
    assert me.json()['role'] == 'AGENT' and me.json()['shop_id'] == str(shops[0][0])
    assert (await client.post('/api/v1/auth/logout', headers=auth)).status_code == 200
    assert (await client.get('/api/v1/auth/me', headers=auth)).status_code == 401
    # Reactivating an account cannot restore a token invalidated by suspension.
    owner_auth = headers(owners[0])
    async with sessions.begin() as session:
        owner = (await session.execute(select(Seller).where(Seller.id == owners[0]))).scalar_one()
        owner.is_superadmin = True
    suspended = await client.post(f'/api/v1/admin/sellers/{owners[1]}/toggle-suspend', headers=owner_auth)
    assert suspended.status_code == 200
    assert (await client.get('/api/v1/auth/me', headers=headers(owners[1]))).status_code == 403
    assert (await client.post(f'/api/v1/admin/sellers/{owners[1]}/toggle-suspend', headers=owner_auth)).status_code == 200
    assert (await client.get('/api/v1/auth/me', headers=headers(owners[1]))).status_code == 401


@pytest.mark.asyncio
async def test_shop_suspension_requires_current_admin_and_invalidates_automation(payment_database, tenant_client):
    sessions, owners, shops = payment_database
    client, _, staff_id, _ = tenant_client
    url = f'/api/v1/admin/shops/{shops[0][0]}/status'
    for actor in [owners[0], staff_id]:
        assert (await client.put(url, headers=headers(actor, is_superadmin=True), json={'is_active': False})).status_code == 403
    async with sessions.begin() as session:
        admin = (await session.execute(select(Seller).where(Seller.id == owners[1]))).scalar_one()
        admin.is_superadmin = True
    assert (await client.put(url, headers=headers(owners[1]), json={'is_active': False})).status_code == 200
    for actor in [owners[0], staff_id]:
        assert (await client.get('/api/v1/seller/inbox', headers=headers(actor))).status_code == 403
    assert (await client.put(url, headers=headers(owners[1]), json={'is_active': True})).status_code == 200
    assert (await client.get('/api/v1/seller/inbox', headers=headers(owners[0]))).status_code == 200
    async with sessions() as session:
        owner = (await session.execute(select(Seller).where(Seller.id == owners[0]))).scalar_one()
        assert owner.automation_version == 2
