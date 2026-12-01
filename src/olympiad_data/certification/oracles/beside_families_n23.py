"""Band-23 beside-sibling recomputes (23.13, 23.14, 23.15) for the
``beside_siblings`` oracle. Each recompute works from the cert_payload's drawn
data by brute force (a search over residues or exponents), not by the
generator's constructive method, so the two cannot share a bug.
"""

from __future__ import annotations

import math

from olympiad_data.certification.oracles.beside_siblings import Unknown

from olympiad_data.core.text_norm import RENDER_MINUS as MINUS  # noqa: E402


def _int(n: int) -> str:
    return (MINUS if n < 0 else "") + f"{abs(n):,}"


def _crt_three_system(data: dict):
    system = [(int(a), int(m)) for a, m in data["system"]]
    if len(system) != 3 or any(m < 2 or not 0 <= a < m for a, m in system):
        raise Unknown("three congruences with 0 <= a < m expected")
    lcm = math.lcm(*(m for _, m in system))
    sols = [x for x in range(lcm) if all(x % m == a for a, m in system)]
    if not sols:
        edges = [(i, j) for i, j in ((0, 1), (0, 2), (1, 2))
                 if (system[j][0] - system[i][0]) % math.gcd(system[i][1], system[j][1]) != 0]
        i, j = edges[0]
        return "no solution", (f"e{i + 1}{j + 1} ✗",), (f"first incompatible edge e{i + 1}{j + 1}",)
    if len(sols) != 1:
        raise Unknown("merged class is not unique modulo the lcm")
    r = sols[0]
    marks = tuple(f"{r} \\bmod {m}={a}" for a, m in system)
    return f"{_int(r)} mod {_int(lcm)}", marks, (f"x={r}", f"lcm={lcm}")


def _nt_two_step(data: dict):
    lane = data["lane"]
    if lane == "crt_then_euler":
        a1, m1, a2, m2, e, big_m = (int(data[k]) for k in ("a1", "m1", "a2", "m2", "e", "M"))
        if big_m != m1 * m2:
            raise Unknown("modulus is not m1*m2")
        x = next(v for v in range(big_m) if v % m1 == a1 and v % m2 == a2)
        value = pow(x, e, big_m)
        return _int(value), (f"{x} \\bmod {m1}={a1}", f"≡{value} (mod {big_m}) ✓"), (f"x={x}",)
    if lane == "lte_then_order":
        b, t = int(data["b"]), int(data["t"])
        mod = 2 ** t
        e = next(k for k in range(1, mod + 1) if pow(b, k, mod) == 1)
        mark = f"→ e=1 ✓" if e == 1 else f"v₂({b}^{e}−1)="
        return _int(e), (mark,), (f"order of {b} mod 2^{t} = {e}",)
    if lane == "pell_then_residue":
        d, m = int(data["D"]), int(data["m"])
        y = 1
        while True:
            x2 = d * y * y + 1
            x = math.isqrt(x2)
            if x * x == x2:
                break
            y += 1
            if y > 10_000:
                raise Unknown("no fundamental solution below the search bound")
        return f"({x % m}, {y % m})", (f"{x}²−{d}·{y}²",), (f"fundamental=({x}, {y})",)
    if lane == "square_multiplier":
        n = int(data["n"])
        k = math.isqrt(n)
        if k * k == n:
            return f"x = {k}y", (f"({k}y)²={n}y²",), ("n is a square",)
        return "no solution", ("no solution ✓",), ("n is not a square: sqrt(n) irrational",)
    raise Unknown(f"lane {lane!r}")


def _noncoprime_linear_congruence(data: dict):
    a, b, m = int(data["a"]), int(data["b"]), int(data["m"])
    sols = [x for x in range(m) if (a * x - b) % m == 0]
    if not sols:
        g = math.gcd(a, m)
        return "no solution", (f"{b} \\bmod {g}={b % g}",), ("empty",)
    x0 = sols[0]
    return "{" + ", ".join(_int(s) for s in sols) + "}", (f"{a}·{x0}={a * x0}",), (f"{len(sols)} solutions",)


FAMILIES = {
    "crt_three_system": _crt_three_system,
    "nt_two_step": _nt_two_step,
    "noncoprime_linear_congruence": _noncoprime_linear_congruence,
}
