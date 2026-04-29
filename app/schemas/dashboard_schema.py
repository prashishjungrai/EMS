"""Dashboard schemas."""

from pydantic import BaseModel


class DepartmentEmployeeCount(BaseModel):
    """Employee count per department/ward."""
    department_ward_id: int
    department_ward_name: str
    department_ward_type: str
    employee_count: int


class DepartmentManager(BaseModel):
    """Manager of a department/ward."""
    department_ward_id: int
    department_ward_name: str
    department_ward_type: str
    manager_id: int | None = None
    manager_email: str | None = None
    manager_emp_id: str | None = None


class RequiredVsCurrentSummary(BaseModel):
    """Required vs current summary per department."""
    department_ward_id: int
    department_ward_name: str
    required_total: int
    current_total: int
    difference: int


class SuperadminDashboardResponse(BaseModel):
    """Superadmin dashboard data."""
    total_departments: int
    total_wards: int
    total_admins: int
    total_employees: int
    active_employees: int
    retired_employees: int
    employees_by_department: list[DepartmentEmployeeCount]
    manager_of_each_department: list[DepartmentManager]
    required_vs_current: list[RequiredVsCurrentSummary]


class AdminDashboardResponse(BaseModel):
    """Admin dashboard data (own department only)."""
    department_ward_id: int
    department_ward_name: str
    department_ward_type: str
    total_employees: int
    active_employees: int
    retired_employees: int
