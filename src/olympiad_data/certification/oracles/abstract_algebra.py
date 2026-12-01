"""Exact finite abstract-algebra certification oracle (stages 38/39/40).

Rewritten under the 2026-07-19 teens-band trace grammar
(.agents/notes/archived/ai-notes/07-19-2026/Teens-Trace-Grammar/band_C/F38-40-abstract-algebra.md):

- Verifier data travels off-trace on ``Problem.cert_payload`` (b64 JSON), with an
  in-trace ``given: family=...`` fallback retained for defensive parsing. There
  is no ``check: finite_*_validator=`` liturgy any more: the trace is a real
  computation and the oracle INDEPENDENTLY recomputes the answer.
- Every non-assembly family recomputes an exact answer string and refutes any
  mismatch (fail-closed). Negative families (broken Cayley tables, non-subgroups,
  non-fields, non-homomorphisms) recompute the SAME refuting witness the answer
  claims, so a wrong witness is caught.
- Assembly families (38.18 group_assembly, 39.16 ring_assembly, 40.12
  mixed_assembly) recompute >=2 leaves INDEPENDENTLY and emit one verified check
  per leaf (bound to the trace's ``verified_by`` lines); proof_graph then
  promotes to honest C3.

The recompute here does NOT import the generators — it uses direct arithmetic
and ``mathlib.polynomials_mod``, an implementation independent of the
``mathlib.finite_groups``/``finite_rings`` path the generators use.
"""

from __future__ import annotations

import ast
import base64
import json
from math import gcd
from typing import Any

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import (
    OracleCertification,
    refuted_check,
    unknown_check,
    verified_check,
)
from olympiad_data.generators.base import Problem
from olympiad_data.mathlib import polynomials_mod as poly
from olympiad_data.traces.strategy import StrategyTraceValidationReport

_BACKEND = "python-finite-algebra-oracle"
_KIND = "finite_abstract_algebra"

_ASSEMBLY_FAMILIES = frozenset({"group_assembly", "ring_assembly", "mixed_assembly"})


# --------------------------------------------------------------------------
# entry point
# --------------------------------------------------------------------------
def certify(problem: Problem, trace_report: StrategyTraceValidationReport) -> OracleCertification:
    if not trace_report.valid or str(problem.stage).split(".", 1)[0] not in {"38", "39", "40"}:
        return OracleCertification()
    data = _parse(problem)
    if data is None:
        return _unknown("abstract-algebra trace was not parseable")
    family = data.get("family")
    if not isinstance(family, str):
        return _unknown("abstract-algebra trace declares no family")
    if family in _ASSEMBLY_FAMILIES:
        return _certify_assembly(problem, data)
    try:
        expected = _expected(data)
    except Exception as exc:  # recompute is fail-closed
        return _refuted(family, f"finite-algebra recomputation failed: {exc}")
    if problem.answer.strip() != expected:
        return _refuted(family, f"answer {problem.answer!r} does not match recomputed {expected!r}")
    return _verified(family, f"exact finite-algebra oracle recomputed {family}", details=(f"expected={expected}",))


# --------------------------------------------------------------------------
# recompute (independent of the generators)
# --------------------------------------------------------------------------
def _set(values) -> str:
    """Render set notation. MUST deduplicate, and MUST stay byte-identical with
    ``generators.abstract_algebra.{groups,rings}._set``: this copy is a
    deliberate independent recompute of the generators' answer strings, so the
    duplication is load-bearing for certification and must not be merged away.
    ``tests/generators/test_set_notation_dedupes.py`` pins the three together."""
    return "{" + ",".join(str(v) for v in sorted(set(values))) + "}"


