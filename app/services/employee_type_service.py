"""Employee Type service — business logic for employee types master data."""

from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import ConflictException, NotFoundException
from app.models.employee_type import EmployeeType
from app.repositories.employee_type_repository import EmployeeTypeRepository
from app.schemas.employee_type_schema import (
    EmployeeTypeCreate, EmployeeTypeUpdate, EmployeeTypeResponse, EmployeeTypeListResponse,
)


class EmployeeTypeService:
    def __init__(self, db: AsyncSession):
        self.repo = EmployeeTypeRepository(db)

    def _to_response(self, et: EmployeeType) -> EmployeeTypeResponse:
        return EmployeeTypeResponse(
            id=et.id, name=et.name, description=et.description,
            is_active=et.is_active, created_at=et.created_at, updated_at=et.updated_at,
        )

    async def create(self, data: EmployeeTypeCreate) -> EmployeeTypeResponse:
        existing = await self.repo.get_by_name(data.name)
        if existing:
            raise ConflictException(detail=f"Employee type '{data.name}' already exists")
        et = EmployeeType(name=data.name, description=data.description)
        et = await self.repo.create(et)
        return self._to_response(et)

    async def get_all(self) -> EmployeeTypeListResponse:
        types = await self.repo.get_all()
        return EmployeeTypeListResponse(employee_types=[self._to_response(t) for t in types], total=len(types))

    async def get_by_id(self, et_id: int) -> EmployeeTypeResponse:
        et = await self.repo.get_by_id(et_id)
        if not et:
            raise NotFoundException(detail="Employee type not found")
        return self._to_response(et)

    async def update(self, et_id: int, data: EmployeeTypeUpdate) -> EmployeeTypeResponse:
        et = await self.repo.get_by_id(et_id)
        if not et:
            raise NotFoundException(detail="Employee type not found")
        if data.name is not None and data.name != et.name:
            existing = await self.repo.get_by_name(data.name)
            if existing:
                raise ConflictException(detail=f"Employee type '{data.name}' already exists")
            et.name = data.name
        if data.description is not None:
            et.description = data.description
        if data.is_active is not None:
            et.is_active = data.is_active
        et = await self.repo.update(et)
        return self._to_response(et)

    async def delete(self, et_id: int) -> dict:
        et = await self.repo.get_by_id(et_id)
        if not et:
            raise NotFoundException(detail="Employee type not found")
        await self.repo.delete(et)
        return {"message": f"Employee type '{et.name}' has been deactivated"}
