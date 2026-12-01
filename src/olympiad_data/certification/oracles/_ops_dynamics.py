"""verified_goal ops for stages 76 (ODE/dynamics lite) and 77 (numerical and
approximation methods).

Recompute specs: PLAN §3.6/§3.7. The ODE checks are family-parametric closed
forms (Open Decision D3: no sympy on the fail-closed path) — derivatives are
verified by coefficient shift, initial conditions by exact rational
evaluation. The numerical ops certify the exact algebraic relation (bracket
sign products, exact Newton quotients, rational quadrature), never a floating
approximation; rounding replays via ``decimal.Decimal`` with ROUND_HALF_UP,
which is exact.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from fractions import Fraction
from typing import Any

from olympiad_data.certification.oracles._ops_util import (
    OpFn,
    as_bool,
    as_int,
    as_str,
    flat_rat,
    poly,
    poly_derivative,
    poly_eval,
    rat,
    rat_list,
    require,
)

_MAX_REPLAY = 12
_MAX_MATRIX_POWER = 6
_MAX_QUADRATURE_CELLS = 64
_MAX_BRACKETS = 16


def _poly_equal(left: list[Fraction], right: list[Fraction]) -> bool:
    width = max(len(left), len(right))
    pad = lambda coeffs: coeffs + [Fraction(0)] * (width - len(coeffs))  # noqa: E731
    return pad(list(left)) == pad(list(right))


# ---------------------------------------------------------------------------
# Stage 76 — ODE / dynamics lite
# ---------------------------------------------------------------------------


def _ode_exp_poly_check(check: dict[str, Any]) -> None:
    """Family 1 (PLAN §2/76): y = C*e^{p(x)} solves y' = p'(x)*y. p' is
    verified by coefficient shift; the family requires p(x0) = 0 so the
    initial condition is exactly y0 = C."""

    p_coeffs = poly(check.get("p_coeffs"), "p_coeffs")
    p_prime = poly(check.get("p_prime_coeffs"), "p_prime_coeffs")
    require(
        _poly_equal(p_prime, poly_derivative(p_coeffs)),
        "p_prime_coeffs is not the derivative of p_coeffs",
    )
    c = rat(check.get("C"), "C")
    x0 = rat(check.get("x0"), "x0")
    y0 = rat(check.get("y0"), "y0")
    require(
        poly_eval(p_coeffs, x0) == 0,
        f"family gate p(x0) = {poly_eval(p_coeffs, x0)} != 0 (C would be irrational)",
    )
    require(y0 == c, f"initial condition y0 = {y0} != C = {c}")


def _ode_linear_ic(check: dict[str, Any]) -> None:
    """Family 2: y = q(x) + C*e^{-b*x} solves y' + b*y = r(x) with
    r = q' + b*q verified coefficientwise; exactness gate b*x0 = 0."""

    b = rat(check.get("b"), "b")
    q_coeffs = poly(check.get("q_coeffs"), "q_coeffs")
    r_coeffs = poly(check.get("r_coeffs"), "r_coeffs")
    expected_r = poly_derivative(q_coeffs)
    width = max(len(expected_r), len(q_coeffs))
    expected_r = expected_r + [Fraction(0)] * (width - len(expected_r))
    for power, coefficient in enumerate(q_coeffs):
        expected_r[power] += b * coefficient
    require(_poly_equal(r_coeffs, expected_r), "r != q' + b*q coefficientwise")
    c = rat(check.get("C"), "C")
    x0 = rat(check.get("x0"), "x0")
    y0 = rat(check.get("y0"), "y0")
    require(b * x0 == 0, "exactness gate b*x0 = 0 fails (e^{-b*x0} would be irrational)")
    require(
        y0 == poly_eval(q_coeffs, x0) + c,
        f"initial condition y0 = {y0} != q(x0) + C = {poly_eval(q_coeffs, x0) + c}",
    )


