"""
Comparison operation generators (v2).

This module provides comparison generators for stages 2.20-2.23.
Unlike arithmetic operations, comparisons:
- Return 0 (False) or 1 (True) instead of computing a result
- Use 6 different operators: <, >, ≤, ≥, =, ≠
- Generate pairs with edge case handling based on operator

Each comparison problem has the format:
    Question: "Is $a op b$ true?"
    Answer: "1" or "0"

The generators use strategic pair generation to ensure good coverage of:
- Equal values (for = operator)
- Close values (diff 1-3)
- Boundary cases (for ≤, ≥)
- Standard varied comparisons
"""

import random
from typing import Any, Dict, List, Optional, Tuple

from olympiad_data.generators.base import (
    Domain,
    Problem,
    ProblemGenerator,
    ReasoningStep,
)
from olympiad_data.core.digit_format import format_answer
from olympiad_data.core.text_norm import RENDER_MINUS as SCRATCH_MINUS
from olympiad_data.core.symbol_spin import (
    spin_lt,
    spin_gt,
    spin_le,
    spin_ge,
    spin_eq,
    spin_ne,
)
from olympiad_data.generators.config.types import OperandShape, StageConfig


# Comparison operator evaluation functions
#: The answer key every true/false comparison question states. The answer is the
#: digit 1 or 0, and the COMPARE_QUERY prefixes ("True or false:", "Is") ask for a
#: verdict word, so without the key the question does not fix the answer form
#: (Q-DSL W3). Shared by the band-2 comparison stages 2.20-2.23 and 2.26. The key is in
#: words: a numeral in it would be a question number the tool lane's program never reads
#: (tool_records grounding, reject `ungrounded`).
TRUTH_ANSWER_KEY = "Answer one if true, zero if false."

COMPARISON_EVAL = {
    "lt": lambda a, b: a < b,
    "gt": lambda a, b: a > b,
    "le": lambda a, b: a <= b,
    "ge": lambda a, b: a >= b,
    "eq": lambda a, b: a == b,
    "ne": lambda a, b: a != b,
}

# Comparison operator spinners (for question variation)
COMPARISON_SPINNERS = {
    "lt": spin_lt,
    "gt": spin_gt,
    "le": spin_le,
    "ge": spin_ge,
    "eq": spin_eq,
    "ne": spin_ne,
}

# All comparison operator keys
COMPARISON_OPS_KEYS = list(COMPARISON_EVAL.keys())


def _signed_text(n: int) -> str:
    """An integer with thousands commas and the U+2212 minus glyph."""
    return f"{SCRATCH_MINUS}{format_answer(-n)}" if n < 0 else format_answer(n)


def _relation(a: int, b: int) -> str:
    return "<" if a < b else (">" if a > b else "=")


def _digit_steps(a: int, b: int) -> List[ReasoningStep]:
    """Compare two non-negative integers digit by digit from the left, as 4.9
    compares decimals: show both, then every equal digit pair up to and
    including the first pair that differs."""
    steps = [ReasoningStep(content=f"${format_answer(a)}$ vs ${format_answer(b)}$", operation="align")]
    width = max(len(str(a)), len(str(b)))
    for da, db in zip(str(a).zfill(width), str(b).zfill(width)):
        rel = _relation(int(da), int(db))
        steps.append(ReasoningStep(content=f"${da} {rel} {db}$", operation="compare_digit"))
        if rel != "=":
            break
    return steps


