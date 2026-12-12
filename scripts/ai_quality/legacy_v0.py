"""Evaluation-only frozen Batch 7 retrieval baseline; never a production path.
The client is injected by the offline harness, which forbids live generation.
"""

import logging
from sqlalchemy import select
from google.genai import types
from app.models import Shop, Product

client = None
BASELINE_RAG_SHA256 = "dc4b16018955c85d38587422cabaa0ecba7ef6e5f6e2b1de4f8f1533445c44fc"


async def retrieve_relevant_products(query: str, session, shop_id, top_k=4):
    """
    Hybrid semantic & catalog retrieval bounded strictly by shop owner's seller_id.
    Uses text-embedding-004 with resilient catalog fallback.
    """
    try:
        shop_stmt = select(Shop).where(Shop.id == shop_id)
        shop_res = await session.execute(shop_stmt)
        shop = shop_res.scalar_one_or_none()

        if not shop:
            return []

        products = []
        try:
            response = await client.aio.models.embed_content(
                model="gemini-embedding-001",
                contents=query,
                config=types.EmbedContentConfig(output_dimensionality=768),
            )
            query_embedding = response.embeddings[0].values

            stmt = (
                select(Product)
                .where(Product.seller_id == shop.owner_id)
                .order_by(Product.embedding.cosine_distance(query_embedding))
                .limit(top_k)
            )
            result = await session.execute(stmt)
            products = result.scalars().all()
        except Exception as embed_err:
            logging.getLogger(__name__).warning(
                "Embedding retrieval unavailable: %s", type(embed_err).__name__
            )

        if not products:
            fallback_stmt = (
                select(Product)
                .where(Product.seller_id == shop.owner_id, Product.stock > 0)
                .order_by(Product.created_at.desc())
                .limit(top_k)
            )
            fallback_res = await session.execute(fallback_stmt)
            products = fallback_res.scalars().all()

        return products
    except Exception as e:
        logging.getLogger(__name__).warning(
            "Product retrieval failed: %s", type(e).__name__
        )
        return []