def _affine_recurrence_solution(check: dict[str, Any]) -> None:
    """x_(n+1) = alpha*x_n + beta: fixed point beta/(1-alpha), closed form
    x_n = fixed + coef*alpha^n replayed against the recurrence (PLAN §2/76.3
    flat-field example)."""

    alpha = flat_rat(check, "alpha")
    beta = flat_rat(check, "beta")
    x0 = flat_rat(check, "x0")
    fixed = flat_rat(check, "fixed")
    coef = flat_rat(check, "coef")
    replay_terms = as_int(check.get("replay_terms"), "replay_terms")
    require(2 <= replay_terms <= _MAX_REPLAY, f"replay_terms must be in 2..{_MAX_REPLAY}")
    require(alpha != 1, "alpha = 1 has no fixed point; use the a=1 affine form")
    require(fixed == beta / (1 - alpha), f"fixed point != beta/(1-alpha) = {beta / (1 - alpha)}")
    require(coef == x0 - fixed, f"coef != x0 - fixed = {x0 - fixed}")
    state = x0
    for n in range(replay_terms):
        require(
            fixed + coef * alpha**n == state,
            f"closed form disagrees with the recurrence at n={n}",
        )
        state = alpha * state + beta


_STABILITY_CLASSES = {-1: "stable", 1: "unstable", 0: "inconclusive"}


def _stability_1d(check: dict[str, Any]) -> None:
    """x' = g(x): each declared equilibrium satisfies g(x*) = 0 exactly and
    is classified by the exact sign of g'(x*)."""

    g_coeffs = poly(check.get("g_coeffs"), "g_coeffs")
    g_prime = poly_derivative(g_coeffs)
    equilibria = rat_list(check.get("equilibria"), "equilibria")
    require(bool(equilibria), "equilibria must be nonempty")
    signs = check.get("g_prime_signs")
    classes = check.get("classes")
    if not isinstance(signs, list) or len(signs) != len(equilibria):
        raise ValueError("g_prime_signs must match equilibria")
    if not isinstance(classes, list) or len(classes) != len(equilibria):
        raise ValueError("classes must match equilibria")
    for index, point in enumerate(equilibria):
        require(
            poly_eval(g_coeffs, point) == 0,
            f"equilibria[{index}] = {point} is not a root of g",
        )
        slope = poly_eval(g_prime, point)
        actual_sign = 0 if slope == 0 else (1 if slope > 0 else -1)
        require(signs[index] == actual_sign, f"g'({point}) sign is {actual_sign}")
        require(
            classes[index] == _STABILITY_CLASSES[actual_sign],
            f"class at {point} must be {_STABILITY_CLASSES[actual_sign]!r}",
        )


def _eigen_stability_gate(check: dict[str, Any]) -> None:
    """Asymptotically stable iff every eigenvalue has Re(lambda) < 0.
    Eigenvalues are [num, den] (real) or [re_n, re_d, im_n, im_d] (complex)."""

    eigs = check.get("eigs")
    if not isinstance(eigs, list) or not eigs:
        raise ValueError("eigs must be a nonempty list")
    all_negative = True
    for index, eig in enumerate(eigs):
        if isinstance(eig, list) and len(eig) == 4:
            real_part = Fraction(as_int(eig[0], "re_num"), as_int(eig[1], "re_den"))
        else:
            real_part = rat(eig, f"eigs[{index}]")
        if real_part >= 0:
            all_negative = False
    require(
        as_bool(check.get("asymptotically_stable"), "asymptotically_stable") is all_negative,
        f"stability gate computes {all_negative}",
    )


