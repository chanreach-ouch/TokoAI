"""Read-only startup on an owned paused restored DB and a verified source snapshot."""

import argparse
import asyncio
import hashlib
import json
import os
from pathlib import Path
import re
import sys


async def probe(source):
    import sitecustomize
    from sqlalchemy.engine import make_url
    import asyncpg

    url = make_url(os.environ["DATABASE_URL"])
    if (
        os.environ.get("APP_ENV") != "test"
        or os.environ.get("TOKOAI_SYNTHETIC_ONLY") != "1"
        or not sitecustomize.INSTALLED
        or url.host != "postgres"
        or not re.fullmatch(r"tokoai_restore_test_[0-9a-f]{32}", url.database)
    ):
        raise RuntimeError("Owned synthetic restore scope required")
    path = Path(source).resolve()
    current_snapshot = bool(
        re.fullmatch(r"/app/\.venv/validation\d+/context", str(path))
    )
    if (
        path not in {Path("/source"), Path("/app/.venv/rollback-source")}
        and not current_snapshot
    ):
        raise RuntimeError("Verified source snapshot required")
    if current_snapshot:
        manifest = json.loads((path.parent / "source-manifest.json").read_text())
        for name, digest in manifest.items():
            if (
                name.startswith(("app/", "alembic/"))
                and hashlib.sha256((path / name).read_bytes()).hexdigest() != digest
            ):
                raise RuntimeError("Current source snapshot drift")
    if path.name == "rollback-source":
        proof = json.loads((path / "baseline-source-proof.json").read_text())
        if (
            not proof["all_match_batch10_start"]
            or proof["starting_application_and_migration_files"] != 98
        ):
            raise RuntimeError("Baseline source proof missing")
        if len(proof["source_sha256"]) != 98 or any(
            hashlib.sha256((path / name).read_bytes()).hexdigest() != digest
            for name, digest in proof["source_sha256"].items()
        ):
            raise RuntimeError("Baseline source drift")
    connection = await asyncpg.connect(
        host=url.host,
        port=url.port,
        user=url.username,
        password=url.password,
        database=url.database,
    )
    try:
        assert (
            await connection.fetchval("SELECT host(inet_server_addr())")
            == os.environ["TOKOAI_CI_PG_IP"]
        )
        assert (
            await connection.fetchval("SELECT run_id FROM synthetic_pilot_guard")
            == os.environ["TOKOAI_PILOT_RUN"]
        )
        assert await connection.fetchval("SELECT bool_and(NOT ai_enabled) FROM sellers")
    finally:
        await connection.close()
    sys.path.insert(0, str(path))
    from app.main import app
    import httpx

    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://pilot.test"
        ) as api:
            response = await api.get("/health/ready")
            assert response.status_code == 200 and all(
                response.json()["checks"].values()
            )
    print(
        json.dumps(
            {
                "status": "PASS",
                "source": source,
                "http_readiness": 200,
                "worker_started": False,
                "automation_paused": True,
                "business_actions": 0,
            }
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True)
    asyncio.run(probe(parser.parse_args().source))
