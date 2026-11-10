import asyncio
import json
import hmac
import hashlib
import uuid
from datetime import timedelta
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from fastapi import HTTPException
import httpx
import pytest
from sqlalchemy import func, select

import test_payments_postgres as payment_fixtures
import test_orders_postgres as order_fixtures
import test_tenant_identity_postgres as tenant_fixtures
from test_orders import checkout
from test_tenant_identity_postgres import headers
from app.models import (
    InboundEvent,
    InboundTurn,
    OutboundMessage,
    Conversation,
    Customer,
    Seller,
    Product,
    Order,
    Shop,
)
from app.services import inbound, outbox, automation
from app.services.delivery import DeliveryResult
from app.services.orders import create_order

payment_database = payment_fixtures.payment_database
commerce = order_fixtures.commerce
tenant_client = tenant_fixtures.tenant_client


@pytest.fixture
def messaging(commerce, monkeypatch):
    sessions = commerce[0]
    for module in (inbound, outbox, automation):
        monkeypatch.setattr(module, "AsyncSessionLocal", sessions)
    monkeypatch.setattr("app.worker.tasks.AsyncSessionLocal", sessions)
    return commerce


async def event(messaging, event_id="EVENT-1", **overrides):
    sessions, _, shops, _ = messaging
    async with sessions() as session:
        shop = (
            await session.execute(select(Shop).where(Shop.id == shops[0][0]))
        ).scalar_one()
        buyer = (
            await session.execute(select(Customer).where(Customer.shop_id == shop.id))
        ).scalar_one()
        data = {
            "message_id": event_id,
            "sender_id": buyer.platform_id,
            "recipient_id": shop.tiktok_page_id,
            "text": "hello",
            **overrides,
        }
    async with sessions() as session:
        result = await inbound.ingest(session, json.dumps(data).encode())
    return result, data


async def ready(messaging):
    sessions, _, shops, _ = messaging
    async with sessions.begin() as session:
        rows = (
            (
                await session.execute(
                    select(InboundEvent).where(InboundEvent.shop_id == shops[0][0])
                )
            )
            .scalars()
            .all()
        )
        for row in rows:
            row.created_at -= timedelta(seconds=5)


async def queue(messaging, text="A real draft reply"):
    sessions, _, shops, _ = messaging
    async with sessions() as session:
        buyer = (
            await session.execute(
                select(Customer).where(Customer.shop_id == shops[0][0])
            )
        ).scalar_one()
        ticket = await automation.policy(session, shops[0][0], buyer.platform_id)
    assert await automation.finish(ticket, text) == "pending"
    async with sessions() as session:
        row = (
            (
                await session.execute(
                    select(OutboundMessage)
                    .where(OutboundMessage.shop_id == shops[0][0])
                    .order_by(OutboundMessage.created_at.desc())
                )
            )
            .scalars()
            .first()
        )
        return row


@pytest.mark.asyncio
async def test_concurrent_ingestion_is_durable_unique_and_rejects_changed_payload(
    messaging,
):
    results = await asyncio.gather(event(messaging), event(messaging))
    assert results[0][0]["event_id"] == results[1][0]["event_id"]
    assert sorted(r[0]["duplicate"] for r in results) == [False, True]
    with pytest.raises(HTTPException) as error:
        await event(messaging, text="different")
    assert error.value.status_code == 409
    sessions, _, shops, _ = messaging
    async with sessions() as session:
        assert (
            await session.execute(
                select(func.count(InboundEvent.id)).where(
                    InboundEvent.shop_id == shops[0][0]
                )
            )
        ).scalar_one() == 1


@pytest.mark.asyncio
async def test_redis_notification_failure_does_not_lose_ingested_event(
    messaging, monkeypatch
):
    receipt, _ = await event(messaging)
    monkeypatch.setattr(
        "app.core.redis.redis_pool.set", AsyncMock(side_effect=ConnectionError)
    )
    assert not await inbound.notify(receipt)
    replay, _ = await event(messaging)
    assert replay["duplicate"] and replay["event_id"] == receipt["event_id"]


