"""
Fraction reasoning strategies for problem generation.

This module provides reusable reasoning strategies for fraction operations
in Stage 3. Each strategy encapsulates the logic for generating step-by-step
solutions following the scratchpad format defined in the curriculum spec.

CRITICAL SCRATCHPAD RULES:
- Use UTF-8 symbols: ×, ÷, −, → (from SCRATCH_* constants)
- Use `a/b` inline notation, NOT `\frac{a}{b}` LaTeX
- ZERO natural language - pure math notation only
- Use LaTeX for gcd/lcm: `$\\gcd(a, b) = c$` and `$\\text{lcm}(a, b) = c$`

Example:
    >>> from olympiad_data.generators.reasoning.fractions import LCDAddSubStrategy
    >>> strategy = LCDAddSubStrategy()
    >>> steps = strategy.generate_steps({
    ...     "n1": 3, "d1": 4, "n2": 2, "d2": 3, "op": "+",
    ...     "lcd": 12, "conv_n1": 9, "conv_n2": 8,
    ...     "result_num": 17, "result_den": 12,
    ...     "needs_simplify": False, "simplified_num": 17, "simplified_den": 12
    ... })
"""

from __future__ import annotations

from typing import Any, Dict, Tuple

from olympiad_data.core.types import ReasoningStep
from olympiad_data.core.symbol_spin import (
    SCRATCH_TIMES,
    SCRATCH_DIV,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
    SCRATCH_ARROW,
    SCRATCH_GCD,
    SCRATCH_LCM,
    SCRATCH_LT,
    SCRATCH_GT,
    SCRATCH_LE,
    SCRATCH_GE,
    SCRATCH_EQ,
    SCRATCH_NE,
)


__all__ = [
    "SameDenomAddSubStrategy",
    "LCDAddSubStrategy",
    "FractionMulStrategy",
    "FractionDivStrategy",
    "MixedNumberConvertStrategy",
    "FractionCompareStrategy",
    "FractionToDecimalStrategy",
    "NegativeFractionStrategy",
    "NegativeFractionCompareStrategy",
]


# =============================================================================
# Helper Functions
# =============================================================================


def _cross_cancel(n1: int, d1: int, n2: int, d2: int) -> tuple:
    """Compute cross-cancellation for (n1/d1) × (n2/d2).

    Checks gcd(n1, d2) and gcd(n2, d1), cancelling common factors
    before multiplication to reduce intermediate magnitudes.

    Returns (n1', d1', n2', d2', cancel_steps) where cancel_steps is a list of
    (gcd_val, orig_a, orig_b, snapshot_n1, snapshot_d1, snapshot_n2, snapshot_d2)
    — each entry captures the state AFTER that cancellation was applied.
    """
    from math import gcd
    cancel_steps = []

    g1 = gcd(abs(n1), abs(d2))
    if g1 > 1:
        orig_a, orig_b = abs(n1), abs(d2)
        n1 = n1 // g1
        d2 = d2 // g1
        cancel_steps.append((g1, orig_a, orig_b, n1, d1, n2, d2))

    g2 = gcd(abs(n2), abs(d1))
    if g2 > 1:
        orig_a, orig_b = abs(n2), abs(d1)
        n2 = n2 // g2
        d1 = d1 // g2
        cancel_steps.append((g2, orig_a, orig_b, n1, d1, n2, d2))

    return n1, d1, n2, d2, cancel_steps


def _mul_substeps(a: int, b: int) -> list:
    """Generate multiplication sub-steps for a × b with carry notation.

    For products ≥ 5 digits where both operands are multi-digit, adds a
    carry mask showing where carries occur in the partial product addition.
    The model already knows multiplication from stage 2 — the carry hint
    is the signal that accelerates convergence (same as addition carry: 5× speedup).

    Returns a list of ReasoningStep for the multiplication.
    """
    from olympiad_data.generators.reasoning.arithmetic import (
        _compute_carry_pattern,
        _compute_carry_pattern_multi,
    )
    result = a * b

    # Small products or single-digit operand: no carry needed
    if a < 10 or b < 10 or result < 10000:
        return [ReasoningStep(
            content=f"{_fmt(a)} {SCRATCH_TIMES} {_fmt(b)} = {_fmt(result)}",
            operation="compute_product"
        )]

    # Compute partial products internally for carry mask
    smaller, larger = (a, b) if a <= b else (b, a)
    place_values = []
    temp = smaller
    place = 1
    while temp > 0:
        digit = temp % 10
        if digit > 0:
            place_values.append(digit * place)
        temp //= 10
        place *= 10

    if len(place_values) <= 1:
        return [ReasoningStep(
            content=f"{_fmt(a)} {SCRATCH_TIMES} {_fmt(b)} = {_fmt(result)}",
            operation="compute_product"
        )]

    partials = [larger * pv for pv in place_values]
    if len(partials) == 2:
        carry = _compute_carry_pattern(partials[0], partials[1])
    else:
        carry = _compute_carry_pattern_multi(partials)

    return [
        ReasoningStep(content=f"{_fmt(a)} {SCRATCH_TIMES} {_fmt(b)}", operation="compute_product"),
        ReasoningStep(content=carry, operation="carry"),
        ReasoningStep(content=f"= {_fmt(result)}", operation="compute_product"),
    ]


def _fmt(n: int) -> str:
    """Format a number with commas for thousands. Used throughout stage 3 traces."""
    from olympiad_data.core.digit_format import to_comma_format
    return to_comma_format(n)


def _format_fraction(num: int, denom: int) -> str:
    """Format a fraction as 'num/denom' or just 'num' if denom is 1."""
    if denom == 1:
        return _fmt(num)
    return f"{_fmt(num)}/{_fmt(denom)}"


