"""Algebra 2 modeling and numeric-scale generators for Stages 6.21-6.22.

Stages:
    6.21.1: Compact algebra modeling word problems.
    6.21.2: Exponential growth/decay model evaluation.
    6.22.1: Scientific notation arithmetic.
    6.22.2: Significant-figure and measurement rounding.
    6.22.3: Large formula evaluation with explicit multiplication.
    6.22.4: Large quadratic evaluation with explicit squaring.
    6.22.5: Large linear equations with explicit exact division.
"""

from __future__ import annotations

import random
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP, localcontext
from fractions import Fraction
from typing import List

from olympiad_data.core.symbol_spin import (
    SCRATCH_ARROW,
    SCRATCH_DIV,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
    SCRATCH_TIMES,
)
from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.reasoning.arithmetic import PlaceValueMultiplicationStrategy
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = [
    "AlgebraModelingGenerator",
    "ExponentialModelingGenerator",
    "ScientificNotationArithmeticGenerator",
    "SignificantFiguresGenerator",
    "LargeFormulaEvaluationGenerator",
    "LargeQuadraticEvaluationGenerator",
    "LargeLinearEquationGenerator",
]


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _fmt_int(n: int) -> str:
    if n < 0:
        return f"{SCRATCH_MINUS}{abs(n):,}"
    return f"{n:,}"


def _signed_int(n: int) -> str:
    return _fmt_int(n)


def _signed_term(n: int) -> str:
    if n < 0:
        return f"{SCRATCH_MINUS} {_fmt_int(abs(n))}"
    return f"{SCRATCH_PLUS} {_fmt_int(n)}"


def _fmt_fraction(value: Fraction) -> str:
    if value.denominator == 1:
        return _fmt_int(value.numerator)
    sign = f"{SCRATCH_MINUS}" if value < 0 else ""
    value = abs(value)
    return f"{sign}{value.numerator:,}/{value.denominator:,}"


def _fmt_decimal(value: Decimal, places: int | None = None) -> str:
    if places is not None:
        quant = Decimal(1).scaleb(-places)
        value = value.quantize(quant, rounding=ROUND_HALF_UP)
    text = format(value, "f")
    if places is None and "." in text:
        text = text.rstrip("0").rstrip(".")
    if text.startswith("-"):
        text = f"{SCRATCH_MINUS}{text[1:]}"
    left, dot, right = text.partition(".")
    left = f"{int(left):,}" if left not in {"", "-"} else left
    return f"{left}{dot}{right}"


def _plain_decimal(value: Decimal) -> str:
    text = format(value, "f")
    if text.startswith("-"):
        return f"{SCRATCH_MINUS}{text[1:]}"
    return text


def _decimal_from_measurement(text: str) -> Decimal:
    return Decimal(text.replace(",", ""))


def _pick_weighted(rng: random.Random, edge_values: list[int], low: int, high: int) -> int:
    if rng.random() < 0.45:
        return rng.choice(edge_values)
    return rng.randint(low, high)


def _pick_percent(rng: random.Random, *, allow_zero: bool = True, allow_full: bool = False) -> int:
    edges = [1, 2, 5, 10, 50, 99]
    if allow_zero:
        edges.insert(0, 0)
    if allow_full:
        edges.append(100)
    if rng.random() < 0.55:
        return rng.choice(edges)
    upper = 100 if allow_full else 99
    lower = 0 if allow_zero else 1
    return rng.randint(lower, upper)


def _linear_expr(coef: int, var: str, const: int) -> str:
    if coef == 1:
        expr = var
    elif coef == -1:
        expr = f"{SCRATCH_MINUS}{var}"
    else:
        expr = f"{_signed_int(coef)}{var}"
    if const == 0:
        return expr
    return f"{expr} {_signed_term(const)}"


def _signed_var_term(coef: int, var: str) -> str:
    if coef == 0:
        return ""
    sign = SCRATCH_MINUS if coef < 0 else SCRATCH_PLUS
    mag = abs(coef)
    body = var if mag == 1 else f"{_fmt_int(mag)}{var}"
    return f"{sign} {body}"


def _quadratic_leading_term(coef: int, var: str) -> str:
    if coef == 1:
        return f"{var}²"
    if coef == -1:
        return f"{SCRATCH_MINUS}{var}²"
    return f"{_fmt_int(coef)}{var}²"


def _scaled_square_term(coef: int, value: int) -> str:
    if coef == 1:
        return f"({_fmt_int(value)})²"
    if coef == -1:
        return f"{SCRATCH_MINUS}({_fmt_int(value)})²"
    return f"{_fmt_int(coef)}({_fmt_int(value)})²"


def _scaled_linear_term(coef: int, value: int) -> str:
    if coef == 0:
        return "0"
    return f"{_signed_int(coef)} {SCRATCH_TIMES} {_fmt_int(value)}"


def _sci_normalize(mantissa: Decimal, exponent: int) -> tuple[Decimal, int]:
    if mantissa == 0:
        return Decimal("0"), 0
    with localcontext() as ctx:
        ctx.prec = 40
        while abs(mantissa) >= Decimal("10"):
            mantissa /= Decimal("10")
            exponent += 1
        while abs(mantissa) < Decimal("1"):
            mantissa *= Decimal("10")
            exponent -= 1
    return mantissa, exponent


def _round_sig_decimal(value: Decimal, sig_figs: int) -> Decimal:
    if value == 0:
        return Decimal(0).quantize(Decimal(1).scaleb(-(sig_figs - 1)))
    adjusted = value.adjusted()
    quant = Decimal(1).scaleb(adjusted - sig_figs + 1)
    return value.quantize(quant, rounding=ROUND_HALF_UP)


def _fmt_sci(mantissa: Decimal, exponent: int, sig_figs: int = 3) -> str:
    mantissa, exponent = _sci_normalize(mantissa, exponent)
    rounded = _round_sig_decimal(mantissa, sig_figs)
    if abs(rounded) >= Decimal("10"):
        rounded /= Decimal("10")
        exponent += 1
    decimals = max(sig_figs - 1 - rounded.adjusted(), 0) if rounded != 0 else sig_figs - 1
    mantissa_text = _fmt_decimal(rounded, decimals)
    return f"{mantissa_text} {SCRATCH_TIMES} 10^{_fmt_int(exponent)}"


def _fmt_sig_decimal(value: Decimal, sig_figs: int) -> str:
    if value == 0:
        return _fmt_decimal(value, sig_figs - 1)
    decimals = max(sig_figs - 1 - value.adjusted(), 0)
    if decimals > 0:
        return _fmt_decimal(value, decimals)
    digits = len(str(abs(int(value))))
    if digits > sig_figs and int(value) % (10 ** (digits - sig_figs)) == 0:
        mantissa, exponent = _sci_normalize(value, 0)
        return _fmt_sci(mantissa, exponent, sig_figs=sig_figs)
    return _fmt_decimal(value, 0)


def _sci_to_decimal(mantissa: Decimal, exponent: int) -> Decimal:
    with localcontext() as ctx:
        ctx.prec = 50
        return mantissa * (Decimal(10) ** exponent)


