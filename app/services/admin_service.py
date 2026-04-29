"""Admin service — handles admin account management (superadmin only)."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.password import hash_password
from app.core.exceptions import (
    BadRequestException,
    ConflictException,
    NotFoundException,
)
from app.enums.user_role_enum import UserRole
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.repositories.admin_repository import AdminRepository
from app.repositories.department_ward_repository import DepartmentWardRepository
from app.repositories.employee_repository import EmployeeRepository
from app.schemas.admin_schema import (
    AdminCreate,
    AdminUpdate,
    AdminResponse,
    AdminListResponse,
    AdminResetPasswordRequest,
)


class AdminService:
    """Handles admin account CRUD operations."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repo = UserRepository(db)
        self.admin_repo = AdminRepository(db)
        self.dept_repo = DepartmentWardRepository(db)
        self.employee_repo = EmployeeRepository(db)

    def _to_response(self, user: User) -> AdminResponse:
        """Convert a User model to AdminResponse schema."""
        return AdminResponse(
            id=user.id,
            email=user.email,
            role=user.role,
            is_active=user.is_active,
            emp_id=user.emp_id,
            department_ward_id=user.department_ward_id,
            department_ward_name=user.department_ward.name if user.department_ward else None,
            department_ward_type=user.department_ward.type if user.department_ward else None,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )

    async def create_admin(self, data: AdminCreate) -> AdminResponse:
        """Create a new admin account for a department/ward."""
        # Check if email already exists
        existing_user = await self.user_repo.get_by_email(data.email)
        if existing_user:
            raise ConflictException(detail="A user with this email already exists")

        # Check if emp_id already exists
        if data.emp_id:
            existing_emp = await self.user_repo.get_by_emp_id(data.emp_id)
            if existing_emp:
                raise ConflictException(detail="A user with this employee ID already exists")

        # Check if department exists
        dept = await self.dept_repo.get_by_id(data.department_ward_id)
        if not dept:
            raise NotFoundException(detail="Department/ward not found")

        # Check if department already has an active admin
        existing_admin = await self.admin_repo.get_active_admin_for_department(
            data.department_ward_id
        )
        if existing_admin:
            raise ConflictException(
                detail=f"Department/ward '{dept.name}' already has an active admin: {existing_admin.email}"
            )

        # Create admin user
        admin = User(
            email=data.email,
            password_hash=hash_password(data.password),
            role=UserRole.ADMIN.value,
            is_active=True,
            emp_id=data.emp_id,
            department_ward_id=data.department_ward_id,
        )
        admin = await self.user_repo.create(admin)

        return self._to_response(admin)

    async def get_all_admins(self) -> AdminListResponse:
        """Get all admin users."""
        admins = await self.admin_repo.get_all_admins()
        return AdminListResponse(
            admins=[self._to_response(a) for a in admins],
            total=len(admins),
        )

    async def get_admin_by_id(self, admin_id: int) -> AdminResponse:
        """Get an admin by ID."""
        admin = await self.admin_repo.get_admin_by_id(admin_id)
        if not admin:
            raise NotFoundException(detail="Admin not found")
        return self._to_response(admin)

    async def update_admin(self, admin_id: int, data: AdminUpdate) -> AdminResponse:
        """Update an admin's details."""
        admin = await self.admin_repo.get_admin_by_id(admin_id)
        if not admin:
            raise NotFoundException(detail="Admin not found")

        if data.email is not None and data.email != admin.email:
            existing = await self.user_repo.get_by_email(data.email)
            if existing:
                raise ConflictException(detail="A user with this email already exists")
            admin.email = data.email

        if data.emp_id is not None and data.emp_id != admin.emp_id:
            existing = await self.user_repo.get_by_emp_id(data.emp_id)
            if existing:
                raise ConflictException(detail="A user with this employee ID already exists")
            admin.emp_id = data.emp_id

        if data.department_ward_id is not None and data.department_ward_id != admin.department_ward_id:
            dept = await self.dept_repo.get_by_id(data.department_ward_id)
            if not dept:
                raise NotFoundException(detail="Department/ward not found")
            existing_admin = await self.admin_repo.get_active_admin_for_department(
                data.department_ward_id
            )
            if existing_admin and existing_admin.id != admin_id:
                raise ConflictException(
                    detail=f"Department/ward '{dept.name}' already has an active admin"
                )
            admin.department_ward_id = data.department_ward_id

        admin = await self.user_repo.update(admin)
        return self._to_response(admin)

    async def deactivate_admin(self, admin_id: int) -> AdminResponse:
        """Deactivate an admin account."""
        admin = await self.admin_repo.get_admin_by_id(admin_id)
        if not admin:
            raise NotFoundException(detail="Admin not found")

        admin.is_active = False
        admin = await self.user_repo.update(admin)
        return self._to_response(admin)

    async def activate_admin(self, admin_id: int) -> AdminResponse:
        """Activate an admin account."""
        admin = await self.admin_repo.get_admin_by_id(admin_id)
        if not admin:
            raise NotFoundException(detail="Admin not found")

        # Check if department already has another active admin
        if admin.department_ward_id:
            existing_admin = await self.admin_repo.get_active_admin_for_department(
                admin.department_ward_id
            )
            if existing_admin and existing_admin.id != admin_id:
                raise ConflictException(
                    detail="This department/ward already has an active admin"
                )

        admin.is_active = True
        admin = await self.user_repo.update(admin)
        return self._to_response(admin)

    async def reset_password(
        self, admin_id: int, data: AdminResetPasswordRequest
    ) -> dict:
        """Reset an admin's password."""
        admin = await self.admin_repo.get_admin_by_id(admin_id)
        if not admin:
            raise NotFoundException(detail="Admin not found")

        admin.password_hash = hash_password(data.new_password)
        await self.user_repo.update(admin)

        return {"message": f"Password for admin '{admin.email}' has been reset"}

    async def get_admin_employees(self, admin_id: int):
        """Get all employees under an admin's department."""
        admin = await self.admin_repo.get_admin_by_id(admin_id)
        if not admin:
            raise NotFoundException(detail="Admin not found")

        if not admin.department_ward_id:
            raise BadRequestException(detail="Admin has no assigned department/ward")

        employees = await self.employee_repo.get_by_department(admin.department_ward_id)
        return employees
