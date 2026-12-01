"""Breadth verified-goal cluster c1: stage 72 (Real Analysis II - functions /
topology-lite) and stage 73 (Complex Methods I).

Mirrors ``_analysis71_data`` in verified_goal_breadth: every payload is TRUE by
construction - parameters are drawn by the rng and every certified quantity
(delta witnesses, extrema, Riemann sums, Gaussian-rational results, root
tables, membership verdicts) is *computed* from them with exact Fraction
arithmetic, never asserted. The verified_goal oracle recomputes each check
(``_ops_analysis`` for 72, ``_ops_complex`` for 73), giving real C2; the
Assembly substages (72.10, 73.8) carry the proof-graph block and reach C3.

Substage -> op map (PLAN sec2, .agents/notes/archived/ai-notes/07-10-2026/Stage-71-84-Breadth-Plan):
  72.1 eps_delta_linear + eps_delta_local_quadratic   72.2 limit_vs_value
  72.3 sup_inf_attain      72.4 interval_compact_gate 72.5 ivt_bracket
  72.6 evt_gate            72.7 eps_delta_linear (uniform-continuity reuse)
  72.8 limit_vs_value (differentiable=>continuous reuse)  72.9 riemann_sum
  72.10 Assembly: interval_compact_gate + evt_gate + ivt_bracket (C3)
  73.1 gaussian_rat_arith + cmod2   73.2 demoivre_pow   73.3 roots_of_unity
  73.4 gaussian_rat_arith (az+b transforms)  73.5 complex_circle_line
  73.6 conj_pair_gate      73.7 mobius_eval
  73.8 Assembly: roots_of_unity + gaussian_rat_arith + complex_circle_line (C3)
"""

from __future__ import annotations

import math
import random
from fractions import Fraction

from olympiad_data.generators.verified_goal_breadth import register_root
# The renderer's polynomial formatter, reused so a question that states `f` and
# the `rw:` line that restates it cannot drift into two notations (D-11).
# Direction is builder -> renderer only; `verified_goal_steps_c1` imports
# nothing from this module, so there is no cycle.
from olympiad_data.generators.verified_goal_steps_c1 import _poly_txt

_CHECK_ID_72 = "verified_analysis_functions_exact"
_CHECK_ID_73 = "verified_complex_exact"


# ---------------------------------------------------------------------------
# Exact-arithmetic helpers (independent recomputation on the generator side;
# the oracle's _ops_analysis/_ops_complex recompute the same quantities).
# ---------------------------------------------------------------------------


def _fr(value: Fraction | int) -> list[int]:
    """Encode a rational as the oracle's [num, den] pair (den > 0)."""

    value = Fraction(value)
    return [value.numerator, value.denominator]


def _coef(value: Fraction | int):
    """Polynomial coefficient entry: bare int when integral, else [num, den]."""

    value = Fraction(value)
    return value.numerator if value.denominator == 1 else _fr(value)


def _peval(coeffs: list[Fraction], x: Fraction) -> Fraction:
    total = Fraction(0)
    for coefficient in reversed(coeffs):
        total = total * x + coefficient
    return total


# Gaussian rationals as (re, im) Fraction pairs; payload form is a 4-list.

_G = tuple[Fraction, Fraction]


def _g(re, im) -> _G:
    return (Fraction(re), Fraction(im))


def _g4(z: _G) -> list[int]:
    return [z[0].numerator, z[0].denominator, z[1].numerator, z[1].denominator]


def _gadd(a: _G, b: _G) -> _G:
    return (a[0] + b[0], a[1] + b[1])


def _gsub(a: _G, b: _G) -> _G:
    return (a[0] - b[0], a[1] - b[1])


def _gmul(a: _G, b: _G) -> _G:
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def _gconj(a: _G) -> _G:
    return (a[0], -a[1])


def _gmod2(a: _G) -> Fraction:
    return a[0] * a[0] + a[1] * a[1]


def _gdiv(a: _G, b: _G) -> _G:
    mod2 = _gmod2(b)
    numerator = _gmul(a, _gconj(b))
    return (numerator[0] / mod2, numerator[1] / mod2)


def _gpow(z: _G, n: int) -> _G:
    result = _g(1, 0)
    for _ in range(n):
        result = _gmul(result, z)
    return result


def _gfmt(z: _G) -> str:
    sign = "+" if z[1] >= 0 else "-"
    return f"{z[0]}{sign}{abs(z[1])}i"


def _gdraw(rng: random.Random, span: int = 4, dens=(1, 1, 2)) -> _G:
    return (
        Fraction(rng.randint(-span, span), rng.choice(dens)),
        Fraction(rng.randint(-span, span), rng.choice(dens)),
    )


# Quadratic surds p + q*sqrt(d) as (p, q) Fraction pairs (roots-of-unity rep).

_Surd = tuple[Fraction, Fraction]


def _s_from_triple(triple: list[int]) -> _Surd:
    return (Fraction(triple[0], triple[2]), Fraction(triple[1], triple[2]))


def _s_sub(a: _Surd, b: _Surd) -> _Surd:
    return (a[0] - b[0], a[1] - b[1])


def _s_add(a: _Surd, b: _Surd) -> _Surd:
    return (a[0] + b[0], a[1] + b[1])


def _s_mul(a: _Surd, b: _Surd, d: int) -> _Surd:
    return (a[0] * b[0] + a[1] * b[1] * d, a[0] * b[1] + a[1] * b[0])


