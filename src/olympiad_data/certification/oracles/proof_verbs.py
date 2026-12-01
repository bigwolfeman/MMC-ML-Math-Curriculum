"""Exact certification oracles for stages 34.13-34.21, the proof-verb layer.

Every family recomputes its answer INDEPENDENTLY from ``Problem.cert_payload``
(the drawn instance parameters), never from the generator's own answer
string, and never by re-deriving the answer from the rendered trace text.
A corrupted answer must REFUTE -- that is exercised in
``tests/certification/test_proof_verbs_oracles.py``.

Three families (.agents/notes/archived/ai-notes/07-26-2026/Proof-Verb-Layer-Design/{02,03,04}-*.md):

- ``fix:`` universal-quantifier introduction (34.13/34.14/34.15). What the
  oracle CAN and CANNOT verify for a universal claim (doc 04 §8):
  ``forall_residue_image`` reduces an infinite claim to a complete residue
  system and checks all ``m`` cases exhaustively -- a complete proof, not a
  sample. ``forall_forward_difference`` is an exact polynomial identity over
  Z, decided by coefficient comparison, no sampling. ``forall_order_of_power``
  verifies the arithmetic (gcd/division/minimality) and one concrete
  instantiation in Z_k as an independent second computation; it CANNOT verify
  the group-axiom application in a fully arbitrary group -- recorded as a real
  limit, not hidden.
- ``induct_on:`` induction verbs (34.16/34.17/34.18). Each recomputes the
  final numeric/expression answer independently of the trace's own
  arithmetic. 34.17 additionally verifies the split-recurrence identity
  T(j)+T(m-j)+2a*j*(m-j) == a*m^2 as an exact SYMBOLIC 2-variable polynomial
  identity (sympy), independent of any concrete (j,m) -- a genuine strong-
  induction obligation that ``certification/oracles/descent.py`` does not
  check (it only certifies the weak-form step identity).
- ``assume:``/``contra:`` proof by contradiction (34.19/34.20/34.21). Each
  recomputes the certificate by a DIFFERENT route than the trace shows
  (independent QR-table recomputation, independent trial-division valuation,
  independent sort+bound recomputation) and refutes if it disagrees.
"""

from __future__ import annotations

import base64
import json
from math import gcd
from typing import Any

import sympy

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import (
    OracleCertification,
    refuted_check,
    unknown_check,
    verified_check,
)
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport

_BACKEND = "python-proof-verbs-oracle"
_STAGES = frozenset({
    "34.13", "34.14", "34.15", "34.16", "34.17", "34.18", "34.19", "34.20", "34.21",
})


def certify(problem: Problem, trace_report: StrategyTraceValidationReport) -> OracleCertification:
    if not trace_report.valid or str(problem.stage) not in _STAGES:
        return OracleCertification()
    data = _decode(getattr(problem, "cert_payload", None))
    if data is None or "family" not in data:
        return _unknown("proof_verbs_oracle", "proof-verb payload was not parseable")
    family = data["family"]
    handler = _HANDLERS.get(family)
    if handler is None:
        return _unknown("proof_verbs_oracle", f"unknown proof-verb family {family!r}")
    try:
        return handler(problem, data)
    except Exception as exc:  # recomputation itself must never silently pass
        return _refuted(family, f"proof-verb recomputation raised: {exc}")


def _decode(payload: Any) -> dict | None:
    if not payload or not isinstance(payload, str) or not payload.startswith("b64:"):
        return None
    try:
        raw = base64.urlsafe_b64decode(payload[4:].encode("ascii")).decode("utf-8")
        data = json.loads(raw)
    except Exception:
        return None
    return data if isinstance(data, dict) else None


def _set_str(values) -> str:
    return "{" + ",".join(str(v) for v in values) + "}"


# ---------------------------------------------------------------------------
# fix: family
# ---------------------------------------------------------------------------

