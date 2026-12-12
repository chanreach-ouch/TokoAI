"""Actual routes and durable ledgers on fresh private PostgreSQL schemas."""
from datetime import datetime, timedelta, timezone
import json
import secrets
import uuid
from unittest.mock import AsyncMock

import httpx
import pytest
from sqlalchemy import func, select, update

import test_payments_postgres as payment_fixtures
import test_orders_postgres as order_fixtures
from app.config import settings
from app.core.auth import create_access_token, get_auth_db
from app.core.db import get_db
from app.integrations.messaging.client import ProviderClient
from app.main import app
from app.models import ChannelConnection, ChannelAudit, Conversation, InboundEvent, InboundTurn, Message, ProviderReceipt, Seller, OutboundMessage
from app.services import channels, inbound, outbox

TOKEN = "10001:" + "A" * 35
payment_database = payment_fixtures.payment_database
commerce = order_fixtures.commerce


def headers(owner, **claims):
    return {"Authorization": "Bearer " + create_access_token({"sub": str(owner), **claims})}


@pytest.fixture
async def channel_client(payment_database, monkeypatch):
    import base64
    import os
    from pydantic import SecretStr
    monkeypatch.setattr(settings, 'MESSAGING_ACTIVE_KEY', 'fixture')
    monkeypatch.setattr(settings, 'MESSAGING_CREDENTIAL_KEYS', SecretStr(json.dumps({'fixture':base64.urlsafe_b64encode(os.urandom(32)).decode()})))
    sessions, owners, shops = payment_database
    async def db():
        async with sessions() as session:
            yield session
    previous = dict(app.dependency_overrides)
    app.dependency_overrides[get_db] = db
    app.dependency_overrides[get_auth_db] = db
    monkeypatch.setattr("app.api.v1.messaging_webhooks.notify", AsyncMock(return_value=False))
    monkeypatch.setattr(inbound, "AsyncSessionLocal", sessions)
    monkeypatch.setattr(outbox, "AsyncSessionLocal", sessions)
    monkeypatch.setattr("app.services.automation.AsyncSessionLocal", sessions)
    # Distinct test peer avoids sharing rate-limit budgets between independent tests.
    peer = "127.1." + str(uuid.uuid4().int % 250 + 1) + "." + str(uuid.uuid4().int % 250 + 1)
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app, client=(peer, 12345)), base_url="http://test") as client:
            yield client, sessions, owners, shops
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)


async def configured(client, owner, *, account="10001", secret=None):
    secret = secret or secrets.token_urlsafe(32)
    response = await client.post("/api/v1/seller/channels", headers=headers(owner), json={
        "provider": "telegram", "account_id": account, "label": "Synthetic private bot",
        "credentials": {"access_token": account + ":" + "A" * 35, "webhook_secret": secret}})
    assert response.status_code == 201, response.text
    assert TOKEN not in response.text and secret not in response.text
    return response.json(), secret


def fake_identity(monkeypatch):
    real = ProviderClient
    def factory(provider, account_id, credentials):
        bot = credentials["access_token"].split(":", 1)[0]
        transport = httpx.MockTransport(lambda _: httpx.Response(200, json={"ok": True, "result": {"id": int(bot), "is_bot": True}}))
        return real(provider, account_id, credentials, transport=transport)
    monkeypatch.setattr(channels, "ProviderClient", factory)


async def activate_fixture(sessions, identity, *, pause=True):
    # Test-only DB fixture, never an application API or production enable flag.
    assert settings.APP_ENV == "test"
    async with sessions.begin() as session:
        row = (await session.execute(select(ChannelConnection).where(ChannelConnection.id == uuid.UUID(identity)))).scalar_one()
        row.status, row.identity_confirmed, row.inbound_enabled = "verified", True, True
        if pause:
            from app.models import Shop
            shop = (await session.execute(select(Shop).where(Shop.id == row.shop_id))).scalar_one()
            owner = (await session.execute(select(Seller).where(Seller.id == shop.owner_id))).scalar_one()
            owner.ai_enabled = False