def _fmt_exact_sci(mantissa: Decimal, exponent: int) -> str:
    mantissa, exponent = _sci_normalize(mantissa, exponent)
    return f"{_plain_decimal(mantissa)} {SCRATCH_TIMES} 10^{_fmt_int(exponent)}"


_SCI_WORK_SIG_FIGS = 3


def _sci_work_mantissa(value: Decimal, sig_figs: int = _SCI_WORK_SIG_FIGS) -> Decimal:
    """Bound scientific-notation working mantissas to the final answer precision."""
    return _round_sig_decimal(value, sig_figs)


def _decimal_places(text: str) -> int:
    return len(text.partition(".")[2])


def _sig_figs(text: str) -> int:
    raw = text.replace(",", "").lstrip("+-")
    if "." in raw:
        digits = raw.replace(".", "").lstrip("0")
        return len(digits) if digits else 1
    digits = raw.lstrip("0").rstrip("0")
    return len(digits) if digits else 1


class _ModelScaleBase(ProblemGenerator):
    def generate_reasoning(self, problem_data):
        return ()


# Cap on intermediate power precision. A 2-decimal base (e.g. 1.53) squared exactly
# DOUBLES its decimal places every step -> (1.53)^10 = 20 decimals, all rounded away
# for the final answer. That thrown-away precision is catastrophic memorization noise
# (stage 6.21.2 never graduated). We round every intermediate to this many significant
# figures -- matching the 4-sig-fig P the question already shows -- so each displayed
# power is bounded AND follows from the previously displayed value.
_POWER_SIG_FIGS = 4
# Also cap DECIMAL PLACES: sig-figs alone bounds large numbers but a tiny decay base
# (0.01^7) keeps 4 sig figs as 0.00000000000001 -- 20+ leading zeros. 9 places keeps
# the 2-dp answer honest even for the largest P (~2e6 -> resolution ~2e-3), while any
# power below that is genuinely negligible and collapses to 0.
_POWER_MAX_DP = 9


def _round_bounded(value: Decimal, sig: int = _POWER_SIG_FIGS, max_dp: int = _POWER_MAX_DP) -> Decimal:
    """Round to `sig` significant figures AND cap at `max_dp` decimal places.

    The sig-fig cap keeps growth intermediates short; the decimal-place cap stops
    decay intermediates (and their mantissa products) from sprouting leading-zero tails.
    """
    value = _round_sig_decimal(value, sig)
    return value.quantize(Decimal(1).scaleb(-max_dp), rounding=ROUND_HALF_UP)


def _pd_strip(value: Decimal) -> str:
    """Plain decimal with sig-fig-padding trailing zeros stripped (they are noise)."""
    text = _plain_decimal(value)
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text


SCRATCH_APPROX = "≈"


def _exact(value) -> Fraction:
    return value if isinstance(value, Fraction) else Fraction(value)


def _rel(left, right) -> str:
    """``=`` when the two values are equal, else ``≈``.

    A rounded value is not equal to what it rounds: ``(1.53)^2 = 2.341`` and
    ``27.030 = 27`` each stated a false equation (Q-DSL W1, 2026-11-06). The
    glyph follows from the shown numbers, so it is fixed by the question.
    """
    return "=" if _exact(left) == _exact(right) else SCRATCH_APPROX


def _chain(*links) -> str:
    """``t0 r t1 r t2 ...`` from ``(text, exact value)`` links, each relation
    ``=`` or ``≈`` by `_rel`."""
    out = links[0][0]
    for (_, left), (text, right) in zip(links, links[1:]):
        out += f" {_rel(left, right)} {text}"
    return out


def _quotient_text(value: Fraction, digits: int) -> str:
    """A positive rational as a decimal: exact when it terminates, else its
    first `digits` significant digits followed by ``…`` (``1000 ÷ 3.00 =
    333.3…``). A 40-digit cut-off written after ``=`` is a false equation."""
    with localcontext() as ctx:
        ctx.prec = 80
        decimal = Decimal(value.numerator) / Decimal(value.denominator)
    if Fraction(decimal) == value:
        return _plain_decimal(decimal)
    quant = Decimal(1).scaleb(decimal.adjusted() - digits + 1)
    return f"{_plain_decimal(decimal.quantize(quant, rounding=ROUND_DOWN))}…"


def _power_bridge_steps(
    base: Decimal, exponent: int, sig: int = _POWER_SIG_FIGS
) -> tuple[tuple[ReasoningStep, ...], Decimal]:
    """Repeated-squaring bridge for integer powers, capped at `sig` significant figures.

    Every displayed line is TRUE at the shown precision and is built from the previously
    displayed (already-rounded) values -- no hidden full-precision jump. Returns
    ``(steps, final_value)`` so the caller scales/answers from the SAME rounded value the
    trace shows, keeping the whole trace internally consistent.
    """
    b = _plain_decimal(base)
    B = _exact(base)

    def link(*parts) -> str:
        """`(b)^n`-style chain from (text, exact value) parts; see `_chain`."""
        return _chain(*parts)

    def r(value: Decimal) -> Decimal:
        return _round_bounded(value, sig)

    def mul(*xs: Decimal) -> Decimal:
        with localcontext() as ctx:
            ctx.prec = 50
            acc = Decimal(1)
            for x in xs:
                acc *= x
            return r(acc)

    def sq(x: Decimal) -> Decimal:
        return mul(x, x)

    def direct(n: int) -> Decimal:
        with localcontext() as ctx:
            ctx.prec = 50
            return r(base ** n)

    pd = _pd_strip

    def pw(n: int):  # the power itself, exact
        return (f"({b})^{_fmt_int(n)}", B ** n)

    def shown(v: Decimal):  # a displayed (rounded) value
        return (pd(v), _exact(v))

    def sq_of(v: Decimal):
        return (f"{pd(v)}^2", _exact(v) ** 2)

    def times_base(v: Decimal):
        return (f"{pd(v)} {SCRATCH_TIMES} {b}", _exact(v) * B)

    if exponent == 0 or base == 1:
        return (_step(f"({b})^{_fmt_int(exponent)} = 1", "power"),), Decimal(1)
    if direct(exponent) == 0:
        # Deep decay: the power underflows below display resolution. Show it collapses
        # in ONE line instead of grinding a squaring chain of 0 × x = 0 no-op steps.
        return (_step(link(pw(exponent), ("0", Fraction(0))), "power"),), Decimal(0)
    if exponent <= 3:
        v = direct(exponent)
        return (_step(link(pw(exponent), shown(v)), "power"),), v
    if exponent == 4:
        p2 = sq(base)
        p4 = sq(p2)
        return (
            _step(link(pw(2), shown(p2)), "power"),
            _step(link(pw(4), sq_of(p2), shown(p4)), "power"),
        ), p4
    if exponent == 5:
        p2 = sq(base)
        p4 = sq(p2)
        p5 = mul(p4, base)
        return (
            _step(link(pw(2), shown(p2)), "power"),
            _step(link(pw(4), sq_of(p2), shown(p4)), "power"),
            _step(link(pw(5), times_base(p4), shown(p5)), "power"),
        ), p5
    if exponent == 6:
        p3 = direct(3)
        p6 = sq(p3)
        return (
            _step(link(pw(3), shown(p3)), "power"),
            _step(link(pw(6), sq_of(p3), shown(p6)), "power"),
        ), p6
    if exponent == 7:
        p3 = direct(3)
        p6 = sq(p3)
        p7 = mul(p6, base)
        return (
            _step(link(pw(3), shown(p3)), "power"),
            _step(link(pw(6), sq_of(p3), shown(p6)), "power"),
            _step(link(pw(7), times_base(p6), shown(p7)), "power"),
        ), p7
    if exponent == 8:
        p2 = sq(base)
        p4 = sq(p2)
        p8 = sq(p4)
        return (
            _step(link(pw(2), shown(p2)), "power"),
            _step(link(pw(4), sq_of(p2), shown(p4)), "power"),
            _step(link(pw(8), sq_of(p4), shown(p8)), "power"),
        ), p8
    if exponent == 9:
        p3 = direct(3)
        p9 = mul(p3, p3, p3)
        return (
            _step(link(pw(3), shown(p3)), "power"),
            _step(link(pw(9), (f"{pd(p3)}^3", _exact(p3) ** 3), shown(p9)), "power"),
        ), p9
    if exponent in {10, 11}:
        p2 = sq(base)
        p5 = mul(p2, p2, base)
        p_final = sq(p5) if exponent == 10 else mul(sq(p5), base)
        tail = "" if exponent == 10 else f" {SCRATCH_TIMES} {b}"
        last = _exact(p5) ** 2 * (B if exponent == 11 else 1)
        return (
            _step(link(pw(2), shown(p2)), "power"),
            _step(link(pw(5), (f"{pd(p2)} {SCRATCH_TIMES} {pd(p2)} {SCRATCH_TIMES} {b}", _exact(p2) ** 2 * B),
                       shown(p5)), "power"),
            _step(link(pw(exponent), (f"{pd(p5)}^2{tail}", last), shown(p_final)), "power"),
        ), p_final
    if exponent == 12:
        p3 = direct(3)
        p6 = sq(p3)
        p12 = sq(p6)
        return (
            _step(link(pw(3), shown(p3)), "power"),
            _step(link(pw(6), sq_of(p3), shown(p6)), "power"),
            _step(link(pw(12), sq_of(p6), shown(p12)), "power"),
        ), p12
    v = direct(exponent)
    return (_step(link(pw(exponent), shown(v)), "power"),), v


