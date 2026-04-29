"""Role-based permission checks used as FastAPI dependencies."""

from fastapi import Depends

from app.enums.user_role_enum import UserRole
from app.core.exceptions import ForbiddenException


def require_role(*allowed_roles: UserRole):
    """
    Factory that returns a dependency which checks if the current user
    has one of the allowed roles.

    Usage in a router:
        @router.get("/admins", dependencies=[Depends(require_role(UserRole.SUPERADMIN))])
    """

    def _check_role(current_user=Depends(_get_current_user_stub)):
        if current_user.role not in [r.value for r in allowed_roles]:
            raise ForbiddenException(
                detail=f"This action requires one of the following roles: {', '.join(r.value for r in allowed_roles)}"
            )
        return current_user

    return _check_role


def _get_current_user_stub():
    """
    Placeholder — replaced by the real `get_current_active_user` dependency
    in `dependencies.py`. This exists so the module can be imported without
    circular dependencies during initial scaffolding.
    """
    raise NotImplementedError(
        "This stub should never be called directly. "
        "Use the real dependency from dependencies.py."
    )
