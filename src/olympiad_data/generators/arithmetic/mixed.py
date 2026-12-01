"""
Mixed operations and order of operations generator for Stage 2.

This module provides generators for:
- Order of operations (PEMDAS/BODMAS)
- Mixed arithmetic expressions
"""

import math
import random
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import spin_times, SCRATCH_TIMES, SCRATCH_DIV, SCRATCH_MINUS
from olympiad_data.core.digit_format import format_answer, to_pipe_format, to_comma_format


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


def _make_detailed_mul_steps(a: int, b: int, product: int) -> List[ReasoningStep]:
    """
    Generate detailed multiplication steps with decomposition and partial products.

    For multi-digit multipliers, decomposes into place values and shows each
    partial product calculation.

    Args:
        a: First operand (multiplicand)
        b: Second operand (multiplier, will be decomposed)
        product: The result (a * b)

    Returns:
        List of ReasoningStep objects showing the detailed multiplication

    Example for 3,992 × 7,572:
        $3,992 × 7,572$
        $= 3,992 × (7,000 + 500 + 70 + 2)$
        $= (3,992 × 7,000) + (3,992 × 500) + (3,992 × 70) + (3,992 × 2)$
        $3,992 × 2 = 7,984$
        $3,992 × 70 = 279,440$
        $3,992 × 500 = 1,996,000$
        $3,992 × 7,000 = 27,944,000$
        $= 30,227,424$
    """
    a_fmt = format_answer(a)
    b_fmt = format_answer(b)
    product_fmt = format_answer(product)

    # Decompose b into place values
    place_values = []
    temp_b = b
    multiplier = 1
    while temp_b > 0:
        digit = temp_b % 10
        if digit > 0:
            place_values.append(digit * multiplier)
        temp_b //= 10
        multiplier *= 10

    # Simple case: single non-zero place value (e.g., 5, 10, 20, 100)
    if len(place_values) == 1:
        return [
            ReasoningStep(content=f"${a_fmt} {SCRATCH_TIMES} {b_fmt}$", operation="setup"),
            ReasoningStep(content=f"$= {product_fmt}$", operation="compute"),
        ]

    steps = []

    # Step 1: Setup
    steps.append(ReasoningStep(content=f"${a_fmt} {SCRATCH_TIMES} {b_fmt}$", operation="setup"))

    # Step 2: Decompose b into place values (highest to lowest)
    decomp_str = " + ".join(format_answer(pv) for pv in reversed(place_values))
    steps.append(ReasoningStep(
        content=f"$= {a_fmt} {SCRATCH_TIMES} ({decomp_str})$",
        operation="decompose"
    ))

    # Step 3: Show distribution
    distrib_parts = [f"{a_fmt} {SCRATCH_TIMES} {format_answer(pv)}" for pv in reversed(place_values)]
    distrib_str = " + ".join(f"({part})" for part in distrib_parts)
    steps.append(ReasoningStep(
        content=f"$= {distrib_str}$",
        operation="distribute"
    ))

    # Steps 4+: Calculate each partial product (smallest to largest place)
    for pv in place_values:
        partial = a * pv
        partial_fmt = format_answer(partial)
        steps.append(ReasoningStep(
            content=f"${a_fmt} {SCRATCH_TIMES} {format_answer(pv)} = {partial_fmt}$",
            operation="partial"
        ))

    # Final step: Show result
    steps.append(ReasoningStep(content=f"$= {product_fmt}$", operation="compute"))

    return steps


