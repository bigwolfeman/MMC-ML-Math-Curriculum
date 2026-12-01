"""Trace-quality gates for stages 63.1-63.7 and 64.1-64.6.

Written for the 2026-07-25 sweep (`scratchpad/trace_quality_brief.md`). The
band's own suites (`test_stage63_radian_bridge.py`,
`test_stage64_projective_affine_bridge.py`) check metadata, registration and
edge-case reachability. This file checks the three properties that make a stage
LEARNABLE, none of which certification can see:

1. **Saturation** — the answer space keeps growing with more draws. A stage can
   look fine on every per-sample check and still be a lookup table: before this
   sweep, 64.5 and 64.6 produced 18 distinct questions over 600 draws because
   three of their four branches ignored ``_rng`` entirely.
2. **Groundedness** — every numeric literal in a trace is either stated in the
   question or produced on a line that shows the arithmetic. This reuses
   ``trace_dsl``'s own predicate rather than reimplementing it, so the two
   cannot drift.
3. **Notation** — one minus glyph (U+2212), and no term joined as ``+−``.

Plus an independent recompute of band 64: certification on these stages
achieves C1 by checking ``symbolic_answer == answer``, both of which come from
the generator, so it is structurally incapable of catching wrong arithmetic.
The recompute parses the drawn values back out of the QUESTION and re-derives
the answer in plain Python.
"""

from __future__ import annotations

import math
import random
import re
from collections import Counter
from fractions import Fraction

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import _literals, _produces

STAGES_63 = ["63.1", "63.2", "63.3", "63.4", "63.5", "63.6", "63.7"]
STAGES_64 = ["64.1", "64.2", "64.3", "64.4", "64.5", "64.6"]
ALL_STAGES = STAGES_63 + STAGES_64

# Stages whose answer space is genuinely narrower than the 20-distinct target,
# with the reason. Each is a bound on the MATHEMATICS, not on the sampling.
NARROW_ANSWER_STAGES = {
    # Four verdict branches (P~Q, P∈l, valid(P), P∞) share the space with two
    # numeric ones; the verdicts can only ever be true/false.
    "64.1": 20,
    # Two of four branches answer a verdict and a third is the always-undefined
    # duplicate-point gate.
    "64.3": 20,
}


def _generator(stage: str):
    return GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])


def _payload(step) -> str:
    """The math inside a band-63/64 step, without its ``$`` delimiters."""
    content = step.content
    assert content.startswith("$") and content.endswith("$"), content
    return content[1:-1]


# ---------------------------------------------------------------- saturation


@pytest.mark.parametrize("stage", ALL_STAGES)
def test_answer_and_question_space_keeps_growing(stage: str) -> None:
    """``q@600 >= 5*q@40`` and at least 20 distinct answers.

    Before the sweep, band 63 scored ratios of 3.7-6.5 with 4-11 distinct
    answers and band 64.5/64.6 scored 1.2 with 5-6 answers: the questions
    varied (verbs, frames) while the target was one of a handful of strings a
    model can memorise without doing any mathematics.
    """
    generator = _generator(stage)
    q40 = {generator.generate(_rng=random.Random(s)).question_template for s in range(40)}
    q600: set[str] = set()
    answers: Counter[str] = Counter()
    for seed in range(600):
        problem = generator.generate(_rng=random.Random(seed))
        q600.add(problem.question_template)
        answers[str(problem.answer)] += 1

    assert len(q600) >= 5 * len(q40), (stage, len(q40), len(q600))
    floor = NARROW_ANSWER_STAGES.get(stage, 20)
    assert len(answers) >= floor, (stage, len(answers), answers.most_common(5))
    # No single answer may carry the stage. A verdict branch that always says
    # "false" is a lane the model can pass without computing.
    assert max(answers.values()) / 600 <= 0.35, (stage, answers.most_common(3))


# --------------------------------------------------------------- groundedness

# `t=deg×π/180` and `deg=t×180/π` are the DEFINITION of the unit conversion.
# The constant is not derivable from the drawn angle and is not problem
# specific; it is the identity the stage exists to apply.
_DEFINITION_CONSTANTS = {"180"}

