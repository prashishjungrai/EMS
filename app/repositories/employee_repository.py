"""Employee repository — database operations for the Employee model."""

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.employee import Employee


class EmployeeRepository:
    """Handles all database operations for employees."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, employee_id: int) -> Employee | None:
        """Get an employee by ID."""
        result = await self.db.execute(
            select(Employee).where(Employee.id == employee_id)
        )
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
        if department_ward_id is not None:
            query = query.where(Employee.department_ward_id == department_ward_id)
            count_query = count_query.where(Employee.department_ward_id == department_ward_id)

        if status:
            query = query.where(Employee.status == status)
            count_query = count_query.where(Employee.status == status)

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
            .where(Employee.department_ward_id == department_ward_id)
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
        """Delete an employee."""
        await self.db.delete(employee)
        await self.db.flush()

    async def count_by_department(self, department_ward_id: int) -> int:
        """Count employees in a department."""
        result = await self.db.execute(
            select(func.count(Employee.id)).where(
                Employee.department_ward_id == department_ward_id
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
        """Get total employee count."""
        result = await self.db.execute(select(func.count(Employee.id)))
        return result.scalar_one()

    async def count_by_status(self, status: str) -> int:
        """Count all employees with a given status."""
        result = await self.db.execute(
            select(func.count(Employee.id)).where(Employee.status == status)
        )
        return result.scalar_one()
