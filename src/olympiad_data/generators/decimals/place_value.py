"""
Decimal place value generator (Stage 4.1).

Asks the student to identify which digit occupies a given place
(ones, tens, hundreds, thousands, tenths, hundredths, thousandths).

SCRATCHPAD RULES (from parent CLAUDE.md):
- ZERO natural language — use positional exponents, not English words.
- No magic jumps — every step shows exactly one transformation.
- Arrow (→) for transformations, = for equality.
"""

from __future__ import annotations

import random
from typing import Any, Dict, List, Optional, Tuple

from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import SCRATCH_ARROW
from olympiad_data.generators.config.decimal_stages.place_value import (
    DECIMAL_PLACE_VALUE_4_1_CONFIG,
)

__all__ = [
    "DecimalPlaceValueGenerator",
]

# ──────────────────────────────────────────────────────────────────────────────
# Place name → exponent string mapping
# Keys are the plain-English place names used in QUESTION templates only.
# The scratchpad only ever uses the exponent representation.
# ──────────────────────────────────────────────────────────────────────────────

# Integer places: (display_name, power_of_10)
INTEGER_PLACES: List[Tuple[str, int]] = [
    ("ones",      0),
    ("tens",      1),
    ("hundreds",  2),
    ("thousands", 3),
]

# Decimal places: (display_name, negative_power)
DECIMAL_PLACES: List[Tuple[str, int]] = [
    ("tenths",      1),
    ("hundredths",  2),
    ("thousandths", 3),
]


def _place_exponent(is_decimal: bool, power: int) -> str:
    """Return the symbolic exponent string for a place name."""
    if is_decimal:
        return f"10^{{-{power}}}"
    if power == 0:
        return "10^{0}"
    return f"10^{{{power}}}"


def _generate_number(
    rng: random.Random,
    int_digits: int,
    dp: int,
) -> Tuple[str, List[int], List[int]]:
    """
    Generate a decimal number string.

    Args:
        rng: RNG instance.
        int_digits: Number of integer digits (1-4).
        dp: Number of decimal places (1-3).

    Returns:
        (number_str, int_digit_list, dec_digit_list)
        where int_digit_list[0] is the ones digit,
              int_digit_list[1] is the tens digit, etc.
        and   dec_digit_list[0] is the tenths digit,
              dec_digit_list[1] is the hundredths digit, etc.
    """
    # Generate integer part: leading digit non-zero
    int_digits_list: List[int] = []
    for i in range(int_digits):
        if i == int_digits - 1:
            # Most significant digit — must be non-zero
            int_digits_list.append(rng.randint(1, 9))
        else:
            int_digits_list.append(rng.randint(0, 9))

    # Generate decimal part
    dec_digits_list: List[int] = [rng.randint(0, 9) for _ in range(dp)]

    # Build the number string
    # int_digits_list is stored least-significant-first for easier indexing
    # but we display most-significant-first
    int_str = "".join(str(d) for d in reversed(int_digits_list))
    dec_str = "".join(str(d) for d in dec_digits_list)
    number_str = f"{int_str}.{dec_str}"

    return number_str, int_digits_list, dec_digits_list


def _pick_place(
    rng: random.Random,
    int_digits: int,
    dp: int,
) -> Tuple[str, str, int, bool]:
    """
    Pick a random place to ask about.

    Returns:
        (place_name, exponent_str, digit, is_decimal)
    """
    # Build available places
    available: List[Tuple[str, str, bool, int]] = []  # (name, exp_str, is_decimal, power)

    for name, power in INTEGER_PLACES[:int_digits]:
        available.append((name, _place_exponent(False, power), False, power))

    for name, power in DECIMAL_PLACES[:dp]:
        available.append((name, _place_exponent(True, power), True, power))

    return rng.choice(available)


def _digit_at_place(
    int_digits_list: List[int],
    dec_digits_list: List[int],
    is_decimal: bool,
    power: int,
) -> int:
    """Return the digit at the specified place."""
    if is_decimal:
        # dec_digits_list[0] = tenths, [1] = hundredths, [2] = thousandths
        return dec_digits_list[power - 1]
    else:
        # int_digits_list[0] = ones, [1] = tens, [2] = hundreds, [3] = thousands
        return int_digits_list[power]


@GeneratorRegistry.register("decimal_place_value")
class DecimalPlaceValueGenerator(ProblemGenerator):
    """
    Stage 4.1 — Decimal Place Value Identification.

    Generates "which digit is in the <place> place of <number>?" problems.

    Scratchpad format (pure symbolic, no English):
        <|1|> {number}
        <|2|> {exponent} → {digit}

    Answer: single digit as a string.
    """

    def __init__(self):
        super().__init__()
        self._config = DECIMAL_PLACE_VALUE_4_1_CONFIG

    # ── ProblemGenerator interface ─────────────────────────────────────────

    @property
    def stage(self) -> str:
        return self._config.stage_id

    @property
    def domain(self) -> Domain:
        return Domain.DECIMALS

    @property
    def problem_types(self) -> List[str]:
        return [self._config.problem_type]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        """Generate a decimal place-value problem."""
        rng = _rng if _rng is not None else random.Random()
        params = self._config.get_params_for_difficulty(difficulty)

        int_digits_min: int = params.get("int_digits_min", 1)
        int_digits_max: int = params.get("int_digits_max", 2)
        dp: int = params.get("dp", 1)

        int_digits = rng.randint(int_digits_min, int_digits_max)

        number_str, int_digs, dec_digs = _generate_number(rng, int_digits, dp)
        place_info = _pick_place(rng, int_digits, dp)
        place_name, exp_str, is_decimal, power = place_info

        digit = _digit_at_place(int_digs, dec_digs, is_decimal, power)

        problem_data = {
            "number_str": number_str,
            "place_name": place_name,
            "exp_str": exp_str,
            "digit": digit,
            "is_decimal": is_decimal,
            "power": power,
        }

        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=(
                f"{{{{COMPUTE_QUERY}}}} ${number_str}$ ${exp_str}$?"
            ),
            steps=steps,
            answer=str(digit),
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(digit),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """
        Generate symbolic reasoning steps — no English.

        Step 1: Show the number.
        Step 2: Map the exponent to the digit with an arrow.
        """
        number_str: str = problem_data["number_str"]
        exp_str: str = problem_data["exp_str"]
        digit: int = problem_data["digit"]

        step1 = ReasoningStep(
            content=f"${number_str}$",
            operation="identify",
        )
        step2 = ReasoningStep(
            content=f"${exp_str} {SCRATCH_ARROW} {digit}$",
            operation="place_value",
        )

        return (step1, step2)
