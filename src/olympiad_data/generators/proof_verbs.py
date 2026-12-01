"""Stage 34.13-34.21: the proof-verb layer (`fix:`/`assume:`/`contra:`/`induct_on:`).

New stages, 2026-07-26. Implements the three validated designs in
.agents/notes/archived/ai-notes/07-26-2026/Proof-Verb-Layer-Design/{02,03,04}-*.md as NEW curriculum
stages at 34.13-34.21 (band 26's induction stages and 18.6/23.7/25.x's
contradiction stages are behind the 32.5 rollback frontier and FROZEN; this
module does not touch them).

Nine stages, three families:

- 34.13/34.14/34.15 -- `fix:` universal-quantifier introduction (doc 04).
  34.13 residue image (case-split discharge), 34.14 forward difference (no
  case split), 34.15 order of a power in an arbitrary group (moved off
  doc 04's proposed "38.14" -- that slot is taken by
  ``abstract_group_38_14``, owned by another agent).
- 34.16/34.17/34.18 -- `induct_on:`/`base_case:`/`ind_hyp:`/`ind_step:`
  induction verbs (doc 03), rebuilt around the redesigned instance families
  from doc 03 §3 (answer = a computed value, never the closed form itself).
- 34.19/34.20/34.21 -- `assume:`/`contra:` proof by contradiction (doc 02
  Revision 2). 34.19 = Stage A (QR refutation, unchanged from the design),
  34.20 = Stage B' (p-adic valuation parity, replaces the answer-shallow
  concrete-descent design), 34.21 = Stage C' (Erdos-Gallai deficit, replaces
  the answer-shallow handshake design).

Every trace is built through the real :class:`Trace` with
``strict_grounding=True``. Every family's certification oracle recomputes the
answer independently from ``Problem.cert_payload`` (never from the
generator's own answer string) -- see
``certification/oracles/proof_verbs.py``.
"""

from __future__ import annotations

import base64
import json
import random
from dataclasses import dataclass
from math import gcd
from typing import Callable, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace
from olympiad_data.generators.trace_notation import MINUS as _MINUS
import olympiad_data.generators.trace_ops_assembly  # noqa: F401 (prove_leaf:)

__all__: list[str] = []


def _u(v: int) -> str:
    """Integer with a UTF-8 minus and thousands separators (never ASCII '-')."""
    return f"{_MINUS}{abs(v):,}" if v < 0 else f"{v:,}"


def _pt(v: int) -> str:
    """Trailing additive term: '+3' / '−3' / '' (empty when 0)."""
    if v == 0:
        return ""
    return f"+{v:,}" if v > 0 else f"{_MINUS}{abs(v):,}"


def _payload(data: dict) -> str:
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")


