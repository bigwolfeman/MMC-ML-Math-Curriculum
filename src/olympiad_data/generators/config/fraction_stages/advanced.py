"""
olympiad_data.generators.config.fraction_stages.advanced
========================================================

Advanced fraction stage configurations (3.12-3.14).

These stages cover comparison, multi-step operations, and conversion.

Stages:
    - 3.12: Fraction Comparison (denom 2-99)
    - 3.13: Multi-Step Fractions (denom 2-50) [DEPRECATED — use 3.13.1-3.13.4]
    - 3.13.1: Multi-Step 2-op add/sub only (chaining LCD)
    - 3.13.2: Multi-Step 2-op mixed ops (PEMDAS introduced)
    - 3.13.3: Multi-Step 3-op all operations
    - 3.13.4: Multi-Step 3-4 ops with parentheses
    - 3.14: Fraction to Decimal Conversion (denom 2-100)
"""

from __future__ import annotations

from olympiad_data.core.types import Domain
from olympiad_data.generators.config.types import (
    DifficultyTier,
    OperandShape,
    ShapeMatrix,
    StageConfig,
)

__all__ = [
    "FRACTION_COMPARISON_CONFIG",
    "FRACTION_MULTISTEP_CONFIG",           # 3.13 (deprecated — use 3.13.1-3.13.4)
    "FRACTION_MULTISTEP_2OP_ADDSUB_CONFIG",  # 3.13.1
    "FRACTION_MULTISTEP_2OP_MIXED_CONFIG",   # 3.13.2
    "FRACTION_MULTISTEP_3OP_CONFIG",         # 3.13.3
    "FRACTION_MULTISTEP_PARENS_CONFIG",      # 3.13.4
    "FRACTION_TO_DECIMAL_CONFIG",
]

# Highly-composite denominator pool for the multi-op stages (3.13.3/3.13.4).
# Drawing denominators from this set keeps chained LCDs small (lcm of any
# subset stays ≤ a few hundred), which — together with require_mul_or_div and
# the max_trace_chars reject gate — keeps 3-op traces under the 512-token model
# ceiling. Arbitrary-denominator coverage was already taught in single-op stages
# 3.7-3.12; these stages teach PEMDAS chaining, so composite denoms are on-target.
_FRIENDLY_DENOMS = (2, 3, 4, 5, 6, 8, 10, 12, 15)

# Char proxy for the trace-length reject gate. tokens ≈ 1.12·proxy − 19 (σ≈9,
# StarCoder2, calibrated 07-04-2026); 435 ⇒ ~470 tokens mean, ≤~490 at 3σ, which
# leaves headroom under 512 for a spun natural-language prompt.
_MULTISTEP_MAX_TRACE_CHARS = 435


# =============================================================================
# Stage 3.12: Fraction Comparison (denom 2-99)
# =============================================================================

FRACTION_COMPARISON_CONFIG = StageConfig(
    stage_id="3.12",
    domain=Domain.FRACTIONS,
    operation="fraction_comparison",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #/# vs #/# (e.g., 3/4 vs 5/7)
            OperandShape(1, 2),  # #/## vs #/## (e.g., 7/12 vs 5/18)
            OperandShape(2, 2),  # ##/## vs ##/## (e.g., 15/24 vs 21/36)
        ),
        is_commutative=False,  # Comparison order matters
        weights=(0.4, 0.4, 0.2),  # Balance between single and double digit denoms
    ),
    difficulty_tiers=(
        # Tier 1: Single-digit denominators (0.00-0.25)
        DifficultyTier(
            threshold=0.25,
            params={
                "denom_min": 2,
                "denom_max": 10,
                "comparison_ops": ["<", ">", "="],  # Basic comparisons
            },
        ),
        # Tier 2: Small 2-digit denominators (0.25-0.50)
        DifficultyTier(
            threshold=0.5,
            params={
                "denom_min": 5,
                "denom_max": 25,
                "comparison_ops": ["<", ">", "=", "!="],
            },
        ),
        # Tier 3: Medium 2-digit denominators (0.50-0.75)
        DifficultyTier(
            threshold=0.75,
            params={
                "denom_min": 10,
                "denom_max": 60,
                "comparison_ops": ["<", ">", "<=", ">=", "=", "!="],
            },
        ),
        # Tier 4: Full range (0.75-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 2,
                "denom_max": 99,
                "comparison_ops": ["<", ">", "<=", ">=", "=", "!="],
            },
        ),
    ),
    reasoning_strategy="fraction_cross_multiply",
    problem_type="fraction_comparison",
)


