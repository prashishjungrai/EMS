"""User role enumeration."""

import enum


class UserRole(str, enum.Enum):
    """Roles available in the system."""

    SUPERADMIN = "superadmin"
    ADMIN = "admin"
