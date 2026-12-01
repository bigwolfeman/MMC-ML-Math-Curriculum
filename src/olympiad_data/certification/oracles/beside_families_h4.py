"""Recomputes for the proof-machinery core siblings (24.17-24.21, 25.17-25.20, 26.17).

Registered in ``beside_siblings.FAMILY_MODULES``. Each function reads the
drawn data from the ``cert_payload`` and recomputes the answer with its own
arithmetic (nothing is imported from the generator). The returned marks are
values a ``check:`` line of the trace must carry for the draw to reach C2:
the recomputed number the check line verifies. A payload whose data fails
the family's precondition (k < 2, an even offset, a residue that is a
square) is refuted through a wrong expected answer.
"""

from __future__ import annotations

from olympiad_data.certification.oracles.beside_siblings import Unknown

from olympiad_data.core.text_norm import RENDER_MINUS as MINUS  # noqa: E402


def _g(n: int) -> str:
    return (MINUS if n < 0 else "") + f"{abs(n):,}"


def _squares(m: int) -> set[int]:
    out = set()
    for r in range(m):
        out.add(pow(r, 2, m))
    return out


def _set(values) -> str:
    return "{" + ", ".join(_g(v) for v in sorted(values)) + "}"


def _k(data: dict) -> int:
    k = int(data["k"])
    if k < 2:
        raise Unknown(f"k={k} below 2")
    return k


def square_divisor(data: dict):
    k = _k(data)
    sq = 1
    for _ in range(2):
        sq *= k
    return f"{_g(sq)} ∣ n^2", (f"÷{_g(sq)}=m²∈ℤ ✓",), (f"k={k}", f"k²={sq}")


def dependency_lemma(data: dict):
    k = _k(data)
    sq = k ** 2
    return f"n^2 = {_g(sq)}·m^2", (f"n²÷{_g(sq)}=m²∈ℤ ✓",), (f"k={k}", f"k²={sq}")


def rewrite_chain(data: dict):
    k = _k(data)
    # (a+kb)² − (a−kb)² at a = b = 1, the coefficient of ab in the identity.
    coeff = (1 + k) ** 2 - (1 - k) ** 2
    return f"{_g(coeff)}ab", (f"={_g(coeff)} ✓",), (f"k={k}", f"coefficient={coeff}")


def conjunction_bounds(data: dict):
    k = _k(data)
    k2, k3 = k ** 2, k ** 3
    return (f"n^2 ≥ {_g(k2)}, n^3 ≥ {_g(k3)}", (f"n²≥{_g(k2)}", f"n³≥{_g(k3)}"),
            (f"k={k}", f"k²={k2}", f"k³={k3}"))


def forall_even_power(data: dict):
    v, e = str(data["v"]), int(data["e"])
    if e < 2 or e % 2:
        return "odd exponent", (), (f"e={e}",)
    return f"{v}^{e} ≥ 0", (f"({v}^{e // 2})² ≥ 0 ✓",), (f"e={e}",)


def minus_one_nonresidue(data: dict):
    m = int(data["m"])
    sq = _squares(m)
    if (m - 1) in sq:
        return "−1 is a square residue", (), (f"m={m}", f"squares={sorted(sq)}")
    return f"(n^2 + 1) mod {m} ≠ 0", (f"{m - 1} ∉ {_set(sq)}",), (f"m={m}", f"squares={sorted(sq)}")


def nonresidue(data: dict):
    m, t = int(data["m"]), int(data["t"])
    sq = _squares(m)
    if not 0 <= t < m or t in sq:
        return "square residue", (), (f"m={m}", f"t={t}", f"squares={sorted(sq)}")
    return f"x^2 mod {m} ≠ {t}", (f"{t} ∉ {_set(sq)}",), (f"m={m}", f"t={t}", f"squares={sorted(sq)}")


def parity_product(data: dict):
    c = int(data["c"])
    # n(n+c) mod 2 over both residues of n
    values = {(n * (n + c)) % 2 for n in (0, 1)}
    if values != {0}:
        return "not always even", (), (f"c={c}",)
    return f"2 ∣ n(n+{c})", (f"2 ∣ n(n+{c}) ✓",), (f"c={c}", "n(n+c) mod 2 = 0 for n in {0, 1}")


def scaled_odd_sum(data: dict):
    c = int(data["c"])
    if c < 1:
        raise Unknown(f"c={c} below 1")
    for n in range(8):
        if sum(c * (2 * i + 1) for i in range(n)) != c * n * n:
            return "no closed form c·n²", (), (f"c={c}",)
    coeff = "" if c == 1 else _g(c)
    return f"S(n) = {coeff}n^2", (f"S(0)=0={c}·0² ✓",), (f"c={c}", "S(n)=c·n² for n in 0..7")


FAMILIES = {
    "core_square_divisor": square_divisor,
    "core_dependency_lemma": dependency_lemma,
    "core_rewrite_chain": rewrite_chain,
    "core_conjunction_bounds": conjunction_bounds,
    "core_forall_even_power": forall_even_power,
    "core_minus_one_nonresidue": minus_one_nonresidue,
    "core_nonresidue_raa": nonresidue,
    "core_nonresidue_mod89": nonresidue,
    "core_parity_product": parity_product,
    "core_scaled_odd_sum": scaled_odd_sum,
}