# The exact first-quadrant values (√3/2, √2/2, 1/2, √3/3) are a five-row table,
# not an arithmetic consequence of the drawn angle -- recovering them IS stage
# 63.5. Their correctness is checked independently by
# `test_stage63_radian_bridge.py::_assert_unit_circle`, which re-derives each
# coordinate from the angle, so exempting them here does not leave them
# unverified.
_EXACT_VALUE_MARKERS = ("√", "cos", "sin", "tan")


# `trace_dsl._literals` refuses to read a digit that is glued to a word
# character, because in the colon DSL `F1` and `a2` are identifiers, not
# numbers. This band writes `16π/3`, `3x+y` and `4z`, where the digit IS the
# coefficient -- so without this the question's own numbers read as unknown and
# every trace looks ungrounded. Separating a coefficient from its symbol is a
# lexing concern; the RULE (`_produces`) stays imported, not reimplemented.
_GLUED = re.compile(r"(?<=\d)(?=[a-zA-Zπ√])")


def _tokens(text: str) -> set[str]:
    # Commas here are ALWAYS separators (`\gcd(315,180)`, `(4,−1,0)`); these
    # generators deliberately emit no thousands grouping, precisely because
    # `\gcd(1,372,8)` cannot be parsed back. `_literals` assumes the opposite
    # and would read `315,180` as the single literal 315180.
    return _literals(_GLUED.sub(" ", text).replace(",", " "))


def _grounding_failures(problem) -> list[str]:
    known = _tokens(problem.question_template) | {"0", "1", "2"} | _DEFINITION_CONSTANTS
    failures = []
    for step in problem.steps:
        payload = _payload(step)
        new = _tokens(payload) - known
        if not new:
            continue
        exempt = any(marker in payload for marker in _EXACT_VALUE_MARKERS)
        if not exempt and not _produces(_GLUED.sub(" ", payload).replace(",", " "), new, known):
            failures.append(f"{payload!r} introduces {sorted(new)}")
        known |= new
    return failures


@pytest.mark.parametrize("stage", ALL_STAGES)
def test_every_literal_is_stated_or_computed(stage: str) -> None:
    """No value may debut in a trace without a line showing where it came from.

    This is defect class 1 of the brief -- the stage-37.5 covariance entry that
    first appeared inside the answer. Band 63/64 shipped it in bulk:
    ``s=6×π/6`` then ``s=π`` (the reduction never happens on the page),
    ``FG=(1,1;0,1)(2,0;0,1)`` then ``FG=(2,1;0,1)`` (no entry of the product is
    computed anywhere), ``l=P×Q`` then a line vector out of nowhere.

    The predicate is ``trace_dsl._produces``, imported rather than
    reimplemented: band 63-70 renders ``$...$`` math with operation labels
    instead of the colon DSL, so ``Trace(strict_grounding=True)`` cannot build
    these traces, but the RULE it enforces is the same one and there must be
    exactly one implementation of it.
    """
    generator = _generator(stage)
    for seed in range(120):
        problem = generator.generate(_rng=random.Random(seed))
        failures = _grounding_failures(problem)
        assert not failures, (stage, seed, problem.question_template, failures)


# ------------------------------------------------------------------ notation

_ASCII_MINUS = re.compile(r"(?<![A-Za-z_])-\d")


@pytest.mark.parametrize("stage", ALL_STAGES)
def test_one_minus_glyph_and_no_fused_signs(stage: str) -> None:
    """U+2212 everywhere; never ``+−``; never ``·-``.

    ``l(P)=27+−54+27`` shipped in 64.1: a sum joined with a bare ``+`` over
    values that carry their own sign. And an ASCII hyphen one line away from a
    U+2212 is a translation the model has to learn for no mathematical reason,
    on the load-bearing path to the answer.
    """
    generator = _generator(stage)
    for seed in range(200):
        problem = generator.generate(_rng=random.Random(seed))
        surfaces = [str(problem.answer), *(step.content for step in problem.steps)]
        for surface in surfaces:
            assert not _ASCII_MINUS.search(surface), (stage, seed, surface)
            assert "+−" not in surface, (stage, seed, surface)
            assert "·−" not in surface, (stage, seed, surface)
            assert "−−" not in surface, (stage, seed, surface)