def _s_triple(s: _Surd) -> list[int]:
    scale = math.lcm(s[0].denominator, s[1].denominator)
    return [int(s[0] * scale), int(s[1] * scale), scale]


# Exact n-th roots of unity as [re_triple, im_triple] pairs, (a + b*sqrt(d))/c.
# n=3,6,12 live in Q(sqrt(3))[i]; n=8 in Q(sqrt(2))[i]; n=4 is rational.
_Z = [0, 0, 1]
_ONE = [1, 0, 1]
_NEG1 = [-1, 0, 1]
_HALF = [1, 0, 2]
_NHALF = [-1, 0, 2]
_S32 = [0, 1, 2]  # sqrt(3)/2 with d=3, or sqrt(2)/2 with d=2
_NS32 = [0, -1, 2]

_ROOT_TABLES: dict[int, list[list[list[int]]]] = {
    3: [[_ONE, _Z], [_NHALF, _S32], [_NHALF, _NS32]],
    4: [[_ONE, _Z], [_Z, _ONE], [_NEG1, _Z], [_Z, _NEG1]],
    6: [[_ONE, _Z], [_HALF, _S32], [_NHALF, _S32], [_NEG1, _Z], [_NHALF, _NS32], [_HALF, _NS32]],
    8: [
        [_ONE, _Z], [_S32, _S32], [_Z, _ONE], [_NS32, _S32],
        [_NEG1, _Z], [_NS32, _NS32], [_Z, _NEG1], [_S32, _NS32],
    ],
    12: [
        [_ONE, _Z], [_S32, _HALF], [_HALF, _S32], [_Z, _ONE],
        [_NHALF, _S32], [_NS32, _HALF], [_NEG1, _Z], [_NS32, _NHALF],
        [_NHALF, _NS32], [_Z, _NEG1], [_HALF, _NS32], [_S32, _NHALF],
    ],
}


def _roots_check(n: int, d: int, rng: random.Random) -> tuple[dict, str]:
    """roots_of_unity payload with a recomputed squared side length."""

    roots = _ROOT_TABLES[n]
    i = rng.randrange(n)
    j = rng.randrange(n)
    while j == i:
        j = rng.randrange(n)
    delta_re = _s_sub(_s_from_triple(roots[i][0]), _s_from_triple(roots[j][0]))
    delta_im = _s_sub(_s_from_triple(roots[i][1]), _s_from_triple(roots[j][1]))
    side2 = _s_add(_s_mul(delta_re, delta_re, d), _s_mul(delta_im, delta_im, d))
    triple = _s_triple(side2)
    if triple[1] == 0:
        side_str = str(Fraction(triple[0], triple[2]))
    else:
        sign = "+" if triple[1] >= 0 else "-"
        side_str = f"({triple[0]}{sign}{abs(triple[1])}sqrt{d})/{triple[2]}"
    check = {
        "op": "roots_of_unity", "n": n, "d": d,
        "roots": roots, "side_pair": [i, j], "side2": triple,
    }
    return check, side_str


# ---------------------------------------------------------------------------
# Stage 72 sub-builders (each returns (checks, answer, surface)).
# ---------------------------------------------------------------------------


def _linear_delta_check(rng: random.Random) -> tuple[dict, Fraction, int, Fraction]:
    slope = rng.choice([-5, -4, -3, -2, 2, 3, 4, 5])
    eps = Fraction(1, rng.choice([5, 10, 20, 50, 100]))
    # Canonical (tight) witness: delta = eps/|slope|. The answer binds to this
    # recomputed value in the oracle, so the emitted witness must be the
    # deterministic tight one (a free sufficiency witness is unlearnable and
    # would slip the AuditC coordinated-wrong-answer past certification).
    delta = eps / abs(slope)
    check = {"op": "eps_delta_linear", "slope": _fr(slope), "eps": _fr(eps), "delta": _fr(delta)}
    return check, eps, slope, delta


def _eps_delta_72_1(rng: random.Random):
    lin, eps, slope, delta = _linear_delta_check(rng)
    a = Fraction(rng.randint(-3, 3))
    width = Fraction(rng.choice([1, 1, 2]), rng.choice([1, 2]))
    bound = 2 * abs(a) + width + rng.choice([0, 0, 1])
    eps_q = Fraction(1, rng.choice([10, 20, 50]))
    delta_q = min(width, eps_q / bound) * rng.choice([Fraction(1), Fraction(1, 2)])
    quad = {
        "op": "eps_delta_local_quadratic",
        "a": _fr(a), "local_width": _fr(width), "local_bound": _fr(bound),
        "eps": _fr(eps_q), "delta": _fr(delta_q),
    }
    answer = f"delta={delta}"
    surface = (
        f"linear slope={slope}, eps={eps}; "
        f"quadratic a={a}, width={width}, bound={bound}, eps={eps_q}"
    )
    return [lin, quad], answer, surface


