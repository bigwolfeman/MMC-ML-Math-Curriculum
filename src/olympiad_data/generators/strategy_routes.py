"""Route-then-execute recompute registry for Stage 17 strategy selection.

The Stage 17 redesign (.agents/notes/archived/ai-notes/07-19-2026/Teens-Trace-Grammar/band_B/
family_17_strategy_selection.md) makes strategy *selection* honest by
**executing** the chosen opening 1-3 steps to a computed answer. The named
skill (which route to open with) is still taught by the emitted ``route:`` atom,
but a wrong route can no longer reach the right answer by liturgy: the answer is
the numeric outcome of the route actually carried out.

This module is the single source of truth for that arithmetic. Both the
generator (``strategy_recognition.py`` and the Stage-17 slice of
``olympiad_capstone.py``) and the certification oracle
(``certification/oracles/mixed.py``) import ``recompute`` here. The oracle
recomputes from the structured inputs carried on ``Problem.cert_payload`` and
compares against the stated ``Problem.answer`` — so a tampered answer is refuted
even though generator and oracle share this algorithm; the *independence* is
from the stored answer, not from the code.

An **independent** third reimplementation lives in the gate harness
(``scratchpad/gate_fam17.py``); that is where genuine algorithmic independence
is checked (the "independent arithmetic checker" gate).
"""

from __future__ import annotations

import math
from typing import Any, Callable


class RouteError(ValueError):
    """A route recompute could not be performed on the given inputs."""


def _fmt(value: int) -> str:
    return f"{value:,}"


# ---------------------------------------------------------------------------
# route recompute functions: params dict -> (answer_str, numeric_answer|None)
# ---------------------------------------------------------------------------


def _exact_solve(p: dict[str, Any]) -> tuple[str, float | None]:
    # (x - root)^2 = 0  ->  x = root
    root = int(p["root"])
    return _fmt(root), float(root)


def _bound(p: dict[str, Any]) -> tuple[str, float | None]:
    # min of q(x) = x^2 + b x + c, b even  ->  c - b^2/4
    b, c = int(p["b"]), int(p["c"])
    if b % 2 != 0:
        raise RouteError("bound route requires an even linear coefficient")
    minimum = c - (b * b) // 4
    return _fmt(minimum), float(minimum)


def _coordinate_intersection(p: dict[str, Any]) -> tuple[str, float | None]:
    # circle x^2 + y^2 = r^2 intersect line y = c  ->  #points in {0,1,2}
    r, c = int(p["r"]), int(p["c"])
    if c * c < r * r:
        count = 2
    elif c * c == r * r:
        count = 1
    else:
        count = 0
    return _fmt(count), float(count)


def _synthetic_cyclic(p: dict[str, Any]) -> tuple[str, float | None]:
    # cyclic ABCD, angle_A given  ->  angle_C = 180 - angle_A
    angle = int(p["angle"])
    opposite = 180 - angle
    return _fmt(opposite), float(opposite)


def _direct_count_subsets(p: dict[str, Any]) -> tuple[str, float | None]:
    # #subsets of an n-set = 2^n
    n = int(p["n"])
    count = 2 ** n
    return _fmt(count), float(count)


def _recurrence_tiling(p: dict[str, Any]) -> tuple[str, float | None]:
    # tilings of 1xn board by monomers/dominoes: T(1)=1, T(2)=2, T=T-1+T-2
    n = int(p["n"])
    if n < 1:
        raise RouteError("tiling length must be >= 1")
    a, b = 1, 2  # T(1), T(2)
    if n == 1:
        value = 1
    elif n == 2:
        value = 2
    else:
        for _ in range(n - 2):
            a, b = b, a + b
        value = b
    return _fmt(value), float(value)


def _crt(p: dict[str, Any]) -> tuple[str, float | None]:
    # least x >= 0 with x = a (mod m1), x = b (mod m2), gcd(m1,m2)=1
    a, m1, b, m2 = int(p["a"]), int(p["m1"]), int(p["b"]), int(p["m2"])
    if math.gcd(m1, m2) != 1:
        raise RouteError("crt route requires coprime moduli")
    inv = pow(m1, -1, m2)
    t = ((b - a) * inv) % m2
    x = (a + m1 * t) % (m1 * m2)
    return _fmt(x), float(x)


