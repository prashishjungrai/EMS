"""User repository — database operations for the User model."""

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class UserRepository:
    """Handles all database operations for users."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, user_id: int) -> User | None:
        """Get a user by ID."""
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        """Get a user by email."""
        result = await self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def get_by_emp_id(self, emp_id: str) -> User | None:
        """Get a user by employee ID."""
        result = await self.db.execute(select(User).where(User.emp_id == emp_id))
        return result.scalar_one_or_none()

    async def create(self, user: User) -> User:
        """Create a new user."""
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user

    async def update(self, user: User) -> User:
        """Update an existing user."""
        await self.db.flush()
        await self.db.refresh(user)
        return user

    async def update_password(self, user_id: int, password_hash: str) -> User | None:
        """Update a user's password hash."""
        user = await self.get_by_id(user_id)
        if user:
            user.password_hash = password_hash
            await self.db.flush()
            await self.db.refresh(user)
        return user

    async def get_all_admins(self) -> list[User]:
        """Get all admin users."""
        result = await self.db.execute(
            select(User).where(User.role == "admin").order_by(User.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_admin_count(self) -> int:
        """Get total count of admin users."""
        result = await self.db.execute(
            select(func.count(User.id)).where(User.role == "admin")
        )
        return result.scalar_one()

    async def get_active_admin_for_department(self, department_ward_id: int) -> User | None:
        """Get the active admin for a specific department/ward."""
        result = await self.db.execute(
            select(User).where(
                User.role == "admin",
                User.department_ward_id == department_ward_id,
                User.is_active == True,
            )
        )
        return result.scalar_one_or_none()

    async def get_admin_by_id(self, admin_id: int) -> User | None:
        """Get an admin user by ID."""
        result = await self.db.execute(
            select(User).where(User.id == admin_id, User.role == "admin")
        )
        return result.scalar_one_or_none()
