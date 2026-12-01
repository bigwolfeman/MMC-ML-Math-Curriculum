from __future__ import annotations

import random
import re
from math import gcd

import pytest

from olympiad_data.certification import build_certification_report
from olympiad_data.core.tokens import MAX_STEPS
from olympiad_data.generators.fractions.simplify_v2 import (
    FractionSimplification2DigitGenerator,
    FractionSimplification3DigitGenerator,
    FractionSimplification4DigitGenerator,
)


GENERATORS = (
    FractionSimplification2DigitGenerator,
    FractionSimplification3DigitGenerator,
    FractionSimplification4DigitGenerator,
)
EUCLID_RE = re.compile(r"^(\d+) = (\d+) × (\d+) \+ (\d+)$")
THOUSANDS_SEPARATOR_RE = re.compile(r"\d,\d{3}\b")


def _problem_data(num: int, den: int) -> dict[str, int]:
    divisor = gcd(num, den)
    return {
        "unsimplified_num": num,
        "unsimplified_den": den,
        "gcd_value": divisor,
        "simplified_num": num // divisor,
        "simplified_den": den // divisor,
    }


def _assert_euclidean_chain(problem) -> None:
    euclid_steps = [
        step for step in problem.steps if step.operation == "euclidean_division"
    ]
    assert euclid_steps

    previous_divisor = None
    previous_remainder = None
    for step in euclid_steps:
        match = EUCLID_RE.fullmatch(step.content)
        assert match is not None, step.content
        dividend, quotient, divisor, remainder = map(int, match.groups())
        assert dividend == quotient * divisor + remainder
        assert 0 <= remainder < divisor
        if previous_divisor is not None:
            assert dividend == previous_divisor
            assert divisor == previous_remainder
        previous_divisor = divisor
        previous_remainder = remainder

    assert previous_remainder == 0
    assert [step.operation for step in problem.steps[-5:]] == [
        "find_gcd",
        "divide_numerator",
        "divide_denominator",
        "reduce_fraction",
        "verify",
    ]


def test_known_deep_euclidean_trace_is_exact() -> None:
    generator = FractionSimplification3DigitGenerator()
    steps = generator.generate_reasoning(_problem_data(466, 754), random.Random(0))

    assert [step.content for step in steps] == [
        "754 = 1 × 466 + 288",
        "466 = 1 × 288 + 178",
        "288 = 1 × 178 + 110",
        "178 = 1 × 110 + 68",
        "110 = 1 × 68 + 42",
        "68 = 1 × 42 + 26",
        "42 = 1 × 26 + 16",
        "26 = 1 × 16 + 10",
        "16 = 1 × 10 + 6",
        "10 = 1 × 6 + 4",
        "6 = 1 × 4 + 2",
        "4 = 2 × 2 + 0",
        "$\\gcd(466, 754) = 2$",
        "466 ÷ 2 = 233",
        "754 ÷ 2 = 377",
        "466/754 = 233/377",
        "$\\gcd(233, 377) = 1$",
    ]


@pytest.mark.parametrize("generator_type", GENERATORS)
def test_generated_fraction_traces_share_one_valid_schema(generator_type) -> None:
    generator = generator_type()
    rng = random.Random(20260712)

    for _ in range(1_000):
        problem = generator.generate(difficulty=1.0, _rng=rng)
        _assert_euclidean_chain(problem)
        assert generator.validate(problem)
        assert len(problem.steps) <= MAX_STEPS
        assert THOUSANDS_SEPARATOR_RE.search(problem.answer) is None
        assert all(
            THOUSANDS_SEPARATOR_RE.search(step.content) is None
            for step in problem.steps
        )


@pytest.mark.parametrize("generator_type", GENERATORS)
def test_reasoning_schema_does_not_depend_on_digit_width(generator_type) -> None:
    generator = generator_type()
    steps = generator.generate_reasoning(_problem_data(48, 64), random.Random(0))

    assert [step.operation for step in steps] == [
        "euclidean_division",
        "euclidean_division",
        "find_gcd",
        "divide_numerator",
        "divide_denominator",
        "reduce_fraction",
        "verify",
    ]


@pytest.mark.parametrize("generator_type", GENERATORS)
def test_explicit_fraction_trace_passes_production_certification(generator_type) -> None:
    problem = generator_type().generate(
        difficulty=1.0,
        _rng=random.Random(20260712),
    )
    report = build_certification_report(
        problem,
        policy="olympiad_certified",
        use_z3=False,
    )

    assert report.accepted, report.checks