def _matrix_power_2x2(check: dict[str, Any]) -> None:
    """Exact 2x2 power (t <= 6) with an optional state application xt = M^t x0."""

    m_raw = check.get("m")
    if not isinstance(m_raw, list) or len(m_raw) != 2:
        raise ValueError("m must be a 2x2 matrix")
    m = [rat_list(row, f"m[{index}]") for index, row in enumerate(m_raw)]
    require(all(len(row) == 2 for row in m), "m rows must have two entries")
    t = as_int(check.get("t"), "t")
    require(0 <= t <= _MAX_MATRIX_POWER, f"t must be in 0..{_MAX_MATRIX_POWER}")
    power = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
    for _ in range(t):
        power = [
            [
                power[0][0] * m[0][0] + power[0][1] * m[1][0],
                power[0][0] * m[0][1] + power[0][1] * m[1][1],
            ],
            [
                power[1][0] * m[0][0] + power[1][1] * m[1][0],
                power[1][0] * m[0][1] + power[1][1] * m[1][1],
            ],
        ]
    result_raw = check.get("result")
    if not isinstance(result_raw, list) or len(result_raw) != 2:
        raise ValueError("result must be a 2x2 matrix")
    result = [rat_list(row, f"result[{index}]") for index, row in enumerate(result_raw)]
    require(result == power, f"M^{t} mismatch: recomputed {power}")
    if "x0" in check or "xt" in check:
        x0 = rat_list(check.get("x0"), "x0")
        xt = rat_list(check.get("xt"), "xt")
        require(len(x0) == 2 and len(xt) == 2, "x0/xt must be 2-vectors")
        applied = [
            power[0][0] * x0[0] + power[0][1] * x0[1],
            power[1][0] * x0[0] + power[1][1] * x0[1],
        ]
        require(xt == applied, f"xt mismatch: recomputed {applied}")


def _logistic_closed_form(check: dict[str, Any]) -> None:
    """P(t) = K / (1 + C*e^{-rt}) internal consistency: C = (K - P0)/P0 exact
    (the limit-to-K statement is structural for r > 0)."""

    rate = rat(check.get("r"), "r")
    require(rate > 0, "logistic growth rate must be positive")
    capacity = rat(check.get("K"), "K")
    initial = rat(check.get("P0"), "P0")
    require(initial != 0, "P0 must be nonzero")
    c = rat(check.get("C"), "C")
    require(
        c == (capacity - initial) / initial,
        f"C = {c} != (K - P0)/P0 = {(capacity - initial) / initial}",
    )


# ---------------------------------------------------------------------------
# Stage 77 — numerical and approximation methods
# ---------------------------------------------------------------------------


def _decimal(value: Any, label: str) -> Decimal:
    if not isinstance(value, str):
        raise ValueError(f"{label} must be a decimal string, got {value!r}")
    try:
        parsed = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{label} is not a valid decimal: {value!r}") from exc
    if not parsed.is_finite():
        raise ValueError(f"{label} must be finite, got {value!r}")
    return parsed


def _round_half_up(check: dict[str, Any]) -> None:
    """Decimal ROUND_HALF_UP replay (exact) for decimal-places and
    significant-figures modes, including carry-across-magnitude cases."""

    value = _decimal(check.get("value"), "value")
    result = _decimal(check.get("result"), "result")
    mode = as_str(check.get("mode"), "mode")
    places = as_int(check.get("places"), "places")
    if mode == "dp":
        require(0 <= places <= 12, "dp places must be in 0..12")
        quantum = Decimal(1).scaleb(-places)
    elif mode == "sigfig":
        require(1 <= places <= 12, "sigfig places must be in 1..12")
        if value == 0:
            quantum = Decimal(1).scaleb(-places + 1)
        else:
            quantum = Decimal(1).scaleb(value.adjusted() - places + 1)
    else:
        raise ValueError(f"unsupported round_half_up mode {mode!r}")
    rounded = value.quantize(quantum, rounding=ROUND_HALF_UP)
    require(
        result.compare(rounded) == 0,
        f"round_half_up({check.get('value')}, {mode}={places}) = {rounded}, payload claims {result}",
    )