def _mantissa_product_steps(
    power_value: Decimal, mantissa: Decimal, exponent: int, exact_a: Fraction, sig: int = _POWER_SIG_FIGS
) -> tuple[tuple[ReasoningStep, ...], Decimal]:
    """Multiply the rounded power by P's mantissa, then shift by the exponent.

    Returns ``(steps, answer)``. The answer is derived from the SAME rounded product the
    trace shows. ``m`` is the product of the SHOWN power and the mantissa; ``A`` is the
    exact model value `exact_a`, so each link is ``=`` or ``≈`` by `_rel`. When the
    mantissa is 1 (P is a clean power of ten) the multiply would be ``× 1`` -- a no-op --
    so we scale directly.
    """
    ten_exp = Decimal(10) ** exponent

    def q2(value: Decimal) -> Decimal:
        return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def scale_line(value: Decimal, rounded: Decimal) -> str:
        return _chain(("A", exact_a), (f"{_fmt_decimal(value)} {SCRATCH_TIMES} 10^{_fmt_int(exponent)}",
                                       _exact(value) * _exact(ten_exp)), (_fmt_decimal(rounded, 2), _exact(rounded)))

    m_exact = _exact(power_value) * _exact(mantissa)
    if mantissa == 1:
        rounded = q2(power_value * ten_exp)
        return (_step(scale_line(power_value, rounded), "scale"),), rounded

    with localcontext() as ctx:
        ctx.prec = 50
        coarse = mantissa.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        if abs(coarse) > abs(mantissa):
            coarse -= Decimal("0.1") if mantissa >= 0 else Decimal("-0.1")
        remainder = mantissa - coarse

    if remainder == 0:
        with localcontext() as ctx:
            ctx.prec = 50
            product = _round_bounded(power_value * mantissa, sig)
        rounded = q2(product * ten_exp)
        return (
            _step(_chain(("m", m_exact), (f"{_fmt_decimal(power_value)} {SCRATCH_TIMES} {_fmt_decimal(mantissa)}", m_exact),
                         (_fmt_decimal(product), _exact(product))), "mantissa_multiply"),
            _step(scale_line(product, rounded), "scale"),
        ), rounded

    with localcontext() as ctx:
        ctx.prec = 50
        part1 = _round_bounded(power_value * coarse, sig)
        part2 = _round_bounded(power_value * remainder, sig)
        product = part1 + part2
    rounded = q2(product * ten_exp)
    return (
        _step(
            f"m = {_fmt_decimal(power_value)}({_fmt_decimal(coarse)} {SCRATCH_PLUS} {_fmt_decimal(remainder)})",
            "mantissa_split",
        ),
        _step(
            _chain(("m", m_exact), (f"{_fmt_decimal(part1)} {SCRATCH_PLUS} {_fmt_decimal(part2)}", _exact(part1) + _exact(part2)),
                   (_fmt_decimal(product), _exact(product))),
            "mantissa_multiply",
        ),
        _step(scale_line(product, rounded), "scale"),
    ), rounded


def _select_problem_type(rng: random.Random, requested: str | None, problem_types: List[str]) -> str:
    if requested in problem_types:
        return requested
    return rng.choice(problem_types)


