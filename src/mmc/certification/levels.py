"""Certification levels for generated curriculum data."""

from __future__ import annotations

try:
    from enum import StrEnum
except ImportError:
    from strenum import StrEnum  # type: ignore[no-redef]


class CertificationLevel(StrEnum):
    """Ordered certification levels for generated problems."""

    C0_SHAPE_VALID = "C0_shape_valid"
    C1_ANSWER_ORACLE = "C1_answer_oracle"
    C2_PROOF_LEAF = "C2_proof_leaf"
    C3_PROOF_ASSEMBLY = "C3_proof_assembly"
    C4_KERNEL_CHECKED = "C4_kernel_checked"


_LEVEL_RANK: dict[CertificationLevel, int] = {
    CertificationLevel.C0_SHAPE_VALID: 0,
    CertificationLevel.C1_ANSWER_ORACLE: 1,
    CertificationLevel.C2_PROOF_LEAF: 2,
    CertificationLevel.C3_PROOF_ASSEMBLY: 3,
    CertificationLevel.C4_KERNEL_CHECKED: 4,
}


def parse_certification_level(value: CertificationLevel | str) -> CertificationLevel:
    """Normalize a certification level from enum, exact value, or short name."""

    if isinstance(value, CertificationLevel):
        return value
    normalized = value.strip()
    for level in CertificationLevel:
        if normalized == level.value or normalized == level.name:
            return level
        if normalized.upper() == level.name.split("_", 1)[0]:
            return level
    raise ValueError(f"unknown certification level {value!r}")


def level_rank(level: CertificationLevel | str) -> int:
    """Return the numeric rank for level comparison."""

    return _LEVEL_RANK[parse_certification_level(level)]


def level_at_least(
    achieved: CertificationLevel | str,
    required: CertificationLevel | str,
) -> bool:
    """Whether ``achieved`` satisfies ``required``."""

    return level_rank(achieved) >= level_rank(required)


def min_level(
    left: CertificationLevel | str,
    right: CertificationLevel | str,
) -> CertificationLevel:
    """Return the stricter of two levels."""

    left_level = parse_certification_level(left)
    right_level = parse_certification_level(right)
    return left_level if level_rank(left_level) >= level_rank(right_level) else right_level