def _error_propagation_first_order(check: dict[str, Any]) -> None:
    """|dA| = |f'(x)| * |dx|; relative error = abs/|f(x)| with an exact
    f(x) = 0 -> undefined gate."""

    dx_bound = rat(check.get("dx_bound"), "dx_bound")
    require(dx_bound >= 0, "dx_bound must be nonnegative")
    deriv = rat(check.get("deriv_at_x"), "deriv_at_x")
    abs_bound = rat(check.get("abs_bound"), "abs_bound")
    require(abs_bound == abs(deriv) * dx_bound, f"abs bound != |f'(x)|*|dx| = {abs(deriv) * dx_bound}")
    if as_bool(check.get("rel_undefined", False), "rel_undefined"):
        require(rat(check.get("f_at_x"), "f_at_x") == 0, "rel_undefined requires f(x) = 0")
        require("rel_bound" not in check, "rel_bound cannot coexist with rel_undefined")
        return
    if "rel_bound" in check:
        f_at_x = rat(check.get("f_at_x"), "f_at_x")
        require(f_at_x != 0, "relative error needs f(x) != 0 (or the rel_undefined form)")
        rel_bound = rat(check.get("rel_bound"), "rel_bound")
        require(
            rel_bound == abs_bound / abs(f_at_x),
            f"rel bound != abs/|f(x)| = {abs_bound / abs(f_at_x)}",
        )


def _bracket_pair(value: Any, label: str) -> tuple[Fraction, Fraction]:
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError(f"{label} must be [lo, hi]")
    lo = rat(value[0], f"{label}.lo")
    hi = rat(value[1], f"{label}.hi")
    require(lo < hi, f"{label} needs lo < hi")
    return lo, hi


def _bisection_bracket(check: dict[str, Any]) -> None:
    """Sign-change containment for a bracket chain: every bracket has
    f(lo)*f(hi) < 0 and each successor halves its predecessor at the exact
    midpoint. gate=false certifies the no-sign-change rejection."""

    f_poly = poly(check.get("poly"), "poly")
    if check.get("gate") is False:
        lo = rat(check.get("lo"), "lo")
        hi = rat(check.get("hi"), "hi")
        require(lo < hi, "bracket needs lo < hi")
        require(
            poly_eval(f_poly, lo) * poly_eval(f_poly, hi) > 0,
            "gate=false requires f(lo)*f(hi) > 0 (a genuine sign change exists)",
        )
        return
    brackets_raw = check.get("brackets")
    if not isinstance(brackets_raw, list) or not 1 <= len(brackets_raw) <= _MAX_BRACKETS:
        raise ValueError(f"brackets must list 1..{_MAX_BRACKETS} intervals")
    brackets = [_bracket_pair(item, f"brackets[{index}]") for index, item in enumerate(brackets_raw)]
    for index, (lo, hi) in enumerate(brackets):
        require(
            poly_eval(f_poly, lo) * poly_eval(f_poly, hi) < 0,
            f"brackets[{index}] does not bracket a sign change",
        )
        if index:
            prev_lo, prev_hi = brackets[index - 1]
            mid = (prev_lo + prev_hi) / 2
            require(
                (lo, hi) in {(prev_lo, mid), (mid, prev_hi)},
                f"brackets[{index}] is not a midpoint half of brackets[{index - 1}]",
            )


def _newton_root_step(check: dict[str, Any]) -> None:
    """x1 = x0 - p(x0)/p'(x0) with exact rationals (PLAN §2/77.8 flat-field
    example); the zero-derivative form certifies the rejection."""

    f_poly = poly(check.get("poly"), "poly")
    x0 = flat_rat(check, "x0")
    slope = poly_eval(poly_derivative(f_poly), x0)
    if as_bool(check.get("zero_derivative", False), "zero_derivative"):
        require(slope == 0, f"p'(x0) = {slope} != 0; zero_derivative claim is false")
        return
    require(slope != 0, "p'(x0) = 0; use the zero_derivative form")
    x1 = flat_rat(check, "x1")
    expected = x0 - poly_eval(f_poly, x0) / slope
    require(x1 == expected, f"Newton step: recomputed x1 = {expected}")


