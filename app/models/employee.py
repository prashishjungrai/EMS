"""Employee model — the core employee record."""

from datetime import date, datetime, timezone

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Employee(Base):
    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    emp_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    first_name: Mapped[str] = mapped_column(String(255), nullable=False)
    last_name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    joining_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    retirement_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(
        String(20), default="active", server_default=text("'active'"), nullable=False
    )  # "active", "retired", "transferred", "deleted"

    # Foreign keys
    department_ward_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("department_wards.id"), nullable=False
    )
    level_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("levels.id"), nullable=True
    )
    service_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("services.id"), nullable=True
    )
    employee_type_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("employee_types.id"), nullable=True
    )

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
    department_ward = relationship("DepartmentWard", back_populates="employees", lazy="selectin")
    level = relationship("Level", back_populates="employees", lazy="selectin")
    service = relationship("Service", back_populates="employees", lazy="selectin")
    employee_type = relationship("EmployeeType", back_populates="employees", lazy="selectin")

    def __repr__(self) -> str:
        return f"<Employee(id={self.id}, emp_id='{self.emp_id}', name='{self.first_name} {self.last_name}')>"
