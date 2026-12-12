"""Migrate only the brand-new empty server created by the pilot runtime."""

import asyncio
import json
import os
from pathlib import Path
import subprocess
import sys

from scripts.pilot.common import guard


async def initialize():
    import asyncpg

    url = guard()
    connection = await asyncpg.connect(
        host=url.host, user=url.username, password=url.password, database=url.database
    )
    try:
        if (
            await connection.fetchval("SELECT host(inet_server_addr())")
            != os.environ["TOKOAI_CI_PG_IP"]
        ):
            raise RuntimeError("Pilot server IP does not match newly owned resource")
        assert (
            await connection.fetchval(
                "SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname NOT IN ('pg_catalog','information_schema') AND n.nspname NOT LIKE 'pg_toast%' AND c.relkind IN ('r','p','v','m','f','S')"
            )
            == 0
        )
    finally:
        await connection.close()
    with Path("/app/.venv/migration.log").open("xb") as log:
        result = subprocess.run(
            [sys.executable, "-B", "-m", "app.ops.bootstrap_test"],
            stdout=log,
            stderr=subprocess.STDOUT,
            timeout=120,
        )
    assert result.returncode == 0
    connection = await asyncpg.connect(
        host=url.host, user=url.username, password=url.password, database=url.database
    )
    try:
        from app.core.schema import SCHEMA_HEAD, SCHEMA_TABLE_COUNT

        assert (
            await connection.fetchval("SELECT version_num FROM alembic_version")
            == SCHEMA_HEAD
            == "20261119_0007"
        )
        assert (
            await connection.fetchval(
                "SELECT count(*) FROM pg_tables WHERE schemaname='public'"
            )
            == SCHEMA_TABLE_COUNT + 1
            == 23
        )
        await connection.execute(
            "CREATE TABLE public.synthetic_pilot_guard (run_id text PRIMARY KEY)"
        )
        await connection.execute(
            "INSERT INTO public.synthetic_pilot_guard VALUES ($1)",
            os.environ["TOKOAI_PILOT_RUN"],
        )
        return {
            "head": SCHEMA_HEAD,
            "model_tables": SCHEMA_TABLE_COUNT,
            "additional_test_guard_table": 1,
            "initial_application_tables_empty": True,
        }
    finally:
        await connection.close()


if __name__ == "__main__":
    print(json.dumps(asyncio.run(initialize())))
