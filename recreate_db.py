import asyncio
from app.core.db import engine
from app.models.base import Base
from sqlalchemy import text
from app.models import (
    Seller, Shop, Product, User, Order, Customer,
    Conversation, Message, FAQ, SellerPersonaProfile, PaymentTransaction
)
import uuid
import bcrypt

async def recreate():
    from app.core.bootstrap import bootstrap_credentials
    email, password = bootstrap_credentials()
    async with engine.begin() as conn:
        await conn.execute(text("DROP SCHEMA public CASCADE;"))
        await conn.execute(text("CREATE SCHEMA public;"))
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        await conn.run_sync(Base.metadata.create_all)
        print("Database wiped and recreated with all v2.0 tables + vector extension!")
        
        # Seed an admin user
        salt = bcrypt.gensalt()
        hashed_pw = bcrypt.hashpw(password.encode(), salt).decode('utf-8')
        admin_id = uuid.uuid4()
        
        await conn.execute(
            text("""
                INSERT INTO sellers (id, email, hashed_password, role, is_superadmin, is_active, bot_tone, ai_trust_mode, ai_token_usage, ai_message_limit, subscription_tier, created_at) 
                VALUES (:id, :email, :pw, 'OWNER', true, true, 'Professional', 'BALANCED', 0, 50, 'FREE', NOW())
            """),
            {"id": admin_id, "email": email, "pw": hashed_pw}
        )
        print("Explicit bootstrap administrator created")

if __name__ == "__main__":
    asyncio.run(recreate())