def _finite_bound_divisors(p: dict[str, Any]) -> tuple[str, float | None]:
    # #ordered pairs (x,y), 0<x<=y, xy=N
    n = int(p["N"])
    if n <= 0:
        raise RouteError("divisor count requires N > 0")
    count = 0
    x = 1
    while x * x <= n:
        if n % x == 0:
            count += 1
        x += 1
    return _fmt(count), float(count)


def _modular_table(p: dict[str, Any]) -> tuple[str, float | None]:
    # #{x in 0..m-1 : x^2 = t (mod m)}
    t, m = int(p["t"]), int(p["m"])
    if m <= 0:
        raise RouteError("modular table requires modulus > 0")
    count = sum(1 for x in range(m) if (x * x) % m == t % m)
    return _fmt(count), float(count)


def _residue_invariant(p: dict[str, Any]) -> tuple[str, float | None]:
    # invariant residue of start under moves that are all 0 mod `mod`
    start, mod = int(p["start"]), int(p["mod"])
    if mod <= 0:
        raise RouteError("residue invariant requires modulus > 0")
    r = start % mod
    return f"{_fmt(r)} (mod {_fmt(mod)})", None


def _symmetric_substitution(p: dict[str, Any]) -> tuple[str, float | None]:
    # x + 1/x = s  ->  x^2 + 1/x^2 = s^2 - 2
    s = int(p["s"])
    value = s * s - 2
    return _fmt(value), float(value)


def _inner_substitution(p: dict[str, Any]) -> tuple[str, float | None]:
    # (x+shift)^2 + P (x+shift) + Q = 0 with integer u-roots ru1, ru2
    # -> x-roots = ru - shift, sorted ascending
    shift = int(p["shift"])
    ru = sorted({int(p["ru1"]), int(p["ru2"])})
    roots = sorted(u - shift for u in ru)
    return ", ".join(_fmt(x) for x in roots), None


def _ptolemy(p: dict[str, Any]) -> tuple[str, float | None]:
    # cyclic ABCD: AC*BD = AB*CD + BC*DA  ->  BD
    ab, cd, bc, da, ac = (int(p[k]) for k in ("AB", "CD", "BC", "DA", "AC"))
    numerator = ab * cd + bc * da
    if ac == 0 or numerator % ac != 0:
        raise RouteError("ptolemy route requires an integer diagonal")
    bd = numerator // ac
    return _fmt(bd), float(bd)


def _am_gm(p: dict[str, Any]) -> tuple[str, float | None]:
    # min of k/x + x for x>0 is 2*sqrt(k) (k a perfect square)
    k = int(p["k"])
    root = math.isqrt(k)
    if root * root != k:
        raise RouteError("am_gm route requires a perfect-square product")
    value = 2 * root
    return _fmt(value), float(value)


def _degenerate_linear(p: dict[str, Any]) -> tuple[str, float | None]:
    # (a - k) x = d  ->  x = d/(a-k) when a != k and (a-k) | d, else "none"
    a, k, d = int(p["a"]), int(p["k"]), int(p["d"])
    denom = a - k
    if denom == 0 or d % denom != 0:
        return "none", None
    x = d // denom
    return _fmt(x), float(x)


def _inverse_mod(p: dict[str, Any]) -> tuple[str, float | None]:
    # c x = d (mod m), gcd(c,m)=1  ->  x = d * c^{-1} (mod m)
    c, d, m = int(p["c"]), int(p["d"]), int(p["m"])
    if math.gcd(c, m) != 1:
        raise RouteError("inverse_mod route requires gcd(c,m)=1")
    x = (d * pow(c, -1, m)) % m
    return _fmt(x), float(x)


def _chain_substitution(p: dict[str, Any]) -> tuple[str, float | None]:
    # f(x+1) = f(x) + d, f(0) = c  ->  f(k) = c + d*k
    c, d, k = int(p["c"]), int(p["d"]), int(p["k"])
    value = c + d * k
    return _fmt(value), float(value)