@GeneratorRegistry.register("algebra_modeling_6_21_1")
class AlgebraModelingGenerator(_ModelScaleBase):
    """6.21.1 — Algebra modeling with compact natural-language prompts."""

    @property
    def stage(self) -> str:
        return "6.21.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "model_mixture",
            "model_mixture_zero_percent",
            "model_age",
            "model_age_zero_years",
            "model_distance",
            "model_distance_boundary_rates",
            "model_work",
            "model_work_boundary_pair",
            "model_percent",
            "model_percent_zero_rate",
            "model_percent_boundary_rate",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        kind = _select_problem_type(rng, problem_type, self.problem_types)
        if kind.startswith("model_mixture"):
            return self._mixture(rng, difficulty, kind)
        if kind.startswith("model_age"):
            return self._age(rng, difficulty, kind)
        if kind.startswith("model_distance"):
            return self._distance(rng, difficulty, kind)
        if kind.startswith("model_work"):
            return self._work(rng, difficulty, kind)
        return self._percent(rng, difficulty, kind)

    def _mixture(self, rng: random.Random, difficulty: float, problem_type: str = "model_mixture") -> Problem:
        triples = [
            (0, 20, 10),
            (1, 99, 50),
            (10, 30, 20),
            (20, 80, 60),
            (25, 75, 50),
        ]
        low, high, target = (0, 100, 50) if problem_type == "model_mixture_zero_percent" else rng.choice(triples)
        known = _pick_weighted(rng, [1, 2, 10, 99, 100], 1, 120)
        x = Fraction(known * (target - low), high - target)
        if problem_type == "model_mixture_zero_percent":
            question = f"Dilute {_fmt_int(known)} L of {low}% solution with $x$ L of {high}% solution to make {target}%. Find $x$."
        else:
            question = (
                f"Mix $x$ L of {high}% solution with {_fmt_int(known)} L of {low}% solution "
                f"to make {target}%. Find $x$."
            )
        steps = (
            _step(f"{high}x + {low}({_fmt_int(known)}) = {target}(x + {_fmt_int(known)})", "model"),
            _step(f"{_fmt_int(high)}x {_signed_term(low * known)} = {_fmt_int(target)}x {_signed_term(target * known)}", "expand"),
            _step(f"{_fmt_int(high - target)}x = {_fmt_int((target - low) * known)}", "collect"),
            _step(f"x = {_fmt_fraction(x)}", "divide"),
        )
        return Problem(
            question_template=question,
            answer=_fmt_fraction(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
        )

    def _age(self, rng: random.Random, difficulty: float, problem_type: str = "model_age") -> Problem:
        child = _pick_weighted(rng, [0, 1, 9, 10, 99], 0, 40)
        years = 0 if problem_type == "model_age_zero_years" else _pick_weighted(rng, [0, 1, 10, 50], 0, 50)
        multiple = rng.choice([2, 3, 4, 5])
        parent = multiple * (child + years) - years
        while parent <= child:
            child += 1
            parent = multiple * (child + years) - years
        if problem_type == "model_age_zero_years":
            question = f"A parent is {_fmt_int(parent)} now, a child is $x$, and the parent is {_fmt_int(multiple)} times the child now. Find $x$."
        else:
            question = (
                f"A parent is {_fmt_int(parent)} and a child is $x$. In {_fmt_int(years)} years "
                f"the parent is {_fmt_int(multiple)} times the child. Find $x$."
            )
        rhs_const = multiple * years
        steps = (
            _step(f"{_fmt_int(parent)} + {_fmt_int(years)} = {_fmt_int(multiple)}(x + {_fmt_int(years)})", "model"),
            _step(f"{_fmt_int(parent + years)} = {_fmt_int(multiple)}x + {_fmt_int(rhs_const)}", "expand"),
            _step(f"{_fmt_int(parent + years - rhs_const)} = {_fmt_int(multiple)}x", "subtract"),
            _step(f"x = {_fmt_int(child)}", "divide"),
        )
        return Problem(
            question_template=question,
            answer=_fmt_int(child),
            numeric_answer=float(child),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
        )

    def _distance(self, rng: random.Random, difficulty: float, problem_type: str = "model_distance") -> Problem:
        r1 = rng.choice([0, 99, 100]) if problem_type == "model_distance_boundary_rates" else _pick_weighted(rng, [0, 1, 10, 99, 100], 0, 120)
        r2 = rng.choice([1, 99, 100]) if problem_type == "model_distance_boundary_rates" else _pick_weighted(rng, [1, 2, 50, 99], 1, 120)
        time = _pick_weighted(rng, [1, 2, 10, 99], 1, 100)
        total = (r1 + r2) * time
        if problem_type == "model_distance_boundary_rates":
            question = f"At boundary rates {_fmt_int(r1)} and {_fmt_int(r2)} km/h, total separation is {_fmt_int(total)} km. Find $t$."
        else:
            question = (
                f"Two movers separate at {_fmt_int(r1)} and {_fmt_int(r2)} km/h. "
                f"Distance is {_fmt_int(total)} km. Find time $t$."
            )
        steps = (
            _step(f"{_fmt_int(r1)}t + {_fmt_int(r2)}t = {_fmt_int(total)}", "model"),
            _step(f"{_fmt_int(r1 + r2)}t = {_fmt_int(total)}", "collect"),
            _step(f"t = {_fmt_int(total)} {SCRATCH_DIV} {_fmt_int(r1 + r2)}", "divide"),
            _step(f"t = {_fmt_int(time)}", "result"),
        )
        return Problem(
            question_template=question,
            answer=_fmt_int(time),
            numeric_answer=float(time),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
        )

    def _work(self, rng: random.Random, difficulty: float, problem_type: str = "model_work") -> Problem:
        pairs = [(2, 2), (2, 3), (3, 6), (4, 12), (5, 10), (8, 12), (10, 15), (99, 100)]
        a, b = (99, 100) if problem_type == "model_work_boundary_pair" else rng.choice(pairs)
        together = Fraction(a * b, a + b)
        if problem_type == "model_work_boundary_pair":
            question = f"Machines with times {_fmt_int(a)} h and {_fmt_int(b)} h work together. Find completion time $t$."
        else:
            question = f"One pipe fills in {_fmt_int(a)} h, another in {_fmt_int(b)} h. Find together time $t$."
        reciprocal_line = f"t = {_fmt_int(a * b)}/{_fmt_int(a + b)}"
        reduce_line = f"t = {_fmt_fraction(together)}"
        steps = [
            _step(f"1/t = 1/{_fmt_int(a)} + 1/{_fmt_int(b)}", "model"),
            _step(f"1/t = {_fmt_int(a + b)}/{_fmt_int(a * b)}", "add_rates"),
            _step(reciprocal_line, "reciprocal"),
        ]
        # When a*b/(a+b) is already in lowest terms the `reduce` step is a no-op
        # that restates the reciprocal line byte-for-byte; only emit it when it
        # actually reduces.
        if reduce_line != reciprocal_line:
            steps.append(_step(reduce_line, "reduce"))
        steps = tuple(steps)
        return Problem(
            question_template=question,
            answer=_fmt_fraction(together),
            numeric_answer=float(together),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
        )

    def _percent(self, rng: random.Random, difficulty: float, problem_type: str = "model_percent") -> Problem:
        if problem_type == "model_percent_zero_rate":
            rate = 0
            original = _pick_weighted(rng, [1, 10, 99, 100, 9_999, 10_000], 20, 20_000)
        elif problem_type == "model_percent_boundary_rate":
            rate = rng.choice([99, 100])
            original = _pick_weighted(rng, [99, 100, 999, 1000, 9_999, 10_000], 20, 20_000)
        else:
            rate = _pick_percent(rng, allow_zero=True, allow_full=False)
            original = _pick_weighted(rng, [1, 10, 99, 100, 9_999, 10_000], 20, 20_000)
        final_fraction = Fraction(original * (100 + rate), 100)
        final_decimal = Decimal(original * (100 + rate)) / Decimal(100)
        if problem_type == "model_percent_zero_rate":
            question = f"A value {_fmt_int(original)} changes by 0%. Find final value $F$."
        elif problem_type == "model_percent_boundary_rate":
            question = f"A value {_fmt_int(original)} increases by boundary rate {rate}%. Find $F$."
        else:
            question = f"A value {_fmt_int(original)} increases by {rate}%. Find final value $F$."
        steps = (
            _step(f"F = {_fmt_int(original)}(1 + {rate}/100)", "model"),
            _step(f"F = {_fmt_int(original)} {SCRATCH_TIMES} {_fmt_fraction(Fraction(100 + rate, 100))}", "factor"),
            _step(f"F = {_fmt_fraction(final_fraction)}", "multiply"),
            _step(f"F = {_fmt_decimal(final_decimal, 2)}", "decimal"),
        )
        return Problem(
            question_template=question,
            answer=_fmt_decimal(final_decimal, 2),
            numeric_answer=float(final_decimal),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
        )


@GeneratorRegistry.register("exponential_modeling_6_21_2")
class ExponentialModelingGenerator(_ModelScaleBase):
    """6.21.2 — Exponential growth and decay model evaluation."""

    @property
    def stage(self) -> str:
        return "6.21.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "exp_growth_decay",
            "exp_growth_zero_rate",
            "exp_decay_boundary_rate",
            "exp_growth_sci_large",
            "exp_decay_time_zero",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        growth = problem_type not in {"exp_decay_boundary_rate", "exp_decay_time_zero"} and (problem_type != "exp_growth_decay" or rng.random() < 0.55)
        rate = 0 if problem_type == "exp_growth_zero_rate" else (99 if problem_type == "exp_decay_boundary_rate" else _pick_percent(rng, allow_zero=True, allow_full=False))
        time = 0 if problem_type == "exp_decay_time_zero" else _pick_weighted(rng, [0, 1, 2, 9, 10, 12], 1, 12)
        principal = 1_000_000 if problem_type == "exp_growth_sci_large" else _pick_weighted(rng, [9_999, 10_000, 99_999, 100_000, 999_999, 1_000_000], 5_000, 2_000_000)
        use_sci = problem_type == "exp_growth_sci_large" or rng.random() < 0.35 or principal >= 100_000
        if use_sci:
            # The question shows P to 4 sig figs; compute A from that SAME 4-sf value so the
            # displayed P uniquely determines A. Otherwise the exact principal is a HIDDEN
            # parameter — two principals rounding to the same 4-sf display give identical
            # questions but different answers (unlearnable target noise).
            principal = int(_round_sig_decimal(Decimal(principal), 4))
        sign = SCRATCH_PLUS if growth else SCRATCH_MINUS
        factor = Decimal(100 + rate if growth else 100 - rate) / Decimal(100)
        principal_mantissa, principal_exponent = _sci_normalize(Decimal(principal), 0)
        p_display = _fmt_sci(principal_mantissa, principal_exponent, sig_figs=4) if use_sci else _fmt_int(principal)
        if problem_type == "exp_growth_zero_rate":
            question = f"Evaluate zero-rate model $A=P(1 {sign} r)^t$ with $P={p_display}$, $r=0%$, $t={_fmt_int(time)}$."
        elif problem_type == "exp_decay_boundary_rate":
            question = f"Evaluate boundary decay $A=P(1 {sign} r)^t$ with $P={p_display}$, $r={rate}%$, $t={_fmt_int(time)}$."
        elif problem_type == "exp_decay_time_zero":
            question = f"At $t=0$, evaluate $A=P(1 {sign} r)^t$ for $P={p_display}$ and $r={rate}%$."
        elif problem_type == "exp_growth_sci_large":
            question = f"Use scientific notation for $P={p_display}$ in $A=P(1 {sign} r)^t$, $r={rate}%$, $t={_fmt_int(time)}$."
        else:
            question = f"$A = P(1 {sign} r)^t$, $P={p_display}$, $r={rate}%$, $t={_fmt_int(time)}$. Find $A$."
        steps = []
        steps.append(_step(f"A = P(1 {sign} r)^t", "model"))
        large_product = abs(principal) >= 100_000 or (abs(principal) >= 10_000 and time >= 4)
        if use_sci or large_product:
            sci_principal = p_display if use_sci else _fmt_exact_sci(principal_mantissa, principal_exponent)
            steps.append(_step(f"P = {_fmt_int(principal)} = {sci_principal}", "sci"))
            principal_expr = f"({sci_principal})"
        else:
            principal_expr = _fmt_int(principal)

        steps.append(_step(f"A = {principal_expr}(1 {sign} {rate}/100)^{_fmt_int(time)}", "substitute"))
        steps.append(_step(f"A = {principal_expr}({_plain_decimal(factor)})^{_fmt_int(time)}", "factor"))

        power_steps, factor_power = _power_bridge_steps(factor, time)
        steps.extend(power_steps)

        # The answer is derived from the SAME rounded power the trace shows (factor_power),
        # so every displayed line -- including the final answer -- is internally consistent.
        # `A` is the exact model value; a line that shows a rounded value of it says `≈`.
        exact_a = Fraction(principal) * _exact(factor) ** time
        if factor_power == 1:
            rounded = Decimal(principal).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            steps.append(_step(_chain(("A", exact_a), (_fmt_decimal(rounded, 2), _exact(rounded))), "identity"))
        elif factor_power == 0:
            # Power underflowed (deep decay): P × 0 -> answer is 0.00. Terminate cleanly
            # instead of emitting mantissa 0 + 0 = 0 / 0 × 10^n = 0 no-op steps.
            rounded = Decimal("0.00")
            steps.append(_step(_chain(("A", exact_a), (_fmt_decimal(rounded, 2), _exact(rounded))), "scale"))
        elif use_sci or large_product:
            mantissa_steps, rounded = _mantissa_product_steps(
                factor_power, principal_mantissa, principal_exponent, exact_a)
            steps.extend(mantissa_steps)
        else:
            rounded = (Decimal(principal) * factor_power).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            shown_product = Fraction(principal) * _exact(factor_power)
            steps.append(_step(_chain(("A", exact_a), (f"{_fmt_int(principal)} {SCRATCH_TIMES} {_pd_strip(factor_power)}",
                                                       shown_product)), "multiply"))
            steps.append(_step(_chain(("A", exact_a), (_fmt_decimal(rounded, 2), _exact(rounded))), "round"))
        return Problem(
            question_template=question,
            answer=_fmt_decimal(rounded, 2),
            numeric_answer=float(rounded),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=problem_type,
        )


@GeneratorRegistry.register("scientific_notation_arithmetic_6_22_1")
class ScientificNotationArithmeticGenerator(_ModelScaleBase):
    """6.22.1 — Scientific notation products, quotients, and powers."""

    @property
    def stage(self) -> str:
        return "6.22.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["sci_product", "sci_quotient", "sci_power"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        kind = problem_type if problem_type in self.problem_types else rng.choice(self.problem_types)
        mantissas = [Decimal("1.00"), Decimal("1.01"), Decimal("2.50"), Decimal("4.00"), Decimal("5.00"), Decimal("9.90"), Decimal("9.99")]
        exponents = [-9, -6, -3, -1, 0, 1, 3, 6, 9]
        a = rng.choice(mantissas) if rng.random() < 0.7 else Decimal(rng.randint(100, 999)) / Decimal(100)
        b = rng.choice(mantissas) if rng.random() < 0.7 else Decimal(rng.randint(100, 999)) / Decimal(100)
        e1 = rng.choice(exponents)
        e2 = rng.choice(exponents)
        if kind == "sci_product":
            raw_m = _sci_work_mantissa(a * b)
            raw_e = e1 + e2
            result_m, result_e = _sci_normalize(raw_m, raw_e)
            result_text = _fmt_sci(result_m, result_e)
            question = f"Compute $({_fmt_sci(a, e1)})({_fmt_sci(b, e2)})$."
            steps = (
                _step(f"({a} {SCRATCH_TIMES} {b}) {SCRATCH_TIMES} 10^{{{_fmt_int(e1)} + {_fmt_int(e2)}}}", "group"),
                _step(f"m = {_fmt_decimal(raw_m)}, e = {_fmt_int(raw_e)}", "mantissa_exponent"),
                _step(f"raw = {_fmt_decimal(raw_m)} {SCRATCH_TIMES} 10^{_fmt_int(raw_e)}", "multiply"),
                _step(f"N = {result_text}", "normalize"),
            )
        elif kind == "sci_quotient":
            with localcontext() as ctx:
                ctx.prec = 50
                raw_m = _sci_work_mantissa(a / b)
            raw_e = e1 - e2
            result_m, result_e = _sci_normalize(raw_m, raw_e)
            result_text = _fmt_sci(result_m, result_e)
            question = f"Compute $({_fmt_sci(a, e1)}) {SCRATCH_DIV} ({_fmt_sci(b, e2)})$."
            steps = (
                _step(f"({a} {SCRATCH_DIV} {b}) {SCRATCH_TIMES} 10^{{{_fmt_int(e1)} - {_fmt_int(e2)}}}", "group"),
                _step(f"m = {_fmt_decimal(raw_m)}, e = {_fmt_int(raw_e)}", "mantissa_exponent"),
                _step(f"raw = {_fmt_decimal(raw_m)} {SCRATCH_TIMES} 10^{_fmt_int(raw_e)}", "divide"),
                _step(f"N = {result_text}", "normalize"),
            )
        else:
            power = rng.choice([2, 3, 4])
            with localcontext() as ctx:
                ctx.prec = 50
                raw_m = _sci_work_mantissa(a ** power)
            raw_e = e1 * power
            result_m, result_e = _sci_normalize(raw_m, raw_e)
            result_text = _fmt_sci(result_m, result_e)
            question = f"Compute $({_fmt_sci(a, e1)})^{_fmt_int(power)}$."
            steps = (
                _step(f"{a}^{_fmt_int(power)} {SCRATCH_TIMES} 10^{{{_fmt_int(e1)} {SCRATCH_TIMES} {_fmt_int(power)}}}", "power_rule"),
                _step(f"m = {_fmt_decimal(raw_m)}, e = {_fmt_int(raw_e)}", "mantissa_exponent"),
                _step(f"raw = {_fmt_decimal(raw_m)} {SCRATCH_TIMES} 10^{_fmt_int(raw_e)}", "power"),
                _step(f"N = {result_text}", "normalize"),
            )
        answer = result_text
        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=float(_sci_to_decimal(result_m, result_e)),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=kind,
        )


