"""RequiredEmployee repository — database operations for the RequiredEmployee model."""

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.required_employee import RequiredEmployee


class RequiredEmployeeRepository:
    """Handles all database operations for required employee planning."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, req_id: int) -> RequiredEmployee | None:
        result = await self.db.execute(
            select(RequiredEmployee).where(RequiredEmployee.id == req_id)
        )
        return result.scalar_one_or_none()

    async def get_all(
        self, department_ward_id: int | None = None
    ) -> list[RequiredEmployee]:
        """Get all required employee entries, optionally filtered by department."""
        query = select(RequiredEmployee)
        if department_ward_id is not None:
            query = query.where(RequiredEmployee.department_ward_id == department_ward_id)
        query = query.order_by(RequiredEmployee.department_ward_id)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_existing(
        self,
        department_ward_id: int,
        employee_type_id: int | None = None,
        level_id: int | None = None,
        service_id: int | None = None,
        fiscal_year: str | None = None,
        exclude_id: int | None = None,
    ) -> RequiredEmployee | None:
        """Find an existing requirement with the same planning dimensions."""
        query = select(RequiredEmployee).where(
            RequiredEmployee.department_ward_id == department_ward_id
        )
        for column, value in (
            (RequiredEmployee.employee_type_id, employee_type_id),
            (RequiredEmployee.level_id, level_id),
            (RequiredEmployee.service_id, service_id),
            (RequiredEmployee.fiscal_year, fiscal_year),
        ):
            criterion = column.is_(None) if value is None else column == value
            query = query.where(criterion)

        if exclude_id is not None:
            query = query.where(RequiredEmployee.id != exclude_id)

        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def create(self, req: RequiredEmployee) -> RequiredEmployee:
        self.db.add(req)
        await self.db.flush()
        await self.db.refresh(req)
        return req

    async def update(self, req: RequiredEmployee) -> RequiredEmployee:
        await self.db.flush()
        await self.db.refresh(req)
        return req

    async def delete(self, req: RequiredEmployee) -> None:
        await self.db.delete(req)
        await self.db.flush()

    async def get_total_required_for_department(self, department_ward_id: int) -> int:
        """Get total required count for a department."""
        result = await self.db.execute(
            select(func.coalesce(func.sum(RequiredEmployee.required_count), 0)).where(
                RequiredEmployee.department_ward_id == department_ward_id
            )
        )
        return result.scalar_one()
