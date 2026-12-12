"""Real API/row-lock regressions for defects found by the simulated pilot."""

import asyncio
import uuid

import pytest
from sqlalchemy import select
from app.models import Product, Seller
from app.api.v1 import products
import test_channels_postgres as fixtures
from test_channels_postgres import headers

channel_client = fixtures.channel_client
payment_database = fixtures.payment_database


@pytest.mark.asyncio
async def test_catalog_update_rechecks_revocation_after_authentication_under_lock(
    channel_client, monkeypatch
):
    client, sessions, owners, shops = channel_client
    identity = uuid.uuid4()
    async with sessions.begin() as session:
        session.add(
            Product(
                id=identity,
                seller_id=owners[0],
                name="Synthetic locked item",
                sku="B9-LOCK",
                price=10,
                stock=5,
                variants=[{"size": "M", "stock": 5}],
            )
        )
    entered = asyncio.Event()
    real_lock = products.lock_operating_shop

    async def observe(*args, **kwargs):
        entered.set()
        return await real_lock(*args, **kwargs)

    monkeypatch.setattr(products, "lock_operating_shop", observe)
    async with sessions() as blocker:
        owner = (
            await blocker.execute(
                select(Seller).where(Seller.id == owners[0]).with_for_update()
            )
        ).scalar_one()
        task = asyncio.create_task(
            client.patch(
                "/api/v1/products/" + str(identity),
                headers=headers(owners[0]),
                json={"stock": 999, "expected_stock": 5},
            )
        )
        async with asyncio.timeout(10):
            await entered.wait()
        owner.token_version = 1
        await blocker.commit()
        response = await asyncio.wait_for(task, 10)
    assert response.status_code == 401
    async with sessions() as session:
        product = (
            await session.execute(
                select(Product).where(
                    Product.id == identity, Product.seller_id == owners[0]
                )
            )
        ).scalar_one()
        assert product.stock == product.variants[0]["stock"] == 5


@pytest.mark.asyncio
async def test_catalog_variant_edits_require_exact_totals_and_preserve_stock_on_errors(
    channel_client,
):
    client, sessions, owners, _ = channel_client
    identity = uuid.uuid4()
    async with sessions.begin() as session:
        session.add(
            Product(
                id=identity,
                seller_id=owners[0],
                name="Synthetic multiple variants",
                sku="B9-VARIANTS",
                price=10,
                stock=5,
                variants=[{"size": "M", "stock": 2}, {"size": "L", "stock": 3}],
            )
        )
    path = "/api/v1/products/" + str(identity)
    auth = headers(owners[0])
    nonfinite = await client.patch(
        path,
        headers={**auth, "Content-Type": "application/json"},
        content=b'{"price": NaN,"provider_token":"SUBMITTED-SECRET-MUST-NOT-ECHO"}',
    )
    assert nonfinite.status_code == 422 and "SUBMITTED-SECRET" not in nonfinite.text
    assert (
        await client.patch(
            path,
            headers={**auth, "Content-Type": "application/json"},
            content=b'{"price": Infinity}',
        )
    ).status_code == 422
    assert (
        await client.patch(path, headers=auth, json={"stock": 6})
    ).status_code == 409
    assert (
        await client.patch(
            path,
            headers=auth,
            json={
                "stock": 6,
                "variants": [{"size": "M", "stock": 2}, {"size": "L", "stock": 3}],
            },
        )
    ).status_code == 422
    assert (
        await client.patch(
            path, headers=auth, json={"variants": [{"size": "M", "stock": -1}]}
        )
    ).status_code == 422
    async with sessions() as session:
        before = (
            await session.execute(
                select(Product).where(
                    Product.id == identity, Product.seller_id == owners[0]
                )
            )
        ).scalar_one()
        assert before.stock == 5 and before.variants == [
            {"size": "M", "stock": 2},
            {"size": "L", "stock": 3},
        ]
    valid = await client.patch(
        path,
        headers=auth,
        json={
            "stock": 6,
            "expected_stock": 5,
            "variants": [{"size": "M", "stock": 2}, {"size": "L", "stock": 4}],
        },
    )
    assert valid.status_code == 200 and valid.json()["stock"] == 6
    revised = await client.patch(
        path,
        headers=auth,
        json={"price": "10.25", "name": "Reviewed synthetic variants"},
    )
    assert revised.status_code == 200
    catalog = (await client.get("/api/v1/products", headers=auth)).json()
    item = next(row for row in catalog if row["id"] == str(identity))
    assert (
        item["name"] == "Reviewed synthetic variants"
        and item["price"] == 10.25
        and item["stock"] == 6
    )
    assert (
        await client.patch(path, headers=auth, json={"stock": 0, "expected_stock": 5})
    ).status_code == 409
