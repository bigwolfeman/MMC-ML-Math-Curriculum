"""
Quadratic equation generators for Stage 6 (Algebra I).

This module provides generators for:
- Factoring-based quadratic equations (Stage 6)
- Quadratic formula problems (Stage 6)

All problems generate by picking roots first, then constructing
the equation to ensure integer or clean solutions.
"""

import random
import math
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import spin_pm, spin_sqrt
from olympiad_data.core.symbol_spin import SCRATCH_DIV, SCRATCH_MINUS, SCRATCH_PLUS, SCRATCH_TIMES


@GeneratorRegistry.register("quadratic_factoring")
class QuadraticFactoringGenerator(ProblemGenerator):
    """
    Generator for quadratic equations solvable by factoring (Stage 6).

    Produces problems like:
    - "Solve $x^2 - 5x + 6 = 0$" with answer "x = 2, 3"
    - "Solve $x^2 + 2x - 15 = 0$" with answer "x = -5, 3"

    Generates by: pick two roots r1 and r2, then construct (x - r1)(x - r2) = 0.
    Expands to x^2 - (r1+r2)x + r1*r2 = 0.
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
            "quadratic_factor_positive",
            "quadratic_factor_mixed",
            "quadratic_factor_negative",
            "quadratic_factor_zero_root",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a quadratic factoring problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        params = self.get_difficulty_params(difficulty)

        # Pick problem type if not specified
        if problem_type is None:
            problem_type = rng.choice(self.problem_types)

        # Generate roots based on problem type
        if problem_type == "quadratic_factor_positive":
            # Both roots positive
            r1 = rng.randint(1, params["root_max"])
            r2 = rng.randint(1, params["root_max"])
        elif problem_type == "quadratic_factor_negative":
            # Both roots negative
            r1 = -rng.randint(1, params["root_max"])
            r2 = -rng.randint(1, params["root_max"])
        elif problem_type == "quadratic_factor_zero_root":
            # One root is zero
            r1 = 0
            r2 = rng.randint(1, params["root_max"]) * rng.choice([-1, 1])
        else:  # quadratic_factor_mixed
            # One positive, one negative
            r1 = rng.randint(1, params["root_max"])
            r2 = -rng.randint(1, params["root_max"])

        # Ensure r1 <= r2 for consistent ordering
        if r1 > r2:
            r1, r2 = r2, r1

        # Construct coefficients: x^2 - (r1+r2)x + r1*r2 = 0
        # Which is x^2 + bx + c = 0 where b = -(r1+r2), c = r1*r2
        b = -(r1 + r2)
        c = r1 * r2

        # Format equation string
        equation = self._format_quadratic(1, b, c)

        problem_data = {
            "r1": r1,
            "r2": r2,
            "a": 1,
            "b": b,
            "c": c,
            "equation": equation,
            "problem_type": problem_type,
        }
        steps = self.generate_reasoning(problem_data)

        # Format answer
        if r1 == r2:
            answer = f"x = {r1}"
            numeric_answer = float(r1)
        else:
            answer = f"x = {r1}, {r2}"
            numeric_answer = float(r1)  # Use first root for grading

        return Problem(
            question_template=f"{{{{SOLVE_QUERY}}}} ${equation}$",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
            numeric_answer=numeric_answer,
            symbolic_answer=f"x = {r1} or x = {r2}" if r1 != r2 else f"x = {r1}",
        )

    def _format_quadratic(self, a: int, b: int, c: int) -> str:
        """Format ax^2 + bx + c = 0 as a LaTeX string."""
        parts = []

        # x^2 term
        if a == 1:
            parts.append("x^2")
        elif a == -1:
            parts.append("-x^2")
        else:
            parts.append(f"{a}x^2")

        # x term
        if b != 0:
            if b > 0:
                if b == 1:
                    parts.append("+ x")
                else:
                    parts.append(f"+ {b}x")
            else:
                if b == -1:
                    parts.append("- x")
                else:
                    parts.append(f"- {abs(b)}x")

        # constant term
        if c != 0:
            if c > 0:
                parts.append(f"+ {c}")
            else:
                parts.append(f"- {abs(c)}")

        return " ".join(parts) + " = 0"

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for quadratic factoring."""
        r1 = problem_data["r1"]
        r2 = problem_data["r2"]
        a = problem_data["a"]
        b = problem_data["b"]
        c = problem_data["c"]

        steps = [
            ReasoningStep(
                content=f"{{{{SOLVE_FOR}}}} $x$: ${self._format_quadratic(a, b, c)}$",
                operation="setup",
            ),
        ]

        # Show factoring insight
        sum_val = r1 + r2
        prod_val = r1 * r2

        steps.append(ReasoningStep(
            content=f"$p + q = {-b}$, $p \\times q = {c}$",
            operation="identify",
            justification="factor conditions",
        ))

        # Show the numbers
        steps.append(ReasoningStep(
            content=f"{{{{OBSERVE}}}} ${r1} + {r2} = {sum_val}$ and ${r1} \\times {r2} = {prod_val}$",
            operation="find_factors",
        ))

        # Show factored form
        factor1 = f"(x - {r1})" if r1 >= 0 else f"(x + {abs(r1)})"
        factor2 = f"(x - {r2})" if r2 >= 0 else f"(x + {abs(r2)})"

        steps.append(ReasoningStep(
            content=f"{{{{THEREFORE}}}} ${factor1}{factor2} = 0$",
            operation="factor",
        ))

        # Zero product property
        steps.append(ReasoningStep(
            content=f"${factor1} = 0$ or ${factor2} = 0$",
            operation="apply_zero_product",
            justification="zero product property",
        ))

        # Solutions
        if r1 == r2:
            steps.append(ReasoningStep(
                content=f"$x = {r1}$ (double root)",
                operation="solve",
            ))
        else:
            steps.append(ReasoningStep(
                content=f"$x = {r1}$ or $x = {r2}$",
                operation="solve",
            ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to root ranges."""
        if difficulty < 0.3:
            return {"root_max": 5}
        elif difficulty < 0.7:
            return {"root_max": 9}
        else:
            return {"root_max": 12}


@GeneratorRegistry.register("quadratic_formula")
class QuadraticFormulaGenerator(ProblemGenerator):
    """
    Generator for quadratic equations requiring the quadratic formula (Stage 6).

    Produces problems like:
    - "Solve $2x^2 + 5x - 3 = 0$"
    - "Solve $x^2 - 4x + 1 = 0$"

    Generates by: pick discriminant type and roots, construct equation.
    For simplicity, we ensure integer or simple rational solutions.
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
            "quadratic_formula_integer",
            "quadratic_formula_rational",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a quadratic formula problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        params = self.get_difficulty_params(difficulty)

        # Pick problem type if not specified
        if problem_type is None:
            if difficulty < 0.5:
                problem_type = "quadratic_formula_integer"
            else:
                problem_type = rng.choice(self.problem_types)

        if problem_type == "quadratic_formula_integer":
            return self._generate_integer_solutions(params, difficulty)
        else:
            return self._generate_rational_solutions(params, difficulty)

    def _generate_integer_solutions(self, params: Dict, difficulty: float) -> Problem:
        """Generate with integer roots using leading coefficient > 1."""
        # Pick roots
        r1 = random.randint(-params["root_max"], params["root_max"])
        r2 = random.randint(-params["root_max"], params["root_max"])

        if r1 > r2:
            r1, r2 = r2, r1

        # Leading coefficient
        a = random.randint(2, params["a_max"])

        # Construct: a(x - r1)(x - r2) = ax^2 - a(r1+r2)x + a*r1*r2
        b = -a * (r1 + r2)
        c = a * r1 * r2

        equation = self._format_quadratic(a, b, c)

        problem_data = {
            "r1": r1,
            "r2": r2,
            "a": a,
            "b": b,
            "c": c,
            "equation": equation,
            "problem_type": "quadratic_formula_integer",
        }
        steps = self.generate_reasoning(problem_data)

        if r1 == r2:
            answer = f"x = {r1}"
        else:
            answer = f"x = {r1}, {r2}"

        return Problem(
            question_template=f"{{{{SOLVE_QUERY}}}} ${equation}$",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="quadratic_formula_integer",
            difficulty=difficulty,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
            numeric_answer=float(r1),
            symbolic_answer=f"x = {r1}, {r2}" if r1 != r2 else f"x = {r1}",
        )

    def _generate_rational_solutions(self, params: Dict, difficulty: float) -> Problem:
        """Generate with rational roots: (px - q)(rx - s) = 0."""
        # Generate rational roots p/q and r/s in simplest form
        # We'll use: roots are n1/d1 and n2/d2

        d1 = random.randint(2, params["a_max"])
        n1 = random.randint(1, params["root_max"])
        if random.random() < 0.5:
            n1 = -n1

        d2 = random.randint(2, params["a_max"])
        n2 = random.randint(1, params["root_max"])
        if random.random() < 0.5:
            n2 = -n2

        # Ensure they're different
        while n1 * d2 == n2 * d1:
            n2 = random.randint(1, params["root_max"])

        # Equation: (d1*x - n1)(d2*x - n2) = 0
        # Expands to: d1*d2*x^2 - (d1*n2 + d2*n1)*x + n1*n2 = 0
        a = d1 * d2
        b = -(d1 * n2 + d2 * n1)
        c = n1 * n2

        equation = self._format_quadratic(a, b, c)

        # Format roots as fractions
        def gcd(x, y):
            while y:
                x, y = y, x % y
            return abs(x)

        g1 = gcd(abs(n1), d1)
        r1_num, r1_den = n1 // g1, d1 // g1
        if r1_den < 0:
            r1_num, r1_den = -r1_num, -r1_den

        g2 = gcd(abs(n2), d2)
        r2_num, r2_den = n2 // g2, d2 // g2
        if r2_den < 0:
            r2_num, r2_den = -r2_num, -r2_den

        # Order roots
        if r1_num / r1_den > r2_num / r2_den:
            r1_num, r1_den, r2_num, r2_den = r2_num, r2_den, r1_num, r1_den

        problem_data = {
            "r1_num": r1_num,
            "r1_den": r1_den,
            "r2_num": r2_num,
            "r2_den": r2_den,
            "a": a,
            "b": b,
            "c": c,
            "equation": equation,
            "problem_type": "quadratic_formula_rational",
        }
        steps = self.generate_reasoning(problem_data)

        # Format answer
        r1_str = f"\\frac{{{r1_num}}}{{{r1_den}}}" if r1_den != 1 else str(r1_num)
        r2_str = f"\\frac{{{r2_num}}}{{{r2_den}}}" if r2_den != 1 else str(r2_num)
        answer = f"x = {r1_str}, {r2_str}"

        return Problem(
            question_template=f"{{{{SOLVE_QUERY}}}} ${equation}$",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="quadratic_formula_rational",
            difficulty=difficulty,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
            numeric_answer=float(r1_num) / float(r1_den),
            symbolic_answer=answer,
        )

    def _format_quadratic(self, a: int, b: int, c: int) -> str:
        """Format ax^2 + bx + c = 0 as a LaTeX string."""
        parts = []

        # x^2 term
        if a == 1:
            parts.append("x^2")
        elif a == -1:
            parts.append("-x^2")
        else:
            parts.append(f"{a}x^2")

        # x term
        if b != 0:
            if b > 0:
                if b == 1:
                    parts.append("+ x")
                else:
                    parts.append(f"+ {b}x")
            else:
                if b == -1:
                    parts.append("- x")
                else:
                    parts.append(f"- {abs(b)}x")

        # constant term
        if c != 0:
            if c > 0:
                parts.append(f"+ {c}")
            else:
                parts.append(f"- {abs(c)}")

        return " ".join(parts) + " = 0"

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps using quadratic formula."""
        a = problem_data["a"]
        b = problem_data["b"]
        c = problem_data["c"]
        problem_type = problem_data["problem_type"]

        discriminant = b * b - 4 * a * c

        # Get symbol variants for this problem
        pm_sym = spin_pm()
        sqrt_sym = spin_sqrt(f"b^2 - 4ac")

        steps = [
            ReasoningStep(
                content=f"{{{{SOLVE_FOR}}}} $x$: ${self._format_quadratic(a, b, c)}$",
                operation="setup",
            ),
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} $a = {a}$, $b = {b}$, $c = {c}$",
                operation="identify_coefficients",
            ),
            ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} $x = \\frac{{-b {pm_sym} {sqrt_sym}}}{{2a}}$",
                operation="formula",
                justification="quadratic formula",
            ),
        ]

        # Calculate discriminant
        steps.append(ReasoningStep(
            content=f"$b^2 - 4ac = ({b})^2 - 4({a})({c}) = {b*b} - {4*a*c} = {discriminant}$",
            operation="discriminant",
        ))

        # Square root of discriminant
        sqrt_disc = int(math.sqrt(discriminant))
        sqrt_disc_str = spin_sqrt(str(discriminant))
        steps.append(ReasoningStep(
            content=f"${sqrt_disc_str} = {sqrt_disc}$",
            operation="sqrt",
        ))

        # Solutions
        neg_b = -b
        two_a = 2 * a
        x1 = (neg_b - sqrt_disc) // two_a
        x2 = (neg_b + sqrt_disc) // two_a

        steps.append(ReasoningStep(
            content=f"$x = \\frac{{{neg_b} {pm_sym} {sqrt_disc}}}{{{two_a}}}$",
            operation="substitute",
        ))

        if problem_type == "quadratic_formula_integer":
            r1, r2 = problem_data["r1"], problem_data["r2"]
            if r1 == r2:
                steps.append(ReasoningStep(
                    content=f"$x = {r1}$ (double root)",
                    operation="result",
                ))
            else:
                steps.append(ReasoningStep(
                    content=f"$x = {r1}$ or $x = {r2}$",
                    operation="result",
                ))
        else:
            r1_num, r1_den = problem_data["r1_num"], problem_data["r1_den"]
            r2_num, r2_den = problem_data["r2_num"], problem_data["r2_den"]
            r1_str = f"\\frac{{{r1_num}}}{{{r1_den}}}" if r1_den != 1 else str(r1_num)
            r2_str = f"\\frac{{{r2_num}}}{{{r2_den}}}" if r2_den != 1 else str(r2_num)
            steps.append(ReasoningStep(
                content=f"$x = {r1_str}$ or $x = {r2_str}$",
                operation="result",
            ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to coefficient ranges."""
        if difficulty < 0.3:
            return {"root_max": 5, "a_max": 3}
        elif difficulty < 0.7:
            return {"root_max": 8, "a_max": 4}
        else:
            return {"root_max": 10, "a_max": 5}


@GeneratorRegistry.register("quadratic_equation")
class QuadraticEquationGenerator(ProblemGenerator):
    """
    General quadratic equation generator (Stage 6).

    Combines factoring and quadratic formula problems.
    Delegates to appropriate sub-generators based on difficulty.
    """

    def __init__(self):
        self._factoring = QuadraticFactoringGenerator()
        self._formula = QuadraticFormulaGenerator()

    @property
    def stage(self) -> int:
        return 6

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return self._factoring.problem_types + self._formula.problem_types

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a quadratic equation problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        if problem_type is not None:
            if problem_type in self._factoring.problem_types:
                return self._factoring.generate(problem_type, difficulty)
            else:
                return self._formula.generate(problem_type, difficulty)

        # Random selection based on difficulty
        if rng.random() < 0.6 - difficulty * 0.3:
            return self._factoring.generate(difficulty=difficulty)
        else:
            return self._formula.generate(difficulty=difficulty)

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Delegate to appropriate sub-generator."""
        return ()


def _qfmt(n: int) -> str:
    if n < 0:
        return f"{SCRATCH_MINUS}{abs(n):,}"
    return f"{n:,}"


def _qterm(coeff: int, var: str, degree: int) -> str:
    power = var if degree == 1 else f"{var}^2"
    if coeff == 1:
        return power
    if coeff == -1:
        return f"{SCRATCH_MINUS}{power}"
    return f"{_qfmt(coeff)}{power}"


def _qpoly(a: int, b: int, c: int, var: str = "x") -> str:
    parts = [_qterm(a, var, 2)]
    if b:
        body = var if abs(b) == 1 else f"{abs(b):,}{var}"
        parts.append(f"{SCRATCH_MINUS if b < 0 else SCRATCH_PLUS} {body}")
    if c:
        parts.append(f"{SCRATCH_MINUS if c < 0 else SCRATCH_PLUS} {abs(c):,}")
    return " ".join(parts)


def _qfactor(root: int, var: str = "x") -> str:
    if root == 0:
        return var
    if root > 0:
        return f"{var} {SCRATCH_MINUS} {root:,}"
    return f"{var} {SCRATCH_PLUS} {abs(root):,}"


def _qstep(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _qsigned(rng: random.Random, lo: int, hi: int) -> int:
    """Nonzero magnitude in [lo, hi] with a random sign."""
    magnitude = rng.randint(max(1, lo), hi)
    return -magnitude if rng.random() < 0.5 else magnitude


def _qrollover(rng: random.Random, limit: int) -> int:
    """A signed digit-boundary value inside `limit` (1, 9, 10, 11, 99, 100...)."""
    pool = [v for v in (1, 2, 9, 10, 11, 99, 100) if v <= limit] or [1]
    value = pool[rng.randrange(len(pool))]
    return -value if rng.random() < 0.5 else value


def _qis_square(n: int) -> bool:
    root = math.isqrt(n)
    return root * root == n


def _qdraw_nonsquare(rng: random.Random, lo: int, hi: int) -> int:
    """A NON-square discriminant congruent to 0 or 1 mod 4.

    `c = (b^2 - D)/4` has to land on an integer, and `b^2 mod 4` is 0 or 1, so a
    discriminant of 2 or 3 mod 4 cannot be realised by any integer instance --
    the old code sidestepped this by hardcoding three values per lane.
    """
    for _ in range(200):
        candidate = rng.randint(max(2, lo), hi)
        if candidate % 4 in (0, 1) and not _qis_square(candidate):
            return candidate
    return 5  # pragma: no cover - the residue class is 50% of the range


# Primes p = 1 (mod 4): the only primes that can be a discriminant at all, since
# p = 3 (mod 4) fails the integrality condition above and 2 is excluded with it.
_QPRIMES_1MOD4 = (5, 13, 17, 29, 37, 41, 53, 61, 73, 89, 97, 101, 109, 113, 137,
                  149, 157, 173, 181, 193, 197, 229, 233, 241, 257, 269, 277,
                  281, 293, 313, 317, 337, 349, 353, 373, 389, 397, 401, 409)


def _qselect(rng: random.Random, requested: Optional[str], problem_types: List[str]) -> str:
    if requested in problem_types:
        return requested
    return rng.choice(problem_types)


def _qquestion(rng: random.Random, expr: str) -> str:
    return rng.choice((
        f"Solve ${expr} = 0$.",
        f"Find all roots of ${expr} = 0$.",
        f"Determine the solution set for ${expr} = 0$.",
        f"Resolve the quadratic equation ${expr} = 0$.",
    ))


class _ResidualQuadraticBase(ProblemGenerator):
    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_quad_factor_simple", override=True)
class ResidualQuadFactorSimpleGenerator(_ResidualQuadraticBase):
    @property
    def stage(self) -> str:
        return "6.5.1"

    @property
    def problem_types(self) -> List[str]:
        return ["factor_simple_distinct", "factor_simple_zero_root", "factor_simple_repeated", "factor_simple_negative_roots", "factor_simple_boundary"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        # CANNED-INSTANCE REPAIR 2026-08-01: every lane drew its roots from a
        # 2-4 element literal list, so the stage held 25 root pairs behind 4
        # question phrasings. The lane still fixes the SHAPE of the instance
        # (zero root / repeated / both negative / boundary); the roots inside it
        # are drawn.
        #
        # The roots are also SORTED now. `x = 10, -1` and `x = -1, 10` solve the
        # same equation, so the un-sorted trace made the target at that position
        # a coin flip -- the factoring-order defect (6.3.x, 2026-07) in the
        # root-listing costume. The question fixes the polynomial, so it must
        # fix the order the roots are listed in.
        rng = _rng if _rng is not None else random.Random()
        problem_type = _qselect(rng, problem_type, self.problem_types)
        if problem_type == "factor_simple_zero_root":
            r1, r2 = 0, _qsigned(rng, 1, 40)
        elif problem_type == "factor_simple_repeated":
            r1 = r2 = _qsigned(rng, 1, 40)
        elif problem_type == "factor_simple_negative_roots":
            r1, r2 = -rng.randint(1, 40), -rng.randint(1, 40)
        elif problem_type == "factor_simple_boundary":
            r1, r2 = _qrollover(rng, 100), _qsigned(rng, 1, 40)
        else:
            r1, r2 = _qsigned(rng, 1, 40), _qsigned(rng, 1, 40)
        r1, r2 = min(r1, r2), max(r1, r2)
        b, c = -(r1 + r2), r1 * r2
        expr = _qpoly(1, b, c)
        answer = f"x = {_qfmt(r1)}" if r1 == r2 else f"x = {_qfmt(r1)}, {_qfmt(r2)}"
        steps = (
            _qstep(f"{expr} = 0", f"restate_{problem_type}"),
            _qstep(f"p + q = {_qfmt(r1 + r2)}, pq = {_qfmt(c)}", f"factor_data_{problem_type}"),
            _qstep(f"({_qfactor(r1)})({_qfactor(r2)}) = 0", f"factor_{problem_type}"),
            _qstep(f"x = {_qfmt(r1)}, {_qfmt(r2)}", f"roots_{problem_type}"),
        )
        return Problem(_qquestion(rng, expr), steps, answer, self.stage, self.domain, problem_type, difficulty, numeric_answer=float(r1))


@GeneratorRegistry.register("alg_quad_factor_lead", override=True)
class ResidualQuadFactorLeadGenerator(_ResidualQuadraticBase):
    @property
    def stage(self) -> str:
        return "6.5.2"

    @property
    def problem_types(self) -> List[str]:
        return ["factor_lead_ac", "factor_lead_negative", "factor_lead_repeated", "factor_lead_boundary"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _qselect(rng, problem_type, self.problem_types)
        # Same repair as 6.5.1: literal root lists -> drawn roots, and the pair
        # is SORTED so the factored line and the root line are a function of the
        # equation rather than of the draw order.
        a = _qrollover(rng, 99) if "boundary" in problem_type else rng.randint(2, 12)
        a = abs(a) or 2
        r1 = _qsigned(rng, 1, 30)
        r2 = r1 if "repeated" in problem_type else _qsigned(rng, 1, 30)
        if "negative" in problem_type:
            r1, r2 = -abs(r1), -abs(r2)
        r1, r2 = min(r1, r2), max(r1, r2)
        b, c = -a * (r1 + r2), a * r1 * r2
        expr = _qpoly(a, b, c)
        f1, f2 = f"{a}({_qfactor(r1)})", f"({_qfactor(r2)})"
        answer = f"x = {_qfmt(r1)}" if r1 == r2 else f"x = {_qfmt(min(r1, r2))}, {_qfmt(max(r1, r2))}"
        steps = (
            _qstep(f"{expr} = 0", f"restate_{problem_type}"),
            _qstep(f"ac = {_qfmt(a * c)}, b = {_qfmt(b)}", f"ac_data_{problem_type}"),
            _qstep(f"{f1}{f2} = 0", f"factor_{problem_type}"),
            _qstep(f"x = {_qfmt(r1)}, {_qfmt(r2)}", f"roots_{problem_type}"),
        )
        return Problem(_qquestion(rng, expr), steps, answer, self.stage, self.domain, problem_type, difficulty, numeric_answer=float(r1))


class _ResidualQuadFormulaBase(_ResidualQuadraticBase):
    def _discriminant(self, problem_type: str, rng: random.Random, *,
                      irrational: bool, large: bool) -> int:
        """The lane's discriminant, always = 0 or 1 (mod 4) so `c` is an integer.

        `irrational` lanes draw a NON-square (the roots really are irrational);
        the rational lanes draw a perfect square (they really are rational). The
        lane name is the shape; the value inside it is the draw.
        """
        limit = 900 if large else 400
        if "zero_b" in problem_type:
            # b = 0 is even, so D must be = 0 (mod 4): an EVEN square root.
            return (2 * rng.randint(1, 50)) ** 2
        if irrational:
            if "large_d" in problem_type:
                return _qdraw_nonsquare(rng, max(200, limit // 2), limit)
            if "prime_d" in problem_type:
                return _QPRIMES_1MOD4[rng.randrange(len(_QPRIMES_1MOD4))]
            return _qdraw_nonsquare(rng, 2, limit)
        if "zero_discriminant" in problem_type:
            return 0
        if "unit_discriminant" in problem_type:
            return 1
        if "boundary" in problem_type:
            pool = (1, 2, 3, 9, 10, 11, 99, 100)
            return pool[rng.randrange(len(pool))] ** 2
        return rng.randint(0, 100 if large else 40) ** 2

    def _formula_problem(self, problem_type: str, rng: random.Random, *, irrational: bool, large: bool = False) -> Problem:
        """Draw the DISCRIMINANT first, then a `b` whose parity it admits.

        CANNED-INSTANCE REPAIR 2026-08-01. `b` came from a 5-6 element literal
        list and `d` from a 2-3 element one per lane, so 6.5.3 held 20 instances
        and 6.5.4 held 24 -- behind 4 phrasings each, which is the whole of the
        80/96 the audit measured.

        Reversing the order is what makes widening SOUND. `c = (b^2 - D)/4` is an
        integer only when `D = b^2 (mod 4)`, i.e. `D = 0 (mod 4)` for even `b` and
        `D = 1 (mod 4)` for odd `b`. The old code drew `b` first and then nudged
        it by +-1 to repair the residue, which silently overrode the `negative_b`
        and boundary lanes it had just set. Drawing `D` first and choosing `b`'s
        parity to match makes the repair unnecessary.
        """
        a = 1
        span = 400 if large else 60
        d = self._discriminant(problem_type, rng, irrational=irrational, large=large)
        parity = d % 4  # 0 -> b even, 1 -> b odd
        if "zero_b" in problem_type:
            b = 0
        else:
            low = 1 if ("negative_b" in problem_type and parity == 0) else 0
            b = 2 * rng.randint(low, span // 2) + parity
            if "negative_b" in problem_type or rng.random() < 0.5:
                b = -b
        c = (b * b - d) // (4 * a)
        expr = _qpoly(a, b, c)
        denom = 2 * a
        answer = f"x = ({_qfmt(-b)} ± √{_qfmt(d)})/{_qfmt(denom)}"
        steps = (
            _qstep(f"{expr} = 0", f"restate_{problem_type}"),
            _qstep(f"D = b^2 {SCRATCH_MINUS} 4ac", f"formula_d_{problem_type}"),
            _qstep(f"D = ({_qfmt(b)})^2 {SCRATCH_MINUS} 4({_qfmt(a)})({_qfmt(c)})", f"substitute_d_{problem_type}"),
            _qstep(f"D = {_qfmt(d)}", f"compute_d_{problem_type}"),
            _qstep(f"x = ({_qfmt(-b)} ± √{_qfmt(d)})/{_qfmt(denom)}", f"formula_x_{problem_type}"),
        )
        return Problem(_qquestion(rng, expr), steps, answer, self.stage, self.domain, problem_type, 1.0, numeric_answer=None)


@GeneratorRegistry.register("alg_quad_formula_rational", override=True)
class ResidualQuadFormulaRationalGenerator(_ResidualQuadFormulaBase):
    @property
    def stage(self) -> str:
        return "6.5.3"

    @property
    def problem_types(self) -> List[str]:
        return ["formula_rational_zero_discriminant", "formula_rational_unit_discriminant", "formula_rational_boundary_discriminant", "formula_rational_negative_b"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _qselect(rng, problem_type, self.problem_types)
        return self._formula_problem(problem_type, rng, irrational=False)


@GeneratorRegistry.register("alg_quad_formula_irrational", override=True)
class ResidualQuadFormulaIrrationalGenerator(_ResidualQuadFormulaBase):
    @property
    def stage(self) -> str:
        return "6.5.4"

    @property
    def problem_types(self) -> List[str]:
        return ["formula_irrational_prime_d", "formula_irrational_negative_b", "formula_irrational_large_d", "formula_irrational_unit_a"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _qselect(rng, problem_type, self.problem_types)
        return self._formula_problem(problem_type, rng, irrational=True)


@GeneratorRegistry.register("alg_quad_lg", override=True)
class ResidualQuadLargeGenerator(_ResidualQuadFormulaBase):
    @property
    def stage(self) -> str:
        return "6.5.5"

    @property
    def problem_types(self) -> List[str]:
        return ["quad_large_boundary", "quad_large_negative_b", "quad_large_zero_b", "quad_large_irrational"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _qselect(rng, problem_type, self.problem_types)
        return self._formula_problem(problem_type, rng, irrational="irrational" in problem_type, large=True)