def _euclidean_gcd_str(a: int, b: int) -> str:
    """Generate compact Euclidean algorithm string.

    Pure math notation using × and → symbols. No natural language.

    Example: _euclidean_gcd_str(128, 192)
    → "192 = 1 × 128 + 64, 128 = 2 × 64 → 64"

    Example: _euclidean_gcd_str(17, 12)
    → "17 = 1 × 12 + 5, 12 = 2 × 5 + 2, 5 = 2 × 2 + 1, 2 = 2 × 1 → 1"
    """
    from math import gcd as _gcd
    g = _gcd(abs(a), abs(b))
    a, b = abs(a), abs(b)
    if a < b:
        a, b = b, a

    parts = []
    while b > 0:
        q, r = divmod(a, b)
        if r == 0:
            parts.append(f"{_fmt(a)} = {_fmt(q)} {SCRATCH_TIMES} {_fmt(b)}")
        else:
            parts.append(f"{_fmt(a)} = {_fmt(q)} {SCRATCH_TIMES} {_fmt(b)} + {_fmt(r)}")
        a, b = b, r

    return ", ".join(parts) + f" {SCRATCH_ARROW} {_fmt(g)}"


def _gcd_content(a: int, b: int, g: int) -> str:
    """Generate GCD step content — decomposed for large numbers, compact for small.

    When max(a,b) > 10 and g > 1: show Euclidean algorithm.
    Otherwise: compact $\\gcd(a, b) = g$ form.
    """
    if max(abs(a), abs(b)) > 10 and g > 1:
        return f"$\\gcd({_fmt(abs(a))}, {_fmt(abs(b))})$: {_euclidean_gcd_str(a, b)}"
    return f"$\\gcd({_fmt(abs(a))}, {_fmt(abs(b))}) = {_fmt(g)}$"