def update_body(*, identity=111, buyer=20002, text="Synthetic question", date=None):
    return {"update_id": identity, "message": {"message_id": identity, "date": date or int(datetime.now(timezone.utc).timestamp()),
        "from": {"id": buyer, "is_bot": False}, "chat": {"id": buyer, "type": "private"}, "text": text}}


async def webhook(client, row, secret, body):
    return await client.post(row["webhook_path"], headers={"X-Telegram-Bot-Api-Secret-Token": secret}, json=body)


@pytest.mark.asyncio
async def test_owner_configuration_is_encrypted_and_never_activates_ingress(channel_client, monkeypatch):
    client, sessions, owners, _ = channel_client
    row, secret = await configured(client, owners[0])
    async with sessions() as session:
        saved = (await session.execute(select(ChannelConnection).where(ChannelConnection.id == uuid.UUID(row["id"])))).scalar_one()
        assert TOKEN not in saved.encrypted_credentials and secret not in saved.encrypted_credentials
    fake_identity(monkeypatch)
    checked = await client.post(f"/api/v1/seller/channels/{row['id']}/verify", headers=headers(owners[0]))
    assert checked.status_code == 200 and checked.json()["identity_verified"] is True
    assert checked.json()["inbound_enabled"] is False and checked.json()["delivery_enabled"] is False
    assert (await webhook(client, row, secret, update_body())).status_code == 409
    # Ingress cannot be enabled by adding a field to the public config body.
    failed = await client.post("/api/v1/seller/channels", headers=headers(owners[1]), json={
        "provider": "telegram", "account_id": "10002", "label": "Forged", "inbound_enabled": True,
        "credentials": {"access_token": "SECRET-MUST-NOT-BE-ECHOED", "webhook_secret": secret}})
    assert failed.status_code == 422 and "SECRET-MUST" not in failed.text and secret not in failed.text


@pytest.mark.asyncio
async def test_cross_tenant_management_and_forged_owner_claims_are_rejected(channel_client):
    client, sessions, owners, shops = channel_client
    row, _ = await configured(client, owners[0])
    async with sessions.begin() as session:
        staff = Seller(id=uuid.uuid4(), email="staff-"+uuid.uuid4().hex+"@example.invalid", hashed_password="synthetic", role="AGENT", shop_id=shops[0][0])
        session.add(staff)
    for actor in [owners[1], staff.id]:
        response = await client.post(f"/api/v1/seller/channels/{row['id']}/disconnect", headers=headers(actor, role="OWNER", shop_id=str(shops[0][0])), json={"expected_version": 1})
        assert response.status_code in {403, 404}
    response = await client.get("/api/v1/seller/channels", headers=headers(staff.id))
    assert response.status_code == 200 and response.json()["can_manage"] is False
    assert TOKEN not in response.text


@pytest.mark.asyncio
async def test_verified_webhooks_are_durable_deduplicated_and_ignore_forged_shop_ids(channel_client, monkeypatch):
    client, sessions, owners, shops = channel_client
    row, secret = await configured(client, owners[0])
    await activate_fixture(sessions, row["id"])
    body = update_body()
    body["shop_id"] = str(shops[1][0])
    first = await webhook(client, row, secret, body)
    second = await webhook(client, row, secret, body)
    assert first.status_code == second.status_code == 200 and second.json()["duplicates"] == 1
    assert (await webhook(client, row, "wrong-secret", body)).status_code == 401
    changed = await webhook(client, row, secret, update_body(text="Altered event"))
    assert changed.status_code == 409
    async with sessions() as session:
        events = (await session.execute(select(InboundEvent).where(InboundEvent.shop_id == shops[0][0]))).scalars().all()
        assert len(events) == 1 and events[0].channel == "telegram" and events[0].connection_id == uuid.UUID(row["id"])
        assert (await session.execute(select(func.count(InboundEvent.id)).where(InboundEvent.shop_id == shops[1][0]))).scalar_one() == 0
    # Move only this new fixture's quiet-window timestamps; never a real record.
    async with sessions.begin() as session:
        await session.execute(update(InboundEvent).where(InboundEvent.shop_id == shops[0][0]).values(created_at=datetime.now(timezone.utc)-timedelta(seconds=20)))
    no_ai = AsyncMock(side_effect=AssertionError("Paused input must not construct/call a model"))
    monkeypatch.setattr("google.genai.Client", no_ai)
    assert await inbound.run_lane(shops[0][0], "20002", channel="telegram", sessions=sessions) == "blocked"
    no_ai.assert_not_called()
    async with sessions() as session:
        conv = (await session.execute(select(Conversation).where(Conversation.shop_id == shops[0][0], Conversation.channel == "telegram"))).scalar_one()
        assert conv.unread_count == 1
        messages = (await session.execute(select(Message).where(Message.conversation_id == conv.id))).scalars().all()
        assert len(messages) == 1 and messages[0].content == "Synthetic question"
        owner = (await session.execute(select(Seller).where(Seller.id == owners[0]))).scalar_one()
        assert owner.ai_token_usage == 0