# =============================================================================
# Stage 3.13: Multi-Step Fractions (denom 2-50)  [DEPRECATED — see 3.13.1-3.13.4]
# =============================================================================
#
# LENGTH DISCIPLINE (D-13, 2026-08-01). The 07-04-2026 truncation repair gave
# `denom_pool` / `require_mul_or_div` / `max_trace_chars` to the four NEW
# substages and left this parent config alone, so 3.13 kept the exact operand
# space the repair had just removed: denom_max=50 with no pool, which makes a
# 3-op add/sub chain of pairwise-coprime denominators (lcm 17·23·36·32) render a
# 22-line trace with 6-digit numerators. Measured at difficulty 1.0 that was
# 56/400 draws over the 512-token ceiling, worst 639 — while 3.13.1-3.13.4 all
# sat at 383-426. That is why the earlier fix "did not hold": it never covered
# this stage. The stage is deprecated and excluded from `get_substage_order()`,
# so nothing trains on it today — but it is still a registered generator that
# `for_stage("3.13")` resolves and every audit harness samples, and a deprecated
# stage is not a licence to ship answerless traces.
#
# ONLY `max_trace_chars` is added. Denominator ranges, operator sets and the
# parentheses flag are untouched. Mirroring 3.13.4 (denom_max 12 +
# `_FRIENDLY_DENOMS` + `require_mul_or_div`) also fits, and was tried first
# because a candidate-pool filter applied before the rng picks is normally
# preferred over a reject-and-resample. Measured over 1,200 draws it was the
# WORSE trade — the pool is a cost-selected filter and cost is correlated with
# answer quality here, exactly the way the 16.11 repair discovered:
#
#   variant                      worst  >512  answers  entropy  modal  copy
#   baseline (no gate)             677   164     1195   10.220  0.25%  0.08%
#   _FRIENDLY_DENOMS, denom_max 12 429     0      711    9.081  1.08%  3.17%
#   max_trace_chars only           434     0     1195   10.220  0.25%  0.08%
#
# The pool costs 40% of the answer space and multiplies the answer-copies-a-
# question-literal rate by 40x (small coprime-free denominators make whole
# sub-expressions cancel), while the char gate leaves the answer distribution
# bit-identical to the unrepaired stage. Generator cost 70 -> 115 us/draw.
#
# The same measurement says `_FRIENDLY_DENOMS` is buying that answer-quality
# loss on the LIVE 3.13.3/3.13.4 as well. Not changed here: those stages are
# behind the frontier and the repair-queue policy is to file, not fix. Filed as
# a D-13 follow-up.
# =============================================================================

FRACTION_MULTISTEP_CONFIG = StageConfig(
    stage_id="3.13",
    domain=Domain.FRACTIONS,
    operation="fraction_multistep",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # Single-digit fractions (primary)
            OperandShape(1, 2),  # Mixed digit fractions
        ),
        is_commutative=False,  # PEMDAS order matters
        weights=(0.7, 0.3),
    ),
    difficulty_tiers=(
        # Tier 1: 2 operations, small denominators (0.00-0.25)
        DifficultyTier(
            threshold=0.25,
            params={
                "denom_min": 2,
                "denom_max": 10,
                "num_operations": 2,
                "operations": ["+", "-", "*"],  # Start without division
                "max_trace_chars": _MULTISTEP_MAX_TRACE_CHARS,
            },
        ),
        # Tier 2: 2 operations, medium denominators (0.25-0.50)
        DifficultyTier(
            threshold=0.5,
            params={
                "denom_min": 2,
                "denom_max": 20,
                "num_operations": 2,
                "operations": ["+", "-", "*", "/"],
                "max_trace_chars": _MULTISTEP_MAX_TRACE_CHARS,
            },
        ),
        # Tier 3: 3 operations (0.50-0.75)
        DifficultyTier(
            threshold=0.75,
            params={
                "denom_min": 2,
                "denom_max": 30,
                "num_operations": 3,
                "operations": ["+", "-", "*", "/"],
                "max_trace_chars": _MULTISTEP_MAX_TRACE_CHARS,
            },
        ),
        # Tier 4: 3-4 operations, full range (0.75-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 2,
                "denom_max": 50,
                "num_operations": 4,
                "operations": ["+", "-", "*", "/"],
                "allow_parentheses": True,
                "max_trace_chars": _MULTISTEP_MAX_TRACE_CHARS,
            },
        ),
    ),
    reasoning_strategy="fraction_pemdas",
    problem_type="fraction_multistep",
)


# =============================================================================
# Stage 3.13.1: Multi-Step 2-op Add/Sub Only (chaining LCD, no PEMDAS ordering)
# =============================================================================

