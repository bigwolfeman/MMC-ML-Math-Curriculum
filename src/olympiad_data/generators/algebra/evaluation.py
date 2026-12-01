"""
Variable evaluation generators for Stage 5 (Pre-Algebra).

This module provides generators for:
- Single variable evaluation (Stage 5.1)
- Expression evaluation with given variable value (Stage 5.1)

Produces problems like: "Evaluate $3x + 2$ when $x = 5$"
"""

import random
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import spin_cdot
from olympiad_data.core.digit_format import format_answer


@GeneratorRegistry.register("variable_evaluation")
class VariableEvaluationGenerator(ProblemGenerator):
    """
    Generator for variable evaluation problems (Stage 5.1).

    Produces problems like:
    - "Evaluate $3x + 2$ when $x = 5$" with answer "17"
    - "Evaluate $x^2 - 4$ when $x = 3$" with answer "5"
    - "Evaluate $2x + 3y$ when $x = 4$ and $y = 2$" with answer "14"

    Generates by: pick x (and y), then construct expression and compute result.
    """

    @property
    def stage(self) -> int:
        return 5

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "linear_single_var",
            "quadratic_single_var",
            "linear_two_var",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """Generate a variable evaluation problem."""
        rng = _rng if _rng is not None else random.Random()
        params = self.get_difficulty_params(difficulty)

        # Pick problem type if not specified
        if problem_type is None:
            if difficulty < 0.4:
                problem_type = "linear_single_var"
            elif difficulty < 0.7:
                problem_type = rng.choice(["linear_single_var", "quadratic_single_var"])
            else:
                problem_type = rng.choice(self.problem_types)

        if problem_type == "linear_single_var":
            return self._generate_linear_single(params, difficulty, rng)
        elif problem_type == "quadratic_single_var":
            return self._generate_quadratic_single(params, difficulty, rng)
        else:  # linear_two_var
            return self._generate_linear_two_var(params, difficulty, rng)

    def _generate_linear_single(self, params: Dict, difficulty: float, rng: random.Random) -> Problem:
        """Generate ax + b evaluation."""
        x = rng.randint(params["x_min"], params["x_max"])
        a = rng.randint(params["a_min"], params["a_max"])
        b = rng.randint(params["b_min"], params["b_max"])

        # Decide sign of b
        if rng.random() < 0.5:
            result = a * x + b
            expression = f"{a}x + {b}"
            b_signed = b
        else:
            result = a * x - b
            expression = f"{a}x - {b}"
            b_signed = -b

        problem_data = {
            "x": x,
            "a": a,
            "b": b_signed,
            "result": result,
            "expression": expression,
            "problem_type": "linear_single_var",
        }
        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${expression}$ when $x = {x:,}$",
            steps=steps,
            answer=format_answer(result),
            stage=self.stage,
            domain=self.domain,
            problem_type="linear_single_var",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def _generate_quadratic_single(self, params: Dict, difficulty: float, rng: random.Random) -> Problem:
        """Generate ax^2 + bx + c or x^2 + b evaluation."""
        x = rng.randint(params["x_min"], params["x_max"])

        if difficulty < 0.5:
            # Simple x^2 + b
            b = rng.randint(params["b_min"], params["b_max"])
            if rng.random() < 0.5:
                result = x * x + b
                expression = f"x^2 + {b}"
            else:
                result = x * x - b
                expression = f"x^2 - {b}"

            problem_data = {
                "x": x,
                "a": 1,
                "b": 0,
                "c": b if "+" in expression else -b,
                "result": result,
                "expression": expression,
                "problem_type": "quadratic_single_var",
                "simple": True,
                # Drawn HERE, from the seeded rng, not in generate_reasoning.
                # See the note on `cdot` in _reasoning_quadratic_single.
                "cdot": spin_cdot(rng),
            }
        else:
            # Full ax^2 + bx + c
            a = rng.randint(1, params["a_max"])
            b = rng.randint(params["b_min"], params["b_max"])
            c = rng.randint(params["b_min"], params["b_max"])

            result = a * x * x + b * x + c

            if a == 1:
                expression = f"x^2 + {b}x + {c}"
            else:
                expression = f"{a}x^2 + {b}x + {c}"

            problem_data = {
                "x": x,
                "a": a,
                "b": b,
                "c": c,
                "result": result,
                "expression": expression,
                "problem_type": "quadratic_single_var",
                "simple": False,
                "cdot": spin_cdot(rng),
            }

        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${expression}$ when $x = {x:,}$",
            steps=steps,
            answer=format_answer(result),
            stage=self.stage,
            domain=self.domain,
            problem_type="quadratic_single_var",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def _generate_linear_two_var(self, params: Dict, difficulty: float, rng: random.Random) -> Problem:
        """Generate ax + by evaluation."""
        x = rng.randint(params["x_min"], params["x_max"])
        y = rng.randint(params["x_min"], params["x_max"])
        a = rng.randint(params["a_min"], params["a_max"])
        b = rng.randint(params["a_min"], params["a_max"])

        result = a * x + b * y
        expression = f"{a}x + {b}y"

        problem_data = {
            "x": x,
            "y": y,
            "a": a,
            "b": b,
            "result": result,
            "expression": expression,
            "problem_type": "linear_two_var",
            "cdot": spin_cdot(rng),
        }
        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${expression}$ when $x = {x:,}$ and $y = {y:,}$",
            steps=steps,
            answer=format_answer(result),
            stage=self.stage,
            domain=self.domain,
            problem_type="linear_two_var",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for variable evaluation."""
        problem_type = problem_data["problem_type"]

        if problem_type == "linear_single_var":
            return self._reasoning_linear_single(problem_data)
        elif problem_type == "quadratic_single_var":
            return self._reasoning_quadratic_single(problem_data)
        else:  # linear_two_var
            return self._reasoning_linear_two_var(problem_data)

    def _reasoning_linear_single(self, data: Dict) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for ax + b."""
        x = data["x"]
        a = data["a"]
        b = data["b"]
        result = data["result"]
        expression = data["expression"]

        ax = a * x
        sign = "+" if b >= 0 else "-"
        abs_b = abs(b)

        steps = [
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} $x = {x:,}$",
                operation="substitute",
            ),
            ReasoningStep(
                content=f"${expression} = {a}({x:,}) {sign} {abs_b:,}$",
                operation="substitute",
            ),
            ReasoningStep(
                content=f"$= {ax:,} {sign} {abs_b:,}$",
                operation="multiply",
            ),
            ReasoningStep(
                content=f"$= {result:,}$",
                operation="result",
            ),
        ]

        return tuple(steps)

    def _reasoning_quadratic_single(self, data: Dict) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for quadratic."""
        x = data["x"]
        result = data["result"]
        expression = data["expression"]
        simple = data.get("simple", True)

        x_squared = x * x
        # NOT `spin_cdot()`. `core/symbol_spin.py:80` builds a FRESH, OS-seeded
        # `random.Random()` when no rng is passed, so a bare call is not merely
        # global-seeded -- it is unreachable by `random.seed()` at all. Called
        # from `generate_reasoning`, it made the same question emit `\cdot` or
        # `*` in the TRACE at random: a non-unique target at that position,
        # which is the one thing the pretraining contract forbids outright.
        # The glyph is now drawn once from the seeded rng in the `_generate_*`
        # method and carried in `problem_data`.
        cdot = data.get("cdot", "\\cdot")

        steps = [
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} $x = {x:,}$",
                operation="substitute",
            ),
        ]

        if simple:
            # x^2 + c form
            c = data["c"]
            steps.append(ReasoningStep(
                content=f"$x^2 = ({x:,})^2 = {x_squared:,}$",
                operation="square",
            ))
            sign = "+" if c >= 0 else "-"
            steps.append(ReasoningStep(
                content=f"${expression} = {x_squared:,} {sign} {abs(c):,} = {result:,}$",
                operation="compute",
            ))
        else:
            # ax^2 + bx + c form
            a = data["a"]
            b = data["b"]
            c = data["c"]
            ax2 = a * x_squared
            bx = b * x

            steps.append(ReasoningStep(
                content=f"$x^2 = ({x:,})^2 = {x_squared:,}$",
                operation="square",
            ))
            steps.append(ReasoningStep(
                content=f"${a}x^2 = {a} {cdot} {x_squared:,} = {ax2:,}$",
                operation="multiply_square",
            ))
            steps.append(ReasoningStep(
                content=f"${b}x = {b} {cdot} {x:,} = {bx:,}$",
                operation="multiply_x",
            ))
            steps.append(ReasoningStep(
                content=f"${ax2:,} + {bx:,} + {c:,} = {result:,}$",
                operation="add",
            ))

        steps.append(ReasoningStep(
            content=f"{{{{THEREFORE}}}} ${result:,}$",
            operation="result",
        ))

        return tuple(steps)

    def _reasoning_linear_two_var(self, data: Dict) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for ax + by."""
        x = data["x"]
        y = data["y"]
        a = data["a"]
        b = data["b"]
        result = data["result"]

        ax = a * x
        by = b * y
        cdot = data.get("cdot", "\\cdot")  # see _reasoning_quadratic_single

        steps = [
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} $x = {x:,}$, $y = {y:,}$",
                operation="substitute",
            ),
            ReasoningStep(
                content=f"${a}x = {a} {cdot} {x:,} = {ax:,}$",
                operation="compute_ax",
            ),
            ReasoningStep(
                content=f"${b}y = {b} {cdot} {y:,} = {by:,}$",
                operation="compute_by",
            ),
            ReasoningStep(
                content=f"${ax:,} + {by:,} = {result:,}$",
                operation="add",
            ),
            ReasoningStep(
                content=f"{{{{THEREFORE}}}} ${result:,}$",
                operation="result",
            ),
        ]

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to coefficient and value ranges."""
        if difficulty < 0.3:
            return {"x_min": 1, "x_max": 5, "a_min": 1, "a_max": 5, "b_min": 1, "b_max": 10}
        elif difficulty < 0.7:
            return {"x_min": 1, "x_max": 10, "a_min": 2, "a_max": 9, "b_min": 1, "b_max": 15}
        else:
            return {"x_min": 2, "x_max": 15, "a_min": 2, "a_max": 12, "b_min": 1, "b_max": 25}