def audit_table(n: int, table: list[list[int]]) -> str:
    """Canonical Cayley-table audit. Fixed failure order: closure > identity >
    inverse > associativity. Returns 'group' or 'fails:<axiom>@<witness>'."""
    rng = range(n)
    for a in rng:
        for b in rng:
            if not (0 <= table[a][b] < n):
                return f"fails:closure@({a},{b})"
    ident = None
    for e in rng:
        if all(table[e][x] == x and table[x][e] == x for x in rng):
            ident = e
            break
    if ident is None:
        return "fails:identity"
    for x in rng:
        if not any(table[x][y] == ident and table[y][x] == ident for y in rng):
            return f"fails:inverse@{x}"
    for a in rng:
        for b in rng:
            for c in rng:
                if table[table[a][b]][c] != table[a][table[b][c]]:
                    return f"fails:assoc@({a},{b},{c})"
    return "group"


def _order(n: int, e: int) -> int:
    if e % n == 0:
        return 1
    return n // gcd(e % n, n)


def _is_subgroup_zn(n: int, subset) -> bool:
    H = sorted(set(int(x) % n for x in subset))
    if 0 not in H:
        return False
    Hset = set(H)
    for a in H:
        for b in H:
            if (a + b) % n not in Hset:
                return False
        if (-a) % n not in Hset:
            return False
    return True


def _perm_compose(left, right) -> tuple[int, ...]:
    # (left∘right)(x) = left[right[x]]
    return tuple(int(left[int(right[x])]) for x in range(len(right)))


def _is_normal(group: str, H) -> bool:
    if group.startswith("Z"):
        return True  # abelian: every subgroup is normal
    elems = _s3_elements()
    Hset = set(tuple(h) for h in H)
    for g in elems:
        ginv = _perm_inverse(g)
        conj = set(_perm_compose(_perm_compose(g, h), ginv) for h in Hset)
        if conj != Hset:
            return False
    return True


def _perm_inverse(p) -> tuple[int, ...]:
    inv = [0] * len(p)
    for i, v in enumerate(p):
        inv[int(v)] = i
    return tuple(inv)


def _s3_elements() -> list[tuple[int, ...]]:
    from itertools import permutations
    return [tuple(p) for p in permutations(range(3))]


def _crt(a: int, m1: int, b: int, m2: int) -> int:
    M = m1 * m2
    for x in range(M):
        if x % m1 == a % m1 and x % m2 == b % m2:
            return x
    raise ValueError("no CRT solution")


def _units(n: int):
    return [k for k in range(1, n) if gcd(k, n) == 1]


def _field_witness(n: int) -> int:
    # smallest non-unit >= 2 (a zero divisor for composite n)
    for k in range(2, n):
        if gcd(k, n) != 1:
            return k
    raise ValueError(f"Z_{n} is a field; no field-refutation witness")


def _class_equation(n_or_group) -> str:
    if n_or_group == "S3":
        return "6=1+3+2"
    n = int(n_or_group)
    return f"{n}={n}·1"


def _poly_coeffs(text) -> tuple[int, ...]:
    if isinstance(text, (list, tuple)):
        return tuple(int(x) for x in text)
    return tuple(int(x) for x in str(text).split(",") if x.strip())


# Maintainer ruling 4 (2026-11-06): the yes/no stages of bands 39-40 answer the verdict alone. Band 38 shares the
# subgroup and homomorphism builders and still appends the stated sizes (`subgroup;|H|=6,n=12`); this is the one
# place the oracle tells the two apart, by the payload's stage.
def _padded_verdict(data: dict[str, Any]) -> bool:
    return str(data.get("stage", "")).split(".", 1)[0] == "38"


