"""Employee repository — database operations for the Employee model."""

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.employee import Employee


class EmployeeRepository:
    """Handles all database operations for employees."""

    DELETED_STATUS = "deleted"

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(
        self, employee_id: int, include_deleted: bool = False
    ) -> Employee | None:
        """Get an employee by ID."""
        query = select(Employee).where(Employee.id == employee_id)
        if not include_deleted:
            query = query.where(Employee.status != self.DELETED_STATUS)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_by_emp_id(self, emp_id: str) -> Employee | None:
        """Get an employee by employee ID string."""
        result = await self.db.execute(
            select(Employee).where(Employee.emp_id == emp_id)
        )
        return result.scalar_one_or_none()

    async def get_all(
        self,
        department_ward_id: int | None = None,
        status: str | None = None,
        search: str | None = None,
        page: int = 1,
        per_page: int = 20,
    ) -> tuple[list[Employee], int]:
        """Get employees with optional filtering and pagination."""
        query = select(Employee)
        count_query = select(func.count(Employee.id))

        # Apply filters
        if status:
            query = query.where(Employee.status == status)
            count_query = count_query.where(Employee.status == status)
        else:
            query = query.where(Employee.status != self.DELETED_STATUS)
            count_query = count_query.where(Employee.status != self.DELETED_STATUS)

        if department_ward_id is not None:
            query = query.where(Employee.department_ward_id == department_ward_id)
            count_query = count_query.where(Employee.department_ward_id == department_ward_id)

        if search:
            search_filter = (
                Employee.first_name.ilike(f"%{search}%")
                | Employee.last_name.ilike(f"%{search}%")
                | Employee.emp_id.ilike(f"%{search}%")
                | Employee.email.ilike(f"%{search}%")
            )
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)

        # Get total count
        total_result = await self.db.execute(count_query)
        total = total_result.scalar_one()

        # Apply pagination
        offset = (page - 1) * per_page
        query = query.order_by(Employee.created_at.desc()).offset(offset).limit(per_page)

        result = await self.db.execute(query)
        employees = list(result.scalars().all())

        return employees, total

    async def get_by_department(self, department_ward_id: int) -> list[Employee]:
        """Get all employees in a department/ward."""
        result = await self.db.execute(
            select(Employee)
            .where(
                Employee.department_ward_id == department_ward_id,
                Employee.status != self.DELETED_STATUS,
            )
            .order_by(Employee.first_name)
        )
        return list(result.scalars().all())

    async def create(self, employee: Employee) -> Employee:
        """Create a new employee."""
        self.db.add(employee)
        await self.db.flush()
        await self.db.refresh(employee)
        return employee

    async def update(self, employee: Employee) -> Employee:
        """Update an employee."""
        await self.db.flush()
        await self.db.refresh(employee)
        return employee

    async def delete(self, employee: Employee) -> None:
        """Soft-delete an employee by marking its status as deleted."""
        employee.status = self.DELETED_STATUS
        await self.db.flush()

    async def count_by_department(self, department_ward_id: int) -> int:
        """Count employees in a department."""
        result = await self.db.execute(
            select(func.count(Employee.id)).where(
                Employee.department_ward_id == department_ward_id,
                Employee.status != self.DELETED_STATUS,
            )
        )
        return result.scalar_one()

    async def count_by_department_and_status(
        self, department_ward_id: int, status: str
    ) -> int:
        """Count employees in a department with a given status."""
        result = await self.db.execute(
            select(func.count(Employee.id)).where(
                Employee.department_ward_id == department_ward_id,
                Employee.status == status,
            )
        )
        return result.scalar_one()

    async def get_total_count(self) -> int:
        """Get total employee count, excluding soft-deleted employees."""
        result = await self.db.execute(
            select(func.count(Employee.id)).where(Employee.status != self.DELETED_STATUS)
        )
        return result.scalar_one()

    async def count_by_status(self, status: str) -> int:
        """Count all employees with a given status."""
        result = await self.db.execute(
            select(func.count(Employee.id)).where(Employee.status == status)
        )
        return result.scalar_one()

    async def count_matching(
        self,
        department_ward_id: int,
        employee_type_id: int | None = None,
        level_id: int | None = None,
        service_id: int | None = None,
    ) -> int:
        """Count non-deleted employees matching the required planning dimensions."""
        query = select(func.count(Employee.id)).where(
            Employee.department_ward_id == department_ward_id,
            Employee.status != self.DELETED_STATUS,
        )
        if employee_type_id is not None:
            query = query.where(Employee.employee_type_id == employee_type_id)
        if level_id is not None:
            query = query.where(Employee.level_id == level_id)
        if service_id is not None:
            query = query.where(Employee.service_id == service_id)
        result = await self.db.execute(query)
        return result.scalar_one()
