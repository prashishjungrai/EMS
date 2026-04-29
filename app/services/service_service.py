"""Service service — business logic for services master data."""

from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import ConflictException, NotFoundException
from app.models.service import Service
from app.repositories.service_repository import ServiceRepository
from app.schemas.service_schema import ServiceCreate, ServiceUpdate, ServiceResponse, ServiceListResponse


class ServiceService:
    def __init__(self, db: AsyncSession):
        self.repo = ServiceRepository(db)

    def _to_response(self, s: Service) -> ServiceResponse:
        return ServiceResponse(
            id=s.id, name=s.name, description=s.description,
            is_active=s.is_active, created_at=s.created_at, updated_at=s.updated_at,
        )

    async def create(self, data: ServiceCreate) -> ServiceResponse:
        existing = await self.repo.get_by_name(data.name)
        if existing:
            raise ConflictException(detail=f"Service '{data.name}' already exists")
        service = Service(name=data.name, description=data.description)
        service = await self.repo.create(service)
        return self._to_response(service)

    async def get_all(self) -> ServiceListResponse:
        services = await self.repo.get_all()
        return ServiceListResponse(services=[self._to_response(s) for s in services], total=len(services))

    async def get_by_id(self, service_id: int) -> ServiceResponse:
        service = await self.repo.get_by_id(service_id)
        if not service:
            raise NotFoundException(detail="Service not found")
        return self._to_response(service)

    async def update(self, service_id: int, data: ServiceUpdate) -> ServiceResponse:
        service = await self.repo.get_by_id(service_id)
        if not service:
            raise NotFoundException(detail="Service not found")
        if data.name is not None and data.name != service.name:
            existing = await self.repo.get_by_name(data.name)
            if existing:
                raise ConflictException(detail=f"Service '{data.name}' already exists")
            service.name = data.name
        if data.description is not None:
            service.description = data.description
        if data.is_active is not None:
            service.is_active = data.is_active
        service = await self.repo.update(service)
        return self._to_response(service)

    async def delete(self, service_id: int) -> dict:
        service = await self.repo.get_by_id(service_id)
        if not service:
            raise NotFoundException(detail="Service not found")
        await self.repo.delete(service)
        return {"message": f"Service '{service.name}' has been deactivated"}
