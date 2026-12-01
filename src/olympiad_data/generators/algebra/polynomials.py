"""
Polynomial generators for Stage 6 (Algebra I).

This module provides generators for:
- Polynomial expansion (Stage 6)
- Polynomial factoring (Stage 6)

Focuses on expanding and factoring products of binomials.
"""

import random
from fractions import Fraction
from math import gcd
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import SCRATCH_MINUS, spin_cdot


@GeneratorRegistry.register("polynomial_expansion")
class PolynomialExpansionGenerator(ProblemGenerator):
    """
    Generator for polynomial expansion problems (Stage 6).

    Produces problems like:
    - "Expand $(x + 3)(x - 2)$" with answer "x^2 + x - 6"
    - "Expand $(2x + 1)(3x - 4)$" with answer "6x^2 - 5x - 4"

    Uses FOIL method for binomial multiplication and
    distribution for other products.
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
            "foil_simple",
            "foil_coefficients",
            "square_binomial",
            "difference_of_squares",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a polynomial expansion problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        params = self.get_difficulty_params(difficulty)

        # Pick problem type if not specified
        if problem_type is None:
            if difficulty < 0.3:
                problem_type = rng.choice(["foil_simple", "square_binomial"])
            elif difficulty < 0.7:
                problem_type = rng.choice(self.problem_types)
            else:
                problem_type = rng.choice(["foil_coefficients", "difference_of_squares"])

        if problem_type == "foil_simple":
            return self._generate_foil_simple(params, difficulty)
        elif problem_type == "foil_coefficients":
            return self._generate_foil_coefficients(params, difficulty)
        elif problem_type == "square_binomial":
            return self._generate_square_binomial(params, difficulty)
        else:  # difference_of_squares
            return self._generate_difference_of_squares(params, difficulty)

    def _generate_foil_simple(self, params: Dict, difficulty: float) -> Problem:
        """Generate (x + a)(x + b) expansion."""
        a = random.randint(-params["const_max"], params["const_max"])
        b = random.randint(-params["const_max"], params["const_max"])
        while a == 0:
            a = random.randint(-params["const_max"], params["const_max"])
        while b == 0:
            b = random.randint(-params["const_max"], params["const_max"])

        # Result: x^2 + (a+b)x + ab
        middle_coef = a + b
        constant = a * b

        # Format the expression
        factor1 = f"(x + {a})" if a >= 0 else f"(x - {abs(a)})"
        factor2 = f"(x + {b})" if b >= 0 else f"(x - {abs(b)})"
        expression = f"{factor1}{factor2}"

        # Format result
        result = self._format_polynomial(1, middle_coef, constant)

        problem_data = {
            "a": a,
            "b": b,
            "coef1": 1,
            "coef2": 1,
            "middle_coef": middle_coef,
            "constant": constant,
            "expression": expression,
            "result": result,
            "problem_type": "foil_simple",
        }
        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"Expand ${expression}$",
            steps=steps,
            answer=result,
            stage=self.stage,
            domain=self.domain,
            problem_type="foil_simple",
            difficulty=difficulty,
            spin_slots={},
            symbolic_answer=result,
        )

    def _generate_foil_coefficients(self, params: Dict, difficulty: float) -> Problem:
        """Generate (ax + b)(cx + d) expansion."""
        a_coef = random.randint(1, params["coef_max"])
        c_coef = random.randint(1, params["coef_max"])
        b = random.randint(-params["const_max"], params["const_max"])
        d = random.randint(-params["const_max"], params["const_max"])

        while b == 0:
            b = random.randint(-params["const_max"], params["const_max"])
        while d == 0:
            d = random.randint(-params["const_max"], params["const_max"])

        # Result: (a*c)x^2 + (a*d + b*c)x + b*d
        leading = a_coef * c_coef
        middle_coef = a_coef * d + b * c_coef
        constant = b * d

        # Format the expression
        factor1 = self._format_binomial(a_coef, b)
        factor2 = self._format_binomial(c_coef, d)
        expression = f"{factor1}{factor2}"

        # Format result
        result = self._format_polynomial(leading, middle_coef, constant)

        problem_data = {
            "a_coef": a_coef,
            "b": b,
            "c_coef": c_coef,
            "d": d,
            "leading": leading,
            "middle_coef": middle_coef,
            "constant": constant,
            "expression": expression,
            "result": result,
            "problem_type": "foil_coefficients",
        }
        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"Expand ${expression}$",
            steps=steps,
            answer=result,
            stage=self.stage,
            domain=self.domain,
            problem_type="foil_coefficients",
            difficulty=difficulty,
            spin_slots={},
            symbolic_answer=result,
        )

    def _generate_square_binomial(self, params: Dict, difficulty: float) -> Problem:
        """Generate (x + a)^2 expansion."""
        a = random.randint(1, params["const_max"])
        if random.random() < 0.5:
            a = -a

        # Result: x^2 + 2ax + a^2
        middle_coef = 2 * a
        constant = a * a

        # Format the expression
        binomial = f"(x + {a})" if a >= 0 else f"(x - {abs(a)})"
        expression = f"{binomial}^2"

        # Format result
        result = self._format_polynomial(1, middle_coef, constant)

        problem_data = {
            "a": a,
            "middle_coef": middle_coef,
            "constant": constant,
            "expression": expression,
            "result": result,
            "problem_type": "square_binomial",
        }
        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"Expand ${expression}$",
            steps=steps,
            answer=result,
            stage=self.stage,
            domain=self.domain,
            problem_type="square_binomial",
            difficulty=difficulty,
            spin_slots={},
            symbolic_answer=result,
        )

    def _generate_difference_of_squares(self, params: Dict, difficulty: float) -> Problem:
        """Generate (x + a)(x - a) expansion."""
        a = random.randint(1, params["const_max"])

        # Result: x^2 - a^2
        constant = -a * a

        expression = f"(x + {a})(x - {a})"
        result = f"x^2 - {a * a}"

        problem_data = {
            "a": a,
            "constant": constant,
            "expression": expression,
            "result": result,
            "problem_type": "difference_of_squares",
        }
        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"Expand ${expression}$",
            steps=steps,
            answer=result,
            stage=self.stage,
            domain=self.domain,
            problem_type="difference_of_squares",
            difficulty=difficulty,
            spin_slots={},
            symbolic_answer=result,
        )

    def _format_binomial(self, coef: int, const: int) -> str:
        """Format ax + b as a string."""
        if coef == 1:
            x_part = "x"
        else:
            x_part = f"{coef}x"

        if const >= 0:
            return f"({x_part} + {const})"
        else:
            return f"({x_part} - {abs(const)})"

    def _format_polynomial(self, a: int, b: int, c: int) -> str:
        """Format ax^2 + bx + c as a string."""
        parts = []

        # x^2 term
        if a == 1:
            parts.append("x^2")
        elif a == -1:
            parts.append("-x^2")
        elif a != 0:
            parts.append(f"{a}x^2")

        # x term
        if b != 0:
            if len(parts) == 0:
                if b == 1:
                    parts.append("x")
                elif b == -1:
                    parts.append("-x")
                else:
                    parts.append(f"{b}x")
            else:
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
            if len(parts) == 0:
                parts.append(str(c))
            else:
                if c > 0:
                    parts.append(f"+ {c}")
                else:
                    parts.append(f"- {abs(c)}")

        return " ".join(parts) if parts else "0"

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for polynomial expansion."""
        problem_type = problem_data["problem_type"]

        if problem_type == "foil_simple":
            return self._reasoning_foil_simple(problem_data)
        elif problem_type == "foil_coefficients":
            return self._reasoning_foil_coefficients(problem_data)
        elif problem_type == "square_binomial":
            return self._reasoning_square_binomial(problem_data)
        else:
            return self._reasoning_difference_of_squares(problem_data)

    def _reasoning_foil_simple(self, data: Dict) -> Tuple[ReasoningStep, ...]:
        """Generate FOIL reasoning for (x+a)(x+b)."""
        a = data["a"]
        b = data["b"]
        middle_coef = data["middle_coef"]
        constant = data["constant"]
        result = data["result"]

        cdot = spin_cdot()

        steps = [
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} Use FOIL method",
                operation="setup",
            ),
            ReasoningStep(
                content=f"First: $x {cdot} x = x^2$",
                operation="first",
            ),
            ReasoningStep(
                content=f"Outer: $x {cdot} {b} = {b}x$",
                operation="outer",
            ),
            ReasoningStep(
                content=f"Inner: ${a} {cdot} x = {a}x$",
                operation="inner",
            ),
            ReasoningStep(
                content=f"Last: ${a} {cdot} {b} = {constant}$",
                operation="last",
            ),
            ReasoningStep(
                content=f"Combine: $x^2 + {b}x + {a}x + {constant}$",
                operation="combine",
            ),
            ReasoningStep(
                content=f"{{{{THEREFORE}}}} ${result}$",
                operation="result",
            ),
        ]

        return tuple(steps)

    def _reasoning_foil_coefficients(self, data: Dict) -> Tuple[ReasoningStep, ...]:
        """Generate FOIL reasoning for (ax+b)(cx+d)."""
        a_coef = data["a_coef"]
        b = data["b"]
        c_coef = data["c_coef"]
        d = data["d"]
        leading = data["leading"]
        ad = a_coef * d
        bc = b * c_coef
        constant = data["constant"]
        result = data["result"]

        cdot = spin_cdot()

        steps = [
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} Use FOIL method",
                operation="setup",
            ),
            ReasoningStep(
                content=f"First: ${a_coef}x {cdot} {c_coef}x = {leading}x^2$",
                operation="first",
            ),
            ReasoningStep(
                content=f"Outer: ${a_coef}x {cdot} {d} = {ad}x$",
                operation="outer",
            ),
            ReasoningStep(
                content=f"Inner: ${b} {cdot} {c_coef}x = {bc}x$",
                operation="inner",
            ),
            ReasoningStep(
                content=f"Last: ${b} {cdot} {d} = {constant}$",
                operation="last",
            ),
            ReasoningStep(
                content=f"Combine like terms: ${leading}x^2 + {ad}x + {bc}x + {constant}$",
                operation="combine",
            ),
            ReasoningStep(
                content=f"{{{{THEREFORE}}}} ${result}$",
                operation="result",
            ),
        ]

        return tuple(steps)

    def _reasoning_square_binomial(self, data: Dict) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for (x+a)^2."""
        a = data["a"]
        middle_coef = data["middle_coef"]
        constant = data["constant"]
        result = data["result"]

        a_str = str(a) if a >= 0 else f"({a})"
        cdot = spin_cdot()

        steps = [
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} Use perfect square formula: $(x + a)^2 = x^2 + 2ax + a^2$",
                operation="setup",
            ),
            ReasoningStep(
                content=f"$x^2 = x^2$",
                operation="first_term",
            ),
            ReasoningStep(
                content=f"$2ax = 2 {cdot} {a_str} {cdot} x = {middle_coef}x$",
                operation="middle_term",
            ),
            ReasoningStep(
                content=f"$a^2 = {a_str}^2 = {constant}$",
                operation="last_term",
            ),
            ReasoningStep(
                content=f"{{{{THEREFORE}}}} ${result}$",
                operation="result",
            ),
        ]

        return tuple(steps)

    def _reasoning_difference_of_squares(self, data: Dict) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for (x+a)(x-a)."""
        a = data["a"]
        constant = data["constant"]
        result = data["result"]

        steps = [
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} This is a difference of squares: $(x + a)(x - a) = x^2 - a^2$",
                operation="setup",
            ),
            ReasoningStep(
                content=f"$x^2 - {a}^2 = x^2 - {a * a}$",
                operation="apply_formula",
            ),
            ReasoningStep(
                content=f"{{{{THEREFORE}}}} ${result}$",
                operation="result",
            ),
        ]

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to coefficient and constant ranges."""
        if difficulty < 0.3:
            return {"const_max": 5, "coef_max": 2}
        elif difficulty < 0.7:
            return {"const_max": 9, "coef_max": 4}
        else:
            return {"const_max": 12, "coef_max": 5}


def _canonical_factored(c1: int, c2: int) -> str:
    """Canonical factored string for (x + c1)(x + c2).

    One polynomial must map to ONE factored string regardless of which
    problem_type produced it, else the same question has two valid answers
    (e.g. (x+2)(x-2) vs (x-2)(x+2), or (x+3)(x+3) vs (x+3)^2) — unlearnable
    target noise. Canonical form: factor constants ascending; equal roots
    collapse to a single squared factor.
    """
    lo, hi = sorted((c1, c2))

    def _f(k: int) -> str:
        return f"(x + {k})" if k >= 0 else f"(x - {abs(k)})"

    if lo == hi:
        return f"(x + {lo})^2" if lo >= 0 else f"(x - {abs(lo)})^2"
    return f"{_f(lo)}{_f(hi)}"


@GeneratorRegistry.register("polynomial_factoring")
class PolynomialFactoringGenerator(ProblemGenerator):
    """
    Generator for polynomial factoring problems (Stage 6).

    Produces problems like:
    - "Factor $x^2 + 5x + 6$" with answer "(x + 2)(x + 3)"
    - "Factor $x^2 - 9$" with answer "(x + 3)(x - 3)"

    Generates by: pick the factored form first, expand it, then ask to factor.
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
            "factor_trinomial",
            "factor_difference_of_squares",
            "factor_perfect_square",
            "factor_with_gcf",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a polynomial factoring problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        params = self.get_difficulty_params(difficulty)

        # Pick problem type if not specified
        if problem_type is None:
            if difficulty < 0.3:
                problem_type = rng.choice(["factor_trinomial", "factor_difference_of_squares"])
            else:
                problem_type = rng.choice(self.problem_types)

        if problem_type == "factor_trinomial":
            return self._generate_trinomial(params, difficulty)
        elif problem_type == "factor_difference_of_squares":
            return self._generate_difference_of_squares(params, difficulty)
        elif problem_type == "factor_perfect_square":
            return self._generate_perfect_square(params, difficulty)
        else:  # factor_with_gcf
            return self._generate_with_gcf(params, difficulty)

    def _generate_trinomial(self, params: Dict, difficulty: float) -> Problem:
        """Generate x^2 + bx + c factoring where c = r*s and b = r+s."""
        # Pick two roots
        r = random.randint(-params["root_max"], params["root_max"])
        s = random.randint(-params["root_max"], params["root_max"])
        while r == 0:
            r = random.randint(-params["root_max"], params["root_max"])
        while s == 0:
            s = random.randint(-params["root_max"], params["root_max"])

        # Ensure r <= s for consistent factoring
        if r > s:
            r, s = s, r

        # Polynomial: x^2 + (r+s)x + r*s
        b = r + s
        c = r * s

        expression = self._format_polynomial(1, b, c)

        # Canonical factored form (constants ascending, repeats -> ^2) so a
        # trinomial that coincides with a difference-of-squares / perfect-square
        # polynomial emits the identical string.
        answer = _canonical_factored(r, s)

        problem_data = {
            "r": r,
            "s": s,
            "b": b,
            "c": c,
            "expression": expression,
            "answer": answer,
            "problem_type": "factor_trinomial",
        }
        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"Factor ${expression}$",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="factor_trinomial",
            difficulty=difficulty,
            spin_slots={},
            symbolic_answer=answer,
        )

    def _generate_difference_of_squares(self, params: Dict, difficulty: float) -> Problem:
        """Generate x^2 - a^2 factoring."""
        a = random.randint(1, params["root_max"])

        expression = f"x^2 - {a * a}"
        # x^2 - a^2 = (x+a)(x-a); canonicalize so it matches the trinomial spelling.
        answer = _canonical_factored(a, -a)

        problem_data = {
            "a": a,
            "expression": expression,
            "answer": answer,
            "problem_type": "factor_difference_of_squares",
        }
        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"Factor ${expression}$",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="factor_difference_of_squares",
            difficulty=difficulty,
            spin_slots={},
            symbolic_answer=answer,
        )

    def _generate_perfect_square(self, params: Dict, difficulty: float) -> Problem:
        """Generate x^2 + 2ax + a^2 factoring."""
        a = random.randint(1, params["root_max"])
        if random.random() < 0.5:
            a = -a

        # x^2 + 2ax + a^2
        b = 2 * a
        c = a * a

        expression = self._format_polynomial(1, b, c)

        # (x+a)^2; canonicalize so a trinomial with a repeated root emits the same.
        answer = _canonical_factored(a, a)

        problem_data = {
            "a": a,
            "b": b,
            "c": c,
            "expression": expression,
            "answer": answer,
            "problem_type": "factor_perfect_square",
        }
        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"Factor ${expression}$",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="factor_perfect_square",
            difficulty=difficulty,
            spin_slots={},
            symbolic_answer=answer,
        )

    def _generate_with_gcf(self, params: Dict, difficulty: float) -> Problem:
        """Generate ax^2 + bx factoring (common factor of x)."""
        a = random.randint(1, params["root_max"])
        b = random.randint(1, params["root_max"])
        if random.random() < 0.5:
            b = -b

        expression = self._format_polynomial(a, b, 0)

        if b >= 0:
            answer = f"x({a}x + {b})"
        else:
            answer = f"x({a}x - {abs(b)})"

        problem_data = {
            "a": a,
            "b": b,
            "expression": expression,
            "answer": answer,
            "problem_type": "factor_with_gcf",
        }
        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"Factor ${expression}$",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="factor_with_gcf",
            difficulty=difficulty,
            spin_slots={},
            symbolic_answer=answer,
        )

    def _format_polynomial(self, a: int, b: int, c: int) -> str:
        """Format ax^2 + bx + c as a string."""
        parts = []

        # x^2 term
        if a == 1:
            parts.append("x^2")
        elif a == -1:
            parts.append("-x^2")
        elif a != 0:
            parts.append(f"{a}x^2")

        # x term
        if b != 0:
            if len(parts) == 0:
                if b == 1:
                    parts.append("x")
                elif b == -1:
                    parts.append("-x")
                else:
                    parts.append(f"{b}x")
            else:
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
            if len(parts) == 0:
                parts.append(str(c))
            else:
                if c > 0:
                    parts.append(f"+ {c}")
                else:
                    parts.append(f"- {abs(c)}")

        return " ".join(parts) if parts else "0"

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for polynomial factoring."""
        problem_type = problem_data["problem_type"]

        if problem_type == "factor_trinomial":
            return self._reasoning_trinomial(problem_data)
        elif problem_type == "factor_difference_of_squares":
            return self._reasoning_difference_of_squares(problem_data)
        elif problem_type == "factor_perfect_square":
            return self._reasoning_perfect_square(problem_data)
        else:
            return self._reasoning_with_gcf(problem_data)

    def _reasoning_trinomial(self, data: Dict) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for x^2 + bx + c factoring."""
        r = data["r"]
        s = data["s"]
        b = data["b"]
        c = data["c"]
        answer = data["answer"]

        steps = [
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} need two numbers that multiply to ${c}$ and add to ${b}$",
                operation="setup",
            ),
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} ${r} \\times {s} = {c}$",
                operation="check_product",
            ),
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} ${r} + {s} = {b}$",
                operation="check_sum",
            ),
            ReasoningStep(
                content=f"{{{{THEREFORE}}}} ${answer}$",
                operation="result",
            ),
        ]

        return tuple(steps)

    def _reasoning_difference_of_squares(self, data: Dict) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for x^2 - a^2 factoring."""
        a = data["a"]
        answer = data["answer"]

        steps = [
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} This is a difference of squares: $x^2 - a^2 = (x-a)(x+a)$",
                operation="identify",
            ),
            ReasoningStep(
                content=f"$x^2 - {a*a} = x^2 - {a}^2$",
                operation="rewrite",
            ),
            ReasoningStep(
                content=f"{{{{THEREFORE}}}} ${answer}$",
                operation="result",
            ),
        ]

        return tuple(steps)

    def _reasoning_perfect_square(self, data: Dict) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for perfect square trinomial."""
        a = data["a"]
        b = data["b"]
        c = data["c"]
        answer = data["answer"]

        cdot = spin_cdot()

        steps = [
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} Check if perfect square: $x^2 + 2ax + a^2 = (x+a)^2$",
                operation="identify",
            ),
            ReasoningStep(
                content=f"$\\sqrt{{{c}}} = {abs(a)}$",
                operation="find_a",
            ),
            ReasoningStep(
                content=f"Check: $2 {cdot} {abs(a)} = {abs(b)}$ matches middle term",
                operation="verify",
            ),
            ReasoningStep(
                content=f"{{{{THEREFORE}}}} ${answer}$",
                operation="result",
            ),
        ]

        return tuple(steps)

    def _reasoning_with_gcf(self, data: Dict) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for GCF factoring."""
        a = data["a"]
        b = data["b"]
        answer = data["answer"]

        cdot = spin_cdot()

        steps = [
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} Both terms contain $x$",
                operation="identify_gcf",
            ),
            ReasoningStep(
                content=f"Factor out $x$: ${a}x^2 = x {cdot} {a}x$",
                operation="factor_first",
            ),
            ReasoningStep(
                content=f"Factor out $x$: ${b}x = x {cdot} {b}$",
                operation="factor_second",
            ),
            ReasoningStep(
                content=f"{{{{THEREFORE}}}} ${answer}$",
                operation="result",
            ),
        ]

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to root ranges."""
        if difficulty < 0.3:
            return {"root_max": 5}
        elif difficulty < 0.7:
            return {"root_max": 9}
        else:
            return {"root_max": 12}


