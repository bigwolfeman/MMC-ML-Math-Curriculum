"""Shared helpers for staged geometry strategy generators."""

from __future__ import annotations

import math
import random
import re
import hashlib
from dataclasses import dataclass
from fractions import Fraction

from olympiad_data.core.symbol_spin import SCRATCH_MINUS
from olympiad_data.generators.base import Problem, ReasoningStep


BORDERS = [-1_000, -999, -100, -99, -10, -9, -1, 0, 1, 9, 10, 99, 100, 999, 1_000]
POS_BORDERS = [1, 2, 9, 10, 11, 24, 25, 49, 50, 99, 100, 101, 999, 1_000]
ANGLE_BORDERS = [1, 2, 30, 45, 60, 89, 90, 91, 120, 135, 150, 178, 179]
SIMPLE_RADIAN_DEGREES = (0, 30, 45, 60, 90, 120, 135, 150, 180, 210, 225, 240, 270, 300, 315, 330, 360)
RADIAN_VARIATION_RATE = 0.25
_COMPACT_AROUND_RE = re.compile(r"\s*([=+−\-×·*/<>≤≥≠:;,()])\s*")
_WHITESPACE_RE = re.compile(r"\s+")
_DEGREE_TOKEN_RE = re.compile(r"(?<![0-9,])([0-9][0-9,]*)°")
_RADIAN_TOKEN_RE = re.compile(r"(?<![A-Za-z0-9])(?:(?P<num>[0-9]+)?π(?:/(?P<den>[0-9]+))?)")
_CONVERSION_RE = re.compile(r"\d+°=")


def spin_question(rng: random.Random, *variants: str) -> str:
    """Pick one of several equivalent question phrasings.

    Every ``variant`` is a fully built string (f-strings already interpolated),
    so all numeric RNG draws happen *before* this call. The single draw made
    here is the last RNG event in ``generate()``, which means the chosen numbers
    are bit-identical regardless of which surface phrasing is selected — only
    the question wording changes. Verb ``{{GEOMETRY_*_QUERY}}`` slots embedded in
    a variant still resolve later at spin/format time, so lexical and structural
    diversity compound.

    This is the generalization of the per-theorem variant catalog in
    ``question_variants.py`` for generators whose questions carry inline numbers.
    """
    if not variants:
        raise ValueError("spin_question requires at least one variant")
    if len(variants) == 1:
        return variants[0]
    return variants[rng.randrange(len(variants))]


def step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def dsl(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=operation)


def compact_trace_atom(content: str) -> str:
    """Return a stable low-prose trace atom without changing numeric payloads."""

    compact = _COMPACT_AROUND_RE.sub(r"\1", content.strip())
    return _WHITESPACE_RE.sub("_", compact)


def canonical_step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${compact_trace_atom(content)}$", operation=operation)


def canonical_dsl(content: str, operation: str) -> ReasoningStep:
    if content.startswith(("fact:", "check:", "solve:")):
        prefix, payload = content.split(":", 1)
        return ReasoningStep(
            content=f"{prefix}: {compact_trace_atom(payload)}",
            operation=operation,
        )
    return ReasoningStep(content=content, operation=operation)


def fmt_int(value: int) -> str:
    if value < 0:
        return f"{SCRATCH_MINUS}{abs(value):,}"
    return f"{value:,}"


def fmt_frac(value: Fraction | int) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return fmt_int(value.numerator)
    if value.numerator < 0:
        return f"{SCRATCH_MINUS}{abs(value.numerator):,}/{value.denominator:,}"
    return f"{value.numerator:,}/{value.denominator:,}"


def fmt_divisor(value: Fraction | int) -> str:
    """A divisor after ``÷``: bracketed when it is a fraction, so ``4,851÷(99/100)``
    reads one way under any precedence (Q-DSL W1, 2026-11-06)."""
    text = fmt_frac(value)
    return f"({text})" if Fraction(value).denominator != 1 else text


def fmt_degree(value: int) -> str:
    return f"{fmt_int(value)}°"


def _fmt_radian_fraction(value: Fraction) -> str:
    if value == 0:
        return "0"

    numerator = value.numerator
    denominator = value.denominator
    if denominator == 1:
        return "π" if numerator == 1 else f"{fmt_int(numerator)}π"
    if numerator == 1:
        return f"π/{fmt_int(denominator)}"
    return f"{fmt_int(numerator)}π/{fmt_int(denominator)}"


def fmt_radian(value: int | Fraction) -> str:
    return _fmt_radian_fraction(Fraction(value) / 180)


def has_simple_radian(value: int | Fraction) -> bool:
    angle = Fraction(value)
    return angle.denominator == 1 and int(angle) in SIMPLE_RADIAN_DEGREES


@dataclass(frozen=True)
class AngleUnit:
    use_radians: bool

    def fmt(self, value: int | Fraction) -> str:
        return fmt_radian(value) if self.use_radians else fmt_degree(int(value))

    def numeric(self, value: int | Fraction) -> float:
        if self.use_radians:
            return math.pi * float(Fraction(value) / 180)
        return float(value)

    def conversion(self, value: int | Fraction) -> str:
        return f"{fmt_degree(int(value))}={fmt_radian(value)}" if self.use_radians else fmt_degree(int(value))


DEGREES = AngleUnit(use_radians=False)
RADIANS = AngleUnit(use_radians=True)


