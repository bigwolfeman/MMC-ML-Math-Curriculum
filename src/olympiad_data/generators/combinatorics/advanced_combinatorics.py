"""
Advanced combinatorics generators parked on the advanced mixed-math stage.

These generators extend the core counting/permutations/combinations set with
cleaner symbolic tasks that still fit the repository's compact scratchpad
style.
"""

from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Tuple

from olympiad_data.generators.base import (
    Domain,
    Problem,
    ProblemGenerator,
    ReasoningStep,
)
from olympiad_data.generators.registry import GeneratorRegistry


def _ncr(n: int, r: int) -> int:
    return math.comb(n, r)


def _lcm(a: int, b: int) -> int:
    return abs(a * b) // math.gcd(a, b)


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=operation)


def _term_to_string(coeff: int, power: int) -> str:
    if coeff == 0:
        return ""
    if power == 0:
        return str(coeff)
    if power == 1:
        return "x" if coeff == 1 else f"{coeff}x"
    return f"x^{power}" if coeff == 1 else f"{coeff}x^{power}"


def _poly_to_string(coeffs: List[int]) -> str:
    parts = [_term_to_string(coeff, power) for power, coeff in reversed(list(enumerate(coeffs)))]
    return " + ".join(part for part in parts if part).replace("+ -", "- ")


def _derangement(n: int) -> int:
    if n == 0:
        return 1
    if n == 1:
        return 0
    d0, d1 = 1, 0
    for k in range(2, n + 1):
        d0, d1 = d1, (k - 1) * (d0 + d1)
    return d1


@GeneratorRegistry.register("inclusion_exclusion_8e")
class InclusionExclusionGenerator(ProblemGenerator):
    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: combinatorics awaits a staged rebuild

    @property
    def domain(self) -> Domain:
        return Domain.COMBINATORICS

    @property
    def problem_types(self) -> List[str]:
        return ["two_sets", "three_sets"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "two_sets":
            n = rng.choice([24, 30, 36, 48, 60, 72])
            a, b = rng.choice([(2, 3), (3, 4), (4, 6), (5, 6)])
            lcm_ab = _lcm(a, b)
            total = n // a + n // b - n // lcm_ab
            data = {
                "problem_type": problem_type,
                "n": n,
                "a": a,
                "b": b,
                "lcm_ab": lcm_ab,
                "total": total,
            }
            question = f"{{{{COUNT_QUERY}}}} integers from $1$ to ${n}$ divisible by ${a}$ or ${b}$."
        else:
            n = rng.choice([60, 90, 120])
            a, b, c = 2, 3, 5
            ab = _lcm(a, b)
            ac = _lcm(a, c)
            bc = _lcm(b, c)
            abc = _lcm(ab, c)
            total = (
                n // a + n // b + n // c
                - n // ab - n // ac - n // bc
                + n // abc
            )
            data = {
                "problem_type": problem_type,
                "n": n,
                "a": a,
                "b": b,
                "c": c,
                "ab": ab,
                "ac": ac,
                "bc": bc,
                "abc": abc,
                "total": total,
            }
            question = f"{{{{COUNT_QUERY}}}} integers from $1$ to ${n}$ divisible by $2$, $3$, or $5$."

        return Problem(
            question_template=question,
            steps=self.generate_reasoning(data),
            answer=str(data["total"]),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"COUNT_QUERY": "COUNT_QUERY"},
            numeric_answer=float(data["total"]),
        )

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        if problem_data["problem_type"] == "two_sets":
            n = problem_data["n"]
            a = problem_data["a"]
            b = problem_data["b"]
            lcm_ab = problem_data["lcm_ab"]
            count_a = n // a
            count_b = n // b
            count_ab = n // lcm_ab
            total = problem_data["total"]
            return (
                _step(r"$|A\cup B|=|A|+|B|-|A\cap B|$", "formula"),
                _step(
                    rf"$= \left\lfloor\frac{{{n}}}{{{a}}}\right\rfloor + \left\lfloor\frac{{{n}}}{{{b}}}\right\rfloor - \left\lfloor\frac{{{n}}}{{{lcm_ab}}}\right\rfloor$",
                    "substitute",
                ),
                _step(rf"$= {count_a} + {count_b} - {count_ab}$", "count"),
                _step(rf"$= {total}$", "result"),
            )

        n = problem_data["n"]
        total = problem_data["total"]
        return (
            _step(r"$|A\cup B\cup C|=|A|+|B|+|C|-|AB|-|AC|-|BC|+|ABC|$", "formula"),
            _step(
                rf"$= {n//2} + {n//3} + {n//5} - {n//6} - {n//10} - {n//15} + {n//30}$",
                "substitute",
            ),
            _step(rf"$= {total}$", "result"),
        )