FRACTION_MULTISTEP_2OP_ADDSUB_CONFIG = StageConfig(
    stage_id="3.13.1",
    domain=Domain.FRACTIONS,
    operation="fraction_multistep_2op_addsub",
    shape_matrix=ShapeMatrix(
        shapes=(OperandShape(1, 1), OperandShape(1, 2)),
        is_commutative=False,
        weights=(0.7, 0.3),
    ),
    difficulty_tiers=(
        DifficultyTier(threshold=0.3, params={"denom_min": 2, "denom_max": 6, "num_operations": 2, "operations": ["+", "-"]}),
        DifficultyTier(threshold=0.6, params={"denom_min": 2, "denom_max": 10, "num_operations": 2, "operations": ["+", "-"]}),
        DifficultyTier(threshold=0.85, params={"denom_min": 2, "denom_max": 15, "num_operations": 2, "operations": ["+", "-"]}),
        DifficultyTier(threshold=1.0, params={"denom_min": 2, "denom_max": 20, "num_operations": 2, "operations": ["+", "-"]}),
    ),
    reasoning_strategy="fraction_pemdas",
    problem_type="fraction_multistep_2op_addsub",
)


# =============================================================================
# Stage 3.13.2: Multi-Step 2-op Mixed (PEMDAS ordering introduced)
# =============================================================================

FRACTION_MULTISTEP_2OP_MIXED_CONFIG = StageConfig(
    stage_id="3.13.2",
    domain=Domain.FRACTIONS,
    operation="fraction_multistep_2op_mixed",
    shape_matrix=ShapeMatrix(
        shapes=(OperandShape(1, 1), OperandShape(1, 2)),
        is_commutative=False,
        weights=(0.7, 0.3),
    ),
    difficulty_tiers=(
        DifficultyTier(threshold=0.3, params={"denom_min": 2, "denom_max": 8, "num_operations": 2, "operations": ["+", "-", "*"]}),
        DifficultyTier(threshold=0.6, params={"denom_min": 2, "denom_max": 12, "num_operations": 2, "operations": ["+", "-", "*", "/"]}),
        DifficultyTier(threshold=0.85, params={"denom_min": 2, "denom_max": 15, "num_operations": 2, "operations": ["+", "-", "*", "/"]}),
        DifficultyTier(threshold=1.0, params={"denom_min": 2, "denom_max": 20, "num_operations": 2, "operations": ["+", "-", "*", "/"]}),
    ),
    reasoning_strategy="fraction_pemdas",
    problem_type="fraction_multistep_2op_mixed",
)


# =============================================================================
# Stage 3.13.3: Multi-Step 3-op All Operations
# =============================================================================

FRACTION_MULTISTEP_3OP_CONFIG = StageConfig(
    stage_id="3.13.3",
    domain=Domain.FRACTIONS,
    operation="fraction_multistep_3op",
    shape_matrix=ShapeMatrix(
        shapes=(OperandShape(1, 1), OperandShape(1, 2)),
        is_commutative=False,
        weights=(0.7, 0.3),
    ),
    # Denominators are deliberately capped (≤15) for the 3-op stage. The skill
    # being taught here is PEMDAS CHAINING across 3 operations, not large-number
    # LCD arithmetic (already mastered in 3.9-3.12). Large coprime denominators
    # blow the LCD up multiplicatively (e.g. lcm(29,30)=870), pushing traces past
    # the 512-token model ceiling → ~5-11% of samples truncated in BOTH training
    # and eval, which permanently caps AIME accuracy below the 3-consecutive-1.0
    # graduation bar. Caps chosen so p99 trace length stays well under 512 (see
    # length-verification note 07-04-2026). num_operations stays 3 — the stage's
    # identity is intact.
    difficulty_tiers=(
        DifficultyTier(threshold=0.3, params={"denom_min": 2, "denom_max": 8, "num_operations": 3, "operations": ["+", "-", "*"], "denom_pool": _FRIENDLY_DENOMS, "require_mul_or_div": True, "max_trace_chars": _MULTISTEP_MAX_TRACE_CHARS}),
        DifficultyTier(threshold=0.6, params={"denom_min": 2, "denom_max": 10, "num_operations": 3, "operations": ["+", "-", "*", "/"], "denom_pool": _FRIENDLY_DENOMS, "require_mul_or_div": True, "max_trace_chars": _MULTISTEP_MAX_TRACE_CHARS}),
        DifficultyTier(threshold=0.85, params={"denom_min": 2, "denom_max": 12, "num_operations": 3, "operations": ["+", "-", "*", "/"], "denom_pool": _FRIENDLY_DENOMS, "require_mul_or_div": True, "max_trace_chars": _MULTISTEP_MAX_TRACE_CHARS}),
        DifficultyTier(threshold=1.0, params={"denom_min": 2, "denom_max": 15, "num_operations": 3, "operations": ["+", "-", "*", "/"], "denom_pool": _FRIENDLY_DENOMS, "require_mul_or_div": True, "max_trace_chars": _MULTISTEP_MAX_TRACE_CHARS}),
    ),
    reasoning_strategy="fraction_pemdas",
    problem_type="fraction_multistep_3op",
)


