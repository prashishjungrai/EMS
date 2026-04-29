"""Required Employee service — business logic for employee planning."""

from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import NotFoundException
from app.models.required_employee import RequiredEmployee
from app.models.user import User
from app.repositories.required_employee_repository import RequiredEmployeeRepository
from app.repositories.department_ward_repository import DepartmentWardRepository
from app.repositories.employee_repository import EmployeeRepository
from app.services.access_control_service import AccessControlService
from app.schemas.required_employee_schema import (
    RequiredEmployeeCreate, RequiredEmployeeUpdate,
    RequiredEmployeeResponse, RequiredEmployeeListResponse, RequiredVsCurrentResponse,
)


class RequiredEmployeeService:
    def __init__(self, db: AsyncSession):
        self.repo = RequiredEmployeeRepository(db)
        self.dept_repo = DepartmentWardRepository(db)
        self.emp_repo = EmployeeRepository(db)

    def _to_response(self, r: RequiredEmployee) -> RequiredEmployeeResponse:
        return RequiredEmployeeResponse(
            id=r.id, department_ward_id=r.department_ward_id,
            department_ward_name=r.department_ward.name if r.department_ward else None,
            employee_type_id=r.employee_type_id,
            employee_type_name=r.employee_type.name if r.employee_type else None,
            level_id=r.level_id, level_name=r.level.name if r.level else None,
            service_id=r.service_id, service_name=r.service.name if r.service else None,
            required_count=r.required_count, fiscal_year=r.fiscal_year,
            created_at=r.created_at, updated_at=r.updated_at,
        )

    async def create(self, data: RequiredEmployeeCreate, user: User) -> RequiredEmployeeResponse:
        dept_id = AccessControlService.get_employee_department_id(user, data.department_ward_id)
        dept = await self.dept_repo.get_by_id(dept_id)
        if not dept:
            raise NotFoundException(detail="Department/ward not found")
        req = RequiredEmployee(
            department_ward_id=dept_id, employee_type_id=data.employee_type_id,
            level_id=data.level_id, service_id=data.service_id,
            required_count=data.required_count, fiscal_year=data.fiscal_year,
        )
        req = await self.repo.create(req)
        return self._to_response(req)

    async def get_all(self, user: User) -> RequiredEmployeeListResponse:
        dept_ids = AccessControlService.get_accessible_department_ids(user)
        dept_filter = dept_ids[0] if dept_ids else None
        reqs = await self.repo.get_all(department_ward_id=dept_filter)
        return RequiredEmployeeListResponse(
            required_employees=[self._to_response(r) for r in reqs], total=len(reqs),
        )

    async def get_by_id(self, req_id: int, user: User) -> RequiredEmployeeResponse:
        req = await self.repo.get_by_id(req_id)
        if not req:
            raise NotFoundException(detail="Required employee entry not found")
        AccessControlService.enforce_department_access(user, req.department_ward_id)
        return self._to_response(req)

    async def update(self, req_id: int, data: RequiredEmployeeUpdate, user: User) -> RequiredEmployeeResponse:
        req = await self.repo.get_by_id(req_id)
        if not req:
            raise NotFoundException(detail="Required employee entry not found")
        AccessControlService.enforce_department_access(user, req.department_ward_id)
        if data.employee_type_id is not None:
            req.employee_type_id = data.employee_type_id
        if data.level_id is not None:
            req.level_id = data.level_id
        if data.service_id is not None:
            req.service_id = data.service_id
        if data.required_count is not None:
            req.required_count = data.required_count
        if data.fiscal_year is not None:
            req.fiscal_year = data.fiscal_year
        req = await self.repo.update(req)
        return self._to_response(req)

    async def delete(self, req_id: int, user: User) -> dict:
        req = await self.repo.get_by_id(req_id)
        if not req:
            raise NotFoundException(detail="Required employee entry not found")
        AccessControlService.enforce_department_access(user, req.department_ward_id)
        await self.repo.delete(req)
        return {"message": "Required employee entry has been deleted"}

    async def get_comparison(self, user: User) -> list[RequiredVsCurrentResponse]:
        dept_ids = AccessControlService.get_accessible_department_ids(user)
        dept_filter = dept_ids[0] if dept_ids else None
        reqs = await self.repo.get_all(department_ward_id=dept_filter)
        result = []
        for r in reqs:
            current = await self.emp_repo.count_by_department(r.department_ward_id)
            result.append(RequiredVsCurrentResponse(
                department_ward_id=r.department_ward_id,
                department_ward_name=r.department_ward.name if r.department_ward else "",
                employee_type_name=r.employee_type.name if r.employee_type else None,
                level_name=r.level.name if r.level else None,
                service_name=r.service.name if r.service else None,
                required_count=r.required_count, current_count=current,
                difference=current - r.required_count,
            ))
        return result
