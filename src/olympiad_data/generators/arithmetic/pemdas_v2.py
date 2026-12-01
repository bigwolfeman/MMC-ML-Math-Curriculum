"""
PEMDAS/Order of Operations generators v2 for Stages 2.16-2.19.

This module provides config-driven generators for order of operations problems:
- Stage 2.16: PEMDAS with 1-2 digit operands
- Stage 2.17: PEMDAS with 3-4 digit operands
- Stage 2.18: PEMDAS with 5-6 digit operands
- Stage 2.19: PEMDAS with 7-8 digit operands

These generators produce true multi-operator expressions that test understanding of:
- Multiplication/Division before Addition/Subtraction (precedence)
- Left-to-right evaluation for same-precedence operations
- Parentheses-first evaluation

Problem types:
- add_multiply: a + b * c (multiplication before addition)
- multiply_add: a * b + c (multiplication first)
- div_add: a / b + c (division before addition)
- add_div: a + b / c (division before addition)
- parentheses: (a + b) * c or a * (b + c) (parentheses first)
- left_to_right: a * b / c (same precedence, left to right)
- three_operations: a + b * c - d (multiple operations)

Design:
- Config-driven with StageConfig for digit ranges and difficulty tiers
- Deterministic via _rng parameter for reproducibility
- Clean division (integer results only)
- Consistent scratchpad format showing order of operations
"""

import random
from typing import Any, Dict, List, Optional, Tuple

