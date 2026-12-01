"""verified_goal ops for the NEW-instance sibling stages of bands 71-84.

Each op re-derives every certified field of its check from the input fields
with its own arithmetic (it imports nothing from the generator that built the
check), so a builder that writes a wrong verdict, bound or radius refutes
itself. Malformed or false payloads raise ``ValueError`` (a refuted check).
"""
from __future__ import annotations

import itertools
import math
from fractions import Fraction
from typing import Any

from olympiad_data.certification.oracles._ops_util import OpFn, as_bool, as_int, as_str, rat, require


def _mobius_monotone_bounds(check: dict[str, Any]) -> None:
    """a_n=(u*n+v)/(r*n+w), n>=1, r>=1, w>=0: monotone direction, inf and sup.

    a_n - u/r = k/(r(r*n+w)), k = r*v - u*w, with r*n+w > 0 increasing: k<0
    increases from a_1 toward u/r, k>0 decreases from a_1 toward u/r. Both
    bounds and the direction are recomputed; the direction is also checked
    against the first difference a_2 - a_1 directly.
    """
    u = as_int(check.get("u"), "u")
    v = as_int(check.get("v"), "v")
    r = as_int(check.get("r"), "r")
    w = as_int(check.get("w"), "w")
    require(r >= 1 and w >= 0, "need r >= 1 and w >= 0 so r*n+w > 0 for n >= 1")
    k = r * v - u * w
    require(k != 0, "k = r*v - u*w must be nonzero (constant sequence)")
    require(as_int(check.get("k"), "k") == k, "k is not r*v - u*w")
    a1 = Fraction(u + v, r + w)
    a2 = Fraction(2 * u + v, 2 * r + w)
    require((a2 - a1 > 0) == (k < 0), "first difference disagrees with k")
    direction = "increasing" if k < 0 else "decreasing"
    require(as_str(check.get("direction"), "direction") == direction, "direction mismatch")
    require(rat(check.get("a1"), "a1") == a1, "a1 mismatch")
    limit = Fraction(u, r)
    inf, sup = (a1, limit) if k < 0 else (limit, a1)
    require(rat(check.get("inf"), "inf") == inf, "inf mismatch")
    require(rat(check.get("sup"), "sup") == sup, "sup mismatch")


def _alternating_tail_window(check: dict[str, Any]) -> None:
    """a_n=(-1)^n (u+v/n), u>=0, v>0: sup and inf of a_n over n >= N.

    Recomputed by brute force over the window n in [N, N+2]; the even terms
    decrease and the odd terms increase (v > 0), so the extremes of the whole
    tail are among the first even and first odd index.
    """
    u = as_int(check.get("u"), "u")
    v = as_int(check.get("v"), "v")
    N = as_int(check.get("N"), "N")
    require(u >= 0 and v > 0 and N >= 1, "need u >= 0, v > 0, N >= 1")

    def a(n: int) -> Fraction:
        return (-1) ** n * (Fraction(u) + Fraction(v, n))

    window = [a(n) for n in range(N, N + 3)]
    sup, inf = max(window), min(window)
    require(rat(check.get("sup"), "sup") == sup, "sup mismatch")
    require(rat(check.get("inf"), "inf") == inf, "inf mismatch")
    e = as_int(check.get("even_index"), "even_index")
    o = as_int(check.get("odd_index"), "odd_index")
    require(e % 2 == 0 and N <= e <= N + 1 and a(e) == sup, "even_index is not the sup index")
    require(o % 2 == 1 and N <= o <= N + 1 and a(o) == inf, "odd_index is not the inf index")


