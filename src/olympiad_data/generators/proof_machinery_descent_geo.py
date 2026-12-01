"""Wave B2 proof-machinery generators: DESCENT (26) and GEO (27).

These generators target the NEW-OP verifiers added in the Stage 24-28
proof-machinery design (``.agents/notes/archived/ai-notes/07-10-2026/Stage-25-28-Proof-Design/
TRACES.md``, Appendix A): ``descent_wf``, ``least_element``,
``invariant_preserved``, ``formal_induction_skeleton`` (all in
``certification/oracles/descent.py``) and the six exact-integer geometry
predicate ops added to ``certification/oracles/verified_goal.py``
(``concyclic_det``, ``directed_angle_eq``, ``tangent_line_circle``,
``ratio_product_one``, ``cross_ratio_eq``, ``similar_orientation``).

Every generator emits the exact colon-DSL surface its oracle recomputes
(ground-truthed against ``tests/certification/test_descent_oracles.py`` and
``tests/certification/test_stage27_geometry_verified_goal.py``), with real
per-instance variation driven by a seeded rng -- never a replayed fixed
trace. Architecture mirrors ``proof_machinery.py`` (Wave B1): a frozen
``_Spec`` describes each substage, ``_ProofBase`` is the thin
``ProblemGenerator`` shim, and ``_register`` wires each spec into
``GeneratorRegistry``.

Every generator here is gated by
``scripts/certify_stage_samples.py --stage <id> --expect <Clevel>`` before
being considered shipped.

Skipped by design: 26.4 (structural induction) -- its verifier op was never
built (flagged unfinished by the op author).
"""

from __future__ import annotations

import base64
import json
import math
import random
from dataclasses import dataclass
from typing import Callable, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry

__all__: list[str] = []


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=operation)


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


def _braces(items: object) -> str:
    return "{" + ",".join(str(item) for item in items) + "}"


def _smallest_prime_factor(n: int) -> int:
    if n % 2 == 0:
        return 2
    i = 3
    while i * i <= n:
        if n % i == 0:
            return i
        i += 2
    return n


def _payload(data: dict[str, object]) -> str:
    raw = json.dumps(data).encode("utf-8")
    return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")


def _det(a: list[int], b: list[int], c: list[int]) -> int:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _det3(m: list[list[int]]) -> int:
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )


def _det4(rows: list[list[int]]) -> int:
    total = 0
    for column in range(4):
        minor = [[rows[row][col] for col in range(4) if col != column] for row in range(1, 4)]
        sign = -1 if column % 2 else 1
        total += sign * rows[0][column] * _det3(minor)
    return total


def _concyclic(points: list[list[int]]) -> bool:
    rows = [[x * x + y * y, x, y, 1] for x, y in points]
    return _det4(rows) == 0


def _vec(p: list[int], q: list[int]) -> list[int]:
    """Direction vector from ``p`` to ``q`` (i.e. ``q - p``)."""

    return [q[0] - p[0], q[1] - p[1]]


def _dot(u: list[int], v: list[int]) -> int:
    return u[0] * v[0] + u[1] * v[1]


def _cross(u: list[int], v: list[int]) -> int:
    return u[0] * v[1] - u[1] * v[0]


def _directed_angle_eq(u1: list[int], v1: list[int], u2: list[int], v2: list[int]) -> bool:
    return _cross(u1, v1) * _dot(u2, v2) == _cross(u2, v2) * _dot(u1, v1)


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    domain: Domain
    problem_types: tuple[str, ...]
    builder: Callable[["_Spec", str, random.Random], Problem]


class _ProofBase(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return self._spec.domain

    @property
    def problem_types(self) -> list[str]:
        return list(self._spec.problem_types)

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        # Honor an explicit ``seed=`` when the loader has not supplied ``_rng``.
        # Production passes ``_rng`` (unchanged); the ``seed=`` branch makes
        # tests/manual draws reproducible now that the decide-conversions have
        # real 50/50 branches. Mirrors olympiad_capstone.generate.
        rng = kwargs.get("_rng")
        if rng is None:
            seed = kwargs.get("seed")
            rng = random.Random(seed) if seed is not None else random
        selected = problem_type or rng.choice(self._spec.problem_types)
        if selected not in self._spec.problem_types:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self._spec.problem_types!r}")
        return self._spec.builder(self._spec, selected, rng)


def _problem(
    *,
    question: str,
    steps: tuple[ReasoningStep, ...],
    answer: str,
    spec: _Spec,
    problem_type: str,
    numeric_answer: float | None = None,
    cert_payload: str | None = None,
) -> Problem:
    return Problem(
        question_template=question,
        steps=steps,
        answer=answer,
        stage=spec.stage,
        domain=spec.domain,
        problem_type=problem_type,
        difficulty=1.0,
        numeric_answer=numeric_answer,
        symbolic_answer=answer,
        cert_payload=cert_payload,
    )


def _register(spec: _Spec) -> None:
    cls = type(
        spec.class_name,
        (_ProofBase,),
        {"_spec": spec, "__module__": __name__, "__doc__": f"Generator for substage {spec.stage}."},
    )
    GeneratorRegistry.register(spec.registry)(cls)
    globals()[spec.class_name] = cls
    __all__.append(spec.class_name)


# ---------------------------------------------------------------------------
# Stage 26 -- DESCENT
# ---------------------------------------------------------------------------