@GeneratorRegistry.register("binomial_expansion_8f")
class BinomialExpansionGenerator(ProblemGenerator):
    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: combinatorics awaits a staged rebuild

    @property
    def domain(self) -> Domain:
        return Domain.COMBINATORICS

    @property
    def problem_types(self) -> List[str]:
        return ["expand", "coefficient"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        n = rng.randint(2, 4 + int(difficulty))
        a = rng.randint(1, 3 + int(difficulty * 2))

        if problem_type == "expand":
            coeffs = [0] * (n + 1)
            for k in range(n + 1):
                power = n - k
                coeffs[power] = _ncr(n, k) * (a ** k)
            answer = _poly_to_string(coeffs)
            data = {"problem_type": problem_type, "n": n, "a": a, "coeffs": coeffs, "answer": answer}
            question = f"{{{{SIMPLIFY_QUERY}}}} $(x + {a})^{n}$."
            numeric_answer = None
        else:
            power = rng.randint(0, n - 1)
            k = n - power
            coeff = _ncr(n, k) * (a ** k)
            answer = str(coeff)
            data = {
                "problem_type": problem_type,
                "n": n,
                "a": a,
                "power": power,
                "k": k,
                "coeff": coeff,
            }
            question = f"{{{{FIND_QUERY}}}} the coefficient of $x^{power}$ in $(x + {a})^{n}$."
            numeric_answer = float(coeff)

        return Problem(
            question_template=question,
            steps=self.generate_reasoning(data),
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"SIMPLIFY_QUERY": "SIMPLIFY_QUERY", "FIND_QUERY": "FIND_QUERY"},
            numeric_answer=numeric_answer,
        )

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        n = problem_data["n"]
        a = problem_data["a"]
        if problem_data["problem_type"] == "expand":
            answer = problem_data["answer"]
            steps = [_step(r"$(x+a)^n=\sum_{k=0}^{n}\binom{n}{k}x^{n-k}a^k$", "formula")]
            for k in range(n + 1):
                coeff = _ncr(n, k) * (a ** k)
                power = n - k
                term = _term_to_string(coeff, power)
                steps.append(_step(rf"$k={k}: \binom{{{n}}}{{{k}}}\cdot {a}^{k}x^{{{power}}} = {term}$", f"term_{k}"))
            steps.append(_step(rf"$= {answer}$", "result"))
            return tuple(steps)

        power = problem_data["power"]
        k = problem_data["k"]
        coeff = problem_data["coeff"]
        return (
            _step(r"$x^{n-k}$ must match the requested power", "match_power"),
            _step(rf"$n-k={power}\Rightarrow k={k}$", "solve_k"),
            _step(rf"$\binom{{{n}}}{{{k}}}\cdot {a}^{k} = {coeff}$", "result"),
        )


@GeneratorRegistry.register("pascals_triangle_8g")
class PascalsTriangleGenerator(ProblemGenerator):
    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: combinatorics awaits a staged rebuild

    @property
    def domain(self) -> Domain:
        return Domain.COMBINATORICS

    @property
    def problem_types(self) -> List[str]:
        return ["row_sum", "element"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        n = rng.randint(3, 7 + int(difficulty * 2))

        if problem_type == "row_sum":
            total = 2 ** n
            question = f"{{{{FIND_QUERY}}}} the sum of the entries in row ${n}$ of Pascal's triangle."
            data = {"problem_type": problem_type, "n": n, "total": total}
            answer = str(total)
            numeric_answer = float(total)
        else:
            k = rng.randint(1, n - 1)
            value = _ncr(n, k)
            question = f"{{{{FIND_QUERY}}}} entry ${k}$ of row ${n}$ in Pascal's triangle."
            data = {"problem_type": problem_type, "n": n, "k": k, "value": value}
            answer = str(value)
            numeric_answer = float(value)

        return Problem(
            question_template=question,
            steps=self.generate_reasoning(data),
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "FIND_QUERY"},
            numeric_answer=numeric_answer,
        )

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        if problem_data["problem_type"] == "row_sum":
            n = problem_data["n"]
            total = problem_data["total"]
            return (
                _step(r"$\sum_{k=0}^{n}\binom{n}{k}=(1+1)^n$", "identity"),
                _step(rf"$=2^{n}$", "simplify"),
                _step(rf"$= {total}$", "result"),
            )

        n = problem_data["n"]
        k = problem_data["k"]
        value = problem_data["value"]
        return (
            _step(r"$\text{row }n\text{ entry }k=\binom{n}{k}$", "formula"),
            _step(rf"$\binom{{{n}}}{{{k}}} = {value}$", "result"),
        )