def _radius_even_power(check: dict[str, Any]) -> None:
    """sum (x-c)^(2n)/w_n with w_n = d^n, n d^n or n^2 d^n: radius sqrt(d).

    The ratio of consecutive terms tends to (x-c)^2/d for all three variants,
    so the radius is the R with R^2 = d; d must be a positive perfect square.
    """
    as_int(check.get("center"), "center")
    d = as_int(check.get("d"), "d")
    R = as_int(check.get("R"), "R")
    require(d > 0, "d must be positive")
    variant = as_str(check.get("variant"), "variant")
    require(variant in {"geometric", "over_n", "over_n2"}, f"unknown variant {variant!r}")
    require(math.isqrt(d) ** 2 == d, "d must be a perfect square")
    require(R == math.isqrt(d) and R > 0, "R is not sqrt(d)")


def _interval_compact(check: dict[str, Any]) -> None:
    """S is a bounded interval of R with endpoints lo<hi, each independently open or closed.

    Heine-Borel: a subset of R is compact iff closed and bounded. S is already
    bounded (lo, hi are finite integers); it is closed iff BOTH endpoints are
    included, so `compact` is recomputed directly from the two flags.
    """
    lo = as_int(check.get("lo"), "lo")
    hi = as_int(check.get("hi"), "hi")
    require(hi > lo, "need hi > lo (nondegenerate interval)")
    left_closed = as_bool(check.get("left_closed"), "left_closed")
    right_closed = as_bool(check.get("right_closed"), "right_closed")
    compact = left_closed and right_closed
    require(as_bool(check.get("compact"), "compact") == compact,
            "compact is not (left_closed and right_closed)")


def _affine_density_at_point(check: dict) -> None:
    """Y=aX+b, X~2x/h^2 on [0,h]: density of Y at the disclosed point y0."""
    h = as_int(check.get("h"), "h")
    require(h > 0, "h must be positive")
    a = rat(check.get("a"), "a")
    b = rat(check.get("b"), "b")
    u0 = rat(check.get("u0"), "u0")
    require(a != 0, "a must be nonzero")
    require(0 < u0 < h, "u0 must be strictly inside (0, h)")
    y0 = a * u0 + b
    require(rat(check.get("y0"), "y0") == y0, "y0 mismatch")
    fx_u0 = 2 * u0 / Fraction(h * h)
    fy0 = fx_u0 / abs(a)
    require(rat(check.get("fy0"), "fy0") == fy0, "fy0 mismatch")


def _topology(raw: Any, points: frozenset, label: str) -> list[frozenset]:
    """A listed family of open sets, validated as a topology on ``points``."""
    if not isinstance(raw, list) or not raw:
        raise ValueError(f"{label} must be a nonempty list of open sets")
    family: list[frozenset] = []
    for subset in raw:
        if not isinstance(subset, list) or not all(
                isinstance(x, int) and not isinstance(x, bool) for x in subset):
            raise ValueError(f"{label} entries must be lists of int points")
        opened = frozenset(subset)
        require(opened <= points, f"{label} has a set outside the points")
        require(opened not in family, f"{label} lists a set twice")
        family.append(opened)
    members = set(family)
    require(frozenset() in members and points in members, f"{label} must contain the empty set and the space")
    for u, v in itertools.combinations(family, 2):
        require(u | v in members and u & v in members, f"{label} is not closed under union and intersection")
    return family


def _finite_homeomorphism(check: dict[str, Any]) -> None:
    """(P, T_X) and (P, T_Y) on one finite point set P: homeomorphic iff some bijection
    sigma of P carries T_X onto T_Y. Recomputed by brute force over every bijection, in
    lexicographic order of (sigma(p) for p in sorted P); `sigma` must be the FIRST match
    (the trace tests them in that order and stops there), or null when none exists.
    `count_x`/`count_y` are the open-set counts the trace gates on first."""
    raw_points = check.get("points")
    if not isinstance(raw_points, list) or not raw_points:
        raise ValueError("points must be a nonempty list")
    points = [as_int(x, "point") for x in raw_points]
    require(points == sorted(set(points)), "points must be sorted and distinct")
    space = frozenset(points)
    opens_x = _topology(check.get("opens_x"), space, "opens_x")
    opens_y = _topology(check.get("opens_y"), space, "opens_y")
    require(as_int(check.get("count_x"), "count_x") == len(opens_x), "count_x is not |T_X|")
    require(as_int(check.get("count_y"), "count_y") == len(opens_y), "count_y is not |T_Y|")
    target = set(opens_y)
    first = None
    for images in itertools.permutations(points):
        sigma = dict(zip(points, images))
        if {frozenset(sigma[x] for x in u) for u in opens_x} == target:
            first = list(images)
            break
    homeomorphic = first is not None
    require(as_bool(check.get("homeomorphic"), "homeomorphic") is homeomorphic,
            f"brute force over every bijection gives homeomorphic={homeomorphic}")
    require(check.get("sigma") == first, f"sigma is not the first matching bijection {first}")