from olympiad_data.generators.base import (
    Domain,
    Problem,
    ProblemGenerator,
    ReasoningStep,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.digit_format import format_answer, to_comma_format
from olympiad_data.core.symbol_spin import (
    spin_times,
    spin_div,
    SCRATCH_TIMES,
    SCRATCH_DIV,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
)
from olympiad_data.generators.reasoning.arithmetic import (
    compute_carry_pattern,
    compute_borrow_pattern,
    PlaceValueMultiplicationStrategy,
)

_mul_strategy = PlaceValueMultiplicationStrategy()

# Import long division helper for embedding division steps in PEMDAS scratchpads
from olympiad_data.generators.arithmetic.substage_basic import _make_long_division_steps


def _mul_steps(a: int, b: int) -> Tuple[ReasoningStep, ...]:
    """Generate multiplication decomposition steps for embedding in PEMDAS scratchpads.

    Drops the 'distribute' step to save 44-57 tokens per multiplication.
    The decompose step shows the breakdown plan; partials execute it.
    The distribute step mechanically restates both and is redundant in
    PEMDAS context where multiplication is a sub-skill, not the concept
    being taught.
    """
    steps = _mul_strategy.generate_steps({"a": a, "b": b, "result": a * b})
    return tuple(s for s in steps if s.operation != "distribute")


def _div_steps(dividend: int, divisor: int) -> Tuple[ReasoningStep, ...]:
    """Generate long division steps for embedding in PEMDAS scratchpads.

    Returns the interior division steps (no setup, no final result) for
    dividend ÷ divisor. These replace the old single-line magic jump.
    """
    quotient = dividend // divisor
    all_steps = _make_long_division_steps(dividend, divisor, quotient)
    # Strip setup (first) and result (last) — caller provides its own context
    return all_steps[1:-1]


def _fmt_operand(n: int) -> str:
    """Format an operand for question templates.

    Uses comma formatting for numbers >= 1000 to improve readability.
    Numbers < 1000 are returned as plain strings.

    Args:
        n: Integer operand value.

    Returns:
        Formatted string, e.g., "4,384,420" for large numbers.
    """
    if abs(n) >= 1000:
        return to_comma_format(n)
    return str(n)


class PEMDASGenerator(ProblemGenerator):
    """
    Base class for PEMDAS/Order of Operations generators.

    Generates multi-operator expressions testing order of operations rules.
    Subclasses configure digit ranges via StageConfig.

    Problem types generated:
    - add_multiply: a + b * c
    - multiply_add: a * b + c
    - div_add: a / b + c
    - add_div: a + b / c
    - parentheses: (a + b) * c or a * (b + c)
    - left_to_right: a * b / c
    - three_operations: a + b * c - d
    """

    # Problem type list - all types are available at all difficulties
    PROBLEM_TYPES = [
        "add_multiply",      # a + b * c
        "multiply_add",      # a * b + c
        "div_add",           # a / b + c
        "add_div",           # a + b / c
        "parentheses",       # (a + b) * c or a * (b + c)
        "left_to_right",     # a * b / c (same precedence)
        "three_operations",  # a + b * c - d
    ]

    def __init__(
        self,
        stage_id: str,
        config: "StageConfig",
        type_weights: Optional[Dict[str, float]] = None,
    ):
        """
        Initialize PEMDAS generator.

        Args:
            stage_id: Stage identifier (e.g., "2.16", "2.17", "2.18", "2.19")
            config: StageConfig with digit ranges and difficulty tiers
            type_weights: Optional dict mapping problem type names to sampling
                weights. Types not in the dict get weight 1.0. E.g.,
                {"three_operations": 3.0} makes three_operations 3x more likely.
        """
        super().__init__()
        self._stage_id = stage_id
        self._config = config
        self._type_weights = type_weights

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
        """Return all available problem types."""
        return self.PROBLEM_TYPES

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        """
        Generate a PEMDAS problem.

        Args:
            problem_type: Specific problem type or None for random selection.
            difficulty: Difficulty level 0.0-1.0
            _rng: Random number generator for reproducibility
            **kwargs: Legacy parameters (ignored)

        Returns:
            A Problem instance with the generated question and solution
        """
        rng = _rng if _rng is not None else random.Random()

        # Get difficulty parameters
        params = self._config.get_params_for_difficulty(difficulty)

        # Build available problem types based on config params
        available_types = ["add_multiply", "multiply_add"]

        # Add division types if allowed (default False - must be explicitly enabled)
        if params.get("allow_division", False):
            available_types.extend(["div_add", "add_div", "left_to_right"])

        # Add three_operations if num_operations >= 3
        if params.get("num_operations", 2) >= 3:
            available_types.append("three_operations")

        # Add parentheses if allowed (default False - must be explicitly enabled)
        if params.get("allow_parentheses", False):
            available_types.append("parentheses")

        # Select problem type
        if problem_type is None:
            if self._type_weights:
                weights = [self._type_weights.get(t, 1.0) for t in available_types]
                problem_type = rng.choices(available_types, weights=weights, k=1)[0]
            else:
                problem_type = rng.choice(available_types)
        elif problem_type not in available_types:
            # If requested type not available, fall back to a random available one
            problem_type = rng.choice(available_types)

        # Generate based on problem type
        if problem_type == "add_multiply":
            return self._generate_add_multiply(params, difficulty, rng)
        elif problem_type == "multiply_add":
            return self._generate_multiply_add(params, difficulty, rng)
        elif problem_type == "div_add":
            return self._generate_div_add(params, difficulty, rng)
        elif problem_type == "add_div":
            return self._generate_add_div(params, difficulty, rng)
        elif problem_type == "parentheses":
            return self._generate_parentheses(params, difficulty, rng)
        elif problem_type == "left_to_right":
            return self._generate_left_to_right(params, difficulty, rng)
        elif problem_type == "three_operations":
            return self._generate_three_ops(params, difficulty, rng)
        else:
            # Fallback to add_multiply
            return self._generate_add_multiply(params, difficulty, rng)

    def _get_operand(self, params: Dict[str, Any], rng: random.Random) -> int:
        """Get a random operand in the configured range."""
        return rng.randint(params["operand_min"], params["operand_max"])

    def _get_mul_operand(self, params: Dict[str, Any], rng: random.Random) -> int:
        """Get a random multiplication operand (smaller to control result size)."""
        return rng.randint(2, params["mul_operand_max"])

    def _get_div_operand(self, params: Dict[str, Any], rng: random.Random) -> int:
        """Get a random division operand."""
        return rng.randint(2, params["div_operand_max"])

    def _generate_add_multiply(
        self,
        params: Dict[str, Any],
        difficulty: float,
        rng: random.Random,
    ) -> Problem:
        """Generate a + b * c type problem (multiplication before addition)."""
        # Get operands
        a = self._get_operand(params, rng)
        b = self._get_mul_operand(params, rng)
        c = self._get_mul_operand(params, rng)

        product = b * c
        result = a + product

        # Get symbol for question
        times_sym = spin_times(rng)

        # Format operands
        a_fmt = _fmt_operand(a)
        b_fmt = _fmt_operand(b)
        c_fmt = _fmt_operand(c)
        product_fmt = format_answer(product)
        result_fmt = format_answer(result)

        # Build scratchpad showing order of operations (pure math, no natural language)
        steps = [
            ReasoningStep(content=f"${a_fmt} + {b_fmt} {SCRATCH_TIMES} {c_fmt}$", operation="setup"),
        ]
        steps.extend(_mul_steps(b, c))
        steps.extend([
            ReasoningStep(content=f"${a_fmt} + {product_fmt}$", operation="add"),
            ReasoningStep(content=compute_carry_pattern(a, product), operation="carry"),
            ReasoningStep(content=f"$= {result_fmt}$", operation="result"),
        ])

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_fmt} + {b_fmt} {times_sym} {c_fmt}$?",
            steps=tuple(steps),
            answer=format_answer(result),
            stage=self.stage,
            domain=self.domain,
            problem_type="add_multiply",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def _generate_multiply_add(
        self,
        params: Dict[str, Any],
        difficulty: float,
        rng: random.Random,
    ) -> Problem:
        """Generate a * b + c type problem (multiplication first)."""
        # Get operands
        a = self._get_mul_operand(params, rng)
        b = self._get_mul_operand(params, rng)
        c = self._get_operand(params, rng)

        product = a * b
        result = product + c

        # Get symbol for question
        times_sym = spin_times(rng)

        # Format operands
        a_fmt = _fmt_operand(a)
        b_fmt = _fmt_operand(b)
        c_fmt = _fmt_operand(c)
        product_fmt = format_answer(product)
        result_fmt = format_answer(result)

        # Build scratchpad (pure math, no natural language)
        steps = [
            ReasoningStep(content=f"${a_fmt} {SCRATCH_TIMES} {b_fmt} + {c_fmt}$", operation="setup"),
        ]
        steps.extend(_mul_steps(a, b))
        steps.extend([
            ReasoningStep(content=f"${product_fmt} + {c_fmt}$", operation="add"),
            ReasoningStep(content=compute_carry_pattern(product, c), operation="carry"),
            ReasoningStep(content=f"$= {result_fmt}$", operation="result"),
        ])

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_fmt} {times_sym} {b_fmt} + {c_fmt}$?",
            steps=tuple(steps),
            answer=format_answer(result),
            stage=self.stage,
            domain=self.domain,
            problem_type="multiply_add",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def _generate_div_add(
        self,
        params: Dict[str, Any],
        difficulty: float,
        rng: random.Random,
    ) -> Problem:
        """Generate a / b + c type problem (division before addition)."""
        # Generate clean division: divisor * quotient = dividend
        divisor = self._get_div_operand(params, rng)
        quotient = rng.randint(2, max(2, params["operand_max"] // 10))
        dividend = divisor * quotient

        c = self._get_operand(params, rng)
        result = quotient + c

        # Get symbol for question
        div_sym = spin_div(rng)

        # Format operands
        dividend_fmt = _fmt_operand(dividend)
        divisor_fmt = _fmt_operand(divisor)
        c_fmt = _fmt_operand(c)
        quotient_fmt = format_answer(quotient)
        result_fmt = format_answer(result)

        # Build scratchpad with full long division decomposition
        steps = [
            ReasoningStep(content=f"${dividend_fmt} {SCRATCH_DIV} {divisor_fmt} + {c_fmt}$", operation="setup"),
        ]
        steps.extend(_div_steps(dividend, divisor))
        steps.extend([
            ReasoningStep(content=f"$= {quotient_fmt}$", operation="compute"),
            ReasoningStep(content=f"${quotient_fmt} + {c_fmt}$", operation="add"),
            ReasoningStep(content=compute_carry_pattern(quotient, c), operation="carry"),
            ReasoningStep(content=f"$= {result_fmt}$", operation="result"),
        ])

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${dividend_fmt} {div_sym} {divisor_fmt} + {c_fmt}$?",
            steps=tuple(steps),
            answer=format_answer(result),
            stage=self.stage,
            domain=self.domain,
            problem_type="div_add",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def _generate_add_div(
        self,
        params: Dict[str, Any],
        difficulty: float,
        rng: random.Random,
    ) -> Problem:
        """Generate a + b / c type problem (division before addition)."""
        a = self._get_operand(params, rng)

        # Generate clean division: divisor * quotient = dividend
        divisor = self._get_div_operand(params, rng)
        quotient = rng.randint(2, max(2, params["mul_operand_max"]))
        dividend = divisor * quotient

        result = a + quotient

        # Get symbol for question
        div_sym = spin_div(rng)

        # Format operands
        a_fmt = _fmt_operand(a)
        dividend_fmt = _fmt_operand(dividend)
        divisor_fmt = _fmt_operand(divisor)
        quotient_fmt = format_answer(quotient)
        result_fmt = format_answer(result)

        # Build scratchpad with full long division decomposition
        steps = [
            ReasoningStep(content=f"${a_fmt} + {dividend_fmt} {SCRATCH_DIV} {divisor_fmt}$", operation="setup"),
        ]
        steps.extend(_div_steps(dividend, divisor))
        steps.extend([
            ReasoningStep(content=f"$= {quotient_fmt}$", operation="compute"),
            ReasoningStep(content=f"${a_fmt} + {quotient_fmt}$", operation="add"),
            ReasoningStep(content=compute_carry_pattern(a, quotient), operation="carry"),
            ReasoningStep(content=f"$= {result_fmt}$", operation="result"),
        ])

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_fmt} + {dividend_fmt} {div_sym} {divisor_fmt}$?",
            steps=tuple(steps),
            answer=format_answer(result),
            stage=self.stage,
            domain=self.domain,
            problem_type="add_div",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def _generate_parentheses(
        self,
        params: Dict[str, Any],
        difficulty: float,
        rng: random.Random,
    ) -> Problem:
        """Generate (a + b) * c or a * (b + c) type problem (parentheses first)."""
        left_group = rng.choice([True, False])

        a = self._get_operand(params, rng)
        b = self._get_operand(params, rng)
        c = self._get_mul_operand(params, rng)

        # Get symbol for question
        times_sym = spin_times(rng)

        if left_group:
            # (a + b) * c
            inner_sum = a + b
            result = inner_sum * c

            a_fmt = _fmt_operand(a)
            b_fmt = _fmt_operand(b)
            c_fmt = _fmt_operand(c)
            inner_fmt = format_answer(inner_sum)
            result_fmt = format_answer(result)

            expr = f"({a_fmt} + {b_fmt}) {times_sym} {c_fmt}"
            steps = [
                ReasoningStep(content=f"$({a_fmt} + {b_fmt}) {SCRATCH_TIMES} {c_fmt}$", operation="setup"),
                ReasoningStep(content=f"${a_fmt} + {b_fmt}$", operation="parentheses"),
                ReasoningStep(content=compute_carry_pattern(a, b), operation="carry"),
                ReasoningStep(content=f"$= {inner_fmt}$", operation="compute"),
            ]
            steps.extend(_mul_steps(inner_sum, c))
        else:
            # a * (b + c) - swap a with c FIRST so multiplier is reasonable
            # Original: a=operand (large), c=mul_operand (small)
            # After swap: a=small, c=large, giving "small × (b + large)"
            a, c = c, a

            inner_sum = b + c
            result = a * inner_sum

            a_fmt = _fmt_operand(a)
            b_fmt = _fmt_operand(b)
            c_fmt = _fmt_operand(c)
            inner_fmt = format_answer(inner_sum)
            result_fmt = format_answer(result)

            expr = f"{a_fmt} {times_sym} ({b_fmt} + {c_fmt})"
            steps = [
                ReasoningStep(content=f"${a_fmt} {SCRATCH_TIMES} ({b_fmt} + {c_fmt})$", operation="setup"),
                ReasoningStep(content=f"${b_fmt} + {c_fmt}$", operation="parentheses"),
                ReasoningStep(content=compute_carry_pattern(b, c), operation="carry"),
                ReasoningStep(content=f"$= {inner_fmt}$", operation="compute"),
            ]
            steps.extend(_mul_steps(a, inner_sum))

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${expr}$?",
            steps=tuple(steps),
            answer=format_answer(result),
            stage=self.stage,
            domain=self.domain,
            problem_type="parentheses",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def _generate_left_to_right(
        self,
        params: Dict[str, Any],
        difficulty: float,
        rng: random.Random,
    ) -> Problem:
        """Generate a * b / c type problem (same precedence, left to right)."""
        # Generate so that a * b is divisible by c
        c = self._get_div_operand(params, rng)
        # quotient is what we want as final result
        quotient = rng.randint(2, max(2, params["operand_max"] // 10))
        # product = a * b = quotient * c
        product = quotient * c

        # Factor product into a * b
        # Find a reasonable factor pair
        a = rng.randint(2, max(2, min(params["mul_operand_max"], product // 2)))
        # Ensure clean division
        while product % a != 0 and a > 2:
            a -= 1
        b = product // a

        # Get symbols for question
        times_sym = spin_times(rng)
        div_sym = spin_div(rng)

        # Format operands
        a_fmt = _fmt_operand(a)
        b_fmt = _fmt_operand(b)
        c_fmt = _fmt_operand(c)
        product_fmt = format_answer(product)
        result_fmt = format_answer(quotient)

        # Build scratchpad (pure math, no natural language)
        steps = [
            ReasoningStep(content=f"${a_fmt} {SCRATCH_TIMES} {b_fmt} {SCRATCH_DIV} {c_fmt}$", operation="setup"),
        ]
        steps.extend(_mul_steps(a, b))
        steps.extend(_div_steps(product, c))
        steps.extend([
            ReasoningStep(content=f"$= {result_fmt}$", operation="result"),
        ])

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_fmt} {times_sym} {b_fmt} {div_sym} {c_fmt}$?",
            steps=tuple(steps),
            answer=format_answer(quotient),
            stage=self.stage,
            domain=self.domain,
            problem_type="left_to_right",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(quotient),
        )

    def _generate_three_ops(
        self,
        params: Dict[str, Any],
        difficulty: float,
        rng: random.Random,
    ) -> Problem:
        """Generate a + b * c - d type problem (three operations)."""
        a = self._get_operand(params, rng)
        b = self._get_mul_operand(params, rng)
        c = self._get_mul_operand(params, rng)

        product = b * c
        intermediate = a + product

        # d should be smaller than intermediate to keep result positive
        d_max = max(1, min(intermediate - 1, params["operand_max"]))
        d = rng.randint(1, d_max)
        result = intermediate - d

        # Get symbol for question
        times_sym = spin_times(rng)

        # Format operands
        a_fmt = _fmt_operand(a)
        b_fmt = _fmt_operand(b)
        c_fmt = _fmt_operand(c)
        d_fmt = _fmt_operand(d)
        product_fmt = format_answer(product)
        intermediate_fmt = format_answer(intermediate)
        result_fmt = format_answer(result)

        # Build scratchpad (pure math, no natural language)
        steps = [
            ReasoningStep(content=f"${a_fmt} + {b_fmt} {SCRATCH_TIMES} {c_fmt} {SCRATCH_MINUS} {d_fmt}$", operation="setup"),
        ]
        steps.extend(_mul_steps(b, c))
        steps.extend([
            ReasoningStep(content=f"${a_fmt} + {product_fmt}$", operation="add"),
            ReasoningStep(content=compute_carry_pattern(a, product), operation="carry"),
            ReasoningStep(content=f"$= {intermediate_fmt}$", operation="compute"),
            ReasoningStep(content=f"${intermediate_fmt} {SCRATCH_MINUS} {d_fmt}$", operation="subtract"),
            ReasoningStep(content=compute_borrow_pattern(intermediate, d), operation="borrow"),
            ReasoningStep(content=f"$= {result_fmt}$", operation="result"),
        ])

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_fmt} + {b_fmt} {times_sym} {c_fmt} - {d_fmt}$?",
            steps=tuple(steps),
            answer=format_answer(result),
            stage=self.stage,
            domain=self.domain,
            problem_type="three_operations",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Not used directly - each problem type generates its own steps."""
        return ()


# =============================================================================
# Stage 2.16: PEMDAS (1-2 digit)
# =============================================================================

@GeneratorRegistry.register("pemdas_1_2digit")
class PEMDAS_1_2digit(PEMDASGenerator):
    """PEMDAS generator for Stage 2.16 (1-2 digit operands).

    Generates order of operations problems with 1-2 digit numbers:
    - 2 + 3 * 4 = 14 (not 20)
    - (5 - 2) * 3 = 9
    - 12 / 3 + 2 * 4 = 12
    - 6 * 2 / 3 = 4 (left to right)
    """

    def __init__(self):
        """Initialize with Stage 2.16 configuration."""
        from olympiad_data.generators.config.arithmetic_stages import PEMDAS_1_2_DIGIT_CONFIG

        super().__init__(
            stage_id="2.16",
            config=PEMDAS_1_2_DIGIT_CONFIG,
        )


# =============================================================================
# Stage 2.16.1: PEMDAS Substage 1 - +/− and × only (2-op, 1-20)
# =============================================================================

@GeneratorRegistry.register("pemdas_1_2digit_1")
class PEMDAS_1_2digit_1(PEMDASGenerator):
    """PEMDAS generator for Substage 2.16.1 (1-20, +/− and × only, 2-op).

    Generates simple order of operations problems:
    - 5 + 3 × 4 = 17
    - 12 × 2 + 7 = 31
    - 8 + 6 × 3 − 5 would be allowed but limited to 2 ops

    NO division in this substage.
    """

    def __init__(self):
        """Initialize with Substage 2.16.1 configuration."""
        from olympiad_data.generators.config.arithmetic_stages import PEMDAS_1_2_DIGIT_1_CONFIG

        super().__init__(
            stage_id="2.16.1",
            config=PEMDAS_1_2_DIGIT_1_CONFIG,
        )


# =============================================================================
# Stage 2.16.2: PEMDAS Substage 2 - adds ÷ (2-op, 1-50)
# =============================================================================

@GeneratorRegistry.register("pemdas_1_2digit_2")
class PEMDAS_1_2digit_2(PEMDASGenerator):
    """PEMDAS generator for Substage 2.16.2 (1-50, includes ÷, 2-op).

    Adds division to the mix:
    - 20 ÷ 4 + 7 = 12
    - 8 + 15 ÷ 3 = 13
    - 6 × 7 ÷ 2 = 21

    All operations now included except parentheses.
    """

    def __init__(self):
        """Initialize with Substage 2.16.2 configuration."""
        from olympiad_data.generators.config.arithmetic_stages import PEMDAS_1_2_DIGIT_2_CONFIG

        super().__init__(
            stage_id="2.16.2",
            config=PEMDAS_1_2_DIGIT_2_CONFIG,
        )


# =============================================================================
# Stage 2.16.3: PEMDAS Substage 3 - all + parens (3-op, 1-99)
# =============================================================================

@GeneratorRegistry.register("pemdas_1_2digit_3")
class PEMDAS_1_2digit_3(PEMDASGenerator):
    """PEMDAS generator for Substage 2.16.3 (1-99, all ops + parens, 3-op).

    Full PEMDAS with parentheses:
    - 12 + 8 × 5 − 3 = 49
    - (7 + 3) × 4 = 40
    - 15 ÷ 3 + 2 × 6 = 17
    - (20 − 5) ÷ 3 = 5

    3 operations, full range 1-99.
    """

    def __init__(self):
        """Initialize with Substage 2.16.3 configuration."""
        from olympiad_data.generators.config.arithmetic_stages import PEMDAS_1_2_DIGIT_3_CONFIG

        super().__init__(
            stage_id="2.16.3",
            config=PEMDAS_1_2_DIGIT_3_CONFIG,
        )


# =============================================================================
# Stage 2.17: PEMDAS (3-4 digit)
# =============================================================================

@GeneratorRegistry.register("pemdas_3_4digit")
class PEMDAS_3_4digit(PEMDASGenerator):
    """PEMDAS generator for Stage 2.17 (3-4 digit operands).

    Generates order of operations problems with 3-4 digit numbers.
    Same patterns as 2.16 but with larger operands.
    """

    def __init__(self):
        """Initialize with Stage 2.17 configuration."""
        from olympiad_data.generators.config.arithmetic_stages import PEMDAS_3_4_DIGIT_CONFIG

        super().__init__(
            stage_id="2.17",
            config=PEMDAS_3_4_DIGIT_CONFIG,
        )


# =============================================================================
# Stage 2.17.1: PEMDAS Substage 1 - +/− and × only (2-op, 100-500)
# =============================================================================

@GeneratorRegistry.register("pemdas_3_4digit_1")
class PEMDAS_3_4digit_1(PEMDASGenerator):
    """PEMDAS generator for Substage 2.17.1 (100-500, no ÷, 2-op).

    Introduces PEMDAS with 3-4 digit numbers:
    - 345 + 12 × 8 = 441
    - 250 × 15 + 120 = 3,870
    - Only +/− and × (NO DIVISION yet)
    - 2 operations only
    - Multipliers kept to 2-20 to control result size
    """

    def __init__(self):
        """Initialize with Substage 2.17.1 configuration."""
        from olympiad_data.generators.config.arithmetic_stages import PEMDAS_3_4_DIGIT_1_CONFIG

        super().__init__(
            stage_id="2.17.1",
            config=PEMDAS_3_4_DIGIT_1_CONFIG,
        )


# =============================================================================
# Stage 2.17.2: PEMDAS Substage 2 - adds ÷ (2-op, 100-2,000)
# =============================================================================

@GeneratorRegistry.register("pemdas_3_4digit_2")
class PEMDAS_3_4digit_2(PEMDASGenerator):
    """PEMDAS generator for Substage 2.17.2 (100-2,000, includes ÷, 2-op).

    Adds division to the mix:
    - 1,200 ÷ 40 + 350 = 380
    - 150 + 840 ÷ 12 = 220
    - 450 × 8 ÷ 6 = 600

    All operations now included except parentheses.
    2 operations only.
    """

    def __init__(self):
        """Initialize with Substage 2.17.2 configuration."""
        from olympiad_data.generators.config.arithmetic_stages import PEMDAS_3_4_DIGIT_2_CONFIG

        super().__init__(
            stage_id="2.17.2",
            config=PEMDAS_3_4_DIGIT_2_CONFIG,
        )


# =============================================================================
# Stage 2.17.3: PEMDAS Substage 3 - parentheses only (2-op, 100-2,000)
# =============================================================================

@GeneratorRegistry.register("pemdas_3_4digit_3")
class PEMDAS_3_4digit_3(PEMDASGenerator):
    """PEMDAS generator for Substage 2.17.3 (100-2,000, parentheses, 2-op).

    Introduces parentheses as the ONE new concept:
    - (345 + 150) × 8 = 3,960
    - 12 × (500 + 200) = 8,400

    Same number range as 2.17.2, isolates the parentheses concept.
    """

    def __init__(self):
        """Initialize with Substage 2.17.3 configuration."""
        from olympiad_data.generators.config.arithmetic_stages import PEMDAS_3_4_DIGIT_3_CONFIG

        super().__init__(
            stage_id="2.17.3",
            config=PEMDAS_3_4_DIGIT_3_CONFIG,
        )


# =============================================================================
# Stage 2.17.4: PEMDAS Substage 4 - three operations (no parens, 100-2,000)
# =============================================================================

@GeneratorRegistry.register("pemdas_3_4digit_4")
class PEMDAS_3_4digit_4(PEMDASGenerator):
    """PEMDAS generator for Substage 2.17.4 (100-2,000, 3-op, no parens).

    Introduces 3-operation expressions as the ONE new concept:
    - 500 + 12 × 8 − 300 = 296
    - 1,200 ÷ 4 + 150 × 3 = 750

    Same number range as 2.17.2-3, isolates multi-operation chains.
    """

    def __init__(self):
        """Initialize with Substage 2.17.4 configuration."""
        from olympiad_data.generators.config.arithmetic_stages import PEMDAS_3_4_DIGIT_4_CONFIG

        super().__init__(
            stage_id="2.17.4",
            config=PEMDAS_3_4_DIGIT_4_CONFIG,
            # three_operations is the ONE new concept in this substage;
            # all other types are already mastered from 2.17.1-2.17.3.
            # 3x weight → ~38% three_operations vs ~12% each for the 5 review types.
            type_weights={"three_operations": 3.0},
        )


# =============================================================================
# Stage 2.17.5: PEMDAS Substage 5 - full PEMDAS (3-op, 100-9,999)
# =============================================================================

@GeneratorRegistry.register("pemdas_3_4digit_5")
class PEMDAS_3_4digit_5(PEMDASGenerator):
    """PEMDAS generator for Substage 2.17.5 (100-9,999, all ops + parens, 3-op).

    Full PEMDAS combining all previously learned concepts at full range:
    - (1,500 + 2,000) × 3 = 10,500
    - 5,000 + 300 × 20 − 1,200 = 9,800
    - 8,000 ÷ 40 + 150 × 3 = 650

    All operations and parentheses included. 3 operations.
    Full 3-4 digit range up to 9,999.
    """

    def __init__(self):
        """Initialize with Substage 2.17.5 configuration."""
        from olympiad_data.generators.config.arithmetic_stages import PEMDAS_3_4_DIGIT_5_CONFIG

        super().__init__(
            stage_id="2.17.5",
            config=PEMDAS_3_4_DIGIT_5_CONFIG,
        )


# =============================================================================
# Stage 2.18: PEMDAS (5-6 digit)
# =============================================================================

@GeneratorRegistry.register("pemdas_5_6digit")
class PEMDAS_5_6digit(PEMDASGenerator):
    """PEMDAS generator for Stage 2.18 (5-6 digit operands).

    Generates order of operations problems with 5-6 digit numbers.
    Same patterns as 2.16 but with larger operands.
    """

    def __init__(self):
        """Initialize with Stage 2.18 configuration."""
        from olympiad_data.generators.config.arithmetic_stages import PEMDAS_5_6_DIGIT_CONFIG

        super().__init__(
            stage_id="2.18",
            config=PEMDAS_5_6_DIGIT_CONFIG,
        )


# =============================================================================
# Stage 2.18.1: PEMDAS Substage 1 - +/− and × only (2-op, 10k-50k)
# =============================================================================

@GeneratorRegistry.register("pemdas_5_6digit_1")
class PEMDAS_5_6digit_1(PEMDASGenerator):
    """PEMDAS generator for Substage 2.18.1 (10k-50k, +/− and × only, 2-op).

    Generates simple order of operations problems:
    - 12,345 + 23,456 × 12 = 293,817
    - 30,000 × 25 + 15,000 = 765,000

    NO division in this substage. Multipliers are 2-50.
    """

    # Override PROBLEM_TYPES to exclude division
    PROBLEM_TYPES = [
        "add_multiply",      # a + b * c
        "multiply_add",      # a * b + c
        # NO div_add
        # NO add_div
        # NO parentheses (saved for substage 3)
        # NO left_to_right (uses division)
        # NO three_operations (3-op, saved for substage 3)
    ]

    def __init__(self):
        """Initialize with Substage 2.18.1 configuration."""
        from olympiad_data.generators.config.arithmetic_stages import PEMDAS_5_6_DIGIT_1_CONFIG

        super().__init__(
            stage_id="2.18.1",
            config=PEMDAS_5_6_DIGIT_1_CONFIG,
        )


# =============================================================================
# Stage 2.18.2: PEMDAS Substage 2 - adds ÷ (2-op, 10k-200k)
# =============================================================================

@GeneratorRegistry.register("pemdas_5_6digit_2")
class PEMDAS_5_6digit_2(PEMDASGenerator):
    """PEMDAS generator for Substage 2.18.2 (10k-200k, includes ÷, 2-op).

    Adds division to the mix:
    - 100,000 ÷ 25 + 50,000 = 54,000
    - 15,000 + 120,000 ÷ 30 = 19,000
    - 80,000 × 15 ÷ 40 = 30,000

    All operations now included except parentheses (2-op limit).
    """

    # Override PROBLEM_TYPES to exclude 3-op and parentheses
    PROBLEM_TYPES = [
        "add_multiply",      # a + b * c
        "multiply_add",      # a * b + c
        "div_add",           # a / b + c
        "add_div",           # a + b / c
        # NO parentheses (saved for substage 3)
        "left_to_right",     # a * b / c
        # NO three_operations (3-op, saved for substage 3)
    ]

    def __init__(self):
        """Initialize with Substage 2.18.2 configuration."""
        from olympiad_data.generators.config.arithmetic_stages import PEMDAS_5_6_DIGIT_2_CONFIG

        super().__init__(
            stage_id="2.18.2",
            config=PEMDAS_5_6_DIGIT_2_CONFIG,
        )


# =============================================================================
# Stage 2.18.3: PEMDAS Substage 3 - all + parens (3-op, 10k-999k)
# =============================================================================

@GeneratorRegistry.register("pemdas_5_6digit_3")
class PEMDAS_5_6digit_3(PEMDASGenerator):
    """PEMDAS generator for Substage 2.18.3 (10k-999k, all ops + parens, 3-op).

    Full PEMDAS with parentheses:
    - 50,000 + 20,000 × 30 − 100,000 = 550,000
    - (150,000 + 50,000) × 12 = 2,400,000
    - 500,000 ÷ 25 + 100,000 × 5 = 520,000
    - (800,000 − 200,000) ÷ 30 = 20,000

    3 operations, full range 10k-999k.
    """

    # Use all problem types (default PROBLEM_TYPES from base class)

    def __init__(self):
        """Initialize with Substage 2.18.3 configuration."""
        from olympiad_data.generators.config.arithmetic_stages import PEMDAS_5_6_DIGIT_3_CONFIG

        super().__init__(
            stage_id="2.18.3",
            config=PEMDAS_5_6_DIGIT_3_CONFIG,
        )


# =============================================================================
# Stage 2.19: PEMDAS (7-8 digit)
# =============================================================================

@GeneratorRegistry.register("pemdas_7_8digit")
class PEMDAS_7_8digit(PEMDASGenerator):
    """PEMDAS generator for Stage 2.19 (7-8 digit operands).

    Generates order of operations problems with 7-8 digit numbers.
    Same patterns as 2.16 but with larger operands.
    """

    def __init__(self):
        """Initialize with Stage 2.19 configuration."""
        from olympiad_data.generators.config.arithmetic_stages import PEMDAS_7_8_DIGIT_CONFIG

        super().__init__(
            stage_id="2.19",
            config=PEMDAS_7_8_DIGIT_CONFIG,
        )


__all__ = [
    "PEMDASGenerator",
    "PEMDAS_1_2digit",
    "PEMDAS_1_2digit_1",  # Substage 2.16.1
    "PEMDAS_1_2digit_2",  # Substage 2.16.2
    "PEMDAS_1_2digit_3",  # Substage 2.16.3
    "PEMDAS_3_4digit",
    "PEMDAS_3_4digit_1",  # Substage 2.17.1
    "PEMDAS_3_4digit_2",  # Substage 2.17.2
    "PEMDAS_3_4digit_3",  # Substage 2.17.3
    "PEMDAS_3_4digit_4",  # Substage 2.17.4
    "PEMDAS_3_4digit_5",  # Substage 2.17.5
    "PEMDAS_5_6digit",
    "PEMDAS_5_6digit_1",  # Substage 2.18.1
    "PEMDAS_5_6digit_2",  # Substage 2.18.2
    "PEMDAS_5_6digit_3",  # Substage 2.18.3
    "PEMDAS_7_8digit",
]
