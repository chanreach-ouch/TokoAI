"""Real query construction and async fallback; no live embedding request."""

import uuid
from unittest.mock import AsyncMock, MagicMock, patch
import pytest
from app.models import Product, Shop


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "query,expected", [("Castor Pro", 1), ("KZ-CASTOR-PRO", 1), ("helicopter", 0)]
)
async def test_retrieve_relevant_products(query, expected):
    from app.agent.rag import retrieve_relevant_products

    owner, identity = uuid.uuid4(), uuid.uuid4()
    shop = Shop(id=identity, owner_id=owner, name="Fixture", is_active=True)
    product = Product(
        id=uuid.uuid4(),
        seller_id=owner,
        sku="KZ-CASTOR-PRO",
        name="Castor Pro",
        name_kh="Fixture",
        price=10,
        stock=1,
        variants=[],
    )
    shop_result = MagicMock()
    shop_result.scalar_one_or_none.return_value = shop
    product_result = MagicMock()
    product_result.scalars.return_value.all.return_value = [product]
    session = AsyncMock()
    session.execute.side_effect = [shop_result, product_result]
    embedding = AsyncMock(side_effect=RuntimeError("offline fixture"))
    with patch("app.agent.rag.client.aio.models.embed_content", embedding):
        products = await retrieve_relevant_products(query, session, identity)
    assert len(products) == expected
    if expected:
        assert products[0].sku == "KZ-CASTOR-PRO"
    if query == "KZ-CASTOR-PRO":
        embedding.assert_not_awaited()
    assert owner in session.execute.call_args_list[1].args[0].compile().params.values()
