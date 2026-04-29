"""Employee router — CRUD endpoints with access control."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, require_admin_or_superadmin
from app.models.user import User
from app.schemas.employee_schema import (
    EmployeeCreate, EmployeeUpdate, EmployeeResponse, EmployeeListResponse,
)
from app.services.employee_service import EmployeeService

router = APIRouter(prefix="/employees")


@router.post("", response_model=EmployeeResponse, status_code=201)
async def create_employee(
    data: EmployeeCreate,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = EmployeeService(db)
    return await service.create(data, current_user)


@router.get("", response_model=EmployeeListResponse)
async def list_employees(
    status: str | None = Query(None),
    search: str | None = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = EmployeeService(db)
    return await service.get_all(current_user, status, search, page, per_page)


@router.get("/{employee_id}", response_model=EmployeeResponse)
async def get_employee(
    employee_id: int,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = EmployeeService(db)
    return await service.get_by_id(employee_id, current_user)


@router.put("/{employee_id}", response_model=EmployeeResponse)
async def update_employee(
    employee_id: int,
    data: EmployeeUpdate,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = EmployeeService(db)
    return await service.update(employee_id, data, current_user)


@router.delete("/{employee_id}")
async def delete_employee(
    employee_id: int,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = EmployeeService(db)
    return await service.delete(employee_id, current_user)
