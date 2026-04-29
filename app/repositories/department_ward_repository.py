"""Department/Ward repository — database operations for the DepartmentWard model."""

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.department_ward import DepartmentWard


class DepartmentWardRepository:
    """Handles all database operations for departments/wards."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, dept_id: int) -> DepartmentWard | None:
        """Get a department/ward by ID."""
        result = await self.db.execute(
            select(DepartmentWard).where(DepartmentWard.id == dept_id)
        )
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> DepartmentWard | None:
        """Get a department/ward by name."""
        result = await self.db.execute(
            select(DepartmentWard).where(DepartmentWard.name == name)
        )
        return result.scalar_one_or_none()

    async def get_all(self, active_only: bool = False) -> list[DepartmentWard]:
        """Get all departments/wards."""
        query = select(DepartmentWard)
        if active_only:
            query = query.where(DepartmentWard.is_active == True)
        result = await self.db.execute(query.order_by(DepartmentWard.name))
        return list(result.scalars().all())

    async def get_by_type(
        self, org_type: str, active_only: bool = False
    ) -> list[DepartmentWard]:
        """Get all departments/wards of a specific type."""
        query = select(DepartmentWard).where(DepartmentWard.type == org_type)
        if active_only:
            query = query.where(DepartmentWard.is_active == True)
        result = await self.db.execute(query.order_by(DepartmentWard.name))
        return list(result.scalars().all())

    async def create(self, dept: DepartmentWard) -> DepartmentWard:
        """Create a new department/ward."""
        self.db.add(dept)
        await self.db.flush()
        await self.db.refresh(dept)
        return dept

    async def update(self, dept: DepartmentWard) -> DepartmentWard:
        """Update a department/ward."""
        await self.db.flush()
        await self.db.refresh(dept)
        return dept

    async def delete(self, dept: DepartmentWard) -> None:
        """Soft-delete a department/ward by deactivating it."""
        dept.is_active = False
        await self.db.flush()

    async def count_by_type(self, org_type: str, active_only: bool = True) -> int:
        """Count departments/wards by type."""
        query = select(func.count(DepartmentWard.id)).where(DepartmentWard.type == org_type)
        if active_only:
            query = query.where(DepartmentWard.is_active == True)
        result = await self.db.execute(query)
        return result.scalar_one()

    async def get_total_count(self, active_only: bool = True) -> int:
        """Get total count of departments/wards."""
        query = select(func.count(DepartmentWard.id))
        if active_only:
            query = query.where(DepartmentWard.is_active == True)
        result = await self.db.execute(query)
        return result.scalar_one()
