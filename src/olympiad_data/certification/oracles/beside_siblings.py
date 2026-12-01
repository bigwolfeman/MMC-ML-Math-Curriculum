"""Certification oracle for the beside-sibling stages (generators/beside_siblings).

Each family recomputes its answer from the structured ``cert_payload`` the
generator attaches, with its own code: nothing here imports the generator's
arithmetic, so a generator bug cannot certify itself. A family returns the
recomputed answer and the values a ``check:`` line of the trace must carry;
when the trace's check line carries them the draw earns C2 (a bound proof
leaf), else C1 (answer oracle only).

A payload whose ``sibling_family`` is not listed here is not this oracle's business
(returns an empty certification), so the module is inert for every other stage.
"""

from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import (
    OracleCertification,
    refuted_check,
    unknown_check,
    verified_check,
)
from olympiad_data.generators.base import Problem
from olympiad_data.generators.cert_payload import decode_cert_payload
from olympiad_data.traces.strategy import StrategyTraceValidationReport

from olympiad_data.core.text_norm import RENDER_MINUS as MINUS  # noqa: E402


class _Unknown(Exception):
    """The payload lacks the structure the family needs."""


def _num(x: Fraction | int) -> str:
    """Canonical sibling integer or rational (STYLE.md §3.1)."""
    x = Fraction(x)
    def whole(n: int) -> str:
        return (MINUS if n < 0 else "") + f"{abs(n):,}"
    if x.denominator == 1:
        return whole(x.numerator)
    return f"{whole(x.numerator)}/{whole(x.denominator)}"


# --------------------------------------------------------------- families


def _domino_region_tiling(data: dict) -> tuple[str, tuple[str, ...], tuple[str, ...]]:
    """15.19: `not possible` iff the colour classes differ; `possible` iff the
    payload's tiling is an exact disjoint domino cover of the region."""
    a, b = int(data["a"]), int(data["b"])
    removed = {tuple(int(v) for v in c) for c in data["removed"]}
    if len(removed) != 2:
        raise _Unknown("two distinct removed squares expected")
    cells = {(x, y) for x in range(a + 1) for y in range(b + 1)}
    if not removed <= cells:
        raise _Unknown("removed square outside the board")
    cells -= removed
    even = sum(1 for x, y in cells if (x + y) % 2 == 0)
    odd = len(cells) - even
    if even != odd:
        return "not possible", (f"{even}≠{odd}",), (f"even={even}", f"odd={odd}")
    tiling = data.get("tiling")
    if not tiling:
        raise _Unknown("balanced region without a tiling to check")
    covered: set[tuple[int, int]] = set()
    for (x, y), direction in tiling:
        other = (x, y + 1) if direction == "up" else (x + 1, y) if direction == "right" else None
        if other is None:
            raise _Unknown(f"domino direction {direction!r}")
        pair = {(x, y), other}
        if not pair <= cells or pair & covered:
            return "tiling invalid", (), (f"domino {(x, y)} {direction} leaves the region or overlaps",)
        covered |= pair
    if covered != cells:
        return "tiling invalid", (), ("tiling does not cover the region",)
    n = len(tiling)
    return "possible", (f"{n}·2={2 * n}",), (f"dominoes={n}", f"cells={len(cells)}")