def comparison_steps(a: int, b: int, op_key: str) -> Tuple[ReasoningStep, ...]:
    """Decide ``a op b`` with every line true as written.

    The old trace restated the question's relation and then wrote its truth
    value: ``$25 > 73$`` then ``$= 0$``, so every false draw (half of 2.20-2.26)
    taught a false relation (Q-DSL W1, 2026-11-06). Now the trace establishes
    the TRUE relation between a and b, then evaluates the asked relation with an
    Iverson bracket, ``[P] = 1`` when P holds and ``0`` when it does not:

        $25$ vs $73$        (both non-negative: digit by digit, as 4.9 does)
        $2 < 7$
        $25 < 73$
        $[25 > 73] = 0$

    Two negatives compare their magnitudes and flip the order
    (``$4,386 < 8,046$`` then ``$−4,386 > −8,046$``); a negative against a
    non-negative is decided by sign (``$−7,729 < 0 < 7,502$``).
    """
    a_txt, b_txt = _signed_text(a), _signed_text(b)
    if a < 0 and b < 0:
        steps = _digit_steps(-a, -b)
        steps.append(ReasoningStep(content=f"${format_answer(-a)} {_relation(-a, -b)} {format_answer(-b)}$",
                                   operation="compare_magnitude"))
    elif a < 0 or b < 0:
        if a < 0:
            chain = f"{a_txt} < 0" if b == 0 else f"{a_txt} < 0 < {b_txt}"
        else:
            chain = f"0 > {b_txt}" if a == 0 else f"{a_txt} > 0 > {b_txt}"
        steps = [ReasoningStep(content=f"${chain}$", operation="compare_sign")]
    else:
        steps = _digit_steps(a, b)
    relation_line = f"${a_txt} {_relation(a, b)} {b_txt}$"
    if steps[-1].content != relation_line:
        steps.append(ReasoningStep(content=relation_line, operation="compare"))
    answer = 1 if COMPARISON_EVAL[op_key](a, b) else 0
    steps.append(ReasoningStep(content=f"$[{a_txt} {SCRATCH_OPS[op_key]} {b_txt}] = {answer}$", operation="result"))
    return tuple(steps)

# Fixed UTF-8 symbols for scratchpad (no variation)
SCRATCH_OPS = {
    "lt": "<",
    "gt": ">",
    "le": "≤",
    "ge": "≥",
    "eq": "=",
    "ne": "≠",
}


