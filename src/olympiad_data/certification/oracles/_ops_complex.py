"""verified_goal ops for stage 73 (complex methods I).

Recompute specs: PLAN §3.3. Gaussian rationals travel as
``[re_num, re_den, im_num, im_den]`` 4-lists. Roots of unity for
n in {3, 6, 8, 12} use quadratic-surd components ``[a, b, c]`` meaning
``(a + b*sqrt(d))/c`` with payload-level ``d`` in {2, 3}; arithmetic runs in
Q(sqrt(d))[i] with four exact Fraction coordinates (the representation is
unique because sqrt(2) and sqrt(3) are irrational). No float appears anywhere.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from olympiad_data.certification.oracles._ops_util import (
    OpFn,
    as_bool,
    as_int,
    as_str,
    flat_rat,
    g_add,
    g_conj,
    g_div,
    g_mod2,
    g_mul,
    g_sub,
    gaussian,
    rat,
    require,
)

_MAX_EXPR_NODES = 4
_MAX_POWER = 12
_ROOT_COUNTS = {1, 2, 3, 4, 6, 8, 12}

# --- Q(sqrt(d)) complex numbers: (p + q*sqrt(d)) + i*(r + s*sqrt(d)) --------

_Surd = tuple[Fraction, Fraction]  # p + q*sqrt(d)
_SurdComplex = tuple[_Surd, _Surd]


def _surd(value: Any, label: str) -> _Surd:
    if (
        not isinstance(value, list)
        or len(value) != 3
        or not all(isinstance(part, int) and not isinstance(part, bool) for part in value)
    ):
        raise ValueError(f"{label} must be an [a, b, c] surd triple, got {value!r}")
    if value[2] <= 0:
        raise ValueError(f"{label} surd denominator must be positive, got {value!r}")
    return (Fraction(value[0], value[2]), Fraction(value[1], value[2]))


def _surd_add(a: _Surd, b: _Surd) -> _Surd:
    return (a[0] + b[0], a[1] + b[1])


def _surd_sub(a: _Surd, b: _Surd) -> _Surd:
    return (a[0] - b[0], a[1] - b[1])


def _surd_mul(a: _Surd, b: _Surd, d: int) -> _Surd:
    return (a[0] * b[0] + a[1] * b[1] * d, a[0] * b[1] + a[1] * b[0])


def _sc_mul(a: _SurdComplex, b: _SurdComplex, d: int) -> _SurdComplex:
    real = _surd_sub(_surd_mul(a[0], b[0], d), _surd_mul(a[1], b[1], d))
    imag = _surd_add(_surd_mul(a[0], b[1], d), _surd_mul(a[1], b[0], d))
    return (real, imag)


def _sc_pow(z: _SurdComplex, n: int, d: int) -> _SurdComplex:
    result: _SurdComplex = ((Fraction(1), Fraction(0)), (Fraction(0), Fraction(0)))
    for _ in range(n):
        result = _sc_mul(result, z, d)
    return result


# ---------------------------------------------------------------------------


def _gaussian_rat_arith(check: dict[str, Any]) -> None:
    """Replay a small add/sub/mul/div/conj expression tree exactly.

    Nodes are ``[op, arg1, arg2]`` (``[op, arg]`` for conj); an arg is a
    Gaussian-rational 4-list or the string "prev" (previous node's value).
    Division by zero refutes unless ``expect_undefined`` is true.
    """

    expr = check.get("expr")
    if not isinstance(expr, list) or not 1 <= len(expr) <= _MAX_EXPR_NODES:
        raise ValueError(f"expr must be a list of 1..{_MAX_EXPR_NODES} nodes")
    expect_undefined = as_bool(check.get("expect_undefined", False), "expect_undefined")
    previous: tuple[Fraction, Fraction] | None = None

    def operand(value: Any, label: str) -> tuple[Fraction, Fraction]:
        if value == "prev":
            if previous is None:
                raise ValueError(f"{label} references prev before any node evaluated")
            return previous
        return gaussian(value, label)

    for index, node in enumerate(expr):
        if not isinstance(node, list) or not node:
            raise ValueError(f"expr[{index}] must be a nonempty [op, ...] node")
        op_name = as_str(node[0], f"expr[{index}].op")
        if op_name == "conj":
            require(len(node) == 2, "conj node takes exactly one operand")
            previous = g_conj(operand(node[1], f"expr[{index}].arg"))
            continue
        require(len(node) == 3, f"{op_name} node takes exactly two operands")
        left = operand(node[1], f"expr[{index}].left")
        right = operand(node[2], f"expr[{index}].right")
        if op_name == "add":
            previous = g_add(left, right)
        elif op_name == "sub":
            previous = g_sub(left, right)
        elif op_name == "mul":
            previous = g_mul(left, right)
        elif op_name == "div":
            if g_mod2(right) == 0:
                require(
                    expect_undefined,
                    "division by zero without expect_undefined=true",
                )
                return
            previous = g_div(left, right)
        else:
            raise ValueError(f"unsupported gaussian_rat_arith node op {op_name!r}")
    require(not expect_undefined, "expect_undefined=true but no division by zero occurred")
    result = gaussian(check.get("result"), "result")
    require(previous == result, f"expression evaluates to {previous}, payload claims {result}")


def _cmod2(check: dict[str, Any]) -> None:
    z = gaussian(check.get("z"), "z")
    equals = flat_rat(check, "equals")
    actual = g_mod2(z)
    require(actual == equals, f"|z|^2 = {actual}, payload claims {equals}")


def _demoivre_pow(check: dict[str, Any]) -> None:
    z = gaussian(check.get("z"), "z")
    n = as_int(check.get("n"), "n")
    require(0 <= n <= _MAX_POWER, f"n must be in 0..{_MAX_POWER}")
    result = gaussian(check.get("result"), "result")
    actual = (Fraction(1), Fraction(0))
    for _ in range(n):
        actual = g_mul(actual, z)
    require(actual == result, f"z^{n} = {actual}, payload claims {result}")


def _roots_of_unity(check: dict[str, Any]) -> None:
    """All n distinct n-th roots of unity in Q(sqrt(d))[i], plus a squared
    polygon side length: n distinct values with z^n = 1 characterize the set
    completely."""

    n = as_int(check.get("n"), "n")
    require(n in _ROOT_COUNTS, f"n must be one of {sorted(_ROOT_COUNTS)}")
    d = as_int(check.get("d", 2), "d")
    require(d in {2, 3}, "surd base d must be 2 or 3")
    roots_raw = check.get("roots")
    if not isinstance(roots_raw, list) or len(roots_raw) != n:
        raise ValueError(f"roots must list exactly n={n} values")
    one: _SurdComplex = ((Fraction(1), Fraction(0)), (Fraction(0), Fraction(0)))
    roots: list[_SurdComplex] = []
    for index, root_raw in enumerate(roots_raw):
        if not isinstance(root_raw, list) or len(root_raw) != 2:
            raise ValueError(f"roots[{index}] must be [re_triple, im_triple]")
        root = (_surd(root_raw[0], f"roots[{index}].re"), _surd(root_raw[1], f"roots[{index}].im"))
        require(
            _sc_pow(root, n, d) == one,
            f"roots[{index}] is not an n-th root of unity (z^{n} != 1)",
        )
        roots.append(root)
    require(len(set(roots)) == n, "roots are not pairwise distinct")
    if "side2" in check:
        pair = check.get("side_pair", [0, 1])
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("side_pair must be [i, j]")
        i = as_int(pair[0], "side_pair[0]")
        j = as_int(pair[1], "side_pair[1]")
        require(0 <= i < n and 0 <= j < n and i != j, "side_pair indices out of range")
        delta_re = _surd_sub(roots[i][0], roots[j][0])
        delta_im = _surd_sub(roots[i][1], roots[j][1])
        side2 = _surd_add(_surd_mul(delta_re, delta_re, d), _surd_mul(delta_im, delta_im, d))
        declared = _surd(check.get("side2"), "side2")
        require(side2 == declared, f"|z_i - z_j|^2 = {side2}, payload claims {declared}")


def _complex_circle_line(check: dict[str, Any]) -> None:
    """Membership gates |z - c|^2 = r^2 and Re(alpha * z) = k (PLAN §3.3)."""

    z = gaussian(check.get("z"), "z")
    saw_section = False
    if "r2" in check or "center" in check or "on_circle" in check:
        center = gaussian(check.get("center"), "center")
        r2 = rat(check.get("r2"), "r2")
        on_circle = as_bool(check.get("on_circle"), "on_circle")
        actual = g_mod2(g_sub(z, center)) == r2
        require(actual is on_circle, f"circle membership is {actual}, payload claims {on_circle}")
        saw_section = True
    if "alpha" in check or "k" in check or "on_line" in check:
        alpha = gaussian(check.get("alpha"), "alpha")
        k = rat(check.get("k"), "k")
        on_line = as_bool(check.get("on_line"), "on_line")
        actual = g_mul(alpha, z)[0] == k
        require(actual is on_line, f"line membership is {actual}, payload claims {on_line}")
        saw_section = True
    require(saw_section, "complex_circle_line needs a circle and/or line section")


def _poly_eval_gaussian(
    coeffs: list[tuple[Fraction, Fraction]], z: tuple[Fraction, Fraction]
) -> tuple[Fraction, Fraction]:
    total = (Fraction(0), Fraction(0))
    for coefficient in reversed(coeffs):
        total = g_add(g_mul(total, z), coefficient)
    return total


def _conj_pair_gate(check: dict[str, Any]) -> None:
    """Real-coefficient gate: the conjugate of a root is forced to be a root
    exactly when every coefficient has zero imaginary part. Both directions
    are recomputed: p(root) = 0 always, p(conj root) = 0 when forced."""

    coeffs_raw = check.get("coeffs")
    if not isinstance(coeffs_raw, list) or len(coeffs_raw) < 2:
        raise ValueError("coeffs must list at least two polynomial coefficients")
    coeffs = [gaussian(item, f"coeffs[{index}]") for index, item in enumerate(coeffs_raw)]
    root = gaussian(check.get("root"), "root")
    conj_forced = as_bool(check.get("conj_forced"), "conj_forced")
    zero = (Fraction(0), Fraction(0))
    require(_poly_eval_gaussian(coeffs, root) == zero, "declared root is not a root")
    all_real = all(coefficient[1] == 0 for coefficient in coeffs)
    require(
        all_real is conj_forced,
        f"coefficients all real = {all_real}, payload claims conj_forced={conj_forced}",
    )
    if conj_forced:
        require(
            _poly_eval_gaussian(coeffs, g_conj(root)) == zero,
            "conjugate of the root fails to be a root despite real coefficients",
        )


def _mobius_eval(check: dict[str, Any]) -> None:
    """(a*z + b)/(c*z + d) with an exact pole gate; a*d - b*c must not vanish."""

    a = gaussian(check.get("a"), "a")
    b = gaussian(check.get("b"), "b")
    c = gaussian(check.get("c"), "c")
    d = gaussian(check.get("d"), "d")
    z = gaussian(check.get("z"), "z")
    zero = (Fraction(0), Fraction(0))
    require(
        g_sub(g_mul(a, d), g_mul(b, c)) != zero,
        "degenerate Mobius map: a*d - b*c = 0",
    )
    denominator = g_add(g_mul(c, z), d)
    expect_undefined = as_bool(check.get("expect_undefined", False), "expect_undefined")
    if denominator == zero:
        require(expect_undefined, "z is a pole but expect_undefined is not set")
        return
    require(not expect_undefined, "expect_undefined=true but c*z + d != 0")
    result = gaussian(check.get("result"), "result")
    actual = g_div(g_add(g_mul(a, z), b), denominator)
    require(actual == result, f"Mobius value is {actual}, payload claims {result}")


OPS: dict[str, OpFn] = {
    "gaussian_rat_arith": _gaussian_rat_arith,
    "cmod2": _cmod2,
    "demoivre_pow": _demoivre_pow,
    "roots_of_unity": _roots_of_unity,
    "complex_circle_line": _complex_circle_line,
    "conj_pair_gate": _conj_pair_gate,
    "mobius_eval": _mobius_eval,
}
