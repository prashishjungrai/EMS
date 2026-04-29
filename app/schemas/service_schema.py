"""Service schemas."""

from datetime import datetime
from pydantic import BaseModel


class ServiceCreate(BaseModel):
    """Create a new service."""
    name: str
    description: str | None = None


class ServiceUpdate(BaseModel):
    """Update a service."""
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None


class ServiceResponse(BaseModel):
    """Service details response."""
    id: int
    name: str
    description: str | None = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ServiceListResponse(BaseModel):
    """List of services."""
    services: list[ServiceResponse]
    total: int