def _certify_residue_image(problem: Problem, data: dict) -> OracleCertification:
    a, b, c, m = data["a"], data["b"], data["c"], data["m"]
    image = sorted({(a * r * r + b * r + c) % m for r in range(m)})
    expected = _set_str(image)
    if problem.answer != expected:
        return _refuted("forall_residue_image",
                         f"answer {problem.answer!r} != recomputed image {expected!r}")
    return _verified(
        "forall_residue_image",
        "residue image recomputed by exhaustive complete residue system mod m "
        "-- a complete proof of the universal claim (every integer reduces to "
        "one of these m residues), not a sample",
        details=(f"m={m}", f"image={expected}"),
    )


def _render_terms(pairs) -> str:
    """Same additive-term convention as the generator's `_terms()` (ASCII
    minus): SKIP any (coef, unit) pair whose coefficient is 0 entirely, so a
    zero coefficient never leaves a bare/malformed unit behind."""
    parts: list[str] = []
    for coef, unit in pairs:
        if coef == 0:
            continue
        mag = f"{abs(coef)}"
        term = f"{mag}{unit}" if unit else mag
        if not parts:
            parts.append(f"-{term}" if coef < 0 else term)
        else:
            parts.append(f"+{term}" if coef > 0 else f"-{term}")
    return "".join(parts) if parts else "0"


def _certify_forward_difference(problem: Problem, data: dict) -> OracleCertification:
    p3, p2, p1, p0 = data["p3"], data["p2"], data["p1"], data["p0"]
    n = sympy.symbols("n")
    P = p3 * n**3 + p2 * n**2 + p1 * n + p0
    Q = sympy.expand(P.subs(n, n + 1) - P)
    Q_poly = sympy.Poly(Q, n)
    q2, q1, q0 = (int(Q_poly.coeff_monomial(n**2)),
                  int(Q_poly.coeff_monomial(n)),
                  int(Q_poly.coeff_monomial(1)))
    expected_ascii = _render_terms(((q2, "n²"), (q1, "n"), (q0, "")))
    if problem.answer != expected_ascii:
        return _refuted(
            "forall_forward_difference",
            f"answer {problem.answer!r} != recomputed difference {expected_ascii!r} "
            f"(exact polynomial coefficient comparison, no sampling)",
        )
    return _verified(
        "forall_forward_difference",
        "forward difference recomputed by exact polynomial expansion (sympy), "
        "coefficient-wise -- decided, not sampled",
        details=(f"Q(n)={expected_ascii}",),
    )


def _certify_order_of_power(problem: Problem, data: dict) -> OracleCertification:
    k, d = data["k"], data["d"]
    g = gcd(k, d)
    order = k // g
    expected = f"ord={order};gcd={g}"
    if problem.answer != expected:
        return _refuted("forall_order_of_power",
                         f"answer {problem.answer!r} != recomputed {expected!r}")
    # Independent second computation: instantiate concretely in Z_k (an
    # arbitrary element of order k EXISTS there -- the cyclic group Z_k under
    # addition, generator 1) and recompute the additive order of d*1 mod k by
    # direct enumeration, a route sharing no code with gcd/floor-division.
    residue = d % k
    t = 1
    while (residue * t) % k != 0:
        t += 1
        if t > k:
            return _refuted("forall_order_of_power",
                             "independent Z_k instantiation did not terminate")
    if t != order:
        return _refuted(
            "forall_order_of_power",
            f"gcd-route order {order} disagrees with independent Z_k "
            f"enumeration order {t}",
        )
    return _verified(
        "forall_order_of_power",
        "order-of-a-power arithmetic (gcd, division, minimality) recomputed "
        "AND independently cross-checked by direct enumeration in the "
        "concrete group Z_k; the oracle cannot verify the group-axiom "
        "application in a fully arbitrary group -- that is a proof-checking "
        "obligation outside its reach (doc 04 §8)",
        details=(f"k={k}", f"d={d}", f"gcd={g}", f"order={order}"),
    )


# ---------------------------------------------------------------------------
# induct_on: family
# ---------------------------------------------------------------------------