# =============================================================================
# Stage 6.2.x / 6.3.x diversity families
#
# CANNED-INSTANCE REPAIR, 2026-08-01.
#
# Every `problem_type` used to map to `rng.choice` over one to three LITERAL
# tuples, so the whole 6.2 band replayed 44 questions and the whole 6.3 band 41
# -- at every seed, forever. Measured with
# `scripts/audit_canned_instances.py --bands 4 6`.
#
# The case name is now a SHAPE and the numbers inside it are drawn from the
# stage's range. That is the split the pretraining contract asks for: the
# question names the shape, so the sequence of trace operations is fixed, while
# the VALUES the derivation computes are not guessable from the question.
#
# Two further defects fixed while rewriting these, both of which the widening
# would otherwise have multiplied:
#
#   * The `_a` and `_b` registrations were byte-identical -- `type(name_a, ...)`
#     and `type(name_b, ...)` differed only in `__name__`, so the second
#     registration contributed ZERO instances (measured: the union pool equalled
#     the individual pool at 200 draws). They now carry DISJOINT shape rosters,
#     so the stage still covers every shape while each registered name draws its
#     own half of them.
#   * Factor order was a coin flip. `(x+3)(x-5)` and `(x-5)(x+3)` factor the
#     same polynomial, so the target at that position was not unique and the
#     stage was unlearnable in exactly the way `factoring-order-nonuniqueness-6-3`
#     records. `_canonical` sorts the two linear factors by (coef, const) before
#     anything is rendered.
#
# Notation: traces and answers use U+2212 MINUS (the trace notation contract,
# and what the rest of band 6 already emits via `SCRATCH_MINUS`); the question
# expression stays ASCII. The renderers take the glyph as an argument so the two
# forms cannot drift apart.
# =============================================================================

