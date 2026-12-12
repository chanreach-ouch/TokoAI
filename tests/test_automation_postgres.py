import asyncio
import json
from unittest.mock import AsyncMock
from types import SimpleNamespace

import pytest
from sqlalchemy import select
from fastapi import HTTPException

from test_payments_postgres import payment_database
from test_orders_postgres import commerce, inventory
from test_orders import checkout
from app.models import Seller, Conversation, Customer, Message
from app.services import automation, outbox
from app.services.delivery import DeliveryResult
from app.models import OutboundMessage
from app.services.automation import AutomationBlocked, policy, check, finish
from app.services.orders import create_order
from app.api.v1.inbox import toggle_takeover, TakeoverRequest
from app.api.v1.settings import update_settings, SettingsUpdate


async def context(commerce):
    sessions, owners, shops, _ = commerce
    async with sessions() as session:
        customer = (await session.execute(select(Customer).where(Customer.shop_id == shops[0][0]))).scalar_one()
        return await policy(session, shops[0][0], customer.platform_id)


@pytest.mark.parametrize('mode,faq,status,sends', [
    ('CAUTIOUS', False, 'draft', 0), ('CAUTIOUS', True, 'draft', 0),
    ('BALANCED', False, 'draft', 0), ('BALANCED', True, 'pending', 0),
    ('AUTOPILOT', False, 'pending', 0),
])
@pytest.mark.asyncio
async def test_modes_enforce_drafts_tools_and_sending(commerce, monkeypatch, mode, faq, status, sends):
    sessions, owners, _, _ = commerce
    monkeypatch.setattr(automation, 'AsyncSessionLocal', sessions)
    sender = AsyncMock(return_value=DeliveryResult('accepted', 'ok', 'mock-provider-id'))
    monkeypatch.setattr(outbox, 'AsyncSessionLocal', sessions)
    async with sessions.begin() as session:
        (await session.execute(select(Seller).where(Seller.id == owners[0]))).scalar_one().ai_trust_mode = mode
        from app.models.faq import FAQ
        session.add(FAQ(seller_id=owners[0], question='Shipping?', answer='Stored answer'))
    ticket = await context(commerce)
    if mode == 'AUTOPILOT':
        await check(ticket, tool=True)
    else:
        with pytest.raises(AutomationBlocked): await check(ticket, tool=True)
    assert await finish(ticket, 'Stored answer', faq=faq, faq_question='Shipping?') == status
    assert sender.await_count == sends
    async with sessions() as session:
        message = (await session.execute(select(Message).where(Message.conversation_id == ticket.conversation_id))).scalar_one()
        assert message.is_draft == (status == 'draft') and message.delivery_status == status
        record = (await session.execute(select(OutboundMessage).where(OutboundMessage.shop_id == ticket.shop_id))).scalar_one_or_none()
    if status == 'pending':
        assert await outbox.dispatch(ticket.shop_id, record.id, adapter=SimpleNamespace(send=sender)) == 'sent'
        assert sender.await_count == 1
    else:
        assert record is None


@pytest.mark.parametrize('change', ['pause_resume', 'mode_roundtrip', 'takeover_resume', 'suspend', 'role', 'shop'])
@pytest.mark.asyncio
async def test_policy_changes_invalidate_inflight_ticket_and_checkout(commerce, monkeypatch, change):
    sessions, owners, shops, _ = commerce
    monkeypatch.setattr(automation, 'AsyncSessionLocal', sessions)
    ticket = await context(commerce)
    if change in {'pause_resume', 'mode_roundtrip'}:
        for value in [False, True]:
            req = SettingsUpdate(ai_enabled=value) if change == 'pause_resume' else SettingsUpdate(ai_trust_mode='BALANCED' if not value else 'AUTOPILOT')
            async with sessions() as session: await update_settings(req, str(owners[0]), session, payload={"ver":0})
    elif change == 'takeover_resume':
        for value in [True, False]:
            async with sessions() as session: await toggle_takeover(ticket.conversation_id, TakeoverRequest(enabled=value), str(owners[0]), session, payload={"ver":0})
    else:
        async with sessions.begin() as session:
            owner = (await session.execute(select(Seller).where(Seller.id == owners[0]))).scalar_one()
            if change == 'suspend': owner.is_active = False
            elif change == 'role': owner.role = 'AGENT'
            elif change == 'shop':
                from app.models import Shop
                (await session.execute(select(Shop).where(Shop.id == shops[0][0]))).scalar_one().is_active = False
    with pytest.raises(AutomationBlocked): await check(ticket)
    with pytest.raises((AutomationBlocked, HTTPException)):
        async with sessions() as session:
            await create_order(session, shop_id=shops[0][0], buyer_platform_id=ticket.buyer_id,
                action_key='STALE-EVENT', request=checkout(), policy_ticket=ticket)
    assert await inventory(commerce) == (2, 2, 0)


