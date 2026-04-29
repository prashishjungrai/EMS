"""Admin repository — database operations for admin user management."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class AdminRepository:
    """Handles database operations specific to admin management."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_admins(self) -> list[User]:
        """Get all admin users with their department info."""
        result = await self.db.execute(
            select(User)
            .where(User.role == "admin")
            .order_by(User.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_admin_by_id(self, admin_id: int) -> User | None:
        """Get an admin by ID."""
        result = await self.db.execute(
            select(User).where(User.id == admin_id, User.role == "admin")
        )
        return result.scalar_one_or_none()

    async def get_active_admin_for_department(self, department_ward_id: int) -> User | None:
        """Check if a department already has an active admin."""
        result = await self.db.execute(
            select(User).where(
                User.role == "admin",
                User.department_ward_id == department_ward_id,
                User.is_active == True,
            )
        )
        return result.scalar_one_or_none()

    async def get_admins_by_department(self, department_ward_id: int) -> list[User]:
        """Get all admins for a department (including inactive)."""
        result = await self.db.execute(
            select(User).where(
                User.role == "admin",
                User.department_ward_id == department_ward_id,
            )
        )
        return list(result.scalars().all())