_ASCII_MINUS = "-"


def _num(value: int | Fraction, minus: str = SCRATCH_MINUS) -> str:
    if isinstance(value, Fraction):
        if value.denominator == 1:
            return _num(value.numerator, minus)
        sign = minus if value < 0 else ""
        return f"{sign}{abs(value.numerator)}/{value.denominator}"
    return f"{minus}{abs(value)}" if value < 0 else str(value)


def _term(coef: int | Fraction, var: str = "x", minus: str = SCRATCH_MINUS) -> str:
    if coef == 0:
        return "0"
    if coef == 1:
        return var
    if coef == -1:
        return f"{minus}{var}"
    return f"{_num(coef, minus)}{var}"


def _linear(coef: int | Fraction, const: int | Fraction, minus: str = SCRATCH_MINUS) -> str:
    left = _term(coef, "x", minus)
    if const == 0:
        return f"({left})"
    sign = "+" if const > 0 else minus
    return f"({left} {sign} {_num(abs(const), minus)})"


def _shift(h: int | Fraction, minus: str = SCRATCH_MINUS) -> str:
    """``x - h`` written so a negative ``h`` does not render as ``x--3``."""
    if h == 0:
        return "x"
    if h > 0:
        return f"x {minus} {_num(h, minus)}"
    return f"x + {_num(abs(h), minus)}"