@pytest.mark.asyncio
async def test_takeover_during_generation_prevents_tool_and_send(commerce, monkeypatch):
    from app.agent import rag
    sessions, owners, _, _ = commerce
    monkeypatch.setattr(automation, 'AsyncSessionLocal', sessions)
    monkeypatch.setattr(rag, 'AsyncSessionLocal', sessions)
    monkeypatch.setattr(rag, 'retrieve_relevant_products', AsyncMock(return_value=[]))
    monkeypatch.setattr(rag, 'load_image_part', AsyncMock(return_value=None))
    ticket = await context(commerce)
    async def generate(**kwargs):
        async with sessions() as session:
            await toggle_takeover(ticket.conversation_id, TakeoverRequest(enabled=True), str(owners[0]), session, payload={"ver":0})
        return SimpleNamespace(function_calls=[SimpleNamespace(name='create_order', args=checkout().model_dump(mode='json'))])
    generation = AsyncMock(side_effect=generate)
    monkeypatch.setattr(rag.client.aio.models, 'generate_content', generation)
    create = AsyncMock()
    monkeypatch.setattr(rag, 'create_order', create)
    with pytest.raises(AutomationBlocked):
        await rag.run_agent(ticket.buyer_id, ticket.shop_id, 'buy', [], action_id='EVENT', policy_ticket=ticket)
    create.assert_not_awaited()
    assert generation.await_count == 1 and await inventory(commerce) == (2, 2, 0)


@pytest.mark.asyncio
async def test_takeover_serializes_with_actual_outbound_submission(commerce, monkeypatch):
    sessions, owners, _, _ = commerce
    monkeypatch.setattr(automation, 'AsyncSessionLocal', sessions)
    ticket = await context(commerce)
    started, release = asyncio.Event(), asyncio.Event()
    async def send(**kwargs):
        started.set()
        await release.wait()
        return DeliveryResult("accepted", "ok", "mock-race-id")
    sender = AsyncMock(side_effect=send)
    monkeypatch.setattr(outbox, 'AsyncSessionLocal', sessions)
    assert await finish(ticket, 'reply') == 'pending'
    async with sessions() as session:
        record = (await session.execute(select(OutboundMessage).where(OutboundMessage.shop_id == ticket.shop_id))).scalar_one()
    sending = asyncio.create_task(outbox.dispatch(ticket.shop_id, record.id, adapter=SimpleNamespace(send=sender)))
    await asyncio.wait_for(started.wait(), 5)
    async def takeover():
        async with sessions() as session:
            return await toggle_takeover(ticket.conversation_id, TakeoverRequest(enabled=True), str(owners[0]), session, payload={"ver":0})
    taking = asyncio.create_task(takeover())
    try:
        with pytest.raises(asyncio.TimeoutError): await asyncio.wait_for(asyncio.shield(taking), .1)
    finally:
        release.set()
    assert await sending == 'sent'
    assert (await taking)['is_human_takeover']
    with pytest.raises(AutomationBlocked): await finish(ticket, 'stale reply')
    assert sender.await_count == 1


@pytest.mark.parametrize('reason', ['paused', 'takeover', 'suspended', 'quota', 'shop'])
@pytest.mark.asyncio
async def test_worker_aborts_before_stt_or_generation(commerce, monkeypatch, reason):
    from app.worker import tasks
    sessions, owners, shops, _ = commerce
    ticket = await context(commerce)
    async with sessions.begin() as session:
        owner = (await session.execute(select(Seller).where(Seller.id == owners[0]))).scalar_one()
        conv = (await session.execute(select(Conversation).where(Conversation.id == ticket.conversation_id,
            Conversation.shop_id == ticket.shop_id))).scalar_one()
        if reason == 'paused': owner.ai_enabled = False
        if reason == 'suspended': owner.is_active = False
        if reason == 'takeover': conv.is_human_takeover = True
        if reason == 'quota': owner.ai_token_usage = owner.ai_message_limit
        from app.models import Shop
        shop = (await session.execute(select(Shop).where(Shop.id == shops[0][0]))).scalar_one()
        page = shop.tiktok_page_id
        if reason == 'shop': shop.is_active = False
    item = {'message_id': 'VOICE-1', 'text': '', 'audio_url': 'https://media.invalid/voice.ogg'}
    monkeypatch.setattr(tasks, 'AsyncSessionLocal', sessions)
    stt, agent = AsyncMock(), AsyncMock()
    monkeypatch.setattr('app.services.voice_service.transcribe_khmer_voice_note', stt)
    monkeypatch.setattr('app.agent.rag.run_agent', agent)
    await tasks.process_tiktok_message({}, json.dumps({**item, 'sender_id': ticket.buyer_id, 'recipient_id': page}).encode())
    stt.assert_not_awaited()
    agent.assert_not_awaited()
    async with sessions() as session:
        messages = (await session.execute(select(Message).where(Message.conversation_id == ticket.conversation_id))).scalars().all()
        assert len(messages) == (0 if reason in {'suspended', 'shop'} else 1)


