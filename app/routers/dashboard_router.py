"""Dashboard router — role-aware dashboard data."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BadRequestException
from app.dependencies import get_db, require_admin_or_superadmin
from app.enums.user_role_enum import UserRole
from app.models.user import User
from app.repositories.department_ward_repository import DepartmentWardRepository
from app.repositories.employee_repository import EmployeeRepository
from app.repositories.user_repository import UserRepository
from app.repositories.required_employee_repository import RequiredEmployeeRepository
from app.schemas.dashboard_schema import (
    SuperadminDashboardResponse, AdminDashboardResponse,
    DepartmentEmployeeCount, DepartmentManager, RequiredVsCurrentSummary,
)

router = APIRouter(prefix="/dashboard")


@router.get("")
async def get_dashboard(
    current_user: User = Depends(require_admin_or_superadmin),
    db: AsyncSession = Depends(get_db),
):
    """Return role-aware dashboard data."""
    if current_user.role == UserRole.SUPERADMIN.value:
        return await _superadmin_dashboard(db)
    else:
        return await _admin_dashboard(db, current_user)


async def _superadmin_dashboard(db: AsyncSession) -> SuperadminDashboardResponse:
    dept_repo = DepartmentWardRepository(db)
    emp_repo = EmployeeRepository(db)
    user_repo = UserRepository(db)
    req_repo = RequiredEmployeeRepository(db)

    total_depts = await dept_repo.count_by_type("department")
    total_wards = await dept_repo.count_by_type("ward")
    total_admins = await user_repo.get_admin_count()
    total_employees = await emp_repo.get_total_count()
    active_employees = await emp_repo.count_by_status("active")
    retired_employees = await emp_repo.count_by_status("retired")

    # Employees by department
    all_depts = await dept_repo.get_all(active_only=True)
    emp_by_dept = []
    managers = []
    req_vs_current = []

    for dept in all_depts:
        count = await emp_repo.count_by_department(dept.id)
        emp_by_dept.append(DepartmentEmployeeCount(
            department_ward_id=dept.id, department_ward_name=dept.name,
            department_ward_type=dept.type, employee_count=count,
        ))

        admin = await user_repo.get_active_admin_for_department(dept.id)
        managers.append(DepartmentManager(
            department_ward_id=dept.id, department_ward_name=dept.name,
            department_ward_type=dept.type,
            manager_id=admin.id if admin else None,
            manager_email=admin.email if admin else None,
            manager_emp_id=admin.emp_id if admin else None,
        ))

        required_total = await req_repo.get_total_required_for_department(dept.id)
        req_vs_current.append(RequiredVsCurrentSummary(
            department_ward_id=dept.id, department_ward_name=dept.name,
            required_total=required_total, current_total=count,
            difference=count - required_total,
        ))

    return SuperadminDashboardResponse(
        total_departments=total_depts, total_wards=total_wards,
        total_admins=total_admins, total_employees=total_employees,
        active_employees=active_employees, retired_employees=retired_employees,
        employees_by_department=emp_by_dept,
        manager_of_each_department=managers,
        required_vs_current=req_vs_current,
    )


async def _admin_dashboard(db: AsyncSession, user: User) -> AdminDashboardResponse:
    emp_repo = EmployeeRepository(db)
    dept_id = user.department_ward_id
    if dept_id is None or user.department_ward is None:
        raise BadRequestException(
            detail="Admin account is not assigned to a department/ward"
        )

    dept_name = user.department_ward.name if user.department_ward else ""
    dept_type = user.department_ward.type if user.department_ward else ""

    total = await emp_repo.count_by_department(dept_id)
    active = await emp_repo.count_by_department_and_status(dept_id, "active")
    retired = await emp_repo.count_by_department_and_status(dept_id, "retired")

    return AdminDashboardResponse(
        department_ward_id=dept_id, department_ward_name=dept_name,
        department_ward_type=dept_type,
        total_employees=total, active_employees=active, retired_employees=retired,
    )
