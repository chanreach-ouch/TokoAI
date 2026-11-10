import asyncio
import uuid
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from fastapi import HTTPException
import httpx
import pytest
from sqlalchemy import func, select

import test_orders_postgres as order_fixtures
import test_payments_postgres as payment_fixtures
import test_tenant_identity_postgres as tenant_fixtures
from test_orders import checkout
from test_tenant_identity_postgres import headers
from app.models import (
    CODCollection,
    Conversation,
    Customer,
    FulfillmentAction,
    Order,
    PaymentTransaction,
    Product,
    Seller,
    Shipment,
    Shop,
)
from app.services.fulfillment import FulfillmentCommand, execute, settled_orders_clause
from app.services.orders import change_order_status, create_order, OrderError
from app.services.payments import (
    confirm_manual_payment,
    ManualPaymentConfirmation,
)
from app.integrations.logistics import CarrierResult

payment_database = payment_fixtures.payment_database
commerce = order_fixtures.commerce
tenant_client = tenant_fixtures.tenant_client


@pytest.fixture
async def fulfillment_world(commerce):
    sessions, owners, shops, _ = commerce
    async with sessions.begin() as session:
        owner = (
            await session.execute(select(Seller).where(Seller.id == owners[1]))
        ).scalar_one()
        owner.ai_trust_mode = "AUTOPILOT"
        buyer = (
            await session.execute(
                select(Customer).where(Customer.shop_id == shops[1][0])
            )
        ).scalar_one()
        session.add(
            Conversation(
                shop_id=shops[1][0],
                seller_id=owners[1],
                channel="tiktok",
                customer_platform_id=buyer.platform_id,
            )
        )
        session.add(
            Product(
                seller_id=owners[1],
                sku="TEE-A",
                name="Other tee",
                price=10,
                stock=2,
                variants=[{"size": "M", "color": "Black", "stock": 2}],
            )
        )
    return commerce


async def new_order(world, index=0, method="COD"):
    sessions, owners, shops, _ = world
    async with sessions() as session:
        buyer = (
            (
                await session.execute(
                    select(Customer).where(
                        Customer.shop_id == shops[index][0],
                        Customer.platform_source == "tiktok",
                    )
                )
            )
            .scalar_one()
            .platform_id
        )
        await session.rollback()
        order = await create_order(
            session,
            shop_id=shops[index][0],
            buyer_platform_id=buyer,
            action_key="event:" + uuid.uuid4().hex,
            request=checkout(payment_method=method),
        )
    if method == "COD":
        async with sessions() as session:
            await change_order_status(
                session, actor_id=owners[index], order_id=order.id, status="CONFIRMED"
            )
    return order


async def act(
    world,
    order,
    action="prepare",
    *,
    index=0,
    key=None,
    actor=None,
    adapter=None,
    **fields,
):
    async with world[0]() as session:
        return await execute(
            session,
            actor_id=actor or world[1][index],
            order_id=order.id,
            command_id=key or uuid.uuid4(),
            command=FulfillmentCommand(
                action=action, note="Checked actual merchant records", **fields
            ),
            adapter=adapter,
        )


async def delivered(world, index=0):
    order = await new_order(world, index)
    await act(world, order, index=index)
    await act(world, order, "dispatch", index=index, handover_confirmed=True)
    await act(world, order, "deliver", index=index, delivery_confirmed=True)
    return order