@pytest.mark.asyncio
async def test_negotiation_remains_unapproved_and_cannot_bypass_catalog_price(commerce, monkeypatch):
    from app.services.orders import OrderError
    sessions, _, shops, _ = commerce
    monkeypatch.setattr(automation, 'AsyncSessionLocal', sessions)
    ticket = await context(commerce)
    result = await automation.record_bargain(ticket, 'TEE-A', '5.00')
    assert result['status'] == 'merchant_quote_required'
    async with sessions() as session:
        with pytest.raises(OrderError, match='Negotiated prices'):
            await create_order(session, shop_id=shops[0][0], buyer_platform_id=ticket.buyer_id,
                action_key='OFFER-EVENT', request=checkout(), policy_ticket=ticket)
    assert await inventory(commerce) == (2, 2, 0)


@pytest.mark.asyncio
async def test_balanced_faq_rechecks_current_answer_and_delivery_failure_is_visible(commerce, monkeypatch):
    sessions, owners, _, _ = commerce
    monkeypatch.setattr(automation, 'AsyncSessionLocal', sessions)
    sender = AsyncMock(return_value=DeliveryResult('rejected', 'invalid_recipient'))
    monkeypatch.setattr(outbox, 'AsyncSessionLocal', sessions)
    async with sessions.begin() as session:
        owner = (await session.execute(select(Seller).where(Seller.id == owners[0]))).scalar_one()
        owner.ai_trust_mode = 'BALANCED'
        from app.models.faq import FAQ
        session.add(FAQ(seller_id=owners[0], question='Shipping?', answer='Current stored answer'))
    ticket = await context(commerce)
    with pytest.raises(AutomationBlocked):
        await finish(ticket, 'Old answer', faq=True, faq_question='Shipping?')
    sender.assert_not_awaited()
    assert await finish(ticket, 'Current stored answer', faq=True, faq_question='Shipping?') == 'pending'
    async with sessions() as session:
        record = (await session.execute(select(OutboundMessage).where(OutboundMessage.shop_id == ticket.shop_id))).scalar_one()
    assert await outbox.dispatch(ticket.shop_id, record.id, adapter=SimpleNamespace(send=sender)) == 'failed'



@pytest.mark.parametrize('mode', ['CAUTIOUS', 'BALANCED', 'PREVIEW'])
@pytest.mark.asyncio
async def test_model_cannot_request_mutating_tools_without_autopilot_context(commerce, monkeypatch, mode):
    from app.agent import rag
    sessions, owners, _, _ = commerce
    monkeypatch.setattr(automation, 'AsyncSessionLocal', sessions)
    monkeypatch.setattr(rag, 'AsyncSessionLocal', sessions)
    monkeypatch.setattr(rag, 'retrieve_relevant_products', AsyncMock(return_value=[]))
    monkeypatch.setattr(rag, 'load_image_part', AsyncMock(return_value=None))
    async with sessions.begin() as session:
        owner = (await session.execute(select(Seller).where(Seller.id == owners[0]))).scalar_one()
        owner.ai_trust_mode = mode if mode != 'PREVIEW' else 'AUTOPILOT'
    ticket = await context(commerce)
    generation = AsyncMock(return_value=SimpleNamespace(function_calls=[SimpleNamespace(name='create_order', args=checkout().model_dump(mode='json'))]))
    monkeypatch.setattr(rag.client.aio.models, 'generate_content', generation)
    create = AsyncMock()
    monkeypatch.setattr(rag, 'create_order', create)
    with pytest.raises(AutomationBlocked):
        await rag.run_agent(ticket.buyer_id, ticket.shop_id, 'buy', [], action_id='EVENT',
                            policy_ticket=None if mode == 'PREVIEW' else ticket)
    if mode == 'PREVIEW':
        generation.assert_not_awaited()  # Direct untrusted calls cannot spend model tokens.
    else:
        assert generation.call_args.kwargs['config'].tools is None
    create.assert_not_awaited()
    assert await inventory(commerce) == (2, 2, 0)