@pytest.mark.asyncio
async def test_concurrent_workers_create_one_immutable_batch_and_outbox(
    messaging, monkeypatch
):
    receipt, _ = await event(messaging)
    await event(messaging, "EVENT-2", text="second")
    await ready(messaging)
    started, release = asyncio.Event(), asyncio.Event()

    async def generate(*args, **kwargs):
        started.set()
        await release.wait()
        return "Reply"

    model = AsyncMock(side_effect=generate)
    monkeypatch.setattr("app.agent.rag.run_agent", model)
    running = asyncio.create_task(
        inbound.run_lane(receipt["shop_id"], receipt["buyer_id"])
    )
    await asyncio.wait_for(started.wait(), 5)
    assert await inbound.run_lane(receipt["shop_id"], receipt["buyer_id"]) == "busy"
    release.set()
    assert await running == "completed"
    assert model.await_count == 1 and model.call_args.args[2] == "hello\nsecond"
    assert await inbound.run_lane(receipt["shop_id"], receipt["buyer_id"]) == "waiting"
    sessions, owners, shops, _ = messaging
    async with sessions() as session:
        rows = (
            (
                await session.execute(
                    select(InboundEvent).where(InboundEvent.shop_id == shops[0][0])
                )
            )
            .scalars()
            .all()
        )
        assert len({r.turn_id for r in rows}) == 1 and all(r.message_id for r in rows)
        assert (
            await session.execute(
                select(func.count(OutboundMessage.id)).where(
                    OutboundMessage.shop_id == shops[0][0]
                )
            )
        ).scalar_one() == 1
        owner = (
            await session.execute(select(Seller).where(Seller.id == owners[0]))
        ).scalar_one()
        assert owner.ai_token_usage == 1


@pytest.mark.asyncio
async def test_pre_generation_restart_reuses_batch_and_reserves_quota_once(
    messaging, monkeypatch
):
    receipt, _ = await event(messaging)
    await ready(messaging)
    execute = inbound.execute_turn
    monkeypatch.setattr(inbound, "execute_turn", AsyncMock(side_effect=ConnectionError))
    assert (
        await inbound.run_lane(receipt["shop_id"], receipt["buyer_id"]) == "retryable"
    )
    sessions, _, shops, _ = messaging
    async with sessions.begin() as session:
        turn = (
            await session.execute(
                select(InboundTurn).where(InboundTurn.shop_id == shops[0][0])
            )
        ).scalar_one()
        original = turn.id
        turn.available_at = outbox.now() - timedelta(seconds=1)
    monkeypatch.setattr(inbound, "execute_turn", execute)
    monkeypatch.setattr(
        "app.agent.rag.run_agent", AsyncMock(return_value="Recovered reply")
    )
    assert (
        await inbound.run_lane(receipt["shop_id"], receipt["buyer_id"]) == "completed"
    )
    async with sessions() as session:
        turn = (
            await session.execute(
                select(InboundTurn).where(InboundTurn.shop_id == shops[0][0])
            )
        ).scalar_one()
        assert turn.id == original and turn.attempts == 2 and turn.quota_reserved


@pytest.mark.asyncio
async def test_crash_after_order_mutation_requires_review_without_business_replay(
    messaging, monkeypatch
):
    receipt, _ = await event(messaging, text="buy")
    await ready(messaging)
    sessions, owners, shops, _ = messaging

    async def create_then_crash(buyer, shop_id, text, memory, **kwargs):
        async with sessions() as session:
            await create_order(
                session,
                shop_id=shop_id,
                buyer_platform_id=buyer,
                action_key=kwargs["action_id"],
                request=checkout(),
                policy_ticket=kwargs["policy_ticket"],
            )
        raise ConnectionError("process interrupted after committed business action")

    model = AsyncMock(side_effect=create_then_crash)
    monkeypatch.setattr("app.agent.rag.run_agent", model)
    assert (
        await inbound.run_lane(receipt["shop_id"], receipt["buyer_id"])
        == "review_required"
    )
    assert (await event(messaging, text="buy"))[0]["duplicate"]
    assert await inbound.run_lane(receipt["shop_id"], receipt["buyer_id"]) == "waiting"
    assert model.await_count == 1
    async with sessions() as session:
        product = (
            await session.execute(select(Product).where(Product.seller_id == owners[0]))
        ).scalar_one()
        assert product.stock == 1
        assert (
            await session.execute(
                select(func.count(Order.id)).where(
                    Order.shop_id == shops[0][0], Order.action_key.is_not(None)
                )
            )
        ).scalar_one() == 1
        conv = (
            await session.execute(
                select(Conversation).where(Conversation.shop_id == shops[0][0])
            )
        ).scalar_one()
        assert conv.is_human_takeover and conv.takeover_reason == "PROCESSING_REVIEW"


