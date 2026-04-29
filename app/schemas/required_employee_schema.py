"""Required Employee schemas."""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field


FiscalYearStr = Annotated[str, Field(pattern=r"^\d{4}/\d{2}$")]


class RequiredEmployeeCreate(BaseModel):
    """Create a required employee entry."""
    department_ward_id: int
    employee_type_id: int | None = None
    level_id: int | None = None
    service_id: int | None = None
    required_count: int = Field(ge=0)
    fiscal_year: FiscalYearStr | None = None


class RequiredEmployeeUpdate(BaseModel):
    """Update a required employee entry."""
    employee_type_id: int | None = None
    level_id: int | None = None
    service_id: int | None = None
    required_count: int | None = Field(default=None, ge=0)
    fiscal_year: FiscalYearStr | None = None


class RequiredEmployeeResponse(BaseModel):
    """Required employee details response."""
    id: int
    department_ward_id: int
    department_ward_name: str | None = None
    employee_type_id: int | None = None
    employee_type_name: str | None = None
    level_id: int | None = None
    level_name: str | None = None
    service_id: int | None = None
    service_name: str | None = None
    required_count: int
    fiscal_year: str | None = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RequiredEmployeeListResponse(BaseModel):
    """List of required employees."""
    required_employees: list[RequiredEmployeeResponse]
    total: int


class RequiredVsCurrentResponse(BaseModel):
    """Required vs current employee comparison."""
    department_ward_id: int
    department_ward_name: str
    employee_type_name: str | None = None
    level_name: str | None = None
    service_name: str | None = None
    fiscal_year: str | None = None
    required_count: int
    current_count: int
    difference: int
