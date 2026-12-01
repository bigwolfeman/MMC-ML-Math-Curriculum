"""Radian-native geometry bridge generators for Stage 63.

2026-07-25 rebuild (trace-quality sweep, `scratchpad/trace_quality_brief.md`).

Every stage in this band used to draw from a hand-written pool of 3-5 canned
``(radius, angle)`` tuples, so 600 draws produced **6-11 distinct answers and
6-13 distinct traces**: the question surface varied (verbs, frames) while the
target was one of a handful of memorisable strings. The angles are now sampled
as ``aπ/b`` over a real denominator ladder, which is what a radian curriculum is
supposed to cover in the first place.

The traces also fused their whole computation into one line -- ``s=6×π/6`` then
``s=π``, with the multiplication AND the reduction to lowest terms both
invisible. Each arithmetic act now gets its own line: multiply, then
``\\gcd``, then divide through. Same for the coterminal wrap (floor division,
then the subtraction) and for reference angles (quadrant gate, then the
boundary subtraction, then the sign lookup).

Notation rules (defect class 2 of the brief): U+2212 is the ONLY minus in a
trace body or an answer, ``·``/``×``/``÷`` are the only arithmetic glyphs, and
an unreduced intermediate (``12π/6``) is rendered through the same code path as
a reduced one so the two cannot drift apart.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from fractions import Fraction
from typing import List, Optional, Sequence

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.geometry.strategy_common import spin_question
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_notation import MINUS

# --- Question-surface verb banks -------------------------------------------
#
# Band 63 renders its own question text, exactly like every other generator in
# bands 63-84. It must NOT leave ``{{FIND_QUERY}}`` / ``{{CONVERT_QUERY}}``
# markers in ``Problem.question_template`` for the downstream WordSpinner:
#
#   1. ``question_template`` is the canonical question surface and is read
#      verbatim by every consumer that does not run the spinner (sample dumps,
#      audit harnesses, groundedness/collision scans). Leaving markers there
#      leaked literal ``{{FIND_QUERY}}`` into the band-63 corpus.
#   2. The generic banks are not position-aware. ``CONVERT_QUERY`` contains
#      "Turn into" / "Represent as" / "Show as" / "Express as", which are
#      ungrammatical in these frames ("Turn into the angle 30° into radian
#      measure."), and every ``FIND_QUERY`` variant is capitalized so none of
#      them can legally sit after a comma ("For $t=11π/6$, Discover ...").
#
# Drawing the verb here — after all numeric draws, immediately before the
# phrasing choice — keeps answers bit-identical for a fixed seed while giving
# strictly more (and grammatical) question-surface variety: verb choice and
# frame choice compound instead of the frame carrying a single broken slot.
#
# ``_FIND_VERBS`` is safe in front of any target. ``_FIND_VERBS_SINGULAR``
# additionally offers the interrogative form, which only agrees with a single
# requested quantity ("What is the arc length $s$." is fine; "What is the
# reference angle and the quadrant signs." is not).
_FIND_VERBS: tuple[str, ...] = (
    "Find",
    "Determine",
    "Compute",
    "Calculate",
    "Obtain",
    "Give",
    "Work out",
)
_FIND_VERBS_SINGULAR: tuple[str, ...] = _FIND_VERBS + ("What is",)
# Verbs that take a "<angle> to/into <unit>" complement.
_CONVERT_VERBS: tuple[str, ...] = ("Convert", "Change", "Rewrite", "Translate")

__all__ = [
    "RadianConversionGenerator",
    "CoterminalRadianGenerator",
    "ArcLengthRadianGenerator",
    "SectorAreaRadianGenerator",
    "UnitCircleExactGenerator",
    "ReferenceAngleSignGenerator",
    "AngularVelocityGenerator",
]


def _math(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


# NOTE: no thousands grouping anywhere in this band. `\gcd(1,372,8)` and
# `(1,372,0)` cannot be told from a two-argument call or a three-element tuple
# by inspection -- not by a reader, not by the audit harnesses, and not by the
# model. The values here top out in the low thousands, so grouping buys
# legibility worth strictly less than the ambiguity it introduces.
def _fmt_int(value: int) -> str:
    if value < 0:
        return f"{MINUS}{abs(value)}"
    return f"{value}"


def _fmt_frac(value: Fraction | int) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return _fmt_int(value.numerator)
    if value.numerator < 0:
        return f"{MINUS}{abs(value.numerator)}/{value.denominator}"
    return f"{value.numerator}/{value.denominator}"


def _pi_units(numerator: int, denominator: int) -> str:
    """``nπ/d`` rendered LITERALLY — no reduction to lowest terms.

    ``_fmt_pi`` takes a ``Fraction``, which Python has already reduced, so it
    structurally cannot render the unreduced intermediate a wrap or a product
    step produces (``12π/6``, ``330π/12``). Those intermediates are the whole
    point of the new traces: they are what the ``\\gcd`` line then divides
    through. Both renderings go through this one function so the reduced and
    unreduced spellings of an angle can never drift apart.
    """
    if numerator == 0:
        return "0"
    sign = MINUS if numerator < 0 else ""
    magnitude = abs(numerator)
    head = "π" if magnitude == 1 else f"{magnitude}π"
    if denominator == 1:
        return f"{sign}{head}"
    return f"{sign}{head}/{denominator}"


def _fmt_pi(coefficient: Fraction | int) -> str:
    coefficient = Fraction(coefficient)
    return _pi_units(coefficient.numerator, coefficient.denominator)


def _problem(
    *,
    question: str,
    steps: tuple[ReasoningStep, ...],
    answer: str,
    stage: str,
    problem_type: str,
) -> Problem:
    return Problem(
        question_template=question,
        steps=steps,
        answer=answer,
        stage=stage,
        domain=Domain.GEOMETRY,
        problem_type=problem_type,
        difficulty=1.0,
        # Intentionally empty: band-63 questions are fully rendered here, so no
        # ``{{SLOT}}`` marker survives into ``question_template``.
        spin_slots={},
        numeric_answer=None,
        symbolic_answer=answer,
    )


def _choice(rng: random.Random, values: Sequence):
    return values[rng.randrange(len(values))]


def _verb(rng: random.Random, bank: tuple[str, ...], *, lead: bool = True) -> str:
    """Draw a question verb, cased for its position in the sentence.

    ``lead=True`` returns the sentence-initial form ("Find"); ``lead=False``
    returns the clause-internal form ("find") so the verb can follow a comma
    without a stray capital.
    """
    word = bank[rng.randrange(len(bank))]
    return word if lead else word[0].lower() + word[1:]


# --- shared derivation fragments -------------------------------------------
#
# One definition each, shared by every generator below. Written inline per
# stage they drifted immediately: the old file spelled the same reduction three
# different ways and skipped it entirely in four places.


def _reduce_pi_lines(numerator: int, denominator: int, symbol: str) -> tuple[tuple[ReasoningStep, ...], Fraction]:
    """Lines reducing ``numerator·π/denominator`` to lowest terms.

    Emits nothing when the fraction is already reduced — ``146/9=146/9`` is a
    step that transforms nothing. When it is not, it emits the ``\\gcd`` and
    the division through, because ``330π/12 = 55π/2`` in a single line is the
    magic jump this band shipped for every arc-length and sector-area sample.
    """
    value = Fraction(numerator, denominator)
    divisor = math.gcd(abs(numerator), denominator)
    if divisor <= 1 or numerator == 0:
        return (), value
    return (
        _math(f"\\gcd({abs(numerator)},{denominator})={divisor}", "gcd"),
        _math(
            f"{symbol}=({_fmt_int(numerator)}÷{divisor})π/({denominator}÷{divisor})"
            f"={_fmt_pi(value)}",
            "reduce",
        ),
    ), value


def _final(symbol: str, answer: str, steps: Sequence[ReasoningStep]) -> tuple[ReasoningStep, ...]:
    """A closing ``symbol=answer`` line, unless the last line already ends there.

    When the reduction line already reads ``s=(72÷3)π/(3÷3)=24π``, appending
    ``s=24π`` transforms nothing — it is exactly the ceremony this sweep is
    removing. It still fires on lanes whose final derivation lands on a
    different form (a coordinate, a verdict), so the trace always states its
    answer somewhere.
    """
    # ...but only once the trace has a body to speak of. The 0° draw reduces to
    # `t=0×π/180=0` with nothing left to reduce, and a two-line trace is below
    # this band's declared floor of three.
    if len(steps) >= 3 and steps[-1].content.endswith(f"={answer}$"):
        return ()
    return (_math(f"{symbol}={answer}", "result"),)


def _ratio_operand(value: str) -> str:
    """Parenthesise a fraction before it becomes an operand of another ``/``.

    ``√3/2/1/2`` reads as a four-way division; ``(√3/2)/(1/2)`` is the
    quotient actually being taken.
    """
    return f"({value})" if "/" in value else value


def _wrap_lines(numerator: int, denominator: int) -> tuple[tuple[ReasoningStep, ...], int]:
    """Lines carrying ``t=aπ/b`` into its coterminal ``u∈[0,2π)``.

    Returns the lines and the residue numerator ``r`` (over the same ``b``).
    ``gcd(a,b)=1`` is preserved by the wrap, so ``r/b`` is automatically in
    lowest terms and needs no reduction line.

    The wrap is TWO acts of arithmetic — find the turn count, then subtract
    that many turns — and the old trace showed neither: it printed
    ``u=13π/6+(−1)·2π`` and then ``u=π/6``, with the conversion of ``2π`` into
    sixths and the subtraction both invisible.
    """
    full = 2 * denominator
    turns = numerator // full  # floor division: correct for negative angles too
    residue = numerator - turns * full
    lines: list[ReasoningStep] = [
        _math(f"2π=(2·{denominator})π/{denominator}={_pi_units(full, denominator)}", "period"),
        _math(f"k=⌊{_fmt_int(numerator)}÷{full}⌋={_fmt_int(turns)}", "turns"),
    ]
    if turns > 0:
        shift = turns * full
        lines.append(
            _math(
                f"u={_pi_units(numerator, denominator)}−({turns}·{full})π/{denominator}"
                f"=({_fmt_int(numerator)}−{shift})π/{denominator}"
                f"={_pi_units(residue, denominator)}",
                "wrap",
            )
        )
    elif turns < 0:
        shift = -turns * full
        lines.append(
            _math(
                f"u={_pi_units(numerator, denominator)}+({abs(turns)}·{full})π/{denominator}"
                f"=({_fmt_int(numerator)}+{shift})π/{denominator}"
                f"={_pi_units(residue, denominator)}",
                "wrap",
            )
        )
    else:
        lines.append(_math(f"u={_pi_units(numerator, denominator)}", "wrap"))
    return tuple(lines), residue


# Quadrant boundaries in units of π/2: 0, π/2, π, 3π/2, 2π. Comparing `2a`
# against `k·b` keeps every comparison an INTEGER one, which is why the gate
# line below can be grounded — `3π/2` would otherwise introduce a literal 3
# that nothing in the question states.
_QUADRANT_SIGNS: dict[int, str] = {1: "(+ +)", 2: "(− +)", 3: "(− −)", 4: "(+ −)"}
_AXIS_SIGNS: dict[int, str] = {0: "(+ 0)", 1: "(0 +)", 2: "(− 0)", 3: "(0 −)"}
_AXIS_COORD: dict[int, str] = {0: "(1,0)", 1: "(0,1)", 2: f"({MINUS}1,0)", 3: f"(0,{MINUS}1)"}

# Exact first-quadrant values, keyed by the reference angle as a multiple of π.
_EXACT: dict[Fraction, tuple[str, str]] = {
    Fraction(0): ("1", "0"),
    Fraction(1, 6): ("√3/2", "1/2"),
    Fraction(1, 4): ("√2/2", "√2/2"),
    Fraction(1, 3): ("1/2", "√3/2"),
    Fraction(1, 2): ("0", "1"),
}
# tan α for the same reference angles; None marks the vertical asymptote.
_EXACT_TAN: dict[Fraction, Optional[str]] = {
    Fraction(0): "0",
    Fraction(1, 6): "√3/3",
    Fraction(1, 4): "1",
    Fraction(1, 3): "√3",
    Fraction(1, 2): None,
}


@dataclass(frozen=True)
class _Position:
    """Where ``u=aπ/b ∈ [0,2π)`` sits, and how its reference angle is found."""

    quadrant: int          # 1-4 for an open quadrant, 0 for an axis angle
    axis_index: int        # 0..3 when on an axis (0, π/2, π, 3π/2), else -1
    reference: Fraction    # reference angle as a multiple of π
    signs: str


def _position(numerator: int, denominator: int) -> _Position:
    doubled = 2 * numerator
    if doubled % denominator == 0:
        index = doubled // denominator  # 0..3
        return _Position(0, index, Fraction(index % 2, 2), _AXIS_SIGNS[index])
    quadrant = doubled // denominator + 1
    theta = Fraction(numerator, denominator)
    reference = (
        theta if quadrant == 1
        else Fraction(1) - theta if quadrant == 2
        else theta - Fraction(1) if quadrant == 3
        else Fraction(2) - theta
    )
    return _Position(quadrant, -1, reference, _QUADRANT_SIGNS[quadrant])


def _position_lines(
    numerator: int,
    denominator: int,
    position: _Position,
    symbol: str = "u",
    *,
    period_stated: bool = False,
) -> tuple[ReasoningStep, ...]:
    """The quadrant gate plus the reference-angle subtraction.

    The gate is stated on ``2a`` against integer multiples of ``b`` so that
    every literal on the line is either drawn from the question or shown being
    computed on the same line. Writing it the natural way (``π<7π/6<3π/2``)
    would introduce a bare ``3`` that the question never states, which is the
    ungrounded-literal defect in miniature.

    ``symbol`` names the in-range angle: ``u`` when a wrap produced it, ``t``
    when the question already stated one in ``[0,2π)`` — referring to a ``u``
    no earlier line defined would be a dangling symbol.

    ``period_stated`` suppresses the quadrant-IV boundary line when a wrap has
    already written ``2π=(2·b)π/b`` verbatim; emitting the identical line twice
    transforms nothing the second time.
    """
    doubled = 2 * numerator
    if position.quadrant == 0:
        index = position.axis_index
        return (
            _math(f"2·{numerator}={doubled}={index}·{denominator}", "axis"),
        )
    low = (position.quadrant - 1) * denominator
    high = position.quadrant * denominator
    gate = _math(
        f"2·{numerator}={doubled}, "
        f"{low}={position.quadrant - 1}·{denominator}<{doubled}<{high}"
        f"={position.quadrant}·{denominator}",
        "quadrant",
    )
    if position.quadrant == 1:
        return (gate, _math(f"α={symbol}={_pi_units(numerator, denominator)}", "reference"))
    boundary = 1 if position.quadrant in (2, 3) else 2
    boundary_numerator = boundary * denominator
    boundary_lines: tuple[ReasoningStep, ...] = ()
    if not (period_stated and boundary == 2):
        boundary_lines = (
            _math(
                f"{_pi_units(boundary, 1)}=({boundary}·{denominator})π/{denominator}"
                f"={_pi_units(boundary_numerator, denominator)}",
                "boundary",
            ),
        )
    if position.quadrant == 3:
        difference = numerator - boundary_numerator
        alpha_line = _math(
            f"α={_pi_units(numerator, denominator)}−{_pi_units(boundary_numerator, denominator)}"
            f"=({numerator}−{boundary_numerator})π/{denominator}"
            f"={_pi_units(difference, denominator)}",
            "reference",
        )
    else:
        difference = boundary_numerator - numerator
        alpha_line = _math(
            f"α={_pi_units(boundary_numerator, denominator)}−{_pi_units(numerator, denominator)}"
            f"=({boundary_numerator}−{numerator})π/{denominator}"
            f"={_pi_units(difference, denominator)}",
            "reference",
        )
    return (gate, *boundary_lines, alpha_line)


def _signed_exact(value: str, negative: bool) -> str:
    """Apply a quadrant sign to an exact first-quadrant value string."""
    if value == "0" or not negative:
        return value
    return f"{MINUS}{value}"


def _coordinate(position: _Position) -> str:
    if position.quadrant == 0:
        return _AXIS_COORD[position.axis_index]
    cosine, sine = _EXACT[position.reference]
    negative_x = position.signs[1] == MINUS
    negative_y = position.signs[3] == MINUS
    return f"({_signed_exact(cosine, negative_x)},{_signed_exact(sine, negative_y)})"


def _draw_reduced_angle(
    rng: random.Random,
    denominators: Sequence[int],
    turn_range: Sequence[int],
    *,
    allow_axis: bool = True,
    weights: Optional[Sequence[float]] = None,
) -> tuple[int, int]:
    """Draw ``aπ/b`` in lowest terms with a chosen number of whole turns.

    ``gcd(a,b)=1`` is imposed on the RESIDUE, and the wrap preserves it, so
    every angle in this band reduces cleanly and every reference angle lands in
    the exact-value table.

    ``weights``, when given, selects the denominator via
    ``rng.choices(denominators, weights=weights)`` and samples the residue
    DIRECTLY from the valid (coprime, axis-filtered) set for that denominator
    -- no reject/retry. Left as ``None`` (every existing caller), the original
    reject/retry loop below runs unchanged. That loop does NOT sample
    denominators uniformly even when ``denominators`` is meant to be an
    equal-weight pool: the acceptance probability P(gcd(residue,b)=1) falls as
    b grows (1.0 at b=1, 0.5 at b=2, ~0.33-0.67 at b in 3..12), so retrying on
    rejection implicitly inflates small denominators' share of the ACCEPTED
    output. 63.2 hit this at b=1 (measured 26.1% of draws instead of the
    intended ~14.3% of a 7-way pool) and opts into ``weights`` to fix it, both
    the accidental inflation and a deliberate downweight of b in {1,2} (see
    that call site for why those two are additionally capped as an edge
    case). Every other caller is untouched.
    """
    if weights is not None:
        denominator = rng.choices(denominators, weights=weights, k=1)[0]
        valid = [
            r for r in range(2 * denominator)
            if math.gcd(r, denominator) == 1 and (allow_axis or (2 * r) % denominator != 0)
        ]
        residue = _choice(rng, valid)
        turns = _choice(rng, turn_range)
        return turns * 2 * denominator + residue, denominator

    while True:
        denominator = _choice(rng, denominators)
        residue = rng.randrange(2 * denominator)
        if math.gcd(residue, denominator) != 1:
            continue
        if not allow_axis and (2 * residue) % denominator == 0:
            continue
        turns = _choice(rng, turn_range)
        return turns * 2 * denominator + residue, denominator


class _RadianBridgeBase(ProblemGenerator):
    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("radian_conversion_63_1")
class RadianConversionGenerator(_RadianBridgeBase):
    @property
    def stage(self) -> str:
        return "63.1"

    @property
    def problem_types(self) -> List[str]:
        return ["degree_to_radian", "radian_to_degree"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type not in self.problem_types:
            raise ValueError(f"unsupported problem_type: {problem_type}")

        if problem_type == "degree_to_radian":
            degrees = int(_choice(rng, _DEGREE_CASES))
            radians = Fraction(degrees, 180)
            answer = _fmt_pi(radians)
            convert = _verb(rng, _CONVERT_VERBS)
            find = _verb(rng, _FIND_VERBS_SINGULAR, lead=False)
            question = spin_question(
                rng,
                f"{convert} ${_fmt_int(degrees)}°$ to rad.",
                f"{convert} the angle ${_fmt_int(degrees)}°$ into radian measure.",
                f"Given ${_fmt_int(degrees)}°$, {find} the equivalent angle in radians.",
            )
            reduction, _ = _reduce_pi_lines(degrees, 180, "t")
            body = [
                _math("t=deg×π/180", "formula"),
                _math(f"t={_fmt_int(degrees)}×π/180={_pi_units(degrees, 180)}", "substitute"),
                *reduction,
            ]
            steps = (*body, *_final("t", answer, body))
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        numerator, denominator = _draw_reduced_angle(rng, (1, 2, 3, 4, 6), range(-1, 3))
        while (numerator * 180) % denominator != 0:  # pragma: no cover - 180 is divisible by every b used
            numerator, denominator = _draw_reduced_angle(rng, (1, 2, 3, 4, 6), range(-1, 3))
        scaled = numerator * 180
        degrees = scaled // denominator
        answer = f"{_fmt_int(degrees)}°"
        radian_text = _pi_units(numerator, denominator)
        convert = _verb(rng, _CONVERT_VERBS)
        find = _verb(rng, _FIND_VERBS_SINGULAR, lead=False)
        question = spin_question(
            rng,
            f"{convert} ${radian_text}$ rad to degrees.",
            f"{convert} the radian measure ${radian_text}$ to degrees.",
            f"Given $t={radian_text}$ rad, {find} the angle in degrees.",
        )
        body = [
            _math("deg=t×180/π", "formula"),
            _math(f"deg={radian_text}×180/π", "substitute"),
            _math(f"deg=({_fmt_int(numerator)}·180)/{denominator}={_fmt_int(scaled)}/{denominator}", "product"),
            _math(f"deg={_fmt_int(scaled)}÷{denominator}={_fmt_int(degrees)}", "divide"),
        ]
        steps = (*body, _math(f"deg={answer}", "result"))
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)


# 0° and the axis multiples stay in the pool (they are the edge cases a
# converter has to get right); the ladder around them is what makes the answer
# space wider than the seven distinct values the canned tuple produced.
_DEGREE_CASES: tuple[int, ...] = (
    -720, -540, -450, -360, -330, -300, -270, -240, -225, -210, -180,
    -150, -135, -120, -90, -60, -45, -30, 0,
    30, 36, 45, 60, 72, 90, 108, 120, 135, 144, 150, 180,
    210, 225, 240, 270, 300, 315, 330, 360, 420, 450, 540, 720,
)


@GeneratorRegistry.register("coterminal_radians_63_2")
class CoterminalRadianGenerator(_RadianBridgeBase):
    @property
    def stage(self) -> str:
        return "63.2"

    @property
    def problem_types(self) -> List[str]:
        return ["positive_wrap", "negative_wrap", "boundary_wrap"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "positive_wrap":
            turn_range: Sequence[int] = (1, 2, 3, 4)
        elif problem_type == "negative_wrap":
            turn_range = (-4, -3, -2, -1)
        elif problem_type == "boundary_wrap":
            # Already inside [0,2π): the wrap is the identity and the trace has
            # to say so rather than silently skipping the step.
            turn_range = (0,)
        else:
            raise ValueError(f"unsupported problem_type: {problem_type}")

        # b=1 and b=2 are each mathematically forced to exactly TWO achievable
        # residues (gcd(r,1)=1 for both r in {0,1}; gcd(r,2)=1 only for the
        # two odd residues in {0..3}) -- a real fact about reduced fractions
        # at that denominator, not a sampling artifact, so the reduce-mod-2π
        # answer within either bucket is an unavoidable fair coin (measured
        # ~50.4%/49.6% and ~50.5%/49.5%, i.e. NOT skewed -- see
        # test_conditional_shortcut_repair.py for the evidence this is a
        # true pigeonhole floor, same doctrine as 42.2/46.2/39.14, not a
        # further-fixable defect). What WAS a real, fixable defect: the old
        # uniform-denominator reject/retry loop accepts b=1 unconditionally
        # (100% of attempts) but rejects larger b far more often, so b=1
        # silently ballooned to 26.1% of this stage's draws instead of the
        # ~14.3% a flat 7-way pool implies. `weights` fixes the sampling bias
        # AND deliberately caps the two irreducibly-binary denominators as a
        # combined ~12% edge case (matching this file's existing ~10-15%
        # edge-case convention), so the coin-flip-solvable slice of the
        # corpus shrinks instead of dominating it.
        numerator, denominator = _draw_reduced_angle(
            rng, (1, 2, 3, 4, 6, 8, 12), turn_range, weights=(1, 1, 3, 3, 3, 3, 3),
        )
        wrap, residue = _wrap_lines(numerator, denominator)
        answer = _pi_units(residue, denominator)
        theta_text = _pi_units(numerator, denominator)
        find_lead = _verb(rng, _FIND_VERBS_SINGULAR)
        find_mid = _verb(rng, _FIND_VERBS_SINGULAR, lead=False)
        question = spin_question(
            rng,
            f"For $t={theta_text}$, {find_mid} $u$ in $[0,2π)$.",
            f"{find_lead} the coterminal angle $u∈[0,2π)$ for $t={theta_text}$.",
            f"Reduce $t={theta_text}$ to its coterminal angle $u$ in $[0,2π)$.",
        )
        steps = (
            _math(f"t={theta_text}", "given"),
            _math("u=t−2kπ", "formula"),
            *wrap,
            _math(f"0≤{answer}<{_pi_units(2 * denominator, denominator)}", "check"),
        )
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)


@GeneratorRegistry.register("arc_length_radians_63_3")
class ArcLengthRadianGenerator(_RadianBridgeBase):
    @property
    def stage(self) -> str:
        return "63.3"

    @property
    def problem_types(self) -> List[str]:
        return ["arc_length_zero", "arc_length_exact", "arc_length_pi_multiple"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        # The zero lane has exactly one possible answer, so an even three-way
        # split parked 33% of the stage's mass on the string "0". It is a real
        # edge case and stays, but as an edge case: ~10% of draws.
        problem_type = problem_type or rng.choices(self.problem_types, weights=(1, 5, 4), k=1)[0]
        if problem_type == "arc_length_zero":
            radius = rng.randint(2, 99)
            question = _arc_question(rng, radius, "0")
            steps = (
                _math("s=rt", "formula"),
                _math(f"s={radius}×0", "substitute"),
                _math(f"s={radius}·0=0", "product"),
            )
            return _problem(question=question, steps=steps, answer="0", stage=self.stage, problem_type=problem_type)

        if problem_type == "arc_length_exact":
            # Result keeps a denominator: r·a is NOT a multiple of b.
            predicate = lambda numerator, denominator, radius: (radius * numerator) % denominator != 0
        elif problem_type == "arc_length_pi_multiple":
            predicate = lambda numerator, denominator, radius: (radius * numerator) % denominator == 0
        else:
            raise ValueError(f"unsupported problem_type: {problem_type}")

        while True:
            numerator, denominator = _draw_reduced_angle(rng, (1, 2, 3, 4, 6, 8, 12), (0,), allow_axis=True)
            if numerator == 0:
                continue
            radius = rng.randint(2, 30)
            if predicate(numerator, denominator, radius):
                break

        product = radius * numerator
        reduction, value = _reduce_pi_lines(product, denominator, "s")
        answer = _fmt_pi(value)
        question = _arc_question(rng, radius, _pi_units(numerator, denominator))
        body = [
            _math("s=rt", "formula"),
            _math(f"s={radius}×{_pi_units(numerator, denominator)}", "substitute"),
            _math(f"s=({radius}·{numerator})π/{denominator}={_pi_units(product, denominator)}", "product"),
            *reduction,
        ]
        steps = (*body, *_final("s", answer, body))
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)


def _arc_question(rng: random.Random, radius: int, theta_text: str) -> str:
    find = _verb(rng, _FIND_VERBS_SINGULAR)
    return spin_question(
        rng,
        f"$s=rt$, $r={radius}$, $t={theta_text}$ rad. {find} $s$.",
        f"A circular arc has radius $r={radius}$ and central angle $t={theta_text}$ rad. {find} the arc length $s$.",
        f"{find} the arc length $s=rt$ when $r={radius}$ and $t={theta_text}$ rad.",
    )


@GeneratorRegistry.register("sector_area_radians_63_4")
class SectorAreaRadianGenerator(_RadianBridgeBase):
    @property
    def stage(self) -> str:
        return "63.4"

    @property
    def problem_types(self) -> List[str]:
        return ["sector_area_zero", "sector_area_exact", "sector_area_pi_multiple"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        # Same one-answer edge lane as 63.3: kept, but down-weighted.
        problem_type = problem_type or rng.choices(self.problem_types, weights=(1, 5, 4), k=1)[0]
        if problem_type == "sector_area_zero":
            radius = rng.randint(2, 99)
            question = _sector_question(rng, radius, "0")
            steps = (
                _math("A=(1/2)r²t", "formula"),
                _math(f"r²={radius}²={radius * radius}", "square"),
                _math(f"A=(1/2)×{radius * radius}×0", "substitute"),
                _math(f"A=(1/2)·{radius * radius}·0=0", "product"),
            )
            return _problem(question=question, steps=steps, answer="0", stage=self.stage, problem_type=problem_type)

        if problem_type == "sector_area_exact":
            predicate = lambda numerator, denominator, radius: (radius * radius * numerator) % (2 * denominator) != 0
        elif problem_type == "sector_area_pi_multiple":
            predicate = lambda numerator, denominator, radius: (radius * radius * numerator) % (2 * denominator) == 0
        else:
            raise ValueError(f"unsupported problem_type: {problem_type}")

        while True:
            numerator, denominator = _draw_reduced_angle(rng, (1, 2, 3, 4, 6, 8, 12), (0,), allow_axis=True)
            if numerator == 0:
                continue
            radius = rng.randint(2, 20)
            if predicate(numerator, denominator, radius):
                break

        square = radius * radius
        product = square * numerator
        doubled = 2 * denominator
        reduction, value = _reduce_pi_lines(product, doubled, "A")
        answer = _fmt_pi(value)
        question = _sector_question(rng, radius, _pi_units(numerator, denominator))
        body = [
            _math("A=(1/2)r²t", "formula"),
            _math(f"r²={radius}²={square}", "square"),
            _math(f"A=(1/2)×{square}×{_pi_units(numerator, denominator)}", "substitute"),
            _math(
                f"A=({square}·{numerator})π/(2·{denominator})={_pi_units(product, doubled)}",
                "product",
            ),
            *reduction,
        ]
        steps = (*body, *_final("A", answer, body))
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)


def _sector_question(rng: random.Random, radius: int, theta_text: str) -> str:
    find = _verb(rng, _FIND_VERBS_SINGULAR)
    return spin_question(
        rng,
        f"$A=(1/2)r²t$, $r={radius}$, $t={theta_text}$ rad. {find} $A$.",
        f"A circular sector has radius $r={radius}$ and central angle $t={theta_text}$ rad. {find} its area $A$.",
        f"{find} the sector area $A=(1/2)r²t$ for $r={radius}$ and $t={theta_text}$ rad.",
    )


@GeneratorRegistry.register("unit_circle_exact_63_5")
class UnitCircleExactGenerator(_RadianBridgeBase):
    """Exact unit-circle values at the 16 special angles.

    The old generator held a 12-row table and answered by looking the row up:
    ``t=11π/6`` -> ``α=π/6`` -> ``(√3/2,−1/2)``, with no line deriving either
    arrow. Both arrows are now computed — the quadrant from an integer
    comparison, the reference angle by subtracting the quadrant boundary, and
    the coordinate by applying the quadrant signs to the first-quadrant exact
    values. The ``tangent_exact`` lane divides those two values, which widens
    the answer space past the 16 points a coordinate question can produce.
    """

    @property
    def stage(self) -> str:
        return "63.5"

    @property
    def problem_types(self) -> List[str]:
        return ["axis_coordinate", "first_quadrant", "quadrant_signs", "tangent_exact"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type not in self.problem_types:
            raise ValueError(f"unsupported problem_type: {problem_type}")

        # Exact coordinates exist only for reference angles in the table, so
        # the denominator ladder stops at 6 here (63.6, which only needs the
        # reference angle itself, runs the wider ladder). An axis angle in
        # lowest terms is 0, π/2, π or 3π/2, so only b∈{1,2} can produce one —
        # asking for one over b∈{3,4,6} is unsatisfiable, not merely rare.
        denominators = (1, 2) if problem_type == "axis_coordinate" else (1, 2, 3, 4, 6)
        while True:
            numerator, denominator = _draw_reduced_angle(rng, denominators, (-1, 0, 0, 1))
            residue = numerator % (2 * denominator)
            position = _position(residue, denominator)
            if problem_type == "axis_coordinate" and position.quadrant != 0:
                continue
            if problem_type == "first_quadrant" and position.quadrant != 1:
                continue
            if problem_type == "quadrant_signs" and position.quadrant not in (2, 3, 4):
                continue
            break

        theta_text = _pi_units(numerator, denominator)
        wrap: tuple[ReasoningStep, ...] = ()
        symbol = "t"
        if numerator != residue:
            wrap, _ = _wrap_lines(numerator, denominator)
            symbol = "u"
        position_lines = _position_lines(residue, denominator, position, symbol, period_stated=bool(wrap))
        coordinate = _coordinate(position)

        if problem_type == "tangent_exact":
            tangent = _EXACT_TAN[position.reference]
            if tangent is None:
                answer = "undefined"
                tail = (
                    _math(f"(cos t,sin t)={coordinate}", "coordinate"),
                    _math("cos t=0", "gate"),
                    _math("tan t=undefined", "result"),
                )
            else:
                # tan carries the PRODUCT of the two signs: negative in exactly
                # the two quadrants where cos and sin disagree.
                negative = position.signs[1] != position.signs[3] and MINUS in position.signs
                answer = _signed_exact(tangent, negative)
                cosine, sine = _EXACT[position.reference]
                tail = (
                    _math(f"(cos t,sin t)={coordinate}", "coordinate"),
                    _math(
                        f"tan α=sin α/cos α={_ratio_operand(sine)}/{_ratio_operand(cosine)}={tangent}",
                        "tangent",
                    ),
                    _math(f"tan t={answer}", "result"),
                )
            find_lead = _verb(rng, _FIND_VERBS_SINGULAR)
            find_mid = _verb(rng, _FIND_VERBS_SINGULAR, lead=False)
            question = spin_question(
                rng,
                f"{find_lead} $tan t$ for $t={theta_text}$.",
                f"{find_lead} the exact value of $tan t$ at $t={theta_text}$.",
                f"At angle $t={theta_text}$, {find_mid} $tan t$.",
            )
            steps = (_math(f"t={theta_text}", "given"), *wrap, *position_lines, *tail)
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if position.quadrant == 0:
            tail = (_math(f"(cos t,sin t)={coordinate}", "result"),)
        else:
            cosine, sine = _EXACT[position.reference]
            tail = (
                _math(f"(cos α,sin α)=({cosine},{sine})", "exact"),
                _math(f"signs={position.signs}", "signs"),
                _math(f"(cos t,sin t)={coordinate}", "result"),
            )
        find_lead = _verb(rng, _FIND_VERBS_SINGULAR)
        find_mid = _verb(rng, _FIND_VERBS_SINGULAR, lead=False)
        question = spin_question(
            rng,
            f"{find_lead} $(cos t,sin t)$ for $t={theta_text}$.",
            f"{find_lead} the unit-circle coordinate $(cos t,sin t)$ at $t={theta_text}$.",
            f"At angle $t={theta_text}$, {find_mid} the point $(cos t,sin t)$ on the unit circle.",
        )
        steps = (_math(f"t={theta_text}", "given"), *wrap, *position_lines, *tail)
        return _problem(question=question, steps=steps, answer=coordinate, stage=self.stage, problem_type=problem_type)


@GeneratorRegistry.register("reference_angle_sign_63_6")
class ReferenceAngleSignGenerator(_RadianBridgeBase):
    """Reference angle plus quadrant signs, over the full denominator ladder.

    The old generator hardcoded one angle per quadrant (3π/4, 5π/4, 11π/6) and
    drew the negative lane from three fixed values, so 600 samples produced
    FOUR distinct answers. Reference angles are well defined for every
    denominator, so the ladder now runs to twelfths: seven distinct reference
    angles times four sign patterns.
    """

    @property
    def stage(self) -> str:
        return "63.6"

    @property
    def problem_types(self) -> List[str]:
        return ["quadrant_i", "quadrant_ii", "quadrant_iii", "quadrant_iv", "axis_angle", "negative_angle"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type not in self.problem_types:
            raise ValueError(f"unsupported problem_type: {problem_type}")

        wanted = {"quadrant_i": 1, "quadrant_ii": 2, "quadrant_iii": 3, "quadrant_iv": 4}.get(problem_type)
        turn_range = (-3, -2, -1) if problem_type == "negative_angle" else (0, 0, 1)
        # An axis angle in lowest terms has denominator 1 or 2; over b∈{3,4,6,
        # 8,12} the gcd condition makes one unreachable, so asking for one
        # there is an unsatisfiable draw, not a rare one.
        if problem_type == "axis_angle":
            denominators: Sequence[int] = (1, 2)
        else:
            denominators = (3, 4, 6, 8, 12)
        while True:
            numerator, denominator = _draw_reduced_angle(
                rng, denominators, turn_range, allow_axis=(problem_type == "axis_angle")
            )
            residue = numerator % (2 * denominator)
            position = _position(residue, denominator)
            if problem_type == "axis_angle" and position.quadrant != 0:
                continue
            if wanted is not None and position.quadrant != wanted:
                continue
            break

        theta_text = _pi_units(numerator, denominator)
        wrap: tuple[ReasoningStep, ...] = ()
        symbol = "t"
        if numerator != residue:
            wrap, _ = _wrap_lines(numerator, denominator)
            symbol = "u"
        position_lines = _position_lines(residue, denominator, position, symbol, period_stated=bool(wrap))
        answer = f"{_fmt_pi(position.reference)}; {position.signs}"
        # On an axis the reference angle is not a subtraction, so the position
        # lines cannot end with it; in every open quadrant they already do, and
        # restating it would be a step that transforms nothing.
        reference_line = (
            (_math(f"α={_fmt_pi(position.reference)}", "reference"),) if position.quadrant == 0 else ()
        )

        # Compound target ("angle and signs") -> no interrogative variant.
        find_lead = _verb(rng, _FIND_VERBS)
        find_mid = _verb(rng, _FIND_VERBS, lead=False)
        question = spin_question(
            rng,
            f"For $t={theta_text}$, {find_mid} ref angle and signs.",
            f"{find_lead} the reference angle and the signs of $(cos t,sin t)$ for $t={theta_text}$.",
            f"At $t={theta_text}$, {find_mid} the reference angle and the quadrant signs.",
        )
        steps = (
            _math(f"t={theta_text}", "given"),
            *wrap,
            *position_lines,
            *reference_line,
            _math(f"signs={position.signs}", "result"),
        )
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)


@GeneratorRegistry.register("angular_velocity_63_7")
class AngularVelocityGenerator(_RadianBridgeBase):
    @property
    def stage(self) -> str:
        return "63.7"

    @property
    def problem_types(self) -> List[str]:
        return ["angular_velocity_exact", "angle_from_omega", "time_from_angle"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "angular_velocity_exact":
            numerator, denominator = _draw_reduced_angle(rng, (1, 2, 3, 4, 6), (0, 1, 2))
            while numerator <= 0:
                numerator, denominator = _draw_reduced_angle(rng, (1, 2, 3, 4, 6), (0, 1, 2))
            time = rng.randint(2, 15)
            product = denominator * time
            reduction, value = _reduce_pi_lines(numerator, product, "w")
            answer = _fmt_pi(value)
            theta_text = _pi_units(numerator, denominator)
            find = _verb(rng, _FIND_VERBS_SINGULAR)
            question = spin_question(
                rng,
                f"$x={theta_text}$ rad, $t={time}$ s. {find} $w$.",
                f"An object turns $x={theta_text}$ rad in $t={time}$ s. {find} the angular velocity $w$.",
                f"{find} the angular velocity $w=x/t$ for $x={theta_text}$ rad and $t={time}$ s.",
            )
            body = [
                _math("w=x/t", "formula"),
                _math(f"w=({theta_text})÷{time}", "substitute"),
                _math(f"w={numerator}π/({denominator}·{time})={_pi_units(numerator, product)}", "quotient"),
                *reduction,
            ]
            steps = (*body, *_final("w", answer, body))
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "angle_from_omega":
            numerator, denominator = _draw_reduced_angle(rng, (2, 3, 4, 6, 8, 12), (0,))
            while numerator <= 0:
                numerator, denominator = _draw_reduced_angle(rng, (2, 3, 4, 6, 8, 12), (0,))
            time = rng.randint(2, 15)
            product = numerator * time
            reduction, value = _reduce_pi_lines(product, denominator, "x")
            answer = _fmt_pi(value)
            omega_text = _pi_units(numerator, denominator)
            find_lead = _verb(rng, _FIND_VERBS_SINGULAR)
            find_mid = _verb(rng, _FIND_VERBS_SINGULAR, lead=False)
            question = spin_question(
                rng,
                f"$w={omega_text}$ rad/s, $t={time}$ s. {find_lead} $x$.",
                f"At angular velocity $w={omega_text}$ rad/s for $t={time}$ s, {find_mid} the swept angle $x$.",
                f"{find_lead} the angle $x=wt$ when $w={omega_text}$ rad/s and $t={time}$ s.",
            )
            body = [
                _math("x=wt", "formula"),
                _math(f"x={omega_text}×{time}", "substitute"),
                _math(f"x=({numerator}·{time})π/{denominator}={_pi_units(product, denominator)}", "product"),
                *reduction,
            ]
            steps = (*body, *_final("x", answer, body))
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "time_from_angle":
            # t = x/w with both in radians: the π cancels and the answer is a
            # plain rational. The reciprocal flip gets its own line -- dividing
            # two fractions in one step is the canonical magic jump.
            angle_numerator, angle_denominator = _draw_reduced_angle(rng, (1, 2, 3, 4, 6), (0, 1, 2))
            while angle_numerator <= 0:
                angle_numerator, angle_denominator = _draw_reduced_angle(rng, (1, 2, 3, 4, 6), (0, 1, 2))
            omega_numerator, omega_denominator = _draw_reduced_angle(rng, (2, 3, 4, 6), (0,))
            while omega_numerator <= 0:
                omega_numerator, omega_denominator = _draw_reduced_angle(rng, (2, 3, 4, 6), (0,))
            top = angle_numerator * omega_denominator
            bottom = angle_denominator * omega_numerator
            divisor = math.gcd(top, bottom)
            value = Fraction(top, bottom)
            answer = _fmt_frac(value)
            angle_text = _pi_units(angle_numerator, angle_denominator)
            omega_text = _pi_units(omega_numerator, omega_denominator)
            find = _verb(rng, _FIND_VERBS_SINGULAR)
            question = spin_question(
                rng,
                f"$x={angle_text}$ rad, $w={omega_text}$ rad/s. {find} $t$.",
                f"An angle $x={angle_text}$ rad is swept at $w={omega_text}$ rad/s. {find} the time $t$.",
                f"{find} the time $t=x/w$ for $x={angle_text}$ rad and $w={omega_text}$ rad/s.",
            )
            # `top/1` and `top` are the same string of digits over a different
            # surface; rendering the /1 makes the closing `t=20` look like a
            # value that debuts uncomputed, so the product line lands on the
            # integer directly when there is nothing to divide by.
            raw = f"{top}/{bottom}" if bottom != 1 else f"{top}"
            reduction: tuple[ReasoningStep, ...] = ()
            if divisor > 1:
                reduction = (
                    _math(f"\\gcd({top},{bottom})={divisor}", "gcd"),
                    _math(f"t=({top}÷{divisor})/({bottom}÷{divisor})={answer}", "reduce"),
                )
            body = [
                _math("t=x/w", "formula"),
                _math(f"t=({angle_text})÷({omega_text})", "substitute"),
                _math(
                    f"t=({angle_text})×({omega_denominator}/{_pi_units(omega_numerator, 1)})",
                    "reciprocal",
                ),
                _math(
                    f"t=({angle_numerator}·{omega_denominator})/({angle_denominator}·{omega_numerator})"
                    f"={raw}",
                    "product",
                ),
                *reduction,
            ]
            steps = (*body, *_final("t", answer, body))
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        raise ValueError(f"unsupported problem_type: {problem_type}")
