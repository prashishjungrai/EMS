"""Level schemas."""

from datetime import datetime
from pydantic import BaseModel


class LevelCreate(BaseModel):
    """Create a new level."""
    name: str
    description: str | None = None
    rank_order: int | None = None


class LevelUpdate(BaseModel):
    """Update a level."""
    name: str | None = None
    description: str | None = None
    rank_order: int | None = None
    is_active: bool | None = None


class LevelResponse(BaseModel):
    """Level details response."""
    id: int
    name: str
    description: str | None = None
    rank_order: int | None = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LevelListResponse(BaseModel):
    """List of levels."""
    levels: list[LevelResponse]
    total: int
