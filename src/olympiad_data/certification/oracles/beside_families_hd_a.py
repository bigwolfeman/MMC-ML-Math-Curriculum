"""Oracle recomputes of the HD-A half-drop siblings (15.20, 16.25, 32.14, 25.21, 25.22).

Registered through ``beside_siblings.FAMILY_MODULES``. Each function
recomputes the answer from the payload with its own method (it imports nothing
from the generator): 15.20 builds a regular graph and counts, 16.25 scans the
squares, 32.14 row-reduces [A | I], 25.21 solves the quadratic by its
discriminant, 25.22 multiplies and divides. It returns ``(expected_answer,
leaf_marks, details)``; the draw reaches C2 when one ``check:`` line of the
trace carries every mark.
"""

from __future__ import annotations

import math
from fractions import Fraction

from olympiad_data.certification.oracles.beside_siblings import Unknown
from olympiad_data.core.text_norm import RENDER_MINUS as MINUS


def _n(v: int) -> str:
    return (MINUS if v < 0 else "") + f"{abs(v):,}"


def _q(x: Fraction) -> str:
    x = Fraction(x)
    return _n(x.numerator) if x.denominator == 1 else f"{_n(x.numerator)}/{_n(x.denominator)}"


def _int(data: dict, key: str) -> int:
    v = data[key]
    if not isinstance(v, int) or isinstance(v, bool):
        raise Unknown(f"{key} is not an integer")
    return v


# --------------------------------------------------------------------- 15.20