def _limit_vs_value_72(rng: random.Random, continuous_weight: float):
    left = Fraction(rng.randint(-4, 4), rng.choice([1, 1, 2]))
    roll = rng.random()
    if roll < continuous_weight:
        check = {"op": "limit_vs_value", "left": _fr(left), "right": _fr(left),
                 "has_value": True, "value": _fr(left), "kind": "continuous"}
        surface = f"lim-=lim+=f(a)={left}"
    elif roll < continuous_weight + (1 - continuous_weight) / 2:
        if rng.random() < 0.5:
            value = left + rng.choice([1, 2, -1])
            check = {"op": "limit_vs_value", "left": _fr(left), "right": _fr(left),
                     "has_value": True, "value": _fr(value), "kind": "removable"}
            surface = f"lim-=lim+={left}, f(a)={value}"
        else:
            check = {"op": "limit_vs_value", "left": _fr(left), "right": _fr(left),
                     "has_value": False, "kind": "removable"}
            surface = f"lim-=lim+={left}, f(a) undefined"
    else:
        right = left + rng.choice([1, 2, -1, -2])
        check = {"op": "limit_vs_value", "left": _fr(left), "right": _fr(right),
                 "has_value": True, "value": _fr(left), "kind": "jump"}
        surface = f"lim-={left}, lim+={right}, f(a)={left}"
    return [check], check["kind"], surface


def _interval_draw(rng: random.Random) -> tuple[Fraction, Fraction]:
    lo = Fraction(rng.randint(-4, 3), rng.choice([1, 1, 2, 3]))
    hi = lo + Fraction(rng.randint(1, 4), rng.choice([1, 2]))
    return lo, hi


def _sup_inf_72_3(rng: random.Random):
    lo, hi = _interval_draw(rng)
    lo_closed = rng.random() < 0.5
    hi_closed = rng.random() < 0.5
    check = {
        "op": "sup_inf_attain",
        "lo_num": lo.numerator, "lo_den": lo.denominator,
        "hi_num": hi.numerator, "hi_den": hi.denominator,
        "lo_closed": lo_closed, "hi_closed": hi_closed,
        "inf_attained": lo_closed, "sup_attained": hi_closed,
    }
    answer = f"inf_att={str(lo_closed).lower()},sup_att={str(hi_closed).lower()}"
    lo_b = "[" if lo_closed else "("
    hi_b = "]" if hi_closed else ")"
    # inf/sup dropped: they are the endpoints of an interval the surface
    # already writes with its brackets, and the trace derives them before it
    # can decide attainment.
    surface = f"S={lo_b}{lo},{hi}{hi_b}"
    return [check], answer, surface


def _compact_72_4(rng: random.Random):
    lo, hi = _interval_draw(rng)
    # Draw the compact verdict directly (~50/50) instead of ANDing two independent
    # coin flips (which gave only 25% compact -> 75% not_compact concentration).
    compact = rng.random() < 0.5
    if compact:
        lo_closed = hi_closed = True
    else:
        lo_closed, hi_closed = rng.choice([(True, False), (False, True), (False, False)])
    check = {"op": "interval_compact_gate", "lo": _fr(lo), "hi": _fr(hi),
             "lo_closed": lo_closed, "hi_closed": hi_closed, "compact": compact}
    surface_pole = ""
    if rng.random() < 0.5:
        p = Fraction(rng.randint(-4, 5), rng.choice([1, 2]))
        above_lo = p > lo or (lo_closed and p == lo)
        below_hi = p < hi or (hi_closed and p == hi)
        check["pole"] = {"p": _fr(p), "in_interval": above_lo and below_hi}
        surface_pole = f", pole p={p} in={above_lo and below_hi}"
    answer = "compact" if compact else "not_compact"
    lo_b = "[" if lo_closed else "("
    hi_b = "]" if hi_closed else ")"
    surface = f"I={lo_b}{lo},{hi}{hi_b}{surface_pole}"
    return [check], answer, surface


def _ivt_72_5(rng: random.Random):
    coeffs = [Fraction(rng.randint(-3, 3)) for _ in range(rng.choice([2, 3, 3]))]
    if all(c == 0 for c in coeffs[1:]):
        coeffs[-1] = Fraction(rng.choice([1, -1, 2]))
    lo = Fraction(rng.randint(-3, 2))
    hi = lo + rng.randint(1, 4)
    # Draw the IVT verdict directly ~50/50 (the old independent [-3,3] target draw
    # rarely straddled the polynomial's actual endpoint values -> ~62% IVT_na). gate
    # is still recomputed from the real product below, so soundness is unchanged.
    flo = _peval(coeffs, lo)
    fhi = _peval(coeffs, hi)
    tlo, thi = (flo, fhi) if flo <= fhi else (fhi, flo)
    if rng.random() < 0.5:  # force a genuine straddle -> IVT_ok
        target = flo if flo == fhi else Fraction(rng.randint(int(tlo), int(thi)))
    else:  # target strictly outside [f(lo), f(hi)] -> no straddle -> IVT_na
        target = Fraction(int(thi) + rng.randint(1, 3))
    product = (_peval(coeffs, lo) - target) * (_peval(coeffs, hi) - target)
    gate = product <= 0
    check = {"op": "ivt_bracket", "f_poly": [_coef(c) for c in coeffs],
             "lo": _fr(lo), "hi": _fr(hi), "target": _fr(target), "gate": gate}
    answer = "IVT_ok" if gate else "IVT_na"
    # `gate={gate}` was the verdict itself: True <-> IVT_ok. The bracket test
    # (f(lo)-t)(f(hi)-t)<=0 is what the trace evaluates to reach it.
    surface = f"f={[str(c) for c in coeffs]}, [{lo},{hi}], t={target}"
    return [check], answer, surface


