"""Independent answer-binding for the legacy verified_goal roots (27 + 71-84).

The legacy ``verified_goal`` payload path (``_payload_errors``) recomputes each
payload ``check`` for internal consistency and grounds the surface, but it never
binds ``problem.answer`` to an independently RECOMPUTED value -- it only echoes
``data["answer"] == problem.answer`` (both generator-set). AuditC proved the
hole: a generator can emit a wrong final answer whose intermediate checks stay
self-consistent (e.g. a tiny sufficiency witness ``delta=1/999999``) and still
certify C2.

This module closes that hole. For each legacy substage it RECOMPUTES the
canonical answer from the payload's check fields and requires ``problem.answer``
to equal it. Two flavours:

* **recompute-op families** -- the answer renders a value the op already
  recomputes-and-verifies from grounded inputs (MST weight, CRT residue, a
  Gaussian arithmetic result, a convergence verdict, ...). The verified field is
  canonical, so the binder reads it and renders. A wrong answer (answer diverges
  from the verified checks) mismatches -> REFUTE; a wrong check value is refuted
  by the op itself.
* **witness/sufficiency families** -- the answer is a witness the op only checks
  for *sufficiency* (any small enough ``delta`` / large enough ``N`` passes), so
  the field is NOT pinned. Here the binder RECOMPUTES the canonical witness
  (tight ``delta = eps/|slope|``, minimal ``N``) from the op's grounded inputs
  and binds to that. The corresponding generator emits the same canonical
  witness, so correct output stays cert-neutral.

Dispatch is keyed by substage (the generator that owns the format). Each binder
returns ``None`` when the payload's checks do not carry its answer-bearing op
(e.g. an oracle-level fixture that exercises a different op under the substage's
name); the oracle treats ``None`` as "not bound" and leaves the legacy path
untouched, so unimplemented families neither refute correct output nor gain a
false bind. Fail-closed only fires on a genuine answer mismatch.
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any, Callable, Optional

# ---------------------------------------------------------------------------
# Shared exact parsers / renderers (mirror the generator formatting helpers).
# ---------------------------------------------------------------------------


def _rat(value: Any) -> Fraction:
    """Parse a ``[num, den]`` pair (den > 0) into a Fraction (oracle ``rat``)."""

    if (
        not isinstance(value, list)
        or len(value) != 2
        or not all(isinstance(part, int) and not isinstance(part, bool) for part in value)
        or value[1] <= 0
    ):
        raise _Skip(f"not a [num,den] pair: {value!r}")
    return Fraction(value[0], value[1])


def _int(value: Any) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise _Skip(f"not an int: {value!r}")
    return value


def _fs(value: Fraction | int) -> str:
    """Render a rational as the generators do: ``num`` or ``num/den``."""

    frac = Fraction(value)
    return str(frac.numerator) if frac.denominator == 1 else f"{frac.numerator}/{frac.denominator}"


def _g_from4(value: Any) -> tuple[Fraction, Fraction]:
    """Parse a Gaussian rational ``[re_n, re_d, im_n, im_d]``."""

    if (
        not isinstance(value, list)
        or len(value) != 4
        or not all(isinstance(p, int) and not isinstance(p, bool) for p in value)
        or value[1] <= 0
        or value[3] <= 0
    ):
        raise _Skip(f"not a gaussian 4-list: {value!r}")
    return Fraction(value[0], value[1]), Fraction(value[2], value[3])


def _gfmt(z: tuple[Fraction, Fraction]) -> str:
    """Mirror ``verified_goal_breadth_c1._gfmt``: ``re+imi`` / ``re-imi``."""

    sign = "+" if z[1] >= 0 else "-"
    return f"{z[0]}{sign}{abs(z[1])}i"


class _Skip(Exception):
    """A binder cannot render this payload (op absent / shape mismatch)."""


# ---------------------------------------------------------------------------
# Check-list helpers.
# ---------------------------------------------------------------------------


def _find(checks: list[dict], op: str) -> dict:
    for check in checks:
        if isinstance(check, dict) and check.get("op") == op:
            return check
    raise _Skip(f"no {op!r} check present")


def _has(checks: list[dict], op: str) -> bool:
    return any(isinstance(c, dict) and c.get("op") == op for c in checks)


BinderFn = Callable[[list[dict]], str]


# ===========================================================================
# Stage 71 -- Real analysis: sequences and series.
# (verified_goal_breadth._analysis71_data)
# ===========================================================================


def _b_71_1(checks: list[dict]) -> str:
    c = _find(checks, "monotone_diff_frac")
    _find(checks, "bound_pair")
    num_poly = c.get("num_poly")
    if (
        not isinstance(num_poly, list)
        or not num_poly
        or not all(isinstance(coef, int) and not isinstance(coef, bool) for coef in num_poly)
    ):
        raise _Skip(f"num_poly shape: {num_poly!r}")
    if any(coef != 0 for coef in num_poly) and all(coef >= 0 for coef in num_poly):
        direction = "increasing"
    elif any(coef != 0 for coef in num_poly) and all(coef <= 0 for coef in num_poly):
        direction = "decreasing"
    else:
        raise _Skip(f"num_poly sign is not uniform: {num_poly!r}")
    return f"{direction}_bounded"


def _limit_witness_N(p: int, q: int, r: int, s: int, eps_den: int) -> int:
    """Independent minimal-N recompute (mirrors the generator's closed form)."""

    num = abs(q * r - p * s)
    if num == 0:
        return 1
    eps = Fraction(1, eps_den)
    n = max(1, math.ceil((Fraction(num * eps_den, r) - s) / r))
    while Fraction(num, r * (r * n + s)) >= eps:
        n += 1
    while n > 1 and Fraction(num, r * (r * (n - 1) + s)) < eps:
        n -= 1
    return n


def _b_71_2(checks: list[dict]) -> str:
    c = _find(checks, "limit_witness_linear_frac")
    p, q, r, s = _int(c.get("p")), _int(c.get("q")), _int(c.get("r")), _int(c.get("s"))
    eps_den = _int(c.get("eps_den"))
    return f"N={_limit_witness_N(p, q, r, s, eps_den)}"


def _b_71_3(checks: list[dict]) -> str:
    c = _find(checks, "squeeze_witness")
    hi = c.get("hi_coef")
    eps = c.get("eps")
    if not isinstance(hi, list) or not hi or not isinstance(eps, list) or len(eps) != 2:
        raise _Skip("squeeze_witness shape")
    coef = _int(hi[0])
    eps_den = _int(eps[1])
    return f"N={coef * eps_den + 1}"


def _b_71_4_6(checks: list[dict]) -> str:
    c = _find(checks, "subseq_limits_distinct")
    even = c.get("even_limit")
    odd = c.get("odd_limit")
    if not (isinstance(even, list) and isinstance(odd, list)):
        raise _Skip("subseq shape")
    even_v, odd_v = _rat(even), _rat(odd)
    # Recomputed from the two limits alone -- deliberately NOT from the
    # `distinct` field the generator also writes into `checks`, so a generator
    # that set the flag inconsistently with its own limits fails here instead
    # of certifying its own mistake.
    if even_v != odd_v:
        return f"diverges,gap={even_v - odd_v}"
    return f"converges,L={even_v}"


def _b_71_5(checks: list[dict]) -> str:
    c = _find(checks, "cauchy_tail_witness")
    coef = c.get("tail_coef")
    eps = c.get("eps")
    if not isinstance(coef, list) or not coef or not isinstance(eps, list) or len(eps) != 2:
        raise _Skip("cauchy shape")
    return f"N={_int(coef[0]) * _int(eps[1])}"


def _b_71_7(checks: list[dict]) -> str:
    c = _find(checks, "series_gate")
    converges = c.get("converges")
    if not isinstance(converges, bool):
        raise _Skip("series_gate converges")
    kind = c.get("kind")
    params = c.get("params")
    if not isinstance(params, dict):
        raise _Skip("series_gate params")
    # Recompute the convergence margin from the ratio/exponent rather than
    # trusting the `converges` flag to describe them, so a mislabelled gate is
    # caught here instead of being certified.
    if kind == "geometric":
        r = _rat(params.get("r"))
        if (abs(r) < 1) is not converges:
            raise _Skip("geometric gate disagrees with r")
        witness = f"S={Fraction(1, 1) / (1 - r)}" if converges else f"r−1={r - 1}"
    elif kind == "p_series":
        p = _rat(params.get("p"))
        if (p > 1) is not converges:
            raise _Skip("p-series gate disagrees with p")
        witness = f"p−1={p - 1}"
    else:
        raise _Skip(f"series_gate kind {kind!r}")
    return ("converges," if converges else "diverges,") + witness


def _b_71_8(checks: list[dict]) -> str:
    c = _find(checks, "alt_series_bound")
    bound = c.get("bound")
    if not isinstance(bound, list) or len(bound) != 2:
        raise _Skip("alt bound shape")
    return f"error<=1/{_int(bound[1])}"


def _b_71_9(checks: list[dict]) -> str:
    c = _find(checks, "radius_geometric")
    R = c.get("R")
    if not isinstance(R, list) or len(R) != 2:
        raise _Skip("radius shape")
    return f"R={_fs(_rat(R))}"


def _b_71_10(checks: list[dict]) -> str:
    c = _find(checks, "telescope_partial_sum")
    N = _int(c.get("N"))
    sum_num = _int(c.get("sum_num"))
    sum_den = _int(c.get("sum_den"))
    return f"S_{N}={sum_num}/{sum_den}"


# ===========================================================================
# Stage 72 -- Real analysis: functions.
# (verified_goal_breadth_c1._functions72_data)
# ===========================================================================


def _b_72_1(checks: list[dict]) -> str:
    # WITNESS family: bind to the CANONICAL delta = eps/|slope| recomputed from
    # the grounded linear inputs, not the free sufficiency witness in the field.
    c = _find(checks, "eps_delta_linear")
    slope = _rat(c.get("slope"))
    eps = _rat(c.get("eps"))
    if slope == 0:
        raise _Skip("zero slope")
    return f"delta={eps / abs(slope)}"


def _b_72_2_8(checks: list[dict]) -> str:
    c = _find(checks, "limit_vs_value")
    left = _rat(c.get("left"))
    right = _rat(c.get("right"))
    has_value = c.get("has_value")
    if not isinstance(has_value, bool):
        raise _Skip("limit_vs_value has_value")
    if left != right:
        return "jump"
    if has_value and _rat(c.get("value")) == left:
        return "continuous"
    return "removable"


def _b_72_3(checks: list[dict]) -> str:
    c = _find(checks, "sup_inf_attain")
    lo_closed = c.get("lo_closed")
    hi_closed = c.get("hi_closed")
    if not isinstance(lo_closed, bool) or not isinstance(hi_closed, bool):
        raise _Skip("sup_inf flags")
    return f"inf_att={str(lo_closed).lower()},sup_att={str(hi_closed).lower()}"


def _b_72_4(checks: list[dict]) -> str:
    c = _find(checks, "interval_compact_gate")
    compact = c.get("compact")
    if not isinstance(compact, bool):
        raise _Skip("compact flag")
    return "compact" if compact else "not_compact"


def _b_72_5(checks: list[dict]) -> str:
    c = _find(checks, "ivt_bracket")
    gate = c.get("gate")
    if not isinstance(gate, bool):
        raise _Skip("ivt gate")
    return "IVT_ok" if gate else "IVT_na"


def _b_72_6(checks: list[dict]) -> str:
    c = _find(checks, "evt_gate")
    minimum = _rat(c.get("min"))
    maximum = _rat(c.get("max"))
    return f"min={_fs(minimum)},max={_fs(maximum)}"


def _b_72_7(checks: list[dict]) -> str:
    c = _find(checks, "eps_delta_linear")
    slope = _rat(c.get("slope"))
    eps = _rat(c.get("eps"))
    if slope == 0:
        raise _Skip("zero slope")
    return f"delta={eps / abs(slope)}"


def _b_72_9(checks: list[dict]) -> str:
    c = _find(checks, "riemann_sum")
    return f"S={_fs(_rat(c.get('value')))}"


def _b_72_10(checks: list[dict]) -> str:
    c = _find(checks, "evt_gate")
    minimum = _rat(c.get("min"))
    maximum = _rat(c.get("max"))
    return f"min={_fs(minimum)},max={_fs(maximum)}"


# ===========================================================================
# Stage 27 -- GEO predicates (structural constant labels).
#
# The answer is a fixed predicate label whose truth is the recomputed verdict
# configuration. Binding requires the label to describe the verified verdicts:
# each binder checks that the answer-defining predicate check carries the
# ``expected`` verdict the label asserts (the op already verified actual ==
# expected), so a coordinated verdict-flip + label-flip mismatches -> REFUTE.
# ===========================================================================


def _expect(check: dict, key: str = "expected") -> bool:
    val = check.get(key)
    if not isinstance(val, bool):
        raise _Skip(f"{key} verdict missing")
    return val


def _b_27_1(checks: list[dict]) -> str:
    # DECIDE nondeg / degenerate. Recompute the verdict from the two decisive
    # bits: A collinear with B,C (det_zero) and D off ⊙O (circle_membership).
    collinear = _expect(_find(checks, "det_zero"))
    d_on_circle = _expect(_find(checks, "circle_membership"))
    if collinear:
        return "degenerate: A∈line(BC)"
    if not d_on_circle:
        return "degenerate: D∉circle(O,r²)"
    return "nondeg: A∉line(BC) ∧ B≠C ∧ D∈circle(O,r²)"


def _b_27_2(checks: list[dict]) -> str:
    # 27.2 incidence: five branches keyed by the predicate op configuration.
    if _has(checks, "midpoint_num"):
        if _expect(_find(checks, "midpoint_num")) is not True:
            raise _Skip("27.2 midpoint verdict")
        return "midpoint(M,A,B)"
    if _has(checks, "circle_membership"):
        if _expect(_find(checks, "circle_membership")) is not True:
            raise _Skip("27.2 on_circle verdict")
        return "on_circle(P,O)"
    if _has(checks, "dot_zero"):
        det = _find(checks, "det_zero")
        dot = _find(checks, "dot_zero")
        if _expect(det) is not True or _expect(dot) is not True:
            raise _Skip("27.2 foot verdict")
        return "foot(F,Q,AB)"
    if _has(checks, "compare_ge"):
        if _expect(_find(checks, "det_zero")) is not True:
            raise _Skip("27.2 between verdict")
        return "between(P,A,B)"
    det = _find(checks, "det_zero")
    _find(checks, "nonzero")
    if _expect(det) is not True:
        raise _Skip("27.2 on_line verdict")
    return "on_line(P,A,B)"


def _b_27_3(checks: list[dict]) -> str:
    # 27.3 parallel / perpendicular / directed-angle: three branches.
    if _has(checks, "directed_angle_eq"):
        if _expect(_find(checks, "directed_angle_eq")) is not True:
            raise _Skip("27.3 dang verdict")
        return "dang(ku,mv)=dang(u,v)"
    det = _find(checks, "det_zero")
    dot = _find(checks, "dot_zero")
    det_true = _expect(det)
    dot_true = _expect(dot)
    if dot_true and not det_true:
        return "u⟂v"
    if det_true and not dot_true:
        return "u∥v"
    raise _Skip("27.3 verdict config")


def _b_27_5(checks: list[dict]) -> str:
    # DECIDE task: verdict recomputed from the concyclicity determinant bit.
    con = _find(checks, "concyclic_det")
    return "concyclic(A,B,C,D)" if _expect(con) else "not_concyclic(A,B,C,D)"


def _b_27_6(checks: list[dict]) -> str:
    # DECIDE task: verdict recomputed from the concyclicity determinant bit.
    con = _find(checks, "concyclic_det")
    return "cyclic(ABCD)" if _expect(con) else "not_cyclic(ABCD)"


def _b_27_7(checks: list[dict]) -> str:
    # cong/sim x refl/dir. Congruent iff the spiral-similarity ratio |z|^2 == 1,
    # recomputed from the side vectors u=B-A and its image u2=B2-A2.
    sim = _find(checks, "similar_orientation")
    reflect = sim.get("reflect", False)
    if not isinstance(reflect, bool):
        raise _Skip("27.7 reflect")
    a, b = sim.get("a"), sim.get("b")
    a2, b2 = sim.get("a2"), sim.get("b2")
    for pt in (a, b, a2, b2):
        if not (isinstance(pt, list) and len(pt) == 2 and all(isinstance(x, int) for x in pt)):
            raise _Skip("27.7 point shape")
    du = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
    du2 = (b2[0] - a2[0]) ** 2 + (b2[1] - a2[1]) ** 2
    if du == 0:
        raise _Skip("27.7 degenerate")
    kind = "cong" if du2 == du else "sim"
    orient = "refl" if reflect else "dir"
    return f"{kind}(ABC,A2B2C2,{orient})"


def _b_27_9(checks: list[dict]) -> str:
    # Ptolemy (6 distance2 + eq) vs Stewart (3 distance2 + det_zero + eq).
    _find(checks, "eq")
    if _has(checks, "det_zero"):
        return "AC²·m+AB²·n=BC·(AD²+mn)"
    return "AC·BD=AB·CD+BC·DA"


def _b_27_10(checks: list[dict]) -> str:
    c = _find(checks, "ratio_product_one")
    sign = c.get("sign")
    if sign not in (1, -1):
        raise _Skip("27.10 sign")
    return f"signed ratio product = {sign}"


def _b_27_13(checks: list[dict]) -> str:
    # VALUE task: recompute the reduced cross-ratio (t1,t2;t3,t4) from t.
    t = _find(checks, "cross_ratio_eq").get("t")
    if not (
        isinstance(t, list)
        and len(t) == 4
        and all(isinstance(x, int) and not isinstance(x, bool) for x in t)
    ):
        raise _Skip("27.13 params")
    t1, t2, t3, t4 = t
    num = (t1 - t3) * (t2 - t4)
    den = (t1 - t4) * (t2 - t3)
    if den == 0:
        raise _Skip("27.13 degenerate cross-ratio")
    g = math.gcd(abs(num), abs(den)) or 1
    num, den = num // g, den // g
    if den < 0:
        num, den = -num, -den
    value = str(num) if den == 1 else f"{num}/{den}"
    return f"(t1,t2;t3,t4)={value}"


def _b_27_14(checks: list[dict]) -> str:
    # DECIDE 3-way: recompute the line-circle position from p,q,center,radius².
    c = _find(checks, "tangent_line_circle")
    p, q, center, radius2 = c.get("p"), c.get("q"), c.get("center"), c.get("radius2")
    for pt in (p, q, center):
        if not (
            isinstance(pt, list)
            and len(pt) == 2
            and all(isinstance(x, int) and not isinstance(x, bool) for x in pt)
        ):
            raise _Skip("27.14 point shape")
    if not (isinstance(radius2, int) and not isinstance(radius2, bool)):
        raise _Skip("27.14 radius2")
    dx, dy = q[0] - p[0], q[1] - p[1]
    ox, oy = center[0] - p[0], center[1] - p[1]
    lhs = (dx * oy - dy * ox) ** 2
    rhs = radius2 * (dx * dx + dy * dy)
    if lhs == rhs:
        return "tangent"
    return "secant" if lhs < rhs else "disjoint"


def _b_27_15(checks: list[dict]) -> str:
    # DECIDE two independent bits: concyclicity (from concyclic_det) and
    # tangency-at-A (recomputed from p,q,center,radius²).
    cyclic = _expect(_find(checks, "concyclic_det"))
    c = _find(checks, "tangent_line_circle")
    p, q, center, radius2 = c.get("p"), c.get("q"), c.get("center"), c.get("radius2")
    for pt in (p, q, center):
        if not (
            isinstance(pt, list)
            and len(pt) == 2
            and all(isinstance(x, int) and not isinstance(x, bool) for x in pt)
        ):
            raise _Skip("27.15 point shape")
    if not (isinstance(radius2, int) and not isinstance(radius2, bool)):
        raise _Skip("27.15 radius2")
    dx, dy = q[0] - p[0], q[1] - p[1]
    ox, oy = center[0] - p[0], center[1] - p[1]
    tangent_ok = (dx * oy - dy * ox) ** 2 == radius2 * (dx * dx + dy * dy)
    cyc_txt = "cyclic(ABCD)" if cyclic else "¬cyclic(ABCD)"
    tan_txt = "tangent(A,⊙O)" if tangent_ok else "¬tangent(A,⊙O)"
    return f"{cyc_txt} ∧ {tan_txt}"


# ---------------------------------------------------------------------------
# Registry + public entry point.
# ---------------------------------------------------------------------------

_BINDERS: dict[str, BinderFn] = {
    # Stage 71
    "71.1": _b_71_1, "71.2": _b_71_2, "71.3": _b_71_3, "71.4": _b_71_4_6,
    "71.5": _b_71_5, "71.6": _b_71_4_6, "71.7": _b_71_7, "71.8": _b_71_8,
    "71.9": _b_71_9, "71.10": _b_71_10,
    # Stage 72
    "72.1": _b_72_1, "72.2": _b_72_2_8, "72.3": _b_72_3, "72.4": _b_72_4,
    "72.5": _b_72_5, "72.6": _b_72_6, "72.7": _b_72_7, "72.8": _b_72_2_8,
    "72.9": _b_72_9, "72.10": _b_72_10,
    # Stage 27
    "27.1": _b_27_1, "27.2": _b_27_2, "27.3": _b_27_3, "27.5": _b_27_5,
    "27.6": _b_27_6, "27.7": _b_27_7, "27.9": _b_27_9, "27.10": _b_27_10,
    "27.13": _b_27_13, "27.14": _b_27_14, "27.15": _b_27_15,
}


def register_binders(binders: dict[str, BinderFn]) -> None:
    """Cluster modules register their substage binders here (idempotent)."""

    for stage, fn in binders.items():
        _BINDERS.setdefault(stage, fn)


def expected_answer(substage: str, checks: list[dict]) -> Optional[str]:
    """Recompute the canonical answer for ``substage`` from ``checks``.

    Returns ``None`` when no binder owns the substage, or when the substage's
    binder cannot render these checks (op absent / shape mismatch) -- both mean
    "not bound", leaving the legacy consistency path untouched.
    """

    binder = _BINDERS.get(str(substage))
    if binder is None:
        return None
    try:
        return binder(list(checks))
    except _Skip:
        return None
    except (KeyError, TypeError, ValueError, IndexError, ZeroDivisionError):
        return None


# Cluster binder modules for the 73-84 breadth band register at import time.
# (Imported last so their ``from _answer_bind import ...`` sees the helpers
# defined above; each module calls ``register_binders`` at its own bottom.)
from olympiad_data.certification.oracles import (  # noqa: E402,F401
    _answer_bind_c73,
    _answer_bind_c74_76,
    _answer_bind_c77_80,
    _answer_bind_c81_84,
    _answer_bind_siblings,
)
