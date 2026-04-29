"""Organization type enumeration."""

import enum


class OrgType(str, enum.Enum):
    """Types of organizational units."""

    DEPARTMENT = "department"
    WARD = "ward"