def _pick(templates: tuple[str, ...], rng: random.Random, **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


def _set_str(values) -> str:
    return "{" + ",".join(str(v) for v in values) + "}"


# ==========================================================================
# 34.13  fix: residue image over Z  (case-split discharge)
# ==========================================================================

_Q_34_13 = (
    "Fix an arbitrary integer $n$ and split on its residue mod ${m}$. For "
    "$P(n)={poly}$, report the set of values $P(n)$ takes mod ${m}$, valid "
    "for every integer $n$.",
    "Let $n$ range over every integer and reduce mod ${m}$. Given "
    "$P(n)={poly}$, determine every value $P(n)\\bmod {m}$ can take.",
    "For an arbitrary fixed integer $n$, case-split on its residue mod "
    "${m}$. With $P(n)={poly}$, find the complete image of $P(n)\\bmod {m}$ "
    "over all integers $n$.",
    "Take $n$ to be an arbitrary integer and consider it mod ${m}$. For "
    "$P(n)={poly}$, report every possible value of $P(n)\\bmod {m}$, true "
    "for all integers $n$.",
)


def _poly2(a: int, b: int, c: int) -> str:
    return f"{a}*n^2+{b}*n{_pt(c).replace(_MINUS, '-')}" if c else f"{a}*n^2+{b}*n"


def _b_34_13(rng: random.Random):
    for _ in range(200):
        m = rng.randint(4, 6)
        a = rng.randint(1, 4)
        b = rng.randint(1, 6)
        c = rng.randint(0, 9)
        reduced = [(a * r * r + b * r + c) % m for r in range(m)]
        image = sorted(set(reduced))
        if len(image) < 2:
            continue
        poly = _poly2(a, b, c)
        q = _pick(_Q_34_13, rng, m=m, poly=poly)
        if _set_str(image).replace(",", "") in q.replace(" ", ""):
            continue
        return q, m, a, b, c, reduced, image
    raise RuntimeError("34.13: could not draw a non-degenerate instance")


@GeneratorRegistry.register("forall_residue_image_34_13")
class ForallResidueImageGenerator(ProblemGenerator):
    @property
    def stage(self) -> str:
        return "34.13"

    @property
    def domain(self) -> Domain:
        return Domain.COMPETITION

    @property
    def problem_types(self) -> list[str]:
        return ["forall_residue_image"]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng")
        if rng is None:
            seed = kwargs.get("seed")
            rng = random.Random(seed) if seed is not None else random
        q, m, a, b, c, reduced, image = _b_34_13(rng)
        given_poly = f"{a}n²+{b}n{_pt(c)}" if c else f"{a}n²+{b}n"
        t = Trace(q, extra_literals=(a, b, c, m, *range(m)), max_lines=18,
                   strict_grounding=True)
        t.given(f"P(n)={given_poly}; n∈ℤ; m={m}")
        t.goal(f"∀n∈ℤ: P(n)\\bmod {m}∈?")
        t.route(f"forall_intro(residue_split {m})")
        t.atom("fix", "n∈ℤ")
        t.atom("use", f"mod_hom: n≡n′ (\\bmod {m}) → P(n)≡P(n′) (\\bmod {m})")
        for r in range(m):
            raw = a * r * r + b * r + c
            t.atom(
                "case",
                f"n≡{r}: P≡{a}·{r}²+{b}·{r}{_pt(c)}={raw}≡{reduced[r]}"
                if c else f"n≡{r}: P≡{a}·{r}²+{b}·{r}={raw}≡{reduced[r]}",
            )
        t.gate(f"img={_set_str(reduced)}→{_set_str(image)}")
        t.check(f"cases=0..{m-1} complete ✓")
        t.qed(f"fix(n) → ∀n∈ℤ: P(n)\\bmod {m}∈{_set_str(image)}")
        answer = _set_str(image)
        t.answer(answer)
        steps = t.build()
        payload = _payload({"family": "forall_residue_image", "a": a, "b": b,
                             "c": c, "m": m, "answer": answer, "stage": "34.13"})
        return Problem(
            question_template=q, steps=steps, answer=answer, stage="34.13",
            domain=Domain.COMPETITION, problem_type="forall_residue_image",
            difficulty=difficulty, symbolic_answer=answer, cert_payload=payload,
        )


# ==========================================================================
# 34.14  fix: forward difference over Z  (no case split)
# ==========================================================================

_Q_34_14 = (
    "Fix an arbitrary integer $n$ and expand. For $P(n)={poly}$, give the "
    "forward difference $P(n+1)-P(n)$ as an expanded polynomial in $n$.",
    "Let $n$ be an arbitrary fixed integer. Given $P(n)={poly}$, expand "
    "$P(n+1)-P(n)$ into a polynomial in $n$.",
    "Take $n$ to be arbitrary and expand $P(n+1)-P(n)$ for $P(n)={poly}$, "
    "reporting the result as a polynomial in $n$.",
    "For an arbitrary fixed integer $n$, compute and expand the forward "
    "difference of $P(n)={poly}$.",
)


def _terms(pairs: tuple, *, ascii_ops: bool = False) -> str:
    """Render an additive expression from (coef, unit) pairs, SKIPPING any pair
    whose coefficient is 0 -- entirely (coefficient AND unit), not just the
    numeral. `_pt()` alone is unsafe for terms carrying a variable: `_pt(0)`
    returns '' and leaves a bare unit behind (e.g. a stray 'n²' with an
    implied-1 coefficient it does not have) -- exactly the 34.14 bug this
    replaces (12/150 draws refuted because a zero coefficient produced a
    malformed polynomial rather than an omitted term).

    ``unit`` is one of '', 'n', 'n²'/'n^2', 'n³'/'n^3' (ascii_ops selects
    which). If every coefficient is 0 the whole expression is '0'.
    """
    minus = "-" if ascii_ops else _MINUS
    parts: list[str] = []
    for coef, unit in pairs:
        if coef == 0:
            continue
        mag = f"{abs(coef):,}"
        term = f"{mag}{unit}" if unit else mag
        if not parts:
            parts.append(f"{minus}{term}" if coef < 0 else term)
        else:
            parts.append(f"+{term}" if coef > 0 else f"{minus}{term}")
    return "".join(parts) if parts else "0"


def _poly3(p3: int, p2: int, p1: int, p0: int) -> str:
    return _terms(((p3, "*n^3"), (p2, "*n^2"), (p1, "*n"), (p0, "")), ascii_ops=True)


def _b_34_14(rng: random.Random):
    p3 = rng.randint(1, 3)
    p2 = rng.randint(-9, 9)
    p1 = rng.randint(-9, 9)
    p0 = rng.randint(-9, 9)
    return p3, p2, p1, p0


@GeneratorRegistry.register("forall_forward_difference_34_14")
class ForallForwardDifferenceGenerator(ProblemGenerator):
    @property
    def stage(self) -> str:
        return "34.14"

    @property
    def domain(self) -> Domain:
        return Domain.COMPETITION

    @property
    def problem_types(self) -> list[str]:
        return ["forall_forward_difference"]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng")
        if rng is None:
            seed = kwargs.get("seed")
            rng = random.Random(seed) if seed is not None else random
        p3, p2, p1, p0 = _b_34_14(rng)
        poly = _poly3(p3, p2, p1, p0)
        q = _pick(_Q_34_14, rng, poly=poly)

        # P(n+1) via the two binomial identities (n+1)^3 / (n+1)^2.
        # P(n+1) = p3(n+1)^3 + p2(n+1)^2 + p1(n+1) + p0
        #        = p3(n^3+3n^2+3n+1) + p2(n^2+2n+1) + p1 n + p1 + p0
        c3 = p3
        c2 = 3 * p3 + p2
        c1 = 3 * p3 + 2 * p2 + p1
        c0 = p3 + p2 + p1 + p0
        # Q(n) = P(n+1) - P(n)
        q2 = c2 - p2          # coefficient of n^2 in Q
        q1 = c1 - p1          # coefficient of n in Q
        q0 = c0 - p0          # constant of Q
        assert q2 == 3 * p3
        assert q1 == 3 * p3 + 2 * p2
        assert q0 == p3 + p2 + p1

        given_str = _terms(((p3, "n³"), (p2, "n²"), (p1, "n"), (p0, "")))
        t = Trace(q, extra_literals=(p3, p2, p1, p0, c2, c1, c0, q2, q1, q0),
                   max_lines=16, strict_grounding=True)
        t.given(f"P(n)={given_str}; n∈ℤ")
        t.goal("∀n∈ℤ: P(n+1)−P(n)=?")
        t.route("forall_intro(expand)")
        t.atom("fix", "n∈ℤ")
        sub_str = _terms((
            (p3, "(n+1)³"), (p2, "(n+1)²"), (p1, "(n+1)"), (p0, ""),
        ))
        t.atom("sub", f"P(n+1)={sub_str}")
        t.rw("(n+1)³=n³+3n²+3n+1")
        t.rw("(n+1)²=n²+2n+1")
        # Expansion BEFORE collecting like terms -- every additive piece from
        # the two binomial identities shown separately (p3's four pieces, p2's
        # three, p1's two, p0's one), so collecting them is a real step, not a
        # restatement.
        expanded_str = _terms((
            (p3, "n³"), (3 * p3, "n²"), (3 * p3, "n"), (p3, ""),
            (p2, "n²"), (2 * p2, "n"), (p2, ""),
            (p1, "n"), (p1, ""),
            (p0, ""),
        ))
        t.eval(f"P(n+1)={expanded_str}")
        result_str = _terms(((c3, "n³"), (c2, "n²"), (c1, "n"), (c0, "")))
        t.eval(f"P(n+1)={result_str}")
        diff_str = _terms(((q2, "n²"), (q1, "n"), (q0, "")))
        t.eval(f"P(n+1)−P(n)=({result_str})−({given_str})={diff_str}")
        t.qed(f"fix(n) → ∀n∈ℤ: P(n+1)−P(n)={diff_str}")
        answer = diff_str.replace(_MINUS, "-")
        t.answer(answer)
        steps = t.build()
        payload = _payload({"family": "forall_forward_difference",
                             "p3": p3, "p2": p2, "p1": p1, "p0": p0,
                             "answer": answer, "stage": "34.14"})
        return Problem(
            question_template=q, steps=steps, answer=answer, stage="34.14",
            domain=Domain.COMPETITION, problem_type="forall_forward_difference",
            difficulty=difficulty, symbolic_answer=answer, cert_payload=payload,
        )


# ==========================================================================
# 34.15  fix: order of a power in an ARBITRARY group
# ==========================================================================

_Q_34_15 = (
    "Fix an arbitrary group $G$ and an arbitrary $g\\in G$ with "
    "$\\operatorname{{ord}}(g)={k}$. By reducing the divisibility condition, "
    "report $\\operatorname{{ord}}(g^{{{d}}})$ and the $\\gcd$ used.",
    "Let $G$ be an arbitrary group and $g\\in G$ arbitrary with "
    "$\\operatorname{{ord}}(g)={k}$. Reduce the order-of-a-power condition "
    "to find $\\operatorname{{ord}}(g^{{{d}}})$ and the $\\gcd$.",
    "Take an arbitrary group $G$ and an arbitrary element $g\\in G$ of order "
    "${k}$. Determine $\\operatorname{{ord}}(g^{{{d}}})$ and the $\\gcd$ that "
    "reduces it.",
)


def _b_34_15(rng: random.Random):
    for _ in range(200):
        k = rng.randint(6, 30)
        d = rng.randint(2, k - 1)
        g = gcd(k, d)
        if g > 1:
            return k, d, g
    raise RuntimeError("34.15: could not draw gcd(k,d) > 1")


@GeneratorRegistry.register("forall_order_of_power_34_15")
class ForallOrderOfPowerGenerator(ProblemGenerator):
    @property
    def stage(self) -> str:
        return "34.15"

    @property
    def domain(self) -> Domain:
        return Domain.COMPETITION

    @property
    def problem_types(self) -> list[str]:
        return ["forall_order_of_power"]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng")
        if rng is None:
            seed = kwargs.get("seed")
            rng = random.Random(seed) if seed is not None else random
        k, d, g = _b_34_15(rng)
        k2, d2 = k // g, d // g
        order = k2
        q = _pick(_Q_34_15, rng, k=k, d=d)
        t = Trace(q, extra_literals=(k, d, g, k2, d2, order, 1), max_lines=16,
                   strict_grounding=True)
        t.given(f"G∈Grp; g∈G; \\operatorname{{ord}}(g)={k}; d={d}")
        t.goal(f"∀g∈G: \\operatorname{{ord}}(g)={k} → \\operatorname{{ord}}(g^{d})=?")
        t.route("forall_intro(order_reduction)")
        t.atom("fix", f"g∈G; \\operatorname{{ord}}(g)={k}")
        t.rw(f"(g^{d})^t=g^{{{d}t}}; g^{{{d}t}}=e ↔ {k}∣{d}t")
        t.eval(f"\\gcd({d},{k})={g}")
        t.eval(f"{k}÷{g}={k2}, {d}÷{g}={d2}")
        t.rw(f"{k}∣{d}t ↔ {k2}∣{d2}t")
        t.gate(f"\\gcd({k2},{d2})=1 → {k2}∣t")
        t.eval(f"\\min\\{{t∈ℤ⁺: {k2}∣t\\}}={order}")
        t.qed(
            f"fix(g) → ∀g∈G: \\operatorname{{ord}}(g)={k} → "
            f"\\operatorname{{ord}}(g^{d})={order}"
        )
        answer = f"ord={order};gcd={g}"
        t.answer(answer)
        steps = t.build()
        payload = _payload({"family": "forall_order_of_power", "k": k, "d": d,
                             "answer": answer, "stage": "34.15"})
        return Problem(
            question_template=q, steps=steps, answer=answer, stage="34.15",
            domain=Domain.COMPETITION, problem_type="forall_order_of_power",
            difficulty=difficulty, symbolic_answer=answer, cert_payload=payload,
        )


# ==========================================================================
# 34.16  Weak induction -- closed-form certification, answer = S(N)
# ==========================================================================

_Q_34_16 = (
    "$S(1)={a}$, $S(k+1)=S(k)+({a}+{d}*k)$ for $k\\ge1$, and "
    "$C(n)={a}*n+{d}*n*(n-1)/2$. Certify $C=S$ by weak induction and report "
    "$S({N})$.",
    "Given $S(1)={a}$ and $S(k+1)=S(k)+({a}+{d}*k)$ for $k\\ge1$, with "
    "$C(n)={a}*n+{d}*n*(n-1)/2$, prove $C=S$ by weak induction, then "
    "evaluate $S({N})$.",
    "The sequence obeys $S(1)={a}$, $S(k+1)=S(k)+({a}+{d}*k)$ for "
    "$k\\ge1$. Certify $C(n)={a}*n+{d}*n*(n-1)/2$ equals $S(n)$ by weak "
    "induction and find $S({N})$.",
)


def _b_34_16(rng: random.Random):
    for _ in range(300):
        a = rng.randint(2, 9)
        d = rng.randint(1, 9)
        n = rng.randint(6, 14)
        if a == d:
            continue
        s_n = a * n + d * n * (n - 1) // 2
        q_test = f"S(1)={a}, S(k+1)=S(k)+({a}+{d}k) C(n)={a}n+{d}n(n-1)/2 S({n})"
        if str(s_n) in q_test.replace(str(n), ""):
            continue
        return a, d, n, s_n
    raise RuntimeError("34.16: could not draw a non-degenerate instance")


@GeneratorRegistry.register("induction_weak_closed_form_34_16")
class InductionWeakClosedFormGenerator(ProblemGenerator):
    @property
    def stage(self) -> str:
        return "34.16"

    @property
    def domain(self) -> Domain:
        return Domain.COMPETITION

    @property
    def problem_types(self) -> list[str]:
        return ["induction_weak_closed_form"]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng")
        if rng is None:
            seed = kwargs.get("seed")
            rng = random.Random(seed) if seed is not None else random
        a, d, n, s_n = _b_34_16(rng)
        q = _pick(_Q_34_16, rng, a=a, d=d, N=n)
        closed_form = f"{a}*n+{d}*n*(n-1)/2"
        t = Trace(q, extra_literals=(a, d, n, n - 1, s_n), max_lines=18,
                   strict_grounding=True)
        t.given(f"S(1)={a}; S(k+1)=S(k)+({a}+{d}·k); C(n)={a}·n+{d}·n(n−1)/2")
        t.goal(f"S({n})")
        t.route("weak_induction→eval")
        t.atom("induct_on", "var=n; base=1; step_var=k; hyp=weak")
        t.atom("base_case", f"C(1)={a}·1+{d}·1·0/2={a}=S(1) ✓")
        t.atom("ind_hyp", f"range=k; S(k)={a}·k+{d}·k(k−1)/2")
        t.rw(f"C(k+1)−C(k)={a}(k+1)−{a}·k+{d}[(k+1)k−k(k−1)]/2")
        t.eval(f"{a}(k+1)−{a}·k={a}")
        t.eval("(k+1)k−k(k−1)=2·k")
        t.eval(f"{a}+{d}·2·k/2={a}+{d}·k")
        t.atom("ind_step", f"C(k+1)=C(k)+({a}+{d}·k)=S(k+1) ✓")
        t.atom(
            "prove_leaf",
            f"L_ind induction_skeleton closed_form={a}*n+{d}*n*(n-1)/2; var=n; "
            f"base=1; base_value={a}; step_var=k; step_increment={a}+{d}*k",
        )
        t.check("induction leaf=L_ind ✓")
        t.eval(f"C({n})={a}·{n}+{d}·{n}·({n}−1)/2={a*n:,}+{d*n*(n-1)//2:,}={s_n:,}")
        t.answer(str(s_n))
        steps = t.build()
        payload = _payload({"family": "induction_weak_closed_form", "a": a,
                             "d": d, "n": n, "answer": str(s_n), "stage": "34.16"})
        return Problem(
            question_template=q, steps=steps, answer=str(s_n), stage="34.16",
            domain=Domain.COMPETITION, problem_type="induction_weak_closed_form",
            difficulty=difficulty, numeric_answer=float(s_n), symbolic_answer=str(s_n),
            cert_payload=payload,
        )


# ==========================================================================
# 34.17  Strong induction -- split recurrence, answer = T(N) = a*N^2
# ==========================================================================

_Q_34_17 = (
    "$T(1)={a}$, $T(m)=T(j)+T(m-j)+{twoa}*j*(m-j)$ for every $1\\le j<m$. "
    "Certify $C(n)={a}*n^2$ by strong induction over all $j\\le k$, report "
    "$T({N})$.",
    "Given $T(1)={a}$ and $T(m)=T(j)+T(m-j)+{twoa}*j*(m-j)$ for every "
    "$1\\le j<m$: certify $C(n)={a}*n^2$ by strong induction, evaluate "
    "$T({N})$.",
    "$T(m)=T(j)+T(m-j)+{twoa}*j*(m-j)$ for every $1\\le j<m$, $T(1)={a}$. "
    "Prove $C(n)={a}*n^2$ by strong induction over all $j\\le k$, find "
    "$T({N})$.",
)


def _b_34_17(rng: random.Random):
    # Both bounds are a token-budget floor, not a design choice: the fixed
    # 16-line trace skeleton alone sits within ~15 tokens of the 512 ceiling
    # (repeated `(k+1-j)` subexpressions dominate, not instance magnitude), so
    # every digit saved on (a,N) matters -- shrink the INSTANCE, never the
    # derivation.
    a = rng.randint(2, 6)
    n = rng.randint(6, 9)
    t_n = a * n * n
    return a, n, t_n


@GeneratorRegistry.register("induction_strong_split_recurrence_34_17")
class InductionStrongSplitRecurrenceGenerator(ProblemGenerator):
    @property
    def stage(self) -> str:
        return "34.17"

    @property
    def domain(self) -> Domain:
        return Domain.COMPETITION

    @property
    def problem_types(self) -> list[str]:
        return ["induction_strong_split_recurrence"]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng")
        if rng is None:
            seed = kwargs.get("seed")
            rng = random.Random(seed) if seed is not None else random
        a, n, t_n = _b_34_17(rng)
        q = _pick(_Q_34_17, rng, a=a, twoa=2 * a, N=n)
        t = Trace(q, extra_literals=(a, n, 2 * a, 1, t_n), max_lines=20,
                   strict_grounding=True)
        t.given(f"T(1)={a}; T(m)=T(j)+T(m−j)+{2*a}·j(m−j); C(n)={a}·n²")
        t.goal(f"T({n})")
        t.route("strong_induction→eval")
        t.atom("induct_on", "var=n; base=1; step_var=k; hyp=strong")
        t.atom("base_case", f"C(1)={a}·1²={a}=T(1) ✓")
        t.atom("ind_hyp", f"range=1..k; ∀j≤k, T(j)={a}·j²")
        t.rw("T(k+1)=T(j)+T(k+1−j)+{0}·j(k+1−j)".format(2 * a))
        t.rw(f"T(k+1)={a}[j²+(k+1−j)²+2·j(k+1−j)]  [IH]")
        t.use("square_of_sum", "(u+v)²=u²+2·u·v+v²")
        t.eval("j²+(k+1−j)²+2·j(k+1−j)=[j+(k+1−j)]²")
        t.eval("j+(k+1−j)=k+1")
        t.atom("ind_step", f"C(k+1)={a}(k+1)²=T(k+1) ✓")
        t.atom(
            "prove_leaf",
            f"L_ind induction_skeleton closed_form={a}*n^2; var=n; base=1; "
            f"base_value={a}; step_var=k; step_increment={a}*(2*k+1)",
        )
        t.check("induction leaf=L_ind ✓")
        t.eval(f"C({n})={a}·{n}²={a}·{n*n:,}={t_n:,}")
        t.answer(str(t_n))
        steps = t.build()
        payload = _payload({"family": "induction_strong_split_recurrence",
                             "a": a, "n": n, "answer": str(t_n), "stage": "34.17"})
        return Problem(
            question_template=q, steps=steps, answer=str(t_n), stage="34.17",
            domain=Domain.COMPETITION, problem_type="induction_strong_split_recurrence",
            difficulty=difficulty, numeric_answer=float(t_n), symbolic_answer=str(t_n),
            cert_payload=payload,
        )


# ==========================================================================
# 34.18  Structural induction -- recursive tree function, answer = h(t0)
# ==========================================================================

_Q_34_18 = (
    "Binary trees: $h(\\mathrm{{leaf}})={b}$, $h(\\mathrm{{node}}(l,r))="
    "h(l)+h(r)+{c}$. Certify $h(t)={bc}*L(t)-{c}$ by structural induction, "
    "report $h(t_0)$ for $t_0={tree}$.",
    "Given $h(\\mathrm{{leaf}})={b}$, $h(\\mathrm{{node}}(l,r))=h(l)+h(r)"
    "+{c}$: prove $h(t)={bc}*L(t)-{c}$ by structural induction, evaluate "
    "$h(t_0)$ for $t_0={tree}$.",
)


def _random_tree(rng: random.Random, leaves: int):
    """A binary tree (nested tuples) with exactly `leaves` leaf nodes."""
    if leaves == 1:
        return "leaf"
    left_n = rng.randint(1, leaves - 1)
    right_n = leaves - left_n
    return ("node", _random_tree(rng, left_n), _random_tree(rng, right_n))


def _tree_str(t) -> str:
    if t == "leaf":
        return "leaf"
    _, l, r = t
    return f"node({_tree_str(l)},{_tree_str(r)})"


def _tree_leaves(t) -> int:
    if t == "leaf":
        return 1
    _, l, r = t
    return _tree_leaves(l) + _tree_leaves(r)


def _tree_h(t, b: int, c: int) -> int:
    if t == "leaf":
        return b
    _, l, r = t
    return _tree_h(l, b, c) + _tree_h(r, b, c) + c


def _b_34_18(rng: random.Random):
    # leaves capped at 5 (not 6-7): the rendered t0 term and the leaf-count
    # `1+..` expansion both grow with leaf count, and larger worst cases
    # overran the ceiling -- shrink the INSTANCE, never the derivation.
    b = rng.randint(2, 9)
    c = rng.randint(1, 9)
    leaves = rng.randint(4, 5)
    tree = _random_tree(rng, leaves)
    return b, c, tree, leaves


@GeneratorRegistry.register("induction_structural_tree_34_18")
class InductionStructuralTreeGenerator(ProblemGenerator):
    @property
    def stage(self) -> str:
        return "34.18"

    @property
    def domain(self) -> Domain:
        return Domain.COMPETITION

    @property
    def problem_types(self) -> list[str]:
        return ["induction_structural_tree"]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng")
        if rng is None:
            seed = kwargs.get("seed")
            rng = random.Random(seed) if seed is not None else random
        b, c, tree, leaves = _b_34_18(rng)
        bc = b + c
        tree_str = _tree_str(tree)
        h_t0_closed = bc * leaves - c
        h_t0_direct = _tree_h(tree, b, c)
        assert h_t0_closed == h_t0_direct
        q = _pick(_Q_34_18, rng, b=b, c=c, bc=bc, tree=tree_str)
        ones = "+".join(["1"] * leaves)
        t = Trace(q, extra_literals=(b, c, bc, leaves, 1, h_t0_closed), max_lines=20,
                   strict_grounding=True)
        t.given(
            f"h(leaf)={b}; h(node(l,r))=h(l)+h(r)+{c}; t0={tree_str}"
        )
        t.goal("h(t0)")
        t.route("structural_induction→eval")
        t.atom("induct_on", "var=t; kind=structural; base={leaf}; ctors={node}")
        t.atom("base_case", f"leaf → h(leaf)={b}; {bc}·L(leaf)−{c}={bc}·1−{c}={b} ✓")
        t.atom("ind_hyp", f"range=subterms; h(l)={bc}·L(l)−{c} ∧ h(r)={bc}·L(r)−{c}")
        t.rw(f"h(node(l,r))=({bc}·L(l)−{c})+({bc}·L(r)−{c})+{c}  [IH]")
        t.eval(f"{bc}·L(l)+{bc}·L(r)−{c}−{c}+{c}={bc}(L(l)+L(r))−{c}")
        t.rw("L(node(l,r))=L(l)+L(r)")
        t.atom("ind_step", f"node → h(node(l,r))={bc}·L(node(l,r))−{c} ✓")
        t.atom(
            "prove_leaf",
            "L_str structural_coverage structure=binary_tree; "
            "base_cases={leaf}; constructors={node}",
        )
        t.check("structural_coverage leaf=L_str ✓")
        t.eval(f"L(t0)={ones}={leaves}")
        t.eval(f"h(t0)={bc}·{leaves}−{c}={bc*leaves:,}−{c}={h_t0_closed:,}")
        t.answer(str(h_t0_closed))
        steps = t.build()
        payload = _payload({"family": "induction_structural_tree", "b": b, "c": c,
                             "tree": tree, "answer": str(h_t0_closed), "stage": "34.18"})
        return Problem(
            question_template=q, steps=steps, answer=str(h_t0_closed), stage="34.18",
            domain=Domain.COMPETITION, problem_type="induction_structural_tree",
            difficulty=difficulty, numeric_answer=float(h_t0_closed),
            symbolic_answer=str(h_t0_closed), cert_payload=payload,
        )


# ==========================================================================
# 34.19  Contradiction -- QR refutation with derived collision  (Stage A)
# ==========================================================================

_MODULI_34_19 = (3, 4, 5, 7, 8, 9, 11, 12, 13, 16)

_Q_34_19 = (
    "Route: contradiction via the square-residue table mod ${m}$. Show no "
    "integer $x$ has $x^2\\equiv{t}\\pmod{{{m}}}$; report the residue table.",
    "Using contradiction via the residue table mod ${m}$: show that "
    "$x^2\\equiv{t}\\pmod{{{m}}}$ has no integer solution, then report the "
    "table of square residues mod ${m}$.",
    "By the square-residue table mod ${m}$, certify that no integer $x$ "
    "satisfies $x^2\\equiv{t}\\pmod{{{m}}}$ and give the residue table.",
)


def _b_34_19(rng: random.Random):
    m = rng.choice(_MODULI_34_19)
    residues = sorted({(x * x) % m for x in range(m)})
    non_residues = [t for t in range(m) if t not in residues]
    t_val = rng.choice(non_residues)
    return m, t_val, residues


@GeneratorRegistry.register("contradiction_qr_table_34_19")
class ContradictionQrTableGenerator(ProblemGenerator):
    @property
    def stage(self) -> str:
        return "34.19"

    @property
    def domain(self) -> Domain:
        return Domain.COMPETITION

    @property
    def problem_types(self) -> list[str]:
        return ["contradiction_qr_table"]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng")
        if rng is None:
            seed = kwargs.get("seed")
            rng = random.Random(seed) if seed is not None else random
        m, t_val, residues = _b_34_19(rng)
        q = _pick(_Q_34_19, rng, m=m, t=t_val)
        raws = [(x * x) for x in range(m)]
        reduced = [v % m for v in raws]
        t = Trace(q, extra_literals=(m - 1, *range(m), *residues), max_lines=16,
                   strict_grounding=True)
        t.given(f"x∈ℤ; x²≡{t_val} (mod {m}) claimed")
        t.goal(f"¬∃x: x²≡{t_val} (mod {m})")
        t.route("contradiction(qr_table)")
        t.atom("assume", f"H⊢ ∃x: x²≡{t_val} (mod {m})")
        t.atom("sub", f"H⊢ x²\\bmod {m}={t_val}")
        raw_str = ",".join(str(v) for v in raws)
        t.eval(f"{{x²\\bmod {m}: x=0..{m-1}}}={{{raw_str}}}→{_set_str(residues)}")
        t.atom("use", f"H⊢ x²\\bmod {m}∈{_set_str(residues)} → {t_val}∈{_set_str(residues)}")
        t.atom("contra", f"H⊢ {t_val}∈{_set_str(residues)} ✗ {t_val}∉{_set_str(residues)} ⇒ ⊥")
        t.qed("¬H ✓")
        answer = _set_str(residues)
        t.answer(answer)
        steps = t.build()
        payload = _payload({"family": "contradiction_qr_table", "m": m, "t": t_val,
                             "answer": answer, "stage": "34.19"})
        return Problem(
            question_template=q, steps=steps, answer=answer, stage="34.19",
            domain=Domain.COMPETITION, problem_type="contradiction_qr_table",
            difficulty=difficulty, symbolic_answer=answer, cert_payload=payload,
        )


# ==========================================================================
# 34.20  Contradiction -- p-adic valuation parity  (Stage B')
# ==========================================================================

_PRIMES_34_20 = (2, 3, 5, 7)
_VALS_34_20 = (3, 5, 7, 9)

_Q_34_20 = (
    "Route: contradiction via ${p}$-adic valuation parity. Show $N={N}$ is "
    "not a perfect square; report $v_{{{p}}}(N)$.",
    "By ${p}$-adic valuation parity, certify that $N={N}$ cannot be a "
    "perfect square, and give $v_{{{p}}}(N)$.",
    "Using the parity of the ${p}$-adic valuation, show $N={N}$ is not a "
    "perfect square and report $v_{{{p}}}(N)$.",
)


def _b_34_20(rng: random.Random):
    for _ in range(400):
        p = rng.choice(_PRIMES_34_20)
        v = rng.choice(_VALS_34_20)
        cap = 2_000_000 // (p ** v)
        if cap < 1:
            continue
        m = rng.randint(1, cap)
        if m % p == 0:
            continue
        n_val = (p ** v) * m
        return p, v, m, n_val
    raise RuntimeError("34.20: could not draw a feasible (p,v,m) instance")


@GeneratorRegistry.register("contradiction_valuation_parity_34_20")
class ContradictionValuationParityGenerator(ProblemGenerator):
    @property
    def stage(self) -> str:
        return "34.20"

    @property
    def domain(self) -> Domain:
        return Domain.COMPETITION

    @property
    def problem_types(self) -> list[str]:
        return ["contradiction_valuation_parity"]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng")
        if rng is None:
            seed = kwargs.get("seed")
            rng = random.Random(seed) if seed is not None else random
        p, v, m, n_val = _b_34_20(rng)
        q = _pick(_Q_34_20, rng, p=p, N=n_val)
        t = Trace(q, extra_literals=(p, v, n_val, 1), max_lines=24,
                   strict_grounding=True)
        t.given(f"N={n_val}")
        t.goal(f"¬∃x∈ℤ: x²={n_val}")
        t.route(f"contradiction(v{p}_parity)")
        t.atom("assume", f"H⊢ x²={n_val}")
        cur = n_val
        for i in range(1, v + 1):
            nxt = cur // p
            t.eval(f"{cur}÷{p}={nxt} → v≥{i}")
            cur = nxt
        t.eval(f"{p}∤{cur} → v_{{{p}}}({n_val})={v}")
        t.atom(
            "use",
            f"H⊢ v_{{{p}}}(x²)=2·v_{{{p}}}(x) → v_{{{p}}}({n_val})≡0 (mod 2)",
        )
        t.eval(f"{v}\\bmod 2={v % 2}")
        t.atom("contra", f"H⊢ {v}≡0 (mod 2) ✗ {v}≡1 (mod 2) ⇒ ⊥")
        t.qed("¬H ✓")
        answer = str(v)
        t.answer(answer)
        steps = t.build()
        payload = _payload({"family": "contradiction_valuation_parity", "p": p,
                             "v": v, "m": m, "n": n_val, "answer": answer,
                             "stage": "34.20"})
        return Problem(
            question_template=q, steps=steps, answer=answer, stage="34.20",
            domain=Domain.COMPETITION, problem_type="contradiction_valuation_parity",
            difficulty=difficulty, numeric_answer=float(v), symbolic_answer=answer,
            cert_payload=payload,
        )


# ==========================================================================
# 34.21  Contradiction -- Erdos-Gallai deficit at pinned k=2  (Stage C')
# ==========================================================================

_Q_34_21 = (
    "Route: contradiction via the Erdos-Gallai bound at $k=2$. Show no "
    "simple graph has degree sequence ${seq}$; report the deficit $L-R$ at "
    "$k=2$.",
    "Using the Erdos-Gallai bound at $k=2$, certify that no simple graph "
    "realizes degree sequence ${seq}$, and give the deficit $L-R$.",
    "By the Erdos-Gallai criterion at the pinned index $k=2$, show degree "
    "sequence ${seq}$ is not graphic and report its deficit $L-R$.",
)


def _b_34_21(rng: random.Random):
    # Draw all 5 degrees independently in [0,4] and sort -- do NOT force the
    # tail entries <= d2 at draw time (that structurally pins d1 ~ max(seq)
    # and made `max(seq)-2` predict the deficit g at 62.5%, over the D1 bar).
    # Sorting after an independent draw decouples g from any single stated
    # degree; only the reject-on-non-violation retains the trace's real
    # constraint.
    for _ in range(2000):
        raw = [rng.randint(0, 4) for _ in range(5)]
        d1, d2, *tail = sorted(raw, reverse=True)
        r_val = 2 + sum(min(x, 2) for x in tail)
        l_val = d1 + d2
        g = l_val - r_val
        if g < 1:
            continue
        seq = list(raw)
        rng.shuffle(seq)
        return d1, d2, tail, seq, l_val, r_val, g
    raise RuntimeError("34.21: could not draw a violating degree sequence")


@GeneratorRegistry.register("contradiction_erdos_gallai_34_21")
class ContradictionErdosGallaiGenerator(ProblemGenerator):
    @property
    def stage(self) -> str:
        return "34.21"

    @property
    def domain(self) -> Domain:
        return Domain.COMPETITION

    @property
    def problem_types(self) -> list[str]:
        return ["contradiction_erdos_gallai"]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng")
        if rng is None:
            seed = kwargs.get("seed")
            rng = random.Random(seed) if seed is not None else random
        d1, d2, tail, seq, l_val, r_val, g = _b_34_21(rng)
        seq_str = "[" + ",".join(str(x) for x in seq) + "]"
        q = _pick(_Q_34_21, rng, seq=seq_str)
        sorted_desc = sorted(seq, reverse=True)
        sorted_str = "[" + ",".join(str(x) for x in sorted_desc) + "]"
        mins = [min(x, 2) for x in tail]
        mins_sum_str = "+".join(str(x) for x in mins)
        t = Trace(q, extra_literals=(*seq, *sorted_desc, 1, 2), max_lines=16,
                   strict_grounding=True)
        t.given(f"deg={seq_str}")
        t.goal(f"¬∃G: deg(G)={seq_str}")
        t.route("contradiction(erdos_gallai k=2)")
        t.atom("assume", f"H⊢ ∃G: deg(G)={seq_str}")
        t.rw(f"sort↓ {seq_str} → {sorted_str}")
        t.atom("use", "H⊢ EG(2) → d₁+d₂ ≤ 2·1+Σmin(dᵢ,2)")
        t.rw("H⊢ L−R≤0")
        t.eval(f"L={d1}+{d2}={l_val}")
        t.eval(f"R=2·1+{mins_sum_str}={2+sum(mins)}={r_val}")
        t.eval(f"L−R={l_val}−{r_val}={g}")
        t.atom("contra", f"H⊢ {g}≤0 ✗ {g}>0 ⇒ ⊥")
        t.qed("¬H ✓")
        answer = str(g)
        t.answer(answer)
        steps = t.build()
        payload = _payload({"family": "contradiction_erdos_gallai", "seq": seq,
                             "answer": answer, "stage": "34.21"})
        return Problem(
            question_template=q, steps=steps, answer=answer, stage="34.21",
            domain=Domain.COMPETITION, problem_type="contradiction_erdos_gallai",
            difficulty=difficulty, numeric_answer=float(g), symbolic_answer=answer,
            cert_payload=payload,
        )