def choose_angle_unit(
    rng: random.Random,
    *values: int | Fraction,
    problem_type: str = "",
    rate: float = RADIAN_VARIATION_RATE,
) -> AngleUnit:
    if not values or not all(has_simple_radian(value) for value in values):
        return DEGREES
    if problem_type:
        buckets = max(1, round(1 / rate))
        marker = rng.randrange(buckets)
        checksum = sum(ord(char) for char in problem_type)
        if (marker + checksum) % buckets == 0:
            return RADIANS
        return DEGREES
    if rng.random() < rate:
        return RADIANS
    return DEGREES


def angle_from_pool(rng: random.Random, low: int = 1, high: int = 178, *, unit: AngleUnit = DEGREES) -> int:
    if unit.use_radians:
        candidates = [angle for angle in SIMPLE_RADIAN_DEGREES if low <= angle <= high]
        if candidates:
            return rng.choice(candidates)
    return rng.randint(low, high)


def _degree_values(text: str) -> tuple[int, ...]:
    return tuple(int(match.group(1).replace(",", "")) for match in _DEGREE_TOKEN_RE.finditer(text))


def _radian_degree_values(text: str) -> tuple[int, ...]:
    values: list[int] = []
    for match in _RADIAN_TOKEN_RE.finditer(text):
        numerator = int(match.group("num") or "1")
        denominator = int(match.group("den") or "1")
        degrees = Fraction(180 * numerator, denominator)
        if degrees.denominator == 1:
            values.append(degrees.numerator)
    return tuple(values)


def _replace_degrees_with_radians(text: str) -> str:
    return _DEGREE_TOKEN_RE.sub(lambda match: fmt_radian(int(match.group(1).replace(",", ""))), text)


def _stable_fraction(surface: str) -> float:
    digest = hashlib.sha256(surface.encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big") / 2**64


def _conversion_payload(values: tuple[int, ...]) -> str:
    ordered = sorted(set(values), key=lambda value: (value not in (180, 90, 360, 60, 45, 30), value))
    return ";".join(f"{fmt_degree(value)}={fmt_radian(value)}" for value in ordered)


def _attach_conversion(steps: tuple[ReasoningStep, ...] | list[ReasoningStep], conversion: str) -> tuple[ReasoningStep, ...]:
    converted_steps = list(steps)
    for index, old_step in enumerate(converted_steps):
        if old_step.content.startswith("fact:"):
            converted_steps[index] = ReasoningStep(
                content=f"{old_step.content};{conversion}",
                operation=old_step.operation,
                justification=old_step.justification,
            )
            return tuple(converted_steps)

    if converted_steps:
        first = converted_steps[0]
        converted_steps[0] = ReasoningStep(
            content=f"{first.content};{conversion}",
            operation=first.operation,
            justification=first.justification,
        )
    return tuple(converted_steps)


def maybe_radianize_problem(problem: Problem, *, rate: float = RADIAN_VARIATION_RATE) -> Problem:
    surface = "\n".join(
        (
            problem.question_template,
            problem.answer,
            problem.symbolic_answer or "",
            *(step.content for step in problem.steps),
        )
    )
    values = _degree_values(surface)
    if not values:
        if "π" not in surface or _CONVERSION_RE.search(surface):
            return problem
        radian_values = _radian_degree_values(surface)
        if not radian_values:
            return problem
        return Problem(
            question_template=problem.question_template,
            steps=_attach_conversion(problem.steps, _conversion_payload(radian_values)),
            answer=problem.answer,
            stage=problem.stage,
            domain=problem.domain,
            problem_type=problem.problem_type,
            difficulty=problem.difficulty,
            spin_slots=problem.spin_slots,
            numeric_answer=problem.numeric_answer,
            symbolic_answer=problem.symbolic_answer,
        )
    if not all(has_simple_radian(value) for value in values):
        return problem
    if _stable_fraction(surface) >= rate:
        return problem

    conversion = _conversion_payload(values)
    converted_steps: list[ReasoningStep] = []
    conversion_attached = False
    for old_step in problem.steps:
        content = _replace_degrees_with_radians(old_step.content)
        if not conversion_attached and content.startswith("fact:"):
            content = f"{content};{conversion}"
            conversion_attached = True
        converted_steps.append(ReasoningStep(content=content, operation=old_step.operation, justification=old_step.justification))

    if not conversion_attached:
        converted_steps = list(_attach_conversion(converted_steps, conversion))

    numeric_answer = problem.numeric_answer
    exact_degree_answer = _DEGREE_TOKEN_RE.fullmatch(problem.answer)
    if exact_degree_answer is not None:
        numeric_answer = RADIANS.numeric(int(exact_degree_answer.group(1).replace(",", "")))

    return Problem(
        question_template=_replace_degrees_with_radians(problem.question_template),
        steps=tuple(converted_steps),
        answer=_replace_degrees_with_radians(problem.answer),
        stage=problem.stage,
        domain=problem.domain,
        problem_type=problem.problem_type,
        difficulty=problem.difficulty,
        spin_slots=problem.spin_slots,
        numeric_answer=numeric_answer,
        symbolic_answer=_replace_degrees_with_radians(problem.symbolic_answer or problem.answer),
    )


def attach_radian_conversion(problem: Problem) -> Problem:
    return maybe_radianize_problem(problem, rate=0.0)


def fmt_point(x: int, y: int) -> str:
    return f"({fmt_int(x)}, {fmt_int(y)})"


def signed(value: int | Fraction) -> str:
    value = Fraction(value)
    if value < 0:
        return f"− {fmt_frac(abs(value))}"
    return f"+ {fmt_frac(value)}"


def compact_signed(value: int | Fraction) -> str:
    value = Fraction(value)
    if value < 0:
        return f"−{fmt_frac(abs(value))}"
    return f"+{fmt_frac(value)}"