@pytest.mark.asyncio
async def test_production_adapter_is_disabled_and_cannot_call_http(messaging):
    record = await queue(messaging)
    with patch.object(
        httpx.AsyncClient,
        "post",
        AsyncMock(side_effect=AssertionError("network forbidden")),
    ) as post:
        assert await outbox.dispatch(record.shop_id, record.id) == "failed"
        post.assert_not_awaited()
    sessions = messaging[0]
    async with sessions() as session:
        row = (
            await session.execute(
                select(OutboundMessage).where(
                    OutboundMessage.shop_id == record.shop_id,
                    OutboundMessage.id == record.id,
                )
            )
        ).scalar_one()
        assert row.error_code == "provider_disabled" and row.provider_message_id is None


@pytest.mark.parametrize(
    "result",
    [DeliveryResult("accepted", "ok"), DeliveryResult("ambiguous", "timeout"), None],
)
@pytest.mark.asyncio
async def test_unverified_outcome_is_review_only_never_retry_or_sent(messaging, result):
    record = await queue(messaging)
    adapter = SimpleNamespace(send=AsyncMock(return_value=result))
    assert (
        await outbox.dispatch(record.shop_id, record.id, adapter=adapter)
        == "review_required"
    )
    assert (
        await outbox.dispatch(record.shop_id, record.id, adapter=adapter)
        == "review_required"
    )
    assert adapter.send.await_count == 1


@pytest.mark.asyncio
async def test_timeout_and_sending_restart_never_blindly_resubmit(messaging):
    record = await queue(messaging)
    adapter = SimpleNamespace(send=AsyncMock(side_effect=TimeoutError))
    assert (
        await outbox.dispatch(record.shop_id, record.id, adapter=adapter)
        == "review_required"
    )
    # Simulate another persisted sending attempt whose process died before ack.
    sessions = messaging[0]
    async with sessions.begin() as session:
        row = (
            await session.execute(
                select(OutboundMessage).where(
                    OutboundMessage.shop_id == record.shop_id,
                    OutboundMessage.id == record.id,
                )
            )
        ).scalar_one()
        row.status, row.lease_until = "sending", outbox.now() - timedelta(seconds=1)
    assert await outbox.recover_sending(record.shop_id) == 1
    assert (
        await outbox.dispatch(record.shop_id, record.id, adapter=adapter)
        == "review_required"
    )
    assert adapter.send.await_count == 1


@pytest.mark.asyncio
async def test_proven_rate_rejection_obeys_backoff_and_attempt_limit(messaging):
    record = await queue(messaging)
    adapter = SimpleNamespace(
        send=AsyncMock(
            return_value=DeliveryResult(
                "rejected", "rate_limited", retryable=True, retry_after=30
            )
        )
    )
    sessions = messaging[0]
    for attempt in range(5):
        before = outbox.now()
        assert await outbox.dispatch(record.shop_id, record.id, adapter=adapter) == (
            "retryable" if attempt < 4 else "failed"
        )
        async with sessions.begin() as session:
            row = (
                await session.execute(
                    select(OutboundMessage).where(
                        OutboundMessage.shop_id == record.shop_id,
                        OutboundMessage.id == record.id,
                    )
                )
            ).scalar_one()
            assert row.attempts == attempt + 1
            if attempt < 4:
                assert row.available_at >= before + timedelta(seconds=30)
                assert (
                    await outbox.dispatch(record.shop_id, record.id, adapter=adapter)
                    == "retryable"
                )
                row.available_at = outbox.now() - timedelta(seconds=1)
    assert adapter.send.await_count == 5


@pytest.mark.parametrize("change", ["pause", "shop", "takeover", "mode"])
@pytest.mark.asyncio
async def test_authorization_changes_before_dispatch_block_adapter(messaging, change):
    record = await queue(messaging)
    sessions, owners, shops, _ = messaging
    async with sessions.begin() as session:
        owner = (
            await session.execute(select(Seller).where(Seller.id == owners[0]))
        ).scalar_one()
        conv = (
            await session.execute(
                select(Conversation).where(Conversation.shop_id == shops[0][0])
            )
        ).scalar_one()
        if change == "pause":
            owner.ai_enabled = False
        if change == "mode":
            owner.ai_trust_mode = "CAUTIOUS"
        if change == "takeover":
            conv.is_human_takeover = True
        if change == "shop":
            (
                await session.execute(select(Shop).where(Shop.id == shops[0][0]))
            ).scalar_one().is_active = False
    sender = AsyncMock(return_value=DeliveryResult("accepted", "ok", "mock"))
    assert (
        await outbox.dispatch(
            record.shop_id, record.id, adapter=SimpleNamespace(send=sender)
        )
        == "blocked"
    )
    sender.assert_not_awaited()


