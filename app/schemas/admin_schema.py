"""Admin management schemas."""

from datetime import datetime
from pydantic import BaseModel, EmailStr


class AdminCreate(BaseModel):
    """Create a new admin account."""
    email: EmailStr
    password: str
    emp_id: str | None = None
    department_ward_id: int


class AdminUpdate(BaseModel):
    """Update an admin account."""
    email: EmailStr | None = None
    emp_id: str | None = None
    department_ward_id: int | None = None


class AdminResponse(BaseModel):
    """Admin details response."""
    id: int
    email: EmailStr
    role: str
    is_active: bool
    emp_id: str | None = None
    department_ward_id: int | None = None
    department_ward_name: str | None = None
    department_ward_type: str | None = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AdminListResponse(BaseModel):
    """List of admins response."""
    admins: list[AdminResponse]
    total: int


class AdminResetPasswordRequest(BaseModel):
    """Reset an admin's password (superadmin only)."""
    new_password: str