def _span_membership_verdict(data: dict) -> tuple[str, tuple[str, ...], tuple[str, ...]]:
    """32.13: target ∈ span(c1, c2) over ℚ, by Gaussian elimination on
    [c1 | c2 | target] (rank comparison), independent of the trace's determinants."""
    c1 = [Fraction(v) for v in data["c1"]]
    c2 = [Fraction(v) for v in data["c2"]]
    t = [Fraction(v) for v in data["target"]]
    rows = [[c1[0], c2[0], t[0]], [c1[1], c2[1], t[1]]]

    def rank(mat: list[list[Fraction]], cols: int) -> int:
        m = [row[:cols] for row in mat]
        r = 0
        for c in range(cols):
            pivot = next((i for i in range(r, len(m)) if m[i][c] != 0), None)
            if pivot is None:
                continue
            m[r], m[pivot] = m[pivot], m[r]
            for i in range(len(m)):
                if i != r and m[i][c] != 0:
                    f = m[i][c] / m[r][c]
                    m[i] = [m[i][j] - f * m[r][j] for j in range(cols)]
            r += 1
        return r

    ra, rb = rank(rows, 2), rank(rows, 3)
    answer = "yes" if ra == rb else "no"
    details = (f"rank[c1|c2]={ra}", f"rank[c1|c2|target]={rb}")
    if answer == "no":
        e = c1[0] * t[1] - c1[1] * t[0]
        return answer, (f"{_num(e)}≠0",), details
    witness = data.get("witness")
    if not witness:
        raise _Unknown("yes without a witness")
    s, u = (Fraction(w) for w in witness)
    if [s * c1[i] + u * c2[i] for i in range(2)] != t:
        return "witness invalid", (), details + (f"witness={witness}",)
    return answer, (f"[{_num(t[0])}, {_num(t[1])}]=target ✓",), details + (f"witness=({_num(s)}, {_num(u)})",)


_FAMILIES: dict[str, Callable[[dict], tuple[str, tuple[str, ...], tuple[str, ...]]]] = {
    "domino_region_tiling": _domino_region_tiling,
    "span_membership_verdict": _span_membership_verdict,
}


# Family recomputes of the other sibling groups live in their own modules, one
# per group, each exposing ``FAMILIES: dict[str, recompute]`` with the same
# contract as the functions above (return the expected answer, the marks a
# ``check:`` line must carry for C2, and details; raise ``Unknown`` when the
# payload lacks structure). Add a module here and nowhere else.
FAMILY_MODULES: tuple[str, ...] = (
    "olympiad_data.certification.oracles.beside_families_n16",
    "olympiad_data.certification.oracles.beside_families_p2",
    "olympiad_data.certification.oracles.beside_families_b8",
    "olympiad_data.certification.oracles.beside_families_n23",
    "olympiad_data.certification.oracles.beside_families_h4",
    "olympiad_data.certification.oracles.beside_families_g9",
    "olympiad_data.certification.oracles.beside_families_hd_a",
    "olympiad_data.certification.oracles.beside_families_hd_b",
)

Unknown = _Unknown
_LOADED = False


def _load_families() -> dict[str, Callable[[dict], tuple[str, tuple[str, ...], tuple[str, ...]]]]:
    global _LOADED
    if not _LOADED:
        import importlib

        for name in FAMILY_MODULES:
            module = importlib.import_module(name)
            for family, fn in module.FAMILIES.items():
                if family in _FAMILIES and _FAMILIES[family] is not fn:
                    raise ValueError(f"family {family!r} registered twice ({name})")
                _FAMILIES[family] = fn
        _LOADED = True
    return _FAMILIES


def certify(problem: Problem, trace_report: StrategyTraceValidationReport) -> OracleCertification:
    families = _load_families()
    data = decode_cert_payload(getattr(problem, "cert_payload", None))
    if not data or data.get("sibling_family") not in families:
        return OracleCertification()
    if not trace_report.valid:
        return OracleCertification()
    family = data["sibling_family"]
    check_id = f"beside_{family}"
    try:
        expected, leaf_marks, details = families[family](data)
    except (_Unknown, KeyError, TypeError, ValueError) as exc:
        return OracleCertification(checks=(unknown_check(
            id=check_id, backend="python", kind="beside_sibling_recompute",
            message=f"{type(exc).__name__}: {exc}"),))
    if problem.answer != expected:
        return OracleCertification(checks=(refuted_check(
            id=check_id, backend="python", kind="beside_sibling_recompute",
            message=f"answer={problem.answer!r} independently_recomputed={expected!r}",
            details=details),))
    checks = [line.content for line in problem.steps if line.content.startswith("check:")]
    bound = bool(leaf_marks) and any(all(mark in c for mark in leaf_marks) for c in checks)
    return OracleCertification(
        checks=(verified_check(
            id=check_id, backend="python", kind="beside_sibling_recompute",
            message=f"{family} answer independently recomputed" + ("; check leaf bound" if bound else ""),
            details=details),),
        achieved_level=CertificationLevel.C2_PROOF_LEAF if bound else CertificationLevel.C1_ANSWER_ORACLE,
    )