def _certify_induction_weak(problem: Problem, data: dict) -> OracleCertification:
    a, d, n = data["a"], data["d"], data["n"]
    expected = a * n + d * n * (n - 1) // 2
    if problem.answer != str(expected):
        return _refuted("induction_weak_closed_form",
                         f"answer {problem.answer!r} != recomputed S(N)={expected}")
    # Independent check of the step identity as an exact polynomial identity
    # in k (sympy), sharing no code with the trace's own arithmetic lines.
    k = sympy.symbols("k")
    C = a * k + d * k * (k - 1) / 2
    step_ok = sympy.simplify(C.subs(k, k + 1) - C - (a + d * k)) == 0
    base_ok = (a * 1 + d * 1 * 0 // 2) == a
    if not (step_ok and base_ok):
        return _refuted("induction_weak_closed_form",
                         "weak-induction base/step identity failed independent "
                         "polynomial recomputation")
    return _verified(
        "induction_weak_closed_form",
        "S(N) recomputed independently from the closed form, and the weak "
        "base case + step identity independently verified as an exact "
        "polynomial identity in k",
        details=(f"S({n})={expected}",),
    )


def _certify_induction_strong(problem: Problem, data: dict) -> OracleCertification:
    a, n = data["a"], data["n"]
    expected = a * n * n
    if problem.answer != str(expected):
        return _refuted("induction_strong_split_recurrence",
                         f"answer {problem.answer!r} != recomputed T(N)={expected}")
    # The genuine strong-induction obligation `descent.py` does NOT check
    # (doc 03 §2.6): verify the split-recurrence identity holds for ALL
    # (j, m), not a sampled instance -- an exact SYMBOLIC 2-variable
    # polynomial identity, independent of any concrete (j, m) pair.
    j, m, a_sym = sympy.symbols("j m a")
    lhs = a_sym * j**2 + a_sym * (m - j)**2 + 2 * a_sym * j * (m - j)
    rhs = a_sym * m**2
    if sympy.expand(lhs - rhs) != 0:
        return _refuted(
            "induction_strong_split_recurrence",
            "split-recurrence identity T(j)+T(m-j)+2a*j*(m-j)==a*m^2 failed "
            "as a symbolic 2-variable polynomial identity",
        )
    base_ok = (a * 1 * 1) == a
    if not base_ok:
        return _refuted("induction_strong_split_recurrence", "base case failed")
    return _verified(
        "induction_strong_split_recurrence",
        "T(N) recomputed independently, AND the split-recurrence identity "
        "verified as an exact symbolic 2-variable polynomial identity for "
        "ALL (j,m) -- not sampled, and not the weak-step identity "
        "descent.py's oracle checks",
        details=(f"T({n})={expected}",),
    )


def _certify_induction_structural(problem: Problem, data: dict) -> OracleCertification:
    b, c, tree = data["b"], data["c"], data["tree"]

    def leaves(t):
        if t == "leaf":
            return 1
        _, l, r = t
        return leaves(l) + leaves(r)

    def h_direct(t):
        """Direct structural recursion h(leaf)=b, h(node(l,r))=h(l)+h(r)+c --
        computed WITHOUT the closed form, so it is a genuine second route."""
        if t == "leaf":
            return b
        _, l, r = t
        return h_direct(l) + h_direct(r) + c

    l_t0 = leaves(tree)
    h_closed = (b + c) * l_t0 - c
    h_recursive = h_direct(tree)
    if h_closed != h_recursive:
        return _refuted(
            "induction_structural_tree",
            f"closed form (b+c)*L-c={h_closed} disagrees with direct "
            f"structural recursion h(t0)={h_recursive}",
        )
    if problem.answer != str(h_closed):
        return _refuted("induction_structural_tree",
                         f"answer {problem.answer!r} != recomputed h(t0)={h_closed}")
    return _verified(
        "induction_structural_tree",
        "h(t0) recomputed by DIRECT structural recursion (not the closed "
        "form) and cross-checked against the closed form (b+c)*L-c -- two "
        "independent routes agree",
        details=(f"L(t0)={l_t0}", f"h(t0)={h_closed}"),
    )


# ---------------------------------------------------------------------------
# assume:/contra: family
# ---------------------------------------------------------------------------

def _certify_qr_table(problem: Problem, data: dict) -> OracleCertification:
    m, t = data["m"], data["t"]
    residues = sorted({(x * x) % m for x in range(m)})
    expected = _set_str(residues)
    if problem.answer != expected:
        return _refuted("contradiction_qr_table",
                         f"answer {problem.answer!r} != recomputed residue table {expected!r}")
    if t in residues:
        return _refuted("contradiction_qr_table",
                         f"target t={t} IS a quadratic residue mod {m} -- the "
                         f"refutation claim itself is false")
    return _verified(
        "contradiction_qr_table",
        "residue table recomputed by exhaustive enumeration over Z_m (a "
        "complete proof: every integer's square reduces to one of these "
        "residues), and the target confirmed to be a genuine non-residue",
        details=(f"m={m}", f"t={t}", f"residues={expected}"),
    )


def _certify_valuation_parity(problem: Problem, data: dict) -> OracleCertification:
    p, n_val = data["p"], data["n"]
    # Independent trial-division valuation (does not reuse the generator's
    # stored v/m -- recomputed purely from N and p).
    v = 0
    cur = n_val
    while cur % p == 0:
        cur //= p
        v += 1
    if problem.answer != str(v):
        return _refuted("contradiction_valuation_parity",
                         f"answer {problem.answer!r} != recomputed v_{p}(N)={v}")
    if v % 2 == 0:
        return _refuted(
            "contradiction_valuation_parity",
            f"v_{p}(N)={v} is EVEN -- N is not refuted as a perfect square by "
            f"this argument (the claim requires an odd valuation)",
        )
    return _verified(
        "contradiction_valuation_parity",
        f"v_{p}(N) recomputed by independent trial division and confirmed "
        f"odd, which contradicts the even-valuation requirement for a "
        f"perfect square",
        details=(f"p={p}", f"N={n_val}", f"v={v}"),
    )


def _certify_erdos_gallai(problem: Problem, data: dict) -> OracleCertification:
    seq = data["seq"]
    if len(seq) != 5:
        return _refuted("contradiction_erdos_gallai", f"expected 5 degrees, got {len(seq)}")
    sorted_desc = sorted(seq, reverse=True)
    d1, d2, *tail = sorted_desc
    l_val = d1 + d2
    r_val = 2 * 1 + sum(min(x, 2) for x in tail)
    g = l_val - r_val
    if problem.answer != str(g):
        return _refuted("contradiction_erdos_gallai",
                         f"answer {problem.answer!r} != recomputed deficit {g}")
    if g <= 0:
        return _refuted("contradiction_erdos_gallai",
                         f"deficit {g} <= 0 -- the sequence does NOT violate "
                         f"Erdos-Gallai at k=2, so it is not refuted")
    return _verified(
        "contradiction_erdos_gallai",
        "Erdos-Gallai bound at k=2 recomputed independently by sorting and "
        "summing, and the deficit confirmed strictly positive (a genuine "
        "violation, not an equality)",
        details=(f"L={l_val}", f"R={r_val}", f"deficit={g}"),
    )


_HANDLERS = {
    "forall_residue_image": _certify_residue_image,
    "forall_forward_difference": _certify_forward_difference,
    "forall_order_of_power": _certify_order_of_power,
    "induction_weak_closed_form": _certify_induction_weak,
    "induction_strong_split_recurrence": _certify_induction_strong,
    "induction_structural_tree": _certify_induction_structural,
    "contradiction_qr_table": _certify_qr_table,
    "contradiction_valuation_parity": _certify_valuation_parity,
    "contradiction_erdos_gallai": _certify_erdos_gallai,
}


def _verified(id: str, message: str, *, details: tuple[str, ...] = ()) -> OracleCertification:
    return OracleCertification(
        checks=(verified_check(id=id, backend=_BACKEND, kind="proof_verbs_oracle",
                                message=message, details=details),),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


def _refuted(id: str, message: str) -> OracleCertification:
    return OracleCertification(
        checks=(refuted_check(id=id, backend=_BACKEND, kind="proof_verbs_oracle", message=message),),
    )


def _unknown(id: str, message: str) -> OracleCertification:
    return OracleCertification(
        checks=(unknown_check(id=id, backend=_BACKEND, kind="proof_verbs_oracle", message=message),),
    )
