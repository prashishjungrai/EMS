"""EmployeeType repository — database operations for the EmployeeType model."""

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.employee_type import EmployeeType


class EmployeeTypeRepository:
    """Handles all database operations for employee types."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, et_id: int) -> EmployeeType | None:
        result = await self.db.execute(select(EmployeeType).where(EmployeeType.id == et_id))
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> EmployeeType | None:
        result = await self.db.execute(select(EmployeeType).where(EmployeeType.name == name))
        return result.scalar_one_or_none()

    async def get_all(self) -> list[EmployeeType]:
        result = await self.db.execute(select(EmployeeType).order_by(EmployeeType.name))
        return list(result.scalars().all())

    async def create(self, et: EmployeeType) -> EmployeeType:
        self.db.add(et)
        await self.db.flush()
        await self.db.refresh(et)
        return et

    async def update(self, et: EmployeeType) -> EmployeeType:
        await self.db.flush()
        await self.db.refresh(et)
        return et

    async def delete(self, et: EmployeeType) -> None:
        await self.db.delete(et)
        await self.db.flush()

    async def get_total_count(self) -> int:
        result = await self.db.execute(select(func.count(EmployeeType.id)))
        return result.scalar_one()