def _get_common_divisors(a: int, b: int) -> list[int]:
    """
    Get all common divisors of a and b, sorted descending.

    Returns list of divisors from largest (gcd) to smallest (2).
    """
    from math import gcd
    g = gcd(abs(a), abs(b))
    if g == 1:
        return []
    # Get all divisors of gcd
    divisors = []
    for i in range(2, int(g**0.5) + 1):
        if g % i == 0:
            divisors.append(i)
            if i != g // i:
                divisors.append(g // i)
    divisors.append(g)
    return sorted(set(divisors), reverse=True)


def _iterative_simplify_steps(
    num: int,
    den: int,
    rng=None,
    suboptimal_prob: float = 0.3,
) -> list[tuple[int, int, int]]:
    """
    Generate iterative simplification steps for reasoning strategies.

    Returns list of (divisor, new_num, new_den) tuples showing each step.
    With probability suboptimal_prob, uses a suboptimal divisor to teach iteration.

    Args:
        num: Numerator to simplify
        den: Denominator to simplify
        rng: Random number generator (optional)
        suboptimal_prob: Probability of using suboptimal divisor (0.0 to 1.0)

    Returns:
        List of (divisor, result_num, result_den) tuples.
        Final tuple always has divisor=1 (verification step).
    """
    from math import gcd
    import random as rand_module

    if rng is None:
        rng = rand_module.Random()

    steps = []
    current_num = num
    current_den = den

    while True:
        g = gcd(abs(current_num), abs(current_den))

        if g == 1:
            # Final verification step
            steps.append((1, current_num, current_den))
            break

        # Decide whether to use suboptimal divisor
        divisors = _get_common_divisors(current_num, current_den)

        if len(divisors) > 1 and rng.random() < suboptimal_prob:
            # Pick a random divisor that's not the GCD (which is divisors[0])
            non_optimal = [d for d in divisors if d < g]
            if non_optimal:
                divisor = rng.choice(non_optimal)
            else:
                # GCD is prime, can't use suboptimal
                divisor = g
        else:
            # Use optimal GCD
            divisor = g

        # Apply the divisor
        current_num = current_num // divisor
        current_den = current_den // divisor
        steps.append((divisor, current_num, current_den))

    return steps


def _format_signed_fraction(num: int, denom: int, negative: bool = False) -> str:
    """Format a fraction with optional negative sign."""
    frac = _format_fraction(abs(num), abs(denom))
    if negative or num < 0:
        return f"{SCRATCH_MINUS}{frac}"
    return frac


def _format_mixed(whole: int, num: int, denom: int) -> str:
    """Format a mixed number as 'whole num/denom' or just 'whole' if num is 0."""
    if num == 0:
        return _fmt(whole)
    if whole == 0:
        return _format_fraction(num, denom)
    return f"{_fmt(whole)} {_fmt(num)}/{_fmt(denom)}"


def _get_op_symbol(op: str) -> str:
    """Get the scratchpad symbol for an operation."""
    if op in ("+", "add"):
        return SCRATCH_PLUS
    elif op in ("-", "sub", "subtract"):
        return SCRATCH_MINUS
    elif op in ("*", "×", "mul", "multiply"):
        return SCRATCH_TIMES
    elif op in ("/", "÷", "div", "divide"):
        return SCRATCH_DIV
    return op


def _get_compare_symbol(op: str) -> str:
    """Get the comparison symbol."""
    mapping = {
        "<": SCRATCH_LT,
        ">": SCRATCH_GT,
        "<=": SCRATCH_LE,
        "≤": SCRATCH_LE,
        ">=": SCRATCH_GE,
        "≥": SCRATCH_GE,
        "=": SCRATCH_EQ,
        "==": SCRATCH_EQ,
        "!=": SCRATCH_NE,
        "≠": SCRATCH_NE,
    }
    return mapping.get(op, op)


# =============================================================================
# Strategy Implementations
# =============================================================================


class SameDenomAddSubStrategy:
    """Strategy for same denominator addition/subtraction (Stage 3.1).

    Generates steps:
    1. Setup: Show the expression (e.g., 3/7 + 2/7)
    2. Combine: Show combining numerators (= (3 + 2)/7)
    3. Compute: Show result (= 5/7)
    4. (Optional) GCD: If simplification needed
    5. (Optional) Simplify: Show simplified result

    Required problem_data keys:
        - n1: First numerator (int)
        - d: Common denominator (int)
        - n2: Second numerator (int)
        - op: Operation ('+' or '-')
        - result_num: Result numerator before simplification (int)
        - needs_simplify: Whether result needs simplification (bool)
        - simplified_num: Simplified numerator (int, optional if no simplify)
        - simplified_den: Simplified denominator (int, optional if no simplify)
        - gcd_value: GCD for simplification (int, optional if no simplify)
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for same-denominator fraction add/sub."""
        n1 = problem_data["n1"]
        d = problem_data["d"]
        n2 = problem_data["n2"]
        op = problem_data["op"]
        result_num = problem_data["result_num"]
        needs_simplify = problem_data.get("needs_simplify", False)

        op_sym = _get_op_symbol(op)
        frac1 = _format_fraction(n1, d)
        frac2 = _format_fraction(n2, d)

        steps = [
            ReasoningStep(content=f"{frac1} {op_sym} {frac2}", operation="setup"),
            ReasoningStep(content=f"= ({_fmt(n1)} {op_sym} {_fmt(n2)})/{_fmt(d)}", operation="combine"),
            ReasoningStep(content=f"= {_format_fraction(result_num, d)}", operation="compute"),
        ]

        if needs_simplify:
            gcd_val = problem_data["gcd_value"]
            simp_num = problem_data["simplified_num"]
            simp_den = problem_data["simplified_den"]

            steps.append(ReasoningStep(
                content=_gcd_content(result_num, d, gcd_val),
                operation="gcd"
            ))
            steps.append(ReasoningStep(
                content=f"= {_format_fraction(simp_num, simp_den)}",
                operation="simplify"
            ))
            # Verification: show final result is fully simplified
            steps.append(ReasoningStep(
                content=f"$\\gcd({_fmt(abs(simp_num))}, {_fmt(simp_den)}) = 1$",
                operation="verify"
            ))
        else:
            # Even if no simplification was needed, verify result is already simplified
            steps.append(ReasoningStep(
                content=f"$\\gcd({_fmt(abs(result_num))}, {_fmt(d)}) = 1$",
                operation="verify"
            ))

        return tuple(steps)


class LCDAddSubStrategy:
    """Strategy for different denominator addition/subtraction (Stage 3.2, 3.7, 3.9).

    Generates steps:
    1. Setup: Show the expression
    2. LCM: Find LCD (lcm(d1, d2) = lcd)
    3. Convert1: Convert first fraction
    4. Convert2: Convert second fraction
    5. Combine: Set up addition/subtraction with LCD
    6. Operate: Combine numerators
    7. Compute: Show result
    8. (Optional) GCD + Simplify: If needed

    Required problem_data keys:
        - n1, d1: First fraction
        - n2, d2: Second fraction
        - op: Operation ('+' or '-')
        - lcd: Least common denominator
        - conv_n1: Converted numerator for first fraction
        - conv_n2: Converted numerator for second fraction
        - result_num: Result numerator
        - result_den: Result denominator (same as lcd)
        - needs_simplify: Whether result needs simplification
        - simplified_num, simplified_den: Simplified result (if needed)
        - gcd_value: GCD for simplification (if needed)
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for different-denominator fraction add/sub."""
        from math import gcd as _math_gcd

        n1 = problem_data["n1"]
        d1 = problem_data["d1"]
        n2 = problem_data["n2"]
        d2 = problem_data["d2"]
        op = problem_data["op"]
        lcd = problem_data["lcd"]
        conv_n1 = problem_data["conv_n1"]
        conv_n2 = problem_data["conv_n2"]
        result_num = problem_data["result_num"]
        result_den = problem_data["result_den"]
        needs_simplify = problem_data.get("needs_simplify", False)

        op_sym = _get_op_symbol(op)
        frac1 = _format_fraction(n1, d1)
        frac2 = _format_fraction(n2, d2)

        # Calculate multipliers and GCD for conversion
        mult1 = lcd // d1
        mult2 = lcd // d2
        denom_gcd = _math_gcd(d1, d2)

        steps = [
            ReasoningStep(content=f"{frac1} {op_sym} {frac2}", operation="setup"),
        ]

        # LCM derivation: decompose for large denominators
        if max(d1, d2) > 10:
            # Show GCD → multipliers → LCM
            steps.append(ReasoningStep(
                content=_gcd_content(d1, d2, denom_gcd),
                operation="gcd_denom"
            ))
            steps.append(ReasoningStep(
                content=f"{_fmt(d2)} {SCRATCH_DIV} {_fmt(denom_gcd)} = {_fmt(mult1)}, {_fmt(d1)} {SCRATCH_DIV} {_fmt(denom_gcd)} = {_fmt(mult2)}",
                operation="multipliers"
            ))
            steps.append(ReasoningStep(
                content=f"${SCRATCH_LCM} = {_fmt(d1)} {SCRATCH_TIMES} {_fmt(mult1)} = {_fmt(lcd)}$",
                operation="lcm"
            ))
        else:
            # Compact LCM for small denominators (memorizable)
            steps.append(ReasoningStep(
                content=f"${SCRATCH_LCM}({_fmt(d1)}, {_fmt(d2)}) = {_fmt(lcd)}$",
                operation="lcm"
            ))

        # Only show convert steps when multiplier != 1 (skip identity transforms)
        if mult1 != 1:
            steps.append(ReasoningStep(
                content=f"{frac1} = ({_fmt(n1)} {SCRATCH_TIMES} {_fmt(mult1)})/({_fmt(d1)} {SCRATCH_TIMES} {_fmt(mult1)}) = {_fmt(conv_n1)}/{_fmt(lcd)}",
                operation="convert"
            ))
        if mult2 != 1:
            steps.append(ReasoningStep(
                content=f"{frac2} = ({_fmt(n2)} {SCRATCH_TIMES} {_fmt(mult2)})/({_fmt(d2)} {SCRATCH_TIMES} {_fmt(mult2)}) = {_fmt(conv_n2)}/{_fmt(lcd)}",
                operation="convert"
            ))

        steps.extend([
            ReasoningStep(
                content=f"= ({_fmt(conv_n1)} {op_sym} {_fmt(conv_n2)})/{_fmt(lcd)}",
                operation="operate"
            ),
            ReasoningStep(
                content=f"= {_format_fraction(result_num, result_den)}",
                operation="compute"
            ),
        ])

        if needs_simplify:
            gcd_val = problem_data["gcd_value"]
            simp_num = problem_data["simplified_num"]
            simp_den = problem_data["simplified_den"]

            # Compact GCD for simplification — the denom GCD step already
            # teaches the Euclidean algorithm, so decomposing again is
            # redundant signal at high token cost.
            steps.append(ReasoningStep(
                content=f"$\\gcd({_fmt(abs(result_num))}, {_fmt(result_den)}) = {_fmt(gcd_val)}$",
                operation="gcd"
            ))
            steps.append(ReasoningStep(
                content=f"= {_format_fraction(simp_num, simp_den)}",
                operation="simplify"
            ))
        else:
            steps.append(ReasoningStep(
                content=f"$\\gcd({_fmt(abs(result_num))}, {_fmt(result_den)}) = 1$",
                operation="verify"
            ))

        return tuple(steps)


class FractionMulStrategy:
    """Strategy for fraction multiplication (Stage 3.3, 3.8, 3.10).

    Generates steps:
    1. Setup: Show the expression
    2. Multiply: Show (n1 × n2)/(d1 × d2)
    3. Compute: Show result
    4. (Optional) GCD + Simplify: If needed

    Required problem_data keys:
        - n1, d1: First fraction
        - n2, d2: Second fraction
        - result_num: Product numerator
        - result_den: Product denominator
        - needs_simplify: Whether result needs simplification
        - simplified_num, simplified_den: Simplified result (if needed)
        - gcd_value: GCD for simplification (if needed)
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for fraction multiplication."""
        from math import gcd as _gcd

        n1 = problem_data["n1"]
        d1 = problem_data["d1"]
        n2 = problem_data["n2"]
        d2 = problem_data["d2"]

        frac1 = _format_fraction(n1, d1)
        frac2 = _format_fraction(n2, d2)

        # Always decompose when denominators are 3+ digits (≥100) to ensure
        # consistent scratchpad structure within 3.11.x stages.
        # For smaller denoms (3.4, 3.9), use compact inline format.
        decompose = d1 >= 100 or d2 >= 100

        steps = [
            ReasoningStep(content=f"{frac1} {SCRATCH_TIMES} {frac2}", operation="setup"),
        ]

        # Cross-cancellation: reduce before multiplying
        cc_n1, cc_d1, cc_n2, cc_d2, cancel_steps = _cross_cancel(n1, d1, n2, d2)

        for g, orig_a, orig_b, sn1, sd1, sn2, sd2 in cancel_steps:
            steps.append(ReasoningStep(
                content=f"$\\gcd({_fmt(orig_a)}, {_fmt(orig_b)}) = {_fmt(g)}$ {SCRATCH_ARROW} {_format_fraction(sn1, sd1)} {SCRATCH_TIMES} {_format_fraction(sn2, sd2)}",
                operation="cross_cancel"
            ))

        # Compute product using cancelled values
        result_num = cc_n1 * cc_n2
        result_den = cc_d1 * cc_d2

        if decompose:
            # Decompose numerator and denominator multiplications
            steps.extend(_mul_substeps(cc_n1, cc_n2))
            steps.extend(_mul_substeps(cc_d1, cc_d2))
            steps.append(ReasoningStep(
                content=f"= {_format_fraction(result_num, result_den)}",
                operation="compute"
            ))
        else:
            steps.extend([
                ReasoningStep(
                    content=f"= ({_fmt(cc_n1)} {SCRATCH_TIMES} {_fmt(cc_n2)})/({_fmt(cc_d1)} {SCRATCH_TIMES} {_fmt(cc_d2)})",
                    operation="multiply"
                ),
                ReasoningStep(
                    content=f"= {_format_fraction(result_num, result_den)}",
                    operation="compute"
                ),
            ])

        # Post-multiply simplification (residual factors from unsimplified inputs)
        post_gcd = _gcd(abs(result_num), result_den)
        if post_gcd > 1:
            simp_num = result_num // post_gcd
            simp_den = result_den // post_gcd
            steps.append(ReasoningStep(
                content=f"$\\gcd({_fmt(abs(result_num))}, {_fmt(result_den)}) = {_fmt(post_gcd)}$",
                operation="gcd"
            ))
            steps.append(ReasoningStep(
                content=f"= ({_fmt(result_num)} {SCRATCH_DIV} {_fmt(post_gcd)})/({_fmt(result_den)} {SCRATCH_DIV} {_fmt(post_gcd)})",
                operation="divide"
            ))
            steps.append(ReasoningStep(
                content=f"= {_format_fraction(simp_num, simp_den)}",
                operation="simplify"
            ))
        else:
            # No simplification needed — verify result is already simplified
            steps.append(ReasoningStep(
                content=f"$\\gcd({_fmt(abs(result_num))}, {_fmt(result_den)}) = 1$",
                operation="verify"
            ))

        return tuple(steps)


class FractionDivStrategy:
    """Strategy for fraction division (Stage 3.4, 3.8, 3.10).

    Generates steps:
    1. Setup: Show the expression
    2. Flip: Show multiplication by reciprocal
    3. Multiply: Show (n1 × d2)/(d1 × n2)
    4. Compute: Show result
    5. (Optional) GCD + Simplify: If needed

    Required problem_data keys:
        - n1, d1: First fraction (dividend)
        - n2, d2: Second fraction (divisor)
        - result_num: Product numerator
        - result_den: Product denominator
        - needs_simplify: Whether result needs simplification
        - simplified_num, simplified_den: Simplified result (if needed)
        - gcd_value: GCD for simplification (if needed)
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for fraction division."""
        from math import gcd as _gcd

        n1 = problem_data["n1"]
        d1 = problem_data["d1"]
        n2 = problem_data["n2"]
        d2 = problem_data["d2"]

        frac1 = _format_fraction(n1, d1)
        frac2 = _format_fraction(n2, d2)
        reciprocal = _format_fraction(d2, n2)

        # Always decompose when denominators are 3+ digits (≥100) to ensure
        # consistent scratchpad structure within 3.11.x stages.
        # For smaller denoms (3.5, 3.9), use compact inline format.
        decompose = d1 >= 100 or d2 >= 100

        steps = [
            ReasoningStep(content=f"{frac1} {SCRATCH_DIV} {frac2}", operation="setup"),
            ReasoningStep(content=f"= {frac1} {SCRATCH_TIMES} {reciprocal}", operation="flip"),
        ]

        # Cross-cancellation on the flipped multiplication: n1/d1 × d2/n2
        cc_n1, cc_d1, cc_d2, cc_n2, cancel_steps = _cross_cancel(n1, d1, d2, n2)

        for g, orig_a, orig_b, sn1, sd1, sn2, sd2 in cancel_steps:
            # sn1/sd1 × sn2/sd2 but we display as n1/d1 × d2/n2 form
            steps.append(ReasoningStep(
                content=f"$\\gcd({_fmt(orig_a)}, {_fmt(orig_b)}) = {_fmt(g)}$ {SCRATCH_ARROW} {_format_fraction(sn1, sd1)} {SCRATCH_TIMES} {_format_fraction(sn2, sd2)}",
                operation="cross_cancel"
            ))

        # Compute product using cancelled values
        result_num = cc_n1 * cc_d2
        result_den = cc_d1 * cc_n2

        if decompose:
            # Decompose numerator and denominator multiplications
            steps.extend(_mul_substeps(cc_n1, cc_d2))
            steps.extend(_mul_substeps(cc_d1, cc_n2))
            steps.append(ReasoningStep(
                content=f"= {_format_fraction(result_num, result_den)}",
                operation="compute"
            ))
        else:
            steps.extend([
                ReasoningStep(
                    content=f"= ({_fmt(cc_n1)} {SCRATCH_TIMES} {_fmt(cc_d2)})/({_fmt(cc_d1)} {SCRATCH_TIMES} {_fmt(cc_n2)})",
                    operation="multiply"
                ),
                ReasoningStep(
                    content=f"= {_format_fraction(result_num, result_den)}",
                    operation="compute"
                ),
            ])

        # Post-multiply simplification (residual factors from unsimplified inputs)
        post_gcd = _gcd(abs(result_num), result_den)
        if post_gcd > 1:
            simp_num = result_num // post_gcd
            simp_den = result_den // post_gcd
            steps.append(ReasoningStep(
                content=f"$\\gcd({_fmt(abs(result_num))}, {_fmt(result_den)}) = {_fmt(post_gcd)}$",
                operation="gcd"
            ))
            steps.append(ReasoningStep(
                content=f"= ({_fmt(result_num)} {SCRATCH_DIV} {_fmt(post_gcd)})/({_fmt(result_den)} {SCRATCH_DIV} {_fmt(post_gcd)})",
                operation="divide"
            ))
            steps.append(ReasoningStep(
                content=f"= {_format_fraction(simp_num, simp_den)}",
                operation="simplify"
            ))
        else:
            # No simplification needed — verify result is already simplified
            steps.append(ReasoningStep(
                content=f"$\\gcd({_fmt(abs(result_num))}, {_fmt(result_den)}) = 1$",
                operation="verify"
            ))

        return tuple(steps)


class MixedNumberConvertStrategy:
    """Strategy for mixed number operations (Stage 3.5, 3.6).

    Handles both add/sub and mul/div with mixed numbers by:
    1. Converting mixed numbers to improper fractions
    2. Performing the operation
    3. Converting back to mixed number (if needed)

    Required problem_data keys:
        - whole1, n1, d1: First mixed number (whole num/denom)
        - whole2, n2, d2: Second mixed number
        - op: Operation ('+', '-', '*', '/')
        - improper_n1, improper_d1: First as improper fraction
        - improper_n2, improper_d2: Second as improper fraction
        - lcd: LCD (for add/sub operations)
        - conv_n1, conv_n2: Converted numerators (for add/sub with LCD)
        - result_num, result_den: Operation result
        - result_whole, result_frac_num, result_frac_den: Mixed number result
        - needs_simplify: Whether intermediate result needs simplification
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for mixed number operations."""
        whole1 = problem_data["whole1"]
        n1 = problem_data["n1"]
        d1 = problem_data["d1"]
        whole2 = problem_data["whole2"]
        n2 = problem_data["n2"]
        d2 = problem_data["d2"]
        op = problem_data["op"]
        improper_n1 = problem_data["improper_n1"]
        improper_d1 = problem_data["improper_d1"]
        improper_n2 = problem_data["improper_n2"]
        improper_d2 = problem_data["improper_d2"]
        result_num = problem_data["result_num"]
        result_den = problem_data["result_den"]
        result_whole = problem_data["result_whole"]
        result_frac_num = problem_data["result_frac_num"]
        result_frac_den = problem_data["result_frac_den"]

        op_sym = _get_op_symbol(op)
        mixed1 = _format_mixed(whole1, n1, d1)
        mixed2 = _format_mixed(whole2, n2, d2)
        improper1 = _format_fraction(improper_n1, improper_d1)
        improper2 = _format_fraction(improper_n2, improper_d2)

        convert1 = ReasoningStep(
            content=f"{mixed1} = ({_fmt(whole1)} {SCRATCH_TIMES} {_fmt(d1)} + {_fmt(n1)})/{_fmt(d1)} = {improper1}",
            operation="convert"
        )
        convert2 = ReasoningStep(
            content=f"{mixed2} = ({_fmt(whole2)} {SCRATCH_TIMES} {_fmt(d2)} + {_fmt(n2)})/{_fmt(d2)} = {improper2}",
            operation="convert"
        )
        steps = [
            ReasoningStep(content=f"{mixed1} {op_sym} {mixed2}", operation="setup"),
            # Convert first mixed to improper
            convert1,
        ]
        # Convert second mixed to improper. For a legitimate square (e.g.
        # 1½ × 1½) both operands are identical, so this line is byte-identical to
        # convert1 — emit it only once. The single conversion is already
        # established and reused for both factors; the answer is unchanged. (For
        # add/sub the operands are enforced distinct upstream, so this is a no-op.)
        if convert2.content != convert1.content:
            steps.append(convert2)

        # Handle addition/subtraction with LCD
        if op in ("+", "-"):
            lcd = problem_data["lcd"]
            conv_n1 = problem_data["conv_n1"]
            conv_n2 = problem_data["conv_n2"]

            if improper_d1 != improper_d2:
                steps.append(ReasoningStep(
                    content=f"${SCRATCH_LCM}({_fmt(improper_d1)}, {_fmt(improper_d2)}) = {_fmt(lcd)}$",
                    operation="lcm"
                ))
                steps.append(ReasoningStep(
                    content=f"{improper1} = {_fmt(conv_n1)}/{_fmt(lcd)}",
                    operation="convert"
                ))
                steps.append(ReasoningStep(
                    content=f"{improper2} = {_fmt(conv_n2)}/{_fmt(lcd)}",
                    operation="convert"
                ))
                steps.append(ReasoningStep(
                    content=f"= ({_fmt(conv_n1)} {op_sym} {_fmt(conv_n2)})/{_fmt(lcd)} = {_format_fraction(result_num, result_den)}",
                    operation="compute"
                ))
            else:
                # Same denominator
                steps.append(ReasoningStep(
                    content=f"= ({_fmt(improper_n1)} {op_sym} {_fmt(improper_n2)})/{_fmt(improper_d1)} = {_format_fraction(result_num, result_den)}",
                    operation="compute"
                ))
        # Handle multiplication
        elif op in ("*", "×"):
            steps.append(ReasoningStep(
                content=f"= {improper1} {SCRATCH_TIMES} {improper2}",
                operation="setup_op"
            ))

            # Cross-cancellation
            cc_n1, cc_d1, cc_n2, cc_d2, cancel_steps_mul = _cross_cancel(
                improper_n1, improper_d1, improper_n2, improper_d2
            )
            for g, orig_a, orig_b, sn1, sd1, sn2, sd2 in cancel_steps_mul:
                steps.append(ReasoningStep(
                    content=f"$\\gcd({_fmt(orig_a)}, {_fmt(orig_b)}) = {_fmt(g)}$ {SCRATCH_ARROW} {_format_fraction(sn1, sd1)} {SCRATCH_TIMES} {_format_fraction(sn2, sd2)}",
                    operation="cross_cancel"
                ))

            steps.append(ReasoningStep(
                content=f"= ({_fmt(cc_n1)} {SCRATCH_TIMES} {_fmt(cc_n2)})/({_fmt(cc_d1)} {SCRATCH_TIMES} {_fmt(cc_d2)})",
                operation="multiply"
            ))
            cc_result_num = cc_n1 * cc_n2
            cc_result_den = cc_d1 * cc_d2
            steps.append(ReasoningStep(
                content=f"= {_format_fraction(cc_result_num, cc_result_den)}",
                operation="compute"
            ))
            # Simplify if cross-cancel left residual factors
            from math import gcd as _gcd
            post_g = _gcd(abs(cc_result_num), cc_result_den)
            if post_g > 1:
                s_num = cc_result_num // post_g
                s_den = cc_result_den // post_g
                steps.append(ReasoningStep(
                    content=f"$\\gcd({_fmt(abs(cc_result_num))}, {_fmt(cc_result_den)}) = {_fmt(post_g)}$",
                    operation="gcd"
                ))
                steps.append(ReasoningStep(
                    content=f"= {_format_fraction(s_num, s_den)}",
                    operation="simplify"
                ))
        # Handle division
        elif op in ("/", "÷"):
            reciprocal = _format_fraction(improper_d2, improper_n2)
            steps.append(ReasoningStep(
                content=f"= {improper1} {SCRATCH_TIMES} {reciprocal}",
                operation="flip"
            ))

            # Cross-cancellation on flipped form: n1/d1 × d2/n2
            cc_n1, cc_d1, cc_d2, cc_n2, cancel_steps_div = _cross_cancel(
                improper_n1, improper_d1, improper_d2, improper_n2
            )
            for g, orig_a, orig_b, sn1, sd1, sn2, sd2 in cancel_steps_div:
                steps.append(ReasoningStep(
                    content=f"$\\gcd({_fmt(orig_a)}, {_fmt(orig_b)}) = {_fmt(g)}$ {SCRATCH_ARROW} {_format_fraction(sn1, sd1)} {SCRATCH_TIMES} {_format_fraction(sn2, sd2)}",
                    operation="cross_cancel"
                ))

            steps.append(ReasoningStep(
                content=f"= ({_fmt(cc_n1)} {SCRATCH_TIMES} {_fmt(cc_d2)})/({_fmt(cc_d1)} {SCRATCH_TIMES} {_fmt(cc_n2)})",
                operation="multiply"
            ))
            cc_result_num = cc_n1 * cc_d2
            cc_result_den = cc_d1 * cc_n2
            steps.append(ReasoningStep(
                content=f"= {_format_fraction(cc_result_num, cc_result_den)}",
                operation="compute"
            ))
            # Simplify if cross-cancel left residual factors
            from math import gcd as _gcd
            post_g = _gcd(abs(cc_result_num), cc_result_den)
            if post_g > 1:
                s_num = cc_result_num // post_g
                s_den = cc_result_den // post_g
                steps.append(ReasoningStep(
                    content=f"$\\gcd({_fmt(abs(cc_result_num))}, {_fmt(cc_result_den)}) = {_fmt(post_g)}$",
                    operation="gcd"
                ))
                steps.append(ReasoningStep(
                    content=f"= {_format_fraction(s_num, s_den)}",
                    operation="simplify"
                ))

        # Convert back to mixed number if result > 1
        if result_frac_num == 0:
            # Pure integer result (den == 1): the improper→mixed conversion is a
            # genuine no-op — "N ÷ 1 = N R 0" divides by 1 and "= N" restates the
            # value the compute/simplify line already shows verbatim, producing a
            # byte-identical duplicate. Skip it; the integer answer is already the
            # last computed line. Answer unchanged.
            pass
        elif result_whole > 0:
            remainder_expr = f"{_fmt(result_num)} {SCRATCH_DIV} {_fmt(result_den)} = {_fmt(result_whole)} R {_fmt(result_frac_num)}"
            steps.append(ReasoningStep(content=remainder_expr, operation="div_remainder"))
            final_mixed = _format_mixed(result_whole, result_frac_num, result_frac_den)
            steps.append(ReasoningStep(content=f"= {final_mixed}", operation="result"))
            # Verification: show fractional part is fully simplified (if it exists)
            if result_frac_num > 0:
                steps.append(ReasoningStep(
                    content=f"$\\gcd({_fmt(result_frac_num)}, {_fmt(result_frac_den)}) = 1$",
                    operation="verify"
                ))
        else:
            # Result is an improper fraction - verify it's simplified
            steps.append(ReasoningStep(
                content=f"$\\gcd({_fmt(abs(result_num))}, {_fmt(result_den)}) = 1$",
                operation="verify"
            ))

        return tuple(steps)


class FractionCompareStrategy:
    """Strategy for fraction comparison (Stage 3.11).

    Uses cross multiplication to compare fractions:
    a/b ? c/d  =>  compare a×d with b×c

    Required problem_data keys:
        - n1, d1: First fraction
        - n2, d2: Second fraction
        - cross1: n1 × d2
        - cross2: d1 × n2
        - comparison_op: The comparison being tested (<, >, =, etc.)
        - result: 1 if comparison is true, 0 if false
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for fraction comparison."""
        n1 = problem_data["n1"]
        d1 = problem_data["d1"]
        n2 = problem_data["n2"]
        d2 = problem_data["d2"]
        cross1 = problem_data["cross1"]
        cross2 = problem_data["cross2"]
        comparison_op = problem_data["comparison_op"]

        frac1 = _format_fraction(n1, d1)
        frac2 = _format_fraction(n2, d2)
        op_sym = _get_compare_symbol(comparison_op)

        # Determine actual relationship
        if cross1 > cross2:
            actual_rel = SCRATCH_GT
        elif cross1 < cross2:
            actual_rel = SCRATCH_LT
        else:
            actual_rel = SCRATCH_EQ

        steps = [
            ReasoningStep(content=f"{frac1} ? {frac2}", operation="setup"),
            ReasoningStep(content=f"{_fmt(n1)} {SCRATCH_TIMES} {_fmt(d2)} = {_fmt(cross1)}", operation="cross1"),
            ReasoningStep(content=f"{_fmt(d1)} {SCRATCH_TIMES} {_fmt(n2)} = {_fmt(cross2)}", operation="cross2"),
            ReasoningStep(content=f"{_fmt(cross1)} {actual_rel} {_fmt(cross2)}", operation="compare"),
            ReasoningStep(content=f"{frac1} {actual_rel} {frac2}", operation="conclusion"),
        ]

        return tuple(steps)


class FractionToDecimalStrategy:
    """Strategy for fraction to decimal conversion (Stage 3.13).

    Converts fraction to decimal, using bar notation for repeating decimals.

    Required problem_data keys:
        - num: Numerator
        - denom: Denominator
        - decimal_result: The decimal string (e.g., "0.75" or "0.3̄")
        - is_repeating: Whether the decimal repeats
        - repeating_part: The repeating portion (if applicable)
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for fraction to decimal conversion."""
        num = problem_data["num"]
        denom = problem_data["denom"]
        decimal_result = problem_data["decimal_result"]

        frac = _format_fraction(num, denom)

        steps = [
            ReasoningStep(content=f"{frac} {SCRATCH_ARROW} decimal", operation="setup"),
            ReasoningStep(content=f"{_fmt(num)} {SCRATCH_DIV} {_fmt(denom)} = {decimal_result}", operation="divide"),
        ]

        return tuple(steps)


class NegativeFractionStrategy:
    """Strategy wrapper for negative fraction operations (Stage 3.14.X).

    Wraps other fraction strategies and adds sign handling step.
    Supports all fraction operations with negative operands.

    Required problem_data keys:
        - base_strategy: The underlying strategy class to use
        - base_data: Problem data for the base strategy
        - sign1: Sign of first operand (1 or -1)
        - sign2: Sign of second operand (1 or -1)
        - result_sign: Sign of result (1 or -1)
        - op: Operation being performed
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for negative fraction operations."""
        sign1 = problem_data["sign1"]
        sign2 = problem_data["sign2"]
        result_sign = problem_data["result_sign"]
        op = problem_data["op"]
        base_strategy = problem_data["base_strategy"]
        base_data = problem_data["base_data"]

        # Format signs for display
        def sign_str(s: int) -> str:
            return "(+)" if s > 0 else "(−)"

        steps = []

        # Generate base strategy steps
        if callable(base_strategy):
            strategy_instance = base_strategy()
        else:
            strategy_instance = base_strategy

        base_steps = strategy_instance.generate_steps(base_data)
        steps.extend(base_steps)

        return tuple(steps)


class NegativeFractionCompareStrategy:
    """Strategy for negative fraction comparison (Stage 3.14.4).

    Handles comparisons involving negative fractions with special cases:
    - Negative vs positive: negative always less
    - Both negative: compare magnitudes (reversed)
    - Both positive: normal comparison

    Required problem_data keys:
        - n1, d1: First fraction (with sign in n1)
        - n2, d2: Second fraction (with sign in n2)
        - sign1, sign2: Signs of operands (1 or -1)
        - comparison_op: The comparison being tested
        - result: 1 if comparison is true, 0 if false
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for negative fraction comparison."""
        n1 = problem_data["n1"]
        d1 = problem_data["d1"]
        n2 = problem_data["n2"]
        d2 = problem_data["d2"]
        sign1 = problem_data.get("sign1", 1 if n1 >= 0 else -1)
        sign2 = problem_data.get("sign2", 1 if n2 >= 0 else -1)
        comparison_op = problem_data["comparison_op"]

        frac1 = _format_signed_fraction(abs(n1), d1, sign1 < 0)
        frac2 = _format_signed_fraction(abs(n2), d2, sign2 < 0)
        op_sym = _get_compare_symbol(comparison_op)

        steps = [
            ReasoningStep(content=f"{frac1} ? {frac2}", operation="setup"),
        ]

        # Different signs: negative is always less
        if sign1 != sign2:
            if sign1 < 0:
                actual_rel = SCRATCH_LT
            else:
                actual_rel = SCRATCH_GT
            steps.append(ReasoningStep(
                content=f"(−) {SCRATCH_LT} (+)",
                operation="sign_compare"
            ))
        # Both negative: compare magnitudes (reversed)
        elif sign1 < 0 and sign2 < 0:
            cross1 = abs(n1) * d2
            cross2 = d1 * abs(n2)
            # For negatives, larger magnitude means smaller value
            if cross1 > cross2:
                actual_rel = SCRATCH_LT
            elif cross1 < cross2:
                actual_rel = SCRATCH_GT
            else:
                actual_rel = SCRATCH_EQ
            steps.append(ReasoningStep(
                content=f"|{_fmt(abs(n1))}| {SCRATCH_TIMES} {_fmt(d2)} = {_fmt(cross1)}",
                operation="cross1"
            ))
            steps.append(ReasoningStep(
                content=f"{_fmt(d1)} {SCRATCH_TIMES} |{_fmt(abs(n2))}| = {_fmt(cross2)}",
                operation="cross2"
            ))
            mag_rel = SCRATCH_GT if cross1 > cross2 else (SCRATCH_LT if cross1 < cross2 else SCRATCH_EQ)
            steps.append(ReasoningStep(
                content=f"{_fmt(cross1)} {mag_rel} {_fmt(cross2)} {SCRATCH_ARROW} (−) reverses",
                operation="magnitude"
            ))
        # Both positive: normal comparison
        else:
            cross1 = n1 * d2
            cross2 = d1 * n2
            if cross1 > cross2:
                actual_rel = SCRATCH_GT
            elif cross1 < cross2:
                actual_rel = SCRATCH_LT
            else:
                actual_rel = SCRATCH_EQ
            steps.append(ReasoningStep(
                content=f"{_fmt(n1)} {SCRATCH_TIMES} {_fmt(d2)} = {_fmt(cross1)}",
                operation="cross1"
            ))
            steps.append(ReasoningStep(
                content=f"{_fmt(d1)} {SCRATCH_TIMES} {_fmt(n2)} = {_fmt(cross2)}",
                operation="cross2"
            ))
            steps.append(ReasoningStep(
                content=f"{_fmt(cross1)} {actual_rel} {_fmt(cross2)}",
                operation="compare"
            ))

        steps.append(ReasoningStep(
            content=f"{frac1} {actual_rel} {frac2}",
            operation="conclusion"
        ))

        return tuple(steps)