@pytest.mark.asyncio
async def test_global_event_replay_with_changed_buyer_is_rejected(channel_client):
    client, sessions, owners, _ = channel_client
    row, secret = await configured(client, owners[0])
    await activate_fixture(sessions, row["id"])
    assert (await webhook(client, row, secret, update_body())).status_code == 200
    assert (await webhook(client, row, secret, update_body(buyer=30003))).status_code == 409
    async with sessions() as session:
        assert (await session.execute(select(func.count(ProviderReceipt.id)))).scalar_one() == 1


@pytest.mark.asyncio
async def test_disconnect_is_idempotent_and_queued_input_never_calls_ai(channel_client):
    client, sessions, owners, shops = channel_client
    row, secret = await configured(client, owners[0])
    await activate_fixture(sessions, row["id"])
    assert (await webhook(client, row, secret, update_body())).status_code == 200
    for _ in range(2):
        response = await client.post(f"/api/v1/seller/channels/{row['id']}/disconnect", headers=headers(owners[0]), json={"expected_version": 1})
        assert response.status_code == 200 and response.json()["credential_present"] is False and response.json()["remote_revoked"] is False
    assert (await webhook(client, row, secret, update_body(identity=112))).status_code == 404
    async with sessions.begin() as session:
        await session.execute(update(InboundEvent).where(InboundEvent.shop_id == shops[0][0]).values(created_at=datetime.now(timezone.utc)-timedelta(seconds=20)))
    assert await inbound.run_lane(shops[0][0], "20002", channel="telegram", sessions=sessions) == "review_required"
    async with sessions() as session:
        audit = (await session.execute(select(ChannelAudit).where(ChannelAudit.connection_id == uuid.UUID(row["id"]), ChannelAudit.action == "locally_disconnected"))).scalars().all()
        assert len(audit) == 1
        turns = (await session.execute(select(InboundTurn).where(InboundTurn.shop_id == shops[0][0]))).scalars().all()
        assert len(turns) == 1 and turns[0].status == "review_required" and not turns[0].generation_started


async def history(channel_client, *, body=None):
    client, sessions, owners, shops = channel_client
    row, secret = await configured(client, owners[0])
    await activate_fixture(sessions, row["id"])
    assert (await webhook(client, row, secret, body or update_body())).status_code == 200
    async with sessions.begin() as session:
        await session.execute(update(InboundEvent).where(InboundEvent.shop_id == shops[0][0]).values(created_at=datetime.now(timezone.utc)-timedelta(seconds=20)))
    assert await inbound.run_lane(shops[0][0], "20002", channel="telegram", sessions=sessions) == "blocked"
    async with sessions() as session:
        conv = (await session.execute(select(Conversation).where(Conversation.shop_id == shops[0][0], Conversation.channel == "telegram"))).scalar_one()
    return row, secret, conv