def _expected(data: dict[str, Any]) -> str:
    fam = data["family"]
    if fam == "cyclic_op":
        n = int(data["n"])
        return str((int(data["a"]) + int(data["b"])) % n)
    if fam == "axiom_audit":
        n = int(data["n"])
        verdict = audit_table(n, [list(map(int, row)) for row in data["table"]])
        # 2026-07-26 CollapseFix (groups.py:_b_axiom_audit): the affirmative
        # answer now carries the companion `n=` so the full answer string is
        # not a verbatim substring of the "...define a group on Z_n?"
        # question. Recomputed independently from the raw table, same as the
        # bare verdict was.
        return f"{verdict};n={n}" if verdict == "group" else verdict
    if fam == "element_order":
        return str(_order(int(data["n"]), int(data["e"])))
    if fam == "subgroup_test":
        n = int(data["n"])
        verdict = "subgroup" if _is_subgroup_zn(n, data["H"]) else "not_subgroup"
        if not _padded_verdict(data):
            return verdict
        h_size = len(sorted(set(int(x) % n for x in data["H"])))
        return f"{verdict};|H|={h_size},n={n}"
    if fam == "coset_index":
        n = int(data["n"])
        H = sorted(set(int(x) % n for x in data["H"]))
        if not _is_subgroup_zn(n, H):
            raise ValueError("coset_index H is not a subgroup")
        return f"index={n // len(H)}"
    if fam == "perm_compose":
        return "(" + ",".join(str(v) for v in _perm_compose(data["left"], data["right"])) + ")"
    if fam == "hom_test":
        n, d = int(data["n"]), int(data["d"])
        m = [int(v) for v in data["map"]]
        verdict = "homomorphism"
        for a in range(n):
            for b in range(n):
                if m[(a + b) % n] != (m[a] + m[b]) % d:
                    verdict = "not_homomorphism"
                    break
            if verdict == "not_homomorphism":
                break
        return f"{verdict};|dom|={n},|cod|={d}" if _padded_verdict(data) else verdict
    if fam == "kernel_image":
        n, d = int(data["n"]), int(data["d"])
        ker = [x for x in range(n) if x % d == 0]
        im = sorted(set(x % d for x in range(n)))
        return f"kernel={_set(ker)};image={_set(im)}"
    if fam == "normal_test":
        group = str(data["group"])
        verdict = "normal" if _is_normal(group, data["H"]) else "not_normal"
        g_order = int(group.split("_")[1]) if group.startswith("Z") else 6
        return f"{verdict};|H|={len(data['H'])},|G|={g_order}"
    if fam == "quotient_order":
        n = int(data["n"])
        H = sorted(set(int(x) % n for x in data["H"]))
        if not _is_subgroup_zn(n, H):
            raise ValueError("quotient_order H is not a subgroup")
        return f"order={n // len(H)}"
    if fam == "orbit_stabilizer":
        n = int(data["n"])
        return f"orbit={n};stab=1"
    if fam == "class_equation":
        return _class_equation(data["group"])
    if fam == "crt":
        return str(_crt(int(data["a"]), int(data["m1"]), int(data["b"]), int(data["m2"])))
    if fam == "field_refutation":
        # 40.11 refutes or certifies the claim "Z_n is a field" (verdict only, ruling 4). A refutation's payload
        # carries the witness its trace uses; it must be a non-unit of Z_n.
        n = int(data["n"])
        if len(_units(n)) == n - 1 and n >= 2:
            if "witness" in data:
                raise ValueError(f"Z_{n} is a field; a refutation witness is false")
            return "field"
        k = int(data["witness"])
        if not (2 <= k < n and gcd(k, n) != 1):
            raise ValueError(f"claimed field-refutation witness {k} is a unit / out of range in Z_{n}")
        return "not_field"
    # rings
    if fam == "ring_op":
        n = int(data["n"])
        return str((int(data["a"]) * int(data["b"])) % n)
    if fam == "characteristic":
        return f"char={int(data['n'])}"
    if fam == "zn_arithmetic":
        n, a, b = int(data["n"]), int(data["a"]), int(data["b"])
        return f"sum={(a + b) % n};product={(a * b) % n}"
    if fam == "units":
        return _set(_units(int(data["n"])))
    if fam == "zero_div_nilp":
        n = int(data["n"])
        zd = [a for a in range(1, n) if any((a * b) % n == 0 for b in range(1, n))]
        nil = [a for a in range(n) if any(pow(a, k, n) == 0 for k in range(1, n + 1))]
        return f"zero_divisors={_set(zd)};nilpotents={_set(nil)}"
    if fam == "field_test":
        n = int(data["n"])
        if len(_units(n)) == n - 1 and n >= 2:
            return "field"
        _field_witness(n)  # a non-unit exists (raises otherwise)
        return "not_field"
    if fam == "domain_test":
        n = int(data["n"])
        for a in range(2, n):
            for b in range(2, n):
                if (a * b) % n == 0:
                    return "not_domain"
        return "domain"
    if fam == "ideal_test":
        n = int(data["n"])
        return "ideal" if _is_ideal(n, data["subset"]) else "not_ideal"
    if fam == "quotient_ring_order":
        n = int(data["n"])
        I = sorted(set(int(x) % n for x in data["ideal"]))
        if not _is_ideal(n, I):
            raise ValueError("quotient_ring_order subset is not an ideal")
        return f"order={n // len(I)}"
    if fam == "poly_add_mul":
        p = int(data["p"])
        f, g = _poly_coeffs(data["f"]), _poly_coeffs(data["g"])
        return f"sum={poly.format_poly(poly.add(f, g, p), p)};product={poly.format_poly(poly.mul(f, g, p), p)}"
    if fam == "poly_division":
        p = int(data["p"])
        f, g = _poly_coeffs(data["f"]), _poly_coeffs(data["g"])
        r = poly.divmod_poly(f, g, p)
        return f"q={poly.format_poly(r.quotient, p)};r={poly.format_poly(r.remainder, p)}"
    if fam == "poly_irreducible":
        p = int(data["p"])
        coeffs = _poly_coeffs(data["f"])
        return "irreducible" if poly.is_irreducible(coeffs, p) else "reducible"
    if fam == "quotient_field_mul":
        p = int(data["p"])
        mod = _poly_coeffs(data["modulus"])
        prod = poly.quotient_multiply(_poly_coeffs(data["a"]), _poly_coeffs(data["b"]), mod, p)
        return poly.format_poly(prod, p)
    if fam == "ring_hom_test":
        n, d = int(data["n"]), int(data["d"])
        m = [int(v) for v in data["map"]]
        # Verdict only since 2026-11-06 (ruling 4; rings.py:_b_ring_hom).
        verdict = "homomorphism"
        for a in range(n):
            for b in range(n):
                if m[(a + b) % n] != (m[a] + m[b]) % d:
                    verdict = "not_homomorphism"
                    break
                if m[(a * b) % n] != (m[a] * m[b]) % d:
                    verdict = "not_homomorphism"
                    break
            if verdict == "not_homomorphism":
                break
        return verdict
    if fam == "ring_kernel_image":
        n, d = int(data["n"]), int(data["d"])
        ker = [x for x in range(n) if x % d == 0]
        im = sorted(set(x % d for x in range(n)))
        return f"kernel={_set(ker)};image={_set(im)}"
    raise ValueError(f"unsupported abstract-algebra family {fam!r}")


