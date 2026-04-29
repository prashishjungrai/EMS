"""Employee service — business logic for employee management."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, NotFoundException, BadRequestException
from app.models.employee import Employee
from app.models.user import User
from app.repositories.employee_repository import EmployeeRepository
from app.repositories.department_ward_repository import DepartmentWardRepository
from app.repositories.service_repository import ServiceRepository
from app.repositories.level_repository import LevelRepository
from app.repositories.employee_type_repository import EmployeeTypeRepository
from app.services.access_control_service import AccessControlService
from app.schemas.employee_schema import (
    EmployeeCreate, EmployeeUpdate, EmployeeResponse, EmployeeListResponse,
)


class EmployeeService:
    """Handles employee business logic with access control."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.employee_repo = EmployeeRepository(db)
        self.dept_repo = DepartmentWardRepository(db)
        self.service_repo = ServiceRepository(db)
        self.level_repo = LevelRepository(db)
        self.emp_type_repo = EmployeeTypeRepository(db)

    def _to_response(self, emp: Employee) -> EmployeeResponse:
        return EmployeeResponse(
            id=emp.id, emp_id=emp.emp_id,
            first_name=emp.first_name, last_name=emp.last_name,
            email=emp.email, phone=emp.phone,
            joining_date=emp.joining_date, retirement_date=emp.retirement_date,
            status=emp.status, department_ward_id=emp.department_ward_id,
            department_ward_name=emp.department_ward.name if emp.department_ward else None,
            department_ward_type=emp.department_ward.type if emp.department_ward else None,
            level_id=emp.level_id,
            level_name=emp.level.name if emp.level else None,
            service_id=emp.service_id,
            service_name=emp.service.name if emp.service else None,
            employee_type_id=emp.employee_type_id,
            employee_type_name=emp.employee_type.name if emp.employee_type else None,
            created_at=emp.created_at, updated_at=emp.updated_at,
        )

    async def _validate_fk_refs(self, dept_id, level_id=None, service_id=None, et_id=None):
        dept = await self.dept_repo.get_by_id(dept_id)
        if not dept:
            raise NotFoundException(detail="Department/ward not found")
        if not dept.is_active:
            raise BadRequestException(detail="Department/ward is inactive")
        if level_id:
            level = await self.level_repo.get_by_id(level_id)
            if not level:
                raise NotFoundException(detail="Level not found")
            if not level.is_active:
                raise BadRequestException(detail="Level is inactive")
        if service_id:
            service = await self.service_repo.get_by_id(service_id)
            if not service:
                raise NotFoundException(detail="Service not found")
            if not service.is_active:
                raise BadRequestException(detail="Service is inactive")
        if et_id:
            employee_type = await self.emp_type_repo.get_by_id(et_id)
            if not employee_type:
                raise NotFoundException(detail="Employee type not found")
            if not employee_type.is_active:
                raise BadRequestException(detail="Employee type is inactive")

    async def create(self, data: EmployeeCreate, current_user: User) -> EmployeeResponse:
        dept_id = AccessControlService.get_employee_department_id(current_user, data.department_ward_id)
        existing = await self.employee_repo.get_by_emp_id(data.emp_id)
        if existing:
            raise ConflictException(detail=f"Employee with ID '{data.emp_id}' already exists")
        await self._validate_fk_refs(dept_id, data.level_id, data.service_id, data.employee_type_id)
        employee = Employee(
            emp_id=data.emp_id, first_name=data.first_name, last_name=data.last_name,
            email=data.email, phone=data.phone, joining_date=data.joining_date,
            retirement_date=data.retirement_date, status=data.status,
            department_ward_id=dept_id, level_id=data.level_id,
            service_id=data.service_id, employee_type_id=data.employee_type_id,
        )
        employee = await self.employee_repo.create(employee)
        return self._to_response(employee)

    async def get_all(self, current_user: User, status=None, search=None, page=1, per_page=20):
        dept_ids = AccessControlService.get_accessible_department_ids(current_user)
        dept_filter = dept_ids[0] if dept_ids else None
        employees, total = await self.employee_repo.get_all(
            department_ward_id=dept_filter, status=status, search=search, page=page, per_page=per_page,
        )
        return EmployeeListResponse(
            employees=[self._to_response(e) for e in employees], total=total, page=page, per_page=per_page,
        )

    async def get_by_id(self, employee_id: int, current_user: User) -> EmployeeResponse:
        employee = await self.employee_repo.get_by_id(employee_id)
        if not employee:
            raise NotFoundException(detail="Employee not found")
        AccessControlService.enforce_department_access(current_user, employee.department_ward_id)
        return self._to_response(employee)

    async def update(self, employee_id: int, data: EmployeeUpdate, current_user: User) -> EmployeeResponse:
        employee = await self.employee_repo.get_by_id(employee_id)
        if not employee:
            raise NotFoundException(detail="Employee not found")
        AccessControlService.enforce_department_access(current_user, employee.department_ward_id)
        if data.first_name is not None:
            employee.first_name = data.first_name
        if data.last_name is not None:
            employee.last_name = data.last_name
        if data.email is not None:
            employee.email = data.email
        if data.phone is not None:
            employee.phone = data.phone
        if data.joining_date is not None:
            employee.joining_date = data.joining_date
        if data.retirement_date is not None:
            employee.retirement_date = data.retirement_date
        if data.status is not None:
            employee.status = data.status
        if data.level_id is not None:
            level = await self.level_repo.get_by_id(data.level_id)
            if not level:
                raise NotFoundException(detail="Level not found")
            if not level.is_active:
                raise BadRequestException(detail="Level is inactive")
            employee.level_id = data.level_id
        if data.service_id is not None:
            service = await self.service_repo.get_by_id(data.service_id)
            if not service:
                raise NotFoundException(detail="Service not found")
            if not service.is_active:
                raise BadRequestException(detail="Service is inactive")
            employee.service_id = data.service_id
        if data.employee_type_id is not None:
            employee_type = await self.emp_type_repo.get_by_id(data.employee_type_id)
            if not employee_type:
                raise NotFoundException(detail="Employee type not found")
            if not employee_type.is_active:
                raise BadRequestException(detail="Employee type is inactive")
            employee.employee_type_id = data.employee_type_id
        if data.department_ward_id is not None:
            if not AccessControlService.is_superadmin(current_user):
                raise BadRequestException(detail="Only superadmin can change employee department")
            dept = await self.dept_repo.get_by_id(data.department_ward_id)
            if not dept:
                raise NotFoundException(detail="Department/ward not found")
            if not dept.is_active:
                raise BadRequestException(detail="Department/ward is inactive")
            employee.department_ward_id = data.department_ward_id
        employee = await self.employee_repo.update(employee)
        return self._to_response(employee)

    async def delete(self, employee_id: int, current_user: User) -> dict:
        employee = await self.employee_repo.get_by_id(employee_id)
        if not employee:
            raise NotFoundException(detail="Employee not found")
        AccessControlService.enforce_department_access(current_user, employee.department_ward_id)
        name = f"{employee.first_name} {employee.last_name}"
        await self.employee_repo.delete(employee)
        return {"message": f"Employee '{name}' has been deactivated"}