@pytest.mark.asyncio
async def test_staff_assignment_read_cursor_and_cross_tenant_media(channel_client):
    client, sessions, owners, shops = channel_client
    _, _, conv = await history(channel_client)
    async with sessions.begin() as session:
        staff = [Seller(id=uuid.uuid4(), email=uuid.uuid4().hex+'@example.invalid', hashed_password='unused', role='AGENT', shop_id=shops[index][0]) for index in (0, 1)]
        session.add_all(staff)
    path = f'/api/v1/seller/inbox/{conv.id}'
    forbidden = await client.post(path+'/assignment', headers=headers(owners[0]), json={'assigned_to': str(staff[1].id)})
    assert forbidden.status_code == 404
    assigned = await client.post(path+'/assignment', headers=headers(owners[0]), json={'assigned_to': str(staff[0].id)})
    assert assigned.status_code == 200 and assigned.json()['is_human_takeover']
    assert (await client.post(path+'/assignment', headers=headers(staff[0].id), json={'assigned_to': None})).status_code == 403
    detail = await client.get(path, headers=headers(owners[0]))
    message = detail.json()['messages'][0]
    for _ in range(2):
        read = await client.post(path+'/read', headers=headers(staff[0].id), json={'through_message_id': message['id']})
        assert read.status_code == 200 and read.json()['unread_count'] == 0
    assert (await client.post(path+'/read', headers=headers(owners[1]), json={'through_message_id': message['id']})).status_code == 404
    assert (await client.get(path+'/attachments/'+str(uuid.uuid4()), headers=headers(owners[1]))).status_code == 404


@pytest.mark.asyncio
async def test_edits_are_ordered_immutable_input_and_deletion_is_terminal(channel_client):
    from app.integrations.messaging.contracts import NormalizedEvent
    from app.services.channel_events import persist
    client, sessions, owners, _ = channel_client
    row, secret, conv = await history(channel_client)
    stamp = int(datetime.now(timezone.utc).timestamp())
    for identity, text in [(113, 'New edit'), (112, 'Older edit')]:
        body = update_body(identity=identity, text=text)
        body['edited_message'] = body.pop('message')
        body['edited_message'].update(message_id=111, edit_date=stamp)
        assert (await webhook(client, row, secret, body)).status_code == 200
    path = f'/api/v1/seller/inbox/{conv.id}'
    detail = (await client.get(path, headers=headers(owners[0]))).json()
    assert detail['messages'][0]['content'] == 'New edit' and detail['is_human_takeover']
    async with sessions.begin() as session:
        connection = await session.get(ChannelConnection, uuid.UUID(row['id']))
        await persist(session, connection, [NormalizedEvent('10001', '20002', 'delete-fixture', 'deleted', datetime.now(timezone.utc), message_id='111')])
    body = update_body(identity=114, text='Must not resurrect')
    body['edited_message'] = body.pop('message')
    body['edited_message'].update(message_id=111, edit_date=stamp+1)
    assert (await webhook(client, row, secret, body)).status_code == 200
    detail = (await client.get(path, headers=headers(owners[0]))).json()
    assert detail['messages'][0]['provider_deleted'] and detail['messages'][0]['content'] == '[Message deleted by sender]'
    async with sessions() as session:
        original = (await session.execute(select(InboundEvent).where(InboundEvent.connection_id == uuid.UUID(row['id'])))).scalar_one()
        assert original.payload['text'] == 'Synthetic question' and original.legacy_review_required


@pytest.mark.asyncio
@pytest.mark.parametrize('outcome', ['accepted', 'rate_limited', 'timeout'])
async def test_documented_contract_runs_through_fenced_outbox(channel_client, outcome):
    from app.services.provider_dispatch import FixtureProviderAdapter
    client, sessions, owners, shops = channel_client
    _, _, conv = await history(channel_client)
    receipt = await client.post(f'/api/v1/seller/inbox/{conv.id}/reply', headers={**headers(owners[0]), 'Idempotency-Key': str(uuid.uuid4())}, json={'content': 'Fixture reply'})
    assert receipt.status_code == 202, receipt.text
    identity = uuid.UUID(receipt.json()['outbox_id'])
    calls = []
    def respond(request):
        calls.append(json.loads(request.content))
        if outcome == 'timeout':
            raise httpx.ReadTimeout('synthetic timeout')
        if outcome == 'rate_limited':
            return httpx.Response(429, json={'ok': False, 'error_code': 429, 'parameters': {'retry_after': 40}})
        return httpx.Response(200, json={'ok': True, 'result': {'message_id': 555, 'chat': {'id': 20002}}})
    adapter = FixtureProviderAdapter(sessions, httpx.MockTransport(respond))
    status = await outbox.dispatch(shops[0][0], identity, adapter=adapter)
    assert status == {'accepted': 'sent', 'rate_limited': 'retryable', 'timeout': 'review_required'}[outcome]
    assert await outbox.dispatch(shops[0][0], identity, adapter=adapter) == status
    assert calls == [{'chat_id': '20002', 'text': 'Fixture reply'}]
    async with sessions() as session:
        saved = await session.get(OutboundMessage, identity)
        assert saved.attempts == 1 and saved.delivered_at is None and saved.read_at is None
        if outcome == 'rate_limited':
            assert saved.available_at > datetime.now(timezone.utc)+timedelta(seconds=30)


