"""Employee Type router — CRUD endpoints for employee types master data."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, require_admin_or_superadmin
from app.models.user import User
from app.schemas.employee_type_schema import (
    EmployeeTypeCreate, EmployeeTypeUpdate, EmployeeTypeResponse, EmployeeTypeListResponse,
)
from app.services.employee_type_service import EmployeeTypeService

router = APIRouter(prefix="/employee-types")


@router.post("", response_model=EmployeeTypeResponse, status_code=201)
async def create_employee_type(
    data: EmployeeTypeCreate,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = EmployeeTypeService(db)
    return await service.create(data)


@router.get("", response_model=EmployeeTypeListResponse)
async def list_employee_types(
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = EmployeeTypeService(db)
    return await service.get_all()


@router.get("/{et_id}", response_model=EmployeeTypeResponse)
async def get_employee_type(
    et_id: int,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = EmployeeTypeService(db)
    return await service.get_by_id(et_id)


@router.put("/{et_id}", response_model=EmployeeTypeResponse)
async def update_employee_type(
    et_id: int, data: EmployeeTypeUpdate,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = EmployeeTypeService(db)
    return await service.update(et_id, data)


@router.delete("/{et_id}")
async def delete_employee_type(
    et_id: int,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = EmployeeTypeService(db)
    return await service.delete(et_id)
