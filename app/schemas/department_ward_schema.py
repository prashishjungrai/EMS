"""Department/Ward schemas."""

from datetime import datetime
from pydantic import BaseModel


class DepartmentWardCreate(BaseModel):
    """Create a new department or ward."""
    name: str
    type: str  # "department" or "ward"
    description: str | None = None


class DepartmentWardUpdate(BaseModel):
    """Update a department or ward."""
    name: str | None = None
    type: str | None = None
    description: str | None = None
    is_active: bool | None = None


class DepartmentWardResponse(BaseModel):
    """Department/ward details response."""
    id: int
    name: str
    type: str
    description: str | None = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DepartmentWardListResponse(BaseModel):
    """List of departments/wards."""
    departments_wards: list[DepartmentWardResponse]
    total: int