@pytest.mark.asyncio
async def test_rotation_fences_queued_input_and_suspension_rejects_webhook(channel_client):
    client, sessions, owners, _ = channel_client
    row, secret = await configured(client, owners[0])
    await activate_fixture(sessions, row['id'])
    assert (await webhook(client, row, secret, update_body())).status_code == 200
    new_secret = secrets.token_urlsafe(32)
    replaced = await client.post(f"/api/v1/seller/channels/{row['id']}/credentials", headers=headers(owners[0]), json={'expected_version': 1, 'credentials': {'access_token': TOKEN, 'webhook_secret': new_secret}})
    assert replaced.status_code == 200 and replaced.json()['version'] == 2 and not replaced.json()['inbound_enabled']
    stale = await client.post(f"/api/v1/seller/channels/{row['id']}/credentials", headers=headers(owners[0]), json={'expected_version': 1, 'credentials': {'access_token': TOKEN, 'webhook_secret': secret}})
    assert stale.status_code == 409
    await activate_fixture(sessions, row['id'])
    async with sessions.begin() as session:
        await session.execute(update(Seller).where(Seller.id == owners[0]).values(is_active=False))
    assert (await webhook(client, row, new_secret, update_body(identity=112))).status_code == 403
    assert (await client.get('/api/v1/seller/channels', headers=headers(owners[0]))).status_code in {401, 403}