def _evt_payload(coeffs: list[Fraction], lo: Fraction, hi: Fraction,
                 critical: list[Fraction]) -> tuple[dict, Fraction, Fraction]:
    candidates = [x for x in critical if lo <= x <= hi]
    points = sorted(set(candidates) | {lo, hi})
    values = {x: _peval(coeffs, x) for x in points}
    minimum = min(values.values())
    maximum = max(values.values())
    argmin = next(x for x in points if values[x] == minimum)
    argmax = next(x for x in points if values[x] == maximum)
    check = {
        "op": "evt_gate", "f_poly": [_coef(c) for c in coeffs],
        "lo": _fr(lo), "hi": _fr(hi),
        "candidates": [_fr(x) for x in candidates],
        "min": _fr(minimum), "max": _fr(maximum),
        "argmin": _fr(argmin), "argmax": _fr(argmax),
    }
    return check, minimum, maximum


def _cubic_family(rng: random.Random):
    """k*x^3 - 3k*m^2*x + c0: critical points exactly at +-m (rational)."""

    m = rng.randint(1, 2)
    k = rng.choice([-2, -1, 1, 2])
    c0 = rng.randint(-3, 3)
    coeffs = [Fraction(c0), Fraction(-3 * k * m * m), Fraction(0), Fraction(k)]
    lo = Fraction(-m - rng.randint(0, 2))
    hi = Fraction(m + rng.randint(0, 2))
    critical = [Fraction(-m), Fraction(m)]
    return coeffs, lo, hi, critical


def _evt_72_6(rng: random.Random):
    if rng.random() < 0.5:
        coeffs, lo, hi, critical = _cubic_family(rng)
    else:
        vertex = Fraction(rng.randint(-2, 2), rng.choice([1, 2]))
        a = Fraction(rng.choice([-2, -1, 1, 2]))
        c0 = Fraction(rng.randint(-3, 3))
        coeffs = [c0, -2 * a * vertex, a]  # f' = 2a(x - vertex)
        lo = vertex - rng.randint(1, 3)
        hi = vertex + rng.randint(1, 3)
        critical = [vertex]
    check, minimum, maximum = _evt_payload(coeffs, lo, hi, critical)
    answer = f"min={minimum},max={maximum}"
    # `min={minimum}, max={maximum}` is the answer with a space after the
    # comma -- which is the only reason the D-15 verbatim scan did not flag it.
    # f and the interval are the instance; the extremes are the task.
    surface = f"f={[str(c) for c in coeffs]} on [{lo},{hi}]"
    return [check], answer, surface


# D-12 (2026-08-01). 8 slopes x 5 eps = 40 instances, fully seen by 400 draws.
# The whole derivation is |m||x-a| < eps <=> |x-a| < eps/|m|, three rendered
# lines whose COUNT does not depend on either parameter (see
# `verified_goal_steps_c1._eps_delta_linear`), so widening both draws costs
# only the digits of two rationals -- measured 248 tokens worst-of-400 before
# the widening, against a 512 ceiling. Rational slopes are admitted by the
# oracle (`_ops_analysis._eps_delta_linear` takes `rat(slope)`) and make the
# division a real one rather than a reciprocal lookup.
_UNIFORM_SLOPES = tuple(
    sign * Fraction(p, q)
    for q in (1, 2)
    for p in range(2 * q + 1, 12 * q + 1)
    if math.gcd(p, q) == 1
    for sign in (1, -1)
)
_UNIFORM_EPS = tuple(
    sorted({
        Fraction(p, q)
        for q in (5, 8, 10, 16, 20, 25, 32, 40, 50, 64, 80, 100)
        for p in (1, 3)
    })
)


def _uniform_72_7(rng: random.Random):
    slope = rng.choice(_UNIFORM_SLOPES)
    eps = rng.choice(_UNIFORM_EPS)
    delta = eps / abs(slope)  # base-point-free: one delta works everywhere
    check = {"op": "eps_delta_linear", "slope": _fr(slope), "eps": _fr(eps), "delta": _fr(delta)}
    answer = f"delta={delta}"
    surface = f"uniform slope={slope}, eps={eps}"
    return [check], answer, surface


def _riemann_72_9(rng: random.Random):
    start = Fraction(rng.randint(-2, 2))
    # Token-budget fix (2026-07-25): 5 cells + degree-2 f pushed 72.9 to 514
    # tokens with no headroom (scripts/audit_token_budget.py). Capping at 4
    # cells drops one "eval:" cell line -- fewer sample points, same rule
    # shown in full on every remaining cell (no derivation step lost).
    cells = rng.randint(3, 4)
    width = Fraction(rng.choice([1, 1, 2]), rng.choice([1, 2]))
    partition = [start + k * width for k in range(cells + 1)]
    rule = rng.choice(["left", "right", "mid"])
    coeffs = [Fraction(rng.randint(-2, 2)) for _ in range(rng.choice([2, 3, 3]))]
    total = Fraction(0)
    for left_node, right_node in zip(partition, partition[1:]):
        if rule == "left":
            node = left_node
        elif rule == "right":
            node = right_node
        else:
            node = (left_node + right_node) / 2
        total += _peval(coeffs, node) * (right_node - left_node)
    check = {"op": "riemann_sum", "partition": [_fr(x) for x in partition],
             "rule": rule, "f_poly": [_coef(c) for c in coeffs], "value": _fr(total)}
    answer = f"S={total}"
    # `S={total}` used to be echoed into `surface`, which lands verbatim in
    # BOTH the `given:` trace line and the question text (verified_goal._question
    # interpolates `surface` straight into the question template) -- a literal
    # answer leak in the question itself, not just a token-budget cost.
    #
    # D-11 (2026-07-30): that repair then stated "only the true givens
    # (rule/cell-count/interval)" -- but the INTEGRAND is a given, and it went
    # out with the leak. You cannot Riemann-sum an unstated function: one
    # question carried up to 38 distinct answers and the stage's exact ceiling
    # was 5.03%. `f` is rendered with the renderer's own `_poly_txt` so the
    # question and the `rw:` trace line cannot drift apart.
    surface = (f"{rule} sum, {cells} cells on "
               f"[{partition[0]},{partition[-1]}], f(x)={_poly_txt(coeffs)}")
    return [check], answer, surface