def _power_of_point(p: dict[str, Any]) -> tuple[str, float | None]:
    # PA*PB = PC*PD  ->  PD = PA*PB/PC (integer)
    pa, pb, pc = int(p["PA"]), int(p["PB"]), int(p["PC"])
    numerator = pa * pb
    if pc == 0 or numerator % pc != 0:
        raise RouteError("power_of_point route requires an integer segment")
    pd = numerator // pc
    return _fmt(pd), float(pd)


def _coordinate_distance(p: dict[str, Any]) -> tuple[str, float | None]:
    # A=(0,0), B=(dx,dy)  ->  |AB| when dx^2+dy^2 is a perfect square
    dx, dy = int(p["dx"]), int(p["dy"])
    d2 = dx * dx + dy * dy
    root = math.isqrt(d2)
    if root * root != d2:
        raise RouteError("coordinate_distance route requires an integer length")
    return _fmt(root), float(root)


def _two_square_min(p: dict[str, Any]) -> tuple[str, float | None]:
    # min of (x^2+bx+c) + (y^2+ey+f), b,e even  ->  (c-b^2/4)+(f-e^2/4)
    b, c, e, f = int(p["b"]), int(p["c"]), int(p["e"]), int(p["f"])
    if b % 2 != 0 or e % 2 != 0:
        raise RouteError("two_square_min route requires even linear coefficients")
    value = (c - (b * b) // 4) + (f - (e * e) // 4)
    return _fmt(value), float(value)


_RECOMPUTE: dict[str, Callable[[dict[str, Any]], tuple[str, float | None]]] = {
    "exact_solve": _exact_solve,
    "bound": _bound,
    "coordinate_intersection": _coordinate_intersection,
    "synthetic_cyclic": _synthetic_cyclic,
    "direct_count_subsets": _direct_count_subsets,
    "recurrence_tiling": _recurrence_tiling,
    "crt": _crt,
    "finite_bound_divisors": _finite_bound_divisors,
    "modular_table": _modular_table,
    "residue_invariant": _residue_invariant,
    "symmetric_substitution": _symmetric_substitution,
    "inner_substitution": _inner_substitution,
    "ptolemy": _ptolemy,
    "am_gm": _am_gm,
    "degenerate_linear": _degenerate_linear,
    "inverse_mod": _inverse_mod,
    "chain_substitution": _chain_substitution,
    "power_of_point": _power_of_point,
    "coordinate_distance": _coordinate_distance,
    "two_square_min": _two_square_min,
}

# Allowed opening routes per substage — the closed recognition enum the oracle
# checks the chosen route against, and the pool the distractor is drawn from.
# Every route here is a legal opening for *some* instance of the substage; the
# executed answer is what makes choosing the right one consequential.
LANE_ROUTES: dict[str, tuple[str, ...]] = {
    "17.1": ("exact_solve", "bound"),
    "17.2": ("coordinate_intersection", "synthetic_cyclic"),
    "17.3": ("direct_count_subsets", "recurrence_tiling"),
    "17.4": ("crt", "finite_bound_divisors", "modular_table"),
    "17.5": ("residue_invariant",),
    "17.6": ("symmetric_substitution", "inner_substitution"),
    "17.7": ("ptolemy", "am_gm", "crt"),
    "17.8": ("am_gm",),  # only AM-GM is legal here; Jensen needs unchecked convexity
    "17.9": ("degenerate_linear",),  # the distractor is a blind divide, not a route
    "17.10": ("inverse_mod", "crt"),
    "17.11": ("direct_count_subsets", "recurrence_tiling"),
    "17.12": ("chain_substitution", "inner_substitution"),
    "17.13": ("power_of_point", "coordinate_distance"),
    "17.14": ("coordinate_distance", "synthetic_cyclic"),
    "17.15": ("two_square_min", "bound"),
}


def known_route(route: str) -> bool:
    return route in _RECOMPUTE


def recompute(route: str, inputs: dict[str, Any]) -> tuple[str, float | None]:
    """Return ``(answer_str, numeric_answer|None)`` for ``route`` on ``inputs``.

    Raises :class:`RouteError` when the route cannot be executed on the inputs
    (e.g. a non-integer diagonal / non-perfect-square product); callers that
    build problems must sample inputs that keep the route well-posed.
    """
    fn = _RECOMPUTE.get(route)
    if fn is None:
        raise RouteError(f"unknown route {route!r}")
    return fn(inputs)