@pytest.mark.asyncio
@pytest.mark.parametrize('provider', ['messenger', 'instagram'])
async def test_shared_meta_callback_maps_verified_accounts_and_receipts(channel_client, monkeypatch, provider):
    import hashlib
    import hmac
    from pydantic import SecretStr
    from app.services.provider_dispatch import FixtureProviderAdapter
    client, sessions, owners, shops = channel_client
    secret = secrets.token_hex(32)
    monkeypatch.setattr(settings, 'META_WEBHOOK_APP_SECRET', SecretStr(secret))
    monkeypatch.setattr(settings, 'META_WEBHOOK_VERIFY_TOKEN', SecretStr(secrets.token_urlsafe(32)))
    rows = []
    for index, owner in enumerate(owners):
        response = await client.post('/api/v1/seller/channels', headers=headers(owner), json={
            'provider': provider, 'account_id': str(10001+index), 'label': 'Fixture Meta',
            'webhook_mode': 'platform', 'credentials': {'access_token': 'fake-token'}})
        assert response.status_code == 201, response.text
        rows.append(response.json())
        await activate_fixture(sessions, rows[-1]['id'])
    stamp = int(datetime.now(timezone.utc).timestamp()*1000)
    entries = [{'id': str(10001+i), 'messaging': [{'sender': {'id': '20002'}, 'recipient': {'id': str(10001+i)}, 'timestamp': stamp,
        'message': {'mid': 'inbound-fixture', 'text': 'Merchant-specific input'}, 'shop_id': str(shops[1-i][0])}]} for i in range(2)]
    path = '/api/v1/webhooks/messaging/meta/'+provider
    async def post(entries):
        raw = json.dumps({'object': 'page' if provider == 'messenger' else 'instagram', 'entry': entries}).encode()
        return await client.post(path, content=raw, headers={'content-type': 'application/json', 'X-Hub-Signature-256': 'sha256='+hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()})
    assert (await post(entries)).json()['events'] == 2
    assert (await post(entries)).json()['duplicates'] == 2
    async with sessions.begin() as session:
        events = (await session.execute(select(InboundEvent))).scalars().all()
        assert {event.shop_id for event in events} == {shop[0] for shop in shops}
        for event in events:
            event.created_at -= timedelta(seconds=20)
    assert await inbound.run_lane(shops[0][0], '20002', channel=provider, sessions=sessions) == 'blocked'
    async with sessions() as session:
        conv = (await session.execute(select(Conversation).where(Conversation.shop_id == shops[0][0], Conversation.channel == provider))).scalar_one()
    receipt = await client.post(f'/api/v1/seller/inbox/{conv.id}/reply', headers={**headers(owners[0]), 'Idempotency-Key': str(uuid.uuid4())}, json={'content': 'Merchant reply'})
    assert receipt.status_code == 202, receipt.text
    # A read update can arrive before HTTP acceptance is committed.
    control = [{'id': '10001', 'messaging': [{'sender': {'id': '20002'}, 'recipient': {'id': '10001'}, 'timestamp': stamp+1, 'read': {'mid': 'mid.accepted'}}]}]
    assert (await post(control)).status_code == 200
    adapter = FixtureProviderAdapter(sessions, httpx.MockTransport(lambda _: httpx.Response(200, json={'recipient_id': '20002', 'message_id': 'mid.accepted'})))
    assert await outbox.dispatch(shops[0][0], uuid.UUID(receipt.json()['outbox_id']), adapter=adapter) == 'sent'
    async with sessions() as session:
        saved = await session.get(OutboundMessage, uuid.UUID(receipt.json()['outbox_id']))
        assert saved.read_at is not None and saved.delivered_at is not None
        assert (await session.execute(select(func.count(OutboundMessage.id)).where(OutboundMessage.shop_id == shops[1][0]))).scalar_one() == 0
    control[0]['messaging'][0].update(timestamp=stamp+2, read={'watermark': stamp+2})
    assert (await post(control)).status_code == 200
    async with sessions() as session:
        assert (await session.execute(select(ProviderReceipt).where(ProviderReceipt.resolution == 'unmapped_watermark'))).scalar_one()
    if provider == 'messenger':
        # Old unmatched receipts must not starve a newer resolvable receipt.
        from app.services.channel_events import recover_receipts
        start = datetime.now(timezone.utc)-timedelta(minutes=2)
        known = None
        async with sessions.begin() as session:
            for index in range(101):
                pending = ProviderReceipt(id=uuid.uuid4(), shop_id=shops[0][0], connection_id=uuid.UUID(rows[0]['id']), provider=provider,
                    buyer_id='20002', event_key=f'fairness-{index}', kind='read', provider_message_id='mid.accepted' if index == 100 else f'unknown-{index}',
                    payload_hash='a'*64, text='', occurred_at=start, created_at=start+timedelta(microseconds=index))
                session.add(pending)
                if index == 100:
                    known = pending.id
            await session.flush()
            await recover_receipts(session, shops[0][0])
            assert (await session.get(ProviderReceipt, known)).applied_at is None
        async with sessions.begin() as session:
            await recover_receipts(session, shops[0][0])
            assert (await session.get(ProviderReceipt, known)).resolution == 'matched_provider_id'


@pytest.mark.asyncio
async def test_new_channel_uses_existing_agent_and_one_durable_completion(channel_client, monkeypatch):
    import sys
    from types import SimpleNamespace
    client, sessions, owners, shops = channel_client
    row, secret = await configured(client, owners[0])
    await activate_fixture(sessions, row['id'], pause=False)
    async with sessions.begin() as session:
        await session.execute(update(Seller).where(Seller.id == owners[0]).values(ai_enabled=True, ai_trust_mode='AUTOPILOT', ai_token_usage=0))
    agent = AsyncMock(return_value='Synthetic product answer')
    monkeypatch.setitem(sys.modules, 'app.agent.rag', SimpleNamespace(run_agent=agent))
    assert (await webhook(client, row, secret, update_body())).status_code == 200
    async with sessions.begin() as session:
        await session.execute(update(InboundEvent).where(InboundEvent.shop_id == shops[0][0]).values(created_at=datetime.now(timezone.utc)-timedelta(seconds=20)))
    assert await inbound.run_lane(shops[0][0], '20002', channel='telegram', sessions=sessions) == 'completed'
    assert await inbound.run_lane(shops[0][0], '20002', channel='telegram', sessions=sessions) == 'waiting'
    agent.assert_awaited_once()
    assert agent.call_args.kwargs['channel'] == 'telegram' and agent.call_args.kwargs['policy_ticket'].connection_id == uuid.UUID(row['id'])
    async with sessions() as session:
        messages = (await session.execute(select(OutboundMessage).where(OutboundMessage.shop_id == shops[0][0]))).scalars().all()
        assert len(messages) == 1 and messages[0].status == 'pending'
        turn = (await session.execute(select(InboundTurn).where(InboundTurn.shop_id == shops[0][0]))).scalar_one()
        assert turn.status == 'completed' and turn.generation_started


