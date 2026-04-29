"""Service router — CRUD endpoints for services master data."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, require_admin_or_superadmin
from app.models.user import User
from app.schemas.service_schema import ServiceCreate, ServiceUpdate, ServiceResponse, ServiceListResponse
from app.services.service_service import ServiceService

router = APIRouter(prefix="/services")


@router.post("", response_model=ServiceResponse, status_code=201)
async def create_service(
    data: ServiceCreate,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = ServiceService(db)
    return await service.create(data)


@router.get("", response_model=ServiceListResponse)
async def list_services(
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = ServiceService(db)
    return await service.get_all()


@router.get("/{service_id}", response_model=ServiceResponse)
async def get_service(
    service_id: int,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = ServiceService(db)
    return await service.get_by_id(service_id)


@router.put("/{service_id}", response_model=ServiceResponse)
async def update_service(
    service_id: int, data: ServiceUpdate,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = ServiceService(db)
    return await service.update(service_id, data)


@router.delete("/{service_id}")
async def delete_service(
    service_id: int,
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = ServiceService(db)
    return await service.delete(service_id)