def _sum_terms(terms: tuple[tuple[int | Fraction, str], ...],
               minus: str = SCRATCH_MINUS) -> str:
    """Signed sum of ``(coefficient, suffix)`` terms, zeros dropped."""
    parts: list[str] = []
    for coef, suffix in terms:
        if coef == 0:
            continue
        mag = abs(coef)
        body = suffix if (mag == 1 and suffix) else f"{_num(mag, minus)}{suffix}"
        if not parts:
            parts.append(body if coef > 0 else f"{minus}{body}")
        else:
            parts.append(f"{'+' if coef > 0 else minus} {body}")
    return " ".join(parts) if parts else "0"


def _poly2(a: int | Fraction, b: int | Fraction, c: int | Fraction,
           minus: str = SCRATCH_MINUS) -> str:
    return _sum_terms(((a, "x^2"), (b, "x"), (c, "")), minus)


def _signed(rng: random.Random, lo: int, hi: int) -> int:
    """Nonzero magnitude in [lo, hi] with a random sign."""
    magnitude = rng.randint(max(1, lo), hi)
    return -magnitude if rng.random() < 0.5 else magnitude


def _rollover(rng: random.Random, limit: int) -> int:
    """A digit-boundary value (1, 9, 10, 11, 99, 100, ...) inside `limit`.

    Boundary coverage is a standing generator requirement (`generators/CLAUDE.md`
    "Inclusive Boundaries" / "Rollover points"); the old code got it by
    hardcoding the pool as the WHOLE instance space, which is what made the
    stage canned. Here it is one shape among several, and still signed.
    """
    pool = [v for v in (1, 2, 3, 8, 9, 10, 11, 12, 49, 50, 51, 98, 99, 100, 101,
                        499, 500, 501, 998, 999, 1_000, 1_001) if v <= limit] or [1]
    return -pool[rng.randrange(len(pool))] if rng.random() < 0.5 else pool[rng.randrange(len(pool))]


