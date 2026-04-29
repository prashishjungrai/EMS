"""Fiscal year enumeration."""

import enum


class FiscalYear(str, enum.Enum):
    """Nepali fiscal years (Bikram Sambat)."""

    FY_2080_81 = "2080/81"
    FY_2081_82 = "2081/82"
    FY_2082_83 = "2082/83"
    FY_2083_84 = "2083/84"
    FY_2084_85 = "2084/85"
    FY_2085_86 = "2085/86"
    FY_2086_87 = "2086/87"
    FY_2087_88 = "2087/88"
    FY_2088_89 = "2088/89"
    FY_2089_90 = "2089/90"
