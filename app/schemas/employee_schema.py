"""Employee schemas."""

from datetime import date, datetime
from pydantic import BaseModel, EmailStr


class EmployeeCreate(BaseModel):
    """Create a new employee."""
    emp_id: str
    first_name: str
    last_name: str
    email: EmailStr | None = None
    phone: str | None = None
    joining_date: date | None = None
    retirement_date: date | None = None
    status: str = "active"
    department_ward_id: int | None = None  # Required for superadmin, auto-set for admin
    level_id: int | None = None
    service_id: int | None = None
    employee_type_id: int | None = None


class EmployeeUpdate(BaseModel):
    """Update an employee."""
    first_name: str | None = None
    last_name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    joining_date: date | None = None
    retirement_date: date | None = None
    status: str | None = None
    department_ward_id: int | None = None
    level_id: int | None = None
    service_id: int | None = None
    employee_type_id: int | None = None


class EmployeeResponse(BaseModel):
    """Employee details response."""
    id: int
    emp_id: str
    first_name: str
    last_name: str
    email: str | None = None
    phone: str | None = None
    joining_date: date | None = None
    retirement_date: date | None = None
    status: str
    department_ward_id: int
    department_ward_name: str | None = None
    department_ward_type: str | None = None
    level_id: int | None = None
    level_name: str | None = None
    service_id: int | None = None
    service_name: str | None = None
    employee_type_id: int | None = None
    employee_type_name: str | None = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class EmployeeListResponse(BaseModel):
    """Paginated list of employees."""
    employees: list[EmployeeResponse]
    total: int
    page: int
    per_page: int
