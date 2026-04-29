"""Reusable FastAPI dependencies for database sessions and authentication."""

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db_session
from app.core.jwt import decode_access_token
from app.core.exceptions import UnauthorizedException, ForbiddenException
from app.enums.user_role_enum import UserRole
from app.models.user import User
from sqlalchemy import select

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_db(session: AsyncSession = Depends(get_db_session)) -> AsyncSession:
    """Provide a database session dependency."""
    return session


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Extract and validate the current user from the JWT token."""
    payload = decode_access_token(token)
    user_id: int | None = payload.get("sub")
    if user_id is None:
        raise UnauthorizedException(detail="Invalid token payload")

    result = await db.execute(select(User).where(User.id == int(user_id)))
    user = result.scalar_one_or_none()

    if user is None:
        raise UnauthorizedException(detail="User not found")

    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """Ensure the current user account is active."""
    if not current_user.is_active:
        raise ForbiddenException(detail="Your account has been deactivated")
    return current_user


async def require_superadmin(
    current_user: User = Depends(get_current_active_user),
) -> User:
    """Dependency that ensures the current user is a superadmin."""
    if current_user.role != UserRole.SUPERADMIN.value:
        raise ForbiddenException(detail="This action requires superadmin privileges")
    return current_user


async def require_admin_or_superadmin(
    current_user: User = Depends(get_current_active_user),
) -> User:
    """Dependency that ensures the current user is an admin or superadmin."""
    if current_user.role not in [UserRole.SUPERADMIN.value, UserRole.ADMIN.value]:
        raise ForbiddenException(detail="This action requires admin or superadmin privileges")
    return current_user
