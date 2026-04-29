"""DepartmentWard model — represents a department or ward."""

from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class DepartmentWard(Base):
    __tablename__ = "department_wards"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    type: Mapped[str] = mapped_column(String(20), nullable=False)  # "department" or "ward"
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("true"))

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
    users = relationship("User", back_populates="department_ward", lazy="selectin")
    employees = relationship("Employee", back_populates="department_ward", lazy="selectin")
    required_employees = relationship(
        "RequiredEmployee", back_populates="department_ward", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<DepartmentWard(id={self.id}, name='{self.name}', type='{self.type}')>"