def _nonneg_on(coeffs: list[Fraction], lo: Fraction, hi: Fraction) -> bool:
    """Is c0 + c1 x + c2 x^2 >= 0 on [lo, hi]? Endpoints, plus the vertex when it is a minimum inside."""

    def at(x: Fraction) -> Fraction:
        return sum((c * x ** k for k, c in enumerate(coeffs)), Fraction(0))

    if at(lo) < 0 or at(hi) < 0:
        return False
    if len(coeffs) == 3 and coeffs[2] > 0:
        vertex = -coeffs[1] / (2 * coeffs[2])
        if lo < vertex < hi and at(vertex) < 0:
            return False
    return True


def _integral(coeffs: list[Fraction], lo: Fraction, hi: Fraction) -> Fraction:
    return sum((c * (hi ** (k + 1) - lo ** (k + 1)) / (k + 1) for k, c in enumerate(coeffs)), Fraction(0))


def _poly_density_window(check: dict[str, Any]) -> None:
    """g = c0 + c1 x + c2 x^2 on [lo, hi] and a query window W inside it. The verdict is
    computed, never drawn: no_c when the integral of g is 0 (c*0=1 has no solution),
    no_density when c = 1/integral makes c*g negative somewhere on the support, density
    otherwise, with P(W) = c * integral of g over W. `mass`, `verdict`, `c` and `prob` are
    all recomputed; `c` is null exactly in the no_c lane and `prob` exactly outside the
    density lane. The window is required in EVERY lane, so its presence carries no verdict."""
    raw = check.get("coeffs")
    if not isinstance(raw, list) or len(raw) != 3:
        raise ValueError("coeffs must be [c0, c1, c2]")
    coeffs = [Fraction(as_int(v, "coeff")) for v in raw]
    require(any(coeffs), "g must not be the zero polynomial")
    lo, hi = rat(check.get("lo"), "lo"), rat(check.get("hi"), "hi")
    w_lo, w_hi = rat(check.get("w_lo"), "w_lo"), rat(check.get("w_hi"), "w_hi")
    require(lo < hi, "support needs lo < hi")
    require(lo <= w_lo < w_hi <= hi, "the window must be a sub-interval of the support")
    mass = _integral(coeffs, lo, hi)
    require(rat(check.get("mass"), "mass") == mass, f"mass is not the integral {mass}")
    verdict = as_str(check.get("verdict"), "verdict")
    if mass == 0:
        require(verdict == "no_c", "the integral is 0, so no c normalises g")
        require(check.get("c") is None and check.get("prob") is None, "no_c carries no c and no P")
        return
    c = 1 / mass
    require(rat(check.get("c"), "c") == c, f"c is not 1/integral = {c}")
    if not _nonneg_on([c * v for v in coeffs], lo, hi):
        require(verdict == "no_density", "c*g is negative somewhere on the support")
        require(check.get("prob") is None, "no probability exists when c*g is not a density")
        return
    require(verdict == "density", "c*g is a density")
    prob = c * _integral(coeffs, w_lo, w_hi)
    require(rat(check.get("prob"), "prob") == prob, f"prob is not c * integral over W = {prob}")


