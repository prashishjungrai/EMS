"""Seed script to create the initial superadmin user."""

import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Add parent directory to path so we can import app modules
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
load_dotenv(PROJECT_ROOT / ".env")

from sqlalchemy import select
from app.database import async_session_factory, engine, Base
from app.models.user import User
from app.core.password import hash_password
from app.enums.user_role_enum import UserRole

# Import all models so tables are registered
import app.models  # noqa: F401


async def seed_superadmin():
    """Create the superadmin user if it doesn't exist."""
    email = os.getenv("SUPERADMIN_EMAIL", "superadmin@ems.com")
    password = os.getenv("SUPERADMIN_PASSWORD", "SuperAdmin@123")

    # Create tables if they don't exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_factory() as session:
        # Check if superadmin already exists
        result = await session.execute(
            select(User).where(User.email == email)
        )
        existing = result.scalar_one_or_none()

        if existing:
            existing.password_hash = hash_password(password)
            existing.role = UserRole.SUPERADMIN.value
            existing.is_active = True
            existing.department_ward_id = None
            await session.commit()
            await session.refresh(existing)

            print(f"Superadmin '{email}' already exists and was updated (ID: {existing.id})")
            print("  Password: synced from SUPERADMIN_PASSWORD")
            print("  Status: active")
            return

        # Create superadmin
        superadmin = User(
            email=email,
            password_hash=hash_password(password),
            role=UserRole.SUPERADMIN.value,
            is_active=True,
            department_ward_id=None,
        )
        session.add(superadmin)
        await session.commit()
        await session.refresh(superadmin)

        print(f"Superadmin created successfully!")
        print(f"  Email: {email}")
        print(f"  Password: {password}")
        print(f"  ID: {superadmin.id}")


if __name__ == "__main__":
    asyncio.run(seed_superadmin())
