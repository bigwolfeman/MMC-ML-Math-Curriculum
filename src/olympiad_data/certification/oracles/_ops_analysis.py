"""verified_goal ops for the breadth analysis stages (71 sequences/series,
72 functions/topology-lite).

Recompute specs: PLAN §3.1/§3.2 (.agents/notes/archived/ai-notes/07-10-2026/Stage-71-84-Breadth-Plan).
All arithmetic is Fraction-exact; every malformed or false payload raises
ValueError, which the oracle records as a REFUTED check.

Epistemic scope note (same contract as the 58-62 ops): the oracle certifies the
declared finite data — closed forms, witnesses, tables — exactly. Binding
those objects to the question surface is the payload ``surface`` rule plus the
trace contract, not this module.
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

from olympiad_data.certification.oracles._ops_util import (
    OpFn,
    as_bool,
    as_int,
    as_str,
    flat_rat,
    poly,
    poly_degree,
    poly_derivative,
    poly_eval,
    rat,
    rat_list,
    require,
)

_REPLAY_WINDOW = 5
_MAX_TELESCOPE_N = 2000
_MAX_PARTITION_NODES = 64


# ---------------------------------------------------------------------------
# Stage 71 — sequences and series
# ---------------------------------------------------------------------------


def _limit_witness_linear_frac(check: dict[str, Any]) -> None:
    """a_n = (p*n+q)/(r*n+s): verify L=p/r and the explicit-N witness.

    |a_n - L| = |q*r - p*s| / (r*(r*n+s)), decreasing in n for r>0, r*n+s>0,
    so the inequality at n=N proves it for all n >= N.
    """

    p = as_int(check.get("p"), "p")
    q = as_int(check.get("q"), "q")
    r = as_int(check.get("r"), "r")
    s = as_int(check.get("s"), "s")
    limit = flat_rat(check, "L")
    eps = flat_rat(check, "eps")
    n_witness = as_int(check.get("N"), "N")
    require(r > 0, "r must be positive for the closed-form error bound")
    require(eps > 0, "eps must be positive")
    require(n_witness >= 1, "N must be at least 1")
    require(r * n_witness + s > 0, f"denominator r*N+s = {r * n_witness + s} is not positive")
    require(limit == Fraction(p, r), f"declared limit {limit} != p/r = {Fraction(p, r)}")
    error_at = lambda n: Fraction(abs(q * r - p * s), r * (r * n + s))  # noqa: E731
    require(
        error_at(n_witness) < eps,
        f"|a_N - L| = {error_at(n_witness)} is not < eps = {eps} at N={n_witness}",
    )
    if as_bool(check.get("tight", False), "tight"):
        require(n_witness >= 2, "tight witness needs N-1 >= 1")
        require(
            r * (n_witness - 1) + s > 0,
            "tight witness needs a positive denominator at N-1",
        )
        require(
            error_at(n_witness - 1) >= eps,
            f"witness is not tight: |a_(N-1) - L| = {error_at(n_witness - 1)} < eps",
        )


def _monotone_diff_frac(check: dict[str, Any]) -> None:
    """Difference form a_(n+1) - a_n = P(n) / ((n+alpha)*(n+beta)).

    Sign for all n>=1 is proven by the coefficient signs of P (all >= 0 for
    increasing / all <= 0 for decreasing, not all zero) together with
    alpha, beta >= 0 (positive denominator); n=1..5 replay is the belt.
    """

    num_poly = poly(check.get("num_poly"), "num_poly")
    shifts = check.get("den_roots_shift")
    if not isinstance(shifts, list) or len(shifts) != 2:
        raise ValueError(f"den_roots_shift must be [alpha, beta], got {shifts!r}")
    alpha = as_int(shifts[0], "alpha")
    beta = as_int(shifts[1], "beta")
    require(alpha >= 0 and beta >= 0, "denominator shifts must be nonnegative")
    direction = as_str(check.get("direction"), "direction")
    require(direction in {"increasing", "decreasing"}, f"unknown direction {direction!r}")
    require(any(c != 0 for c in num_poly), "difference numerator is identically zero")
    if direction == "increasing":
        require(all(c >= 0 for c in num_poly), "increasing needs all numerator coefficients >= 0")
    else:
        require(all(c <= 0 for c in num_poly), "decreasing needs all numerator coefficients <= 0")
    for n in range(1, _REPLAY_WINDOW + 1):
        diff = poly_eval(num_poly, Fraction(n)) / ((n + alpha) * (n + beta))
        if direction == "increasing":
            require(diff > 0, f"difference at n={n} is {diff}, not positive")
        else:
            require(diff < 0, f"difference at n={n} is {diff}, not negative")


def _bound_pair(check: dict[str, Any]) -> None:
    """lo <= a_n and a_n < hi (or <= per strict_hi) on the declared terms."""

    lo = rat(check.get("lo"), "lo")
    hi = rat(check.get("hi"), "hi")
    terms = rat_list(check.get("terms"), "terms")
    require(1 <= len(terms) <= 8, "terms must list 1..8 sequence values")
    strict_hi = as_bool(check.get("strict_hi", True), "strict_hi")
    require(lo < hi, f"bound pair needs lo < hi, got {lo} >= {hi}")
    if "first_term" in check:
        require(
            rat(check.get("first_term"), "first_term") == terms[0],
            "first_term does not match terms[0]",
        )
    for index, term in enumerate(terms):
        require(lo <= term, f"terms[{index}] = {term} violates lower bound {lo}")
        if strict_hi:
            require(term < hi, f"terms[{index}] = {term} violates strict upper bound {hi}")
        else:
            require(term <= hi, f"terms[{index}] = {term} violates upper bound {hi}")


def _squeeze_witness(check: dict[str, Any]) -> None:
    """Squeeze |bounds| ~ coef/n: N valid when max(|lo|,|hi|)/N < eps."""

    lo_coef = rat(check.get("lo_coef"), "lo_coef")
    hi_coef = rat(check.get("hi_coef"), "hi_coef")
    eps = rat(check.get("eps"), "eps")
    n_witness = as_int(check.get("N"), "N")
    require(eps > 0, "eps must be positive")
    require(n_witness >= 1, "N must be at least 1")
    worst = max(abs(lo_coef), abs(hi_coef))
    require(
        worst / n_witness < eps,
        f"max(|lo|,|hi|)/N = {worst / n_witness} is not < eps = {eps}",
    )


def _cauchy_tail_witness(check: dict[str, Any]) -> None:
    """Tail bound tail_coef/(N+1) < eps (<= when strict is false)."""

    tail_coef = rat(check.get("tail_coef"), "tail_coef")
    eps = rat(check.get("eps"), "eps")
    n_witness = as_int(check.get("N"), "N")
    strict = as_bool(check.get("strict", True), "strict")
    require(tail_coef >= 0, "tail coefficient must be nonnegative")
    require(eps > 0, "eps must be positive")
    require(n_witness >= 1, "N must be at least 1")
    tail = tail_coef / (n_witness + 1)
    if strict:
        require(tail < eps, f"tail bound {tail} is not < eps = {eps}")
    else:
        require(tail <= eps, f"tail bound {tail} is not <= eps = {eps}")


def _subseq_limits_distinct(check: dict[str, Any]) -> None:
    even_limit = rat(check.get("even_limit"), "even_limit")
    odd_limit = rat(check.get("odd_limit"), "odd_limit")
    distinct = as_bool(check.get("distinct"), "distinct")
    require(
        (even_limit != odd_limit) is distinct,
        f"distinct={distinct} but even limit {even_limit} vs odd limit {odd_limit}",
    )


def _series_gate_kind(kind: str, params: dict[str, Any]) -> bool:
    """Convergence verdict for the closed series families."""

    if kind == "geometric":
        ratio = rat(params.get("r"), "params.r")
        return abs(ratio) < 1
    if kind == "p_series":
        exponent = rat(params.get("p"), "params.p")
        return exponent > 1
    raise ValueError(f"unsupported series_gate target kind {kind!r}")


def _series_gate(check: dict[str, Any]) -> None:
    """Geometric / p-series / comparison convergence gates (PLAN §3.1)."""

    kind = as_str(check.get("kind"), "kind")
    converges = as_bool(check.get("converges"), "converges")
    params = check.get("params")
    if not isinstance(params, dict):
        raise ValueError(f"params must be an object, got {params!r}")
    if kind in {"geometric", "p_series"}:
        actual = _series_gate_kind(kind, params)
        require(
            actual is converges,
            f"{kind} gate computes converges={actual}, payload claims {converges}",
        )
        return
    if kind == "comparison":
        require(converges, "comparison-from-above certifies convergence claims only")
        terms_a = rat_list(params.get("terms_a"), "params.terms_a")
        terms_b = rat_list(params.get("terms_b"), "params.terms_b")
        scale = rat(params.get("c"), "params.c")
        require(scale > 0, "comparison constant c must be positive")
        require(
            len(terms_a) == len(terms_b) and len(terms_a) >= _REPLAY_WINDOW,
            f"comparison needs matched term windows of length >= {_REPLAY_WINDOW}",
        )
        for index, (a_term, b_term) in enumerate(zip(terms_a, terms_b)):
            require(a_term >= 0, f"terms_a[{index}] = {a_term} is negative")
            require(
                a_term <= scale * b_term,
                f"termwise bound fails at index {index}: {a_term} > {scale * b_term}",
            )
        target = params.get("target")
        if not isinstance(target, dict):
            raise ValueError("comparison target must be an object")
        target_kind = as_str(target.get("kind"), "target.kind")
        target_params = target.get("params")
        if not isinstance(target_params, dict):
            raise ValueError("comparison target params must be an object")
        require(
            as_bool(target.get("converges"), "target.converges"),
            "comparison target must be a convergent series",
        )
        require(
            _series_gate_kind(target_kind, target_params),
            "comparison target series does not converge",
        )
        return
    raise ValueError(f"unsupported series_gate kind {kind!r}")


def _telescope_partial_sum(check: dict[str, Any]) -> None:
    """sum_{n=1..N} 1/(n(n+1)) recomputed by exact summation; tail < eps."""

    n_terms = as_int(check.get("N"), "N")
    require(1 <= n_terms <= _MAX_TELESCOPE_N, f"N must be in 1..{_MAX_TELESCOPE_N}")
    declared_sum = flat_rat(check, "sum")
    limit = flat_rat(check, "limit")
    tail_bound = flat_rat(check, "tail_bound")
    eps = flat_rat(check, "eps")
    require(eps > 0, "eps must be positive")
    actual = sum((Fraction(1, n * (n + 1)) for n in range(1, n_terms + 1)), Fraction(0))
    require(declared_sum == actual, f"partial sum {declared_sum} != recomputed {actual}")
    require(limit == 1, f"telescoping series limit must be 1, got {limit}")
    require(
        tail_bound == limit - actual,
        f"tail bound {tail_bound} != limit - S_N = {limit - actual}",
    )
    require(tail_bound < eps, f"tail bound {tail_bound} is not < eps = {eps}")


def _alt_series_terms(check: dict[str, Any], kind: str, n: int) -> Fraction:
    if kind == "reciprocal":
        a = as_int(check.get("a"), "a")
        b = as_int(check.get("b", 0), "b")
        require(a > 0 and b >= 0, "reciprocal family needs a > 0, b >= 0")
        return Fraction(1, a * n + b)
    if kind == "reciprocal_pow":
        k = as_int(check.get("k"), "k")
        require(1 <= k <= 6, "reciprocal_pow exponent must be in 1..6")
        return Fraction(1, n**k)
    if kind == "geometric":
        ratio = rat(check.get("r"), "r")
        require(ratio > 0, "geometric magnitude family needs r > 0")
        return ratio**n
    raise ValueError(f"unsupported alt_series_bound kind {kind!r}")


def _alt_series_bound(check: dict[str, Any]) -> None:
    """Alternating series error bound |S - S_N| <= c_(N+1), family-parametric.

    ``applicable: false`` certifies a precondition rejection (magnitudes do
    not decrease to zero, i.e. geometric ratio >= 1).
    """

    kind = as_str(check.get("kind"), "kind")
    applicable = as_bool(check.get("applicable", True), "applicable")
    if kind == "geometric":
        ratio = rat(check.get("r"), "r")
        require(ratio > 0, "geometric magnitude family needs r > 0")
        require(
            (ratio < 1) is applicable,
            f"geometric family with r={ratio} has applicable={(ratio < 1)}, payload claims {applicable}",
        )
        if not applicable:
            return
    else:
        require(
            applicable,
            f"{kind} magnitudes always decrease to zero; applicable=false is wrong",
        )
    n_witness = as_int(check.get("N"), "N")
    require(n_witness >= 1, "N must be at least 1")
    bound = rat(check.get("bound"), "bound")
    expected = _alt_series_terms(check, kind, n_witness + 1)
    require(bound == expected, f"bound {bound} != c_(N+1) = {expected}")
    previous = _alt_series_terms(check, kind, 1)
    for n in range(2, _REPLAY_WINDOW + 2):
        current = _alt_series_terms(check, kind, n)
        require(current < previous, f"magnitudes not strictly decreasing at n={n}")
        previous = current


def _radius_geometric(check: dict[str, Any]) -> None:
    """Radius of Sum ((x-c)/d)^n-type families with endpoint classification.

    variant: geometric (a_n = d^-n; both endpoints diverge), over_n
    (a_n = 1/(n d^n); +R harmonic diverges, -R alternating converges),
    over_n2 (a_n = 1/(n^2 d^n); both converge).
    """

    center = rat(check.get("center"), "center")
    ratio_den = rat(check.get("ratio_den"), "ratio_den")
    radius = rat(check.get("R"), "R")
    variant = as_str(check.get("variant"), "variant")
    require(ratio_den > 0, "ratio denominator must be positive")
    require(radius == ratio_den, f"R = {radius} != ratio denominator {ratio_den}")
    rules = {
        "geometric": {center + radius: False, center - radius: False},
        "over_n": {center + radius: False, center - radius: True},
        "over_n2": {center + radius: True, center - radius: True},
    }
    if variant not in rules:
        raise ValueError(f"unsupported radius_geometric variant {variant!r}")
    endpoints = check.get("endpoints")
    if not isinstance(endpoints, list) or not endpoints:
        raise ValueError("endpoints must be a nonempty list")
    for index, endpoint in enumerate(endpoints):
        if not isinstance(endpoint, dict):
            raise ValueError(f"endpoints[{index}] must be an object")
        x = rat(endpoint.get("x"), f"endpoints[{index}].x")
        claimed = as_bool(endpoint.get("converges"), f"endpoints[{index}].converges")
        if x not in rules[variant]:
            raise ValueError(f"endpoints[{index}].x = {x} is not c +- R")
        require(
            rules[variant][x] is claimed,
            f"endpoint {x}: {variant} family converges={rules[variant][x]}, payload claims {claimed}",
        )


# ---------------------------------------------------------------------------
# Stage 72 — functions and topology-lite
# ---------------------------------------------------------------------------


def _eps_delta_linear(check: dict[str, Any]) -> None:
    """f(x) = m*x + b: any 0 < delta <= eps/|m| witnesses the limit."""

    slope = rat(check.get("slope"), "slope")
    eps = rat(check.get("eps"), "eps")
    delta = rat(check.get("delta"), "delta")
    require(slope != 0, "eps_delta_linear needs a nonzero slope")
    require(eps > 0, "eps must be positive")
    require(delta > 0, "delta must be positive")
    require(
        delta <= eps / abs(slope),
        f"delta = {delta} exceeds eps/|slope| = {eps / abs(slope)}",
    )


def _eps_delta_local_quadratic(check: dict[str, Any]) -> None:
    """f(x) = x^2 at x=a: |x^2-a^2| = |x-a||x+a|; on |x-a| < w,
    |x+a| < 2|a| + w =: bound, so delta = min(w, eps/bound) works."""

    a = rat(check.get("a"), "a")
    width = rat(check.get("local_width"), "local_width")
    bound = rat(check.get("local_bound"), "local_bound")
    eps = rat(check.get("eps"), "eps")
    delta = rat(check.get("delta"), "delta")
    require(width > 0, "local window width must be positive")
    require(eps > 0, "eps must be positive")
    require(delta > 0, "delta must be positive")
    require(
        bound >= 2 * abs(a) + width,
        f"local bound {bound} does not dominate 2|a| + width = {2 * abs(a) + width}",
    )
    require(bound > 0, "local bound must be positive")
    require(
        delta <= min(width, eps / bound),
        f"delta = {delta} exceeds min(width, eps/bound) = {min(width, eps / bound)}",
    )


def _limit_vs_value(check: dict[str, Any]) -> None:
    """Classify removable / jump / continuous from one-sided limits + value."""

    left = rat(check.get("left"), "left")
    right = rat(check.get("right"), "right")
    kind = as_str(check.get("kind"), "kind")
    has_value = as_bool(check.get("has_value"), "has_value")
    value = rat(check.get("value"), "value") if has_value else None
    if left != right:
        actual = "jump"
    elif has_value and value == left:
        actual = "continuous"
    else:
        actual = "removable"
    require(kind == actual, f"classification is {actual!r}, payload claims {kind!r}")


def _sup_inf_attain(check: dict[str, Any]) -> None:
    """Half-open interval attainment (flat fields per PLAN §2/72.3)."""

    lo = flat_rat(check, "lo")
    hi = flat_rat(check, "hi")
    lo_closed = as_bool(check.get("lo_closed"), "lo_closed")
    hi_closed = as_bool(check.get("hi_closed"), "hi_closed")
    require(lo <= hi, f"interval needs lo <= hi, got {lo} > {hi}")
    if lo == hi:
        require(lo_closed and hi_closed, "degenerate interval must be closed on both ends")
    require(
        as_bool(check.get("inf_attained"), "inf_attained") is lo_closed,
        f"inf attained iff lo endpoint closed ({lo_closed})",
    )
    require(
        as_bool(check.get("sup_attained"), "sup_attained") is hi_closed,
        f"sup attained iff hi endpoint closed ({hi_closed})",
    )


def _interval_compact_gate(check: dict[str, Any]) -> None:
    """Bounded rational interval: compact iff closed at both ends."""

    lo = rat(check.get("lo"), "lo")
    hi = rat(check.get("hi"), "hi")
    lo_closed = as_bool(check.get("lo_closed"), "lo_closed")
    hi_closed = as_bool(check.get("hi_closed"), "hi_closed")
    compact = as_bool(check.get("compact"), "compact")
    require(lo <= hi, f"interval needs lo <= hi, got {lo} > {hi}")
    require(
        (lo_closed and hi_closed) is compact,
        f"compact={lo_closed and hi_closed} for closure flags ({lo_closed},{hi_closed})",
    )
    if "pole" in check:
        pole = check.get("pole")
        if not isinstance(pole, dict):
            raise ValueError("pole must be an object")
        p = rat(pole.get("p"), "pole.p")
        above_lo = p > lo or (lo_closed and p == lo)
        below_hi = p < hi or (hi_closed and p == hi)
        require(
            (above_lo and below_hi) is as_bool(pole.get("in_interval"), "pole.in_interval"),
            f"pole membership of {p} does not match the claim",
        )


def _ivt_bracket(check: dict[str, Any]) -> None:
    """Polynomial IVT gate: (f(lo)-t)*(f(hi)-t) <= 0 (polys are continuous)."""

    f_poly = poly(check.get("f_poly"), "f_poly")
    lo = rat(check.get("lo"), "lo")
    hi = rat(check.get("hi"), "hi")
    target = rat(check.get("target"), "target")
    gate = as_bool(check.get("gate"), "gate")
    require(lo < hi, f"bracket needs lo < hi, got {lo} >= {hi}")
    product = (poly_eval(f_poly, lo) - target) * (poly_eval(f_poly, hi) - target)
    require(
        (product <= 0) is gate,
        f"(f(lo)-t)(f(hi)-t) = {product}; gate should be {product <= 0}",
    )


def _rational_sqrt(value: Fraction) -> Fraction | None:
    """Exact square root of a nonnegative rational, or None if irrational."""

    if value < 0:
        return None
    num_root = _int_sqrt_exact(value.numerator)
    den_root = _int_sqrt_exact(value.denominator)
    if num_root is None or den_root is None:
        return None
    return Fraction(num_root, den_root)


def _int_sqrt_exact(value: int) -> int | None:
    root = math.isqrt(value)
    return root if root * root == value else None


def _critical_points(f_prime: list[Fraction]) -> list[Fraction] | None:
    """Exact rational roots of f' with deg f' <= 2; None means the roots are
    irrational and the payload family is outside the exact contract."""

    degree = poly_degree(f_prime)
    if all(c == 0 for c in f_prime):
        return []  # constant f: handled by the caller
    if degree == 0:
        return []
    if degree == 1:
        return [-f_prime[0] / f_prime[1]]
    if degree == 2:
        a, b, c = f_prime[2], f_prime[1], f_prime[0]
        disc = b * b - 4 * a * c
        if disc < 0:
            return []
        root = _rational_sqrt(disc)
        if root is None:
            return None
        return sorted({(-b - root) / (2 * a), (-b + root) / (2 * a)})
    return None


def _evt_gate(check: dict[str, Any]) -> None:
    """EVT on [lo,hi] for polynomials of degree <= 3 with rational critical
    points: exact extrema over {critical points} + endpoints + candidates."""

    f_poly = poly(check.get("f_poly"), "f_poly")
    require(len(f_poly) <= 4, "evt_gate accepts polynomials of degree <= 3")
    lo = rat(check.get("lo"), "lo")
    hi = rat(check.get("hi"), "hi")
    require(lo < hi, f"interval needs lo < hi, got {lo} >= {hi}")
    candidates = rat_list(check.get("candidates"), "candidates")
    for index, candidate in enumerate(candidates):
        require(lo <= candidate <= hi, f"candidates[{index}] = {candidate} outside [{lo},{hi}]")
    critical = _critical_points(poly_derivative(f_poly))
    if critical is None:
        raise ValueError("f' has irrational critical points; outside the exact contract")
    eval_points = set(candidates) | {lo, hi}
    for point in critical:
        if lo <= point <= hi:
            require(
                point in eval_points,
                f"critical point {point} in [{lo},{hi}] missing from candidates/endpoints",
            )
    values = {point: poly_eval(f_poly, point) for point in eval_points}
    minimum = min(values.values())
    maximum = max(values.values())
    require(rat(check.get("min"), "min") == minimum, f"min mismatch: recomputed {minimum}")
    require(rat(check.get("max"), "max") == maximum, f"max mismatch: recomputed {maximum}")
    argmin = rat(check.get("argmin"), "argmin")
    argmax = rat(check.get("argmax"), "argmax")
    require(argmin in values and values[argmin] == minimum, f"argmin {argmin} does not attain min")
    require(argmax in values and values[argmax] == maximum, f"argmax {argmax} does not attain max")


def _riemann_sum(check: dict[str, Any]) -> None:
    """Exact Riemann sum over a declared partition (left/right/mid rules)."""

    partition = rat_list(check.get("partition"), "partition")
    require(2 <= len(partition) <= _MAX_PARTITION_NODES, "partition needs 2..64 nodes")
    for left_node, right_node in zip(partition, partition[1:]):
        require(left_node < right_node, "partition nodes must be strictly increasing")
    rule = as_str(check.get("rule"), "rule")
    f_poly = poly(check.get("f_poly"), "f_poly")
    value = rat(check.get("value"), "value")
    total = Fraction(0)
    for left_node, right_node in zip(partition, partition[1:]):
        width = right_node - left_node
        if rule == "left":
            node = left_node
        elif rule == "right":
            node = right_node
        elif rule == "mid":
            node = (left_node + right_node) / 2
        else:
            raise ValueError(f"unsupported riemann_sum rule {rule!r}")
        total += poly_eval(f_poly, node) * width
    require(value == total, f"Riemann sum mismatch: declared {value}, recomputed {total}")


OPS: dict[str, OpFn] = {
    "limit_witness_linear_frac": _limit_witness_linear_frac,
    "monotone_diff_frac": _monotone_diff_frac,
    "bound_pair": _bound_pair,
    "squeeze_witness": _squeeze_witness,
    "cauchy_tail_witness": _cauchy_tail_witness,
    "subseq_limits_distinct": _subseq_limits_distinct,
    "series_gate": _series_gate,
    "telescope_partial_sum": _telescope_partial_sum,
    "alt_series_bound": _alt_series_bound,
    "radius_geometric": _radius_geometric,
    "eps_delta_linear": _eps_delta_linear,
    "eps_delta_local_quadratic": _eps_delta_local_quadratic,
    "limit_vs_value": _limit_vs_value,
    "sup_inf_attain": _sup_inf_attain,
    "interval_compact_gate": _interval_compact_gate,
    "ivt_bracket": _ivt_bracket,
    "evt_gate": _evt_gate,
    "riemann_sum": _riemann_sum,
}