class ComparisonGenerator(ProblemGenerator):
    """
    Generator for comparison operation problems.

    Unlike arithmetic operations, comparisons:
    1. Return boolean results (0 or 1) instead of computed values
    2. Use 6 different operators randomly selected
    3. Generate pairs strategically based on operator

    The generator handles edge cases differently per operator:
    - For 'eq': ~40% equal, ~30% close (diff 1-3), ~30% standard
    - For 'ne': ~20% close (diff 1-3), ~80% standard (no equal)
    - For 'le'/'ge': ~15% equal (boundary), ~20% close, ~65% standard
    - For 'lt'/'gt': ~25% close, ~75% standard
    """

    def __init__(self, stage_id: str, config: StageConfig):
        """
        Initialize the comparison generator.

        Args:
            stage_id: String stage identifier (e.g., "2u", "2v")
            config: StageConfig with shape matrix
        """
        super().__init__()
        self._stage_id = stage_id
        self._config = config

    @property
    def stage(self) -> str:
        """Return the stage identifier."""
        return self._stage_id

    @property
    def domain(self) -> Domain:
        """Return the mathematical domain from config."""
        return self._config.domain

    @property
    def problem_types(self) -> List[str]:
        """Return the problem type from config."""
        return [self._config.problem_type]

    def _get_digit_range(self, num_digits: int) -> Tuple[int, int]:
        """Get min and max values for a number with given digit count."""
        if num_digits == 1:
            return (0, 9)
        min_val = 10 ** (num_digits - 1)
        max_val = 10**num_digits - 1
        return (min_val, max_val)

    def _generate_comparison_pair(
        self,
        digit_counts: List[int],
        difficulty: float,
        op_key: str,
        rng: random.Random,
    ) -> Tuple[int, int, str]:
        """
        Generate a pair (a, b) for comparison with edge case handling.

        Edge cases distribution varies based on operator:
        - For 'eq': ~40% equal, ~30% close (diff 1-3), ~30% standard
        - For 'ne': ~20% close (diff 1-3), ~80% standard (more variety)
        - For 'le'/'ge': ~15% equal (boundary), ~20% close, ~65% standard
        - For 'lt'/'gt': ~25% close, ~75% standard

        Args:
            digit_counts: List of allowed digit counts
            difficulty: Difficulty level (0.0-1.0)
            op_key: Operator key ('lt', 'gt', 'le', 'ge', 'eq', 'ne')
            rng: Random number generator

        Returns:
            Tuple of (a, b, edge_case_type)
        """
        case_roll = rng.random()

        # Randomly select digit counts for a and b independently (like original)
        a_digits = rng.choice(digit_counts)
        b_digits = rng.choice(digit_counts)

        a_min, a_max = self._get_digit_range(a_digits)
        b_min, b_max = self._get_digit_range(b_digits)

        edge_type = "standard"

        # Adjust thresholds based on operator
        if op_key == "eq":
            # For equality: 40% equal, 15% diff=1, 10% diff=2, 5% diff=3, 30% standard
            if case_roll < 0.40:
                a = rng.randint(a_min, a_max)
                b = a
                edge_type = "equal"
            elif case_roll < 0.55:
                a = rng.randint(a_min, a_max)
                b = a + rng.choice([-1, 1])
                if b < 0:
                    b = a + 1
                edge_type = "diff_1"
            elif case_roll < 0.65:
                a = rng.randint(a_min, a_max)
                b = a + rng.choice([-2, 2])
                if b < 0:
                    b = a + 2
                edge_type = "diff_2"
            elif case_roll < 0.70:
                a = rng.randint(a_min, a_max)
                b = a + rng.choice([-3, 3])
                if b < 0:
                    b = a + 3
                edge_type = "diff_3"
            else:
                a = rng.randint(a_min, a_max)
                b = rng.randint(b_min, b_max)
        elif op_key == "ne":
            # For not-equal: 10% diff=1, 10% diff=2, 80% standard (never equal)
            if case_roll < 0.10:
                a = rng.randint(a_min, a_max)
                b = a + rng.choice([-1, 1])
                if b < 0:
                    b = a + 1
                edge_type = "diff_1"
            elif case_roll < 0.20:
                a = rng.randint(a_min, a_max)
                b = a + rng.choice([-2, 2])
                if b < 0:
                    b = a + 2
                edge_type = "diff_2"
            else:
                a = rng.randint(a_min, a_max)
                b = rng.randint(b_min, b_max)
                # Ensure not equal for standard cases
                while b == a:
                    b = rng.randint(b_min, b_max)
        elif op_key in ("le", "ge"):
            # For le/ge: 15% equal (boundary test), 10% diff=1, 10% diff=2, 65% standard
            if case_roll < 0.15:
                a = rng.randint(a_min, a_max)
                b = a
                edge_type = "inclusive_boundary"
            elif case_roll < 0.25:
                a = rng.randint(a_min, a_max)
                b = a + rng.choice([-1, 1])
                if b < 0:
                    b = a + 1
                edge_type = "diff_1"
            elif case_roll < 0.35:
                a = rng.randint(a_min, a_max)
                b = a + rng.choice([-2, 2])
                if b < 0:
                    b = a + 2
                edge_type = "diff_2"
            else:
                a = rng.randint(a_min, a_max)
                b = rng.randint(b_min, b_max)
        else:  # lt, gt
            # For lt/gt: 12% diff=1, 13% diff=2, 75% standard
            if case_roll < 0.12:
                a = rng.randint(a_min, a_max)
                b = a + rng.choice([-1, 1])
                if b < 0:
                    b = a + 1
                edge_type = "diff_1"
            elif case_roll < 0.25:
                a = rng.randint(a_min, a_max)
                b = a + rng.choice([-2, 2])
                if b < 0:
                    b = a + 2
                edge_type = "diff_2"
            else:
                a = rng.randint(a_min, a_max)
                b = rng.randint(b_min, b_max)

        # 50% chance to swap a, b for variety
        if rng.random() < 0.5:
            a, b = b, a

        return a, b, edge_type

    def _get_digit_counts_list(self) -> List[int]:
        """
        Get the list of allowed digit counts from the shape matrix.

        Returns:
            List of unique digit counts from all shapes
        """
        shapes = self._config.shape_matrix.shapes
        digit_counts = []
        for shape in shapes:
            if shape.a_digits not in digit_counts:
                digit_counts.append(shape.a_digits)
            if shape.b_digits not in digit_counts:
                digit_counts.append(shape.b_digits)
        return sorted(set(digit_counts))

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        operand_shape: Optional[OperandShape] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """
        Generate a single comparison problem.

        Args:
            problem_type: Ignored (single type per generator)
            difficulty: Difficulty level 0.0-1.0
            max_digits: Legacy parameter (ignored)
            min_digits: Legacy parameter (ignored)
            operand_shape: Explicit shape to use (overrides matrix sampling)
            _rng: Random number generator for reproducibility

        Returns:
            A Problem instance with the comparison question and solution
        """
        # If _rng is provided, use it. Otherwise use global random module
        # This allows for both: random.seed(n) for backward compat
        # and _rng=Random(n) for v2 deterministic usage
        if _rng is not None:
            rng = _rng
        else:
            # Use a wrapper that delegates to global random module
            class GlobalRandom:
                @staticmethod
                def random():
                    return random.random()
                @staticmethod
                def randint(a, b):
                    return random.randint(a, b)
                @staticmethod
                def choice(seq):
                    return random.choice(seq)
            rng = GlobalRandom()

        # Select comparison operator
        op_key = rng.choice(COMPARISON_OPS_KEYS)

        # Get digit counts list
        digit_counts = self._get_digit_counts_list()

        # Generate pair with edge case handling
        # Note: operand_shape parameter is ignored for now to match original behavior
        # The original doesn't support explicit shape selection
        a, b, edge_type = self._generate_comparison_pair(
            digit_counts,
            difficulty,
            op_key,
            rng,
        )

        # Evaluate comparison
        result = COMPARISON_EVAL[op_key](a, b)
        answer = 1 if result else 0

        # Format numbers
        a_fmt = format_answer(a)
        b_fmt = format_answer(b)

        # Get display symbol (with spinning)
        op_display = COMPARISON_SPINNERS[op_key](rng)

        steps = comparison_steps(a, b, op_key)

        # Build question template
        question_template = f"{{{{COMPARE_QUERY}}}} ${a_fmt} {op_display} {b_fmt}$? {TRUTH_ANSWER_KEY}"

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=str(answer),
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPARE_QUERY": "COMPARE_QUERY"},
            numeric_answer=float(answer),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """
        Generate reasoning steps for a comparison problem.

        Args:
            problem_data: Dictionary with a, b, op_key, result keys

        Returns:
            Tuple of ReasoningStep instances
        """
        return comparison_steps(problem_data["a"], problem_data["b"], problem_data["op_key"])

    def validate(self, problem: Problem) -> bool:
        """
        Validate the generated problem.

        Args:
            problem: The Problem to validate

        Returns:
            True if valid, False otherwise
        """
        # Check that answer is 0 or 1
        if problem.numeric_answer not in (0.0, 1.0):
            return False
        return problem.numeric_answer is not None


