"""Stages 69 and 70 exact optimization-theory generators.

Rebuilt 2026-07-25 against the three defect classes in
``scratchpad/trace_quality_brief.md``:

**1. Values the trace never computes.** Every stage here used to state a
formula and its result on one line (``g_0=2a(x_0-h)=4``, ``A^T A=2``,
``E[V_next]=0``) with the substitution and the arithmetic both invisible, and
69.7 emitted ``J_0=9/2; J_1=9/8; Delta=27/8`` -- three values, no derivation
for any of them. 69.4 named a residual ``r`` in ``A^T r=0`` that no line ever
built. Every derivation now shows the substituted operands and then their
value, and intermediates are kept INTEGER where an integer identity exists
(69.4 scales the residual by ``A^T A`` so the orthogonality check is whole
numbers, the same trick 37.5 uses for covariance).

**2. Two spellings of minus.** ``_fmt`` emitted ASCII ``-`` while the band's
sibling files emit U+2212, so a single trace carried both. ``_fmt`` now
delegates to ``trace_notation.num`` and every rendered number in this file --
trace body, answer, and the question surface -- uses one glyph. ``_paren`` and
``_pow_base`` keep a negative or fractional operand from fusing with its
neighbour (``1·-2``, ``131/9²``).

**3. Fixed pools.** 69.1-69.6 and 70.2 had NO randomness at all: the default
draw picked one of 4-5 fully hardcoded parameter sets, so 600 draws produced
~28 questions and 4 answers. Each stage now has a ``_draw_*`` that samples
fresh parameters, wired through the ``_RANDOM_DEFAULT_GENERATORS`` mechanism
that 69.7/70.1/70.4/70.5/70.6 already used (explicit ``problem_type=`` keeps
the legacy per-case instance; only the default/training draw is widened).

Two stages needed their MATHEMATICS changed, not just their sampling:

* **69.2** minimised ``a(x-r)²``. Newton's method lands on the minimiser of a
  quadratic in exactly one step, so the answer was always ``x_1=r`` -- a value
  printed verbatim in the question. Widening the draw would have produced a
  100% answer leak. It now minimises a cubic ``ax³+px²+qx``, where the Newton
  step is a genuine rational update and the ``H_0=0`` rejection branch (the
  inflection point) survives naturally.
* **70.3** answered ``pi_new={a}`` -- one of exactly three action sets, so 438
  distinct questions collapsed onto 3 answers. It now states the incumbent
  policy ``pi_old`` (which the ``dominated_old`` case name always implied but
  the question never contained) and answers with the greedy action set AND the
  advantage ``A=max Q − Q(pi_old)``, which is the quantity the policy
  improvement theorem is about and which varies over the full numeric range.

Every builder is shared between the legacy per-case path and the random draw
path (``_build_x`` renders, ``_b_x`` picks the canned parameters, ``_draw_x``
samples them), so the two paths cannot drift.
"""

from __future__ import annotations

import random
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_notation import num as _num, paren as _paren, signed as _signed

__all__: list[str] = []


def _q(value: int | str | Fraction) -> Fraction:
    return value if isinstance(value, Fraction) else Fraction(value)


def _fmt(value: Fraction | int | str) -> str:
    """Display formatting: canonical U+2212 minus, for traces, answers, surfaces.

    Delegates to ``trace_notation.num`` so this file cannot drift from the
    sibling renderers. Strings pass through untouched (rejection markers and
    already-rendered fragments).
    """
    if isinstance(value, str):
        return value
    return _num(_q(value))


def _pow_base(value: Fraction | int) -> str:
    """Render an operand that is about to be raised to a power.

    ``f"{v}²"`` with a fraction produces ``131/9²``, which reads as 131/81, and
    with a negative produces ``-4²``, which reads as −16. Anything that is not
    a non-negative integer gets parentheses.
    """
    v = _q(value)
    return _fmt(v) if (v.denominator == 1 and v >= 0) else f"({_fmt(v)})"


def _sum_of(values: Sequence[Fraction | int]) -> str:
    """``48−24+2`` -- a sum whose terms carry their own sign."""
    if not values:
        return "0"
    out = _fmt(values[0])
    for value in values[1:]:
        out += _signed(_q(value))
    return out


def _div_operand(value: Fraction | int) -> str:
    """Render an operand of an explicit division.

    ``f"{g}/{h}"`` with fractional operands produces ``−117/16/7/2``, which is
    not a quotient of two numbers but four numbers and three slashes. Anything
    that is not a non-negative integer gets parentheses, and the division
    itself is written with ``÷`` so it reads as an operation rather than as
    fraction notation.
    """
    v = _q(value)
    return _fmt(v) if (v.denominator == 1 and v >= 0) else f"({_fmt(v)})"


def _prod(*factors: Fraction | int) -> str:
    """``2·(−3)·4`` -- a product whose negative operands stay parenthesised."""
    return "·".join(_paren(_q(f)) for f in factors)


def _vec(values: Iterable[Fraction | int]) -> str:
    return "(" + ",".join(_fmt(value) for value in values) + ")"


def _set(values: tuple[str, ...]) -> str:
    return "{" + ",".join(values) + "}"


def _brace(values: Iterable[Fraction | int]) -> str:
    return "{" + ",".join(_fmt(v) for v in values) + "}"


def _wrap(prefix: str, payload: str) -> ReasoningStep:
    return ReasoningStep(content=f"${payload}$", operation=prefix)


def _case_from_problem_type(spec: "_Spec", problem_type: Optional[str]) -> tuple[str, str]:
    selected = problem_type or spec.problem_type
    if selected == spec.problem_type:
        return selected, "standard"
    prefix = spec.problem_type + "_"
    if selected.startswith(prefix):
        case = selected.removeprefix(prefix)
        if case in spec.cases:
            return selected, case
    raise ValueError(f"unsupported problem_type {selected!r}; expected one of {spec.problem_types!r}")


def _question(title: str, selected: str, rng: random.Random, surface: str) -> str:
    templates = (
        "{title}: compute the exact optimization atom for {surface}.",
        "Use exact rational arithmetic for {title}; data {surface}.",
        "Return the canonical {title} value from {surface}.",
        "{title} ledger with {surface}: give the exact answer.",
        "Resolve {title} over the stated finite symbolic data {surface}.",
        "Compute {title}; keep the arithmetic exact for {surface}.",
    )
    if selected.endswith(("singular", "invalid_probability", "zero_hessian", "rank_zero", "log_zero")):
        templates = (
            "{title}: test the exact rejection gate for {surface}.",
            "Return the rejection certificate for {title}; data {surface}.",
            "Audit the boundary gate in {title} using {surface}.",
            "{title} edge ledger with {surface}: give the exact conclusion.",
        )
    return rng.choice(templates).format(title=title, surface=surface)


@dataclass(frozen=True, slots=True)
class _Built:
    surface: str
    checks: tuple[str, ...]
    answer: str


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    problem_type: str
    check_id: str
    cases: tuple[str, ...]
    builder: Callable[[str], _Built]

    @property
    def problem_types(self) -> tuple[str, ...]:
        return (self.problem_type, *(f"{self.problem_type}_{case}" for case in self.cases if case != "standard"))


