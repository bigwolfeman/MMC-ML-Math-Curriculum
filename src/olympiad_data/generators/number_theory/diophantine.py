"""
Number theory extension generators for Stage 7.8-7.9.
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
from olympiad_data.generators.geometry.strategy_common import spin_question
from olympiad_data.language.query_templates import slots_in


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=operation)


@GeneratorRegistry.register("diophantine_linear_7h")
class LinearDiophantineGenerator(ProblemGenerator):
    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use Stage 8 strategy substages instead

    @property
    def domain(self) -> Domain:
        return Domain.NUMBER_THEORY

    @property
    def problem_types(self) -> List[str]:
        return ["integer_solution", "positive_solution"]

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
        a = rng.randint(2, 6)
        b = rng.randint(2, 7)

        # A linear Diophantine ax+by=c has infinitely many solutions, so the question must
        # name a UNIQUE one and the generator must emit exactly that canonical solution
        # (the random seed pair used to build c is NOT canonical). We seed c from a pair,
        # then recompute the canonical solution the question asks for.
        if problem_type == "positive_solution":
            x_seed = rng.randint(1, 6)
            y_seed = rng.randint(1, 6)
            c = a * x_seed + b * y_seed
            # positive solution with the smallest x (x>=1 and y=(c-a*x)/b >= 1). The seed
            # pair guarantees at least one exists, so next() never raises.
            x0 = next(x for x in range(1, c // a + 1) if (c - a * x) > 0 and (c - a * x) % b == 0)
            y0 = (c - a * x0) // b
            solution_noun = "the positive integer solution"
            constraint = "with the smallest $x$"
        else:
            x_seed = rng.randint(-4, 6)
            y_seed = rng.randint(-4, 6)
            c = a * x_seed + b * y_seed
            # integer solution with the smallest non-negative x. gcd(a,b) | c (c is built
            # from an integer combination), so a solution exists within [0, b).
            x0 = next(x for x in range(0, b + 1) if (c - a * x) % b == 0)
            y0 = (c - a * x0) // b
            solution_noun = "the integer solution"
            constraint = "with the smallest non-negative $x$"

        gcd_ab = math.gcd(a, b)
        steps = self.generate_reasoning(
            {"a": a, "b": b, "c": c, "x0": x0, "y0": y0, "gcd": gcd_ab}
        )
        # D-19: this site used to splice {{SOLVE_QUERY}} in front of a noun
        # phrase ("Solve the positive integer solution with the smallest $x$ to
        # $5x + 2y = 25$."), which is ungrammatical for ALL TEN of that bank's
        # entries -- "solve" takes the equation as its object, not the answer.
        # The bank this site actually wants is FIND_QUERY, whose entries all
        # take a noun phrase. Terminating with "?" (not ".") because FIND_QUERY
        # carries the interrogative "What is". Every variant states a, b, c and
        # the uniqueness constraint, so the question still fixes the trace
        # shape and still grounds its own answer.
        equation = f"${a}x + {b}y = {c}$"
        question_template = spin_question(
            rng,
            f"{{{{FIND_QUERY}}}} {solution_noun} to {equation} {constraint}?",
            f"{{{{GIVEN_IF}}}} {equation}, {{{{FIND_QUERY}}}} {solution_noun} {constraint}?",
            f"For {equation}, {{{{FIND_QUERY}}}} {solution_noun} {constraint}?",
        )
        return Problem(
            question_template=question_template,
            steps=steps,
            answer=f"({x0}, {y0})",
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots=slots_in(question_template),
        )

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        a = problem_data["a"]
        b = problem_data["b"]
        c = problem_data["c"]
        x0 = problem_data["x0"]
        y0 = problem_data["y0"]
        gcd_ab = problem_data["gcd"]
        return (
            _step(rf"$\gcd({a},{b})={gcd_ab}$", "gcd"),
            _step(rf"${gcd_ab}\mid {c}$, so a solution exists", "existence"),
            _step(rf"${a}({x0})+{b}({y0})={c}$", "verify"),
            _step(rf"$= ({x0}, {y0})$", "result"),
        )


@GeneratorRegistry.register("pythagorean_triples_7i")
class PythagoreanTriplesGenerator(ProblemGenerator):
    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use Stage 8 strategy substages instead

    @property
    def domain(self) -> Domain:
        return Domain.NUMBER_THEORY

    @property
    def problem_types(self) -> List[str]:
        return ["generate_triple", "verify_triple"]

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

        m = rng.randint(2, 5 + int(difficulty * 2))
        n = rng.randint(1, m - 1)
        while math.gcd(m, n) != 1 or (m - n) % 2 == 0:
            m = rng.randint(2, 5 + int(difficulty * 2))
            n = rng.randint(1, m - 1)

        a = m * m - n * n
        b = 2 * m * n
        c = m * m + n * n
        a, b = sorted((a, b))
        steps = self.generate_reasoning({"m": m, "n": n, "a": a, "b": b, "c": c})

        if problem_type == "generate_triple":
            question = "{{FIND_QUERY}} a primitive Pythagorean triple from Euclid's formula."
            answer = f"({a}, {b}, {c})"
        else:
            question = f"{{{{VERIFY_QUERY}}}} whether $({a}, {b}, {c})$ is a Pythagorean triple."
            answer = "yes"

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={
                "FIND_QUERY": "FIND_QUERY",
                "VERIFY_QUERY": "PROVE_QUERY",
            },
            numeric_answer=float(c),
        )

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        m = problem_data["m"]
        n = problem_data["n"]
        a = problem_data["a"]
        b = problem_data["b"]
        c = problem_data["c"]
        return (
            _step(r"$a=m^2-n^2,\ b=2mn,\ c=m^2+n^2$", "formula"),
            _step(rf"$m={m},\ n={n}$", "substitute"),
            _step(rf"$a={a},\ b={b},\ c={c}$", "compute"),
            _step(rf"${a}^2+{b}^2={c}^2$", "verify"),
        )