@pytest.mark.asyncio
async def test_cod_dispatch_delivery_and_collection_are_independent_and_idempotent(
    fulfillment_world,
):
    world = fulfillment_world
    sessions, owners, shops, _ = world
    order = await new_order(world)
    key = uuid.uuid4()
    first = await act(world, order, key=key)
    assert (
        first["shipment_status"] == "PREPARED"
        and first["payment_status"] == "UNCOLLECTED"
    )
    assert (await act(world, order, key=key))["idempotent"]
    for action, changes in [
        ("prepare", {}),
        ("dispatch", {}),
        ("deliver", {"delivery_confirmed": True}),
        (
            "collect_cod",
            {
                "funds_received": True,
                "amount": "11.50",
                "collection_reference": "early",
            },
        ),
    ]:
        with pytest.raises(HTTPException):
            await act(world, order, action, **changes)
    dispatch = await act(world, order, "dispatch", handover_confirmed=True)
    assert (
        dispatch["shipment_status"] == "DISPATCHED"
        and dispatch["cod_status"] == "UNCOLLECTED"
    )
    assert (await act(world, order, "deliver", delivery_confirmed=True))[
        "payment_status"
    ] == "UNCOLLECTED"
    async with sessions() as session:
        current = (
            await session.execute(
                select(Order).where(Order.shop_id == shops[0][0], Order.id == order.id)
            )
        ).scalar_one()
        assert current.status == "SHIPPED" and current.order_state == "CONFIRMED"
        assert (
            await session.execute(
                select(Customer.lifetime_value_usd).where(
                    Customer.shop_id == shops[0][0]
                )
            )
        ).scalar_one() == 0
        assert (
            not (
                await session.execute(
                    select(Order.id).where(settled_orders_clause(shops[0][0]))
                )
            )
            .scalars()
            .all()
        )
    key, reference = uuid.uuid4(), uuid.uuid4().hex
    fields = dict(funds_received=True, amount="11.50", collection_reference=reference)
    result = await act(world, order, "collect_cod", key=key, **fields)
    assert result["payment_status"] == "OWNER_ATTESTED_COD"
    assert (await act(world, order, "collect_cod", key=key, **fields))["idempotent"]
    await act(
        world, order, "collect_cod", **fields
    )  # New command, same evidence: no duplicate credit.
    with pytest.raises(HTTPException):
        await act(
            world,
            order,
            "collect_cod",
            **{**fields, "collection_reference": "different"},
        )
    async with sessions() as session:
        assert (
            await session.execute(
                select(func.count(CODCollection.id)).where(
                    CODCollection.shop_id == shops[0][0]
                )
            )
        ).scalar_one() == 1
        assert (
            await session.execute(
                select(Customer.lifetime_value_usd).where(
                    Customer.shop_id == shops[0][0]
                )
            )
        ).scalar_one() == 11.5
        assert (
            await session.execute(
                select(func.count(PaymentTransaction.id)).where(
                    PaymentTransaction.shop_id == shops[0][0]
                )
            )
        ).scalar_one() == 0
        assert (
            await session.execute(
                select(Product.stock).where(Product.seller_id == owners[0])
            )
        ).scalar_one() == 1
        assert (
            await session.execute(
                select(Order.id).where(settled_orders_clause(shops[0][0]))
            )
        ).scalars().all() == [order.id]


@pytest.mark.asyncio
async def test_disabled_booking_persists_failure_without_network_or_fake_tracking(
    fulfillment_world,
):
    world = fulfillment_world
    order = await new_order(world)
    key = uuid.uuid4()
    with patch.object(
        httpx.AsyncClient,
        "post",
        AsyncMock(side_effect=AssertionError("No carrier network allowed")),
    ) as post:
        result = await act(world, order, "request_carrier", key=key, carrier="J&T")
        replay = await act(world, order, "request_carrier", key=key, carrier="J&T")
        post.assert_not_awaited()
    assert (
        result["shipment_status"] == "FAILED"
        and result["error_code"] == "carrier_disabled"
        and replay["idempotent"]
    )
    async with world[0]() as session:
        shipment = (
            await session.execute(
                select(Shipment).where(
                    Shipment.shop_id == world[2][0][0], Shipment.order_id == order.id
                )
            )
        ).scalar_one()
        assert shipment.tracking_number is None and shipment.dispatched_at is None
        assert (
            await session.execute(
                select(func.count(FulfillmentAction.id)).where(
                    FulfillmentAction.shop_id == shipment.shop_id
                )
            )
        ).scalar_one() == 1
    assert (
        await act(world, order, carrier="J&T", tracking_number="ACTUAL-RECEIPT-123")
    )["shipment_status"] == "PREPARED"