def _primitive(rng: random.Random, coef_max: int, const_max: int,
               coef_min: int = 1) -> tuple[int, int]:
    """A linear factor ``(coef, const)`` with ``coef > 0`` and ``gcd = 1``.

    Primitivity is not cosmetic. ``(2x-18)(2x+13)`` and ``2(x-9)(2x+13)`` factor
    the same polynomial, so a non-primitive factor makes the target at that
    position non-unique -- the same defect as random factor ORDER, which is why
    both are pinned here.
    """
    for _ in range(64):
        coef = rng.randint(coef_min, max(coef_min, coef_max) + 1)
        const = _signed(rng, 1, const_max)
        if gcd(coef, abs(const)) == 1:
            return coef, const
    return coef_min, 1  # pragma: no cover - rejection succeeds in a few tries


def _canonical(
    first: tuple[int | Fraction, int | Fraction],
    second: tuple[int | Fraction, int | Fraction],
) -> tuple[tuple[int | Fraction, int | Fraction], tuple[int | Fraction, int | Fraction]]:
    """Order two linear factors by (coef, const) so the answer is a function of
    the polynomial rather than of the draw order."""
    key_first = (Fraction(first[0]), Fraction(first[1]))
    key_second = (Fraction(second[0]), Fraction(second[1]))
    return (first, second) if key_first <= key_second else (second, first)


