"""
Systems of equations generators for Stage 6 (Algebra I).

This module provides generators for:
- Systems of two linear equations with two variables (Stage 6)
- Substitution method problems (Stage 6)
- Elimination method problems (Stage 6)

All problems generate by picking x and y first, then constructing
equations that satisfy the solution.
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
from olympiad_data.core.digit_format import format_answer
from olympiad_data.core.symbol_spin import SCRATCH_MINUS, SCRATCH_PLUS, SCRATCH_TIMES


@GeneratorRegistry.register("systems_of_equations")
class SystemsOfEquationsGenerator(ProblemGenerator):
    """
    Generator for systems of two linear equations (Stage 6).

    Produces problems like:
    - "Solve the system: $2x + y = 7$ and $x - y = 2$" with answer "x = 3, y = 1"

    Generates by: pick x and y, then construct two equations ax + by = c
    that are satisfied by the chosen solution.
    """

    @property
    def stage(self) -> int:
        return 6

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "system_substitution",
            "system_elimination",
            "system_simple",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a system of equations problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        params = self.get_difficulty_params(difficulty)

        # Pick problem type if not specified
        if problem_type is None:
            if difficulty < 0.4:
                problem_type = "system_simple"
            else:
                problem_type = rng.choice(["system_substitution", "system_elimination"])

        # Pick solution (x, y) first
        x = rng.randint(params["val_min"], params["val_max"])
        y = rng.randint(params["val_min"], params["val_max"])

        if problem_type == "system_simple":
            return self._generate_simple(x, y, params, difficulty)
        elif problem_type == "system_substitution":
            return self._generate_substitution(x, y, params, difficulty, rng)
        else:  # system_elimination
            return self._generate_elimination(x, y, params, difficulty, rng)

    def _generate_simple(self, x: int, y: int, params: Dict, difficulty: float) -> Problem:
        """Generate simple system like x + y = c, x - y = d."""
        c1 = x + y
        c2 = x - y

        eq1 = f"x + y = {c1}"
        eq2 = f"x - y = {c2}"

        problem_data = {
            "x": x,
            "y": y,
            "eq1": eq1,
            "eq2": eq2,
            "a1": 1, "b1": 1, "c1": c1,
            "a2": 1, "b2": -1, "c2": c2,
            "problem_type": "system_simple",
            "method": "elimination",
        }
        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"{{{{SOLVE_QUERY}}}} the system: ${eq1}$ and ${eq2}$",
            steps=steps,
            answer=f"x = {format_answer(x)}, y = {format_answer(y)}",
            stage=self.stage,
            domain=self.domain,
            problem_type="system_simple",
            difficulty=difficulty,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
            numeric_answer=float(x),
            symbolic_answer=f"x = {x}, y = {y}",
        )

    def _generate_substitution(self, x: int, y: int, params: Dict, difficulty: float, rng) -> Problem:
        """Generate system suited for substitution: one equation easily solved for one variable.

        `rng` is the caller's stream (see `generate`). Every coefficient must be
        drawn through it -- reaching for the module-level `random` here is what
        made a seeded draw unreproducible even though `generate` bound `_rng`.
        """
        # First equation: y = mx + b form (or x = my + b)
        m = rng.randint(-params["coef_max"], params["coef_max"])
        if m == 0:
            m = 1
        b = y - m * x

        # Format first equation
        if m == 1:
            eq1 = f"y = x + {b}" if b >= 0 else f"y = x - {abs(b)}"
        elif m == -1:
            eq1 = f"y = -x + {b}" if b >= 0 else f"y = -x - {abs(b)}"
        else:
            eq1 = f"y = {m}x + {b}" if b >= 0 else f"y = {m}x - {abs(b)}"

        if b == 0:
            eq1 = f"y = {m}x" if m != 1 else "y = x"
            if m == -1:
                eq1 = "y = -x"

        # Second equation: ax + by = c. Reject draws where eq2 is linearly
        # dependent on eq1: eq1 (y=mx+b) is (m)x+(-1)y=-b, so the system is
        # degenerate (same line -> infinitely many solutions, but we would report
        # the seed (x,y) as THE unique answer) exactly when det = m*b2 + a2 == 0.
        a2 = rng.randint(1, params["coef_max"])
        b2 = rng.randint(1, params["coef_max"])
        if rng.random() < 0.5:
            b2 = -b2
        while m * b2 + a2 == 0:
            a2 = rng.randint(1, params["coef_max"])
            b2 = rng.randint(1, params["coef_max"])
            if rng.random() < 0.5:
                b2 = -b2
        c2 = a2 * x + b2 * y

        if b2 > 0:
            eq2 = f"{a2}x + {b2}y = {c2}"
        else:
            eq2 = f"{a2}x - {abs(b2)}y = {c2}"

        problem_data = {
            "x": x,
            "y": y,
            "eq1": eq1,
            "eq2": eq2,
            "m": m,
            "b": b,
            "a2": a2, "b2": b2, "c2": c2,
            "problem_type": "system_substitution",
            "method": "substitution",
        }
        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"{{{{SOLVE_QUERY}}}} the system: ${eq1}$ and ${eq2}$",
            steps=steps,
            answer=f"x = {format_answer(x)}, y = {format_answer(y)}",
            stage=self.stage,
            domain=self.domain,
            problem_type="system_substitution",
            difficulty=difficulty,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
            numeric_answer=float(x),
            symbolic_answer=f"x = {x}, y = {y}",
        )

    def _generate_elimination(self, x: int, y: int, params: Dict, difficulty: float, rng) -> Problem:
        """Generate system suited for elimination: coefficients easily cancel.

        `rng` is the caller's stream (see `generate`); see `_generate_substitution`.
        """
        # First equation: a1*x + b1*y = c1
        a1 = rng.randint(1, params["coef_max"])
        b1 = rng.randint(1, params["coef_max"])
        if rng.random() < 0.5:
            b1 = -b1
        c1 = a1 * x + b1 * y

        # Second equation with coefficient that cancels nicely
        # Either same coefficient for x or y (opposite sign) or multiple
        if rng.random() < 0.5:
            # Same coefficient for y, opposite sign
            a2 = rng.randint(1, params["coef_max"])
            b2 = -b1
            c2 = a2 * x + b2 * y
        else:
            # Same coefficient for x, opposite sign
            a2 = -a1
            b2 = rng.randint(1, params["coef_max"])
            # Reject b2 == -b1: with a2=-a1 that makes eq2 == -(eq1) (same line,
            # det = a1*(b1+b2) == 0 -> infinitely many solutions, not unique).
            while b2 == -b1:
                b2 = rng.randint(1, params["coef_max"])
            c2 = a2 * x + b2 * y

        # Format equations
        def format_eq(a, b, c):
            parts = []
            if a == 1:
                parts.append("x")
            elif a == -1:
                parts.append("-x")
            else:
                parts.append(f"{a}x")

            if b > 0:
                if b == 1:
                    parts.append("+ y")
                else:
                    parts.append(f"+ {b}y")
            elif b < 0:
                if b == -1:
                    parts.append("- y")
                else:
                    parts.append(f"- {abs(b)}y")

            return " ".join(parts) + f" = {c}"

        eq1 = format_eq(a1, b1, c1)
        eq2 = format_eq(a2, b2, c2)

        problem_data = {
            "x": x,
            "y": y,
            "eq1": eq1,
            "eq2": eq2,
            "a1": a1, "b1": b1, "c1": c1,
            "a2": a2, "b2": b2, "c2": c2,
            "problem_type": "system_elimination",
            "method": "elimination",
        }
        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"{{{{SOLVE_QUERY}}}} the system: ${eq1}$ and ${eq2}$",
            steps=steps,
            answer=f"x = {format_answer(x)}, y = {format_answer(y)}",
            stage=self.stage,
            domain=self.domain,
            problem_type="system_elimination",
            difficulty=difficulty,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
            numeric_answer=float(x),
            symbolic_answer=f"x = {x}, y = {y}",
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for system of equations."""
        method = problem_data["method"]
        x = problem_data["x"]
        y = problem_data["y"]

        if method == "substitution":
            return self._reasoning_substitution(problem_data)
        else:
            return self._reasoning_elimination(problem_data)

    def _reasoning_substitution(self, data: Dict) -> Tuple[ReasoningStep, ...]:
        """Generate substitution method reasoning."""
        x = data["x"]
        y = data["y"]
        eq1 = data["eq1"]
        eq2 = data["eq2"]
        m = data["m"]
        b = data["b"]
        a2 = data["a2"]
        b2 = data["b2"]
        c2 = data["c2"]

        steps = [
            ReasoningStep(
                content=f"{{{{SOLVE_FOR}}}} $x$ and $y$: ${eq1}$ and ${eq2}$",
                operation="setup",
            ),
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} From equation 1: ${eq1}$",
                operation="identify",
            ),
        ]

        # Substitute into second equation
        # a2*x + b2*(m*x + b) = c2
        # a2*x + b2*m*x + b2*b = c2
        # (a2 + b2*m)*x = c2 - b2*b

        coef_x = a2 + b2 * m
        const = c2 - b2 * b

        steps.append(ReasoningStep(
            content=f"${a2}x + {b2}({m}x + {b}) = {c2}$",
            operation="substitute",
            justification="substitution",
        ))

        steps.append(ReasoningStep(
            content=f"${a2}x + {b2 * m}x + {b2 * b} = {c2}$",
            operation="expand",
        ))

        steps.append(ReasoningStep(
            content=f"${coef_x}x = {const}$",
            operation="simplify",
        ))

        steps.append(ReasoningStep(
            content=f"$x = {x}$",
            operation="solve_x",
        ))

        # Find y by back-substitution
        steps.append(ReasoningStep(
            content=f"$y = {m}({x}) + {b} = {y}$",
            operation="back_substitute",
            justification="substitution",
        ))

        steps.append(ReasoningStep(
            content=f"{{{{THEREFORE}}}} $x = {x}$, $y = {y}$",
            operation="result",
        ))

        return tuple(steps)

    def _reasoning_elimination(self, data: Dict) -> Tuple[ReasoningStep, ...]:
        """Generate elimination method reasoning."""
        x = data["x"]
        y = data["y"]
        eq1 = data["eq1"]
        eq2 = data["eq2"]
        a1, b1, c1 = data["a1"], data["b1"], data["c1"]
        a2, b2, c2 = data["a2"], data["b2"], data["c2"]

        steps = [
            ReasoningStep(
                content=f"{{{{SOLVE_FOR}}}} $x$ and $y$: ${eq1}$ and ${eq2}$",
                operation="setup",
            ),
        ]

        # Determine which variable to eliminate
        if b1 + b2 == 0:
            # y coefficients cancel
            steps.append(ReasoningStep(
                content=f"${b1} + {b2} = 0$",
                operation="strategy",
                justification="coefficients cancel",
            ))

            # Add equations
            new_a = a1 + a2
            new_c = c1 + c2
            steps.append(ReasoningStep(
                content=f"$({a1} + {a2})x = {c1} + {c2}$",
                operation="add_equations",
            ))
            steps.append(ReasoningStep(
                content=f"${new_a}x = {new_c}$",
                operation="simplify",
            ))
            steps.append(ReasoningStep(
                content=f"$x = {x}$",
                operation="solve_x",
            ))

            # Substitute back
            steps.append(ReasoningStep(
                content=f"${a1}({x}) + {b1}y = {c1}$",
                operation="back_substitute",
                justification="substitution",
            ))
            y_coef_val = a1 * x
            steps.append(ReasoningStep(
                content=f"${b1}y = {c1} - {y_coef_val} = {c1 - y_coef_val}$",
                operation="isolate_y",
            ))
            steps.append(ReasoningStep(
                content=f"$y = {y}$",
                operation="solve_y",
            ))

        else:  # a1 + a2 == 0, x coefficients cancel
            steps.append(ReasoningStep(
                content=f"${a1} + {a2} = 0$",
                operation="strategy",
                justification="coefficients cancel",
            ))

            # Add equations
            new_b = b1 + b2
            new_c = c1 + c2
            steps.append(ReasoningStep(
                content=f"$({b1} + {b2})y = {c1} + {c2}$",
                operation="add_equations",
            ))
            steps.append(ReasoningStep(
                content=f"${new_b}y = {new_c}$",
                operation="simplify",
            ))
            steps.append(ReasoningStep(
                content=f"$y = {y}$",
                operation="solve_y",
            ))

            # Substitute back
            steps.append(ReasoningStep(
                content=f"${a1}x + {b1}({y}) = {c1}$",
                operation="back_substitute",
                justification="substitution",
            ))
            x_const_val = b1 * y
            steps.append(ReasoningStep(
                content=f"${a1}x = {c1} - {x_const_val} = {c1 - x_const_val}$",
                operation="isolate_x",
            ))
            steps.append(ReasoningStep(
                content=f"$x = {x}$",
                operation="solve_x",
            ))

        steps.append(ReasoningStep(
            content=f"{{{{THEREFORE}}}} $x = {x}$, $y = {y}$",
            operation="result",
        ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to coefficient and value ranges."""
        if difficulty < 0.3:
            return {"val_min": 1, "val_max": 5, "coef_max": 3}
        elif difficulty < 0.7:
            return {"val_min": 1, "val_max": 10, "coef_max": 5}
        else:
            return {"val_min": -5, "val_max": 10, "coef_max": 7}


def _sfmt(n: int) -> str:
    if n < 0:
        return f"{SCRATCH_MINUS}{abs(n):,}"
    return f"{n:,}"


def _sstep(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _seq(a: int, b: int, c: int) -> str:
    xpart = "x" if a == 1 else f"{_sfmt(a)}x"
    if b == 1:
        ypart = f"{SCRATCH_PLUS} y"
    elif b == -1:
        ypart = f"{SCRATCH_MINUS} y"
    elif b < 0:
        ypart = f"{SCRATCH_MINUS} {abs(b):,}y"
    else:
        ypart = f"{SCRATCH_PLUS} {b:,}y"
    return f"{xpart} {ypart} = {_sfmt(c)}"


@GeneratorRegistry.register("alg_system_lg", override=True)
class ResidualSystemLargeGenerator(ProblemGenerator):
    """6.6.4 — Large-coefficient 2x2 systems with explicit branches."""

    @property
    def stage(self) -> str:
        return "6.6.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["system_large_eliminate_x", "system_large_eliminate_y", "system_large_negative_solution", "system_large_zero_solution", "system_large_boundary_coefficients"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        if problem_type not in self.problem_types:
            problem_type = rng.choice(self.problem_types)
        if problem_type == "system_large_zero_solution":
            x, y = 0, rng.choice([1, 10, 99])
        elif problem_type == "system_large_negative_solution":
            x, y = -rng.choice([1, 9, 10]), rng.choice([-100, 99])
        else:
            x, y = rng.choice([9, 10, 99, 100]), rng.choice([-10, 1, 99])
        if problem_type == "system_large_boundary_coefficients":
            a1, b1, a2, b2 = 99, 100, 100, -99
        elif problem_type == "system_large_eliminate_y":
            a1, b1, a2, b2 = rng.choice([10, 99]), 100, rng.choice([9, 100]), -100
        else:
            a1, b1, a2, b2 = 100, rng.choice([9, -10]), -100, rng.choice([99, 100])
        c1 = a1 * x + b1 * y
        c2 = a2 * x + b2 * y
        eq1, eq2 = _seq(a1, b1, c1), _seq(a2, b2, c2)
        elim_x = a1 + a2 == 0
        if elim_x:
            by = b1 + b2
            cy = c1 + c2
            steps = (
                _sstep(eq1, "eq1"),
                _sstep(eq2, "eq2"),
                _sstep(f"({eq1}) {SCRATCH_PLUS} ({eq2})", "add"),
                _sstep(f"{_sfmt(by)}y = {_sfmt(cy)}", "eliminate_x"),
                _sstep(f"y = {_sfmt(y)}", "solve_y"),
                _sstep(f"{_sfmt(a1)}x {SCRATCH_PLUS} {_sfmt(b1 * y)} = {_sfmt(c1)}", "substitute"),
                _sstep(f"x = {_sfmt(x)}", "solve_x"),
            )
        else:
            ax = a1 + a2
            cx = c1 + c2
            steps = (
                _sstep(eq1, "eq1"),
                _sstep(eq2, "eq2"),
                _sstep(f"({eq1}) {SCRATCH_PLUS} ({eq2})", "add"),
                _sstep(f"{_sfmt(ax)}x = {_sfmt(cx)}", "eliminate_y"),
                _sstep(f"x = {_sfmt(x)}", "solve_x"),
                _sstep(f"{_sfmt(b1)}y = {_sfmt(c1)} {SCRATCH_MINUS} {_sfmt(a1 * x)}", "substitute"),
                _sstep(f"y = {_sfmt(y)}", "solve_y"),
            )
        answer = f"x = {_sfmt(x)}, y = {_sfmt(y)}"
        return Problem(
            question_template=f"Solve the system ${eq1}$ and ${eq2}$.",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            numeric_answer=float(x),
            symbolic_answer=answer,
        )

    def generate_reasoning(self, problem_data):
        return ()
