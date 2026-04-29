"""Models package — import all models here for Alembic auto-discovery."""

from app.models.user import User
from app.models.department_ward import DepartmentWard
from app.models.employee import Employee
from app.models.service import Service
from app.models.level import Level
from app.models.employee_type import EmployeeType
from app.models.required_employee import RequiredEmployee

__all__ = [
    "User",
    "DepartmentWard",
    "Employee",
    "Service",
    "Level",
    "EmployeeType",
    "RequiredEmployee",
]