@pytest.mark.asyncio
async def test_manual_reply_idempotency_failure_visibility_and_cross_tenant_guards(
    payment_database, tenant_client, monkeypatch
):
    sessions, owners, shops = payment_database
    client, ids, staff_id, _ = tenant_client
    monkeypatch.setattr(outbox, "AsyncSessionLocal", sessions)
    key = str(uuid.uuid4())
    url = f"/api/v1/seller/inbox/{ids[0]}/reply"
    auth = {**headers(staff_id), "Idempotency-Key": key}
    responses = await asyncio.gather(
        *(
            client.post(url, json={"content": "Human response"}, headers=auth)
            for _ in range(2)
        )
    )
    assert all(r.status_code == 202 for r in responses)
    assert responses[0].json()["message_id"] == responses[1].json()["message_id"]
    assert not responses[0].json()["delivery_enabled"]
    assert (
        await client.post(url, json={"content": "Changed"}, headers=auth)
    ).status_code == 409
    assert (
        await client.post(
            f"/api/v1/seller/inbox/{ids[1]}/reply",
            json={"content": "bad"},
            headers=auth,
        )
    ).status_code == 404
    record_id = uuid.UUID(responses[0].json()["outbox_id"])
    assert await outbox.dispatch(shops[1][0], record_id) == "missing"
    assert await outbox.dispatch(shops[0][0], record_id) == "failed"
    history = await client.get(
        f"/api/v1/seller/inbox/{ids[0]}", headers=headers(owners[0])
    )
    assert (
        history.json()["messages"][-1]["delivery"]["error_code"] == "provider_disabled"
    )


@pytest.mark.asyncio
async def test_recovery_scan_preserves_rows_when_redis_unavailable(messaging):
    from app.worker.tasks import recover_messaging

    await event(messaging)
    await queue(messaging)
    redis = SimpleNamespace(enqueue_job=AsyncMock(side_effect=ConnectionError))
    assert (await recover_messaging({"redis": redis}))[
        "status"
    ] == "notification_unavailable"
    redis.enqueue_job = AsyncMock()
    assert (await recover_messaging({"redis": redis}))["queued"] >= 2
    names = {call.args[0] for call in redis.enqueue_job.call_args_list}
    assert names >= {"process_inbound_lane", "dispatch_outbound"}


@pytest.mark.asyncio
async def test_real_webhook_commits_before_redis_notification_failure(
    payment_database, tenant_client, monkeypatch
):
    from app.config import settings

    sessions, _, shops = payment_database
    client = tenant_client[0]
    monkeypatch.setattr(settings, "TIKTOK_APP_SECRET", "private-test-hmac-key")
    monkeypatch.setattr(
        "app.api.v1.tiktok_webhook.notify", AsyncMock(return_value=False)
    )
    async with sessions() as session:
        page = (
            (await session.execute(select(Shop).where(Shop.id == shops[0][0])))
            .scalar_one()
            .tiktok_page_id
        )
    raw = json.dumps(
        {
            "message_id": "HTTP-1",
            "sender_id": "http-buyer",
            "recipient_id": page,
            "text": "hello",
        }
    ).encode()
    auth = {
        "x-tiktok-signature": hmac.new(
            settings.TIKTOK_APP_SECRET.encode(), raw, hashlib.sha256
        ).hexdigest()
    }
    first = await client.post("/api/v1/webhooks/tiktok/", content=raw, headers=auth)
    second = await client.post("/api/v1/webhooks/tiktok/", content=raw, headers=auth)
    assert first.status_code == second.status_code == 200
    assert (
        first.json()["event_id"] == second.json()["event_id"]
        and second.json()["duplicate"]
    )
    async with sessions() as session:
        assert (
            await session.execute(
                select(func.count(InboundEvent.id)).where(
                    InboundEvent.shop_id == shops[0][0]
                )
            )
        ).scalar_one() == 1


