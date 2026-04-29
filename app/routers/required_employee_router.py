"""Required Employee router — planning endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, require_admin_or_superadmin
from app.models.user import User
from app.schemas.required_employee_schema import (
    RequiredEmployeeCreate, RequiredEmployeeUpdate,
    RequiredEmployeeResponse, RequiredEmployeeListResponse, RequiredVsCurrentResponse,
)
from app.services.required_employee_service import RequiredEmployeeService

router = APIRouter(prefix="/required-employees")


@router.post("", response_model=RequiredEmployeeResponse, status_code=201)
async def create_required_employee(
    data: RequiredEmployeeCreate,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = RequiredEmployeeService(db)
    return await service.create(data, current_user)


@router.get("/comparison", response_model=list[RequiredVsCurrentResponse])
async def get_comparison(
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = RequiredEmployeeService(db)
    return await service.get_comparison(current_user)


@router.get("", response_model=RequiredEmployeeListResponse)
async def list_required_employees(
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = RequiredEmployeeService(db)
    return await service.get_all(current_user)


@router.get("/{req_id}", response_model=RequiredEmployeeResponse)
async def get_required_employee(
    req_id: int,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = RequiredEmployeeService(db)
    return await service.get_by_id(req_id, current_user)


@router.put("/{req_id}", response_model=RequiredEmployeeResponse)
async def update_required_employee(
    req_id: int, data: RequiredEmployeeUpdate,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = RequiredEmployeeService(db)
    return await service.update(req_id, data, current_user)


@router.delete("/{req_id}")
async def delete_required_employee(
    req_id: int,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = RequiredEmployeeService(db)
    return await service.delete(req_id, current_user)
