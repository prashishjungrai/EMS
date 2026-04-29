"""Level router — CRUD endpoints for levels master data."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, require_admin_or_superadmin
from app.models.user import User
from app.schemas.level_schema import LevelCreate, LevelUpdate, LevelResponse, LevelListResponse
from app.services.level_service import LevelService

router = APIRouter(prefix="/levels")


@router.post("", response_model=LevelResponse, status_code=201)
async def create_level(
    data: LevelCreate,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = LevelService(db)
    return await service.create(data)


@router.get("", response_model=LevelListResponse)
async def list_levels(
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = LevelService(db)
    return await service.get_all()


@router.get("/{level_id}", response_model=LevelResponse)
async def get_level(
    level_id: int,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = LevelService(db)
    return await service.get_by_id(level_id)


@router.put("/{level_id}", response_model=LevelResponse)
async def update_level(
    level_id: int, data: LevelUpdate,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = LevelService(db)
    return await service.update(level_id, data)


@router.delete("/{level_id}")
async def delete_level(
    level_id: int,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = LevelService(db)
    return await service.delete(level_id)
