"""
Sequence and series generators for Stage 6.15.

Fresh rewrite — the v1 generators (sequences.py, series.py) have wrong
stage IDs, crash bugs, NLP in scratchpads, and don't follow conventions.

Stages:
    6.15.1: Arithmetic sequences — find nth term, common difference
    6.15.2: Arithmetic series — Sₙ = n(a₁+aₙ)/2
    6.15.3: Geometric sequences — find nth term, common ratio
    6.15.4: Geometric series — Sₙ = a₁(1−rⁿ)/(1−r)

All scratchpads are pure symbols. No NLP.
"""

from __future__ import annotations

import random
from typing import List

from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import (
    SCRATCH_TIMES,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
    SCRATCH_ARROW,
)

__all__ = [
    "ArithSeqGenerator",
    "ArithSeriesGenerator",
    "GeomSeqGenerator",
    "GeomSeriesGenerator",
]


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _fmt(n: int) -> str:
    return f"{n:,}"


def _signed(n: int) -> str:
    if n < 0:
        return f"{SCRATCH_MINUS}{_fmt(abs(n))}"
    return _fmt(n)


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


def _series_question(rng: random.Random, sequence_kind: str, n: int, terms_str: str) -> str:
    return _question(
        rng,
        (
            "Compute $S_{{{n}}}$ for the {sequence_kind} series ${terms}$.",
            "Find the partial sum $S_{{{n}}}$ from ${terms}$.",
            "Evaluate the first {n} terms of the {sequence_kind} series ${terms}$.",
            "Return $S_{{{n}}}$ for ${terms}$.",
        ),
        sequence_kind=sequence_kind,
        n=_fmt(n),
        terms=terms_str,
    )


class _SeqBase(ProblemGenerator):
    def generate_reasoning(self, problem_data):
        return ()


# =========================================================================
# 6.15.1: Arithmetic sequences
# aₙ = a₁ + (n−1)d
# Problem types:
#   - Given first few terms, find nth term
#   - Given a₁ and d, find aₙ
#   - Given two terms, find d
# =========================================================================

@GeneratorRegistry.register("arith_seq")
class ArithSeqGenerator(_SeqBase):
    """6.15.1 — Arithmetic sequences."""

    @property
    def stage(self) -> str:
        return "6.15.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["arith_seq"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        mode = rng.choice(["find_term", "find_d", "find_n"])

        a1 = rng.randint(-10, 20)
        d = rng.randint(-5, 8)
        while d == 0:
            d = rng.randint(-5, 8)
        n = rng.randint(5, 15)
        an = a1 + (n - 1) * d

        steps = []

        if mode == "find_term":
            # Show first 4 terms, ask for nth
            terms = [_signed(a1 + i * d) for i in range(4)]
            terms_str = ", ".join(terms) + ", ..."

            steps.append(_step(f"d = {terms[1]} {SCRATCH_MINUS} {terms[0]} = {_signed(d)}", "find_d"))
            steps.append(_step(f"a_{{{n}}} = {_signed(a1)} {SCRATCH_PLUS} ({_fmt(n)} {SCRATCH_MINUS} 1) {SCRATCH_TIMES} {_signed(d)}", "formula"))
            steps.append(_step(f"a_{{{n}}} = {_signed(a1)} {SCRATCH_PLUS} {_fmt(n - 1)} {SCRATCH_TIMES} {_signed(d)}", "simplify"))
            steps.append(_step(f"a_{{{n}}} = {_signed(a1)} {SCRATCH_PLUS} {_signed((n - 1) * d)}", "multiply"))
            steps.append(_step(f"a_{{{n}}} = {_signed(an)}", "result"))

            question = f"{{{{COMPUTE_QUERY}}}} $a_{{{n}}}$: ${terms_str}$?"
            answer = _signed(an)

        elif mode == "find_d":
            # Given a₁ and aₙ, find d
            steps.append(_step(f"a_{{{n}}} = a_1 {SCRATCH_PLUS} ({_fmt(n)} {SCRATCH_MINUS} 1)d", "formula"))
            steps.append(_step(f"{_signed(an)} = {_signed(a1)} {SCRATCH_PLUS} {_fmt(n - 1)}d", "substitute"))
            steps.append(_step(f"{_fmt(n - 1)}d = {_signed(an)} {SCRATCH_MINUS} {_signed(a1)}", "isolate"))
            steps.append(_step(f"{_fmt(n - 1)}d = {_signed(an - a1)}", "compute"))
            steps.append(_step(f"d = {_signed(d)}", "divide"))

            question = f"{{{{COMPUTE_QUERY}}}} $d$: $a_1 = {_signed(a1)}$, $a_{{{n}}} = {_signed(an)}$?"
            answer = _signed(d)

        else:  # find_n
            # Given a₁, d, and aₙ, find n
            steps.append(_step(f"{_signed(an)} = {_signed(a1)} {SCRATCH_PLUS} (n {SCRATCH_MINUS} 1) {SCRATCH_TIMES} {_signed(d)}", "formula"))
            steps.append(_step(f"(n {SCRATCH_MINUS} 1) {SCRATCH_TIMES} {_signed(d)} = {_signed(an - a1)}", "isolate"))
            steps.append(_step(f"n {SCRATCH_MINUS} 1 = {_signed((an - a1) // d)}", "divide"))
            steps.append(_step(f"n = {_fmt(n)}", "add"))

            question = f"{{{{COMPUTE_QUERY}}}} $n$: $a_1 = {_signed(a1)}$, $d = {_signed(d)}$, $a_n = {_signed(an)}$?"
            answer = _fmt(n)

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=float(an) if mode == "find_term" else float(d) if mode == "find_d" else float(n),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )


# =========================================================================
# 6.15.2: Arithmetic series
# Sₙ = n(a₁ + aₙ)/2
# =========================================================================

@GeneratorRegistry.register("arith_series")
class ArithSeriesGenerator(_SeqBase):
    """6.15.2 — Arithmetic series (summation)."""

    @property
    def stage(self) -> str:
        return "6.15.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["arith_series"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        a1 = rng.randint(1, 15)
        d = rng.randint(1, 6)
        n = rng.randint(5, 12)
        if rng.random() < 0.2:
            d = -d
            a1 = rng.randint(20, 50)

        an = a1 + (n - 1) * d
        # Ensure n*(a1+an) is even for clean division
        while (n * (a1 + an)) % 2 != 0:
            n += 1
            an = a1 + (n - 1) * d

        sn = n * (a1 + an) // 2

        # Show first few terms
        terms = [_signed(a1 + i * d) for i in range(min(4, n))]
        terms_str = " {PLUS} ".join(terms).replace("{PLUS}", SCRATCH_PLUS)
        if n > 4:
            terms_str += f" {SCRATCH_PLUS} ... {SCRATCH_PLUS} {_signed(an)}"

        steps = []
        steps.append(_step(f"a_1 = {_signed(a1)}, d = {_signed(d)}, n = {_fmt(n)}", "identify"))
        steps.append(_step(f"a_{{{n}}} = {_signed(a1)} {SCRATCH_PLUS} {_fmt(n - 1)} {SCRATCH_TIMES} {_signed(d)} = {_signed(an)}", "last_term"))
        steps.append(_step(f"S_{{{n}}} = {_fmt(n)}({_signed(a1)} {SCRATCH_PLUS} {_signed(an)})/2", "formula"))
        steps.append(_step(f"S_{{{n}}} = {_fmt(n)} {SCRATCH_TIMES} {_fmt(a1 + an)}/2", "add"))
        steps.append(_step(f"S_{{{n}}} = {_fmt(n * (a1 + an))}/2", "multiply"))
        steps.append(_step(f"S_{{{n}}} = {_fmt(sn)}", "divide"))

        question = _series_question(rng, "arithmetic", n, terms_str)
        answer = _fmt(sn)

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=float(sn),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )


# =========================================================================
# 6.15.3: Geometric sequences
# aₙ = a₁ × rⁿ⁻¹
# =========================================================================

