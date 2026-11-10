"""Explicit fresh-schema bootstrap, strictly limited to disposable Compose tests."""

from sqlalchemy.engine import make_url
from alembic import command
from alembic.config import Config
from app.config import settings


def main():
    url = make_url(settings.DATABASE_URL)
    if (
        settings.APP_ENV != "test"
        or url.host != "postgres"
        or url.database != "tokoai_payment_test"
    ):
        raise RuntimeError(
            "Bootstrap is only permitted in the disposable Compose test database"
        )
    command.upgrade(Config("alembic.ini"), "head")


if __name__ == "__main__":
    main()