# (coef_max, const_max) per substage, graded to the stage descriptions in
# SUBSTAGE_CONFIGS: 6.2.1 "Basic FOIL, 1-digit constants" through 6.2.5 "FOIL
# with 2-digit coefficients, up to 5-digit results".
_FOIL_RANGES: Dict[str, Tuple[int, int]] = {
    "6.2.1": (2, 12),
    "6.2.2": (3, 20),
    "6.2.3": (9, 15),
    "6.2.4": (6, 25),
    "6.2.5": (24, 99),
}

# Disjoint shape rosters for the `_a` / `_b` registrations of one substage. The
# union is the full roster, so the stage still teaches every shape.
_FOIL_SHAPES: Dict[str, Tuple[str, ...]] = {
    "a": ("zero_constant", "minus_unit_coefficient", "cancelling_middle", "decimal_constants"),
    "b": ("unit_coefficient", "repeated_factor", "fraction_constants", "boundary_coefficients"),
}

_FACTOR_RANGES: Dict[str, Tuple[int, int]] = {
    "6.3.1": (2, 20),
    "6.3.2": (3, 20),
    "6.3.3": (4, 25),
    "6.3.4": (9, 20),
    "6.3.5": (6, 30),
    "6.3.6": (5, 25),
}

_FACTOR_SHAPES: Dict[str, Tuple[str, ...]] = {
    "a": ("zero_root", "minus_one_root", "leading_grouping", "gcf_fraction"),
    "b": ("repeated_root", "opposite_boundary_roots", "square_boundary", "gcf_decimal"),
}

# 6.3.7 / 6.3.8 solve by completing the square; their case names describe what
# the instance actually does, so the question no longer labels a
# completing-the-square draw "gcf-decimal".
_SQUARE_SHAPES: Dict[str, Tuple[str, ...]] = {
    "a": ("integer_center", "zero_offset"),
    "b": ("fraction_center", "boundary_center"),
}

# Denominators that keep `1/q` printable as a terminating decimal (`gcf_decimal`)
# versus a general fraction (`gcf_fraction`).
_GCF_DENOMS: Dict[str, Tuple[int, ...]] = {
    "gcf_fraction": (2, 3, 4, 6, 8, 12),
    "gcf_decimal": (5, 10, 20, 25, 50),
}


class _Stage6FoilDiversityGenerator(ProblemGenerator):
    _stage_id = "6.2.1"
    _copy = "a"

    @property
    def stage(self) -> str:
        return self._stage_id

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return list(_FOIL_SHAPES[self._copy])

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        steps = problem_data.get("steps")
        if steps is None:
            raise ValueError("Stage 6 FOIL diversity reasoning requires precomputed steps")
        return tuple(steps)

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        types = _FOIL_SHAPES[self._copy]
        problem_type = problem_type if problem_type in types else types[rng.randrange(len(types))]
        a, b, c, d = self._factors(problem_type, rng)
        lead = a * c
        middle = a * d + b * c
        const = b * d
        question_expr = f"{_linear(a, b, _ASCII_MINUS)}{_linear(c, d, _ASCII_MINUS)}"
        result = _poly2(lead, middle, const)
        steps = (
            ReasoningStep(f"${_linear(a, b)}{_linear(c, d)}$", "restate"),
            ReasoningStep(f"$ac={_num(a)}\\cdot{_num(c)}={_num(lead)}$", "leading"),
            ReasoningStep(f"$ad+bc={_num(a)}\\cdot{_num(d)}+{_num(b)}\\cdot{_num(c)}={_num(middle)}$", "middle"),
            ReasoningStep(f"$bd={_num(b)}\\cdot{_num(d)}={_num(const)}$", "constant"),
            ReasoningStep(f"$= {result}$", "result"),
        )
        return Problem(
            question_template=f"Expand the {problem_type.replace('_', '-')} product ${question_expr}$",
            steps=steps,
            answer=result,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={},
            symbolic_answer=result,
        )

    def _factors(
        self, problem_type: str, rng: random.Random
    ) -> tuple[int | Fraction, int | Fraction, int | Fraction, int | Fraction]:
        coef_max, const_max = _FOIL_RANGES[self._stage_id]
        frac_max = min(const_max, 12)
        if problem_type == "zero_constant":
            return rng.randint(1, coef_max), 0, rng.randint(1, coef_max), _signed(rng, 1, const_max)
        if problem_type == "unit_coefficient":
            return 1, _signed(rng, 1, const_max), rng.randint(2, coef_max + 1), _signed(rng, 1, const_max)
        if problem_type == "minus_unit_coefficient":
            return -1, _signed(rng, 1, const_max), rng.randint(1, coef_max), _signed(rng, 1, const_max)
        if problem_type == "repeated_factor":
            coef = rng.randint(1, coef_max)
            const = _signed(rng, 1, const_max)
            return coef, const, coef, const
        if problem_type == "cancelling_middle":
            const = _signed(rng, 1, 4 * const_max)
            return 1, const, 1, -const
        if problem_type == "fraction_constants":
            den_b = rng.choice((2, 3, 4, 5, 6))
            den_d = rng.choice((2, 3, 4, 5, 6))
            return (
                1,
                Fraction(_signed(rng, 1, frac_max), den_b),
                1,
                Fraction(_signed(rng, 1, frac_max), den_d),
            )
        if problem_type == "decimal_constants":
            den = rng.choice((2, 4, 5, 10))
            return (
                Fraction(1, den),
                Fraction(_signed(rng, 1, 10 * frac_max), 10),
                den,
                Fraction(_signed(rng, 1, 10 * frac_max), 10),
            )
        # boundary_coefficients
        return (
            abs(_rollover(rng, coef_max)),
            _rollover(rng, 10 * const_max),
            _rollover(rng, coef_max),
            _rollover(rng, 10 * const_max),
        )