def _assembly_72_10(rng: random.Random):
    # Token-budget fix (2026-07-25): originally drew a cubic family (degree 3,
    # up to 4 EVT sample points, a 2-line quadratic-formula root solve --726
    # worst-case tokens, answer lost on EVERY draw per
    # scripts/audit_token_budget.py). Switched to the quadratic branch instead
    # (f'=2a(x-vertex): this is already one of _evt_72_6's two families, so no
    # new math is introduced, just a smaller-degree instance -- explicitly
    # ALLOWED). One critical point instead of two: root-solving collapses from
    # a 2-line quadratic-formula derivation to a single "rw:" line, and EVT is
    # capped at exactly 2 sample points instead of up to 4 (see the lo/hi draw
    # below). 72.6, which owns the cubic family via _cubic_family, is
    # completely untouched.
    #
    # KNOWN TRADEOFF (measured, not asserted): capping EVT at 2 points instead
    # of the original cubic's up to 4 reduces this stage's own answer
    # richness -- 1000-draw sample: 70 distinct answers / 4.2% modal (cubic,
    # pre-fix) vs 35 distinct / 6.5% modal (quadratic, this fix). A 3-point
    # variant (one side always exactly on the vertex was tried WITHOUT that
    # constraint) recovers richness to 61 distinct/4.5% modal -- better than
    # this version -- but its worst case is 529 tokens with 11/4000 draws
    # losing the answer block, which fails the hard "0 lost answers" gate.
    # 6.5% modal is still far under the 35% ceiling, so the 2-point version is
    # kept; see the token-budget report for the full before/after numbers.
    # Integer (not half-integer) vertex: a half-integer vertex propagates a
    # "/2" fraction into every subsequent value on every line (f(lo), f(vertex),
    # f(hi), min, max, target, the IVT sign check...) -- one instance choice
    # inflating the WHOLE trace, not just its own line. Kept out of this
    # already-tight Assembly; 72.6 still exercises the half-integer vertex.
    vertex = Fraction(rng.randint(-2, 2))
    a = Fraction(rng.choice([-2, -1, 1, 2]))
    c0 = Fraction(rng.randint(-3, 3))
    coeffs = [c0, -2 * a * vertex, a]  # f' = 2a(x - vertex)
    # One endpoint sits exactly ON the vertex (the other exactly 1 unit past
    # it): direction still varies, so both "the interior critical point wins"
    # and "the pushed-out endpoint wins" stay reachable, and every f(pushed)
    # evaluation stays single-digit (see the tradeoff note above for what
    # this costs in richness and why a wider offset/point count was rejected).
    if rng.random() < 0.5:
        lo, hi = vertex, vertex + 1
    else:
        lo, hi = vertex - 1, vertex
    critical = [vertex]
    compact = {"op": "interval_compact_gate", "lo": _fr(lo), "hi": _fr(hi),
               "lo_closed": True, "hi_closed": True, "compact": True}
    evt, minimum, maximum = _evt_payload(coeffs, lo, hi, critical)
    # Token-budget fix (2026-07-25): the exact midpoint (min+max)/2 is a
    # fraction whenever min+max is odd -- which, with all-integer
    # coeffs/lo/hi, is the ONLY source of "/2" fractions in the whole trace,
    # and it propagates into every following ivt_bracket line (target, both
    # sign-check terms, the product). An integer target strictly between
    # minimum and maximum proves the same bracket (still ALLOWED to shrink:
    # narrower numeric range, not a dropped step); minimum itself is the only
    # option when max-minimum==1 (no integer strictly between two
    # consecutive integers), degrading gracefully to a still-truthful
    # non-strict bracket (product=0) instead of introducing a fraction.
    target = minimum + 1 if maximum - minimum >= 2 else minimum
    f_lo = _peval(coeffs, lo)
    f_hi = _peval(coeffs, hi)
    product = (f_lo - target) * (f_hi - target)
    ivt = {
        "op": "ivt_bracket", "f_poly": [_coef(c) for c in coeffs],
        "lo": _fr(lo), "hi": _fr(hi), "target": _fr(target), "gate": product <= 0,
        # f(lo)/f(hi) were already derived in full by the evt_gate endpoint
        # sweep just above -- passing them through lets the ivt_bracket
        # renderer state the sign check without re-deriving (and re-emitting)
        # the same two evaluations a second time. That duplication was a
        # straight bug, not intentional redundancy: the renderer still
        # independently re-verifies these against a fresh eval before
        # trusting them (see verified_goal_steps_c1._ivt_bracket).
        "lo_value": _fr(f_lo), "hi_value": _fr(f_hi),
    }
    answer = f"min={minimum},max={maximum}"
    # Surface used to restate "min=X, max=Y, t=Z gate=W" -- the exact answer
    # text -- verbatim. Since `_question()` interpolates `surface` straight
    # into the visible question, that was an answer leak in the question
    # itself, not just wasted given-line tokens. Surface now states only the
    # true givens: the polynomial and the interval.
    surface = f"f={','.join(str(c) for c in coeffs)} on [{lo},{hi}]"
    return [compact, evt, ivt], answer, surface