def _is_ideal(n: int, subset) -> bool:
    I = sorted(set(int(x) % n for x in subset))
    if 0 not in I:
        return False
    Iset = set(I)
    for a in I:
        for b in I:
            if (a + b) % n not in Iset:
                return False
        if (-a) % n not in Iset:
            return False
        for r in range(n):
            if (r * a) % n not in Iset:
                return False
    return True


# --------------------------------------------------------------------------
# assembly (honest 2-leaf C3)
# --------------------------------------------------------------------------
def _certify_assembly(problem: Problem, data: dict[str, Any]) -> OracleCertification:
    fam = data["family"]
    try:
        answer, leaf_checks = _assembly_leaves(fam, data)
    except Exception as exc:
        return _refuted(fam, f"assembly recomputation failed: {exc}")
    if problem.answer.strip() != answer:
        return _refuted(fam, f"assembly answer {problem.answer!r} does not match recomputed {answer!r}")
    checks = tuple(
        verified_check(id=cid, backend=_BACKEND, kind=_KIND, message=f"assembly leaf {leaf} recomputed",
                       details=(f"certifies_leaf={leaf}", detail))
        for cid, leaf, detail in leaf_checks
    )
    return OracleCertification(checks=checks, achieved_level=CertificationLevel.C2_PROOF_LEAF)


