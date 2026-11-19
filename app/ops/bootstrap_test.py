"""Explicit fresh-schema bootstrap, strictly limited to disposable Compose tests."""

from sqlalchemy.engine import make_url
from alembic import command
from alembic.config import Config
from app.config import settings
import asyncio
import os
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine


async def require_empty():
    engine = create_async_engine(settings.DATABASE_URL)
    try:
        async with engine.connect() as connection:
            count = (await connection.execute(text("SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname NOT IN ('pg_catalog','information_schema') AND n.nspname NOT LIKE 'pg_toast%' AND c.relkind IN ('r','p','v','m','f','S')"))).scalar_one()
            if count:
                raise RuntimeError("Test bootstrap requires an empty database; existing objects are preserved")
    finally:
        await engine.dispose()


def main():
    url = make_url(settings.DATABASE_URL)
    if (
        settings.APP_ENV != "test"
        or os.environ.get("TOKOAI_SYNTHETIC_ONLY") != "1"
        or url.host != "postgres"
        or url.database != "tokoai_payment_test"
    ):
        raise RuntimeError(
            "Bootstrap is only permitted in the disposable Compose test database"
        )
    asyncio.run(require_empty())
    command.upgrade(Config("alembic.ini"), "head")


if __name__ == "__main__":
    main()
