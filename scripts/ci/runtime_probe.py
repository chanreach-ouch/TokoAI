"""Executed inside a NEW backend container only; output contains aggregates only."""
import asyncio
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import sys
import uuid

import httpx
from sqlalchemy import select, func

from app.config import settings
from app.core.db import AsyncSessionLocal, engine
from app.core.redis import redis_pool
from app.models import Seller, Shop, Product, Customer, Conversation, Order, PaymentTransaction, InboundEvent, InboundTurn, OutboundMessage


async def main():
    if settings.APP_ENV != "test" or os.environ.get("TOKOAI_SYNTHETIC_ONLY") != "1":
        raise RuntimeError("Runtime probe is synthetic-only")
    from sqlalchemy.engine import make_url
    url = make_url(settings.DATABASE_URL)
    if url.host != "postgres" or url.database != "tokoai_payment_test":
        raise RuntimeError("Unexpected fixture database")
    metadata = Path(settings.UPLOAD_ROOT) / ".runtime-fixture.json"
    phase = sys.argv[1]
    async with httpx.AsyncClient(base_url="http://backend:8000", timeout=20, follow_redirects=True) as api:
        ready = await api.get("/health/ready")
        assert ready.status_code == 200 and all(ready.json()["checks"].values())
        async with httpx.AsyncClient(timeout=20) as frontend:
            response = await frontend.get("http://frontend:3000/login")
            assert response.status_code == 200 and 'TokoAI' in response.text
        if phase == "recover":
            state = json.loads(metadata.read_text())
            async with AsyncSessionLocal() as db:
                for shop in state["shops"]:
                    assert (await db.execute(select(Shop.id).where(Shop.id == uuid.UUID(shop)))).scalar_one()
                product = (await db.execute(select(Product).where(Product.id == uuid.UUID(state["product"]), Product.seller_id == uuid.UUID(state["owners"][0])))).scalar_one()
                assert product.stock == product.variants[0]["stock"] == 2
                assert (await db.execute(select(func.count(PaymentTransaction.id)).where(PaymentTransaction.shop_id == uuid.UUID(state["shops"][0]), PaymentTransaction.status == "MANUALLY_CONFIRMED"))).scalar_one() == 1
            assert await redis_pool.get("infra:runtime-persistence") == "synthetic-only"
            assert await redis_pool.get("infra:runtime-transaction") == "synthetic-only"
            assert await redis_pool.zscore("infra:runtime-transaction-queue", "synthetic-only") == 1
            return {"phase": "recovery", "database_receipt_and_stock_preserved": True, "redis_aof_persistence": True, "redis_transaction_replay": True, "private_media_persistence": True, "all_application_readiness": True}

        if not metadata.exists():
            from app.core.auth import get_password_hash
            from app.services.orders import Checkout, create_order
            identities, shops, conversations = [], [], []
            passwords = ["Fixture@" + secrets.token_hex(16) + "7" for _ in range(2)]
            emails = [uuid.uuid4().hex + "@example.invalid" for _ in range(2)]
            buyer = "test-" + uuid.uuid4().hex
            async with AsyncSessionLocal.begin() as db:
                existing = (await db.execute(select(Seller).order_by(Seller.email))).scalars().all()
                if existing:
                    # Resume only an interrupted synthetic fixture in this exclusive new DB.
                    assert len(existing) == 2 and all(o.email.endswith("@example.invalid") for o in existing)
                    assert (await db.execute(select(func.count(Order.id)))).scalar_one() == 0
                    for index, owner in enumerate(existing):
                        owner.hashed_password = get_password_hash(passwords[index])
                        owner.ai_enabled = True
                        owner.ai_trust_mode = "AUTOPILOT"
                        shop = (await db.execute(select(Shop).where(Shop.owner_id == owner.id))).scalar_one()
                        conv = (await db.execute(select(Conversation).where(Conversation.shop_id == shop.id))).scalar_one()
                        buyer = conv.customer_platform_id
                        db.add(Customer(shop_id=shop.id, platform_source="tiktok", platform_id=buyer))
                        identities.append(str(owner.id))
                        shops.append(str(shop.id))
                        conversations.append(str(conv.id))
                        emails[index] = owner.email
                    product_id = str((await db.execute(select(Product.id).where(Product.seller_id == existing[0].id))).scalar_one())
                for index in range(0 if existing else 2):
                    owner = Seller(email=emails[index], hashed_password=get_password_hash(passwords[index]), role="OWNER", ai_enabled=True, ai_trust_mode="AUTOPILOT")
                    db.add(owner)
                    await db.flush()
                    shop = Shop(owner_id=owner.id, name="Synthetic runtime", tiktok_page_id="test-" + uuid.uuid4().hex, bakong_merchant_id="test-no-bank-" + str(index))
                    db.add(shop)
                    await db.flush()
                    conv = Conversation(shop_id=shop.id, seller_id=owner.id, channel="tiktok", customer_platform_id=buyer)
                    db.add(conv)
                    db.add(Customer(shop_id=shop.id, platform_source="tiktok", platform_id=buyer))
                    await db.flush()
                    identities.append(str(owner.id))
                    shops.append(str(shop.id))
                    conversations.append(str(conv.id))
                if not existing:
                    product = Product(seller_id=uuid.UUID(identities[0]), sku="RUNTIME-TEE", name="Synthetic product", price=10, stock=3, variants=[{"size": "M", "color": "Black", "stock": 3}])
                    db.add(product)
                    await db.flush()
                    product_id = str(product.id)
            checkout = dict(sku="RUNTIME-TEE", quantity=1, size="M", color="Black", customer_phone="012345678", delivery_address="Synthetic fixture address", delivery_city="Phnom Penh")
            orders = []
            for method in ("COD", "KHQR"):
                async with AsyncSessionLocal() as db:
                    order = await create_order(db, shop_id=uuid.UUID(shops[0]), buyer_platform_id=buyer, action_key="runtime:" + method, request=Checkout(**checkout, payment_method=method))
                    orders.append({"id": order.id, "buyer_id": order.user_id, "amount": str(order.total_amount_usd)})
                async with AsyncSessionLocal() as db:
                    repeated = await create_order(db, shop_id=uuid.UUID(shops[0]), buyer_platform_id=buyer, action_key="runtime:" + method, request=Checkout(**checkout, payment_method=method))
                    assert repeated.id == order.id
            # No inbound jobs exist while checkout policy is enabled. Pause before enqueue.
            async with AsyncSessionLocal.begin() as db:
                for owner_id in identities:
                    owner = (await db.execute(select(Seller).where(Seller.id == uuid.UUID(owner_id)).with_for_update())).scalar_one()
                    owner.ai_enabled = False
                    owner.automation_version += 1
            state = {"owners": identities, "shops": shops, "conversations": conversations, "product": product_id, "emails": emails, "passwords": passwords, "orders": orders, "buyer": buyer, "command": str(uuid.uuid4()), "bank_reference": "SYNTHETIC-" + uuid.uuid4().hex}
            metadata.write_text(json.dumps(state))
            metadata.chmod(0o600)
        else:
            state = json.loads(metadata.read_text())
        origin = {"Origin": settings.FRONTEND_URL}
        tokens = []
        for index in range(2):
            response = await api.post("/api/v1/auth/login", json={"email": state["emails"][index], "password": state["passwords"][index]})
            assert response.status_code == 200
            tokens.append(response.json()["access_token"])
        own = {"Authorization": "Bearer " + tokens[0]}
        foreign = {"Authorization": "Bearer " + tokens[1]}
        assert (await api.get("/api/v1/orders/", headers=foreign)).json()["total"] == 0
        assert (await api.get(f"/api/v1/seller/shops/{state['shops'][0]}/persona", headers=foreign)).status_code == 404
        assert (await api.get("/api/v1/orders/")).status_code == 401
        order = state["orders"][1]
        assert (await api.patch(f"/api/v1/orders/{order['id']}", headers=own, json={"status": "PAID"})).status_code == 422
        receipt = {"buyer_id": order["buyer_id"], "merchant_id": "test-no-bank-0", "amount": order["amount"], "currency": "USD", "bank_name": "Synthetic only", "transaction_reference": state["bank_reference"], "funds_received": True}
        payment_path = f"/api/v1/seller/shops/{state['shops'][0]}/orders/{order['id']}/confirm-payment"
        assert (await api.post(payment_path, headers=foreign, json=receipt)).status_code in {403, 404}
        assert (await api.post(payment_path, headers=own, json={**receipt, "funds_received": False})).status_code == 422
        for _ in range(2):
            result = await api.post(payment_path, headers=own, json=receipt)
            assert result.status_code == 200 and result.json()["payment_status"] == "MANUALLY_CONFIRMED"
        assert (await api.patch(f"/api/v1/orders/{order['id']}", headers=own, json={"status": "CANCELLED"})).status_code == 409
        for _ in range(2):
            assert (await api.patch(f"/api/v1/orders/{state['orders'][0]['id']}", headers=own, json={"status": "CANCELLED"})).status_code == 200
        assert (await api.post("/api/v1/webhooks/bakong/", json={})).status_code == 503
        # Real worker receives a signed duplicate synthetic input, with AI already paused.
        async with AsyncSessionLocal() as db:
            page = (await db.execute(select(Shop.tiktok_page_id).where(Shop.id == uuid.UUID(state["shops"][0])))).scalar_one()
        raw = json.dumps({"message_id": "runtime-duplicate", "sender_id": state["buyer"], "recipient_id": page, "text": "synthetic"}).encode()
        signature = hmac.new(settings.TIKTOK_APP_SECRET.encode(), raw, hashlib.sha256).hexdigest()
        first = await api.post("/api/v1/webhooks/tiktok/", content=raw, headers={"x-tiktok-signature": signature})
        second = await api.post("/api/v1/webhooks/tiktok/", content=raw, headers={"x-tiktok-signature": signature})
        assert first.status_code == second.status_code == 200 and second.json()["duplicate"]
        reply_path = f"/api/v1/seller/inbox/{state['conversations'][0]}/reply"
        for _ in range(2):
            response = await api.post(reply_path, headers={**own, "Idempotency-Key": state["command"]}, json={"content": "Synthetic manual reply"})
            assert response.status_code == 202 and not response.json()["delivery_enabled"]
        # Browser cookies use the real API, including CSRF and revocation.
        response = await api.post("/api/v1/auth/browser-login", headers=origin, json={"email": state["emails"][0], "password": state["passwords"][0]})
        assert response.status_code == 200 and "HttpOnly" in response.headers["set-cookie"]
        profile = (await api.get("/api/v1/auth/session")).json()
        assert (await api.post("/api/v1/auth/logout", headers=origin)).status_code == 403
        assert (await api.post("/api/v1/auth/logout", headers={**origin, "x-csrf-token": profile["csrf_token"], "x-session-id": profile["session_id"]})).status_code == 200
        assert (await api.get("/api/v1/auth/me", headers=own)).status_code == 401
        await asyncio.sleep(12)  # Standalone probe only: let the real worker run its bounded sweep.
        async with AsyncSessionLocal() as db:
            shop = uuid.UUID(state["shops"][0])
            product = (await db.execute(select(Product).where(Product.id == uuid.UUID(state["product"]), Product.seller_id == uuid.UUID(state["owners"][0])))).scalar_one()
            assert product.stock == product.variants[0]["stock"] == 2
            assert (await db.execute(select(func.count(PaymentTransaction.id)).where(PaymentTransaction.shop_id == shop))).scalar_one() == 1
            assert (await db.execute(select(func.count(InboundEvent.id)).where(InboundEvent.shop_id == shop))).scalar_one() == 1
            turns = (await db.execute(select(InboundTurn).where(InboundTurn.shop_id == shop))).scalars().all()
            assert all(not turn.generation_started for turn in turns)
            out = (await db.execute(select(OutboundMessage).where(OutboundMessage.shop_id == shop))).scalars().all()
            assert len(out) == 1 and all(row.status != "sent" and row.provider_message_id is None for row in out)
        await redis_pool.set("infra:runtime-persistence", "synthetic-only", ex=3600)
        # PING and individual SET recovery miss ACL/AOF MULTI replay failures.
        # Harmless fixtures only; business completion remains in PostgreSQL.
        async with redis_pool.pipeline(transaction=True) as transaction:
            transaction.set("infra:runtime-transaction", "synthetic-only")
            transaction.zadd("infra:runtime-transaction-queue", {"synthetic-only": 1})
            await transaction.execute()
        return {"phase": "runtime", "readiness_and_next_login": True, "real_login_cookie_csrf_revocation": True, "cross_tenant_denied": True, "order_idempotency_exact_stock": True, "payment_owner_attestation_only": True, "duplicate_inbound_single_event": True, "manual_reply_single_outbox_no_delivery": True, "ai_generation_not_started": True}


async def run():
    try:
        print(json.dumps(await main()))
    finally:
        await redis_pool.aclose()
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(run())