@GeneratorRegistry.register("stars_and_bars_8h")
class StarsAndBarsGenerator(ProblemGenerator):
    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: combinatorics awaits a staged rebuild

    @property
    def domain(self) -> Domain:
        return Domain.COMBINATORICS

    @property
    def problem_types(self) -> List[str]:
        return ["nonnegative_solutions", "positive_solutions"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        total = rng.randint(4, 8 + int(difficulty * 3))
        variables = rng.randint(3, 4)

        if problem_type == "nonnegative_solutions":
            count = _ncr(total + variables - 1, variables - 1)
            question = f"{{{{COUNT_QUERY}}}} nonnegative integer solutions to $x_1+\\cdots+x_{variables}={total}$."
            data = {"problem_type": problem_type, "total": total, "variables": variables, "count": count}
        else:
            total = max(total, variables)
            shifted = total - variables
            count = _ncr(shifted + variables - 1, variables - 1)
            question = f"{{{{COUNT_QUERY}}}} positive integer solutions to $x_1+\\cdots+x_{variables}={total}$."
            data = {
                "problem_type": problem_type,
                "total": total,
                "variables": variables,
                "shifted": shifted,
                "count": count,
            }

        return Problem(
            question_template=question,
            steps=self.generate_reasoning(data),
            answer=str(count),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"COUNT_QUERY": "COUNT_QUERY"},
            numeric_answer=float(count),
        )

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        total = problem_data["total"]
        variables = problem_data["variables"]
        count = problem_data["count"]
        if problem_data["problem_type"] == "nonnegative_solutions":
            return (
                _step(r"$\#=\binom{n+k-1}{k-1}$", "formula"),
                _step(rf"$=\binom{{{total + variables - 1}}}{{{variables - 1}}}$", "substitute"),
                _step(rf"$= {count}$", "result"),
            )

        shifted = problem_data["shifted"]
        return (
            _step(r"$x_i\ge1\Rightarrow x_i=y_i+1$", "shift"),
            _step(rf"$y_1+\cdots+y_{variables}={shifted}$", "rewrite"),
            _step(rf"$\binom{{{shifted + variables - 1}}}{{{variables - 1}}} = {count}$", "result"),
        )


@GeneratorRegistry.register("combinations_repetition_8i")
class CombinationsWithRepetitionGenerator(ProblemGenerator):
    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: combinatorics awaits a staged rebuild

    @property
    def domain(self) -> Domain:
        return Domain.COMBINATORICS

    @property
    def problem_types(self) -> List[str]:
        return ["choose_with_repetition"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        types_count = rng.randint(3, 5 + int(difficulty * 2))
        chosen = rng.randint(2, 4 + int(difficulty * 2))
        count = _ncr(types_count + chosen - 1, chosen)
        data = {"types_count": types_count, "chosen": chosen, "count": count}
        return Problem(
            question_template=(
                f"{{{{COUNT_QUERY}}}} ways to choose ${chosen}$ objects from ${types_count}$ types with repetition allowed."
            ),
            steps=self.generate_reasoning(data),
            answer=str(count),
            stage=self.stage,
            domain=self.domain,
            problem_type="choose_with_repetition",
            difficulty=difficulty,
            spin_slots={"COUNT_QUERY": "COUNT_QUERY"},
            numeric_answer=float(count),
        )

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        types_count = problem_data["types_count"]
        chosen = problem_data["chosen"]
        count = problem_data["count"]
        return (
            _step(r"$\#=\binom{n+r-1}{r}$", "formula"),
            _step(rf"$=\binom{{{types_count + chosen - 1}}}{{{chosen}}}$", "substitute"),
            _step(rf"$= {count}$", "result"),
        )


@GeneratorRegistry.register("derangements_8j")
class DerangementsGenerator(ProblemGenerator):
    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: combinatorics awaits a staged rebuild

    @property
    def domain(self) -> Domain:
        return Domain.COMBINATORICS

    @property
    def problem_types(self) -> List[str]:
        return ["derange"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        n = rng.randint(3, 6)
        count = _derangement(n)
        data = {"n": n, "count": count}
        return Problem(
            question_template=f"{{{{COUNT_QUERY}}}} derangements of ${n}$ objects.",
            steps=self.generate_reasoning(data),
            answer=str(count),
            stage=self.stage,
            domain=self.domain,
            problem_type="derange",
            difficulty=difficulty,
            spin_slots={"COUNT_QUERY": "COUNT_QUERY"},
            numeric_answer=float(count),
        )

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        n = problem_data["n"]
        count = problem_data["count"]
        if n == 3:
            return (
                _step(r"$D_n=(n-1)(D_{n-1}+D_{n-2})$", "recurrence"),
                _step(r"$D_3=2(D_2+D_1)=2(1+0)$", "substitute"),
                _step(r"$= 2$", "result"),
            )
        return (
            _step(r"$D_n=(n-1)(D_{n-1}+D_{n-2})$", "recurrence"),
            _step(rf"$D_{n} = {count}$", "result"),
        )