def _functions72_data(stage: str, title: str, case_name: str, rng: random.Random):
    family = "verified_analysis_" + stage.replace(".", "_")

    if stage == "72.1":
        checks, answer, surface = _eps_delta_72_1(rng)
    elif stage == "72.2":
        checks, answer, surface = _limit_vs_value_72(rng, continuous_weight=0.34)
    elif stage == "72.3":
        checks, answer, surface = _sup_inf_72_3(rng)
    elif stage == "72.4":
        checks, answer, surface = _compact_72_4(rng)
    elif stage == "72.5":
        checks, answer, surface = _ivt_72_5(rng)
    elif stage == "72.6":
        checks, answer, surface = _evt_72_6(rng)
    elif stage == "72.7":
        checks, answer, surface = _uniform_72_7(rng)
    elif stage == "72.8":
        checks, answer, surface = _limit_vs_value_72(rng, continuous_weight=0.6)
    elif stage == "72.9":
        checks, answer, surface = _riemann_72_9(rng)
    else:  # 72.10 Analysis Assembly -- C3
        checks, answer, surface = _assembly_72_10(rng)

    data = {
        "family": family, "case": case_name, "substage": stage, "answer": answer,
        "certifies_leaf": "L_fun", "check_id": _CHECK_ID_72, "surface": surface,
        "checks": checks,
    }
    if stage in ("72.2", "72.8"):
        # The answer is a class word; the question lists the three (Q-DSL W3: 72.2
        # answered `continuous` with no options stated).
        data["answer_options"] = ("continuous", "removable", "jump")
    return family, answer, data


# ---------------------------------------------------------------------------
# Stage 73 sub-builders.
# ---------------------------------------------------------------------------


def _gdraw_nonzero(rng: random.Random, span: int = 4, dens=(1, 1, 2)) -> _G:
    z = _gdraw(rng, span, dens)
    while z == _g(0, 0):
        z = _gdraw(rng, span, dens)
    return z


def _arith_73_1(rng: random.Random):
    if rng.random() < 0.6:
        z1 = _gdraw(rng)
        z2 = _gdraw_nonzero(rng)
        z3 = _gdraw(rng)
        w = _gadd(_gmul(z1, z2), z3)
        expr = [["mul", _g4(z1), _g4(z2)], ["add", "prev", _g4(z3)]]
        surface_expr = f"({_gfmt(z1)})({_gfmt(z2)})+({_gfmt(z3)})"
    else:
        z1 = _gdraw(rng)
        z2 = _gdraw_nonzero(rng)
        w = _gdiv(_gconj(z1), z2)
        expr = [["conj", _g4(z1)], ["div", "prev", _g4(z2)]]
        surface_expr = f"conj({_gfmt(z1)})/({_gfmt(z2)})"
    mod2 = _gmod2(w)
    checks = [
        {"op": "gaussian_rat_arith", "expr": expr, "result": _g4(w)},
        {"op": "cmod2", "z": _g4(w), "equals_num": mod2.numerator, "equals_den": mod2.denominator},
    ]
    answer = f"w={_gfmt(w)}"
    # Both certified values -- w and |w|^2 -- used to be stated after the
    # expression, so the question contained its own answer on every draw. The
    # expression alone is the instance.
    surface = surface_expr
    return checks, answer, surface


# D-12 (2026-08-01). 8 hardcoded z x n in 2..6 = 40 instances, saturated at 400
# draws. The renderer emits ONE eval line per power (`z²`..`zⁿ`), so `n` is the
# token knob and `z` is free; the pool is therefore enumerated over the whole
# Gaussian-integer square [-5,5]² with the exponent bounded per z by the size of
# the largest number the trace has to print. 10**6 caps a component at 7 digits
# and n at 7 (the oracle allows 12, `_ops_complex._MAX_POWER`); both bounds are
# what keeps the worst-case trace under the 512-token ceiling, and the pool is
# enumerated rather than rejection-sampled so the draw is uniform over exactly
# the instances that fit.
_DEMOIVRE_MAX_MAGNITUDE = 10**6
_DEMOIVRE_MAX_POWER = 7
_DEMOIVRE_INSTANCES = tuple(
    (a, b, n)
    for a in range(-5, 6)
    for b in range(-5, 6)
    # |z|=1 excluded, not merely (0,0): over the Gaussian integers the unit
    # circle is exactly {±1, ±i}, whose powers cycle with period <= 4, so z^n
    # lands back ON the stated z for a quarter of the exponents -- measured 14
    # of 400 draws answering `z^5=1+0i` to a question stating `z=1+0i` (a
    # verbatim D-15 leak) and the rest a 4-entry lookup rather than a
    # multiplication.
    if a * a + b * b >= 2
    for n in range(2, _DEMOIVRE_MAX_POWER + 1)
    if (a * a + b * b) ** n <= _DEMOIVRE_MAX_MAGNITUDE
)


def _demoivre_73_2(rng: random.Random):
    a, b, n = rng.choice(_DEMOIVRE_INSTANCES)
    z = _g(a, b)
    result = _gpow(z, n)
    check = {"op": "demoivre_pow", "z": _g4(z), "n": n, "result": _g4(result)}
    answer = f"z^{n}={_gfmt(result)}"
    surface = f"z={_gfmt(z)}, n={n}"
    return [check], answer, surface


