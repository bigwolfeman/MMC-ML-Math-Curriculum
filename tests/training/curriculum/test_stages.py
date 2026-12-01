#!/usr/bin/env python3
"""
Tests for stage parsing and comparison utilities.

These functions live in src/train_olympiad.py (a script, not a module), so they
are imported directly from their underlying dependencies. The three functions
under test — parse_stage_id, stage_to_numeric, stage_reached_end — are defined
at module level in train_olympiad.py and depend only on:

    - olympiad_data.curriculum.stages.SUBSTAGE_CONFIGS
    - olympiad_data.curriculum.stages.LEGACY_STAGE_MAP

The functions are copied verbatim here (see _parse_stage_id, _stage_to_numeric,
_stage_reached_end) so we test the exact logic without importing the full 4000+
line training script. The docstring on each copy documents which source lines
it mirrors.

If parse_stage_id / stage_to_numeric / stage_reached_end are ever extracted
to a proper importable module, update the imports below and remove the copies.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Make src/ importable regardless of how pytest is invoked
# ---------------------------------------------------------------------------
_SRC = Path(__file__).parent.parent.parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS, LEGACY_STAGE_MAP
from olympiad_data.curriculum.state import StageId

# ---------------------------------------------------------------------------
# Local copies of the functions under test (mirroring train_olympiad.py ~365-489)
# These are tested rather than the original to avoid importing the full script.
# ---------------------------------------------------------------------------


def _parse_stage_id(stage_str: str) -> StageId:
    """
    Mirrors parse_stage_id() from train_olympiad.py lines ~365-401.

    Parses a stage string into int (for pure integer stages) or str (for
    sub-stages and decimal notation).
    """
    if stage_str.isdigit():
        return int(stage_str)
    # Decimal substage format: "2.10", "2.10.3", "2.16.1"
    if "." in stage_str:
        parts = stage_str.split(".")
        if all(p.isdigit() for p in parts) and len(parts) in (2, 3):
            return stage_str
    # Valid sub-stage key in config (includes "overfit-*" variants)
    if stage_str in SUBSTAGE_CONFIGS:
        return stage_str
    # Legacy letter-based ID ("2a" -> "2.1")
    if stage_str in LEGACY_STAGE_MAP:
        return LEGACY_STAGE_MAP[stage_str]
    # Last-resort: parse as int
    try:
        return int(stage_str)
    except ValueError:
        valid_substages = sorted(SUBSTAGE_CONFIGS.keys())[:5]
        valid_letters = sorted(LEGACY_STAGE_MAP.keys())[:5]
        raise ValueError(
            f"Invalid stage format: {stage_str}. "
            f"Expected int (1-18), decimal sub-stage (2.10, 2.10.3, 2.16.1), "
            f"letter sub-stage ({', '.join(valid_substages)}...), "
            f"or letter ID ({', '.join(valid_letters)}...)"
        )


def _stage_to_numeric(stage: StageId) -> float:
    """
    Mirrors stage_to_numeric() from train_olympiad.py lines ~404-469.

    Converts any stage identifier to a float for ordering comparisons.
    """
    if isinstance(stage, int):
        return float(stage)
    if isinstance(stage, str):
        if "." in stage:
            parts = stage.split(".")
            if len(parts) == 2:
                try:
                    parent = int(parts[0])
                    substage = int(parts[1])
                    return parent + (substage * 0.01)
                except ValueError:
                    pass
            elif len(parts) == 3:
                try:
                    parent = int(parts[0])
                    substage = int(parts[1])
                    subsubstage = int(parts[2])
                    return parent + (substage * 0.01) + (subsubstage * 0.0001)
                except ValueError:
                    pass
        if stage in SUBSTAGE_CONFIGS:
            config = SUBSTAGE_CONFIGS[stage]
            parent = config.parent_stage
            suffix = stage[len(str(parent)):]
            if len(suffix) == 1:
                offset = ord(suffix) - ord("a") + 1
            elif len(suffix) == 2 and suffix[0] == "z":
                offset = 26 + (ord(suffix[1]) - ord("a") + 1)
            else:
                offset = 1
            return parent + (offset * 0.01)
        try:
            return float(int(stage))
        except ValueError:
            pass
    return 1.0


def _stage_reached_end(current: StageId, end: StageId) -> bool:
    """
    Mirrors stage_reached_end() from train_olympiad.py lines ~472-489.

    Returns True when current >= end (end stage is an exclusive boundary).
    """
    return _stage_to_numeric(current) >= _stage_to_numeric(end)


# ===========================================================================
# Tests: parse_stage_id
# ===========================================================================


class TestParseStageId:
    """Tests for the stage string parser."""

    def test_parse_integer_stage(self):
        """Pure digit strings must return an int, not a str."""
        result = _parse_stage_id("3")
        assert result == 3
        assert isinstance(result, int)

    def test_parse_single_digit_stage(self):
        """Single-digit strings return ints."""
        assert _parse_stage_id("1") == 1
        assert _parse_stage_id("0") == 0

    def test_parse_multi_digit_stage(self):
        """Multi-digit integer strings (no dot) return ints."""
        result = _parse_stage_id("12")
        assert result == 12
        assert isinstance(result, int)

    def test_parse_decimal_substage(self):
        """Two-part decimal stages (e.g. '2.10') must return the original string."""
        result = _parse_stage_id("2.10")
        assert result == "2.10"
        assert isinstance(result, str)

    def test_parse_decimal_substage_single_digit(self):
        """'2.1' is a valid two-part decimal stage."""
        result = _parse_stage_id("2.1")
        assert result == "2.1"
        assert isinstance(result, str)

    def test_parse_triple_decimal(self):
        """Three-part decimal stages (e.g. '2.10.3') must return the string as-is."""
        result = _parse_stage_id("2.10.3")
        assert result == "2.10.3"
        assert isinstance(result, str)

    def test_parse_triple_decimal_variant(self):
        """'2.16.1' is another valid three-part decimal stage."""
        result = _parse_stage_id("2.16.1")
        assert result == "2.16.1"
        assert isinstance(result, str)

    def test_parse_legacy_letter_2a(self):
        """'2a' is in LEGACY_STAGE_MAP and must map to '2.1'."""
        assert LEGACY_STAGE_MAP.get("2a") == "2.1", (
            "LEGACY_STAGE_MAP entry changed — update this test"
        )
        result = _parse_stage_id("2a")
        assert result == "2.1"

    def test_parse_legacy_letter_3b(self):
        """'3b' maps to '3.2' per LEGACY_STAGE_MAP."""
        expected = LEGACY_STAGE_MAP.get("3b")
        assert expected is not None, "'3b' missing from LEGACY_STAGE_MAP"
        result = _parse_stage_id("3b")
        assert result == expected

    def test_parse_legacy_letter_maps_to_string(self):
        """Every legacy letter lookup must return a str, not an int."""
        for letter_key in list(LEGACY_STAGE_MAP.keys())[:5]:
            result = _parse_stage_id(letter_key)
            assert isinstance(result, str), (
                f"Expected str for legacy key '{letter_key}', got {type(result)}"
            )

    def test_parse_invalid_raises(self):
        """Strings that are not valid stage identifiers must raise ValueError."""
        with pytest.raises(ValueError, match="Invalid stage format"):
            _parse_stage_id("invalid")

    def test_parse_invalid_word_raises(self):
        """Plain words are not valid stage identifiers."""
        with pytest.raises(ValueError):
            _parse_stage_id("stage2")

    def test_parse_negative_falls_through_to_int(self):
        """
        Negative number strings fall through to the final int() attempt.

        '-1'.isdigit() is False, so the fast path is skipped, but int('-1')
        succeeds in the last-resort fallback. The function therefore returns
        the integer -1 rather than raising. This documents the existing
        behavior — negative stages are technically parseable.
        """
        result = _parse_stage_id("-1")
        assert result == -1
        assert isinstance(result, int)

    def test_parse_empty_raises(self):
        """Empty string must raise ValueError."""
        with pytest.raises(ValueError):
            _parse_stage_id("")


# ===========================================================================
# Tests: stage_to_numeric
# ===========================================================================


class TestStageToNumeric:
    """Tests for numeric ordering of stage identifiers."""

    def test_integer_stage_to_numeric(self):
        """Integer stages convert to their float equivalent."""
        assert _stage_to_numeric(1) == 1.0
        assert _stage_to_numeric(3) == 3.0
        assert _stage_to_numeric(12) == 12.0

    def test_stage_to_numeric_ordering_cross_stage(self):
        """
        Verify cross-stage ordering: 1 < 2.1 < 2.2 < 2.10 < 3

        This is the most important ordering property — substages must sort
        between their parent integer boundaries.
        """
        assert _stage_to_numeric(1) < _stage_to_numeric("2.1")
        assert _stage_to_numeric("2.1") < _stage_to_numeric("2.2")
        assert _stage_to_numeric("2.2") < _stage_to_numeric("2.10")
        assert _stage_to_numeric("2.10") < _stage_to_numeric(3)

    def test_stage_to_numeric_substage_ordering(self):
        """
        Verify sub-substage ordering: 2.10.1 < 2.10.2 < 2.10.3

        Sub-substages must sort strictly between their parent substage boundary
        and the next substage.
        """
        n_101 = _stage_to_numeric("2.10.1")
        n_102 = _stage_to_numeric("2.10.2")
        n_103 = _stage_to_numeric("2.10.3")
        assert n_101 < n_102 < n_103

    def test_subsubstage_below_next_substage(self):
        """2.10.3 must be numerically less than 2.11."""
        assert _stage_to_numeric("2.10.3") < _stage_to_numeric("2.11")

    def test_subsubstage_above_parent(self):
        """2.10.1 must be numerically greater than 2.10 (the parent)."""
        assert _stage_to_numeric("2.10.1") > _stage_to_numeric("2.10")

    def test_extended_ordering_sequence(self):
        """Full sequence ordering check across a wide span of stages."""
        stages = [1, "2.1", "2.5", "2.10", "2.10.1", "2.10.2", "2.10.3", "2.11", 3]
        numerics = [_stage_to_numeric(s) for s in stages]
        assert numerics == sorted(numerics), (
            f"Stage ordering violated: {list(zip(stages, numerics))}"
        )


# ===========================================================================
# Tests: stage_reached_end
# ===========================================================================


class TestStageReachedEnd:
    """Tests for the end-of-stage boundary check."""

    def test_stage_reached_end_true_integer(self):
        """
        current=3, end=2 → True.
        Stage 3 has already passed the boundary of stage 2.
        """
        assert _stage_reached_end(3, 2) is True

    def test_stage_reached_end_false_integer(self):
        """
        current=1, end=3 → False.
        Stage 1 has not yet reached stage 3.
        """
        assert _stage_reached_end(1, 3) is False

    def test_stage_reached_end_equal(self):
        """
        current==end → True.
        The end stage is reached (boundary is inclusive on the 'reached' side).
        Matches the >= comparison in the implementation.
        """
        assert _stage_reached_end(3, 3) is True

    def test_stage_reached_end_substage_before_boundary(self):
        """
        current='2.10', end=3 → False.
        Substage 2.10 is still within stage 2, not at stage 3 boundary.
        """
        assert _stage_reached_end("2.10", 3) is False

    def test_stage_reached_end_substage_at_boundary(self):
        """
        current=3, end='2.10' → True.
        Integer stage 3 > substage 2.10, so the boundary is passed.
        """
        assert _stage_reached_end(3, "2.10") is True

    def test_stage_reached_end_subsubstage_ordering(self):
        """
        2.10.2 has not reached 2.10.3 but has passed 2.10.1.
        """
        assert _stage_reached_end("2.10.2", "2.10.3") is False
        assert _stage_reached_end("2.10.2", "2.10.1") is True