@pytest.mark.asyncio
async def test_private_media_is_encrypted_tenant_bound_sanitized_and_tombstoned(channel_client, monkeypatch, tmp_path):
    import base64
    from app.models import MessageAttachment
    from app.services import channel_media
    from app.integrations.messaging.contracts import NormalizedEvent
    from app.services.channel_events import persist
    client, sessions, owners, shops = channel_client
    monkeypatch.setattr(settings, 'UPLOAD_ROOT', tmp_path/'private-media')
    image = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jf0sAAAAASUVORK5CYII=')
    body = update_body()
    body['message']['photo'] = [{'file_id': 'fixture_private_file', 'file_size': len(image)}]
    row, _, conv = await history(channel_client, body=body)
    calls = []
    def respond(request):
        calls.append(request.url.path)
        if request.url.path.endswith('/getFile'):
            return httpx.Response(200, json={'ok': True, 'result': {'file_path': 'photos/fixture.png', 'file_size': len(image)}})
        return httpx.Response(200, content=image, headers={'Content-Type': 'image/png'})
    def factory(provider, account, credentials):
        return ProviderClient(provider, account, credentials, transport=httpx.MockTransport(respond))
    monkeypatch.setattr(channel_media, 'ProviderClient', factory)
    detail = (await client.get(f'/api/v1/seller/inbox/{conv.id}', headers=headers(owners[0]))).json()
    asset = detail['messages'][0]['attachments'][0]
    assert 'fixture_private_file' not in json.dumps(detail) and TOKEN not in json.dumps(detail)
    path = '/api/v1'+asset['path']
    assert (await client.get(path, headers=headers(owners[1]))).status_code == 404
    assert calls == []
    response = await client.get(path, headers=headers(owners[0]))
    assert response.status_code == 200 and response.headers['content-type'] == 'image/png'
    assert response.headers['cache-control'] == 'private, no-store'
    assert (await client.get(path, headers=headers(owners[0]))).status_code == 200 and len(calls) == 2
    async with sessions.begin() as session:
        attachment = await session.get(MessageAttachment, uuid.UUID(asset['id']))
        assert 'fixture_private_file' not in attachment.encrypted_source and attachment.status == 'available'
        connection = await session.get(ChannelConnection, uuid.UUID(row['id']))
        await persist(session, connection, [NormalizedEvent('10001', '20002', 'delete-image', 'deleted', datetime.now(timezone.utc), message_id='111')])
    assert (await client.get(path, headers=headers(owners[0]))).status_code == 410


@pytest.mark.asyncio
async def test_legacy_plaintext_token_writes_are_rejected_without_echo(channel_client):
    client, _, owners, _ = channel_client
    for path, body in [('/api/v1/seller/shop', {'name':'Fixture', 'tiktok_access_token':'MUST-NOT-ECHO'}),
            ('/api/v1/seller/integrations', {'facebook_access_token':'MUST-NOT-ECHO'})]:
        response = await client.post(path, headers=headers(owners[0]), json=body)
        assert response.status_code == 422 and 'MUST-NOT-ECHO' not in response.text