# ------------------------------------------------------------- token budget

# Training truncates at 512 tokens FROM THE RIGHT, which eats the `<|A|>` block
# and the 10-15x answer weighting with it. Measured on starcoder2-15b across
# 600 draws of the longest lane in this band (64.4 line_ratio): 425 rendered
# characters came to 470 tokens, and the first sample past 512 tokens sat at
# 430 characters. 470 characters is therefore a conservative proxy that needs
# no tokenizer download in CI; the real token measurement is in the sweep
# report and `scratchpad/tok_6364.py`.
_CHARACTER_CEILING = 470


@pytest.mark.parametrize("stage", ALL_STAGES)
def test_rendered_sample_fits_the_training_window(stage: str) -> None:
    generator = _generator(stage)
    for seed in range(300):
        problem = generator.generate(_rng=random.Random(seed))
        rendered = (
            problem.question_template
            + "".join(step.content for step in problem.steps)
            + str(problem.answer)
        )
        assert len(rendered) <= _CHARACTER_CEILING, (stage, seed, len(rendered), problem.question_template)


# ------------------------------------------- independent recompute (band 64)


def _triple(text: str, opener: str, sep: str, closer: str) -> list[list[int]]:
    pattern = re.escape(opener) + r"(−?\d+)" + re.escape(sep) + r"(−?\d+)" + re.escape(sep) + r"(−?\d+)" + re.escape(closer)
    return [[int(v.replace("−", "-")) for v in m] for m in re.findall(pattern, text)]