class _Stage6FactoringDiversityGenerator(ProblemGenerator):
    _stage_id = "6.3.1"
    _copy = "a"

    @property
    def stage(self) -> str:
        return self._stage_id

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        table = _SQUARE_SHAPES if self._stage_id in {"6.3.7", "6.3.8"} else _FACTOR_SHAPES
        return list(table[self._copy])

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        steps = problem_data.get("steps")
        if steps is None:
            raise ValueError("Stage 6 factoring diversity reasoning requires precomputed steps")
        return tuple(steps)

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        types = tuple(self.problem_types)
        problem_type = problem_type if problem_type in types else types[rng.randrange(len(types))]
        if self._stage_id in {"6.3.7", "6.3.8"}:
            return self._complete_square(problem_type, difficulty, rng)
        if problem_type.startswith("gcf"):
            return self._gcf(problem_type, difficulty, rng)

        (a, b), (c, d) = self._factor_pair(problem_type, rng)
        lead = a * c
        middle = a * d + b * c
        const = b * d
        question_expr = _poly2(lead, middle, const, _ASCII_MINUS)
        answer = f"{_linear(a, b)}{_linear(c, d)}"
        if self.stage == "6.3.4":
            # AC method: split the middle term into the two products that
            # actually group, then read the factors off. The old `group` line
            # printed the answer verbatim one step early -- a duplicate, not a
            # transformation.
            split = _sum_terms(((lead, "x^2"), (a * d, "x"), (b * c, "x"), (const, "")))
            steps = (
                ReasoningStep(f"$ac={_num(lead)},\\ bd={_num(const)}$", "target"),
                ReasoningStep(f"$ad+bc={_num(a)}\\cdot{_num(d)}+{_num(b)}\\cdot{_num(c)}={_num(middle)}$", "split_middle"),
                ReasoningStep(f"${split}$", "group"),
                ReasoningStep(f"$= {answer}$", "result"),
            )
        else:
            steps = (
                ReasoningStep(f"$ac={_num(lead)},\\ bd={_num(const)}$", "target"),
                ReasoningStep(f"$ad+bc={_num(a)}\\cdot{_num(d)}+{_num(b)}\\cdot{_num(c)}={_num(middle)}$", "middle"),
                ReasoningStep(f"$= {answer}$", "result"),
            )
        return Problem(
            question_template=f"Factor the {problem_type.replace('_', '-')} polynomial ${question_expr}$",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={},
            symbolic_answer=answer,
        )

    def _factor_pair(
        self, problem_type: str, rng: random.Random
    ) -> tuple[tuple[int, int], tuple[int, int]]:
        coef_max, const_max = _FACTOR_RANGES[self._stage_id]
        if problem_type == "zero_root":
            return _canonical((1, 0), (1, _signed(rng, 1, const_max)))
        if problem_type == "repeated_root":
            coef, const = _primitive(rng, coef_max, const_max)
            return (coef, const), (coef, const)
        if problem_type == "minus_one_root":
            return _canonical((1, 1), (1, _signed(rng, 1, const_max)))
        if problem_type == "opposite_boundary_roots":
            const = abs(_rollover(rng, 10 * const_max))
            return _canonical((1, const), (1, -const))
        if problem_type == "leading_grouping":
            return _canonical(
                _primitive(rng, coef_max, const_max, coef_min=2),
                _primitive(rng, coef_max, const_max, coef_min=2),
            )
        # square_boundary: difference of squares with a leading coefficient
        for _ in range(64):
            coef = rng.randint(2, coef_max + 1)
            const = abs(_rollover(rng, 10 * const_max))
            if gcd(coef, const) == 1:
                break
        else:  # pragma: no cover
            coef, const = 2, 1
        return _canonical((coef, const), (coef, -const))

    def _gcf(self, problem_type: str, difficulty: float, rng: random.Random) -> Problem:
        """``(1/q)x(ax + b)`` with ``gcd(a, b) = gcd(a, q) = gcd(b, q) = 1``.

        The coprimality is what makes `1/q` RECOVERABLE from the printed
        coefficients: both print with denominator `q`, and the residual factor is
        primitive, so `g` is the unique rational content. Without it the question
        would not determine `g` and the trace's first line would be an unguessable
        bit -- the ungrounded-operator defect in a different costume.
        """
        _, const_max = _FACTOR_RANGES.get(self._stage_id, (4, 20))
        denominators = _GCF_DENOMS[problem_type]
        limit = max(6, 3 * const_max)
        for _ in range(200):
            den = rng.choice(denominators)
            # Leading coefficient POSITIVE: `-13/8x^2 - 33/8x` factors as either
            # `1/8x(-13x-33)` or `-1/8x(13x+33)`, so a negative lead would make
            # the sign of `g` a coin flip the question cannot resolve.
            lead = rng.randint(1, limit)
            const = _signed(rng, 1, limit)
            if gcd(abs(lead), abs(const)) != 1:
                continue
            if gcd(abs(lead), den) != 1 or gcd(abs(const), den) != 1:
                continue
            break
        else:  # pragma: no cover - the coprime rejection succeeds within a few tries
            den, lead, const = 2, 1, 1
        g = Fraction(1, den)
        question_expr = _poly2(g * lead, g * const, 0, _ASCII_MINUS)
        expr = _poly2(g * lead, g * const, 0)
        sign = "+" if const > 0 else SCRATCH_MINUS
        answer = f"{_num(g)}x({_num(lead)}x {sign} {_num(abs(const))})"
        steps = (
            ReasoningStep(f"$g={_num(g)}x$", "gcf"),
            ReasoningStep(f"${expr}={_num(g)}x({_num(lead)}x)+{_num(g)}x({_num(const)})$", "split"),
            ReasoningStep(f"$= {answer}$", "result"),
        )
        return Problem(
            question_template=f"Factor the {problem_type.replace('_', '-')} polynomial ${question_expr}$",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={},
            symbolic_answer=answer,
        )

    def _complete_square(self, problem_type: str, difficulty: float, rng: random.Random) -> Problem:
        lead = 1 if self._stage_id == "6.3.7" else rng.randint(2, 12)
        if problem_type == "boundary_center":
            if self._stage_id == "6.3.8":
                lead = rng.choice((2, 9, 10, 11, 12))
            center: int | Fraction = _rollover(rng, 100)
            offset = rng.randint(1, 400)
        elif problem_type == "fraction_center":
            if self._stage_id == "6.3.8":
                lead = rng.randint(2, 12)
            numerator = 2 * rng.randint(0, 30) + 1  # odd -> a genuine half
            center = Fraction(-numerator if rng.random() < 0.5 else numerator, 2)
            # Pick the offset so the CONSTANT term stays an integer: a half
            # centre makes lead*h^2 fractional, and a fractional constant in the
            # question is a different (harder) stage than "completing the square".
            exact = lead * center * center
            offset = (exact - int(exact)) + rng.randint(1, 400)
        elif problem_type == "zero_offset":
            center = _signed(rng, 1, 30)
            offset = 0
        else:  # integer_center
            center = _signed(rng, 1, 30)
            offset = rng.randint(1, 400)

        b = -2 * lead * center
        c = lead * center * center - offset
        question_expr = f"{_poly2(lead, b, c, _ASCII_MINUS)} = 0"
        radicand = Fraction(offset, lead)
        if offset == 0:
            answer = f"x = {_num(center)}"
        else:
            answer = f"x = {_num(center)} \\pm \\sqrt{{{_num(radicand)}}}"

        square = f"({_shift(center)})^2"
        body: list[ReasoningStep] = []
        # lead == 1 (6.3.7): restate, then complete the square directly -- a
        # `divide` line would repeat the previous line verbatim.
        # lead > 1 (6.3.8): pull the leading coefficient out first, then divide.
        if lead == 1:
            body.append(ReasoningStep(f"${_poly2(lead, b, c)} = 0$", "restate"))
            body.append(ReasoningStep(
                f"${square}={_num(offset)}$",
                "complete_square_zero" if offset == 0 else "complete_square"))
        else:
            inner = _poly2(1, Fraction(b, lead), 0)
            trailing = "" if c == 0 else (
                f" + {_num(c)}" if c > 0 else f" {SCRATCH_MINUS} {_num(abs(c))}")
            body.append(ReasoningStep(
                f"${_num(lead)}({inner}){trailing} = 0$", "factor_leading"))
            body.append(ReasoningStep(
                f"${_num(lead)}{square}={_num(offset)}$",
                "complete_square_zero" if offset == 0 else "complete_square"))
            body.append(ReasoningStep(
                f"${square}={_num(radicand)}$",
                "divide_zero" if offset == 0 else "divide"))
        if offset == 0:
            body += [
                ReasoningStep(f"${_shift(center)}=0$", "square_zero"),
                ReasoningStep(f"$x={_num(center)}$", "result"),
            ]
        else:
            body += [
                ReasoningStep(f"${_shift(center)}=\\pm\\sqrt{{{_num(radicand)}}}$", "square_root"),
                ReasoningStep(f"${answer}$", "result"),
            ]
        return Problem(
            question_template=(
                f"Solve the {problem_type.replace('_', '-')} case by completing "
                f"the square ${question_expr}$"
            ),
            steps=tuple(body),
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={},
            symbolic_answer=answer,
        )


def _register_poly_diversity() -> None:
    for stage_id in ("6.2.1", "6.2.2", "6.2.3", "6.2.4", "6.2.5"):
        for copy in ("a", "b"):
            name = f"poly_foil_diversity_{copy}_{stage_id.replace('.', '_')}"
            cls = type(
                f"PolyFoilDiversity{copy.upper()}{stage_id.replace('.', '_')}",
                (_Stage6FoilDiversityGenerator,),
                {"_stage_id": stage_id, "_copy": copy, "__module__": __name__},
            )
            GeneratorRegistry.register(name)(cls)
    for stage_id in ("6.3.1", "6.3.2", "6.3.3", "6.3.4", "6.3.5", "6.3.6", "6.3.7", "6.3.8"):
        for copy in ("a", "b"):
            name = f"poly_factor_diversity_{copy}_{stage_id.replace('.', '_')}"
            cls = type(
                f"PolyFactorDiversity{copy.upper()}{stage_id.replace('.', '_')}",
                (_Stage6FactoringDiversityGenerator,),
                {"_stage_id": stage_id, "_copy": copy, "__module__": __name__},
            )
            GeneratorRegistry.register(name)(cls)


_register_poly_diversity()
