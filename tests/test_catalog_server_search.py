"""Focused tests for server-side catalog search, pagination, and X-Total-Count."""

from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
import uuid

from fastapi import Response
from fastapi.testclient import TestClient
import pytest
from sqlalchemy.dialects import postgresql

from app.api.v1.products import _escape_like, get_products
from app.main import app


def _make_product(seller_id: uuid.UUID, name: str, sku: str, name_kh: str | None = None, category: str | None = None):
    return SimpleNamespace(
        id=uuid.uuid4(),
        seller_id=seller_id,
        name=name,
        name_kh=name_kh,
        sku=sku,
        price=Decimal("12.00"),
        stock=5,
        variants=[],
        category=category,
        description="Catalog item",
        image_url=None,
        min_negotiation_price=Decimal("10.00"),
        allow_free_delivery_negotiation=True,
        negotiation_step_usd=Decimal("0.50"),
        cost_price_usd=Decimal("0.00"),
        reorder_threshold=10,
    )


def test_escape_like_escapes_wildcards_and_backslash():
    assert _escape_like(r"100%_cotton\tee") == r"100\%\_cotton\\tee"
    assert _escape_like("អាវកប្បាស") == "អាវកប្បាស"


@pytest.mark.asyncio
async def test_get_products_paginated_search_sets_total_header_and_scopes_tenant():
    seller_id = uuid.uuid4()
    item = _make_product(seller_id, "Everyday cotton shirt", "V2-COTTON-1", name_kh="អាវកប្បាស", category="Apparel")

    executed_statements = []

    async def fake_execute(stmt):
        executed_statements.append(stmt)
        result = MagicMock()
        if len(executed_statements) == 1:
            scalars = MagicMock()
            scalars.all.return_value = [item]
            result.scalars.return_value = scalars
        else:
            result.scalar_one.return_value = 600
        return result

    db = SimpleNamespace(execute=AsyncMock(side_effect=fake_execute))
    response = Response()

    rows = await get_products(
        response=response,
        seller_id=str(seller_id),
        db=db,
        limit=24,
        offset=24,
        q="  V2-SCALE%100  ",
    )

    assert len(rows) == 1
    assert rows[0]["sku"] == "V2-COTTON-1"
    assert response.headers["X-Total-Count"] == "600"
    assert len(executed_statements) == 2

    # Both the page query and the count query must enforce seller_id and escaped ILIKE predicates.
    pg_dialect = postgresql.dialect()
    for stmt in executed_statements:
        compiled = stmt.compile(dialect=pg_dialect)
        sql = str(compiled)
        assert "products.seller_id =" in sql
        assert "products.name ILIKE" in sql
        assert "products.name_kh ILIKE" in sql
        assert "products.sku ILIKE" in sql
        assert "products.category ILIKE" in sql
        assert "ESCAPE '\\\\'" in sql
        assert any(v == r"%V2-SCALE\%100%" for v in compiled.params.values())


@pytest.mark.asyncio
async def test_get_products_unpaginated_avoids_extra_count_query():
    seller_id = uuid.uuid4()
    items = [
        _make_product(seller_id, "Item A", "SKU-A"),
        _make_product(seller_id, "Item B", "SKU-B"),
    ]

    result = MagicMock()
    scalars = MagicMock()
    scalars.all.return_value = items
    result.scalars.return_value = scalars
    db = SimpleNamespace(execute=AsyncMock(return_value=result))
    response = Response()

    rows = await get_products(
        response=response,
        seller_id=str(seller_id),
        db=db,
        limit=None,
        offset=0,
        q=None,
    )

    assert len(rows) == 2
    assert response.headers["X-Total-Count"] == "2"
    assert db.execute.await_count == 1


def test_cors_exposes_total_count_header_and_query_bounds():
    cors_middlewares = [m for m in app.user_middleware if m.cls.__name__ == "CORSMiddleware"]
    assert cors_middlewares
    assert "X-Total-Count" in (cors_middlewares[0].kwargs.get("expose_headers") or [])

    from app.core.auth import get_current_shop_owner
    from app.core.db import get_db

    app.dependency_overrides[get_current_shop_owner] = lambda: str(uuid.uuid4())
    app.dependency_overrides[get_db] = lambda: SimpleNamespace(execute=AsyncMock())
    try:
        client = TestClient(app)
        assert client.get("/api/v1/products?limit=501").status_code == 422
        assert client.get(f"/api/v1/products?q={'a' * 201}").status_code == 422
    finally:
        app.dependency_overrides.clear()
