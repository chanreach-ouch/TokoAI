"""Explicit test-only real HTTP API with external SDK stubs and no live ingress."""

import asyncio
import os

from scripts.pilot.common import guard, install_external_stubs


async def verify():
    import asyncpg

    url = guard()
    connection = await asyncpg.connect(
        host=url.host, user=url.username, password=url.password, database=url.database
    )
    try:
        assert (
            await connection.fetchval("SELECT run_id FROM synthetic_pilot_guard")
            == os.environ["TOKOAI_PILOT_RUN"]
        )
    finally:
        await connection.close()


if __name__ == "__main__":
    asyncio.run(verify())
    install_external_stubs()
    import uvicorn
    from app.main import app

    uvicorn.run(app, host="0.0.0.0", port=8080, access_log=False)