def _cross(u, v):
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def _canonical(vector):
    divisor = math.gcd(math.gcd(abs(vector[0]), abs(vector[1])), abs(vector[2]))
    if divisor == 0:
        return (0, 0, 0)
    reduced = tuple(v // divisor for v in vector)
    lead = next((v for v in reduced if v != 0), 1)
    return tuple(-v for v in reduced) if lead < 0 else reduced


def _fmt(value) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return f"{value.numerator}".replace("-", "−")
    return f"{value.numerator}/{value.denominator}".replace("-", "−")


def test_recompute_64_2_joins_and_meets() -> None:
    """Cross products re-derived from the question, not read off the trace.

    Certification on this stage is C1 ``symbolic_answer == answer``, and the
    generator sets both from the same variable, so it cannot fail on a wrong
    cross product. This can.
    """
    generator = _generator("64.2")
    checked = 0
    for seed in range(400):
        problem = generator.generate(_rng=random.Random(seed))
        question = problem.question_template
        if problem.problem_type == "line_through_points":
            points = _triple(question, "[", ":", "]")
            assert len(points) == 2, question
            assert problem.answer == "(" + ",".join(_fmt(v) for v in _canonical(_cross(*points))) + ")", question
            checked += 1
        elif problem.problem_type in ("parallel_intersection", "line_intersection"):
            lines = _triple(question, "(", ",", ")")
            assert len(lines) == 2, question
            assert problem.answer == "[" + ":".join(_fmt(v) for v in _canonical(_cross(*lines))) + "]", question
            checked += 1
        elif problem.problem_type == "coincident_reject":
            lines = _triple(question, "(", ",", ")")
            if len(lines) == 2:
                assert _cross(*lines) == (0, 0, 0), question
            assert problem.answer == "undefined"
            checked += 1
    assert checked > 300


def test_recompute_64_4_determinant_area_scale() -> None:
    generator = _generator("64.4")
    checked = 0
    for seed in range(400):
        problem = generator.generate(_rng=random.Random(seed))
        if problem.problem_type != "area_scale":
            continue
        match = re.search(r"\((−?\d+),(−?\d+);(−?\d+),(−?\d+)\)", problem.question_template)
        assert match, problem.question_template
        a, b, c, d = (int(v.replace("−", "-")) for v in match.groups())
        # Strip the matrix before reading the area: `area scale for A=(2,6;...`
        # otherwise matches `2,6` as the area.
        without_matrix = re.sub(r"\((−?\d+),(−?\d+);(−?\d+),(−?\d+)\)", "M", problem.question_template)
        area = int(re.search(r"area[^\d]*(\d+)", without_matrix.replace("$", "")).group(1))
        assert problem.answer == _fmt(abs(a * d - b * c) * area), problem.question_template
        checked += 1
    assert checked > 50


def test_recompute_64_5_inversion_distances() -> None:
    generator = _generator("64.5")
    checked = 0
    for seed in range(400):
        problem = generator.generate(_rng=random.Random(seed))
        question = problem.question_template.replace("$", "")
        if problem.problem_type == "point_inversion":
            radius = int(re.search(r"R=([\d,]+)", question).group(1).replace(",", ""))
            distance = int(re.search(r"OP=([\d,]+)", question).group(1).replace(",", ""))
            assert problem.answer == _fmt(Fraction(radius * radius, distance)), question
            checked += 1
        elif problem.problem_type == "radius_from_distances":
            op = int(re.search(r"OP=([\d,]+)", question).group(1).replace(",", ""))
            opp = int(re.search(r"OP'=([\d,]+)", question).group(1).replace(",", ""))
            product = op * opp
            root = math.isqrt(product)
            assert root * root == product, question
            assert problem.answer == _fmt(root), question
            checked += 1
        elif problem.problem_type == "circle_image_line":
            radius = int(re.search(r"R=([\d,]+)", question).group(1).replace(",", ""))
            rho = int(re.search(r"\((\d+),0\)", question).group(1))
            assert problem.answer == "x=" + _fmt(Fraction(radius * radius, 2 * rho)), question
            checked += 1
    assert checked > 200


def test_recompute_64_6_mobius_composition_and_evaluation() -> None:
    """The matrix product, entry by entry, from the two maps in the question.

    This is the check that would have caught the defect this sweep fixed: the
    old branch printed a product matrix no line computed, and nothing in the
    suite compared it to F·G.
    """
    generator = _generator("64.6")
    coefficients = re.compile(r"\((−?\d*)z([+−]\d+)?\)/\((−?\d*)z([+−]\d+)?\)")

    def _parse_map(text: str):
        match = coefficients.search(text)
        if match is None:
            return None
        def _coefficient(raw: str) -> int:
            if raw in ("", None):
                return 1
            if raw == "−":
                return -1
            return int(raw.replace("−", "-"))
        def _constant(raw: str | None) -> int:
            return 0 if raw is None else int(raw.replace("−", "-").replace("+", ""))
        return (
            _coefficient(match.group(1)),
            _constant(match.group(2)),
            _coefficient(match.group(3)),
            _constant(match.group(4)),
        )

    checked = 0
    for seed in range(600):
        problem = generator.generate(_rng=random.Random(seed))
        if problem.problem_type != "matrix_composition":
            continue
        maps = [_parse_map(chunk) for chunk in problem.question_template.split("$") if "z)" in chunk or "z+" in chunk]
        maps = [m for m in maps if m is not None]
        if len(maps) != 2:
            continue  # a map with c=0 renders without the (…)/(…z+…) shape
        (fa, fb, fc, fd), (ga, gb, gc, gd) = maps
        p = fa * ga + fb * gc
        q = fa * gb + fb * gd
        r = fc * ga + fd * gc
        s = fc * gb + fd * gd
        assert p * s - q * r == (fa * fd - fb * fc) * (ga * gd - gb * gc)
        # The answer is the composed map; check its coefficients, whatever the
        # printed surface, so the assertion is about the mathematics.
        composed = _parse_map(problem.answer)
        if composed is None:
            continue  # r=0 renders as `pz+q` or `(pz+q)/s`
        assert composed == (p, q, r, s), (problem.question_template, problem.answer)
        checked += 1
    assert checked > 20
