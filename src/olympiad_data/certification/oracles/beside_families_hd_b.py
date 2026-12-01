"""Recomputes for the HD-B half-drop siblings (24.22, 24.23, 24.24, 26.19, 26.20).

Registered in ``beside_siblings.FAMILY_MODULES``. Each function reads the
drawn data from the ``cert_payload`` and recomputes the answer with its own
arithmetic; nothing is imported from the generator, and where a second route
exists the oracle takes it (24.24 solves the equation over ℚ and reads k and
m off the root in lowest terms; 26.19 fits e·n² + f·n to S(1), S(2) and
checks it on S(3..8); 26.20 finds each largest proper divisor by a downward
scan). The returned marks are strings a ``check:`` line of the trace must
carry for the draw to reach C2. A payload that breaks a family's precondition
(a witness with no factor k, an odd common difference) is refuted through a
wrong expected answer or raised as ``Unknown``.
"""

from __future__ import annotations

from fractions import Fraction

from olympiad_data.certification.oracles.beside_siblings import Unknown

from olympiad_data.core.text_norm import RENDER_MINUS as MINUS  # noqa: E402


def _g(n: int) -> str:
    return (MINUS if n < 0 else "") + f"{abs(n):,}"


def square_nonneg_bound(data: dict):
    a, b = int(data["a"]), int(data["b"])
    lhs = sum(v * v for v in (a, b))
    rhs = a * b + a * b
    gap = lhs - rhs
    if gap != (a - b) ** 2 or gap < 0:
        return "identity failed", (), (f"a={a}", f"b={b}")
    return (f"{_g(lhs)} ≥ {_g(rhs)}", (f"{_g(lhs)}−{_g(rhs)}={_g(gap)}",),
            (f"a={a}", f"b={b}", f"a²+b²−2ab={gap}"))


def exists_witness_value(data: dict):
    k, w = int(data["k"]), int(data["w"])
    if k < 2 or w < 1:
        raise Unknown(f"k={k}, w={w} out of range")
    value = w * (w + 1) + k
    if value % k:
        return "witness has no factor k", (), (f"k={k}", f"w={w}", f"f(w)={value}")
    cof = value // k
    if cof < 2:
        return "witness value not composite by k", (), (f"k={k}", f"w={w}")
    return (_g(value), (f"1<{k}<{_g(value)}", f"1<{_g(cof)} →"),
            (f"k={k}", f"w={w}", f"f(w)={value}={k}·{cof}"))


def linear_normal_form(data: dict):
    a, b, c, d = (int(data[x]) for x in ("a", "b", "c", "d"))
    if a == c:
        raise Unknown("a = c: no x-term after collecting")
    root = Fraction(d - b, a - c)  # the one rational solution of ax + b = cx + d
    k, m = root.denominator, root.numerator  # kx = m, k > 0, gcd(k, m) = 1
    lhs = "x" if k == 1 else f"{k}x"
    rhs = (MINUS if m < 0 else "") + str(abs(m))
    return (f"{lhs} = {rhs}", (f"k={k}>0", f"\\gcd({k},{abs(m)})=1 ✓"),
            (f"x={root}", f"k={k}", f"m={m}"))


def arith_sum_closed_form(data: dict):
    a, d = int(data["a"]), int(data["d"])
    if d % 2 or d <= 0 or a < 1:
        raise Unknown(f"a={a}, d={d} outside the family (d even and positive, a ≥ 1)")

    def s(n: int) -> int:
        return sum(a + d * i for i in range(n))

    # S(1) = e + f, S(2) = 4e + 2f
    e2 = s(2) - 2 * s(1)  # = 2e
    e = e2 // 2
    f = s(1) - e
    for n in range(3, 9):
        if s(n) != e * n * n + f * n:
            return "no closed form e·n²+f·n", (), (f"a={a}", f"d={d}")
    if e < 2 or abs(f) < 2:
        raise Unknown(f"e={e}, f={f} outside the family (e ≥ 2, |f| ≥ 2)")
    op, trace_op = ("+", "+") if f > 0 else (MINUS, MINUS)
    answer = f"S(n) = {e}n^2 {op} {abs(f)}n"
    return (answer, (f"S(n)={e}n²{trace_op}{abs(f)}n ∀n≥1 ✓",),
            (f"a={a}", f"d={d}", f"e={e}", f"f={f}"))


def _largest_proper_divisor(n: int) -> int:
    for dv in range(n // 2, 0, -1):
        if n % dv == 0:
            return dv
    raise Unknown(f"n={n} has no proper divisor")


def lpd_move_count(data: dict):
    n = int(data["n0"])
    if n < 2:
        raise Unknown(f"n0={n} below 2")
    start, moves = n, 0
    while n != 1:
        nxt = n - _largest_proper_divisor(n)
        if not 1 <= nxt < n:
            return "no strict decrease", (), (f"n={n}",)
        n, moves = nxt, moves + 1
    return str(moves), (f"n=1 after {moves} moves ✓",), (f"n0={start}", f"moves={moves}")


FAMILIES = {
    "hd_square_nonneg_bound": square_nonneg_bound,
    "hd_exists_witness_value": exists_witness_value,
    "hd_linear_normal_form": linear_normal_form,
    "hd_arith_sum_closed_form": arith_sum_closed_form,
    "hd_lpd_move_count": lpd_move_count,
}