@pytest.mark.parametrize(
    "outcome",
    [
        CarrierResult("rejected", "unavailable"),
        CarrierResult("accepted", "unverified"),
        TimeoutError(),
    ],
)
@pytest.mark.asyncio
async def test_carrier_failure_retries_never_turn_ambiguity_into_dispatch(
    fulfillment_world, outcome
):
    world = fulfillment_world
    order = await new_order(world)
    send = (
        AsyncMock(side_effect=outcome)
        if isinstance(outcome, Exception)
        else AsyncMock(return_value=outcome)
    )
    adapter = SimpleNamespace(book=send)
    result = await act(world, order, "request_carrier", carrier="VET", adapter=adapter)
    if result["shipment_status"] == "REVIEW_REQUIRED":
        with pytest.raises(HTTPException):
            await act(world, order)
        with pytest.raises(OrderError):
            async with world[0]() as session:
                await change_order_status(
                    session, actor_id=world[1][0], order_id=order.id, status="CANCELLED"
                )
    else:
        assert result["shipment_status"] == "FAILED"
        assert (await act(world, order))["shipment_status"] == "PREPARED"
    assert send.await_count == 1


@pytest.mark.asyncio
async def test_concurrent_dispatch_and_cancel_serialize_without_unsafe_restock(
    fulfillment_world,
):
    world = fulfillment_world
    order = await new_order(world)
    await act(world, order)

    async def cancel():
        async with world[0]() as session:
            return await change_order_status(
                session, actor_id=world[1][0], order_id=order.id, status="CANCELLED"
            )

    results = await asyncio.gather(
        act(world, order, "dispatch", handover_confirmed=True),
        cancel(),
        return_exceptions=True,
    )
    assert sum(isinstance(r, (HTTPException, OrderError)) for r in results) == 1
    async with world[0]() as session:
        current = (
            await session.execute(
                select(Order).where(
                    Order.shop_id == world[2][0][0], Order.id == order.id
                )
            )
        ).scalar_one()
        stock = (
            await session.execute(
                select(Product.stock).where(Product.seller_id == world[1][0])
            )
        ).scalar_one()
        assert (current.status, stock, current.stock_released) in [
            ("CANCELLED", 2, True),
            ("SHIPPED", 1, False),
        ]
        parcel = (
            await session.execute(
                select(Shipment).where(
                    Shipment.shop_id == current.shop_id, Shipment.order_id == order.id
                )
            )
        ).scalar_one()
        assert parcel.status == (
            "CANCELLED" if current.stock_released else "DISPATCHED"
        )


@pytest.mark.asyncio
async def test_concurrent_prepare_and_cancel_and_repeated_cancel_restore_exactly_once(
    fulfillment_world,
):
    world = fulfillment_world
    order = await new_order(world)

    async def cancel():
        async with world[0]() as session:
            return await change_order_status(
                session, actor_id=world[1][0], order_id=order.id, status="CANCELLED"
            )

    results = await asyncio.gather(act(world, order), cancel(), return_exceptions=True)
    assert all(
        not isinstance(r, Exception) or isinstance(r, HTTPException) for r in results
    )
    await cancel()
    async with world[0]() as session:
        assert (
            await session.execute(
                select(Product.stock).where(Product.seller_id == world[1][0])
            )
        ).scalar_one() == 2