@pytest.mark.asyncio
async def test_new_channel_order_preserves_inventory_payment_and_qualified_action_identity(channel_client, commerce):
    from decimal import Decimal
    from app.models import Product, Customer, Order
    from app.services.orders import create_order, OrderError
    from app.services.payments import confirm_manual_payment, ManualPaymentConfirmation, PaymentError
    from test_orders import checkout
    client, sessions, owners, shops = channel_client
    _, _, conv = await history(channel_client)
    async with sessions.begin() as session:
        await session.execute(update(Seller).where(Seller.id == owners[0]).values(ai_enabled=True, ai_trust_mode='AUTOPILOT'))
    async with sessions() as session:
        created = await create_order(session, shop_id=shops[0][0], buyer_platform_id='20002', channel='telegram', action_key='same-intent', request=checkout())
    async with sessions() as session:
        repeated = await create_order(session, shop_id=shops[0][0], buyer_platform_id='20002', channel='telegram', action_key='same-intent', request=checkout())
        assert repeated.id == created.id
    async with sessions() as session:
        buyer = (await session.execute(select(Customer.platform_id).where(Customer.shop_id == shops[0][0], Customer.platform_source == 'tiktok'))).scalar_one()
        await session.rollback()
        with pytest.raises(OrderError, match='qualified buyer'):
            await create_order(session, shop_id=shops[0][0], buyer_platform_id=buyer, channel='tiktok', action_key='same-intent', request=checkout())
    async with sessions() as session:
        product = await session.get(Product, commerce[3])
        saved = await session.get(Order, created.id)
        assert product.stock == product.variants[0]['stock'] == 1 and saved.status == 'PENDING'
    async with sessions() as session:
        with pytest.raises(PaymentError):
            await confirm_manual_payment(session, actor_id=owners[0], shop_id=shops[0][0], order_id=created.id,
                confirmation=ManualPaymentConfirmation(buyer_id=created.user_id, merchant_id=shops[0][3], amount=Decimal('0.01'), currency='USD', bank_name='ABA', transaction_reference='fixture-wrong-amount', funds_received=True))
    # Explicit state-setting handoff is idempotent and fences future business tools.
    path = f'/api/v1/seller/inbox/{conv.id}/takeover'
    for _ in range(2):
        assert (await client.post(path, headers=headers(owners[0]), json={'enabled':True})).status_code == 200
    async with sessions() as session:
        with pytest.raises(OrderError):
            await create_order(session, shop_id=shops[0][0], buyer_platform_id='20002', channel='telegram', action_key='after-takeover', request=checkout())
        assert (await session.get(Product, commerce[3])).stock == 1


@pytest.mark.asyncio
@pytest.mark.parametrize('change', ['expired', 'key_unavailable'])
async def test_expiry_or_retired_key_blocks_queued_model_work_before_quota(channel_client, monkeypatch, change):
    client, sessions, owners, shops = channel_client
    row, secret = await configured(client, owners[0])
    await activate_fixture(sessions, row['id'], pause=False)
    async with sessions.begin() as session:
        await session.execute(update(Seller).where(Seller.id == owners[0]).values(ai_enabled=True, ai_trust_mode='AUTOPILOT'))
    assert (await webhook(client, row, secret, update_body())).status_code == 200
    async with sessions.begin() as session:
        await session.execute(update(InboundEvent).where(InboundEvent.shop_id == shops[0][0]).values(created_at=datetime.now(timezone.utc)-timedelta(seconds=20)))
        if change == 'expired':
            await session.execute(update(ChannelConnection).where(ChannelConnection.id == uuid.UUID(row['id'])).values(expires_at=datetime.now(timezone.utc)-timedelta(seconds=1)))
    if change == 'key_unavailable':
        monkeypatch.setattr(settings, 'MESSAGING_ACTIVE_KEY', 'retired')
    no_ai = AsyncMock(side_effect=AssertionError('No model call is permitted'))
    monkeypatch.setattr('google.genai.Client', no_ai)
    assert await inbound.run_lane(shops[0][0], '20002', channel='telegram', sessions=sessions) == 'blocked'
    no_ai.assert_not_called()
    async with sessions() as session:
        owner = await session.get(Seller, owners[0])
        turn = (await session.execute(select(InboundTurn).where(InboundTurn.shop_id == shops[0][0]))).scalar_one()
        assert owner.ai_token_usage == 0 and not turn.generation_started