class _OptimizationBase(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA if self._spec.stage.startswith("69.") else Domain.COMBINATORICS

    @property
    def problem_types(self) -> list[str]:
        return list(self._spec.problem_types)

    def generate_reasoning(self, problem_data):
        return ()

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 1.0,
        *,
        max_digits=None,
        min_digits=None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = problem_type or rng.choice(self.problem_types)
        emitted_type, case = _case_from_problem_type(self._spec, selected)
        built = self._spec.builder(case)
        steps = (
            _wrap("given", built.surface),
            *(_wrap("check", line) for line in built.checks),
            _wrap("answer", built.answer),
        )
        return Problem(
            question_template=_question(self._spec.title, emitted_type, rng, built.surface),
            steps=steps,
            answer=built.answer,
            stage=self._spec.stage,
            domain=self.domain,
            problem_type=emitted_type,
            difficulty=difficulty,
            symbolic_answer=built.answer,
        )


# ===========================================================================
# 69.1 -- gradient descent on f=a(x−h)²
# ===========================================================================


def _build_gradient_descent(a: Fraction, h: Fraction, x0: Fraction, eta: Fraction) -> _Built:
    d0 = x0 - h
    grad = 2 * a * d0
    step = eta * grad
    x1 = x0 - step
    d1 = x1 - h
    f0 = a * d0 ** 2
    f1 = a * d1 ** 2
    descends = f1 <= f0
    return _Built(
        surface=f"f=a(x−h)²; a={_fmt(a)}; h={_fmt(h)}; x_0={_fmt(x0)}; eta={_fmt(eta)}",
        checks=(
            f"x_0−h={_fmt(x0)}−{_paren(h)}={_fmt(d0)}",
            f"g_0=2a(x_0−h)={_prod(2, a, d0)}={_fmt(grad)}",
            f"x_1=x_0−eta·g_0={_fmt(x0)}−{_prod(eta, grad)}={_fmt(x0)}−{_paren(step)}={_fmt(x1)}",
            f"f(x_0)=a(x_0−h)²={_paren(a)}·{_pow_base(d0)}²={_fmt(f0)}",
            f"x_1−h={_fmt(x1)}−{_paren(h)}={_fmt(d1)}; "
            f"f(x_1)={_paren(a)}·{_pow_base(d1)}²={_fmt(f1)}",
            f"f(x_1)={_fmt(f1)}{'≤' if descends else '>'}{_fmt(f0)}=f(x_0) {'✓' if descends else '✗'}",
        ),
        answer=f"x_1={_fmt(x1)}",
    )


def _b_gradient_descent(case: str) -> _Built:
    if case == "zero_step":
        params = (Fraction(1), Fraction(3), Fraction(5), Fraction(0))
    elif case == "large_step":
        params = (Fraction(1), Fraction(3), Fraction(5), Fraction(3, 2))
    elif case == "one_step":
        params = (Fraction(2), Fraction(-1), Fraction(3), Fraction(1, 4))
    elif case == "negative_start":
        params = (Fraction(1), Fraction(1), Fraction(-2), Fraction(1, 4))
    else:
        params = (Fraction(1), Fraction(3), Fraction(5), Fraction(1, 2))
    return _build_gradient_descent(*params)


_GD_A = (Fraction(1), Fraction(1), Fraction(2), Fraction(3), Fraction(1, 2), Fraction(3, 2))
_GD_ETA = (
    Fraction(1, 4), Fraction(1, 3), Fraction(1, 2), Fraction(2, 3),
    Fraction(3, 4), Fraction(1), Fraction(4, 3), Fraction(3, 2),
)


def _draw_gradient_descent(rng: random.Random) -> tuple[_Built, str]:
    a = rng.choice(_GD_A)
    h = Fraction(rng.randint(-5, 5))
    x0 = Fraction(rng.randint(-6, 6))
    # eta=0 is a genuine edge (the update is a no-op) but a degenerate one:
    # kept a minority rather than deleted, per the brief's rule on degenerate
    # branches.
    eta = Fraction(0) if rng.random() < 1 / 10 else rng.choice(_GD_ETA)
    built = _build_gradient_descent(a, h, x0, eta)
    d0 = x0 - h
    x1 = x0 - eta * 2 * a * d0
    if eta == 0:
        case = "zero_step"
    elif a * (x1 - h) ** 2 > a * d0 ** 2:
        case = "large_step"
    elif x1 == h:
        case = "one_step"
    elif x0 < 0:
        case = "negative_start"
    else:
        case = ""
    return built, "stage69_gradient_descent" + (f"_{case}" if case else "")


# ===========================================================================
# 69.2 -- Newton update on f=ax³+px²+qx
# ===========================================================================


def _build_newton(a: Fraction, p: Fraction, q: Fraction, x0: Fraction) -> _Built:
    surface = f"f=ax³+px²+qx; a={_fmt(a)}; p={_fmt(p)}; q={_fmt(q)}; x_0={_fmt(x0)}"
    x0sq = x0 ** 2
    t1, t2 = 3 * a * x0sq, 2 * p * x0
    g0 = t1 + t2 + q
    u1, u2 = 6 * a * x0, 2 * p
    h0 = u1 + u2
    sq_line = f"x_0²={_pow_base(x0)}²={_fmt(x0sq)}"
    g_line = (
        f"g_0=3a·x_0²+2p·x_0+q={_prod(3, a, x0sq)}+{_prod(2, p, x0)}+{_paren(q)}"
        f"={_sum_of([t1, t2, q])}={_fmt(g0)}"
    )
    h_line = f"H_0=6a·x_0+2p={_prod(6, a, x0)}+{_prod(2, p)}={_sum_of([u1, u2])}={_fmt(h0)}"
    if h0 == 0:
        return _Built(
            surface=surface,
            checks=(sq_line, g_line, h_line, "H_0=0 ✗"),
            answer="rejected:H_0=0",
        )
    ratio = g0 / h0
    ratio_line = f"g_0÷H_0={_div_operand(g0)}÷{_div_operand(h0)}={_fmt(ratio)}"
    return _Built(
        surface=surface,
        checks=(
            sq_line,
            g_line,
            h_line,
            ratio_line,
            f"x_1=x_0−g_0÷H_0={_fmt(x0)}−{_paren(ratio)}={_fmt(x0 - ratio)}",
            # Independent identity: the Newton step is DEFINED by
            # H_0·(x_0−x_1)=g_0. A mis-divided ratio fails it.
            f"H_0·(x_0−x_1)={_prod(h0, ratio)}={_fmt(h0 * ratio)}=g_0 ✓",
        ),
        answer=f"x_1={_fmt(x0 - ratio)}",
    )


def _b_newton(case: str) -> _Built:
    if case == "zero_hessian":
        # 6a·x_0+2p=0 at x_0=2, a=1, p=−6: the inflection point of the cubic.
        return _build_newton(Fraction(1), Fraction(-6), Fraction(1), Fraction(2))
    if case == "flat_cubic":
        return _build_newton(Fraction(1), Fraction(0), Fraction(0), Fraction(0))
    if case == "scaled":
        return _build_newton(Fraction(3), Fraction(-1), Fraction(2), Fraction(2))
    if case == "rational_start":
        return _build_newton(Fraction(1), Fraction(1), Fraction(-1), Fraction(1, 2))
    return _build_newton(Fraction(1), Fraction(-3), Fraction(2), Fraction(4))


def _draw_newton(rng: random.Random) -> tuple[_Built, str]:
    roll = rng.random()
    if roll < 1 / 12:  # H_0=0 -- the inflection point, Newton undefined
        a = Fraction(rng.choice((1, 1, 2, 3)))
        x0 = Fraction(rng.randint(-5, 5))
        p = -3 * a * x0
        q = Fraction(rng.randint(-8, 8))
        built = _build_newton(a, p, q, x0)
        return built, "stage69_newton_zero_hessian"
    if roll < 1 / 8:  # g_0=H_0=0 at the flat point of a pure cubic
        a = Fraction(rng.choice((1, 2, 3)))
        built = _build_newton(a, Fraction(0), Fraction(0), Fraction(0))
        return built, "stage69_newton_flat_cubic"
    rational_start = rng.random() < 1 / 6
    while True:
        a = Fraction(rng.choice((1, 1, 1, 2, 3)))
        x0 = Fraction(rng.randint(-5, 5), rng.choice((2, 2, 4))) if rational_start \
            else Fraction(rng.randint(-6, 6))
        p = Fraction(rng.randint(-8, 8))
        q = Fraction(rng.randint(-9, 9))
        # H_0>0 is the descent regime -- the Newton step of a MINIMISATION.
        # It also keeps the quotient line free of a parenthesised negative
        # denominator (`38/(−22)`), which is neither readable nor recognisable
        # as the reduction it is. H_0=0 stays available as the rejection gate.
        if 6 * a * x0 + 2 * p > 0:
            break
    built = _build_newton(a, p, q, x0)
    if rational_start:
        case = "rational_start"
    elif a != 1:
        case = "scaled"
    else:
        case = ""
    return built, "stage69_newton" + (f"_{case}" if case else "")


# ===========================================================================
# 69.3 -- conditioning of a symmetric 2x2 Hessian
# ===========================================================================
#
# The old stage handed the model H=diag(l1,l2) and then "derived" kappa from
# eigenvalues it had just been given; its one non-diagonal case
# (H=[[3,1],[1,3]]) ASSERTED lambda=(2,4) with no characteristic polynomial
# anywhere. Both eigenvalues are now computed from tr and det through the
# discriminant, and the draw guarantees a perfect-square discriminant so they
# stay exact rationals:
#
#   Delta = tr²−4det = (a−d)²+4b²
#
# is a perfect square exactly when (|a−d|, 2|b|) are the legs of a Pythagorean
# triple -- which includes the two degenerate legs b=0 (diagonal) and a=d.

# Pythagorean triples with an EVEN second leg, so b=v/2 is an integer.
_PYTHAG = ((3, 4, 5), (5, 12, 13), (15, 8, 17), (7, 24, 25), (21, 20, 29))


def _build_conditioning(a: Fraction, b: Fraction, d: Fraction) -> _Built:
    tr = a + d
    det = a * d - b * b
    disc = tr * tr - 4 * det
    root = Fraction(_isqrt_exact(disc))
    lmin = (tr - root) / 2
    lmax = (tr + root) / 2
    surface = f"H=[[{_fmt(a)},{_fmt(b)}],[{_fmt(b)},{_fmt(d)}]]"
    common = (
        f"tr=a+d={_fmt(a)}{_signed(d)}={_fmt(tr)}; "
        f"det=ad−b²={_prod(a, d)}−{_pow_base(b)}²={_fmt(a * d)}−{_fmt(b * b)}={_fmt(det)}; "
        f"Δ=tr²−4det={_pow_base(tr)}²−4·{_paren(det)}={_fmt(tr * tr)}−{_fmt(4 * det)}={_fmt(disc)}; "
        f"√Δ={_fmt(root)}",
        f"lambda_min=(tr−√Δ)/2=({_fmt(tr)}−{_fmt(root)})/2={_fmt(lmin)}; "
        f"lambda_max=(tr+√Δ)/2=({_fmt(tr)}+{_fmt(root)})/2={_fmt(lmax)}",
        # Vieta on the characteristic polynomial: an independent identity that
        # a mis-taken square root fails.
        f"lambda_min+lambda_max={_fmt(lmin)}{_signed(lmax)}={_fmt(tr)}=tr ✓; "
        f"lambda_min·lambda_max={_prod(lmin, lmax)}={_fmt(det)}=det ✓",
    )
    if lmin == 0:
        return _Built(
            surface=surface,
            checks=(*common, "lambda_min=0 → kappa=lambda_max/0 ✗"),
            answer="rejected:lambda_min=0",
        )
    kappa = lmax / lmin
    eta_max = 2 / lmax
    # `÷`, not `/`: written as a fraction, `kappa=7/3` is a value DISPLAYED,
    # and both this repo's magic-step detector and the DSL's groundedness rule
    # read `/` as fraction notation rather than as a division being performed.
    # It is a division, so it gets the division glyph.
    kappa_raw = f"{_div_operand(lmax)}÷{_div_operand(lmin)}"
    eta_raw = f"2÷{_div_operand(lmax)}"
    return _Built(
        surface=surface,
        checks=(
            *common,
            f"kappa=lambda_max÷lambda_min={kappa_raw}"
            + ("" if kappa_raw == _fmt(kappa) else f"={_fmt(kappa)}"),
            # The quotient is verified by multiplying back. Without it the
            # condition number's only appearance is `kappa=7/3`, where `/` is
            # fraction notation and no line shows a division being performed.
            f"kappa·lambda_min={_prod(kappa, lmin)}={_fmt(lmax)}=lambda_max ✓",
            f"0<eta<2÷lambda_max={eta_raw}"
            + ("" if eta_raw == _fmt(eta_max) else f"={_fmt(eta_max)}"),
        ),
        answer=f"kappa={_fmt(kappa)}",
    )


def _isqrt_exact(value: Fraction) -> int:
    """Exact integer square root; the draw guarantees a perfect square."""
    n = int(value)
    if n != value or n < 0:
        raise ValueError(f"discriminant {value} is not a non-negative integer")
    root = int(round(n ** 0.5))
    while root * root > n:
        root -= 1
    while (root + 1) * (root + 1) <= n:
        root += 1
    if root * root != n:
        raise ValueError(f"discriminant {n} is not a perfect square")
    return root


def _b_conditioning(case: str) -> _Built:
    if case == "singular":
        return _build_conditioning(Fraction(0), Fraction(0), Fraction(4))
    if case == "isotropic":
        return _build_conditioning(Fraction(3), Fraction(0), Fraction(3))
    if case == "coupled_2x2":
        return _build_conditioning(Fraction(3), Fraction(1), Fraction(3))
    if case == "wide":
        return _build_conditioning(Fraction(1), Fraction(0), Fraction(12))
    return _build_conditioning(Fraction(2), Fraction(0), Fraction(8))


def _draw_conditioning(rng: random.Random) -> tuple[_Built, str]:
    roll = rng.random()
    if roll < 1 / 8:
        # det=0 with integer eigenvalues: a=s², d=t², b=±st.
        s, t = rng.randint(1, 4), rng.randint(1, 4)
        sign = rng.choice((1, -1))
        a, b, d = Fraction(s * s), Fraction(sign * s * t), Fraction(t * t)
    elif roll < 1 / 4:
        m = Fraction(rng.randint(1, 12))
        a, b, d = m, Fraction(0), m  # isotropic
    elif roll < 1 / 2:
        # lambda_min=1 would make kappa=lambda_max, i.e. a matrix entry copied
        # verbatim out of the question, so the smaller eigenvalue starts at 2.
        lo, hi = sorted(rng.sample(range(2, 15), 2))
        a, b, d = Fraction(lo), Fraction(0), Fraction(hi)  # diagonal, distinct
    elif roll < 3 / 4:
        m = rng.randint(2, 12)
        c = rng.randint(1, m - 1) * rng.choice((1, -1))
        a, b, d = Fraction(m), Fraction(c), Fraction(m)  # a=d, coupled
    else:
        u, v, w = rng.choice(_PYTHAG)
        low = (w - u) // 2 + 1
        d_int = low + rng.randint(0, 6)
        a_int = d_int + u
        if rng.random() < 0.5:
            a_int, d_int = d_int, a_int
        a, b, d = Fraction(a_int), Fraction(rng.choice((1, -1)) * v // 2), Fraction(d_int)
    built = _build_conditioning(a, b, d)
    if built.answer.startswith("rejected"):
        case = "singular"
    else:
        kappa = Fraction(built.answer.removeprefix("kappa=").replace("−", "-"))
        if kappa == 1:
            case = "isotropic"
        elif kappa >= 8:
            case = "wide"
        elif b != 0:
            case = "coupled_2x2"
        else:
            case = ""
    return built, "stage69_conditioning" + (f"_{case}" if case else "")


# ===========================================================================
# 69.4 -- least squares via the normal equation
# ===========================================================================


def _build_least_squares(a: tuple[Fraction, ...], b: tuple[Fraction, ...]) -> _Built:
    surface = f"A={_vec(a)}; b={_vec(b)}"
    ata = sum((ai * ai for ai in a), Fraction(0))
    atb = sum((ai * bi for ai, bi in zip(a, b, strict=True)), Fraction(0))
    ata_line = (
        f"A^T A={'+'.join(f'{_pow_base(ai)}²' for ai in a)}"
        f"={_sum_of([ai * ai for ai in a])}={_fmt(ata)}"
    )
    if ata == 0:
        return _Built(
            surface=surface,
            checks=(ata_line, "A^T A=0 → rank_zero ✗"),
            answer="rejected:rank_zero",
        )
    atb_line = (
        f"A^T b={'+'.join(_prod(ai, bi) for ai, bi in zip(a, b, strict=True))}"
        f"={_sum_of([ai * bi for ai, bi in zip(a, b, strict=True)])}={_fmt(atb)}"
    )
    xhat = atb / ata
    raw = f"{_fmt(atb)}/{_fmt(ata)}"
    xhat_line = f"x_hat=(A^T b)/(A^T A)={raw}" + ("" if raw == _fmt(xhat) else f"={_fmt(xhat)}")
    # The residual r=b−x_hat·A is rational, but S·r with S=A^T A is INTEGER
    # whenever A and b are (S·r = S·b − (A^T b)·A). Scaling it keeps the
    # orthogonality check in whole numbers -- the same integer-identity move
    # 37.5 uses -- and materialises the residual the old trace only named.
    scaled_r = tuple(ata * bi - atb * ai for ai, bi in zip(a, b, strict=True))
    r_line = (
        f"{_fmt(ata)}r=({','.join(f'{_prod(ata, bi)}−{_prod(atb, ai)}' for ai, bi in zip(a, b, strict=True))})"
        f"={_vec(scaled_r)}"
    )
    orth_terms = [ai * ri for ai, ri in zip(a, scaled_r, strict=True)]
    orth_line = (
        f"A^T({_fmt(ata)}r)={'+'.join(_prod(ai, ri) for ai, ri in zip(a, scaled_r, strict=True))}"
        f"={_sum_of(orth_terms)}={_fmt(sum(orth_terms, Fraction(0)))} ✓"
    )
    return _Built(
        surface=surface,
        checks=(ata_line, atb_line, xhat_line, r_line, orth_line),
        answer=f"x_hat={_fmt(xhat)}",
    )


def _b_least_squares(case: str) -> _Built:
    if case == "rank_zero":
        return _build_least_squares((Fraction(0), Fraction(0)), (Fraction(1), Fraction(2)))
    if case == "constant_fit":
        return _build_least_squares(
            (Fraction(1), Fraction(1), Fraction(1)), (Fraction(2), Fraction(2), Fraction(2))
        )
    if case == "signed":
        return _build_least_squares((Fraction(-1), Fraction(1)), (Fraction(3), Fraction(5)))
    if case == "wide":
        return _build_least_squares(
            (Fraction(2), Fraction(4), Fraction(6)), (Fraction(1), Fraction(3), Fraction(5))
        )
    return _build_least_squares(
        (Fraction(1), Fraction(2), Fraction(3)), (Fraction(1), Fraction(2), Fraction(2))
    )


def _draw_least_squares(rng: random.Random) -> tuple[_Built, str]:
    n = rng.choice((2, 2, 3, 3, 3))
    if rng.random() < 1 / 10:
        a = tuple(Fraction(0) for _ in range(n))
        b = tuple(Fraction(rng.randint(-6, 8)) for _ in range(n))
        return _build_least_squares(a, b), "stage69_least_squares_rank_zero"
    while True:
        a = tuple(Fraction(rng.randint(-5, 6)) for _ in range(n))
        if any(ai != 0 for ai in a):
            break
    b = tuple(Fraction(rng.randint(-6, 8)) for _ in range(n))
    built = _build_least_squares(a, b)
    if len(set(a)) == 1 and len(set(b)) == 1:
        case = "constant_fit"
    elif any(ai < 0 for ai in a):
        case = "signed"
    elif n == 3:
        case = "wide"
    else:
        case = ""
    return built, "stage69_least_squares" + (f"_{case}" if case else "")


# ===========================================================================
# 69.5 -- logistic gradient and cross-entropy
# ===========================================================================
#
# CE was emitted as the SYMBOL `log(4)` -- an unevaluated natural log whose
# argument 1/p was never derived -- so the stage had 5 possible answers and
# taught no arithmetic on its second component. Probabilities are now dyadic
# and CE is measured in BITS, exactly as bands 37.2-37.4 already do, so
# CE=−log₂(p_y) is a whole number the trace can verify by exponentiating back.


def _build_logistic(x: Fraction, y: Fraction, p: Fraction) -> _Built:
    surface = f"x={_fmt(x)}; y={_fmt(y)}; p={_fmt(p)}"
    py = p if y == 1 else 1 - p
    diff = p - y
    grad = diff * x
    py_line = (
        f"p_y=p={_fmt(p)}" if y == 1
        else f"p_y=1−p=1−{_paren(p)}={_fmt(py)}"
    )
    if py == 0:
        return _Built(
            surface=surface,
            checks=(py_line, "p_y=0 → log(0) ✗"),
            answer="rejected:log(0)",
        )
    bits = 0
    probe = py
    while probe != 1:
        probe *= 2
        bits += 1
    return _Built(
        surface=surface,
        checks=(
            f"p−y={_fmt(p)}−{_paren(y)}={_fmt(diff)}",
            f"grad=(p−y)·x={_prod(diff, x)}={_fmt(grad)}",
            py_line,
            f"CE=−log₂(p_y)=−log₂({_fmt(py)})={_fmt(bits)}",
            # Exponentiating back is an independent recomputation: it fails if
            # the bit count is wrong.
            f"2^(−CE)=2^(−{_fmt(bits)})={_fmt(py)}=p_y ✓",
        ),
        answer=f"grad={_fmt(grad)},CE={_fmt(bits)}",
    )


def _b_logistic(case: str) -> _Built:
    if case == "log_zero":
        return _build_logistic(Fraction(2), Fraction(1), Fraction(0))
    if case == "label_zero":
        return _build_logistic(Fraction(-2), Fraction(0), Fraction(3, 4))
    if case == "perfect":
        return _build_logistic(Fraction(5), Fraction(1), Fraction(1))
    if case == "half_prob":
        return _build_logistic(Fraction(4), Fraction(1), Fraction(1, 2))
    return _build_logistic(Fraction(3), Fraction(1), Fraction(1, 4))


def _draw_logistic(rng: random.Random) -> tuple[_Built, str]:
    y = Fraction(rng.randint(0, 1))
    # |x|=1 makes grad=(p−y)·x a signed COPY of a value already in the
    # question, so half the answer would be readable without any arithmetic.
    x = Fraction(rng.choice([v for v in range(-8, 9) if abs(v) > 1]))
    roll = rng.random()
    if roll < 1 / 12:  # p_y=0: the label the model assigned zero mass
        p = Fraction(1 - int(y))
        built = _build_logistic(x, y, p)
        return built, "stage69_logistic_ce_log_zero"
    if roll < 1 / 6:  # p_y=1: a perfectly confident, correct prediction
        p = Fraction(int(y))
        return _build_logistic(x, y, p), "stage69_logistic_ce_perfect"
    bits = rng.randint(1, 6)
    py = Fraction(1, 2 ** bits)
    p = py if y == 1 else 1 - py
    built = _build_logistic(x, y, p)
    if bits == 1:
        case = "half_prob"
    elif y == 0:
        case = "label_zero"
    else:
        case = ""
    return built, "stage69_logistic_ce" + (f"_{case}" if case else "")


# ===========================================================================
# 69.6 -- ridge and L1 closed forms
# ===========================================================================


def _build_ridge(y: Fraction, lam: Fraction) -> _Built:
    denom = 1 + lam
    w = y / denom
    raw = f"{_fmt(y)}/{_fmt(denom)}"
    return _Built(
        surface=f"L=(w−y)²+lambda·w²; y={_fmt(y)}; lambda={_fmt(lam)}",
        checks=(
            "dL/dw=2(w−y)+2·lambda·w=2(1+lambda)w−2y",
            f"1+lambda=1+{_paren(lam)}={_fmt(denom)}",
            f"w_star=y/(1+lambda)={raw}" + ("" if raw == _fmt(w) else f"={_fmt(w)}"),
            # Stationarity: substituting w_star back must annihilate dL/dw.
            f"2(1+lambda)·w_star−2y={_prod(2, denom, w)}−{_prod(2, y)}"
            f"={_fmt(2 * denom * w)}{_signed(-2 * y)}=0 ✓",
        ),
        answer=f"w_star={_fmt(w)}",
    )


def _build_soft_threshold(z: Fraction, lam: Fraction) -> _Built:
    surface = f"L=1/2(w−z)²+lambda·|w|; z={_fmt(z)}; lambda={_fmt(lam)}"
    mag = abs(z)
    gap = mag - lam
    sign = 1 if z > 0 else (-1 if z < 0 else 0)
    mag_line = f"|z|=|{_fmt(z)}|={_fmt(mag)}; |z|−lambda={_fmt(mag)}−{_paren(lam)}={_fmt(gap)}"
    if gap <= 0:
        return _Built(
            surface=surface,
            checks=(
                mag_line,
                f"|z|−lambda={_fmt(gap)}≤0 → w_star=0",
                # 0 is optimal iff z lies inside the subdifferential ball.
                f"|z|={_fmt(mag)}≤{_fmt(lam)}=lambda ✓",
            ),
            answer="w_star=0",
        )
    w = Fraction(sign) * gap
    return _Built(
        surface=surface,
        checks=(
            mag_line,
            f"sgn(z)={_fmt(sign)}",
            f"w_star=sgn(z)·(|z|−lambda)={_prod(sign, gap)}={_fmt(w)}",
            # Stationarity of the smooth+subgradient system at w_star.
            f"w_star−z+lambda·sgn(w_star)={_fmt(w)}−{_paren(z)}+{_prod(lam, sign)}"
            f"={_fmt(w - z)}{_signed(lam * sign)}=0 ✓",
        ),
        answer=f"w_star={_fmt(w)}",
    )


def _b_regularization(case: str) -> _Built:
    if case == "l1_positive":
        return _build_soft_threshold(Fraction(5), Fraction(2))
    if case == "l1_zero":
        return _build_soft_threshold(Fraction(1), Fraction(2))
    if case == "l1_negative":
        return _build_soft_threshold(Fraction(-5), Fraction(2))
    if case == "zero_lambda":
        return _build_ridge(Fraction(7), Fraction(0))
    return _build_ridge(Fraction(6), Fraction(2))


def _draw_regularization(rng: random.Random) -> tuple[_Built, str]:
    if rng.random() < 0.5:
        lam = Fraction(0) if rng.random() < 1 / 6 else Fraction(rng.randint(1, 6))
        y = Fraction(rng.choice([v for v in range(-9, 10) if v != 0]))
        built = _build_ridge(y, lam)
        case = "zero_lambda" if lam == 0 else ""
        return built, "stage69_regularization" + (f"_{case}" if case else "")
    lam = Fraction(rng.randint(1, 6))
    z = Fraction(rng.randint(-9, 9))
    built = _build_soft_threshold(z, lam)
    if abs(z) - lam <= 0:
        case = "l1_zero"
    elif z > 0:
        case = "l1_positive"
    else:
        case = "l1_negative"
    return built, f"stage69_regularization_{case}"


# ===========================================================================
# 69.7 -- ML optimization assembly (one regularised GD step + objective)
# ===========================================================================


def _build_ml_assembly(w0: Fraction, y: Fraction, lam: Fraction, eta: Fraction) -> _Built:
    grad = (w0 - y) + lam * w0
    w1 = w0 - eta * grad
    half = Fraction(1, 2)
    j0 = half * (w0 - y) ** 2 + half * lam * w0 ** 2
    j1 = half * (w1 - y) ** 2 + half * lam * w1 ** 2
    delta = j0 - j1
    lam_half = lam / 2

    def _objective(label: str, sub: str, w: Fraction, *, spell_formula: bool) -> str:
        a = half * (w - y) ** 2
        b = lam_half * w ** 2
        # The symbolic form is spelled once (on J_0); repeating it on J_1 cost
        # ~14 tokens for no new information and put 15/300 draws past the 512
        # training ceiling, which truncates the <|A|> block from the right.
        head = f"{label}=1/2({sub}−y)²+lambda/2·{sub}²=" if spell_formula else f"{label}="
        return (
            head
            + f"1/2·({_fmt(w)}−{_paren(y)})²+{_fmt(lam_half)}·{_pow_base(w)}²"
            + f"=1/2·{_fmt((w - y) ** 2)}+{_fmt(lam_half)}·{_fmt(w ** 2)}"
            + f"={_sum_of([a, b])}={_fmt(a + b)}"
        )

    return _Built(
        surface=(
            f"J=1/2(w−y)²+lambda/2·w²; w_0={_fmt(w0)}; y={_fmt(y)}; "
            f"lambda={_fmt(lam)}; eta={_fmt(eta)}"
        ),
        checks=(
            f"grad_0=(w_0−y)+lambda·w_0=({_fmt(w0)}−{_paren(y)})+{_prod(lam, w0)}"
            f"={_sum_of([w0 - y, lam * w0])}={_fmt(grad)}",
            f"w_1=w_0−eta·grad_0={_fmt(w0)}−{_prod(eta, grad)}={_fmt(w0)}−{_paren(eta * grad)}={_fmt(w1)}",
            _objective("J_0", "w_0", w0, spell_formula=True),
            _objective("J_1", "w_1", w1, spell_formula=False),
            f"Δ=J_0−J_1={_fmt(j0)}−{_paren(j1)}={_fmt(delta)}"
            f"{'≥' if delta >= 0 else '<'}0 {'✓' if delta >= 0 else '✗'}",
        ),
        answer=f"w_1={_fmt(w1)},J_1={_fmt(j1)}",
    )


def _b_ml_assembly(case: str) -> _Built:
    if case == "zero_grad":
        return _build_ml_assembly(Fraction(1), Fraction(1), Fraction(0), Fraction(1, 2))
    if case == "value_increase":
        return _build_ml_assembly(Fraction(4), Fraction(1), Fraction(1), Fraction(2))
    if case == "small_step":
        return _build_ml_assembly(Fraction(0), Fraction(2), Fraction(1), Fraction(1, 4))
    return _build_ml_assembly(Fraction(4), Fraction(1), Fraction(1), Fraction(1, 2))


def _draw_ml_assembly(rng: random.Random) -> tuple[_Built, str]:
    # zero_grad is a genuine edge (grad_0=0 -> the update is a no-op regardless
    # of eta), kept a minority branch by construction rather than deleted.
    zero_grad = rng.random() < 1 / 6
    if zero_grad:
        w0 = Fraction(rng.randint(-6, 6))
        y, lam = w0, Fraction(0)
    else:
        w0 = Fraction(rng.randint(-6, 6))
        y = Fraction(rng.randint(-6, 6))
        lam = Fraction(rng.choice((0, 0, 1, 1, 2, 3)))
        while (w0 - y) + lam * w0 == 0:
            y = Fraction(rng.randint(-6, 6))
    eta = Fraction(*rng.choice(((1, 4), (1, 2), (3, 4), (1, 1), (3, 2), (2, 1))))
    built = _build_ml_assembly(w0, y, lam, eta)
    grad = (w0 - y) + lam * w0
    w1 = w0 - eta * grad
    half = Fraction(1, 2)
    j0 = half * (w0 - y) ** 2 + half * lam * w0 ** 2
    j1 = half * (w1 - y) ** 2 + half * lam * w1 ** 2
    if zero_grad:
        case = "zero_grad"
    elif j1 > j0:
        case = "value_increase"
    elif eta <= Fraction(1, 4):
        case = "small_step"
    else:
        case = ""
    return built, "stage69_ml_assembly" + (f"_{case}" if case else "")


# ===========================================================================
# 70.1 -- Bellman optimality over a 2-action state
# ===========================================================================


def _build_bellman(qa: Fraction, qb: Fraction, mode: str) -> _Built:
    q = {"a": qa, "b": qb}
    best = min(q.values()) if mode == "min" else max(q.values())
    acts = tuple(action for action, value in q.items() if value == best)
    surface = f"Q(a)={_fmt(qa)}; Q(b)={_fmt(qb)}"
    if mode == "min":
        surface = f"mode=min; {surface}"
    op = "min" if mode == "min" else "max"
    other = qb if acts[0] == "a" else qa
    return _Built(
        surface=surface,
        checks=(
            f"V={op}{_brace((qa, qb))}={_fmt(best)}",
            f"arg{op}={_set(acts)}",
            f"{_fmt(best)}−{_paren(other)}={_fmt(best - other)}"
            f"{'≤' if mode == 'min' else '≥'}0 ✓",
        ),
        answer=f"V={_fmt(best)},a*={_set(acts)}",
    )


def _b_bellman(case: str) -> _Built:
    if case == "tie":
        return _build_bellman(Fraction(4), Fraction(4), "max")
    if case == "min_cost":
        return _build_bellman(Fraction(6), Fraction(3), "min")
    if case == "negative_reward":
        return _build_bellman(Fraction(-1), Fraction(-3), "max")
    return _build_bellman(Fraction(5), Fraction(4), "max")


def _draw_bellman(rng: random.Random) -> tuple[_Built, str]:
    # A 2-action value has only 3 qualitative outcomes ({a},{b},{a,b} tie);
    # the numeric V is what widens the answer set.
    mode = rng.choice(("max", "min"))
    tie = rng.random() < 1 / 6
    if tie:
        k = Fraction(rng.randint(-8, 8))
        qa = qb = k
    else:
        while True:
            qa_i, qb_i = rng.randint(-8, 8), rng.randint(-8, 8)
            if qa_i != qb_i:
                break
        qa, qb = Fraction(qa_i), Fraction(qb_i)
    built = _build_bellman(qa, qb, mode)
    if tie:
        case = "tie"
    elif mode == "min":
        case = "min_cost"
    elif max(qa, qb) < 0:
        case = "negative_reward"
    else:
        case = ""
    return built, "stage70_bellman" + (f"_{case}" if case else "")


# ===========================================================================
# 70.2 -- policy evaluation on a tiny MDP
# ===========================================================================


def _build_policy_evaluation(
    r: Fraction, gamma: Fraction, nums: tuple[int, ...], denom: int, values: tuple[Fraction, ...]
) -> _Built:
    """Policy evaluation with P given as integer counts over a common denominator.

    P used to be a tuple of already-reduced fractions, which forced every
    intermediate through fraction arithmetic and -- worse -- meant a
    common-denominator recomputation had to conjure numerators the question
    never stated (P=(1/8,1/8,3/4) needs 3/4=6/8, a rescaling no line showed).
    Stating P=(1,1,6)/8 keeps the whole expectation INTEGER until one division
    and grounds every numerator, the same move 37.5 makes for covariance.
    """
    probs = tuple(Fraction(n, denom) for n in nums)
    surface = (
        f"r={_fmt(r)}; gamma={_fmt(gamma)}; P=({','.join(str(n) for n in nums)})/{denom}; "
        f"V_next={_vec(values)}"
    )
    total = sum(nums)
    sum_line = f"ΣP=({'+'.join(str(n) for n in nums)})/{denom}={total}/{denom}"
    if total != denom:
        return _Built(
            surface=surface,
            checks=(sum_line, f"ΣP={total}/{denom}≠1 → probability_sum ✗"),
            answer="rejected:probability_sum",
        )
    int_terms = [n * v for n, v in zip(nums, values, strict=True)]
    int_total = sum(int_terms, Fraction(0))
    expected = int_total / denom
    value = r + gamma * expected
    frac_terms = [p * v for p, v in zip(probs, values, strict=True)]
    int_raw = f"{_fmt(int_total)}/{denom}"
    return _Built(
        surface=surface,
        checks=(
            f"{sum_line}=1",
            f"E[V_next]=({'+'.join(_prod(n, v) for n, v in zip(nums, values, strict=True))})/{denom}"
            f"=({_sum_of(int_terms)})/{denom}={int_raw}"
            + ("" if int_raw == _fmt(expected) else f"={_fmt(expected)}"),
            # Independent recomputation: weight each V_i by its own probability
            # and sum the fractions. Different arithmetic route, same value.
            # P_i is written UNREDUCED over the stated denominator -- showing
            # 2/8 as 1/4 would introduce a 4 the question never states and the
            # trace never derives.
            f"E[V_next]={'+'.join(f'{n}/{denom}·{_paren(v)}' for n, v in zip(nums, values, strict=True))}"
            f"={_sum_of(frac_terms)}={_fmt(expected)} ✓",
            f"gamma·E[V_next]={_prod(gamma, expected)}={_fmt(gamma * expected)}",
            f"V_pi=r+gamma·E[V_next]={_fmt(r)}{_signed(gamma * expected)}={_fmt(value)}",
        ),
        answer=f"V_pi={_fmt(value)}",
    )


def _b_policy_evaluation(case: str) -> _Built:
    if case == "invalid_probability":
        return _build_policy_evaluation(
            Fraction(1), Fraction(1, 2), (3, 4), 6, (Fraction(4), Fraction(0))
        )
    if case == "deterministic":
        return _build_policy_evaluation(Fraction(3), Fraction(1, 2), (1,), 1, (Fraction(2),))
    if case == "zero_gamma":
        return _build_policy_evaluation(
            Fraction(5), Fraction(0), (1, 1), 2, (Fraction(9), Fraction(-9))
        )
    if case == "negative_reward":
        return _build_policy_evaluation(
            Fraction(-1), Fraction(1, 2), (1, 1), 2, (Fraction(2), Fraction(0))
        )
    return _build_policy_evaluation(
        Fraction(1), Fraction(1, 2), (1, 1), 2, (Fraction(4), Fraction(0))
    )


_PE_GAMMA = (
    Fraction(0), Fraction(1, 4), Fraction(1, 3), Fraction(1, 2),
    Fraction(2, 3), Fraction(3, 4), Fraction(1),
)
_PE_DENOM = (2, 3, 4, 5, 6, 8)


def _draw_policy_evaluation(rng: random.Random) -> tuple[_Built, str]:
    n = rng.choice((1, 2, 2, 3, 3))
    values = tuple(Fraction(rng.randint(-9, 9)) for _ in range(n))
    r = Fraction(rng.randint(-6, 9))
    gamma = rng.choice(_PE_GAMMA)
    if n == 1:
        denom, nums = 1, (1,)
    else:
        denom = rng.choice(_PE_DENOM)
        cuts = sorted(rng.randint(0, denom) for _ in range(n - 1))
        nums = tuple(b - a for a, b in zip([0, *cuts], [*cuts, denom], strict=True))
    if rng.random() < 1 / 10:  # a P vector that is not a distribution
        denom = rng.choice(_PE_DENOM)
        nums = tuple(rng.randint(0, denom) for _ in range(max(n, 2)))
        if sum(nums) == denom:
            nums = (*nums[:-1], nums[-1] + 1)
        values = tuple(Fraction(rng.randint(-9, 9)) for _ in nums)
        built = _build_policy_evaluation(r, gamma, nums, denom, values)
        return built, "stage70_policy_evaluation_invalid_probability"
    built = _build_policy_evaluation(r, gamma, nums, denom, values)
    if n == 1 or any(k == denom for k in nums):
        case = "deterministic"
    elif gamma == 0:
        case = "zero_gamma"
    elif r < 0:
        case = "negative_reward"
    else:
        case = ""
    return built, "stage70_policy_evaluation" + (f"_{case}" if case else "")


# ===========================================================================
# 70.3 -- policy improvement
# ===========================================================================
#
# The old stage was "which of two given numbers is bigger": 438 distinct
# questions, 3 distinct answers ({a}, {b}, {a,b}). The incumbent policy that
# the `dominated_old` case name refers to was never stated anywhere. It is now
# part of the question, and the answer carries the ADVANTAGE
# A = max_a Q(s,a) − Q(s,pi_old) that the policy improvement theorem bounds
# below by zero -- a computed value, not a label.

_ACTIONS = ("a", "b", "c")


def _build_policy_improvement(qs: dict[str, Fraction], pi_old: str) -> _Built:
    names = tuple(qs)
    best = max(qs.values())
    acts = tuple(name for name in names if qs[name] == best)
    v_old = qs[pi_old]
    adv = best - v_old
    winner = acts[0]
    dominance = "; ".join(
        f"Q({winner})−Q({name})={_fmt(best)}−{_paren(qs[name])}={_fmt(best - qs[name])}≥0"
        for name in names if name != winner
    )
    return _Built(
        surface="pi_old=" + pi_old + "; " + "; ".join(f"Q({n})={_fmt(qs[n])}" for n in names),
        checks=(
            f"V_pi=Q(pi_old)=Q({pi_old})={_fmt(v_old)}",
            f"max Q=max{_brace(tuple(qs[n] for n in names))}={_fmt(best)}; argmax={_set(acts)}",
            f"{dominance} ✓",
            f"A=max Q−V_pi={_fmt(best)}−{_paren(v_old)}={_fmt(adv)}",
        ),
        answer=f"pi_new={_set(acts)},A={_fmt(adv)}",
    )


def _b_policy_improvement(case: str) -> _Built:
    if case == "tie":
        return _build_policy_improvement({"a": Fraction(3), "b": Fraction(3)}, "b")
    if case == "dominated_old":
        return _build_policy_improvement({"a": Fraction(7), "b": Fraction(2)}, "b")
    if case == "negative":
        return _build_policy_improvement({"a": Fraction(-1), "b": Fraction(-4)}, "a")
    return _build_policy_improvement({"a": Fraction(5), "b": Fraction(3)}, "b")


def _draw_policy_improvement(rng: random.Random) -> tuple[_Built, str]:
    n = rng.choice((2, 2, 3))
    names = _ACTIONS[:n]
    tie = rng.random() < 1 / 5
    if tie:
        values = [Fraction(rng.randint(-8, 8)) for _ in range(n)]
        i, j = rng.sample(range(n), 2)
        values[j] = values[i]
        best = max(values)
        if sum(1 for v in values if v == best) < 2:  # the tie must be AT the top
            values[i] = values[j] = best
    else:
        while True:
            values = [Fraction(rng.randint(-8, 8)) for _ in range(n)]
            best = max(values)
            if sum(1 for v in values if v == best) == 1:
                break
    qs = dict(zip(names, values, strict=True))
    best = max(values)
    # A greedy incumbent gives A=0, which is a real outcome (the policy is
    # already optimal at s) but a degenerate one: uniform pi_old would put it
    # on ~half of all draws and collapse the advantage back to a constant.
    losers = [n for n in names if qs[n] != best]
    pi_old = rng.choice(losers) if (losers and rng.random() < 3 / 4) else rng.choice(names)
    built = _build_policy_improvement(qs, pi_old)
    if sum(1 for v in values if v == best) > 1:
        case = "tie"
    elif all(v < 0 for v in values):
        case = "negative"
    elif qs[pi_old] < best:
        case = "dominated_old"
    else:
        case = ""
    return built, "stage70_policy_improvement" + (f"_{case}" if case else "")


# ===========================================================================
# 70.4 -- two-item 0/1 knapsack by dynamic programming
# ===========================================================================


def _build_dp_optimization(w1: int, v1: int, w2: int, v2: int, capacity: int) -> _Built:
    surface = f"knapsack; C={capacity}; items=({w1},{v1}),({w2},{v2})"
    f1_at_c = v1 if capacity >= w1 else 0
    if capacity < w2:
        return _Built(
            surface=surface,
            checks=(
                f"F(1,{capacity})={f1_at_c}",
                f"{capacity}<{w2} → F(2,{capacity})=F(1,{capacity})={f1_at_c}",
            ),
            answer=f"opt={f1_at_c}",
        )
    remainder = capacity - w2
    f1_at_rem = v1 if remainder >= w1 else 0
    candidate = v2 + f1_at_rem
    opt = max(f1_at_c, candidate)
    return _Built(
        surface=surface,
        checks=(
            f"F(1,{capacity})={f1_at_c}",
            f"{capacity}−{w2}={remainder}; F(1,{remainder})={f1_at_rem}",
            f"take={v2}+{f1_at_rem}={candidate}; skip={f1_at_c}",
            f"F(2,{capacity})=max({f1_at_c},{candidate})={opt}",
        ),
        answer=f"opt={opt}",
    )


def _b_dp_optimization(case: str) -> _Built:
    if case == "capacity_zero":
        return _build_dp_optimization(2, 3, 1, 2, 0)
    if case == "tie":
        return _build_dp_optimization(2, 3, 2, 3, 2)
    if case == "skip_heavy":
        return _build_dp_optimization(2, 9, 1, 2, 1)
    return _build_dp_optimization(2, 3, 1, 2, 3)


def _draw_dp_optimization(rng: random.Random) -> tuple[_Built, str]:
    if rng.random() < 1 / 6:
        w1, v1 = rng.randint(1, 4), rng.randint(1, 9)
        w2, v2 = rng.randint(1, 4), rng.randint(1, 9)
        return _build_dp_optimization(w1, v1, w2, v2, 0), "stage70_dp_optimization_capacity_zero"
    w1, v1 = rng.randint(1, 4), rng.randint(1, 16)
    w2, v2 = rng.randint(1, 4), rng.randint(1, 16)
    capacity = rng.randint(1, w1 + w2 + 2)
    built = _build_dp_optimization(w1, v1, w2, v2, capacity)
    f1_at_c = v1 if capacity >= w1 else 0
    if capacity >= w2:
        candidate = v2 + (v1 if capacity - w2 >= w1 else 0)
        if f1_at_c == candidate:
            case = "tie"
        elif f1_at_c == 0:
            case = "skip_heavy"
        else:
            case = ""
    else:
        case = ""
    return built, "stage70_dp_optimization" + (f"_{case}" if case else "")


# ===========================================================================
# 70.5 -- minimax over a depth-2 game tree
# ===========================================================================


def _build_minimax(
    left: tuple[Fraction, Fraction], right: tuple[Fraction, Fraction], show_bound: bool
) -> _Built:
    lval, rval = min(left), min(right)
    root = max(lval, rval)
    acts = tuple(name for name, value in (("L", lval), ("R", rval)) if value == root)
    checks = [
        f"min L={_brace(left)}={_fmt(lval)}",
        f"min R={_brace(right)}={_fmt(rval)}",
    ]
    if show_bound:
        checks.append(f"alpha={_fmt(lval)}; beta_R≤{_fmt(rval)}")
    checks.append(f"root=max({_fmt(lval)},{_fmt(rval)})={_fmt(root)}; argmax={_set(acts)}")
    return _Built(
        surface=f"L={_vec(left)}; R={_vec(right)}",
        checks=tuple(checks),
        answer=f"value={_fmt(root)},move={_set(acts)}",
    )


def _b_minimax(case: str) -> _Built:
    if case == "tie":
        return _build_minimax((Fraction(3), Fraction(5)), (Fraction(3), Fraction(8)), False)
    if case == "negative":
        return _build_minimax((Fraction(-4), Fraction(-1)), (Fraction(-3), Fraction(-2)), False)
    if case == "prune_bound":
        return _build_minimax((Fraction(3), Fraction(5)), (Fraction(2), Fraction(8)), True)
    return _build_minimax((Fraction(3), Fraction(5)), (Fraction(2), Fraction(8)), False)


def _draw_minimax(rng: random.Random) -> tuple[_Built, str]:
    # The legacy "prune_bound" case reused the EXACT same L/R data as the
    # default case, so 2 of 4 problem_types were answer-identical; the bound
    # line is now an independent flag on freshly drawn data.
    outcome = rng.choice(("L", "R", "tie"))
    if outcome == "tie":
        root = rng.randint(-6, 6)
        d1, d2 = rng.randint(0, 5), rng.randint(0, 5)
        left = (Fraction(root), Fraction(root + d1))
        right = (Fraction(root), Fraction(root + d2))
    else:
        while True:
            lmin, rmin = rng.randint(-8, 8), rng.randint(-8, 8)
            if lmin != rmin:
                break
        if (outcome == "L") != (lmin > rmin):
            lmin, rmin = rmin, lmin
        d1, d2 = rng.randint(1, 5), rng.randint(1, 5)
        left = (Fraction(lmin), Fraction(lmin + d1))
        right = (Fraction(rmin), Fraction(rmin + d2))
    show_bound = rng.random() < 1 / 4
    built = _build_minimax(left, right, show_bound)
    if outcome == "tie":
        case = "tie"
    elif show_bound:
        case = "prune_bound"
    elif min(left) < 0 and min(right) < 0:
        case = "negative"
    else:
        case = ""
    return built, "stage70_minimax" + (f"_{case}" if case else "")


# ===========================================================================
# 70.6 -- sequential optimization assembly
# ===========================================================================


def _build_sequential_assembly(q_train: Fraction, q_wait: Fraction) -> _Built:
    q = {"train": q_train, "wait": q_wait}
    best = max(q.values())
    acts = tuple(action for action, value in q.items() if value == best)
    other = q_wait if acts[0] == "train" else q_train
    return _Built(
        surface=f"Q(train)={_fmt(q_train)}; Q(wait)={_fmt(q_wait)}",
        checks=(
            f"V=max{_brace((q_train, q_wait))}={_fmt(best)}",
            f"a*={_set(acts)}",
            f"{_fmt(best)}−{_paren(other)}={_fmt(best - other)}≥0 ✓",
        ),
        answer=f"V={_fmt(best)},a*={_set(acts)}",
    )


_TERMINAL = _Built(
    surface="state=s_T; actions={}",
    checks=("V(s_T)=0", "argmax={}"),
    answer="V=0,a*={}",
)


def _b_sequential_assembly(case: str) -> _Built:
    if case == "terminal":
        return _TERMINAL
    if case == "tie":
        return _build_sequential_assembly(Fraction(4), Fraction(4))
    if case == "negative":
        return _build_sequential_assembly(Fraction(-1), Fraction(-2))
    gamma = Fraction(1, 2)
    return _build_sequential_assembly(Fraction(2) + gamma * Fraction(4), Fraction(1) + gamma * Fraction(2))


def _draw_sequential_assembly(rng: random.Random) -> tuple[_Built, str]:
    if rng.random() < 1 / 8:
        return _TERMINAL, "stage70_sequential_assembly_terminal"
    tie = rng.random() < 1 / 5
    if tie:
        k = Fraction(rng.randint(-6, 6))
        q_train = q_wait = k
    else:
        while True:
            train_i, wait_i = rng.randint(-8, 8), rng.randint(-8, 8)
            if train_i != wait_i:
                break
        q_train, q_wait = Fraction(train_i), Fraction(wait_i)
    built = _build_sequential_assembly(q_train, q_wait)
    if tie:
        case = "tie"
    elif q_train < 0 and q_wait < 0:
        case = "negative"
    else:
        case = ""
    return built, "stage70_sequential_assembly" + (f"_{case}" if case else "")


# ===========================================================================
# Registration
# ===========================================================================


def _generate_with_random_default(draw: Callable[[random.Random], tuple[_Built, str]]):
    """Explicit problem_type calls (smoke tests) keep the exact legacy
    per-case instance via the shared base class; the default/training flow
    (problem_type=None) draws a fresh instance via `draw` instead of
    round-robining a handful of frozen canned examples."""

    def _generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        if problem_type is not None:
            return _OptimizationBase.generate(self, problem_type=problem_type, difficulty=difficulty, **kwargs)
        rng = kwargs.get("_rng", random)
        built, label = draw(rng)
        steps = (
            _wrap("given", built.surface),
            *(_wrap("check", line) for line in built.checks),
            _wrap("answer", built.answer),
        )
        return Problem(
            question_template=_question(self._spec.title, label, rng, built.surface),
            steps=steps,
            answer=built.answer,
            stage=self._spec.stage,
            domain=self.domain,
            problem_type=label,
            difficulty=difficulty,
            symbolic_answer=built.answer,
        )

    return _generate


_RANDOM_DEFAULT_GENERATORS: dict[str, Callable] = {
    "69.1": _generate_with_random_default(_draw_gradient_descent),
    "69.2": _generate_with_random_default(_draw_newton),
    "69.3": _generate_with_random_default(_draw_conditioning),
    "69.4": _generate_with_random_default(_draw_least_squares),
    "69.5": _generate_with_random_default(_draw_logistic),
    "69.6": _generate_with_random_default(_draw_regularization),
    "69.7": _generate_with_random_default(_draw_ml_assembly),
    "70.1": _generate_with_random_default(_draw_bellman),
    "70.2": _generate_with_random_default(_draw_policy_evaluation),
    "70.3": _generate_with_random_default(_draw_policy_improvement),
    "70.4": _generate_with_random_default(_draw_dp_optimization),
    "70.5": _generate_with_random_default(_draw_minimax),
    "70.6": _generate_with_random_default(_draw_sequential_assembly),
}


_SPECS: tuple[_Spec, ...] = (
    _Spec("69.1", "stage69_gradient_descent_69_1", "Stage69GradientDescentGenerator", "Gradient Descent Updates", "stage69_gradient_descent", "gradient_descent_update", ("standard", "zero_step", "large_step", "one_step", "negative_start"), _b_gradient_descent),
    _Spec("69.2", "stage69_newton_69_2", "Stage69NewtonGenerator", "Newton Updates", "stage69_newton", "newton_update", ("standard", "scaled", "rational_start", "zero_hessian", "flat_cubic"), _b_newton),
    _Spec("69.3", "stage69_conditioning_69_3", "Stage69ConditioningGenerator", "Conditioning and Curvature", "stage69_conditioning", "conditioning_curvature", ("standard", "isotropic", "coupled_2x2", "wide", "singular"), _b_conditioning),
    _Spec("69.4", "stage69_least_squares_69_4", "Stage69LeastSquaresGenerator", "Least Squares Optimization", "stage69_least_squares", "least_squares_normal", ("standard", "constant_fit", "signed", "wide", "rank_zero"), _b_least_squares),
    _Spec("69.5", "stage69_logistic_ce_69_5", "Stage69LogisticCEGenerator", "Cross Entropy Logistic Atoms", "stage69_logistic_ce", "logistic_cross_entropy_atom", ("standard", "label_zero", "perfect", "half_prob", "log_zero"), _b_logistic),
    _Spec("69.6", "stage69_regularization_69_6", "Stage69RegularizationGenerator", "Regularization", "stage69_regularization", "regularization_closed_form", ("standard", "l1_positive", "l1_zero", "l1_negative", "zero_lambda"), _b_regularization),
    _Spec("69.7", "stage69_ml_assembly_69_7", "Stage69MLOptimizationAssemblyGenerator", "ML Optimization Assembly", "stage69_ml_assembly", "ml_optimization_assembly", ("standard", "zero_grad", "value_increase", "small_step"), _b_ml_assembly),
    _Spec("70.1", "stage70_bellman_70_1", "Stage70BellmanGenerator", "Bellman Recurrence", "stage70_bellman", "bellman_recurrence", ("standard", "tie", "min_cost", "negative_reward"), _b_bellman),
    _Spec("70.2", "stage70_policy_evaluation_70_2", "Stage70PolicyEvaluationGenerator", "Policy Evaluation Tiny MDP", "stage70_policy_evaluation", "policy_evaluation", ("standard", "deterministic", "zero_gamma", "negative_reward", "invalid_probability"), _b_policy_evaluation),
    _Spec("70.3", "stage70_policy_improvement_70_3", "Stage70PolicyImprovementGenerator", "Policy Improvement", "stage70_policy_improvement", "policy_improvement", ("standard", "tie", "dominated_old", "negative"), _b_policy_improvement),
    _Spec("70.4", "stage70_dp_optimization_70_4", "Stage70DPOptimizationGenerator", "DP Optimization", "stage70_dp_optimization", "dp_optimization", ("standard", "capacity_zero", "tie", "skip_heavy"), _b_dp_optimization),
    _Spec("70.5", "stage70_minimax_70_5", "Stage70MinimaxGenerator", "Minimax Optimization", "stage70_minimax", "minimax_optimization", ("standard", "tie", "negative", "prune_bound"), _b_minimax),
    _Spec("70.6", "stage70_sequential_assembly_70_6", "Stage70SequentialAssemblyGenerator", "Sequential Optimization Assembly", "stage70_sequential_assembly", "sequential_optimization_assembly", ("standard", "terminal", "tie", "negative"), _b_sequential_assembly),
)


def _register(spec: _Spec) -> None:
    namespace: dict = {"_spec": spec}
    if spec.stage in _RANDOM_DEFAULT_GENERATORS:
        namespace["generate"] = _RANDOM_DEFAULT_GENERATORS[spec.stage]
    cls = type(spec.class_name, (_OptimizationBase,), namespace)
    GeneratorRegistry.register(spec.registry)(cls)
    globals()[spec.class_name] = cls
    __all__.append(spec.class_name)


for _spec in _SPECS:
    _register(_spec)