@pytest.mark.asyncio
async def test_concurrent_duplicate_collection_credits_once_and_changed_commands_conflict(
    fulfillment_world,
):
    world = fulfillment_world
    order = await delivered(world)
    key, reference = uuid.uuid4(), uuid.uuid4().hex
    fields = dict(funds_received=True, amount="11.50", collection_reference=reference)
    results = await asyncio.gather(
        *(act(world, order, "collect_cod", key=key, **fields) for _ in range(2))
    )
    assert sorted(r["idempotent"] for r in results) == [False, True]
    with pytest.raises(HTTPException):
        await act(world, order, "collect_cod", key=key, **{**fields, "amount": "10"})
    async with world[0]() as session:
        assert (
            await session.execute(
                select(Customer.lifetime_value_usd).where(
                    Customer.shop_id == world[2][0][0]
                )
            )
        ).scalar_one() == 11.5


@pytest.mark.asyncio
async def test_collection_reference_cannot_be_reused_by_an_independent_shop(
    fulfillment_world,
):
    world = fulfillment_world
    first, second = await delivered(world), await delivered(world, 1)
    reference = uuid.uuid4().hex
    results = await asyncio.gather(
        *(
            act(
                world,
                order,
                "collect_cod",
                index=index,
                funds_received=True,
                amount="11.50",
                collection_reference=reference,
            )
            for index, order in enumerate([first, second])
        ),
        return_exceptions=True,
    )
    assert (
        sum(isinstance(r, HTTPException) and r.status_code == 409 for r in results) == 1
    )
    async with world[0]() as session:
        values = []
        for shop in world[2]:
            values.append(
                (
                    await session.execute(
                        select(Customer.lifetime_value_usd).where(
                            Customer.shop_id == shop[0]
                        )
                    )
                ).scalar_one()
            )
        assert sorted(values) == [0, 11.5]


@pytest.mark.asyncio
async def test_failed_manual_handover_never_implies_delivery_or_restoration(
    fulfillment_world,
):
    world = fulfillment_world
    order = await new_order(world)
    await act(world, order)
    await act(world, order, "dispatch", handover_confirmed=True)
    assert (await act(world, order, "fail"))["shipment_status"] == "REVIEW_REQUIRED"
    with pytest.raises(OrderError):
        async with world[0]() as session:
            await change_order_status(
                session, actor_id=world[1][0], order_id=order.id, status="CANCELLED"
            )
    with pytest.raises(HTTPException):
        await act(
            world,
            order,
            "collect_cod",
            funds_received=True,
            amount="11.50",
            collection_reference="bad",
        )


@pytest.mark.asyncio
async def test_khqr_requires_attributed_settlement_and_never_collects_cod(
    fulfillment_world,
):
    world = fulfillment_world
    order = await new_order(world, method="KHQR")
    with pytest.raises(HTTPException):
        await act(world, order)
    async with world[0]() as session:
        await confirm_manual_payment(
            session,
            actor_id=world[1][0],
            shop_id=world[2][0][0],
            order_id=order.id,
            confirmation=ManualPaymentConfirmation(
                buyer_id=order.user_id,
                merchant_id=world[2][0][3],
                amount="11.50",
                currency="USD",
                bank_name="Test bank",
                transaction_reference=uuid.uuid4().hex,
                funds_received=True,
            ),
        )
    assert (await act(world, order))["payment_status"] == "OWNER_ATTESTED_KHQR"
    await act(world, order, "dispatch", handover_confirmed=True)
    await act(world, order, "deliver", delivery_confirmed=True)
    with pytest.raises(HTTPException):
        await act(
            world,
            order,
            "collect_cod",
            funds_received=True,
            amount="11.50",
            collection_reference="not-cod",
        )


