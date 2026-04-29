"""User router — password management."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, get_current_active_user
from app.models.user import User
from app.schemas.user_schema import ChangePasswordRequest
from app.services.user_service import UserService

router = APIRouter(prefix="/users")


@router.put("/me/password")
async def change_password(
    data: ChangePasswordRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Change current user's password (superadmin only)."""
    service = UserService(db)
    return await service.change_password(current_user, data)
