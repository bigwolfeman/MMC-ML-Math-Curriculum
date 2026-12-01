"""Oracle recomputes of the bands 24-27 beside siblings (fork SIB-BESIDE-P2).

Registered through ``beside_siblings.FAMILY_MODULES``. Each function
recomputes the answer from the payload with its own code (it imports nothing
from the generator) and returns ``(expected_answer, leaf_marks, details)``:
the draw reaches C2 when one ``check:`` line of the trace carries every mark.
"""

from __future__ import annotations

from olympiad_data.certification.oracles.beside_siblings import Unknown

from olympiad_data.core.text_norm import RENDER_MINUS as MINUS  # noqa: E402


def _n(v: int) -> str:
    return (MINUS if v < 0 else "") + f"{abs(v):,}"


def _pair(data: dict, key: str) -> list[int]:
    v = data[key]
    if not (isinstance(v, list) and len(v) == 2 and all(isinstance(x, int) for x in v)):
        raise Unknown(f"{key} is not an integer pair")
    return v


def _incidence(data: dict) -> tuple[str, tuple[str, ...], tuple[str, ...]]:
    lane = data.get("lane")
    if lane == "incidence_on_circle":
        o, p, r2 = _pair(data, "o"), _pair(data, "p"), int(data["r2"])
        d2 = (p[0] - o[0]) ** 2 + (p[1] - o[1]) ** 2
        on = d2 == r2
        return ("on_circle(P, O)" if on else "¬on_circle(P, O)",
                (f"{_n(d2)}{'=' if on else '≠'}{_n(r2)}",), (f"|PO|²={d2}", f"r²={r2}"))
    if lane == "incidence_foot":
        a, b, q, f = (_pair(data, k) for k in ("a", "b", "q", "f"))
        if a == b:
            raise Unknown("A = B defines no line")
        cross = (f[0] - a[0]) * (b[1] - a[1]) - (f[1] - a[1]) * (b[0] - a[0])
        dot = (q[0] - f[0]) * (b[0] - a[0]) + (q[1] - f[1]) * (b[1] - a[1])
        foot = cross == 0 and dot == 0
        marks = (f"{_n(cross)}{'=' if cross == 0 else '≠'}0", f"{_n(dot)}{'=' if dot == 0 else '≠'}0")
        return ("foot(F, Q, AB)" if foot else "¬foot(F, Q, AB)", marks, (f"cross={cross}", f"dot={dot}"))
    if lane == "incidence_midpoint":
        a, b, m = (_pair(data, k) for k in ("a", "b", "m"))
        s = [a[0] + b[0], a[1] + b[1]]
        twice = [2 * m[0], 2 * m[1]]
        mid = s == twice
        mark = f"[{_n(twice[0])}, {_n(twice[1])}]{'=' if mid else '≠'}[{_n(s[0])}, {_n(s[1])}]"
        return ("midpoint(M, A, B)" if mid else "¬midpoint(M, A, B)", (mark,), (f"A+B={s}", f"2M={twice}"))
    raise Unknown(f"incidence lane {lane!r}")


def _prime(n: int) -> bool:
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def _least_witness(data: dict) -> tuple[str, tuple[str, ...], tuple[str, ...]]:
    b, k = int(data["b"]), int(data["k"])
    for n in range(0, 10_000):
        if not _prime(n * n + b * n + k):
            return str(n), (f"n={n} ✓",), (f"f({n})={n * n + b * n + k}",)
    raise Unknown("no composite value below n=10000")


def _smallest_prime_factor(data: dict) -> tuple[str, tuple[str, ...], tuple[str, ...]]:
    n = int(data["n"])
    if n < 4 or _prime(n):
        raise Unknown(f"{n} is not composite")
    p = next(d for d in range(2, n) if n % d == 0)
    return str(p), (f"→ {p} ✓", f"{p}∣{_n(n)}"), (f"N={n}", f"spf={p}")


def _vieta_roots(data: dict) -> tuple[str, tuple[str, ...], tuple[str, ...]]:
    s, p = int(data["s"]), int(data["p"])
    if p == 0:
        raise Unknown("constant term 0")
    roots = sorted({x for d in range(1, abs(p) + 1) if p % d == 0 for x in (d, -d) if x * x - s * x + p == 0})
    if not roots:
        return "∅", (), ("no integer root",)
    answer = "{" + ", ".join(_n(r) for r in roots) + "}"
    return answer, (f"·{_n(roots[-1])}={_n(p)} ✓",), (f"roots={roots}",)


def _area2(data: dict) -> tuple[str, tuple[str, ...], tuple[str, ...]]:
    a, b, c = (_pair(data, k) for k in ("a", "b", "c"))
    det = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    if det == 0:
        raise Unknown("degenerate triangle")
    return str(abs(det)), (f"{abs(det)}≠0",), (f"det={det}",)


def _root_flip(data: dict) -> tuple[str, tuple[str, ...], tuple[str, ...]]:
    a, b, k, c = (int(data[x]) for x in ("a", "b", "k", "c"))
    if a * a + b * b - k * a * b != c:
        raise Unknown("(a, b) does not solve the stated equation")
    # the roots of x² − k·b·x + (b² − c) = 0 other than a, found by search over the divisors of b² − c
    const = b * b - c
    others = sorted({x for x in range(-abs(k * b) - abs(const) - 1, abs(k * b) + abs(const) + 2)
                     if x != a and x * x - k * b * x + const == 0})
    if len(others) != 1:
        raise Unknown(f"second root not unique: {others}")
    a2 = others[0]
    return f"({_n(b)}, {_n(a2)})", (f"{a}·{a2}={_n(a * a2)}", f"={_n(const)} ✓"), (f"a'={a2}",)


FAMILIES = {
    "vieta_root_flip": _root_flip,
    "incidence_verdicts": _incidence,
    "least_composite_witness": _least_witness,
    "smallest_prime_factor": _smallest_prime_factor,
    "vieta_integer_roots": _vieta_roots,
    "triangle_area2": _area2,
}