@GeneratorRegistry.register("significant_figures_6_22_2")
class SignificantFiguresGenerator(_ModelScaleBase):
    """6.22.2 — Measurement rounding by decimal places and significant figures."""

    @property
    def stage(self) -> str:
        return "6.22.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "measurement_add_sub",
            "measurement_add_boundary",
            "measurement_sub_decimal",
            "measurement_mul_div",
            "measurement_mul_boundary",
            "measurement_div_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        kind = problem_type if problem_type in self.problem_types else rng.choice(self.problem_types)
        if kind in {"measurement_add_sub", "measurement_add_boundary", "measurement_sub_decimal"}:
            return self._add_sub(rng, difficulty, kind)
        return self._mul_div(rng, difficulty, kind)

    def _add_sub(self, rng: random.Random, difficulty: float, problem_type: str = "measurement_add_sub") -> Problem:
        pairs = [
            ("2.45", "1.2"),
            ("9999.5", "0.5"),
            ("10000", "0.05"),
            ("99.95", "0.05"),
            ("123.456", "7.8"),
            ("0.099", "0.001"),
        ]
        if problem_type == "measurement_add_boundary":
            a_text, b_text = rng.choice([("9999.5", "0.5"), ("10000", "0.05"), ("99.95", "0.05")])
        elif problem_type == "measurement_sub_decimal":
            a_text, b_text = rng.choice([("100.0", "0.1"), ("10.00", "0.01")])
        else:
            a_text, b_text = rng.choice(pairs) if rng.random() < 0.65 else (f"{rng.randint(10, 999)}.{rng.randint(0, 999):03d}", f"{rng.randint(1, 99)}.{rng.randint(0, 9)}")
        subtract = (problem_type == "measurement_sub_decimal") or (rng.random() < 0.3 and Decimal(a_text) >= Decimal(b_text))
        a = _decimal_from_measurement(a_text)
        b = _decimal_from_measurement(b_text)
        raw = a - b if subtract else a + b
        places = min(_decimal_places(a_text), _decimal_places(b_text))
        rounded = raw.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
        op = SCRATCH_MINUS if subtract else SCRATCH_PLUS
        question = f"Compute ${a_text} {op} {b_text}$ with measurement rounding." if problem_type == "measurement_add_sub" else f"Round the measured result of ${a_text} {op} {b_text}$."
        steps = (
            _step(f"{a_text} {op} {b_text} = {_plain_decimal(raw)}", "exact"),
            _step(f"least decimal places = {_fmt_int(places)}", "rounding_rule"),
            _step(f"{_plain_decimal(raw)} {_rel(raw, rounded)} {_fmt_decimal(rounded, places)}", "round"),
        )
        return Problem(
            question_template=question,
            answer=_fmt_decimal(rounded, places),
            numeric_answer=float(rounded),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
        )

    def _mul_div(self, rng: random.Random, difficulty: float, problem_type: str = "measurement_mul_div") -> Problem:
        pairs = [
            ("2.50", "4.0"),
            ("9.99", "1.00"),
            ("99.5", "10.0"),
            ("1000", "3.00"),
            ("0.0250", "400"),
            ("6.45", "2.0"),
        ]
        if problem_type == "measurement_mul_boundary":
            a_text, b_text = rng.choice([("9.99", "1.00"), ("99.5", "10.0"), ("1000", "3.00")])
        elif problem_type == "measurement_div_boundary":
            a_text, b_text = rng.choice([("1000", "3.00"), ("9.99", "1.00")])
        else:
            a_text, b_text = rng.choice(pairs) if rng.random() < 0.65 else (f"{rng.randint(100, 999) / 100:.2f}", f"{rng.randint(10, 999) / 10:.1f}")
        divide = (problem_type == "measurement_div_boundary") or (rng.random() < 0.25 and Decimal(b_text) != 0)
        a = _decimal_from_measurement(a_text)
        b = _decimal_from_measurement(b_text)
        with localcontext() as ctx:
            ctx.prec = 40
            raw = a / b if divide else a * b
        sig = min(_sig_figs(a_text), _sig_figs(b_text))
        rounded = _round_sig_decimal(raw, sig)
        op = SCRATCH_DIV if divide else SCRATCH_TIMES
        rounded_text = _fmt_sig_decimal(rounded, sig)
        question = f"Compute ${a_text} {op} {b_text}$ to the correct significant figures." if problem_type == "measurement_mul_div" else f"Apply significant figures to ${a_text} {op} {b_text}$."
        # A quotient that does not terminate is shown to `sig` + 3 significant digits and
        # `…`, never as a 40-digit cut-off after `=`; the round line then says `≈` unless
        # the value is exact (Q-DSL W1, 2026-11-06).
        exact = _exact(a) / _exact(b) if divide else _exact(a) * _exact(b)
        raw_text = _plain_decimal(raw) if _exact(raw) == exact else _quotient_text(exact, sig + 3)
        steps = (
            _step(f"{a_text} {op} {b_text} = {raw_text}", "exact"),
            _step(f"least significant figures = {_fmt_int(sig)}", "rounding_rule"),
            _step(f"{raw_text} {_rel(exact, rounded)} {rounded_text}", "round"),
        )
        return Problem(
            question_template=question,
            answer=rounded_text,
            numeric_answer=float(rounded),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
        )