def _regular_degrees(v: int, d: int) -> tuple[list[int], int]:
    """Degrees and edge count of the circulant on Z_v: offsets ±1..±⌊d/2⌋,
    plus the antipode when d is odd (v even)."""
    edges = set()
    for i in range(v):
        for k in range(1, d // 2 + 1):
            edges.add(frozenset((i, (i + k) % v)))
        if d % 2 == 1:
            edges.add(frozenset((i, (i + v // 2) % v)))
    deg = [0] * v
    for e in edges:
        for x in e:
            deg[x] += 1
    return deg, len(edges)


def _regular_graph_handshake(data: dict):
    lane = data.get("lane")
    v, d, e = _int(data, "v"), _int(data, "d"), _int(data, "e")
    if not (3 <= d <= v - 1) or (v * d) % 2:
        raise Unknown(f"no {d}-regular simple graph on {v} vertices in the sibling's pool")
    deg, edges = _regular_degrees(v, d)
    if set(deg) != {d}:
        raise Unknown("circulant witness is not regular")
    details = (f"witness: circulant on {v} vertices, degree {d}, {edges} edges",)
    if lane == "regular_edges":
        return _n(edges), (f"2·{_n(edges)}={_n(v * d)}",), details
    if lane == "regular_vertices":
        # the vertex counts n with an n-vertex d-regular graph of e edges: n·d = 2e
        cands = [n for n in range(d + 1, 2 * e + 2) if n * d == 2 * e]
        if len(cands) != 1:
            raise Unknown(f"vertex count not unique: {cands}")
        if edges != e:
            return "edge count mismatch", (), details + (f"payload e={e}",)
        return _n(cands[0]), (f"{cands[0]}·{d}={_n(2 * e)}=2·{_n(e)}",), details
    if lane == "regular_degree":
        cands = [k for k in range(v) if v * k == 2 * e]
        if len(cands) != 1:
            raise Unknown(f"degree not unique: {cands}")
        if edges != e:
            return "edge count mismatch", (), details + (f"payload e={e}",)
        return _n(cands[0]), (f"{v}·{cands[0]}={_n(2 * e)}=2·{_n(e)}",), details
    raise Unknown(f"lane {lane!r}")


# --------------------------------------------------------------------- 16.25


def _zero_term_square(data: dict):
    n = _int(data, "n")
    zero = data.get("zero")
    if zero not in ("x", "y") or n < 1:
        raise Unknown("zero term must be x or y, n >= 1")
    roots = []
    x = 0
    while x * x <= n:
        if x * x + 0 * 0 == n:
            roots.append(x)
        x += 1
    if not roots:
        return "no solution", ("no square",), (f"no x with x²={n}",)
    (r,) = roots
    ans = f"({_n(r)}, 0)" if zero == "y" else f"(0, {_n(r)})"
    return ans, (f"{_n(r)}²={_n(n)}",), (f"x²={n} at x={r}",)


# --------------------------------------------------------------------- 32.14


def _inverse_or_singular(data: dict):
    a = data["a"]
    if not (isinstance(a, list) and len(a) == 2 and all(isinstance(r, list) and len(r) == 2 for r in a)):
        raise Unknown("a is not a 2x2 matrix")
    m = [[Fraction(x) for x in row] + [Fraction(int(i == j)) for j in range(2)] for i, row in enumerate(a)]
    for col in range(2):
        pivot = next((i for i in range(col, 2) if m[i][col] != 0), None)
        if pivot is None:
            return "singular", ("✓",), ("row reduction: no pivot in column %d" % (col + 1),)
        m[col], m[pivot] = m[pivot], m[col]
        f = m[col][col]
        m[col] = [x / f for x in m[col]]
        for i in range(2):
            if i != col and m[i][col] != 0:
                g = m[i][col]
                m[i] = [x - g * y for x, y in zip(m[i], m[col])]
    inv = [row[2:] for row in m]
    ans = "[" + ", ".join("[" + ", ".join(_q(x) for x in row) + "]" for row in inv) + "]"
    return ans, ("[1, 1] ✓",), ("row reduction of [A | I]",)


# --------------------------------------------------------------------- 25.21


def _vieta_root_flip(data: dict):
    a, b, k = _int(data, "a"), _int(data, "b"), _int(data, "k")
    var = data.get("var")
    if var not in ("a", "b"):
        raise Unknown("var must be a or b")
    if a * a + b * b != k * (a * b + 1):
        raise Unknown("(a, b) does not solve (a²+b²)/(ab+1)=k")
    cur, fixed = (a, b) if var == "a" else (b, a)
    # t² − (k·fixed)·t + (fixed² − k) = 0; roots from the discriminant
    p, c = k * fixed, fixed * fixed - k
    disc = p * p - 4 * c
    s = math.isqrt(disc)
    if s * s != disc or (p + s) % 2:
        raise Unknown("the quadratic has no integer roots")
    roots = {(p + s) // 2, (p - s) // 2}
    if cur not in roots:
        raise Unknown("the current value is not a root")
    others = roots - {cur}
    if len(others) != 1:
        raise Unknown("double root: no other root")
    (other,) = others
    if not (0 <= other < cur):
        return "no descent", (), (f"other root {other} is not below {cur}",)
    return _n(other), (f"{_n(cur)}·{_n(other)}={_n(c)}",), (f"roots {sorted(roots)}",)


# --------------------------------------------------------------------- 25.22


def _is_prime(n: int) -> bool:
    return n >= 2 and all(n % d for d in range(2, math.isqrt(n) + 1))


def _euclid_witness(data: dict):
    primes = data["primes"]
    if not (isinstance(primes, list) and 2 <= len(primes) <= 4 and all(isinstance(p, int) for p in primes)):
        raise Unknown("primes is not a list of 2-4 integers")
    if len(set(primes)) != len(primes) or not all(_is_prime(p) for p in primes):
        raise Unknown("the list is not distinct primes")
    n = 1
    for p in primes:
        n *= p
    n += 1
    if any(n % p != 1 for p in primes):
        return "remainder not 1", (), (f"N={n}",)
    marks = tuple(f"{_n(n)} \\bmod {p}=1" for p in primes[:1])
    return _n(n), marks, (f"N={n}", "remainders " + ",".join(str(n % p) for p in primes))


FAMILIES = {
    "regular_graph_handshake_15_20": _regular_graph_handshake,
    "zero_term_square_16_25": _zero_term_square,
    "inverse_or_singular_32_14": _inverse_or_singular,
    "vieta_root_flip_25_21": _vieta_root_flip,
    "euclid_witness_25_22": _euclid_witness,
}