# =============================================================================
# Stage 3.13.4: Multi-Step 3-4 ops with Parentheses
# =============================================================================

FRACTION_MULTISTEP_PARENS_CONFIG = StageConfig(
    stage_id="3.13.4",
    domain=Domain.FRACTIONS,
    operation="fraction_multistep_parens",
    shape_matrix=ShapeMatrix(
        shapes=(OperandShape(1, 1), OperandShape(1, 2)),
        is_commutative=False,
        weights=(0.6, 0.4),
    ),
    # Same length discipline as 3.13.3 (denominators capped ≤12, mul/div guaranteed,
    # trace-length reject gate). NOTE: generate() clamps num_operations to 3, so the
    # historical num_operations=4 tiers were already effectively 3-op — the real
    # added skill here is PARENTHESES, not a 4th operation. Denominators were 15-50,
    # which pushed parens traces even further past the 512 ceiling than 3.13.3.
    difficulty_tiers=(
        DifficultyTier(threshold=0.3, params={"denom_min": 2, "denom_max": 8, "num_operations": 3, "operations": ["+", "-", "*", "/"], "allow_parentheses": True, "denom_pool": _FRIENDLY_DENOMS, "require_mul_or_div": True, "max_trace_chars": _MULTISTEP_MAX_TRACE_CHARS}),
        DifficultyTier(threshold=0.6, params={"denom_min": 2, "denom_max": 10, "num_operations": 3, "operations": ["+", "-", "*", "/"], "allow_parentheses": True, "denom_pool": _FRIENDLY_DENOMS, "require_mul_or_div": True, "max_trace_chars": _MULTISTEP_MAX_TRACE_CHARS}),
        DifficultyTier(threshold=0.85, params={"denom_min": 2, "denom_max": 12, "num_operations": 3, "operations": ["+", "-", "*", "/"], "allow_parentheses": True, "denom_pool": _FRIENDLY_DENOMS, "require_mul_or_div": True, "max_trace_chars": _MULTISTEP_MAX_TRACE_CHARS}),
        DifficultyTier(threshold=1.0, params={"denom_min": 2, "denom_max": 12, "num_operations": 3, "operations": ["+", "-", "*", "/"], "allow_parentheses": True, "denom_pool": _FRIENDLY_DENOMS, "require_mul_or_div": True, "max_trace_chars": _MULTISTEP_MAX_TRACE_CHARS}),
    ),
    reasoning_strategy="fraction_pemdas",
    problem_type="fraction_multistep_parens",
)


# =============================================================================
# Stage 3.14: Fraction to Decimal Conversion (denom 2-100)
# =============================================================================
#
# NOTE: Stage 4.2 teaches fraction->decimal again, easier/verbose. The overlap
# is intentional (see 4.2 for why) — don't de-duplicate.
# =============================================================================

FRACTION_TO_DECIMAL_CONFIG = StageConfig(
    stage_id="3.14",
    domain=Domain.FRACTIONS,
    operation="fraction_to_decimal",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #/# -> decimal (e.g., 3/4 -> 0.75)
            OperandShape(1, 2),  # #/## -> decimal (e.g., 5/12 -> 0.416...)
            OperandShape(2, 2),  # ##/## -> decimal
        ),
        is_commutative=False,  # Conversion has no operand order
        weights=(0.4, 0.4, 0.2),
    ),
    difficulty_tiers=(
        # Tier 1: Terminating decimals, small denominators (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "denom_min": 2,
                "denom_max": 10,
                "decimal_type": "terminating",  # Only powers of 2 and 5
            },
        ),
        # Tier 2: Mixed terminating and repeating (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "denom_min": 2,
                "denom_max": 25,
                "decimal_type": "mixed",
            },
        ),
        # Tier 3: Include more repeating decimals (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "denom_min": 2,
                "denom_max": 50,
                "decimal_type": "mixed",
            },
        ),
        # Tier 4: Full range including complex repeating (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 2,
                "denom_max": 100,
                "decimal_type": "any",
            },
        ),
    ),
    reasoning_strategy="fraction_division",
    problem_type="fraction_to_decimal",
)
