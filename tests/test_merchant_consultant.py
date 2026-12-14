from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from fastapi import HTTPException
import pytest

from app.api.v1.consultant import chat_consultant, ConsultantChatRequest


@pytest.mark.asyncio
@pytest.mark.parametrize('action', ['get_revenue_and_profit_summary', 'get_drop_off_reasons', 'get_top_selling_skus', 'get_low_stock_predictions'])
async def test_consultant_uses_receipt_report_and_keeps_unknowns(action):
    first = SimpleNamespace(function_calls=[SimpleNamespace(name=action, args={})],
        candidates=[SimpleNamespace(content=SimpleNamespace(role='model', parts=[]))])
    # The SDK validates Content, so use its actual content for the mocked turn.
    from google.genai import types
    first.candidates[0].content = types.Content(role='model', parts=[types.Part.from_text(text='fixture')])
    generate = AsyncMock(side_effect=[first, SimpleNamespace(text='Fixture explanation')])
    report = {'products_forecast': [], 'pnl_summary': {'gross_revenue_usd': 12, 'total_cogs_usd': None, 'gross_profit_usd': None},
        'drop_off_metrics': {'cart_abandoned': None, 'payment_pending': 3, 'bargain_exit': None}, 'notice': 'Owner attestations only'}
    with patch('app.core.tenancy.authorized_shop', AsyncMock(return_value=SimpleNamespace(name='Fixture shop'))) as authorize, \
        patch('app.services.merchant_reporting.business_intelligence', AsyncMock(return_value=report)) as reporting, \
        patch('app.api.v1.consultant.client.aio.models.generate_content', generate):
        result = await chat_consultant(ConsultantChatRequest(message='Report actual figures'), seller_id='fixture-owner', db=SimpleNamespace())
    authorize.assert_awaited_once()
    reporting.assert_awaited_once()
    assert result['tool_called'] == action
    if action == 'get_revenue_and_profit_summary':
        assert result['data']['gross_profit_usd'] is None
    if action == 'get_drop_off_reasons':
        assert result['data']['bargain_exit'] is None and 'top_barrier' not in result['data']


@pytest.mark.asyncio
async def test_consultant_failure_never_returns_success_analysis():
    with patch('app.core.tenancy.authorized_shop', AsyncMock(return_value=SimpleNamespace(name='Fixture shop'))), \
        patch('app.api.v1.consultant.client.aio.models.generate_content', AsyncMock(side_effect=RuntimeError('fixture unavailable'))):
        with pytest.raises(HTTPException) as failure:
            await chat_consultant(ConsultantChatRequest(message='Report'), seller_id='fixture-owner', db=SimpleNamespace())
    assert failure.value.status_code == 503


@pytest.mark.asyncio
async def test_consultant_forwards_bounded_history_turns():
    generate = AsyncMock(return_value=SimpleNamespace(function_calls=None, text='Follow-up guidance'))
    history = [{'role': 'user', 'content': f'Turn {i}'} for i in range(10)]
    with patch('app.core.tenancy.authorized_shop', AsyncMock(return_value=SimpleNamespace(name='Fixture shop'))), \
        patch('app.api.v1.consultant.client.aio.models.generate_content', generate):
        result = await chat_consultant(
            ConsultantChatRequest(message='What should I restock next?', history=history),
            seller_id='fixture-owner',
            db=SimpleNamespace(),
        )
    assert result['reply'] == 'Follow-up guidance'
    sent_contents = generate.await_args.kwargs['contents']
    # At most 6 prior turns + current user turn = 7
    assert len(sent_contents) == 7
    assert sent_contents[0].parts[0].text == 'Turn 4'
    assert sent_contents[-1].parts[0].text == 'What should I restock next?'