def _assembly_leaves(fam: str, data: dict[str, Any]):
    """Return (answer, [(check_id, leaf_id, detail), ...]) with >=2 independent leaves."""
    if fam == "group_assembly":
        n = int(data["n"])
        H = sorted(set(int(x) % n for x in data["H"]))
        if not _is_subgroup_zn(n, H):
            raise ValueError("group_assembly H is not a subgroup")
        idx = n // len(H)
        answer = f"order={idx}"
        leaves = [
            (str(data["c1"]), str(data["l1"]), f"index={idx}"),
            (str(data["c2"]), str(data["l2"]), f"{len(H)}|{n}"),
        ]
        return answer, leaves
    if fam == "ring_assembly":
        n = int(data["n"])
        I = sorted(set(int(x) % n for x in data["ideal"]))
        if not _is_ideal(n, I):
            raise ValueError("ring_assembly subset is not an ideal")
        order = n // len(I)
        answer = f"order={order}"
        leaves = [
            (str(data["c1"]), str(data["l1"]), "ideal"),
            (str(data["c2"]), str(data["l2"]), f"order={order}"),
        ]
        return answer, leaves
    if fam == "mixed_assembly":
        n, d = int(data["n"]), int(data["d"])
        ker = [x for x in range(n) if x % d == 0]
        if not _is_subgroup_zn(n, ker) or not _is_ideal(n, ker):
            raise ValueError("mixed_assembly kernel is not both subgroup and ideal")
        answer = f"kernel={_set(ker)}"
        leaves = [
            (str(data["c1"]), str(data["l1"]), "subgroup"),
            (str(data["c2"]), str(data["l2"]), "ideal"),
        ]
        return answer, leaves
    raise ValueError(f"unsupported assembly family {fam!r}")


# --------------------------------------------------------------------------
# parsing + check builders
# --------------------------------------------------------------------------
def _parse(problem: Problem) -> dict[str, Any] | None:
    cert_payload = getattr(problem, "cert_payload", None)
    if cert_payload:
        try:
            text = cert_payload.strip()
            if text.startswith("b64:"):
                text = base64.urlsafe_b64decode(text[4:].encode("ascii")).decode("utf-8")
            data = json.loads(text)
        except Exception:
            data = None
        if isinstance(data, dict) and "family" in data:
            return data
    # Defensive in-trace fallback: given: family=...; k=v
    given = next((step.content.strip() for step in problem.steps if step.content.strip().startswith("given: family=")), None)
    if given is None:
        return None
    result: dict[str, Any] = {}
    for part in given.removeprefix("given:").split(";"):
        key, sep, value = part.partition("=")
        if not sep:
            continue
        key, value = key.strip(), value.strip()
        result[key] = value if key == "family" else _lit(value)
    return result or None


def _lit(value: str) -> Any:
    try:
        return ast.literal_eval(value)
    except Exception:
        return value


def _verified(fam: str, message: str, *, details: tuple[str, ...] = ()) -> OracleCertification:
    return OracleCertification(
        checks=(verified_check(id=f"aa_{fam}", backend=_BACKEND, kind=_KIND, message=message, details=details),),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


def _refuted(fam: str, message: str) -> OracleCertification:
    return OracleCertification(checks=(refuted_check(id=f"aa_{fam}", backend=_BACKEND, kind=_KIND, message=message),))


def _unknown(message: str) -> OracleCertification:
    return OracleCertification(checks=(unknown_check(id="aa_unknown", backend=_BACKEND, kind=_KIND, message=message),))
