"""Shared constants for curriculum data generation."""

DEFAULT_GENERATION_DIFFICULTY: float = 1.0


def normalize_generation_difficulty(_: object = None) -> float:
    """Return the frozen runtime generation difficulty.

    The argument is accepted for backwards-compatible call sites that still
    pass a legacy difficulty value.
    """
    return DEFAULT_GENERATION_DIFFICULTY


__all__ = ["DEFAULT_GENERATION_DIFFICULTY", "normalize_generation_difficulty"]
