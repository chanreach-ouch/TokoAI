from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.config import settings
from app.core.transport import database_options

database_url, connect_args = database_options(settings)

# High-concurrency asyncpg connection pool with pre-ping health verification
engine = create_async_engine(
    database_url,
    connect_args=connect_args,
    echo=False,
    pool_size=20,
    max_overflow=40,
    pool_pre_ping=True
)
AsyncSessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
