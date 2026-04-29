"""User service — user profile and password management."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.password import hash_password, verify_password
from app.core.exceptions import BadRequestException, ForbiddenException
from app.enums.user_role_enum import UserRole
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import UserProfileResponse, ChangePasswordRequest


class UserService:
    """Handles user profile operations."""

    def __init__(self, db: AsyncSession):
        self.user_repo = UserRepository(db)

    async def get_profile(self, user: User) -> UserProfileResponse:
        """Get the current user's profile."""
        dept_name = None
        if user.department_ward:
            dept_name = user.department_ward.name

        return UserProfileResponse(
            id=user.id,
            email=user.email,
            role=user.role,
            is_active=user.is_active,
            emp_id=user.emp_id,
            department_ward_id=user.department_ward_id,
            department_ward_name=dept_name,
        )

    async def change_password(
        self, user: User, data: ChangePasswordRequest
    ) -> dict:
        """Change the current user's password (superadmin only)."""
        if user.role != UserRole.SUPERADMIN.value:
            raise ForbiddenException(detail="Only superadmin can change their own password")

        if not verify_password(data.current_password, user.password_hash):
            raise BadRequestException(detail="Current password is incorrect")

        user.password_hash = hash_password(data.new_password)
        await self.user_repo.update(user)

        return {"message": "Password changed successfully"}
