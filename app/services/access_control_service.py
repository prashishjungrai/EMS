"""Access control service — enforces department-based restrictions."""

from app.core.exceptions import ForbiddenException
from app.enums.user_role_enum import UserRole
from app.models.user import User


class AccessControlService:
    """
    Central access control logic.
    Enforces department-scoped restrictions for admin users.
    """

    @staticmethod
    def enforce_department_access(user: User, department_ward_id: int) -> None:
        """
        Raises ForbiddenException if an admin tries to access a department
        that is not their own. Superadmin has unrestricted access.
        """
        if user.role == UserRole.SUPERADMIN.value:
            return  # Superadmin can access everything

        if user.department_ward_id != department_ward_id:
            raise ForbiddenException(
                detail="You do not have access to this department/ward"
            )

    @staticmethod
    def get_accessible_department_ids(user: User) -> list[int] | None:
        """
        Returns the list of department IDs the user can access.
        - Superadmin: returns None (meaning ALL departments)
        - Admin: returns [their own department_ward_id]
        """
        if user.role == UserRole.SUPERADMIN.value:
            return None  # None = all departments
        return [user.department_ward_id]

    @staticmethod
    def is_superadmin(user: User) -> bool:
        """Check if user is superadmin."""
        return user.role == UserRole.SUPERADMIN.value

    @staticmethod
    def get_employee_department_id(user: User, requested_dept_id: int | None) -> int:
        """
        Determine the department_ward_id for a new employee.
        - Admin: always uses their own department (ignores requested_dept_id)
        - Superadmin: uses the requested_dept_id (required)
        """
        if user.role == UserRole.SUPERADMIN.value:
            if requested_dept_id is None:
                raise ForbiddenException(
                    detail="Superadmin must specify department_ward_id when creating an employee"
                )
            return requested_dept_id

        # Admin — always use their own department
        return user.department_ward_id
