"""Recomputes for the band-8 beside siblings 8.8-8.11 (generators/beside_siblings/number_theory_08.py).

Each function recomputes the answer from the ``cert_payload`` data by the
definition (brute search over one period, or the gcd of the Euclid triple),
not by the criterion the generator's trace uses, so the two are independent.

Scope note: band 8 is a computational certification stage
(``traces/computational.py``), so ``certifier.build_certification_report``
does not run domain oracles for it. These recomputes run through
``beside_siblings.certify`` in the sibling tests, which call it directly.
"""

from __future__ import annotations

import math

from olympiad_data.certification.oracles.beside_siblings import Unknown

SOLUTION = "solution exists"
NO_SOLUTION = "no solution"


def _int(data: dict, key: str) -> int:
    value = data[key]
    if not isinstance(value, int) or isinstance(value, bool):
        raise Unknown(f"{key} is not an integer: {value!r}")
    return value


def _boundary_residue_linear(data: dict):
    m, k, r = _int(data, "m"), _int(data, "k"), _int(data, "r")
    if m < 2 or r != m - 1:
        raise Unknown("the boundary class must be n ≡ m − 1")
    value = (r * r + k * r) % m
    text = f"{value:,}"
    return text, (), (f"(r^2+k*r) mod m = {value}",)


def _integer_solvability(data: dict):
    kind = data["kind"]
    if kind == "sum_two_squares":
        n = _int(data, "n")
        ok = any(math.isqrt(n - x * x) ** 2 == n - x * x for x in range(math.isqrt(n) + 1))
        detail = f"search x^2+y^2={n}"
    elif kind == "square_congruence":
        m, t = _int(data, "m"), _int(data, "t")
        ok = any((x * x - t) % m == 0 for x in range(m))
        detail = f"search x^2 ≡ {t} mod {m}"
    elif kind == "linear_congruence":
        a, b, m = _int(data, "a"), _int(data, "b"), _int(data, "m")
        ok = any((a * x - b) % m == 0 for x in range(m))
        detail = f"search {a}x ≡ {b} mod {m}"
    elif kind == "crt_pair":
        a, m, b, n = (_int(data, key) for key in ("a", "m", "b", "n"))
        ok = any((x - a) % m == 0 and (x - b) % n == 0 for x in range(m * n))
        detail = f"search x ≡ {a} mod {m}, x ≡ {b} mod {n}"
    else:
        raise Unknown(f"unknown kind {kind!r}")
    return (SOLUTION if ok else NO_SOLUTION), (), (detail,)


def _candidate_class(data: dict):
    c, m, a, r = (_int(data, key) for key in ("c", "m", "a", "r"))
    ok = a * (c - r) % m == 0
    return ("yes" if ok else "no"), (), (f"{a}*({c}-{r}) mod {m} = {a * (c - r) % m}",)


def _euclid_param_check(data: dict):
    m, n = _int(data, "m"), _int(data, "n")
    if not 0 < n < m:
        raise Unknown("Euclid parameters need 0 < n < m")
    g = math.gcd(m * m - n * n, 2 * m * n, m * m + n * n)
    return ("primitive triple" if g == 1 else "not primitive"), (), (f"gcd of the triple = {g}",)


FAMILIES = {
    "b8_boundary_residue_linear": _boundary_residue_linear,
    "b8_integer_solvability": _integer_solvability,
    "b8_candidate_class": _candidate_class,
    "b8_euclid_param_check": _euclid_param_check,
}
