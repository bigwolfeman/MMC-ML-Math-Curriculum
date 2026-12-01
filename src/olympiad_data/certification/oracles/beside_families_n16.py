"""Recomputes for the band-16 beside siblings 16.19-16.24 (SIB-BESIDE-N16).

Loaded by ``beside_siblings.FAMILY_MODULES``. Each function reads the
generator's ``cert_payload`` and recomputes the answer by brute force or
direct definition, with no import of the generator's arithmetic: the
generators use the LTE formula, a continued fraction, the Wilson theorem, a
residue table and a Cramer-style CRT merge, and the checks here use
repeated division, a direct y-search, the factorial itself, a full residue
scan and a scan over one period. It returns ``(expected answer, marks,
details)``; the marks are the recomputed facts a ``check:`` line must carry
for C2.
"""

from __future__ import annotations

import math

from olympiad_data.certification.oracles.beside_siblings import Unknown

from olympiad_data.core.text_norm import RENDER_MINUS as MINUS  # noqa: E402
NO_SOLUTION = "no solution"


def _int(n: int) -> str:
    return (MINUS if n < 0 else "") + f"{abs(n):,}"


def _val(p: int, n: int) -> int:
    if n == 0:
        raise Unknown("valuation of 0")
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    return k


def _prime(n: int) -> bool:
    return n > 1 and all(n % q for q in range(2, math.isqrt(n) + 1))


def padic_valuation(data: dict):
    kind = data.get("kind")
    if kind == "v2":
        b, e = int(data["b"]), int(data["e"])
        if b < 3 or b % 2 == 0 or e < 1:
            raise Unknown("v2 lane needs odd b >= 3 and e >= 1")
        ans = _val(2, b ** e - 1)
        return _int(ans), (f"v_2({b}^{e}−1)={ans}",), (f"b={b}", f"e={e}", f"v2={ans}")
    if kind == "lte":
        p, b, e = int(data["p"]), int(data["b"]), int(data["e"])
        holds = _prime(p) and p % 2 == 1 and (b - 1) % p == 0 and b % p != 0 and e != 0
        label = "LTE applies" if holds else "LTE invalid"
        mark = f"{p}{'∣' if (b - 1) % p == 0 else '∤'}{b}−1"
        return label, (mark, f"→ {label}"), (f"p={p}", f"b={b}", f"e={e}")
    if kind == "val":
        p, v = int(data["p"]), int(data["v"])
        if v == 0:
            return "undefined", ("undefined",), (f"p={p}", "v=0")
        k = _val(p, v)
        return _int(k), (f"v_{p}({_int(v)})={k}",), (f"p={p}", f"v={v}", f"k={k}")
    raise Unknown(f"padic kind {kind!r}")


def square_target(data: dict):
    m, c = int(data["m"]), int(data["c"])
    if not 0 <= c < m:
        raise Unknown("target outside 0..m-1")
    hits = [x for x in range(m) if x * x % m == c]
    if hits:
        return "solution exists", (f"\\bmod {m}={c} → solution exists",), (f"m={m}", f"c={c}", f"x={hits[0]}")
    return NO_SOLUTION, (f"{c}∉", NO_SOLUTION), (f"m={m}", f"c={c}")


def pell_first_solution(data: dict):
    d = int(data["d"])
    if d <= 0:
        raise Unknown("positive D expected")
    if math.isqrt(d) ** 2 == d:
        # (x - ay)(x + ay) = 1 with x + ay >= 1 forces y = 0: no positive solution.
        return NO_SOLUTION, (NO_SOLUTION,), (f"D={d}", "square")
    for y in range(1, 1_000_000):
        s = d * y * y + 1
        x = math.isqrt(s)
        if x * x == s:
            return f"({_int(x)}, {_int(y)})", (f"{_int(x)}^2−{d}·{_int(y)}^2=1",), (f"D={d}", f"x={x}", f"y={y}")
    raise Unknown("no Pell solution with y < 10^6")


def factorial_mod_n(data: dict):
    n = int(data["n"])
    if n < 2:
        raise Unknown("n >= 2 expected")
    r = math.factorial(n - 1) % n
    return _int(r), (f"({n}−1)! \\bmod {n}={r}",), (f"n={n}", f"r={r}")


def congruence_pair(data: dict):
    a, m1, b, m2 = (int(data[k]) for k in ("a", "m1", "b", "m2"))
    if not (0 <= a < m1 and 0 <= b < m2):
        raise Unknown("residue outside its modulus")
    period = m1 * m2 // math.gcd(m1, m2)
    sols = [x for x in range(period) if x % m1 == a and x % m2 == b]
    if not sols:
        return NO_SOLUTION, (NO_SOLUTION,), (f"lcm={period}",)
    if len(sols) != 1:
        raise Unknown("more than one class per period")
    r = sols[0]
    return f"{_int(r)} mod {_int(period)}", (f"{r} \\bmod {m1}={a}, {r} \\bmod {m2}={b}",), (f"R={r}", f"M={period}")


def two_square_pairs(data: dict):
    n = int(data["n"])
    if n < 0:
        raise Unknown("n >= 0 expected")
    pairs = [(x, y) for y in range(math.isqrt(n) + 1) for x in range(y + 1) if x * x + y * y == n]
    pairs.sort()
    if not pairs:
        return NO_SOLUTION, (NO_SOLUTION,), (f"n={n}",)
    ans = "{" + ", ".join(f"({x}, {y})" for x, y in pairs) + "}"
    return ans, tuple(f"{x}^2+{y}^2={n}" for x, y in pairs), (f"n={n}", f"pairs={pairs}")


FAMILIES = {
    "padic_valuation_16_19": padic_valuation,
    "square_target_16_20": square_target,
    "pell_first_solution_16_21": pell_first_solution,
    "factorial_mod_n_16_22": factorial_mod_n,
    "congruence_pair_16_23": congruence_pair,
    "two_square_pairs_16_24": two_square_pairs,
}