def _build_26_1(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """26.1 well-ordering / least element -- NEW-OP, C2, ``least_element``.

    Explicit finite set of distinct integers varied per instance; the least
    element is recomputed against the concrete set (A.9).
    """

    size = rng.randint(4, 7)
    members = rng.sample(range(-60, 120), size)
    least = min(members)
    answer = str(least)
    steps = (
        _step(f"given: set S={_braces(members)}", "given"),
        _step("goal: min(S)", "goal"),
        _step("recognize: strategy=extremal_principle", "recognize"),
        _step(f"check: least_element set={_braces(members)}; least={least}", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "By well-ordering, name the least element of S={members}.",
            "Certify the least element of the finite set S={members}.",
            "S={members}. Anchor the induction/descent at the least element of S.",
            "Recompute the least element of S={members} over the explicit set.",
        ),
        members=_braces(members),
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected, numeric_answer=float(least))


def _signed_terms(terms: list[tuple[int, str]]) -> str:
    """``[(3, 'k^2'), (-2, 'k'), (5, '')]`` -> ``3*k^2-2*k+5``; zero terms dropped, ``0`` if all are."""

    out = ""
    for coeff, mono in terms:
        if coeff == 0:
            continue
        sign = "-" if coeff < 0 else ("+" if out else "")
        mag = abs(coeff)
        if not mono:
            body = str(mag)
        elif mag == 1:
            body = mono
        else:
            body = f"{mag}*{mono}"
        out += sign + body
    return out or "0"


def _quadratic(e: int, f: int, g: int, var: str) -> str:
    return _signed_terms([(e, f"{var}^2"), (f, var), (g, "")])


def _rising(var: str, start: int, count: int) -> str:
    """``var(var+1)...(var+count-1)`` shifted by ``start``: _rising('k', 1, 2) -> ``(k+1)(k+2)``."""

    def factor(offset: int) -> str:
        return var if offset == 0 else f"({var}+{offset})"

    return "".join(factor(start + j) for j in range(count))


_HOCKEY_SUMMAND_Q: dict[int, str] = {
    2: "i(i+1)",
    3: "i(i+1)(i+2)",
    4: "i(i+1)(i+2)(i+3)",
}


def _build_26_2(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """26.2 weak induction -- NEW-OP, C2, ``formal_induction_skeleton`` (kind closed_form).

    Family (hockey stick): S(n) = sum_{i=1}^{n} c*i(i+1)...(i+m-1), m in {2,3} (c<=40 at m=2,
    c<=9 at m=3; the 512-token budget sets both bounds). The trace
    names the identity sum i(i+1)...(i+m-1) = n(n+1)...(n+m)/(m+1), scales it by c, then proves it:
    base S(1)=c*m!, and the step S(k)+c(k+1)...(k+m) = c(k+1)...(k+m)(k/(m+1)+1), which is
    F(k+1). The question states the sum, never the closed form, so the answer is derived, not
    copied (the old 26.2 printed the closed form it then answered). The oracle recomputes the base
    and the general step as a polynomial identity, and checks that the leaf's base and increment
    are the summand of the given line at i=1 and i=k+1.
    """

    # m and c are bounded by the 512-token budget: m=4, or m=3 with a two-digit c, does not
    # fit the SmolLM2 record (every digit is a token). A draw of m=4 folds onto m=2.
    m = rng.randint(2, 4)
    m = 2 if m == 4 else m
    c = rng.randint(1, 40) if m == 2 else rng.randint(1, 9)
    q = m + 1
    cs = "" if c == 1 else f"{c}*"
    summand_i = f"{cs}{_rising('i', 0, m)}"
    product_n = _rising("n", 0, m + 1)
    raw_form = f"{c}*{product_n}/{q}"
    g = math.gcd(c, q)
    num, den = c // g, q // g
    reduced = f"{'' if num == 1 else f'{num}*'}{product_n}" + ("" if den == 1 else f"/{den}")
    base_value = c * math.factorial(m)
    increment = f"{cs}{_rising('k', 1, m)}"
    ones = "*".join(str(j) for j in range(1, m + 1))
    ones_q = "*".join(str(j) for j in range(1, m + 2))
    f_k = f"{c}*{_rising('k', 0, m + 1)}/{q}"
    common = _rising("k", 1, m)
    f_k1 = f"{c}*{_rising('k', 1, m + 1)}/{q}"
    leaf_fields = f"closed_form={reduced}; base=1; base_value={base_value}; step_increment={increment}"
    steps = [
        _step(f"given: S(n)=Σ_{{i=1}}^{{n}} {summand_i}; n>=1", "given"),
        _step("goal: S(n)", "goal"),
        _step("recognize: strategy=weak_induction", "recognize"),
        _step(f"use: hockey_stick Σ_{{i=1}}^{{n}} {_rising('i', 0, m)}={product_n}/{q}", "use"),
        _step(f"eval: F(n)=S(n)={raw_form}", "eval"),
        _step(f"claim: B1 = S(1)={cs}{ones}={base_value}={c}*{ones_q}/{q}", "claim"),
        _step("claim: IH = S(k)=F(k)", "claim"),
        _step(f"rewrite: S(k+1)={f_k}+{increment}", "rewrite"),
        _step(f"rewrite: S(k+1)={c}*{common}*(k/{q}+1)={f_k1}", "rewrite"),
    ]
    if g > 1:
        steps.append(_step(f"eval: S(n)={raw_form}={reduced}", "eval"))
    steps += [
        _step(f"prove_leaf: L_ind induction_skeleton {leaf_fields}", "prove_leaf"),
        _step(f"check: induction S(1)={base_value} ✓", "check"),
        _step(f"answer: S(n)={reduced}", "answer"),
    ]
    answer = f"S(n)={reduced}"
    c_q = "" if c == 1 else f"{c}·"
    first = c * math.factorial(m)
    second = c * math.factorial(m + 1)
    question = _question(
        rng,
        (
            "Let S(n) be the sum of {cq}{sq} over i = 1, …, n. Find a closed form for S(n) and prove it by weak induction on n ≥ 1.",
            "S(n) = Σ_{{i=1}}^{{n}} {cq}{sq}. State S(n) in closed form and prove it by weak induction, base case n = 1.",
            "Find a closed form for S(n) = {first} + {second} + ⋯ + {cq}{sn}, the sum of {cq}{sq} for i from 1 to n, and prove it by weak induction.",
            "Prove by weak induction on n ≥ 1 a closed form for the sum S(n) of the terms {cq}{sq}, i = 1, …, n.",
        ),
        cq=c_q,
        sq=_HOCKEY_SUMMAND_Q[m],
        sn=_HOCKEY_SUMMAND_Q[m].replace("i", "n"),
        first=first,
        second=second,
    )
    return _problem(
        question=question, steps=tuple(steps), answer=answer, spec=spec, problem_type=selected
    )


def _build_26_3(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """26.3 strong induction -- NEW-OP, C2, ``formal_induction_skeleton`` (kind two_step).

    Family: a(1)=p, a(2)=q, a(k+1)=2a(k)-a(k-1)+r for k>=2. The second difference is the
    constant r, so a(n)=e*n^2+f*n+g with 2e=r; the trace solves e, f, g from r, a(1), a(2),
    then proves the closed form by strong induction: two base cases, and a step that uses the
    hypothesis at BOTH k and k-1 (the old 26.3 labelled a one-predecessor step "strong" and
    printed its closed form in the question). The oracle recomputes both bases and the step
    2F(k)-F(k-1)+r == F(k+1) as a polynomial identity, and checks the leaf against the given line.
    """

    # Coefficient ranges are set by the 512-token budget (SmolLM2 splits every digit).
    e = rng.randint(1, 3)
    f = rng.randint(-3, 3)
    g = rng.randint(-3, 3)
    r = 2 * e
    p = e + f + g
    q = 4 * e + 2 * f + g
    form_n = _quadratic(e, f, g, "n")
    form_k = _quadratic(e, f, g, "k")
    # F(k-1) = e k^2 + (f-2e) k + (e-f+g); 2F(k)-F(k-1)+r = e k^2 + (2e+f) k + (e+f+g) = F(k+1)
    fkm1 = _quadratic(e, f - 2 * e, e - f + g, "k")
    fk1 = _quadratic(e, 2 * e + f, e + f + g, "k")
    rec = f"2*a(k)-a(k-1)+{r}"
    leaf_fields = (
        f"kind=two_step; closed_form={form_n}; bases={{1,2}}; base_values={{{p},{q}}}; "
        f"recurrence=2*u1-u0+{r}"
    )
    steps = (
        _step(f"given: a(1)={p}; a(2)={q}; a(k+1)={rec} for k>=2", "given"),
        _step("goal: a(n)", "goal"),
        _step("recognize: strategy=strong_induction", "recognize"),
        _step(f"use: second_difference → F(n)=e*n^2+f*n+g; 2*e={r} → e={e}", "use"),
        _step(f"eval: f=a(2)-a(1)-3*e={q}-{p if p >= 0 else f'({p})'}-{3 * e}={f}", "eval"),
        _step(f"eval: g=a(1)-e-f={p}-{e}{'+' if f < 0 else '-'}{abs(f)}={g}", "eval"),
        _step(f"claim: B1 = F(1)={_signed_terms([(e, ''), (f, ''), (g, '')])}={p}=a(1)", "claim"),
        _step(f"claim: B2 = F(2)={_signed_terms([(4 * e, ''), (2 * f, ''), (g, '')])}={q}=a(2)", "claim"),
        _step("claim: IH = ∀j≤k, a(j)=F(j)", "claim"),
        _step(
            f"rewrite: F(k-1)={_signed_terms([(e, '(k-1)^2'), (f, '(k-1)'), (g, '')])}={fkm1}",
            "rewrite",
        ),
        _step(
            f"rewrite: a(k+1)=2*({form_k})-({fkm1})+{r}={fk1}",
            "rewrite",
        ),
        _step(
            f"rewrite: F(k+1)={_signed_terms([(e, '(k+1)^2'), (f, '(k+1)'), (g, '')])}={fk1}",
            "rewrite",
        ),
        _step(f"prove_leaf: L_ind induction_skeleton {leaf_fields}", "prove_leaf"),
        _step("check: induction kind=two_step ✓", "check"),
        _step(f"answer: a(n)={form_n}", "answer"),
    )
    answer = f"a(n)={form_n}"
    question = _question(
        rng,
        (
            "a(1) = {p}, a(2) = {q}, a(k+1) = 2a(k) - a(k-1) + {r} for k ≥ 2. Find a(n) and prove it by strong induction.",
            "Given a(1) = {p}, a(2) = {q} and a(k+1) = 2a(k) - a(k-1) + {r} (k ≥ 2), prove a closed form for a(n) by strong induction.",
            "Find a(n) for a(1) = {p}, a(2) = {q}, a(k+1) = 2a(k) - a(k-1) + {r} (k ≥ 2), with a strong-induction proof.",
            "Prove by strong induction a formula for a(n): a(1) = {p}, a(2) = {q}, a(k+1) = 2a(k) - a(k-1) + {r} for k ≥ 2.",
        ),
        p=p,
        q=q,
        r=r,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _build_26_6(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """26.6 invariant impossibility -- NEW-OP, C2, ``invariant_preserved``.

    Domino-coloring-style invariant family: a board of ``total`` cells has
    ``k`` cells of one color removed. Since each move (domino) covers one
    cell of each color, phi=black_covered-white_covered never changes
    (per_move_delta=0), so the target diff=-k is unreachable whenever k>0 --
    recomputed exactly, varied per instance via total and k.
    """

    k = rng.randint(2, 5)
    m = rng.randint(1, 12)
    white_after = k + m
    black_after = m
    total = white_after + black_after + k
    diff = black_after - white_after
    assert diff == -k
    answer = f"phi_end={diff}"
    steps = (
        _step(
            f"given: board cells={total}; remove {k} cells of one color; "
            f"remaining black={black_after}; white={white_after}; move=place one domino",
            "given",
        ),
        _step("goal: ¬∃ tiling", "goal"),
        _step("recognize: strategy=invariant_strategy", "recognize"),
        _step("claim: H_til = ∃ tiling", "claim"),
        _step("claim: I0 = φ(black−white); Δφ/move=0", "claim"),
        _step(f"invariant: phi(empty)=0; phi(full tiling)={black_after}-{white_after}={diff}", "invariant"),
        _step("prove_leaf: L_inv invariant_leaf phi=color_balance", "prove_leaf"),
        _step(f"check: invariant phi start=0; per_move_delta=0; required_end={diff}; reachable=false", "check"),
        _step("check: contradiction_type=proof_of_negation; discharges=H_til", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "A board of {total} cells with {k} cells of one color removed: show no perfect domino tiling exists.",
            "Certify that removing {k} same-colored cells from {total} blocks any perfect domino tiling.",
            "Recompute the color-balance invariant for {total} cells minus {k}: no tiling exists.",
            "Show the color invariant is unreachable after removing {k} cells from a {total}-cell board.",
            "Why can't {total} cells (missing {k} of one color) admit a perfect domino tiling?",
            "Assume a tiling exists for the {total}-cell board with {k} same-colored cells removed, and refute it.",
            "Track the conserved color-balance invariant across a {total}-cell board short {k} cells.",
            "Derive the impossibility of tiling a {total}-cell board missing {k} cells of one color.",
        ),
        total=total,
        k=k,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _build_26_7(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """26.7 extremal principle -- shared wf surface, C2, ``descent_wf``.

    An assumed-maximal candidate y0 in an explicit set S is strictly less
    than the true maximum z=max(S); the gap max(S)-candidate is a Nat
    measure that strictly decreases from the assumed candidate to the true
    extremal witness (gap 0), recomputed exactly per instance.
    """

    size = rng.randint(4, 7)
    members = sorted(rng.sample(range(1, 200), size))
    z = members[-1]
    y0 = members[-2]
    gap_before = z - y0
    gap_after = 0
    assert 0 <= gap_after < gap_before
    answer = f"max(S)={z}"
    steps = (
        _step(f"given: S={_braces(members)}; candidate y0={y0} claimed maximal", "given"),
        _step("goal: ⊥ via w∈S, w>y0", "goal"),
        _step("recognize: strategy=extremal_principle", "recognize"),
        _step(f"claim: H_ext = y0={y0}=max(S)", "claim"),
        _step(
            f"descent_step: parent={gap_before}; child={gap_after}; mu=value; "
            f"measure_before={gap_before}; measure_after={gap_after}",
            "descent_step",
        ),
        _step("check: wf mu=value; codomain=Nat; strict_decrease=true", "check"),
        _step("check: contradiction_type=proof_of_negation; discharges=H_ext", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "S={members}. Refute the claim that y0={y0} is the maximal element by the extremal principle.",
            "Certify the wf clash: y0={y0} claimed maximal in S={members}, but z={z} in S is larger.",
            "Show y0={y0} is not extremal in S={members} via a strictly closer witness.",
            "Apply the extremal principle to S={members}: contradict the claim that y0={y0} is maximal.",
            "Given S={members}, why can't y0={y0} be the maximal element?",
            "Find an element of S={members} strictly greater than the assumed maximum y0={y0}.",
            "Refute the extremal assumption on y0={y0} using the true maximum z={z} of S={members}.",
            "Certify that z={z}, not y0={y0}, is the true maximum of S={members}.",
        ),
        members=_braces(members),
        y0=y0,
        z=z,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


_MIN_CE_PRIMES: tuple[int, ...] = (2, 3, 5, 7, 11, 13, 17, 19)


def _build_26_8(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """26.8 minimal counterexample construction -- shared wf surface, C2, ``descent_wf``.

    Composite m=a*b (a prime, b>=2) varied per instance; the smaller
    counterexample witness a is explicitly constructed (not just asserted)
    and the descent measure m->a is recomputed exactly.
    """

    a = rng.choice(_MIN_CE_PRIMES)
    b = rng.randint(2, 30)
    m = a * b
    assert 0 <= a < m
    answer = f"{a} | {m}"
    steps = (
        _step(
            "given: preconditions={P0}; P0: S = {n : n>=2, n has no prime factor}; "
            "assume S nonempty; target=S empty",
            "given",
        ),
        _step("goal: ∃a<m, a∉S", "goal"),
        _step("recognize: strategy=infinite_descent", "recognize"),
        _step("claim: P0 = S⊆ℕ : wf", "claim"),
        _step(f"claim: H_min = m={m}=min(S)", "claim"),
        _step("prove_leaf: L_WF descent_wf mu=value; codomain=Nat", "prove_leaf"),
        _step(
            f"descent_step: parent={m}; child={a}; mu=value; measure_before={m}; measure_after={a}; "
            f"instance={m}={a}*{b}",
            "descent_step",
        ),
        _step("check: wf mu=value; codomain=Nat; strict_decrease=true", "check"),
        _step("check: contradiction_type=proof_of_negation; discharges=H_min", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Construct the smaller counterexample from m={m}={a}*{b}, contradicting minimality.",
            "Explicitly factor m={m}={a}*{b} to build a strictly smaller witness outside S.",
            "Certify the minimal-counterexample construction at m={m}={a}*{b}.",
            "From the assumed least counterexample m={m}={a}*{b}, construct a smaller one.",
            "Why can't m={m}={a}*{b} be the least element with no prime factor?",
            "Factor the assumed-minimal counterexample m={m}={a}*{b} to expose a smaller element outside S.",
            "Build an explicit witness smaller than m={m}={a}*{b}, contradicting its assumed minimality.",
            "Show every n>=2 has a prime factor by constructing a smaller counterexample from m={m}={a}*{b}.",
        ),
        m=m,
        a=a,
        b=b,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


# Primes usable by the nt_symbolic_descent coprime branch. TRUE for every
# prime p: if x^2=p*y^2 with gcd(x,y)=1 then p|x^2 so p|x (Euclid's lemma),
# x=p*z gives p*z^2=y^2 so p|y^2 so p|y, contradicting gcd(x,y)=1; any
# positive solution scales down to a coprime one (divide by g=gcd), so no
# positive integer solutions exist at all. Surface constraint (not a math
# one): the oracle's given-regex ``x^2=([2-9]\\d*)y^2`` requires the
# coefficient's leading digit to be 2-9, so primes starting with "1"
# (11,13,17,19,...) are excluded from the pool. Primality and the leading
# digit are re-audited at import below.
_FERMAT_DESCENT_PRIMES: tuple[int, ...] = (
    2, 3, 5, 7, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
)
for _p in _FERMAT_DESCENT_PRIMES:
    if _smallest_prime_factor(_p) != _p:
        raise AssertionError(f"_FERMAT_DESCENT_PRIMES contains composite {_p}")
    if str(_p)[0] not in "23456789":
        raise AssertionError(f"prime {_p} violates the oracle's leading-digit surface constraint")


_SQUARE_MULTIPLIERS: tuple[int, ...] = tuple(k * k for k in range(2, 14))  # 4,9,...,169

# Canonical descent no-solution verdict (matches proof_machinery.NO_POSITIVE_INTEGER_SOLUTION
# and number_theory.py's _DESCENT_NO_SOLUTION_VERDICTS). Used by the valid-descent lane.
_NO_POSITIVE_INTEGER_SOLUTION = "∄ ℤ⁺ solution"


def _build_26_10(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """26.10 Fermat descent -- preconditions & failure modes -- CERTIFIES-TODAY,
    C2, ``nt_square_multiplier_reject`` / ``nt_zero_measure_reject``.

    This stage covers the DECISION "does Fermat descent validly refute
    x^2=d*y^2?" across three real-recompute families -- one where descent SUCCEEDS
    and two boundary/failure modes -- so the answer is not one-sided ("no stage
    should be all negatives", 2026-07-22 blend: the valid-descent lane was added
    so the model must decide validity, not just recite a failure verdict):

    * ``coprime_descent`` -- squarefree prime d WITH the positivity+coprimality
      premises present, so descent VALIDLY refutes: no primitive positive
      solution. d drawn from ``_FERMAT_DESCENT_PRIMES``; certified by
      nt_symbolic_descent (coprime_descent path). answer="∄ ℤ⁺ solution".
    * ``square_multiplier_reject`` -- multiplier d=k^2 is a perfect square, so
      x=k*y is an explicit positive solution family and "no solution by descent"
      is FALSE. d drawn from ``_SQUARE_MULTIPLIERS``; the oracle recomputes
      isqrt(d)^2==d and checks the x=k*y witness line. answer="descent invalid".
    * ``zero_measure_reject`` -- prime d but the positivity premise is dropped,
      so (x,y)=(0,0) is a zero-measure solution and minimality is vacuous. d
      drawn from ``_FERMAT_DESCENT_PRIMES``; the oracle recomputes primality.
      answer="positive precondition missing".

    Question phrasing is NEUTRAL across families (asks the model to DECIDE
    validity), so it never leaks which family applies.
    """

    # One hypothesis label: no question names one, so a drawn label was a hidden choice
    # (Q-DSL W3). The discarded pick keeps the draw stream.
    rng.choice(("H_sol", "H_assume", "H_least", "H_min"))
    hyp_name = "H_sol"
    if selected == "coprime_descent":
        d = rng.choice(_FERMAT_DESCENT_PRIMES)
        answer = _NO_POSITIVE_INTEGER_SOLUTION
        steps = (
            _step(f"given: x,y positive integers; gcd(x,y)=1; x^2={d}y^2", "given"),
            _step("goal: contradiction ⟵ primitive_solution", "goal"),
            _step("recognize: strategy=infinite_descent", "recognize"),
            _step(f"claim: {hyp_name} = assume a primitive positive solution (x,y)", "claim"),
            _step(f"descent_step: {d}|x^2 forces {d}|x; x={d}z gives {d}z^2=y^2 forces {d}|y", "descent_step"),
            _step(f"check: {d}|x and {d}|y contradict gcd(x,y)=1", "check"),
            _step(f"check: contradiction_type=proof_of_negation; discharges={hyp_name}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        question = _question(
            rng,
            (
                "Decide whether Fermat descent validly refutes x^2={d}y^2 for coprime positive integers, and certify the outcome.",
                "Does infinite descent apply to x^2={d}y^2 with gcd(x,y)=1 and x,y>0? If valid, produce the no-solution verdict.",
                "Test the Fermat-descent preconditions on x^2={d}y^2 (coprime, positive): is descent valid, and what does it conclude?",
                "Audit x^2={d}y^2 for coprime positive integers -- do the descent preconditions hold, and is there a solution?",
                "Is the multiplier {d} squarefree with the positivity/coprimality premises intact? Decide x^2={d}y^2 accordingly.",
                "Certify whether descent legitimately rules out a primitive positive solution to x^2={d}y^2.",
            ),
            d=d,
        )
        return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)
    if selected == "square_multiplier_reject":
        d = rng.choice(_SQUARE_MULTIPLIERS)
        root = math.isqrt(d)
        answer = "descent invalid"
        steps = (
            _step(f"given: x,y positive integers; x^2={d}y^2", "given"),
            _step("goal: squarefree(d)? before descent", "goal"),
            _step("recognize: strategy=infinite_descent", "recognize"),
            _step(f"claim: {hyp_name} = descent(min x) : refute(x,y>0)", "claim"),
            _step(f"check: {d}={root}^2 so squarefree({d}) false", "check"),
            _step(f"check: x={root}y gives x^2={root}^2y^2={d}y^2, a positive solution family", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        question = _question(
            rng,
            (
                "Test the Fermat descent on x^2={d}y^2: does the squarefree precondition hold?",
                "Decide whether descent refutes x^2={d}y^2, or whether an explicit solution family exists.",
                "Audit the Fermat-descent precondition for x^2={d}y^2 (multiplier {d}).",
                "Show why minimal-x descent fails to refute x^2={d}y^2.",
                "Is the multiplier {d} in x^2={d}y^2 squarefree? Check before attempting Fermat descent.",
                "Why does x^2={d}y^2 admit an explicit positive solution family instead of being refuted?",
                "Check the squarefree precondition on {d}, then decide whether descent applies to x^2={d}y^2.",
                "Certify that descent is invalid for x^2={d}y^2 because {d} is a perfect square.",
            ),
            d=d,
        )
    else:  # zero_measure_reject
        d = rng.choice(_FERMAT_DESCENT_PRIMES)
        answer = "positive precondition missing"
        steps = (
            _step(f"given: x,y integers; x=y=0 allowed; x^2={d}y^2", "given"),
            _step("goal: premise x,y>0 required?", "goal"),
            _step("recognize: strategy=infinite_descent", "recognize"),
            _step(f"claim: {hyp_name} = descent(|x|) : ¬premise(x,y>0)", "claim"),
            _step(f"check: (x,y)=(0,0) satisfies x^2={d}y^2; measure=0", "check"),
            _step("check: x,y>0 absent ⇒ minimality vacuous", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        question = _question(
            rng,
            (
                "Does Fermat descent refute x^2={d}y^2 when the positivity premise is dropped?",
                "Test minimal-|x| descent on x^2={d}y^2 with x=y=0 allowed.",
                "Audit the positivity precondition of Fermat descent for x^2={d}y^2.",
                "Show why descent on x^2={d}y^2 is vacuous without a positive-solution hypothesis.",
                "What happens to minimal-|x| descent on x^2={d}y^2 if (0,0) is allowed as a solution?",
                "Why is minimality vacuous for x^2={d}y^2 without requiring a positive solution?",
                "Check whether the trivial solution (0,0) breaks the descent argument for x^2={d}y^2.",
                "Certify that the missing positivity premise invalidates descent on x^2={d}y^2.",
            ),
            d=d,
        )
    return _problem(
        question=question,
        steps=steps,
        answer=answer,
        spec=spec,
        problem_type=selected,
    )


def _build_26_11(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """26.11 Vieta formulas atom -- CERTIFIES-TODAY (surface-match), C2, ``nt_vieta_integral_roots``.

    Monic quadratic with two distinct integer roots r1,r2 varied per
    instance; sum/product recomputed exactly and bound to the answer pair.
    """

    r1 = rng.randint(2, 40)
    r2 = rng.randint(2, 40)
    while r2 == r1:
        r2 = rng.randint(2, 40)
    # Canonical order (2026-07-22 groundedness fix): draw order is arbitrary, so
    # sort ascending. Templates that name only the quadratic (x^2-{total}x+{product})
    # cannot pin the pair order, so an unsorted answer made the SAME question map to
    # both "r1 and r2" and "r2 and r1" (exact-question->answer collision -> the model
    # can only guess the order). Sorting makes the answer a deterministic function of
    # the question for every template.
    r1, r2 = sorted((r1, r2))
    total = r1 + r2
    product = r1 * r2
    # NOTE: the answer must not join the roots with a bare comma -- the
    # oracle's integer regex (`-?\d[\d,]*`) treats "," as a digit-grouping
    # separator and would swallow "27,14" into the single integer 2714.
    answer = f"{r1} and {r2}"
    steps = (
        _step(f"given: x^2-{total}x+{product}=0 has integer roots {r1} and {r2}", "given"),
        _step("goal: root_sum, root_product", "goal"),
        _step("recognize: strategy=theorem_recognition_mixed", "recognize"),
        _step("claim: P0 = monic(x²), roots∈ℤ²", "claim"),
        _step(
            f"precondition_check: id=PC1 theorem=vieta_integral_roots "
            f"required={{monic,integer_roots}} known={{monic,integer_roots}}; "
            f"root_sum={total}; root_product={product}",
            "precondition_check",
        ),
        _step("apply_theorem: theorem=vieta_integral_roots check=PC1", "apply_theorem"),
        _step(f"derive_property: equation=root_sum={r1}+{r2}={total}; root_product={r1}*{r2}={product}", "derive_property"),
        _step(f"jump: roots {r1} and {r2}", "jump"),
        _step("check: final vieta_identities_hold=true", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "x^2-{total}x+{product}=0 has integer roots {r1} and {r2}. Recompute their Vieta sum and product.",
            "Certify the Vieta identities for the monic quadratic with roots {r1}, {r2}.",
            "Recompute root_sum and root_product for x^2-{total}x+{product}=0.",
            "Name the Vieta sum/product atom for the integer root pair {r1}, {r2}.",
            "Given roots {r1} and {r2} of x^2-{total}x+{product}=0, verify Vieta's sum and product identities.",
            "What are root_sum and root_product for the monic quadratic with integer roots {r1}, {r2}?",
            "Apply Vieta's formulas to x^2-{total}x+{product}=0 and confirm the sum/product atoms.",
            "Derive root_sum={total} and root_product={product} from the integer root pair {r1}, {r2}.",
        ),
        total=total,
        product=product,
        r1=r1,
        r2=r2,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _vieta_chain(c: int, length: int) -> tuple[int, ...]:
    """Vieta-jump solution chain for (a^2+b^2)/(ab+1)=k with k=c^2.

    S0=0, S1=c, S_{i+1}=k*S_i-S_{i-1}. Every consecutive pair (S_{i+1},S_i)
    satisfies the equation -- proved by induction and recomputed for every
    pool entry in ``_vieta_jump_pool`` at import time.
    """

    k = c * c
    chain = [0, c]
    while len(chain) < length:
        chain.append(k * chain[-1] - chain[-2])
    return tuple(chain)


def _vieta_jump_pool() -> tuple[dict, ...]:
    """TRUE instance families for the IMO-1988-P6 equation (a^2+b^2)/(ab+1)=k.

    For k=c^2 the chain S0=0, S1=c, S_{i+1}=k*S_i-S_{i-1} consists of exact
    solutions: the base pair (S1,S0)=(c,0) gives (c^2+0)/(0+1)=c^2=k, and if
    (a,b)=(S_i,S_{i-1}) solves a^2-k*b*a+(b^2-k)=0 (the equation viewed as a
    monic quadratic in a), Vieta's formulas make the second root
    a'=k*b-a=(b^2-k)/a, so (S_{i+1},S_i) with S_{i+1}=k*S_i-S_{i-1} solves the
    same equation with the roles of the variables advanced. The chain is
    strictly increasing from index 0 (c>=2), so every downward jump
    (S_n,S_{n-1})->(S_{n-1},S_{n-2}) strictly decreases the sum measure while
    staying inside the nonnegative solution set -- exactly the descent the
    26.12/26.13 traces claim. ``max_n`` caps the pair index per family to keep
    trace integers small (chain values grow like k^n).

    Every invariant is recomputed here at import: a violation raises, so the
    module fails to load rather than ever emitting a poisoned trace.
    """

    entries = []
    for c, max_n in ((2, 6), (3, 5), (4, 4), (5, 4), (6, 3), (7, 3)):
        k = c * c
        chain = _vieta_chain(c, max_n + 1)
        for i in range(1, len(chain)):
            hi, lo = chain[i], chain[i - 1]
            if hi * hi + lo * lo != k * (hi * lo + 1):
                raise AssertionError(f"vieta invariant failed for c={c} at index {i}")
            if not lo < hi:
                raise AssertionError(f"vieta chain not strictly increasing for c={c} at index {i}")
        entries.append({"c": c, "k": k, "max_n": max_n, "chain": chain})
    return tuple(entries)


_VIETA_JUMP_POOL: tuple[dict, ...] = _vieta_jump_pool()


def _build_26_12(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """26.12 Vieta jumping: root flip -- shared wf surface, C2, ``descent_wf``.

    Chain families for (a^2+b^2)/(ab+1)=k, k=c^2, drawn from
    ``_VIETA_JUMP_POOL`` (c in 2..7): consecutive pairs (S_n,S_{n-1}) all
    satisfy the equation; flipping the quadratic root in a lands on
    (S_{n-1},S_{n-2}), a strictly smaller pair. Family and n varied per
    instance; every identity recomputed exactly (asserts below plus the
    import-time pool audit).
    """

    entry = rng.choice(_VIETA_JUMP_POOL)
    k = entry["k"]
    chain = entry["chain"]
    n = rng.randint(2, entry["max_n"])
    a, b, flipped = chain[n], chain[n - 1], chain[n - 2]
    assert flipped == k * b - a
    assert a * a + b * b == k * (a * b + 1)
    assert b * b + flipped * flipped == k * (flipped * b + 1)
    measure_before = a + b
    measure_after = b + flipped
    assert 0 <= measure_after < measure_before
    answer = f"({b},{flipped}) with measure {measure_before}->{measure_after}"
    steps = (
        _step(f"given: (a^2+b^2)/(a*b+1)=k; a={a}, b={b}, k={k}", "given"),
        _step("goal: flip(a)→ smaller pair", "goal"),
        _step("recognize: strategy=vieta_jumping", "recognize"),
        _step(f"claim: P0 = ({a},{b}) ⊨ eq(k={k})", "claim"),
        _step(
            f"derive_property: equation=a^2-{k}*b*a+(b^2-{k})=0 in a, from k*b={k * b} and b^2-k={b * b - k}",
            "derive_property",
        ),
        _step(f"jump: roots {a} and {flipped}; flip to a'={k}*b-a={flipped}; new pair ({b},{flipped})", "jump"),
        _step(f"verify_solution: ({b}^2+{flipped}^2)/({b}*{flipped}+1)={k}=k", "verify_solution"),
        _step("prove_leaf: L_WF descent_wf mu=sum; codomain=Nat", "prove_leaf"),
        _step(
            f"descent_step: parent=({a},{b}); child=({b},{flipped}); mu=sum; "
            f"measure_before={measure_before}; measure_after={measure_after}",
            "descent_step",
        ),
        _step("check: wf mu=sum; codomain=Nat; strict_decrease=true", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "For (a^2+b^2)/(ab+1)=k with (a,b)=({a},{b}), k={k}: flip the root in a and land on a smaller pair.",
            "Certify the Vieta root flip from ({a},{b}) to a strictly smaller pair, k={k}.",
            "Recompute the Vieta-jump measure drop starting at ({a},{b}), k={k}.",
            "Flip the quadratic root for the pair ({a},{b}) satisfying k={k}; certify the smaller pair.",
            "Given ({a},{b}) satisfying (a^2+b^2)/(ab+1)={k}, flip the root in a and verify the measure drops.",
            "How does flipping the quadratic root in a send ({a},{b}) (k={k}) to a strictly smaller pair?",
            "Perform the Vieta-jump root flip on ({a},{b}) for k={k}, and confirm the new pair is valid.",
            "Verify the flipped pair from ({a},{b}), k={k}, satisfies the equation with a smaller sum measure.",
        ),
        a=a,
        b=b,
        k=k,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _build_26_13(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """26.13 Vieta jumping: extremal minimality -- shared wf surface, C2, ``descent_wf``.

    Assume (a,b) with b>0 minimizes a+b among solutions of
    (a^2+b^2)/(ab+1)=k, k=c^2, drawn from ``_VIETA_JUMP_POOL`` (c in 2..7);
    the Vieta-jump flip produces (b,a') with a'>0 and a strictly smaller
    sum, contradicting minimality. n>=3 guarantees a'>0 (the terminal case
    n=2 flips to a'=0, which is the true minimum, not a contradiction) --
    recomputed exactly per instance (asserts below plus the import-time
    pool audit).
    """

    entry = rng.choice(_VIETA_JUMP_POOL)
    k = entry["k"]
    chain = entry["chain"]
    n = rng.randint(3, entry["max_n"])
    a, b, flipped = chain[n], chain[n - 1], chain[n - 2]
    assert flipped > 0
    assert flipped == k * b - a
    assert a * a + b * b == k * (a * b + 1)
    assert b * b + flipped * flipped == k * (flipped * b + 1)
    measure_before = a + b
    measure_after = b + flipped
    assert 0 <= measure_after < measure_before
    answer = f"({a},{b}) is not minimal"
    steps = (
        _step(f"given: (a^2+b^2)/(a*b+1)=k; a={a}, b={b}, k={k}", "given"),
        _step("goal: ⊥ min(a+b) via jump", "goal"),
        _step("recognize: strategy=vieta_jumping", "recognize"),
        _step(f"claim: H_min = min(a+b) at ({a},{b}), b>0", "claim"),
        _step(
            f"derive_property: equation=a^2-{k}*b*a+(b^2-{k})=0 in a, from k*b={k * b} and b^2-k={b * b - k}",
            "derive_property",
        ),
        _step(f"jump: roots {a} and {flipped}; flip to a'={k}*b-a={flipped}; new pair ({b},{flipped})", "jump"),
        _step(f"verify_solution: ({b}^2+{flipped}^2)/({b}*{flipped}+1)={k}=k", "verify_solution"),
        _step("prove_leaf: L_WF descent_wf mu=sum; codomain=Nat", "prove_leaf"),
        _step(
            f"descent_step: parent=({a},{b}); child=({b},{flipped}); mu=sum; "
            f"measure_before={measure_before}; measure_after={measure_after}",
            "descent_step",
        ),
        _step("check: wf mu=sum; codomain=Nat; strict_decrease=true", "check"),
        _step("check: contradiction_type=proof_of_negation; discharges=H_min", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Assume ({a},{b}) minimizes a+b among solutions with k={k}; refute minimality by a Vieta jump.",
            "Certify the extremal-minimality contradiction for the pair ({a},{b}), k={k}.",
            "Show ({a},{b}) is not the minimal solution pair for (a^2+b^2)/(ab+1)={k}.",
            "Vieta-jump extremal argument: contradict minimality of ({a},{b}) with k={k}.",
            "Why can't ({a},{b}) be the minimal-sum solution to (a^2+b^2)/(ab+1)={k}?",
            "Refute the assumed minimality of ({a},{b}) (k={k}) by producing a strictly smaller solution.",
            "Flip the root of the assumed-minimal pair ({a},{b}), k={k}, and contradict its minimality.",
            "Derive a smaller solution pair than ({a},{b}) for k={k}, refuting the extremal assumption.",
        ),
        a=a,
        b=b,
        k=k,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _build_26_14(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """26.14 composite descent capstone -- CERTIFIES-TODAY, honest C2, ``descent_wf``.

    A single wf leaf (parent=composite m, child=its smallest prime factor) is
    proved and cited by ``verified_by:``; the ``descent_wf`` oracle independently
    recomputes the measure drop and binds ``certifies_leaf=L_WF``. m varied per
    instance.

    Honest-tier reclassification (2026-07-20, maintainer honest-C3 policy): this is a
    GENUINELY SINGLE-LEAF descent (one wf measure), exactly like 26.5/26.8/26.9
    (all honest C2). C3 requires >=2 independently-recomputed leaves, and there
    is no honest second descent leaf here -- the whole termination follows from
    the one strictly-decreasing measure. The ``lemma:``+``depends_on:``+
    ``assemble:`` liturgy (which tripped ``_requires_proof_assembly_level`` into
    an unreachable C3: a single external leaf is C2 under ``_genuine_leaf_ids``)
    is dropped; the ``prove_leaf: L_WF descent_wf`` + ``check: wf`` +
    ``verified_by`` lines still make the ``descent_wf`` oracle bind and
    independently certify the leaf at honest C2. Documented reclassification, not
    a regression. The 10x answer channel now carries the computed descent step.
    """

    # Composite by construction (product of two integers >=2), so the
    # smallest prime factor is always a proper divisor -- never rely on
    # "randint then nudge" for primality, since primes are not evenly
    # spaced (e.g. 11+2=13 is still prime).
    prime_factor = rng.choice(_MIN_CE_PRIMES)
    multiplier = rng.randint(2, 40)
    m = prime_factor * multiplier
    a = _smallest_prime_factor(m)
    assert 1 < a < m
    answer = f"{m}->{a}"
    steps = (
        _step(f"given: preconditions={{P0}}; states={m} and {a}; target=termination", "given"),
        _step("goal: termination via wf(spf)", "goal"),
        _step("recognize: strategy=infinite_descent", "recognize"),
        _step("claim: P0 = states∈ℤ", "claim"),
        _step(f"lemma: L_WF = spf({m})={a} : μ↓∈ℕ", "lemma"),
        _step("prove_leaf: L_WF descent_wf mu=value; codomain=Nat", "prove_leaf"),
        _step(f"descent_step: parent={m}; child={a}; mu=value; measure_before={m}; measure_after={a}", "descent_step"),
        _step("check: wf mu=value; codomain=Nat; strict_decrease=true", "check"),
        _step("verified_by: L_WF <- descent_wf", "verified_by"),
        _step(f"check: single wf leaf {m}->{a} certified; strict_decrease=true", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Assemble the termination proof from the wf leaf: composite {m} jumps to its factor {a}.",
            "Certify and assemble the descent capstone for {m}->{a} (smallest prime factor).",
            "Build the wf leaf for {m}->{a} and assemble it into the termination target.",
            "Close the composite-descent capstone: {m} descends to its smallest prime factor {a}.",
            "Why does the jump from composite {m} to its smallest prime factor {a} certify termination?",
            "Prove and assemble the wf leaf witnessing {m}->{a} as a strictly decreasing descent step.",
            "Bind the {m}->{a} measure drop into the composite-descent capstone assembly.",
            "Certify termination of the descent from {m} to its smallest prime factor {a}.",
        ),
        m=m,
        a=a,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


# ---------------------------------------------------------------------------
# Stage 27 -- GEO
# ---------------------------------------------------------------------------


def _geo_problem(
    *,
    surface: str,
    checks: list[dict[str, object]],
    answer: str,
    leaf: str,
    family: str,
    substage: str,
    strategy: str,
    goal: str,
    title_templates: tuple[str, ...],
    rng: random.Random,
    spec: _Spec,
    problem_type: str,
    eval_steps: tuple[str, ...] = (),
) -> Problem:
    data = {
        "check_id": "verified_geometry_predicates",
        "family": family,
        "substage": substage,
        "answer": answer,
        "certifies_leaf": leaf,
        "surface": surface,
        "checks": checks,
    }
    encoded = _payload(data)
    # ``eval_steps`` surface the discriminating integer/rational recompute (power
    # of a point, angular defect, tangency discriminant, cross-ratio value) ON
    # the trace so the verdict is visibly derived, not just marker-verified.
    eval_lines = tuple(_step(f"eval: {content}", "eval") for content in eval_steps)
    steps = (
        _step(f"given: {surface}", "given"),
        _step(f"goal: {goal}", "goal"),
        _step(f"recognize: strategy={strategy}", "recognize"),
        _step("claim: P0 = coords ∈ ℤ²", "claim"),
        _step(f"prove_leaf: {leaf}", "prove_leaf"),  # family tag dropped 2026-09-04 (verdict leak + generator name)
        # Payload travels OFF-trace on ``Problem.cert_payload``; the trace keeps
        # only a symbolic recompute marker so no base64 blob reaches the target.
        _step(f"check: recompute {leaf}", "check"),
        *eval_lines,
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(rng, title_templates, surface=surface)
    return _problem(
        question=question, steps=steps, answer=answer, spec=spec, problem_type=problem_type,
        cert_payload=encoded,
    )


def _build_27_5(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """27.5 directed-angle concyclicity criterion -- NEW-OP, C2, DECIDE (yes/no).

    Base config = rectangle A,B,C,D (always cyclic; a diagonal is a diameter),
    half-width r and half-height h varied per instance. With probability ½ the
    instance stays the rectangle (concyclic); otherwise ONE vertex is nudged so
    the four points are genuinely non-concyclic while A,B,C stay non-collinear
    and every directed-angle direction vector stays nonzero. The concyclicity
    criterion dang(CA,CB)=dang(DA,DB) then holds iff the points are concyclic,
    so ``concyclic_det`` and ``directed_angle_eq`` agree on the same bit.

    Answer channel = the RECOMPUTED verdict `concyclic(A,B,C,D)` /
    `not_concyclic(A,B,C,D)` (2026-07-23 diversity fix: was a constant-answer
    *certify-holds* lane collapsing the 10×-weighted answer token to one
    string). Now a real bit -- concyclic_det/directed_angle_eq carry the true
    `expected`, the binder recomputes the verdict from them, and corrupting the
    answer or any check refutes (0 accept-leak). Signal lives in the trace AND
    the balanced verdict.
    """

    r = rng.randint(1, 9)
    h = rng.randint(1, 9)
    four = [[0, 0], [2 * r, 0], [2 * r, 2 * h], [0, 2 * h]]

    is_concyclic = rng.random() < 0.5
    if not is_concyclic:
        idx = rng.randrange(4)
        base = four[idx]
        while True:
            dx = rng.choice([-3, -2, -1, 1, 2, 3])
            dy = rng.choice([-3, -2, -1, 1, 2, 3])
            moved = [base[0] + dx, base[1] + dy]
            trial = [p[:] for p in four]
            trial[idx] = moved
            if len({tuple(p) for p in trial}) != 4:
                continue
            ta, tb, tc, td = trial
            if _det(ta, tb, tc) == 0:  # det_zero check requires A,B,C non-collinear
                continue
            # directed-angle direction vectors must be nonzero
            if _vec(tc, ta) == [0, 0] or _vec(tc, tb) == [0, 0]:
                continue
            if _vec(td, ta) == [0, 0] or _vec(td, tb) == [0, 0]:
                continue
            if _concyclic(trial):  # landed back concyclic -- reject
                continue
            four = trial
            break

    a, b, c, d = four
    concyclic = _concyclic([a, b, c, d])
    assert concyclic is is_concyclic
    assert _det(a, b, c) != 0
    u1, v1 = _vec(c, a), _vec(c, b)
    u2, v2 = _vec(d, a), _vec(d, b)
    dang_eq = _directed_angle_eq(u1, v1, u2, v2)
    assert dang_eq is concyclic  # the criterion IS the concyclicity bit
    c1, d1 = _cross(u1, v1), _dot(u1, v1)  # tan∠(CA,CB) = c1/d1
    c2, d2 = _cross(u2, v2), _dot(u2, v2)  # tan∠(DA,DB) = c2/d2
    defect_num = c1 * d2 - c2 * d1  # numerator of tan(Δ∠); 0 ⟺ Δ∠=0 mod π ⟺ concyclic
    surface = f"A={a}, B={b}, C={c}, D={d}"
    checks = [
        {"op": "concyclic_det", "a": a, "b": b, "c": c, "d": d, "expected": concyclic},
        {"op": "det_zero", "a": a, "b": b, "c": c, "expected": False},
        {"op": "directed_angle_eq", "u1": u1, "v1": v1, "u2": u2, "v2": v2, "expected": dang_eq},
    ]
    answer = "concyclic(A,B,C,D)" if concyclic else "not_concyclic(A,B,C,D)"
    goal = (
        "decide concyclic(A,B,C,D) via the directed-angle concyclicity criterion dang(CA,CB)=dang(DA,DB)"
    )
    eval_steps = (
        f"tan∠(CA,CB)={c1}/{d1}; tan∠(DA,DB)={c2}/{d2}",
        f"Δ∠_num=({c1})·({d2})−({c2})·({d1})={defect_num}; =0⟺Δ∠≡0 mod π⟺concyclic",
    )
    return _geo_problem(
        surface=surface,
        checks=checks,
        answer=answer,
        leaf="L_geo",
        family="geo_concyclic_angle_27_5",
        substage=spec.stage,
        strategy="geometry_leaf_verification",
        goal=goal,
        eval_steps=eval_steps,
        title_templates=(
            "Decide concyclic(A,B,C,D) via dang(CA,CB)=dang(DA,DB) for {surface}.",
            "Given {surface}, decide concyclicity through the directed angles and the determinant leaf.",
            "Use the directed-angle criterion to decide concyclic(A,B,C,D): {surface}.",
            "Close the concyclicity leaf (determinant + directed angle) for {surface}.",
            "Does dang(CA,CB)=dang(DA,DB) hold for {surface}? Decide concyclic(A,B,C,D).",
            "Are A, B, C, D concyclic in {surface}? Decide via the directed-angle criterion.",
            "Discharge both the determinant and directed-angle checks deciding concyclic(A,B,C,D) for {surface}.",
            "Recompute the directed-angle concyclicity criterion for {surface} and decide.",
        ),
        rng=rng,
        spec=spec,
        problem_type=selected,
    )


def _build_27_10(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """27.10 Ceva / Menelaus signed ratio -- NEW-OP, C2, ``ratio_product_one``.

    Telescoping construction ratios=[[p,q],[q,r],[sign*r,p]]: numerator
    product = sign*p*q*r = sign * denominator product for ANY nonzero
    p,q,r -- exact for every instance. sign=+1 (Ceva, concurrent cevians) or
    sign=-1 (Menelaus, a transversal) chosen per instance.
    """

    p = rng.choice([v for v in range(-9, 10) if v != 0])
    q = rng.choice([v for v in range(-9, 10) if v != 0])
    r = rng.choice([v for v in range(-9, 10) if v != 0])
    is_ceva = rng.choice((True, False))
    sign = 1 if is_ceva else -1
    third = r if is_ceva else -r
    ratios = [[p, q], [q, r], [third, p]]
    numerator_product = p * q * third
    denominator_product = q * r * p
    assert numerator_product == sign * denominator_product
    theorem = "ceva" if is_ceva else "menelaus"
    surface = f"ratios=({p}/{q}), ({q}/{r}), ({third}/{p})"
    checks = [
        {"op": "ratio_product_one", "ratios": ratios, "sign": sign, "expected": True},
    ]
    answer = f"signed ratio product = {sign}"
    return _geo_problem(
        surface=surface,
        checks=checks,
        answer=answer,
        leaf="L_cev",
        family=f"geo_{theorem}_27_10",
        substage=spec.stage,
        strategy="geometry_leaf_verification",
        goal=f"certify {theorem} ratio_product={sign}",
        title_templates=(
            "Certify the " + theorem + " signed ratio product for {surface}.",
            "Given the signed ratios {surface}, close the " + theorem + " product leaf.",
            "Recompute the " + theorem + " product identity: {surface}.",
            "Verify the signed ratio product for {surface} (" + theorem + ").",
        ),
        rng=rng,
        spec=spec,
        problem_type=selected,
    )


def _divisors(n: int) -> list[int]:
    return [d for d in range(1, n + 1) if n % d == 0]


def _reduced_cross_ratio(t1: int, t2: int, t3: int, t4: int) -> tuple[int, int]:
    """Cross-ratio (t1,t2;t3,t4) as a reduced [num, den] with den > 0.

    Mirrored EXACTLY by the ``_b_27_13`` binder; keep the two in lockstep.
    """

    num = (t1 - t3) * (t2 - t4)
    den = (t1 - t4) * (t2 - t3)
    g = math.gcd(abs(num), abs(den)) or 1
    num, den = num // g, den // g
    if den < 0:
        num, den = -num, -den
    return num, den


def _fmt_ratio(num: int, den: int) -> str:
    return str(num) if den == 1 else f"{num}/{den}"


def _build_27_13(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """27.13 cross-ratio / harmonic -- NEW-OP, C2, ``cross_ratio_eq``, VALUE task.

    Four collinear parameters t1..t4; the deliverable is the RECOMPUTED cross
    ratio (t1,t2;t3,t4) as a reduced rational. With probability ½ we use the
    symmetric harmonic construction t1=-a,t2=a,t3=d,t4=a²/d (value −1 exactly,
    for any divisor d of a²); otherwise four distinct random parameters give a
    spread of non-harmonic values. Harmonic is then the special case value=−1.

    Answer channel = the RECOMPUTED cross-ratio value (2026-07-23 diversity fix:
    was the constant string "harmonic conjugate certified" -- a collapsed
    certify-holds lane). Now a rich value target (distinct≫2): ``cross_ratio_eq``
    carries the reduced ``equals=[num,den]`` with expected=True, the binder
    recomputes the same reduced value from t (corrupting the answer refutes), and
    the numerator/denominator products are surfaced on-trace.
    """

    is_harmonic = rng.random() < 0.5
    if is_harmonic:
        a = rng.randint(2, 9)
        square = a * a
        candidates = [
            d for d in _divisors(square) if d != a and (square // d) != a and d != square // d
        ]
        d = rng.choice(candidates) if candidates else 1
        t1, t2, t3, t4 = -a, a, d, square // d
    else:
        while True:
            t1, t2, t3, t4 = rng.sample(range(-9, 10), 4)
            if (t1 - t4) * (t2 - t3) == 0:  # cross-ratio denominator must be nonzero
                continue
            num, den = _reduced_cross_ratio(t1, t2, t3, t4)
            if (num, den) == (-1, 1):  # accidental harmonic -> keep classes clean
                continue
            break

    parameters = [t1, t2, t3, t4]
    assert len(set(parameters)) == 4
    num, den = _reduced_cross_ratio(t1, t2, t3, t4)
    cr_str = _fmt_ratio(num, den)
    is_harm = (num, den) == (-1, 1)
    raw_num = (t1 - t3) * (t2 - t4)
    raw_den = (t1 - t4) * (t2 - t3)
    surface = f"t=({t1},{t2},{t3},{t4})"
    checks = [
        {"op": "cross_ratio_eq", "t": parameters, "equals": [num, den], "expected": True},
    ]
    answer = f"(t1,t2;t3,t4)={cr_str}"
    eval_steps = (
        f"(t1−t3)(t2−t4)=({t1 - t3})·({t2 - t4})={raw_num}",
        f"(t1−t4)(t2−t3)=({t1 - t4})·({t2 - t3})={raw_den}",
        f"(t1,t2;t3,t4)={raw_num}/{raw_den}={cr_str}"
        + ("; =−1⟺harmonic" if is_harm else "; ≠−1⟹not harmonic"),
    )
    return _geo_problem(
        surface=surface,
        checks=checks,
        answer=answer,
        leaf="L_harm",
        family="geo_harmonic_27_13",
        substage=spec.stage,
        strategy="geometry_leaf_verification",
        goal="compute the cross-ratio (t1,t2;t3,t4); harmonic ⟺ −1",
        eval_steps=eval_steps,
        title_templates=(
            "Compute the cross-ratio (t1,t2;t3,t4) for {surface}.",
            "Given four collinear parameters {surface}, evaluate (t1,t2;t3,t4).",
            "Recompute the cross-ratio for {surface}; is it harmonic?",
            "Close the cross-ratio leaf for {surface}.",
            "Evaluate the cross-ratio (t1,t2;t3,t4) for the parameters {surface}.",
            "Do the four collinear parameters {surface} form a harmonic conjugate? Compute the cross-ratio.",
            "Discharge the cross-ratio leaf for {surface}.",
            "Recompute, from the parameters {surface}, the value of the cross-ratio.",
        ),
        rng=rng,
        spec=spec,
        problem_type=selected,
    )


# The primitive directions (a, b) with |a|, |b| ≤ 3, one per line direction
# (b > 0, or b = 0 and a > 0): 27.14's lines take every slope, not one.
_PRIMITIVE_DIRECTIONS_27_14 = tuple(
    (a, b)
    for a in range(-3, 4)
    for b in range(0, 4)
    if (b > 0 or a > 0) and math.gcd(a, b) == 1
)


def _build_27_14(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """27.14 line-circle position -- NEW-OP, C2, ``tangent_line_circle``, DECIDE 3-way.

    A general line (repair queue D-72, 2026-10-05: every draw was horizontal,
    so the verdict could be read off the y-coordinates). Pick a primitive
    direction d=(a,b) with |a|,|b|≤3 (16 directions, one of them horizontal)
    and its normal n=(−b,a). The foot of the perpendicular from the centre O
    is F=O+t·n, so the line's distance² to O is t²·|n|² = t²(a²+b²), an
    integer. The marked points are p=F+j·d and q=p+m·d (m≥1). The circle's
    radius² against that distance² decides the position, exactly in integers,
    via the discriminant Δ = cross(q−p,O−p)² − radius²·|q−p|²
    (= m²|d|²(t²|d|² − radius²)):
      Δ = 0  → tangent (one point)
      Δ < 0  → secant  (radius² > distance², two points)
      Δ > 0  → disjoint (radius² < distance², no point)

    Answer channel = the RECOMPUTED position verdict tangent/secant/disjoint
    (2026-07-23 diversity fix: was the constant string "tangent" -- a collapsed
    certify-holds lane). ``tangent_line_circle`` carries expected=(Δ==0); the
    binder recomputes the full 3-way category directly from p,q,center,radius²
    (corrupting the answer refutes), and Δ is surfaced on-trace.
    """

    cx = rng.randint(-10, 10)
    cy = rng.randint(-10, 10)
    a, b = rng.choice(_PRIMITIVE_DIRECTIONS_27_14)
    kind = rng.choice(("tangent", "secant", "disjoint"))
    t = rng.choice((-1, 1)) * (rng.randint(2, 3) if kind == "disjoint" else rng.randint(1, 3))
    dist2 = t * t * (a * a + b * b)
    if kind == "tangent":
        radius2 = dist2
    elif kind == "secant":
        radius2 = dist2 + rng.randint(1, 20)
    else:  # disjoint: radius strictly inside the distance -> line misses circle
        radius2 = rng.randint(1, dist2 - 1)
    j = rng.randint(-3, 3)
    m = rng.randint(1, 3)
    p = [cx - t * b + j * a, cy + t * a + j * b]
    q = [p[0] + m * a, p[1] + m * b]
    center = [cx, cy]
    direction = _vec(p, q)
    offset = _vec(p, center)
    lhs = _cross(direction, offset) ** 2
    rhs = radius2 * _dot(direction, direction)
    delta = lhs - rhs
    is_tangent = delta == 0
    assert lhs == m * m * (a * a + b * b) * dist2
    assert (kind == "tangent") is is_tangent
    assert (kind == "secant") is (delta < 0)
    assert (kind == "disjoint") is (delta > 0)
    surface = f"p={p}, q={q}, center={center}, r²={radius2}"
    checks = [
        {"op": "tangent_line_circle", "p": p, "q": q, "center": center, "radius2": radius2, "expected": is_tangent},
    ]
    answer = kind
    eval_steps = (
        f"cross(q−p,O−p)²={lhs}; r²·|q−p|²={rhs}",
        f"Δ=lhs−rhs={delta}; =0 tangent, <0 secant, >0 disjoint",
    )
    return _geo_problem(
        surface=surface,
        checks=checks,
        answer=answer,
        leaf="L_tan",
        family="geo_tangent_27_14",
        substage=spec.stage,
        strategy="geometry_leaf_verification",
        goal="decide the line-circle position (tangent/secant/disjoint) via Δ=cross²−r²|dir|²",
        eval_steps=eval_steps,
        title_templates=(
            "Decide the line-circle position for {surface}.",
            "Classify the line through {surface} against the circle: tangent, secant, or disjoint?",
            "Close the line-circle position leaf (exact integer criterion) for {surface}.",
            "Is the line through {surface} tangent, secant, or disjoint to the circle?",
            "How many times does the line through {surface} meet the circle?",
            "Evaluate the discriminant to decide the line-circle position: {surface}.",
            "Discharge the line-circle position leaf for {surface}.",
            "Recompute Δ=cross(q-p,center-p)²−r²·|q-p|² to classify the line through {surface}.",
        ),
        rng=rng,
        spec=spec,
        problem_type=selected,
    )


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

_SPECS: tuple[_Spec, ...] = (
    _Spec("26.1", "descent_least_26_1", "DescentLeastGenerator", "Well-Ordering & Least Element", Domain.NUMBER_THEORY, ("core",), _build_26_1),
    _Spec("26.2", "descent_weak_induction_26_2", "DescentWeakInductionGenerator", "Weak Induction Skeleton", Domain.NUMBER_THEORY, ("core",), _build_26_2),
    _Spec("26.3", "descent_strong_induction_26_3", "DescentStrongInductionGenerator", "Strong Induction Skeleton", Domain.NUMBER_THEORY, ("core",), _build_26_3),
    _Spec("26.6", "descent_invariant_26_6", "DescentInvariantGenerator", "Invariant Impossibility", Domain.NUMBER_THEORY, ("core",), _build_26_6),
    _Spec("26.7", "descent_extremal_26_7", "DescentExtremalGenerator", "Extremal Principle", Domain.NUMBER_THEORY, ("core",), _build_26_7),
    _Spec("26.8", "descent_minimal_counterexample_26_8", "DescentMinimalCounterexampleGenerator", "Minimal Counterexample Construction", Domain.NUMBER_THEORY, ("core",), _build_26_8),
    _Spec("26.10", "descent_fermat_worked_26_10", "DescentFermatWorkedGenerator", "Fermat Descent Preconditions & Failure Modes", Domain.NUMBER_THEORY, ("coprime_descent", "square_multiplier_reject", "zero_measure_reject"), _build_26_10),
    _Spec("26.11", "descent_vieta_formulas_26_11", "DescentVietaFormulasGenerator", "Vieta Formulas Atom", Domain.NUMBER_THEORY, ("integral_root_gate",), _build_26_11),
    _Spec("26.12", "descent_vieta_jump_flip_26_12", "DescentVietaJumpFlipGenerator", "Vieta Jumping: Root Flip", Domain.NUMBER_THEORY, ("core",), _build_26_12),
    _Spec("26.13", "descent_vieta_jump_extremal_26_13", "DescentVietaJumpExtremalGenerator", "Vieta Jumping: Extremal Minimality", Domain.NUMBER_THEORY, ("core",), _build_26_13),
    _Spec("26.14", "descent_composite_capstone_26_14", "DescentCompositeCapstoneGenerator", "Composite Descent Capstone", Domain.NUMBER_THEORY, ("core",), _build_26_14),
    _Spec("27.5", "geo_concyclic_27_5", "GeoConcyclicGenerator", "Directed-Angle Concyclicity Criterion", Domain.GEOMETRY, ("core",), _build_27_5),
    _Spec("27.10", "geo_ceva_menelaus_27_10", "GeoCevaMenelausGenerator", "Ceva / Menelaus Signed Ratio", Domain.GEOMETRY, ("core",), _build_27_10),
    _Spec("27.13", "geo_cross_ratio_27_13", "GeoCrossRatioGenerator", "Harmonic / Cross-Ratio", Domain.GEOMETRY, ("core",), _build_27_13),
    _Spec("27.14", "geo_tangent_27_14", "GeoTangentGenerator", "Tangency", Domain.GEOMETRY, ("core",), _build_27_14),
)

for _spec in _SPECS:
    _register(_spec)
