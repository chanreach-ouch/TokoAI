import pytest
from sqlalchemy import select

import test_payments_postgres as payment_fixtures
import test_tenant_identity_postgres as tenant_fixtures
from test_tenant_identity_postgres import headers
from app.config import settings
from app.models import Seller
from app.core.auth import create_access_token

payment_database = payment_fixtures.payment_database
tenant_client = tenant_fixtures.tenant_client


@pytest.mark.asyncio
async def test_cookie_exchange_staff_permissions_csrf_logout_and_revocation(
    payment_database, tenant_client
):
    sessions, owners, _ = payment_database
    client, _, staff, _ = tenant_client
    origin = {"Origin": settings.FRONTEND_URL}
    response = await client.post(
        "/api/v1/auth/browser-exchange",
        headers={**origin, **headers(staff, role="OWNER")},
    )
    assert response.status_code == 200
    profile = await client.get("/api/v1/auth/session")
    assert profile.status_code == 200 and profile.json()["user"]["role"] == "AGENT"
    data = profile.json()
    protected = {
        **origin,
        "X-CSRF-Token": data["csrf_token"],
        "X-Session-ID": data["session_id"],
    }
    assert (await client.get("/api/v1/seller/analytics")).status_code == 403
    assert (
        await client.get(
            "/api/v1/seller/customers", headers={"X-Session-ID": "stale-view"}
        )
    ).status_code == 401
    assert (await client.post("/api/v1/auth/logout", headers=origin)).status_code == 403
    assert (
        await client.post("/api/v1/auth/logout", headers=protected)
    ).status_code == 200
    assert (await client.get("/api/v1/auth/session")).status_code == 401
    # The old bearer contract still revokes from the authoritative database too.
    assert (
        await client.get("/api/v1/auth/me", headers=headers(staff, ver=0))
    ).status_code == 401
    async with sessions.begin() as session:
        owner = (
            await session.execute(select(Seller).where(Seller.id == owners[0]))
        ).scalar_one()
        owner.is_active = False
    response = await client.post(
        "/api/v1/auth/browser-exchange",
        headers={
            **origin,
            "Authorization": "Bearer " + create_access_token({"sub": str(owners[0])}),
        },
    )
    assert response.status_code == 403