@pytest.mark.asyncio
async def test_wrong_shop_suspension_and_current_staff_roles_are_enforced(
    fulfillment_world,
):
    world = fulfillment_world
    order = await new_order(world)
    with pytest.raises(HTTPException) as error:
        await act(world, order, index=1)
    assert error.value.status_code == 404
    staff_id = uuid.uuid4()
    async with world[0].begin() as session:
        session.add(
            Seller(
                id=staff_id,
                email=uuid.uuid4().hex + "@example.invalid",
                hashed_password="unused",
                role="AGENT",
                shop_id=world[2][0][0],
            )
        )
        owner = (
            await session.execute(select(Seller).where(Seller.id == world[1][0]))
        ).scalar_one()
        owner.ai_enabled = False  # Paused AI must not prevent authorized human work.
    await act(world, order, actor=staff_id)
    await act(world, order, "dispatch", actor=staff_id, handover_confirmed=True)
    await act(world, order, "deliver", actor=staff_id, delivery_confirmed=True)
    with pytest.raises(HTTPException) as error:
        await act(
            world,
            order,
            "collect_cod",
            actor=staff_id,
            funds_received=True,
            amount="11.50",
            collection_reference="staff",
        )
    assert error.value.status_code == 403
    async with world[0].begin() as session:
        (
            await session.execute(select(Shop).where(Shop.id == world[2][0][0]))
        ).scalar_one().is_active = False
    with pytest.raises(HTTPException) as error:
        await act(
            world,
            order,
            "collect_cod",
            funds_received=True,
            amount="11.50",
            collection_reference="owner",
        )
    assert error.value.status_code == 403


@pytest.mark.asyncio
async def test_legacy_waybill_api_never_returns_fake_success(
    fulfillment_world, tenant_client
):
    world = fulfillment_world
    client = tenant_client[0]
    order = await new_order(world)
    url = f"/api/v1/orders/{order.id}/waybill"
    auth = {**headers(world[1][0]), "Idempotency-Key": str(uuid.uuid4())}
    assert (
        await client.post(url, json={"provider": "anything"}, headers=auth)
    ).status_code == 422
    response = await client.post(url, json={"provider": "J&T"}, headers=auth)
    assert (
        response.status_code == 503
        and response.json()["detail"]["error_code"] == "carrier_disabled"
    )
    replay = await client.post(url, json={"provider": "J&T"}, headers=auth)
    assert replay.json()["detail"]["idempotent"]
    data = (await client.get("/api/v1/orders/", headers=headers(world[1][0]))).json()[
        "data"
    ]
    current = next(o for o in data if o["id"] == order.id)
    assert (
        current["shipment_status"] == "FAILED"
        and current["payment_status"] == "UNCOLLECTED"
    )
    assert (
        current["tracking_number"] is None
        and current["shipment"]["tracking_number"] is None
    )


@pytest.mark.parametrize(
    "changes",
    [{"amount": "1.00"}, {"funds_received": False}, {"collection_reference": None}],
)
@pytest.mark.asyncio
async def test_cod_collection_requires_exact_received_funds_and_reference(
    fulfillment_world, changes
):
    world = fulfillment_world
    order = await delivered(world)
    fields = dict(
        funds_received=True, amount="11.50", collection_reference=uuid.uuid4().hex
    )
    with pytest.raises(HTTPException):
        await act(world, order, "collect_cod", **{**fields, **changes})
    async with world[0]() as session:
        assert (
            await session.execute(
                select(func.count(CODCollection.id)).where(
                    CODCollection.shop_id == world[2][0][0]
                )
            )
        ).scalar_one() == 0


@pytest.mark.asyncio
async def test_analytics_counts_funds_only_after_owner_attested_collection(
    fulfillment_world,
):
    from app.api.v1.analytics import get_analytics

    world = fulfillment_world
    order = await delivered(world)
    async with world[0]() as session:
        before = await get_analytics(seller_id=str(world[1][0]), db=session)
    assert before["total_sales_usd"] == 0 and before["paid_orders"] == 0
    await act(
        world,
        order,
        "collect_cod",
        funds_received=True,
        amount="11.50",
        collection_reference=uuid.uuid4().hex,
    )
    async with world[0]() as session:
        after = await get_analytics(seller_id=str(world[1][0]), db=session)
    assert after["total_sales_usd"] == 11.5 and after["paid_orders"] == 1
