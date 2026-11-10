import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.db import AsyncSessionLocal
from app.models.seller import Seller
from app.core.auth import get_password_hash

async def create_admin_user():
    from app.core.bootstrap import bootstrap_credentials
    email, password = bootstrap_credentials()
    async with AsyncSessionLocal() as db:
        # Check if admin already exists
        result = await db.execute(select(Seller).where(Seller.email == email))
        admin = result.scalar_one_or_none()
        
        if not admin:
            # Create the admin user
            hashed_password = await asyncio.to_thread(get_password_hash, password)
            new_seller = Seller(email=email, hashed_password=hashed_password, is_superadmin=True)
            db.add(new_seller)
            await db.commit()
            print("Admin user created successfully!")
        else:
            print("Admin user already exists!")

if __name__ == "__main__":
    asyncio.run(create_admin_user())