@GeneratorRegistry.register("geom_seq")
class GeomSeqGenerator(_SeqBase):
    """6.15.3 — Geometric sequences."""

    @property
    def stage(self) -> str:
        return "6.15.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["geom_seq"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        mode = rng.choice(["find_term", "find_r"])

        a1 = rng.randint(1, 5)
        r = rng.choice([2, 3, -2, -3, 4, 5])
        n = rng.randint(4, 7)

        # Cap to avoid huge numbers
        while abs(a1 * r ** (n - 1)) > 500_000:
            n -= 1

        an = a1 * r ** (n - 1)

        steps = []

        if mode == "find_term":
            terms = [_signed(a1 * r ** i) for i in range(min(4, n))]
            terms_str = ", ".join(terms) + ", ..."

            steps.append(_step(f"r = {terms[1]}/{terms[0]} = {_signed(r)}", "find_r"))
            steps.append(_step(f"a_{{{n}}} = {_signed(a1)} {SCRATCH_TIMES} {_signed(r)}^{{{n - 1}}}", "formula"))
            r_power = r ** (n - 1)
            steps.append(_step(f"a_{{{n}}} = {_signed(a1)} {SCRATCH_TIMES} {_signed(r_power)}", "power"))
            steps.append(_step(f"a_{{{n}}} = {_signed(an)}", "multiply"))

            question = f"{{{{COMPUTE_QUERY}}}} $a_{{{n}}}$: ${terms_str}$?"
            answer = _signed(an)

        else:  # find_r
            steps.append(_step(f"a_{{{n}}} = a_1 {SCRATCH_TIMES} r^{{{n - 1}}}", "formula"))
            steps.append(_step(f"{_signed(an)} = {_signed(a1)} {SCRATCH_TIMES} r^{{{n - 1}}}", "substitute"))
            steps.append(_step(f"r^{{{n - 1}}} = {_signed(an)}/{_signed(a1)} = {_signed(an // a1)}", "divide"))
            steps.append(_step(f"r = {_signed(r)}", "root"))

            question = f"{{{{COMPUTE_QUERY}}}} $r$: $a_1 = {_signed(a1)}$, $a_{{{n}}} = {_signed(an)}$?"
            answer = _signed(r)

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=float(an) if mode == "find_term" else float(r),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )


# =========================================================================
# 6.15.4: Geometric series
# Sₙ = a₁(1 − rⁿ)/(1 − r)  for r ≠ 1
# =========================================================================

@GeneratorRegistry.register("geom_series")
class GeomSeriesGenerator(_SeqBase):
    """6.15.4 — Geometric series (summation)."""

    @property
    def stage(self) -> str:
        return "6.15.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["geom_series"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        a1 = rng.randint(1, 5)
        r = rng.choice([2, 3, -2, 4])
        n = rng.randint(4, 7)

        while abs(a1 * r ** n) > 500_000:
            n -= 1

        r_n = r ** n
        sn = a1 * (1 - r_n) // (1 - r)

        terms = [_signed(a1 * r ** i) for i in range(min(4, n))]
        terms_str = f" {SCRATCH_PLUS} ".join(terms)
        if n > 4:
            terms_str += f" {SCRATCH_PLUS} ..."

        steps = []
        steps.append(_step(f"a_1 = {_signed(a1)}, r = {_signed(r)}, n = {_fmt(n)}", "identify"))
        steps.append(_step(f"S_{{{n}}} = {_signed(a1)}(1 {SCRATCH_MINUS} {_signed(r)}^{{{n}}})/(1 {SCRATCH_MINUS} {_signed(r)})", "formula"))
        steps.append(_step(f"S_{{{n}}} = {_signed(a1)}(1 {SCRATCH_MINUS} {_signed(r_n)})/(1 {SCRATCH_MINUS} {_signed(r)})", "power"))
        steps.append(_step(f"S_{{{n}}} = {_signed(a1)} {SCRATCH_TIMES} {_signed(1 - r_n)}/{_signed(1 - r)}", "subtract"))
        steps.append(_step(f"S_{{{n}}} = {_fmt(sn)}", "compute"))

        question = _series_question(rng, "geometric", n, terms_str)
        answer = _fmt(sn)

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=float(sn),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )
