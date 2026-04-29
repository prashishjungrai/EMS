"""RequiredEmployee model — tracks required employee counts per department."""

from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class RequiredEmployee(Base):
    __tablename__ = "required_employees"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    department_ward_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("department_wards.id"), nullable=False
    )
    employee_type_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("employee_types.id"), nullable=True
    )
    level_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("levels.id"), nullable=True
    )
    service_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("services.id"), nullable=True
    )

    required_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    fiscal_year: Mapped[str | None] = mapped_column(String(20), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    department_ward = relationship(
        "DepartmentWard", back_populates="required_employees", lazy="selectin"
    )
    employee_type = relationship(
        "EmployeeType", back_populates="required_employees", lazy="selectin"
    )
    level = relationship("Level", back_populates="required_employees", lazy="selectin")
    service = relationship("Service", back_populates="required_employees", lazy="selectin")

    def __repr__(self) -> str:
        return f"<RequiredEmployee(id={self.id}, dept={self.department_ward_id}, count={self.required_count})>"
