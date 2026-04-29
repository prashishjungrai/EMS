"""Department/Ward router — CRUD endpoints (superadmin only)."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, require_superadmin
from app.models.user import User
from app.schemas.department_ward_schema import (
    DepartmentWardCreate, DepartmentWardUpdate,
    DepartmentWardResponse, DepartmentWardListResponse,
)
from app.services.department_ward_service import DepartmentWardService

router = APIRouter(prefix="/departments-wards")


@router.post("", response_model=DepartmentWardResponse, status_code=201)
async def create_department_ward(
    data: DepartmentWardCreate,
    current_user: User = Depends(require_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = DepartmentWardService(db)
    return await service.create(data)


@router.get("", response_model=DepartmentWardListResponse)
async def list_departments_wards(
    current_user: User = Depends(require_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = DepartmentWardService(db)
    return await service.get_all()


@router.get("/{dept_id}", response_model=DepartmentWardResponse)
async def get_department_ward(
    dept_id: int,
    current_user: User = Depends(require_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = DepartmentWardService(db)
    return await service.get_by_id(dept_id)


@router.put("/{dept_id}", response_model=DepartmentWardResponse)
async def update_department_ward(
    dept_id: int,
    data: DepartmentWardUpdate,
    current_user: User = Depends(require_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = DepartmentWardService(db)
    return await service.update(dept_id, data)


@router.delete("/{dept_id}")
async def delete_department_ward(
    dept_id: int,
    current_user: User = Depends(require_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = DepartmentWardService(db)
    return await service.delete(dept_id)
