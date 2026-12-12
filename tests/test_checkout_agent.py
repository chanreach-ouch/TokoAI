from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from test_payments import world
from test_orders import checkout


@pytest.mark.parametrize("case", ["valid", "no_event", "invalid_quantity", "model_action_override"])
@pytest.mark.asyncio
async def test_agent_can_only_delegate_valid_checkout_with_server_event_id(world, case):
    from app.agent import rag
    context = MagicMock()
    context.__aenter__ = AsyncMock(return_value=world.db)
    context.__aexit__ = AsyncMock(return_value=False)
    args = checkout().model_dump(mode="json")
    if case == "invalid_quantity": args["quantity"] = -1
    if case == "model_action_override": args["action_key"] = "INVENTED"
    first = SimpleNamespace(
        function_calls=[SimpleNamespace(name="create_order", args=args)],
        candidates=[SimpleNamespace(content=rag.types.Content(role="model",parts=[rag.types.Part.from_text(text="tool call")]))],
    )
    generation = AsyncMock(side_effect=[first, SimpleNamespace(text="Order outcome")])
    service = AsyncMock(return_value=SimpleNamespace(id=3, status="PENDING", total_amount_usd="11.50", delivery_fee_usd="1.50", payment_method="COD", khqr_string=None))
    with patch.object(rag,"AsyncSessionLocal",return_value=context), patch.object(rag,"retrieve_relevant_products",AsyncMock(return_value=[])), patch.object(rag,"load_image_part",AsyncMock(return_value=None)), patch.object(rag,"check_policy",AsyncMock()), patch.object(rag.client.aio.models,"generate_content",generation), patch.object(rag,"create_order",service):
        source = "buy 1 TEE-A size M color Black COD Phnom Penh phone 012345678 Street 1, Toul Kork"
        await rag.run_agent("buyer-a",world.shop.id,source,[],action_id=None if case == "no_event" else "SERVER-EVENT", policy_ticket=SimpleNamespace(shop_id=world.shop.id, buyer_id="buyer-a", channel="tiktok", mode="AUTOPILOT"))
    if case == "valid":
        assert service.await_count == 1
        assert service.call_args.kwargs["action_key"] == "SERVER-EVENT"
        assert service.call_args.kwargs["shop_id"] == world.shop.id
    else:
        service.assert_not_awaited()
        assert generation.await_count == 1  # No model can turn a rejected tool into success.
    assert world.order.status == "PENDING" and not world.db.added