def _quadrature_trap_mid(check: dict[str, Any]) -> None:
    """Exact composite trapezoid/midpoint value on a polynomial."""

    f_poly = poly(check.get("poly"), "poly")
    lo = rat(check.get("lo"), "lo")
    hi = rat(check.get("hi"), "hi")
    require(lo < hi, "quadrature needs lo < hi")
    n = as_int(check.get("n"), "n")
    require(1 <= n <= _MAX_QUADRATURE_CELLS, f"n must be in 1..{_MAX_QUADRATURE_CELLS}")
    rule = as_str(check.get("rule"), "rule")
    value = rat(check.get("value"), "value")
    h = (hi - lo) / n
    if rule == "trapezoid":
        total = (poly_eval(f_poly, lo) + poly_eval(f_poly, hi)) / 2
        total += sum(poly_eval(f_poly, lo + i * h) for i in range(1, n))
    elif rule == "midpoint":
        total = sum(poly_eval(f_poly, lo + (Fraction(2 * i + 1, 2)) * h) for i in range(n))
    else:
        raise ValueError(f"unsupported quadrature rule {rule!r}")
    require(value == total * h, f"quadrature value mismatch: recomputed {total * h}")


def _finite_difference(check: dict[str, Any]) -> None:
    """Forward/backward/centered difference quotients, exact; h = 0 refutes
    unless the payload certifies the undefined rejection."""

    f_poly = poly(check.get("poly"), "poly")
    x = rat(check.get("x"), "x")
    h = rat(check.get("h"), "h")
    if as_bool(check.get("undefined", False), "undefined"):
        require(h == 0, "undefined form requires h = 0")
        return
    require(h != 0, "h = 0; use the undefined form")
    rule = as_str(check.get("rule"), "rule")
    value = rat(check.get("value"), "value")
    if rule == "forward":
        actual = (poly_eval(f_poly, x + h) - poly_eval(f_poly, x)) / h
    elif rule == "backward":
        actual = (poly_eval(f_poly, x) - poly_eval(f_poly, x - h)) / h
    elif rule == "centered":
        actual = (poly_eval(f_poly, x + h) - poly_eval(f_poly, x - h)) / (2 * h)
    else:
        raise ValueError(f"unsupported finite_difference rule {rule!r}")
    require(value == actual, f"difference quotient mismatch: recomputed {actual}")


def _condition_number_rel(check: dict[str, Any]) -> None:
    """kappa = |x * f'(x) / f(x)| exact on the polynomial family; f(x) = 0
    certifies undefined (PLAN §2/77: function-value conditioning, disjoint
    from live 69.3's Hessian conditioning)."""

    f_poly = poly(check.get("poly"), "poly")
    x = rat(check.get("x"), "x")
    f_value = poly_eval(f_poly, x)
    if as_bool(check.get("undefined", False), "undefined"):
        require(f_value == 0, "undefined form requires f(x) = 0")
        return
    require(f_value != 0, "f(x) = 0; use the undefined form")
    kappa = rat(check.get("kappa"), "kappa")
    actual = abs(x * poly_eval(poly_derivative(f_poly), x) / f_value)
    require(kappa == actual, f"kappa mismatch: recomputed {actual}")


def _abs_diff_lt(check: dict[str, Any]) -> None:
    """|a - b| < tol by exact rational comparison (cross-multiplication)."""

    a = rat(check.get("a"), "a")
    b = rat(check.get("b"), "b")
    tol = rat(check.get("tol"), "tol")
    require(tol > 0, "tolerance must be positive")
    require(abs(a - b) < tol, f"|a - b| = {abs(a - b)} is not < tol = {tol}")


OPS: dict[str, OpFn] = {
    "ode_exp_poly_check": _ode_exp_poly_check,
    "ode_linear_ic": _ode_linear_ic,
    "affine_recurrence_solution": _affine_recurrence_solution,
    "stability_1d": _stability_1d,
    "eigen_stability_gate": _eigen_stability_gate,
    "matrix_power_2x2": _matrix_power_2x2,
    "logistic_closed_form": _logistic_closed_form,
    "round_half_up": _round_half_up,
    "error_propagation_first_order": _error_propagation_first_order,
    "bisection_bracket": _bisection_bracket,
    "newton_root_step": _newton_root_step,
    "quadrature_trap_mid": _quadrature_trap_mid,
    "finite_difference": _finite_difference,
    "condition_number_rel": _condition_number_rel,
    "abs_diff_lt": _abs_diff_lt,
}
