"""User schemas."""

from datetime import datetime
from pydantic import BaseModel, EmailStr


class UserResponse(BaseModel):
    """Public user response (used in lists and profile views)."""
    id: int
    email: EmailStr
    role: str
    is_active: bool
    emp_id: str | None = None
    department_ward_id: int | None = None
    department_ward_name: str | None = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserProfileResponse(BaseModel):
    """Current user profile response."""
    id: int
    email: EmailStr
    role: str
    is_active: bool
    emp_id: str | None = None
    department_ward_id: int | None = None
    department_ward_name: str | None = None

    class Config:
        from_attributes = True


class ChangePasswordRequest(BaseModel):
    """Change password request (superadmin only)."""
    current_password: str
    new_password: str