# Factory functions for registry
def create_comparison_generator(stage_id: str, config: StageConfig) -> ComparisonGenerator:
    """
    Create a comparison generator for a given stage.

    Args:
        stage_id: Stage identifier (e.g., "2u", "2v")
        config: StageConfig for the stage

    Returns:
        ComparisonGenerator instance
    """
    return ComparisonGenerator(stage_id, config)


# =============================================================================
# Registry-registered generator classes
# =============================================================================

from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.config.arithmetic_stages import (
    # Curriculum stages 2u-2x (2.20-2.23)
    COMPARISON_2U_CONFIG,
    COMPARISON_2V_CONFIG,
    COMPARISON_2W_CONFIG,
    COMPARISON_2X_CONFIG,
)


# =============================================================================
# Curriculum stages 2u-2x (2.20-2.23)
# =============================================================================

@GeneratorRegistry.register("comparison_2u", override=True)
class Comparison2u(ComparisonGenerator):
    """Comparison generator for Stage 2u (2 digits) - curriculum stage 2.20."""

    def __init__(self):
        """Initialize with Stage 2u configuration."""
        super().__init__("2.20", COMPARISON_2U_CONFIG)


@GeneratorRegistry.register("comparison_2v", override=True)
class Comparison2v(ComparisonGenerator):
    """Comparison generator for Stage 2v (3-4 digits) - curriculum stage 2.21."""

    def __init__(self):
        """Initialize with Stage 2v configuration."""
        super().__init__("2.21", COMPARISON_2V_CONFIG)


@GeneratorRegistry.register("comparison_2w", override=True)
class Comparison2w(ComparisonGenerator):
    """Comparison generator for Stage 2w (5-6 digits) - curriculum stage 2.22."""

    def __init__(self):
        """Initialize with Stage 2w configuration."""
        super().__init__("2.22", COMPARISON_2W_CONFIG)


@GeneratorRegistry.register("comparison_2x", override=True)
class Comparison2x(ComparisonGenerator):
    """Comparison generator for Stage 2x (7-8 digits) - curriculum stage 2.23."""

    def __init__(self):
        """Initialize with Stage 2x configuration."""
        super().__init__("2.23", COMPARISON_2X_CONFIG)


__all__ = [
    "ComparisonGenerator",
    "create_comparison_generator",
    # Curriculum stages 2u-2x
    "Comparison2u",
    "Comparison2v",
    "Comparison2w",
    "Comparison2x",
]