def _roots_73_3(rng: random.Random):
    n = rng.choice([3, 4, 6, 8, 12])
    d = {3: 3, 4: rng.choice([2, 3]), 6: 3, 8: 2, 12: 3}[n]
    check, side_str = _roots_check(n, d, rng)
    answer = f"side2={side_str}"
    # `|Disc|^2={side_str}` is the answer under another name.
    surface = f"n={n}, d={d}, pair={check['side_pair']}"
    return [check], answer, surface


def _transform_73_4(rng: random.Random):
    a = _g(*rng.choice([(0, 1), (0, -1), (1, 1), (1, -1), (2, 0), (-1, 0), (0, 2), (1, 2)]))
    b = _gdraw(rng, span=3, dens=(1,))
    z = _gdraw(rng, span=3, dens=(1, 2))
    w = _gadd(_gmul(a, z), b)
    expr = [["mul", _g4(a), _g4(z)], ["add", "prev", _g4(b)]]
    surface_expr = f"w=({_gfmt(a)})z+({_gfmt(b)}), z={_gfmt(z)}"
    if rng.random() < 0.4:
        c = _g(*rng.choice([(0, 1), (0, -1), (-1, 0), (1, 1)]))
        w = _gmul(w, c)
        expr.append(["mul", "prev", _g4(c)])
        surface_expr += f", then *({_gfmt(c)})"
    check = {"op": "gaussian_rat_arith", "expr": expr, "result": _g4(w)}
    answer = f"w={_gfmt(w)}"
    # `-> {w}` was the answer, arrow and all.
    surface = surface_expr
    return [check], answer, surface


def _circle_line_73_5(rng: random.Random):
    z = _gdraw(rng, span=4, dens=(1, 2))
    mode = rng.choice(["circle", "line", "both"])
    check: dict = {"op": "complex_circle_line", "z": _g4(z)}
    verdicts = []
    loci = []
    if mode in ("circle", "both"):
        center = _gdraw(rng, span=3, dens=(1,))
        d2 = _gmod2(_gsub(z, center))
        on_circle = rng.random() < 0.6
        r2 = d2 if on_circle else d2 + Fraction(rng.choice([1, 2]), rng.choice([1, 2]))
        check.update({"center": _g4(center), "r2": _fr(r2), "on_circle": on_circle})
        verdicts.append(f"on_circle={on_circle}")
        loci.append(f"|z-({_gfmt(center)})|^2={r2}")
    if mode in ("line", "both"):
        alpha = _gdraw_nonzero(rng, span=3, dens=(1,))
        k_true = _gmul(alpha, z)[0]
        on_line = rng.random() < 0.6
        k = k_true if on_line else k_true + 1
        check.update({"alpha": _g4(alpha), "k": _fr(k), "on_line": on_line})
        verdicts.append(f"on_line={on_line}")
        loci.append(f"Re(({_gfmt(alpha)})z)={k}")
    answer = ",".join(verdicts)
    # The surface WAS `z={z}, {answer}` -- the point and then the verdicts,
    # verbatim, on 100% of draws. The loci are the instance: the question now
    # states the circle and/or the line and the membership has to be tested.
    surface = f"z={_gfmt(z)}, " + ", ".join(loci)
    return [check], answer, surface


def _conj_pair_73_6(rng: random.Random):
    # D-12 (2026-08-01). a in -3..3 x b in +-1..3 = 42 roots, 84 instances over
    # the two lanes, saturated at 400 draws. Both lanes render a fixed number of
    # lines (the polynomial is degree <= 2 either way), so the span costs only
    # digits: a**2+b**2 stays under 162 and 2a under 18 at +-9, and the stage
    # measured 330 tokens worst-of-400 before the widening.
    a = rng.randint(-9, 9)
    b = rng.choice([x for x in range(-9, 10) if x])
    if rng.random() < 0.6:
        # p(x) = x^2 - 2a x + (a^2 + b^2): real coefficients, root a + bi.
        coeffs = [[a * a + b * b, 1, 0, 1], [-2 * a, 1, 0, 1], [1, 1, 0, 1]]
        conj_forced = True
        answer = "conj_forced"
        surface = (f"p=x^2-({2 * a})x+({a * a + b * b}), root={a}{b:+d}i")
    else:
        # p(x) = x - (a + bi): non-real coefficient, conjugate not forced.
        coeffs = [[-a, 1, -b, 1], [1, 1, 0, 1]]
        conj_forced = False
        answer = "conj_not_forced"
        # "real coeffs"/"non-real coeff" WAS the verdict (`conj_forced` vs
        # `conj_not_forced`) stated as a given -- and p is written out, so
        # whether its coefficients are real is visible in the polynomial.
        # `{a}+{b}i` printed `-1+-1i` for negative b. One glyph per sign.
        surface = f"p=x-({a}{b:+d}i), root={a}{b:+d}i"
    check = {"op": "conj_pair_gate", "coeffs": coeffs, "root": [a, 1, b, 1],
             "conj_forced": conj_forced}
    return [check], answer, surface


