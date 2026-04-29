"""Admin router — admin management endpoints (superadmin only)."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, require_superadmin
from app.models.user import User
from app.schemas.admin_schema import (
    AdminCreate, AdminUpdate, AdminResponse,
    AdminListResponse, AdminResetPasswordRequest,
)
from app.schemas.employee_schema import EmployeeResponse
from app.services.admin_service import AdminService

router = APIRouter(prefix="/admins")


@router.post("", response_model=AdminResponse, status_code=201)
async def create_admin(
    data: AdminCreate,
    current_user: User = Depends(require_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = AdminService(db)
    return await service.create_admin(data)


@router.get("", response_model=AdminListResponse)
async def list_admins(
    current_user: User = Depends(require_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = AdminService(db)
    return await service.get_all_admins()


@router.get("/{admin_id}", response_model=AdminResponse)
async def get_admin(
    admin_id: int,
    current_user: User = Depends(require_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = AdminService(db)
    return await service.get_admin_by_id(admin_id)


@router.put("/{admin_id}", response_model=AdminResponse)
async def update_admin(
    admin_id: int,
    data: AdminUpdate,
    current_user: User = Depends(require_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = AdminService(db)
    return await service.update_admin(admin_id, data)


@router.delete("/{admin_id}", response_model=AdminResponse)
async def deactivate_admin(
    admin_id: int,
    current_user: User = Depends(require_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = AdminService(db)
    return await service.deactivate_admin(admin_id)


@router.patch("/{admin_id}/activate", response_model=AdminResponse)
async def activate_admin(
    admin_id: int,
    current_user: User = Depends(require_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = AdminService(db)
    return await service.activate_admin(admin_id)


@router.patch("/{admin_id}/reset-password")
async def reset_admin_password(
    admin_id: int,
    data: AdminResetPasswordRequest,
    current_user: User = Depends(require_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = AdminService(db)
    return await service.reset_password(admin_id, data)


@router.get("/{admin_id}/employees", response_model=list[EmployeeResponse])
async def get_admin_employees(
    admin_id: int,
    current_user: User = Depends(require_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = AdminService(db)
    from app.services.employee_service import EmployeeService
    employees = await service.get_admin_employees(admin_id)
    emp_service = EmployeeService(db)
    return [emp_service._to_response(e) for e in employees]