_PLACE_VALUE_MULTIPLICATION = PlaceValueMultiplicationStrategy()


def _math_wrap_steps(steps: tuple[ReasoningStep, ...]) -> tuple[ReasoningStep, ...]:
    """Keep reusable arithmetic traces valid for Stage 6 certification.

    The shared multiplication strategy emits carry masks as ``C:...`` because
    the early arithmetic curriculum predates the Stage 6 all-math trace
    contract.  Stage 6 requires every line to be wrapped in ``$...$``.
    """
    return tuple(
        ReasoningStep(
            content=step.content
            if step.content.startswith("$") and step.content.endswith("$")
            else f"${step.content}$",
            operation=step.operation,
        )
        for step in steps
    )


def _explicit_multiplication_steps(a: int, b: int) -> tuple[ReasoningStep, ...]:
    return _math_wrap_steps(
        _PLACE_VALUE_MULTIPLICATION.generate_steps({"a": a, "b": b, "result": a * b})
    )


def _exact_division_digit_steps(dividend: int, divisor: int) -> tuple[ReasoningStep, ...]:
    """Show exact long division without skipping zero quotient digits.

    **One operation per line, and no invisible operands** (rewritten 2026-08-12).

    The previous rendering fused a whole long-division step into a single line::

        1,794 = 3 × 465 + 399

    which reads as one equation but is three hidden operations: pick the
    quotient digit, multiply ``3 × 465``, then subtract. The product ``1,395``
    was never written, so the subtraction had an operand that appears nowhere in
    the trace -- a magic jump by the project's own definition.

    That cost real accuracy. On the d512 seed's certified holdout at step
    10.6M, the ``isolate`` line (a nine-digit subtraction with **both** operands
    printed) was right in 8 of 8 failing samples, while the first divergence was
    this hidden-operand subtraction in 7 of 8. The quotient digit was correct
    and only the remainder wrong. Per-line accuracy sat near 86.5%, and six
    such lines compound to the 0.42 holdout that prompted the rewrite.

    So each quotient digit now costs three lines, each with every operand
    visible::

        13,814,543 → 1,381        take_window   (leading digit group, once)
        4 × 317 = 1,268           trial_product
        1,381 − 1,268 = 113; Q = 4  divide_digit
        113 × 10 + 4 = 1,134      bring_down
        3 × 317 = 951             trial_product
        1,134 − 951 = 183; Q = 43 divide_digit

    ``take_window`` exists for the same reason as the rest: the leading window
    is a *prefix* of the dividend, so it is visible on the page without ever
    having been stated as a value, and the first subtraction would otherwise
    have an operand the trace never wrote. That one was found by the gate in
    ``test_long_division_never_subtracts_an_operand_it_did_not_write`` rather
    than by reading, which is the argument for having the gate.

    The running ``Q`` accumulator is kept: the model assembles it correctly
    today, and the failure was never in the assembly.

    **This is why the caller is capped at five-digit quotients.** Six digits
    need 577 tokens against a 512 ceiling that truncates from the right and so
    eats the answer block. Shrink the instance, not the derivation.
    """
    if dividend < 0 or divisor <= 0:
        raise ValueError("exact digit division requires dividend >= 0 and divisor > 0")
    quotient, expected_remainder = divmod(dividend, divisor)
    if expected_remainder != 0:
        raise ValueError(f"division is not exact: {dividend} / {divisor}")
    if dividend == 0:
        return (
            _step(f"0 {SCRATCH_TIMES} {_fmt_int(divisor)} = 0", "trial_product"),
            _step(f"0 {SCRATCH_MINUS} 0 = 0; Q = 0", "divide_digit"),
        )

    remainder = 0
    quotient_digits: list[str] = []
    steps: list[ReasoningStep] = []
    started = False
    for digit_text in str(dividend):
        digit = int(digit_text)
        previous_remainder = remainder
        current = previous_remainder * 10 + digit
        if not started and current < divisor:
            remainder = current
            continue

        quotient_digit, remainder = divmod(current, divisor)
        quotient_digits.append(str(quotient_digit))
        quotient_prefix = int("".join(quotient_digits))
        product = quotient_digit * divisor

        if not started:
            # The leading window is a PREFIX of the dividend, so it is visible
            # on the page without ever having been stated as a value of its
            # own. State it: the first subtraction otherwise has an operand the
            # trace never wrote, which is the same defect at smaller scale.
            steps.append(
                _step(
                    f"{_fmt_int(dividend)} {SCRATCH_ARROW} {_fmt_int(current)}",
                    "take_window",
                )
            )
        started = True

        if len(quotient_digits) > 1:
            # The leading window is already on the page as the previous
            # remainder; every later window has to be brought down explicitly.
            steps.append(
                _step(
                    f"{_fmt_int(previous_remainder)} {SCRATCH_TIMES} 10 + {digit} "
                    f"= {_fmt_int(current)}",
                    "bring_down",
                )
            )
        steps.append(
            _step(
                f"{quotient_digit} {SCRATCH_TIMES} {_fmt_int(divisor)} "
                f"= {_fmt_int(product)}",
                "trial_product",
            )
        )
        steps.append(
            _step(
                f"{_fmt_int(current)} {SCRATCH_MINUS} {_fmt_int(product)} "
                f"= {_fmt_int(remainder)}; Q = {_fmt_int(quotient_prefix)}",
                "divide_digit",
            )
        )

    assembled_quotient = int("".join(quotient_digits)) if quotient_digits else 0
    if remainder != 0 or assembled_quotient != quotient:
        raise RuntimeError(
            "digit-division trace failed its internal invariant: "
            f"{dividend} / {divisor} -> {assembled_quotient} remainder {remainder}"
        )
    return tuple(steps)