@pytest.mark.asyncio
async def test_expired_processing_lease_after_generation_is_review_only(
    messaging, monkeypatch
):
    receipt, _ = await event(messaging)
    await ready(messaging)
    sessions, _, shops, _ = messaging
    turn_id, run_id = await inbound.claim_turn(
        shops[0][0], receipt["buyer_id"], sessions
    )
    await inbound.prepare_turn(shops[0][0], turn_id, run_id, sessions)
    async with sessions.begin() as session:
        turn = (
            await session.execute(
                select(InboundTurn).where(
                    InboundTurn.shop_id == shops[0][0], InboundTurn.id == turn_id
                )
            )
        ).scalar_one()
        turn.generation_started, turn.lease_until = (
            True,
            outbox.now() - timedelta(seconds=1),
        )
    model = AsyncMock()
    monkeypatch.setattr("app.agent.rag.run_agent", model)
    assert (
        await inbound.run_lane(receipt["shop_id"], receipt["buyer_id"])
        == "review_required"
    )
    model.assert_not_awaited()
    async with sessions() as session:
        assert (
            (
                await session.execute(
                    select(Conversation).where(Conversation.shop_id == shops[0][0])
                )
            )
            .scalar_one()
            .is_human_takeover
        )


@pytest.mark.parametrize("change", ["logout", "membership", "suspension"])
@pytest.mark.asyncio
async def test_pending_manual_reply_rechecks_staff_authorization(
    payment_database, tenant_client, monkeypatch, change
):
    sessions, _, shops = payment_database
    client, ids, staff_id, _ = tenant_client
    monkeypatch.setattr(outbox, "AsyncSessionLocal", sessions)
    response = await client.post(
        f"/api/v1/seller/inbox/{ids[0]}/reply",
        json={"content": "Human response"},
        headers={**headers(staff_id), "Idempotency-Key": str(uuid.uuid4())},
    )
    assert response.status_code == 202
    async with sessions.begin() as session:
        staff = (
            await session.execute(select(Seller).where(Seller.id == staff_id))
        ).scalar_one()
        if change == "logout":
            staff.token_version += 1
        if change == "membership":
            staff.shop_id = shops[1][0]
        if change == "suspension":
            staff.is_active = False
    adapter = SimpleNamespace(
        send=AsyncMock(return_value=DeliveryResult("accepted", "ok", "mock"))
    )
    assert (
        await outbox.dispatch(
            shops[0][0], uuid.UUID(response.json()["outbox_id"]), adapter=adapter
        )
        == "blocked"
    )
    adapter.send.assert_not_awaited()


@pytest.mark.asyncio
async def test_owner_review_is_scoped_and_does_not_resend_or_claim_delivery(
    payment_database, tenant_client, monkeypatch
):
    sessions, owners, shops = payment_database
    client, ids, staff_id, _ = tenant_client
    monkeypatch.setattr(outbox, "AsyncSessionLocal", sessions)
    response = await client.post(
        f"/api/v1/seller/inbox/{ids[0]}/reply",
        json={"content": "Check receipt"},
        headers={**headers(staff_id), "Idempotency-Key": str(uuid.uuid4())},
    )
    record_id = uuid.UUID(response.json()["outbox_id"])
    adapter = SimpleNamespace(send=AsyncMock(side_effect=TimeoutError))
    assert (
        await outbox.dispatch(shops[0][0], record_id, adapter=adapter)
        == "review_required"
    )
    url = f"/api/v1/seller/inbox/{ids[0]}/delivery/{record_id}/acknowledge"
    # Defense in depth: even a stale writer clearing takeover cannot restart AI
    # before the owner reviews this unknown submission outcome.
    async with sessions.begin() as session:
        conv = (await session.execute(select(Conversation).where(
            Conversation.shop_id == shops[0][0], Conversation.id == ids[0]
        ))).scalar_one()
        conv.is_human_takeover = False
    async with sessions() as session:
        with pytest.raises(automation.AutomationBlocked, match="owner review"):
            await automation.policy(session, shops[0][0], conv.customer_platform_id)
    resume = f"/api/v1/seller/inbox/{ids[0]}/takeover"
    assert (
        await client.post(resume, json={"enabled": False}, headers=headers(owners[0]))
    ).status_code == 409
    assert (
        await client.post(url, headers=headers(staff_id, role="OWNER"))
    ).status_code == 403
    assert (await client.post(url, headers=headers(owners[1]))).status_code == 404
    result = await client.post(
        url, headers=headers(owners[0]), json={"status": "sent", "delivered": True}
    )
    assert (
        result.status_code == 200
        and not result.json()["resent"]
        and not result.json()["delivered"]
    )
    assert result.json()["status"] == "review_required"
    assert (
        await outbox.dispatch(shops[0][0], record_id, adapter=adapter)
        == "review_required"
    )
    assert adapter.send.await_count == 1
    assert (
        await client.post(resume, json={"enabled": False}, headers=headers(owners[0]))
    ).status_code == 200


