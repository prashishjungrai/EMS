"""Employee Type schemas."""

from datetime import datetime
from pydantic import BaseModel


class EmployeeTypeCreate(BaseModel):
    """Create a new employee type."""
    name: str
    description: str | None = None


class EmployeeTypeUpdate(BaseModel):
    """Update an employee type."""
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None


class EmployeeTypeResponse(BaseModel):
    """Employee type details response."""
    id: int
    name: str
    description: str | None = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class EmployeeTypeListResponse(BaseModel):
    """List of employee types."""
    employee_types: list[EmployeeTypeResponse]
    total: int