class _LargeArithmeticBase(_ModelScaleBase):
    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA


@GeneratorRegistry.register("large_formula_evaluation_6_22_3")
class LargeFormulaEvaluationGenerator(_LargeArithmeticBase):
    """6.22.3 — Five-digit by three-digit formula evaluation."""

    @property
    def stage(self) -> str:
        return "6.22.3"

    @property
    def problem_types(self) -> List[str]:
        return ["large_formula_eval"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        if rng.random() < 0.20:
            length = rng.randint(10_000, 99_999)
            width = rng.randint(100, 999)
            height = rng.randint(0, 2_000)
            edge_axis = rng.randrange(3)
            if edge_axis == 0:
                length = rng.choice([999, 1_000, 9_999, 10_000, 99_999])
            elif edge_axis == 1:
                width = rng.choice([1, 10, 99, 100, 999])
            else:
                height = rng.choice([0, 1, 10, 999, 1_000, 2_000])
        else:
            length = rng.randint(10_000, 99_999)
            width = rng.randint(100, 999)
            height = rng.randint(0, 2_000)
        result = length * width + height
        question = f"Evaluate $V = lw + h$ for $l={_fmt_int(length)}$, $w={_fmt_int(width)}$, $h={_fmt_int(height)}$."
        multiplication = _explicit_multiplication_steps(length, width)
        steps = [
            _step(f"V = {_fmt_int(length)} {SCRATCH_TIMES} {_fmt_int(width)} + {_fmt_int(height)}", "substitute"),
            *multiplication,
        ]
        if height != 0:
            steps.append(_step(f"V = {_fmt_int(length * width)} + {_fmt_int(height)}", "sum_setup"))
        steps.append(_step(f"V = {_fmt_int(result)}", "result"))
        return Problem(
            question_template=question,
            answer=_fmt_int(result),
            numeric_answer=float(result),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type="large_formula_eval",
        )


@GeneratorRegistry.register("large_quadratic_evaluation_6_22_4")
class LargeQuadraticEvaluationGenerator(_LargeArithmeticBase):
    """6.22.4 — Three-digit quadratic evaluation with explicit squaring."""

    @property
    def stage(self) -> str:
        return "6.22.4"

    @property
    def problem_types(self) -> List[str]:
        return ["large_quadratic_eval"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        n = rng.choice([9, 10, 99, 100, 999]) if rng.random() < 0.20 else rng.randint(100, 999)
        a = rng.choice([1, 2, 3, 5, 10])
        b = rng.choice([-100, -10, -1, 0, 1, 10, 100])
        c = 0 if rng.random() < 0.05 else rng.choice([-1, 1]) * rng.randint(1_000, 100_000)
        result = a * n * n + b * n + c
        var = rng.choice(list("xntk"))
        expr = _quadratic_leading_term(a, var)
        var_term = _signed_var_term(b, var)
        if var_term:
            expr += f" {var_term}"
        if c != 0:
            expr += f" {_signed_term(c)}"
        question = f"Evaluate $f({var}) = {expr}$ at ${var}={_fmt_int(n)}$."
        square = _explicit_multiplication_steps(n, n)
        substituted = _scaled_square_term(a, n)
        if b != 0:
            substituted += f" {_signed_var_term(b, f'({_fmt_int(n)})')}"
        if c != 0:
            substituted += f" {_signed_term(c)}"
        steps = [
            _step(f"f({_fmt_int(n)}) = {substituted}", "substitute"),
            *square,
        ]
        if a != 1:
            steps.append(
                _step(
                    f"{_fmt_int(a)} {SCRATCH_TIMES} {_fmt_int(n * n)} = {_fmt_int(a * n * n)}",
                    "multiply",
                )
            )
        if b != 0:
            steps.append(_step(f"{_scaled_linear_term(b, n)} = {_signed_int(b * n)}", "multiply"))
        evaluated = _signed_int(a * n * n)
        if b != 0:
            evaluated += f" {_signed_term(b * n)}"
        if c != 0:
            evaluated += f" {_signed_term(c)}"
        if b != 0 or c != 0:
            evaluated += f" = {_signed_int(result)}"
        steps.append(_step(f"f({_fmt_int(n)}) = {evaluated}", "sum"))
        return Problem(
            question_template=question,
            answer=_signed_int(result),
            numeric_answer=float(result),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type="large_quadratic_eval",
        )


#: Largest solution 6.22.5 may draw. **A token-budget constant, not a taste
#: call.** ``_exact_division_digit_steps`` spends three lines per quotient
#: digit so that no operand is invisible; measured on the real format path
#: (starcoder2 + the 17 special tokens, 400 draws) a five-digit quotient peaks
#: at 500 of the 512 ceiling and a six-digit one at 577. Truncation is
#: right-side, so an overrun eats ``<|A|>`` outright. Raising this without
#: re-measuring ships answerless samples.
_LARGE_LINEAR_MAX_SOLUTION = 99_999


@GeneratorRegistry.register("large_linear_equations_6_22_5")
class LargeLinearEquationGenerator(_LargeArithmeticBase):
    """6.22.5 — Five-digit solutions with explicit exact long division."""

    @property
    def stage(self) -> str:
        return "6.22.5"

    @property
    def problem_types(self) -> List[str]:
        return ["large_linear"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        if rng.random() < 0.20:
            x = rng.randint(10_000, _LARGE_LINEAR_MAX_SOLUTION)
            a = rng.randint(100, 999)
            b = rng.choice([-1, 1]) * rng.randint(1_000, 999_999)
            edge_axis = rng.randrange(3)
            if edge_axis == 0:
                x = rng.choice([0, 1, 999, 1_000, 9_999, 10_000, 99_999])
            elif edge_axis == 1:
                a = rng.choice([1, 2, 9, 10, 99, 100, 999])
            else:
                b = rng.choice([0, 1, -1, 999, -999, 1_000, -1_000, 999_999, -999_999])
        else:
            x = rng.randint(10_000, _LARGE_LINEAR_MAX_SOLUTION)
            a = rng.randint(100, 999)
            b = rng.choice([-1, 1]) * rng.randint(1_000, 999_999)
        product = a * x
        c = product + b
        var = rng.choice(list("xyznt"))
        question = f"Solve ${_linear_expr(a, var, b)} = {_signed_int(c)}$."
        division = _exact_division_digit_steps(product, a)
        variable_term = _linear_expr(a, var, 0)
        steps = [_step(f"{_linear_expr(a, var, b)} = {_signed_int(c)}", "start")]
        if b != 0:
            steps.extend(
                [
                    _step(f"{variable_term} = {_signed_int(c)} {_signed_term(-b)}", "isolate"),
                    _step(f"{variable_term} = {_fmt_int(product)}", "subtract"),
                ]
            )
        steps.extend(
            [
                _step(f"{var} = {_fmt_int(product)} {SCRATCH_DIV} {_fmt_int(a)}", "divide"),
                *division,
                _step(f"{var} = {_fmt_int(x)}", "result"),
            ]
        )
        return Problem(
            question_template=question,
            answer=_fmt_int(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type="large_linear",
        )