def _mobius_73_7(rng: random.Random):
    while True:
        a = _gdraw(rng, span=2, dens=(1,))
        b = _gdraw(rng, span=2, dens=(1,))
        c = _gdraw_nonzero(rng, span=2, dens=(1,))
        d = _gdraw(rng, span=2, dens=(1,))
        if _gsub(_gmul(a, d), _gmul(b, c)) != _g(0, 0):
            break
    check = {"op": "mobius_eval", "a": _g4(a), "b": _g4(b), "c": _g4(c), "d": _g4(d)}
    map_str = f"({_gfmt(a)})z+({_gfmt(b)}) / ({_gfmt(c)})z+({_gfmt(d)})"
    if rng.random() < 0.3:
        pole = _gdiv(_g(0, 0), c) if d == _g(0, 0) else _gdiv((-d[0], -d[1]), c)
        check.update({"z": _g4(pole), "expect_undefined": True})
        answer = "pole"
        surface = f"{map_str}, z={_gfmt(pole)}"
    else:
        # Token-budget fix (2026-07-25): z used to be drawn with dens=(1, 2),
        # i.e. allowed to be a half-integer. A half-integer z propagates a
        # "/2" (then "/4") fraction into az, cz, the modulus and the
        # numerator -- one instance choice inflating every line of the
        # derivation, not just its own (527 worst-case tokens). z is now
        # integer-only; a,b,c,d already were. The quotient still lands on
        # genuine fractions from the division itself (see the worked
        # example in the docstring-adjacent test), so this narrows the
        # instance without collapsing the answer distribution.
        z = _gdraw(rng, span=2, dens=(1,))
        while _gadd(_gmul(c, z), d) == _g(0, 0):
            z = _gdraw(rng, span=2, dens=(1,))
        result = _gdiv(_gadd(_gmul(a, z), b), _gadd(_gmul(c, z), d))
        check.update({"z": _g4(z), "result": _g4(result)})
        answer = f"w={_gfmt(result)}"
        # Token-budget fix (2026-07-25): surface used to end "-> {result}",
        # echoing the answer verbatim into both the `given:` line and the
        # question text (verified_goal._question interpolates `surface`
        # straight in) -- an answer leak, not just wasted tokens. The map
        # and the evaluation point z are the true givens; the result is not.
        surface = f"{map_str}, z={_gfmt(z)}"
    return [check], answer, surface


def _assembly_73_8(rng: random.Random):
    d = rng.choice([2, 3])
    roots_check, _side_str = _roots_check(4, d, rng)
    # "review": True -- see verified_goal_steps_c1._roots_of_unity -- lets the
    # renderer state the two root values directly instead of re-deriving them
    # via cos/sin (already taught in full at 73.3; this is an Assembly stage
    # combining leaves, not re-teaching roots of unity).
    roots_check["review"] = True
    unit_roots = [_g(1, 0), _g(0, 1), _g(-1, 0), _g(0, -1)]
    z = rng.choice(unit_roots)
    a = _g(*rng.choice([(0, 1), (1, 1), (2, 0), (1, -1), (0, -2)]))
    b = _gdraw(rng, span=3, dens=(1,))
    w = _gadd(_gmul(a, z), b)
    arith = {
        "op": "gaussian_rat_arith",
        "expr": [["mul", _g4(a), _g4(z)], ["add", "prev", _g4(b)]],
        "result": _g4(w),
    }
    # |z| = 1 for a 4th root of unity, so |w - b|^2 = |a|^2 exactly.
    r2 = _gmod2(a)
    circle = {"op": "complex_circle_line", "z": _g4(w), "center": _g4(b),
              "r2": _fr(r2), "on_circle": True}
    answer = f"w={_gfmt(w)}"
    # Token-budget fix (2026-07-25): surface used to restate side2, w and r2
    # -- all three DERIVED quantities (side_str/r2 from roots_check.diff and
    # circle radius, w the actual answer) -- verbatim. Since `_question()`
    # interpolates `surface` straight into the visible question, that was an
    # answer leak in the question itself, not just a token-budget cost.
    # Surface now states only the true givens for the leaf carrying the
    # answer (gaussian_rat_arith): the affine map and the root z it applies
    # to. "4th roots" was pure narration -- z's numeric value already grounds
    # the question -- and `d` is not even narration that means anything:
    # every 4th root of unity is rational (q=0 in the (p+q*sqrt d)
    # representation -- see _ROOT_TABLES[4]), so it never appears in any
    # rendered quantity here at all.
    surface = f"w=({_gfmt(a)})({_gfmt(z)})+({_gfmt(b)})"
    return [roots_check, arith, circle], answer, surface


def _complex73_data(stage: str, title: str, case_name: str, rng: random.Random):
    family = "verified_complex_" + stage.replace(".", "_")

    if stage == "73.1":
        checks, answer, surface = _arith_73_1(rng)
    elif stage == "73.2":
        checks, answer, surface = _demoivre_73_2(rng)
    elif stage == "73.3":
        checks, answer, surface = _roots_73_3(rng)
    elif stage == "73.4":
        checks, answer, surface = _transform_73_4(rng)
    elif stage == "73.5":
        checks, answer, surface = _circle_line_73_5(rng)
    elif stage == "73.6":
        checks, answer, surface = _conj_pair_73_6(rng)
    elif stage == "73.7":
        checks, answer, surface = _mobius_73_7(rng)
    else:  # 73.8 Complex Geometry Assembly -- C3
        checks, answer, surface = _assembly_73_8(rng)

    data = {
        "family": family, "case": case_name, "substage": stage, "answer": answer,
        "certifies_leaf": "L_cx", "check_id": _CHECK_ID_73, "surface": surface,
        "checks": checks,
    }
    return family, answer, data


register_root(72, _functions72_data)
register_root(73, _complex73_data)