def _piecewise_diff_class(check: dict[str, Any]) -> None:
    """f = p on x < a and q on x >= a (integer quadratics). Differentiable implies
    continuous, so p(a) != q(a) decides `discontinuous`; otherwise the one-sided
    derivatives p'(a), q'(a) decide `differentiable` (equal, then `deriv` is the common
    value) or `continuous_not_differentiable` (a corner). All four values are recomputed."""
    a = as_int(check.get("a"), "a")
    p = [as_int(v, "p") for v in check.get("p") or []]
    q = [as_int(v, "q") for v in check.get("q") or []]
    require(len(p) == 3 and len(q) == 3, "p and q must be [c0, c1, c2]")
    p_a, q_a = p[0] + p[1] * a + p[2] * a * a, q[0] + q[1] * a + q[2] * a * a
    dp_a, dq_a = p[1] + 2 * p[2] * a, q[1] + 2 * q[2] * a
    for name, value in (("p_a", p_a), ("q_a", q_a), ("dp_a", dp_a), ("dq_a", dq_a)):
        require(as_int(check.get(name), name) == value, f"{name} is not {value}")
    if p_a != q_a:
        cls, deriv = "discontinuous", None
    elif dp_a != dq_a:
        cls, deriv = "continuous_not_differentiable", None
    else:
        cls, deriv = "differentiable", dp_a
    require(as_str(check.get("cls"), "cls") == cls, f"the class is {cls}")
    require(check.get("deriv") == deriv, f"deriv is {deriv}")


def _functor_laws(check: dict[str, Any]) -> None:
    """f: A -> B, g: B -> C finite maps (A = {0..n-1}), F the relabelling functor
    i -> x_i. The declared F(id_A) and F(g o f) tables are compared with the honest
    ones: id_law iff F(id_A) fixes every x_i, comp_law iff F(g o f)(x_i) = x_{g(f(i))}
    for every i. Both laws are recomputed; either may fail alone."""
    n = as_int(check.get("n"), "n")
    require(n >= 1, "n must be positive")

    def table(name: str) -> dict:
        raw = check.get(name)
        if not isinstance(raw, list):
            raise ValueError(f"{name} must be a table")
        out = {}
        for row in raw:
            if not isinstance(row, list) or len(row) != 2 or not all(
                    isinstance(v, (int, str)) and not isinstance(v, bool) for v in row):
                raise ValueError(f"{name} rows must be [x, y] with int or str labels")
            require(row[0] not in out, f"{name} maps {row[0]!r} twice")
            out[row[0]] = row[1]
        return out

    f, g = table("f"), table("g")
    fid, fgf = table("Fid"), table("Fgf")
    require(sorted(f) == list(range(n)), "f must be defined on 0..n-1")
    require(all(y in g for y in f.values()), "g must be defined on the image of f")
    labels = [f"x{i}" for i in range(n)]
    require(sorted(fid) == sorted(labels) and sorted(fgf) == sorted(labels),
            "F(id_A) and F(g o f) must be defined on F(A)")
    id_law = all(fid[label] == label for label in labels)
    comp_law = all(fgf[f"x{i}"] == f"x{g[f[i]]}" for i in range(n))
    require(as_bool(check.get("id_law"), "id_law") is id_law, f"id_law is {id_law}")
    require(as_bool(check.get("comp_law"), "comp_law") is comp_law, f"comp_law is {comp_law}")


OPS: dict[str, OpFn] = {
    "mobius_monotone_bounds": _mobius_monotone_bounds,
    "alternating_tail_window": _alternating_tail_window,
    "radius_even_power": _radius_even_power,
    "interval_compact": _interval_compact,
    "affine_density_at_point": _affine_density_at_point,
    "finite_homeomorphism": _finite_homeomorphism,
    "poly_density_window": _poly_density_window,
    "piecewise_diff_class": _piecewise_diff_class,
    "functor_laws": _functor_laws,
}