@GeneratorRegistry.register("order_of_operations")
class OrderOfOperationsGenerator(ProblemGenerator):
    """
    Generator for order of operations problems (Stage 2).

    Produces problems that test PEMDAS/BODMAS rules:
    - Parentheses first
    - Multiplication/Division before Addition/Subtraction
    - Left to right for same precedence

    Examples:
    - "Calculate $3 + 4 \\times 5$?" → 23 (not 35)
    - "Calculate $(3 + 4) \\times 5$?" → 35
    - "Calculate $12 \\div 3 + 2 \\times 4$?" → 12
    """

    @property
    def stage(self) -> int:
        return 2

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return [
            "add_multiply",      # a + b × c
            "multiply_add",      # a × b + c
            "parentheses",       # (a + b) × c
            "three_operations",  # a + b × c - d
            "mixed_all",         # Various combinations
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs,
    ) -> Problem:
        """Generate an order of operations problem.

        Args:
            problem_type: Specific problem type or None for auto-select.
            difficulty: Difficulty level 0.0-1.0.
            max_digits: Maximum digits per operand (from stage config).
            min_digits: Minimum digits per operand (from stage config).
            **kwargs: Accepts `_rng`, the caller's random stream.

        This signature previously had no `**kwargs` and no `_rng`, so every
        seeded harness in the repo raised TypeError on this generator and
        silently skipped it. All operands are now drawn through the caller's
        stream so a seed replays the same problem.
        """
        rng = kwargs.get("_rng", random)

        if problem_type is None:
            problem_type = self._select_problem_type(difficulty, rng)

        if problem_type == "add_multiply":
            return self._generate_add_multiply(difficulty, max_digits, min_digits, rng)
        elif problem_type == "multiply_add":
            return self._generate_multiply_add(difficulty, max_digits, min_digits, rng)
        elif problem_type == "parentheses":
            return self._generate_parentheses(difficulty, max_digits, min_digits, rng)
        elif problem_type == "three_operations":
            return self._generate_three_ops(difficulty, max_digits, min_digits, rng)
        else:  # mixed_all
            return self._generate_mixed(difficulty, max_digits, min_digits, rng)

    def _select_problem_type(self, difficulty: float, rng) -> str:
        """Select problem type based on difficulty."""
        if difficulty < 0.3:
            return rng.choice(["add_multiply", "multiply_add"])
        elif difficulty < 0.6:
            return rng.choice(["add_multiply", "multiply_add", "parentheses"])
        else:
            return rng.choice(self.problem_types)

    def _get_max_answer(self, difficulty: float, max_digits: Optional[int] = None) -> int:
        """Get maximum allowed answer based on max_digits or difficulty.

        If max_digits is provided (from stage config), use that.
        Otherwise fall back to difficulty-based limits.

        Args:
            difficulty: Difficulty level 0.0-1.0.
            max_digits: Maximum operand digits from stage config.

        Returns:
            Maximum allowed answer value.
        """
        # If max_digits is provided, use it (+1 digit for answer)
        if max_digits is not None:
            # Answer can be 1 digit larger than operands
            return 10 ** (max_digits + 1) - 1

        # Fallback to difficulty-based limits
        if difficulty < 0.2:
            return 999
        elif difficulty < 0.4:
            return 9_999
        elif difficulty < 0.6:
            return 99_999
        elif difficulty < 0.8:
            return 999_999
        else:
            return 99_999_999

    def _generate_add_multiply(
        self,
        difficulty: float,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        rng=random,
    ) -> Problem:
        """Generate a + b × c type problem with detailed multiplication steps."""
        params = self._get_params(difficulty, max_digits)
        max_answer = self._get_max_answer(difficulty, max_digits)

        # The caller's rng also drives the symbol choice; a locally constructed
        # `random.Random()` here would be freshly seeded from the OS and defeat
        # seeding entirely.
        times_sym = spin_times(rng)

        for _ in range(10):  # Retry loop
            a = rng.randint(params["add_min"], params["add_max"])
            b = rng.randint(params["mul_min"], params["mul_max"])
            c = rng.randint(params["mul_min"], params["mul_max"])

            product = b * c
            result = a + product

            if 0 < result <= max_answer:
                break
        else:
            # Fallback to small values
            a, b, c = 5, 3, 4
            product = b * c
            result = a + product

        # Format results
        product_fmt = format_answer(product)
        result_fmt = format_answer(result)
        a_fmt, b_fmt, c_fmt = _fmt_operand(a), _fmt_operand(b), _fmt_operand(c)

        # Build steps: setup, detailed multiplication, then addition
        steps = [ReasoningStep(content=f"${a_fmt} + {b_fmt} {SCRATCH_TIMES} {c_fmt}$", operation="setup")]

        # Add detailed multiplication steps (skip setup, we already have it)
        mul_steps = _make_detailed_mul_steps(b, c, product)
        for step in mul_steps[1:]:  # Skip the setup step from mul_steps
            steps.append(step)

        # Show intermediate: a + product
        steps.append(ReasoningStep(content=f"$= {a_fmt} + {product_fmt}$", operation="add_setup"))

        # Final result
        steps.append(ReasoningStep(content=f"$= {result_fmt}$", operation="result"))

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
        difficulty: float,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        rng=random,
    ) -> Problem:
        """Generate a × b + c type problem with detailed multiplication steps."""
        params = self._get_params(difficulty, max_digits)
        max_answer = self._get_max_answer(difficulty, max_digits)

        times_sym = spin_times(rng)

        for _ in range(10):  # Retry loop
            a = rng.randint(params["mul_min"], params["mul_max"])
            b = rng.randint(params["mul_min"], params["mul_max"])
            c = rng.randint(params["add_min"], params["add_max"])

            product = a * b
            result = product + c

            if 0 < result <= max_answer:
                break
        else:
            # Fallback to small values
            a, b, c = 3, 4, 5
            product = a * b
            result = product + c

        # Format results
        product_fmt = format_answer(product)
        result_fmt = format_answer(result)
        a_fmt, b_fmt, c_fmt = _fmt_operand(a), _fmt_operand(b), _fmt_operand(c)

        # Build steps: setup, detailed multiplication, then addition
        steps = [ReasoningStep(content=f"${a_fmt} {SCRATCH_TIMES} {b_fmt} + {c_fmt}$", operation="setup")]

        # Add detailed multiplication steps (skip setup)
        mul_steps = _make_detailed_mul_steps(a, b, product)
        for step in mul_steps[1:]:
            steps.append(step)

        # Show intermediate: product + c
        steps.append(ReasoningStep(content=f"$= {product_fmt} + {c_fmt}$", operation="add_setup"))

        # Final result
        steps.append(ReasoningStep(content=f"$= {result_fmt}$", operation="result"))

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

    def _generate_parentheses(
        self,
        difficulty: float,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        rng=random,
    ) -> Problem:
        """Generate (a + b) × c or a × (b + c) type problem with detailed multiplication."""
        params = self._get_params(difficulty, max_digits)
        max_answer = self._get_max_answer(difficulty, max_digits)

        times_sym = spin_times(rng)

        # Randomly choose left or right grouping
        left_group = rng.choice([True, False])

        for _ in range(10):  # Retry loop
            a = rng.randint(params["add_min"], params["add_max"])
            b = rng.randint(params["add_min"], params["add_max"])
            c = rng.randint(params["mul_min"], params["mul_max"])

            if left_group:
                inner_sum = a + b
                result = inner_sum * c
            else:
                inner_sum = b + c
                result = a * inner_sum

            if 0 < result <= max_answer:
                break
        else:
            # Fallback to small values
            a, b, c = 3, 4, 2
            if left_group:
                inner_sum = a + b
                result = inner_sum * c
            else:
                inner_sum = b + c
                result = a * inner_sum

        # Format results
        inner_sum_fmt = format_answer(inner_sum)
        result_fmt = format_answer(result)
        a_fmt, b_fmt, c_fmt = _fmt_operand(a), _fmt_operand(b), _fmt_operand(c)

        if left_group:
            expr = f"({a_fmt} + {b_fmt}) {times_sym} {c_fmt}"
            # Steps: setup, simplify parentheses, detailed multiplication
            steps = [
                ReasoningStep(content=f"$({a_fmt} + {b_fmt}) {SCRATCH_TIMES} {c_fmt}$", operation="setup"),
                ReasoningStep(content=f"$= {inner_sum_fmt} {SCRATCH_TIMES} {c_fmt}$", operation="simplify"),
            ]
            # Add detailed multiplication steps (inner_sum × c)
            mul_steps = _make_detailed_mul_steps(inner_sum, c, result)
            for step in mul_steps[1:]:  # Skip setup
                steps.append(step)
        else:
            expr = f"{a_fmt} {times_sym} ({b_fmt} + {c_fmt})"
            # Steps: setup, simplify parentheses, detailed multiplication
            steps = [
                ReasoningStep(content=f"${a_fmt} {SCRATCH_TIMES} ({b_fmt} + {c_fmt})$", operation="setup"),
                ReasoningStep(content=f"$= {a_fmt} {SCRATCH_TIMES} {inner_sum_fmt}$", operation="simplify"),
            ]
            # Add detailed multiplication steps (a × inner_sum)
            mul_steps = _make_detailed_mul_steps(a, inner_sum, result)
            for step in mul_steps[1:]:  # Skip setup
                steps.append(step)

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

    def _generate_three_ops(
        self,
        difficulty: float,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        rng=random,
    ) -> Problem:
        """Generate a + b × c - d type problem with detailed multiplication."""
        params = self._get_params(difficulty, max_digits)
        max_answer = self._get_max_answer(difficulty, max_digits)

        times_sym = spin_times(rng)

        for _ in range(10):  # Retry loop
            a = rng.randint(params["add_min"], params["add_max"])
            b = rng.randint(params["mul_min"], params["mul_max"])
            c = rng.randint(params["mul_min"], params["mul_max"])
            d = rng.randint(1, max(1, params["add_min"]))  # Small to keep result positive

            product = b * c
            intermediate = a + product
            result = intermediate - d

            if 0 < result <= max_answer:
                break
        else:
            # Fallback to small values
            a, b, c, d = 5, 3, 4, 2
            product = b * c
            intermediate = a + product
            result = intermediate - d

        # Format results
        product_fmt = format_answer(product)
        intermediate_fmt = format_answer(intermediate)
        result_fmt = format_answer(result)
        a_fmt, b_fmt, c_fmt, d_fmt = _fmt_operand(a), _fmt_operand(b), _fmt_operand(c), _fmt_operand(d)

        # Build steps: setup, detailed multiplication, then add/subtract
        steps = [ReasoningStep(content=f"${a_fmt} + {b_fmt} {SCRATCH_TIMES} {c_fmt} {SCRATCH_MINUS} {d_fmt}$", operation="setup")]

        # Add detailed multiplication steps for b × c
        mul_steps = _make_detailed_mul_steps(b, c, product)
        for step in mul_steps[1:]:  # Skip setup
            steps.append(step)

        # Show: a + product - d
        steps.append(ReasoningStep(content=f"$= {a_fmt} + {product_fmt} {SCRATCH_MINUS} {d_fmt}$", operation="substitute"))

        # Show: intermediate - d
        steps.append(ReasoningStep(content=f"$= {intermediate_fmt} {SCRATCH_MINUS} {d_fmt}$", operation="add"))

        # Final result
        steps.append(ReasoningStep(content=f"$= {result_fmt}$", operation="result"))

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

    def _generate_mixed(
        self,
        difficulty: float,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        rng=random,
    ) -> Problem:
        """Generate various mixed expressions."""
        # For now, delegate to one of the other types
        chosen = rng.choice([
            self._generate_add_multiply,
            self._generate_multiply_add,
            self._generate_parentheses,
            self._generate_three_ops,
        ])
        problem = chosen(difficulty, max_digits, min_digits, rng)

        # Update problem type
        return Problem(
            question_template=problem.question_template,
            steps=problem.steps,
            answer=problem.answer,
            stage=problem.stage,
            domain=problem.domain,
            problem_type="mixed_all",
            difficulty=problem.difficulty,
            spin_slots=problem.spin_slots,
            numeric_answer=problem.numeric_answer,
        )

    def _get_params(self, difficulty: float, max_digits: Optional[int] = None) -> Dict[str, Any]:
        """Get parameters with constrained ranges to prevent answer explosion.

        Args:
            difficulty: Difficulty level 0.0-1.0.
            max_digits: Maximum operand digits from stage config.

        Returns:
            Dict with add_min, add_max, mul_min, mul_max.
        """
        # If max_digits is provided, use it directly
        if max_digits is not None:
            operand_max = 10 ** max_digits - 1  # e.g., max_digits=1 -> 9
            # For multiplication, use smaller operands to avoid explosion
            mul_max = min(operand_max, int(math.sqrt(10 ** (max_digits + 1))))
            return {
                "add_min": 1,
                "add_max": operand_max,
                "mul_min": 2,
                "mul_max": max(2, mul_max),
            }

        # Fallback to difficulty-based params
        max_answer = self._get_max_answer(difficulty)
        mul_max = min(99, int(math.sqrt(max_answer)))  # Cap multiplication operands
        add_max = min(999, max_answer // 10)  # Addition can be larger

        if difficulty < 0.2:
            return {"add_min": 1, "add_max": 20, "mul_min": 2, "mul_max": 9}
        elif difficulty < 0.4:
            return {"add_min": 1, "add_max": min(99, add_max), "mul_min": 2, "mul_max": min(15, mul_max)}
        elif difficulty < 0.6:
            return {"add_min": 1, "add_max": min(200, add_max), "mul_min": 2, "mul_max": min(30, mul_max)}
        elif difficulty < 0.8:
            return {"add_min": 10, "add_max": min(500, add_max), "mul_min": 5, "mul_max": min(50, mul_max)}
        else:
            return {"add_min": 10, "add_max": min(999, add_max), "mul_min": 5, "mul_max": min(99, mul_max)}

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Not used directly - each type generates its own steps."""
        return ()