@pytest.mark.asyncio
async def test_legacy_raw_job_requires_review_without_model_or_stock_replay(
    messaging, monkeypatch
):
    receipt, data = await event(messaging)
    sessions, owners, shops, _ = messaging
    # A different old raw job can have effects predating the durable ledger.
    data["message_id"] = "LEGACY-UNKNOWN"
    async with sessions() as session:
        legacy = await inbound.ingest(session, json.dumps(data).encode(), legacy=True)
    await ready(messaging)
    model = AsyncMock()
    monkeypatch.setattr("app.agent.rag.run_agent", model)
    assert (
        await inbound.run_lane(legacy["shop_id"], legacy["buyer_id"])
        == "review_required"
    )
    model.assert_not_awaited()
    async with sessions() as session:
        turn = (
            await session.execute(
                select(InboundTurn).where(InboundTurn.shop_id == shops[0][0])
            )
        ).scalar_one()
        assert (
            turn.error_code == "legacy_ingestion_unknown"
            and not turn.generation_started
        )
        assert not turn.quota_reserved
        owner = (
            await session.execute(select(Seller).where(Seller.id == owners[0]))
        ).scalar_one()
        assert owner.ai_token_usage == 0
        assert (
            (
                await session.execute(
                    select(Conversation).where(Conversation.shop_id == shops[0][0])
                )
            )
            .scalar_one()
            .is_human_takeover
        )


@pytest.mark.asyncio
async def test_identical_provider_and_buyer_ids_in_independent_shops_are_isolated(
    messaging,
):
    receipt, data = await event(messaging)
    sessions, _, shops, _ = messaging
    async with sessions() as session:
        page = (
            (await session.execute(select(Shop).where(Shop.id == shops[1][0])))
            .scalar_one()
            .tiktok_page_id
        )
    data["recipient_id"] = page
    async with sessions() as session:
        other = await inbound.ingest(session, json.dumps(data).encode())
    assert (
        other["shop_id"] != receipt["shop_id"]
        and other["event_id"] != receipt["event_id"]
    )
    async with sessions() as session:
        assert (
            await session.execute(
                select(func.count(InboundEvent.id)).where(
                    InboundEvent.shop_id == shops[0][0]
                )
            )
        ).scalar_one() == 1
        assert (
            await session.execute(
                select(func.count(InboundEvent.id)).where(
                    InboundEvent.shop_id == shops[1][0]
                )
            )
        ).scalar_one() == 1


@pytest.mark.asyncio
async def test_expired_turn_fence_cannot_mutate_stock_or_queue_reply(messaging):
    receipt, _ = await event(messaging)
    await ready(messaging)
    sessions, owners, shops, _ = messaging
    turn_id, run_id = await inbound.claim_turn(
        shops[0][0], receipt["buyer_id"], sessions
    )
    await inbound.prepare_turn(shops[0][0], turn_id, run_id, sessions)
    async with sessions() as session:
        ticket = replace(
            await automation.policy(session, shops[0][0], receipt["buyer_id"]),
            turn_id=turn_id,
            run_id=run_id,
        )
    async with sessions.begin() as session:
        turn = (
            await session.execute(
                select(InboundTurn).where(
                    InboundTurn.shop_id == shops[0][0], InboundTurn.id == turn_id
                )
            )
        ).scalar_one()
        turn.lease_until = outbox.now() - timedelta(seconds=1)
    with pytest.raises(automation.AutomationBlocked):
        await automation.finish(ticket, "Stale reply")
    with pytest.raises(automation.AutomationBlocked):
        async with sessions() as session:
            await create_order(
                session,
                shop_id=shops[0][0],
                buyer_platform_id=receipt["buyer_id"],
                action_key="turn:" + turn_id.hex,
                request=checkout(),
                policy_ticket=ticket,
            )
    async with sessions() as session:
        assert (
            await session.execute(
                select(Product.stock).where(Product.seller_id == owners[0])
            )
        ).scalar_one() == 2
        assert (
            await session.execute(
                select(func.count(OutboundMessage.id)).where(
                    OutboundMessage.shop_id == shops[0][0]
                )
            )
        ).scalar_one() == 0
