"""Department/Ward service — business logic for departments and wards."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, NotFoundException
from app.enums.org_type_enum import OrgType
from app.models.department_ward import DepartmentWard
from app.repositories.department_ward_repository import DepartmentWardRepository
from app.schemas.department_ward_schema import (
    DepartmentWardCreate,
    DepartmentWardUpdate,
    DepartmentWardResponse,
    DepartmentWardListResponse,
)


class DepartmentWardService:
    """Handles department/ward business logic."""

    def __init__(self, db: AsyncSession):
        self.dept_repo = DepartmentWardRepository(db)

    def _to_response(self, dept: DepartmentWard) -> DepartmentWardResponse:
        return DepartmentWardResponse(
            id=dept.id,
            name=dept.name,
            type=dept.type,
            description=dept.description,
            is_active=dept.is_active,
            created_at=dept.created_at,
            updated_at=dept.updated_at,
        )

    async def create(self, data: DepartmentWardCreate) -> DepartmentWardResponse:
        """Create a new department or ward."""
        # Validate type
        if data.type not in [OrgType.DEPARTMENT.value, OrgType.WARD.value]:
            from app.core.exceptions import BadRequestException
            raise BadRequestException(
                detail=f"Type must be '{OrgType.DEPARTMENT.value}' or '{OrgType.WARD.value}'"
            )

        # Check for duplicate name
        existing = await self.dept_repo.get_by_name(data.name)
        if existing:
            raise ConflictException(detail=f"A department/ward with name '{data.name}' already exists")

        dept = DepartmentWard(
            name=data.name,
            type=data.type,
            description=data.description,
        )
        dept = await self.dept_repo.create(dept)
        return self._to_response(dept)

    async def get_all(self) -> DepartmentWardListResponse:
        """Get all departments/wards."""
        depts = await self.dept_repo.get_all()
        return DepartmentWardListResponse(
            departments_wards=[self._to_response(d) for d in depts],
            total=len(depts),
        )

    async def get_by_id(self, dept_id: int) -> DepartmentWardResponse:
        """Get a department/ward by ID."""
        dept = await self.dept_repo.get_by_id(dept_id)
        if not dept:
            raise NotFoundException(detail="Department/ward not found")
        return self._to_response(dept)

    async def update(self, dept_id: int, data: DepartmentWardUpdate) -> DepartmentWardResponse:
        """Update a department/ward."""
        dept = await self.dept_repo.get_by_id(dept_id)
        if not dept:
            raise NotFoundException(detail="Department/ward not found")

        if data.name is not None and data.name != dept.name:
            existing = await self.dept_repo.get_by_name(data.name)
            if existing:
                raise ConflictException(detail=f"A department/ward with name '{data.name}' already exists")
            dept.name = data.name

        if data.type is not None:
            if data.type not in [OrgType.DEPARTMENT.value, OrgType.WARD.value]:
                from app.core.exceptions import BadRequestException
                raise BadRequestException(
                    detail=f"Type must be '{OrgType.DEPARTMENT.value}' or '{OrgType.WARD.value}'"
                )
            dept.type = data.type

        if data.description is not None:
            dept.description = data.description

        if data.is_active is not None:
            dept.is_active = data.is_active

        dept = await self.dept_repo.update(dept)
        return self._to_response(dept)

    async def delete(self, dept_id: int) -> dict:
        """Delete a department/ward."""
        dept = await self.dept_repo.get_by_id(dept_id)
        if not dept:
            raise NotFoundException(detail="Department/ward not found")

        await self.dept_repo.delete(dept)
        return {"message": f"Department/ward '{dept.name}' has been deactivated"}
