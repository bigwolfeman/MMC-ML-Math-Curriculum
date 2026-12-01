"""Stage 24-27 proof-machinery generators (ATOMS / REFUTE / DESCENT / GEO).

This module implements the FIRST batch of proof-machinery substages that
certify against oracles that exist TODAY (per
``.agents/notes/archived/ai-notes/07-10-2026/Stage-25-28-Proof-Design/TRACES.md``): 24=ATOMS,
25=REFUTE, 26=DESCENT, 27=GEO. Every generator here emits the exact
colon-DSL trace surface its oracle recomputes, with real per-instance
variation (numbers, residues, primes, points) driven by a seeded rng and
deterministic shape selection -- never a single replayed fixed trace.

Architecture mirrors ``olympiad_capstone.py``: a frozen ``_Spec`` describes
each substage, ``_ProofBase`` is the thin ``ProblemGenerator`` shim that
dispatches to a dedicated builder function per substage, and ``_register``
wires each spec into ``GeneratorRegistry``.

Every generator here is gated by
``scripts/certify_stage_samples.py --stage <id> --expect <Clevel>`` before
being considered shipped -- see the stage docstrings below for the oracle
each one targets.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Callable, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry

__all__: list[str] = []


# Canonical symbolic verdict for descent impossibility lanes (25.13, 26.9).
# Replaces the old 4-word English constant "no positive integer solutions",
# which tripped the trace/answer prose gate. This is an oracle-pinned verdict
# ANSWER, not arbitrary collapse: the nt_symbolic_descent oracle in
# certification/oracles/number_theory.py matches this exact string (it accepts
# both this canonical form and the legacy English one for backward compat).
# ∄ = "does not exist", ℤ⁺ = positive integers.
NO_POSITIVE_INTEGER_SOLUTION = "∄ ℤ⁺ solution"


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=operation)


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


def _is_prime(value: int) -> bool:
    if value < 2:
        return False
    i = 2
    while i * i <= value:
        if value % i == 0:
            return False
        i += 1
    return True


def _smallest_prime_factor(n: int) -> int:
    if n % 2 == 0:
        return 2
    i = 3
    while i * i <= n:
        if n % i == 0:
            return i
        i += 2
    return n


def _largest_proper_divisor(n: int) -> int:
    """Largest divisor of ``n`` strictly less than ``n`` (n > 1)."""

    spf = _smallest_prime_factor(n)
    return n // spf


def _braces(items: object) -> str:
    return "{" + ",".join(str(item) for item in items) + "}"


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
        rng = kwargs.get("_rng", random)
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
# Stage 24 -- ATOMS (formal proof-state atoms)
# ---------------------------------------------------------------------------


def _build_24_1(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """24.1 normalize -- CERTIFIES-TODAY, C2, formal_state `normalize:` schema.

    Family: for any k>=2, k|n implies n^2==0 mod k^2 (true for every k since
    n=k*m => n^2=k^2*m^2). The modulus k is varied per instance; the oracle
    only checks the `normalize:` schema shape, so correctness is guaranteed
    by construction rather than externally recomputed.
    """

    k = rng.randint(2, 12)
    k2 = k * k
    answer = f"n^2 mod {k2}==0"
    steps = (
        _step(f'given: statement="k|n implies n^2==0 mod k^2"; domain=Int; k={k}', "given"),
        _step("goal: atoms(statement); ¬prove", "goal"),
        _step("recognize: strategy=givens_goal_normalization", "recognize"),
        _step("normalize: vars={n:Int}; hypotheses={H1,H2}; target=T1", "normalize"),
        _step("claim: H1 = n is an integer", "claim"),
        _step(f"claim: H2 = n mod {k} == 0", "claim"),
        _step(f"claim: T1 = n^2 mod {k2} == 0", "claim"),
        _step(f"check: normalize schema complete; vars={{n}} hypotheses={{H1,H2}} target=T1; k={k}", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Normalize this statement into typed proof-state atoms: an integer n divisible by {k} has n^2 divisible by {k2}.",
            "Convert the divisibility claim (k={k}) into named proof-state atoms without proving it.",
            "Emit typed vars/hypotheses/target atoms for: k={k} divides n implies n^2 is divisible by {k2}.",
            "Produce the normalized proof state for the k={k} divisibility fact; do not prove the target.",
            "Reduce the claim '{k} divides n implies {k2} divides n^2' to typed proof-state atoms; do not prove it.",
            "Lay out the vars, hypotheses, and target atom for: if {k} divides n then {k2} divides n^2.",
            "Restate as a normalized proof state (no proof): n divisible by {k} forces n^2 divisible by {k2}.",
            "Give the typed atom decomposition of the k={k} divisibility statement, with target n^2 divisible by {k2}.",
        ),
        k=k,
        k2=k2,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _build_24_2(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """24.2 claim extraction -- GATE-EXT (now open), C2, formal_state claim schema.

    Instance: concrete a,b with a^2+b^2>=2ab, derived from (a-b)^2>=0. Every
    numeric claim is recomputed so the chain is literally true, not just
    schema-shaped.
    """

    a = rng.randint(2, 40)
    b = rng.randint(2, 40)
    diff2 = (a - b) ** 2
    expand = a * a - 2 * a * b + b * b
    assert diff2 == expand
    sum_sq = a * a + b * b
    two_ab = 2 * a * b
    answer = f"{sum_sq}>={two_ab}"
    steps = (
        _step(f'given: statement="a={a}, b={b} real imply a^2+b^2>=2ab"; domain=Real', "given"),
        _step("goal: claims(atoms); ¬prove", "goal"),
        _step("recognize: strategy=claim_extraction", "recognize"),
        _step(f"claim: C1 = a={a}, b={b} are real numbers", "claim"),
        _step(f"claim: C2 = (a-b)^2=({a}-{b})^2={diff2} >= 0", "claim"),
        _step(f"claim: C3 = (a-b)^2=a^2-2ab+b^2={expand}", "claim"),
        _step(f"claim: C4 = a^2+b^2={sum_sq} >= 2ab={two_ab}", "claim"),
        _step("check: claims cover {C1,C2,C3,C4}; ¬prove", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Extract the named claim atoms needed to prove {a}^2+{b}^2>=2*{a}*{b}. Do not prove them.",
            "List the claim atoms (not the proof) for a={a}, b={b} real: a^2+b^2>=2ab.",
            "Declare every claim atom used to reach a^2+b^2>=2ab for a={a}, b={b}, without proving it.",
            "Audit the claim coverage for the inequality a^2+b^2>=2ab at a={a}, b={b}.",
            "Name each claim atom this inequality needs, without supplying its proof: a={a}, b={b}, a^2+b^2>=2ab.",
            "Before proving anything, itemize the claims required for a^2+b^2>=2ab with a={a}, b={b}.",
            "What claim atoms must be declared to reach a^2+b^2>=2ab, given a={a} and b={b}?",
            "Break {a}^2+{b}^2>=2*{a}*{b} into its constituent claim atoms; leave the proof for later.",
        ),
        a=a,
        b=b,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _build_24_3(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """24.3 dependency edges -- GATE-EXT (now open), C2, formal_state dep schema.

    Same k|n => n^2==0 mod k^2 family as 24.1, now with an explicit
    depends_on: DAG so the dependency-schema checker has an edge to verify.
    """

    k = rng.randint(2, 12)
    k2 = k * k
    answer = f"n^2={k2}*m^2"
    steps = (
        _step(f'given: statement="k|n implies n^2==0 mod k^2"; domain=Int; k={k}', "given"),
        _step("goal: dependency edges {H1,H2}→T1", "goal"),
        _step("recognize: strategy=lemma_dependency_graph", "recognize"),
        _step("normalize: vars={n:Int}; hypotheses={H1,H2}; target=T1", "normalize"),
        _step("claim: H1 = n is an integer", "claim"),
        _step(f"claim: H2 = n mod {k} == 0", "claim"),
        _step(f"claim: T1 = n^2 mod {k2} == 0", "claim"),
        _step(f"lemma: L1 substitution n={k}*m expands n^2 to {k2}*m^2", "lemma"),
        _step("depends_on: L1 <- {H2}", "depends_on"),
        _step("depends_on: T1 <- {H1,L1}", "depends_on"),
        _step("check: dependency: acyclic; edges cite atoms", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Declare the dependency edges for the k={k} divisibility fact (k|n implies n^2 divisible by {k2}).",
            "Build the dependency DAG linking H1,H2 to T1 for the k={k} case.",
            "Record which atoms the target n^2==0 mod {k2} depends on, for k={k}.",
            "Certify the dependency graph for the k={k} substitution proof.",
            "For k={k}, wire up the dependency edges connecting H1 and H2 to the target T1.",
            "Show how the hypotheses feed the lemma and the target for k={k}, as an explicit dependency graph.",
            "Which atoms does n^2==0 mod {k2} depend on, and through what edges, when k={k}?",
            "Trace the dependency structure from H1,H2 through L1 to T1 for the k={k} instance.",
        ),
        k=k,
        k2=k2,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _disjunction_case_pool() -> tuple[dict, ...]:
    """TRUE ``for all integers n`` statements provable by ONE exhaustive residue
    case split mod m. Three families, every case line recomputed and asserted
    at import (the C3 certificate for 24.6 is structural, so pool truth is
    guaranteed here, not by the oracle):

    * Fermat: n^p == n mod p for prime p -- each residue satisfies r^p == r.
    * Power image: n^k mod m lands in S, with S computed as the EXACT image
      {r^k mod m : r in 0..m-1}; n==r mod m forces n^k==r^k mod m, so
      membership in the image is true for every integer n. Only nontrivial
      images (some residue missed) are kept.
    * Consecutive products: n(n+1) == 0 mod 2 and n(n+1)(n+2) == 0 mod 6;
      each residue's product value is recomputed and asserted == 0 mod m.
    """

    pool: list[dict] = []
    for p in (2, 3, 5, 7):
        assert _is_prime(p)
        cases = []
        for r in range(p):
            pow_val = r ** p
            assert pow_val % p == r, "Fermat's little theorem: r^p == r mod p for prime p"
            cases.append(f"case: n=={r} mod {p} -> n^{p}=={r}^{p}=={pow_val}=={r} mod {p}")
        pool.append({
            "modulus": p,
            "target": f"n^{p} mod {p} == n mod {p}",
            "claim": f"n^{p}==n mod {p}",
            "cases": tuple(cases),
        })
    for k, m in ((2, 3), (2, 4), (2, 5), (2, 8), (3, 7), (3, 9), (4, 5), (4, 8)):
        image = sorted({(r ** k) % m for r in range(m)})
        assert len(image) < m, "power image must miss a residue, else the claim is vacuous"
        cases = []
        for r in range(m):
            value = r ** k
            reduced = value % m
            assert reduced in image
            cases.append(f"case: n=={r} mod {m} -> n^{k}=={r}^{k}=={value}=={reduced} mod {m}")
        image_braces = _braces(image)
        pool.append({
            "modulus": m,
            "target": f"n^{k} mod {m} in {image_braces}",
            "claim": f"n^{k} mod {m} in {image_braces}",
            "cases": tuple(cases),
        })
    for m, expr, offsets in ((2, "n(n+1)", (0, 1)), (6, "n(n+1)(n+2)", (0, 1, 2))):
        cases = []
        for r in range(m):
            factors = [r + offset for offset in offsets]
            value = 1
            for factor in factors:
                value *= factor
            assert value % m == 0, "consecutive-product residue value must vanish mod m"
            factor_text = "*".join(str(factor) for factor in factors)
            cases.append(f"case: n=={r} mod {m} -> {expr}=={factor_text}=={value}=={value % m} mod {m}")
        pool.append({
            "modulus": m,
            "target": f"{expr} mod {m} == 0",
            "claim": f"{m} | {expr}",
            "cases": tuple(cases),
        })
    return tuple(pool)


_DISJUNCTION_CASE_POOL: tuple[dict, ...] = _disjunction_case_pool()


def _build_24_6(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """24.6 disjunction cases -- CERTIFIES-TODAY, honest C2, modular_branch_exhaustive solver.

    The statement is drawn from ``_DISJUNCTION_CASE_POOL`` (Fermat n^p==n,
    power-image membership, consecutive-product divisibility), each proved by
    the SAME exhaustive residue case split DSL; only the modulus, target and
    recomputed case arithmetic vary. Every pool entry is asserted true at
    import.

    Honest-tier reclassification (2026-07-20, maintainer honest-C3 policy): 24.6 is
    a GENUINELY SINGLE-LEAF proof -- one exhaustive residue case split covers
    every integer. C3 requires >=2 independently-recomputed leaves (that is
    24.14's job: two coprime-modulus branch leaves glued at assembly). Forcing
    the ``lemma:``+``depends_on:``+``assemble:`` liturgy onto this single case
    split only tripped ``_requires_proof_assembly_level`` into demanding a C3
    it cannot honestly reach (one branch leaf => C2 under ``_genuine_leaf_ids``).
    The liturgy is dropped and the strategy key is the plain
    ``case_proof_skeleton``; the single exhaustive coverage is still
    independently certified by the ``modular_branch_exhaustive`` z3 obligation
    fired off the ``branch_exhaustive:`` line, which grants an honest C2. The
    10x-weighted answer channel now carries the certified target claim (varies
    across the pool) instead of a constant status string.
    """

    entry = rng.choice(_DISJUNCTION_CASE_POOL)
    m = entry["modulus"]
    residues_set = _braces(range(m))
    case_lines = tuple(_step(text, "case") for text in entry["cases"])
    answer = entry["claim"]
    steps = (
        _step(f"given: preconditions={{P0}}; P0: n integer; target={entry['target']}", "given"),
        _step(f"goal: cover(mod {m}); close(target)", "goal"),
        _step("recognize: strategy=case_proof_skeleton", "recognize"),
        _step("claim: P0 : n ∈ ℤ", "claim"),
        _step(f"branch: n mod {m} in {residues_set}", "branch"),
        *case_lines,
        _step(f"branch_exhaustive: modulus={m}; residues={residues_set}", "branch_exhaustive"),
        _step(f"check: cover(mod {m}); branches_exhaustive=single", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Prove by exhaustive residue cases mod {m} that {claim} for every integer n.",
            "Assemble the mod-{m} case split certifying {claim} for all integers n.",
            "Certify {claim} via a residue case split covering all of mod {m}.",
            "Close the disjunction case proof that {claim} for every integer n.",
        ),
        m=m,
        claim=entry["claim"],
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _build_24_11(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """24.11 lemma + precondition -- CERTIFIES-TODAY, C2, theorem_preconditions.

    Family: two-variable AM-GM on a=p^2, b=q^2 so sqrt(ab)=p*q stays an
    integer; p != q varied per instance, arithmetic fully recomputed.
    """

    p = rng.randint(2, 15)
    q = rng.randint(2, 15)
    while q == p:
        q = rng.randint(2, 15)
    a = p * p
    b = q * q
    sqrt_ab = p * q
    lhs = a + b
    rhs = 2 * sqrt_ab
    assert lhs >= rhs
    answer = f"{lhs}>={rhs}"
    steps = (
        _step(f"given: preconditions={{P0}}; a={a}, b={b}; a>=0, b>=0; target=a+b>=2*sqrt(ab)", "given"),
        _step("goal: use(am_gm_two_vars); preconditions:discharged", "goal"),
        _step("recognize: strategy=theorem_recognition_mixed", "recognize"),
        _step("claim: P0 : a≥0 ∧ b≥0", "claim"),
        _step(
            "precondition_check: id=PC1 theorem=am_gm_two_vars "
            "required={nonneg_a,nonneg_b} known={nonneg_a,nonneg_b}",
            "precondition_check",
        ),
        _step("apply_theorem: theorem=am_gm_two_vars check=PC1", "apply_theorem"),
        _step(f"derive_property: equation={a}+{b}={lhs}; 2*sqrt({a * b})={rhs}; {lhs}>={rhs}", "derive_property"),
        _step("check: final am_gm_holds=true", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Invoke two-variable AM-GM on a={a}, b={b} with its preconditions discharged.",
            "Apply AM-GM to a={a}, b={b} after checking nonnegativity of both operands.",
            "Discharge the AM-GM preconditions for a={a}, b={b} and confirm a+b>=2*sqrt(ab).",
            "Certify the AM-GM lemma use for a={a}, b={b}.",
            "Use two-variable AM-GM on a={a}, b={b}, having first cleared its preconditions.",
            "With nonnegativity of a={a} and b={b} checked, apply the AM-GM lemma and confirm the bound.",
            "Confirm a+b>=2*sqrt(ab) for a={a}, b={b} by invoking AM-GM with a discharged precondition ledger.",
            "Walk through the precondition check and application of AM-GM for a={a}, b={b}.",
        ),
        a=a,
        b=b,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _build_24_12(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """24.12 multi-precondition repair -- CERTIFIES-TODAY, C2, theorem_preconditions repair path.

    Direct port of the production 19.17 pattern (distractor rejection +
    repair leaf) onto stage 24.12, with a varied nondegenerate triangle
    witness (B=(bx,0), C=(0,cy)) so area2(A,B,C)=|bx*cy| is recomputed
    per instance.
    """

    bx = rng.randint(1, 12)
    cy = rng.randint(1, 12)
    area2 = abs(bx * cy)
    assert area2 != 0
    answer = f"area2={area2}"
    steps = (
        _step(
            f"given: preconditions={{P0}}; theorem_context=cyclic_quad; true={{cyclic}}; "
            f"A=(0,0), B=({bx},0), C=(0,{cy}); missing={{nondegenerate}}",
            "given",
        ),
        _step("goal: reject(bad_use); derive(missing_precondition)", "goal"),
        _step("route: precondition_repair theorem=cyclic_opposite_angles missing={nondegenerate}", "route"),
        _step("claim: P0 : cyclic ∧ coords(A,B,C)", "claim"),
        _step(
            "reject: id=RJ_bad theorem=cyclic_opposite_angles "
            "required={cyclic,nondegenerate} known={cyclic} "
            "missing_preconditions={nondegenerate}",
            "reject",
        ),
        _step("first_move: derive(repair_leaf) before assemble", "first_move"),
        _step("claim: R_non repair_leaf supplies={nondegenerate}", "claim"),
        _step(f"derive_property: R_non nondegenerate from area2(A,B,C)={area2}", "derive_property"),
        _step(
            "precondition_check: id=PC_repaired theorem=cyclic_opposite_angles "
            "required={cyclic,nondegenerate} known={cyclic} role=accepted repair_leaf=R_non",
            "precondition_check",
        ),
        _step("apply_theorem: theorem=cyclic_opposite_angles check=PC_repaired", "apply_theorem"),
        _step("check_fit: repair_lemma_unblocks_theorem", "check_fit"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Repair the missing nondegeneracy precondition for cyclic_opposite_angles before use. B=({bx},0), C=(0,{cy}).",
            "Reject the invalid theorem shortcut and derive the repair leaf. Coordinates: B=({bx},0), C=(0,{cy}).",
            "Patch the proof state so cyclic_opposite_angles is legally applicable. B=({bx},0), C=(0,{cy}).",
            "Find and repair the missing precondition (nondegenerate) for B=({bx},0), C=(0,{cy}).",
            "Given B=({bx},0), C=(0,{cy}), derive the missing nondegeneracy leaf before applying cyclic_opposite_angles.",
            "Supply the repair leaf that unblocks cyclic_opposite_angles for B=({bx},0), C=(0,{cy}).",
            "Why is cyclic_opposite_angles not yet legal for B=({bx},0), C=(0,{cy}), and what repairs it?",
            "First reject the premature theorem use, then discharge the nondegenerate precondition for B=({bx},0), C=(0,{cy}).",
        ),
        bx=bx,
        cy=cy,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _six_case_factor(offset: int) -> str:
    """Render factor (n+offset) for a case line, matching the doc style (no parens)."""

    if offset == 0:
        return "n"
    return f"n+{offset}" if offset > 0 else f"n{offset}"


def _six_target_expr(offsets: tuple[int, ...]) -> str:
    """Render the product target string, e.g. (-1,0,1) -> '(n-1)n(n+1)'."""

    parts = []
    for offset in offsets:
        if offset == 0:
            parts.append("n")
        elif offset > 0:
            parts.append(f"(n+{offset})")
        else:
            parts.append(f"(n{offset})")
    return "".join(parts)


def _six_consecutive_entry(offsets: tuple[int, int, int]) -> dict:
    """Parity + mod-3 leaf case maps for a product of THREE CONSECUTIVE integers.

    Three consecutive integers always contain an even factor (>=1 even offset)
    and exactly one factor in each residue class mod 3, so the product is
    divisible by 6 for every integer n. Both facts are recomputed here, so the
    emitted case lines are true by construction, not asserted.
    """

    even_when0 = _six_case_factor(next(o for o in offsets if o % 2 == 0))
    even_when1 = _six_case_factor(next(o for o in offsets if o % 2 == 1))
    mod3 = []
    for residue in (0, 1, 2):
        # factor (n+o) is divisible by 3 when n ≡ -o, i.e. o ≡ -residue (mod 3)
        offset = next(o for o in offsets if (o + residue) % 3 == 0)
        mod3.append((residue, _six_case_factor(offset)))
    return {
        "target": _six_target_expr(offsets),
        "mod2": ((0, even_when0), (1, even_when1)),
        "mod3": tuple(mod3),
    }


def _six_assembly_pool() -> tuple[dict, ...]:
    """Statements 6 | <expr> provable by gluing a parity (mod 2) leaf and a mod-3
    leaf over coprime moduli. Every entry is true for all integers n; the two
    special forms are hand-verified in comments."""

    pool = [_six_consecutive_entry((a, a + 1, a + 2)) for a in (-2, -1, 0, 1, 2)]
    # n(n+1)(2n+1): n(n+1) even; mod 3 -> n(0), 2n+1≡0 at n≡1, n+1≡0 at n≡2.
    pool.append({
        "target": "n(n+1)(2n+1)",
        "mod2": ((0, "n"), (1, "n+1")),
        "mod3": ((0, "n"), (1, "2n+1"), (2, "n+1")),
    })
    # n(n+1)(n+5): n(n+1) even; mod 3 -> n(0), n+5≡0 at n≡1, n+1≡0 at n≡2.
    pool.append({
        "target": "n(n+1)(n+5)",
        "mod2": ((0, "n"), (1, "n+1")),
        "mod3": ((0, "n"), (1, "n+5"), (2, "n+1")),
    })
    return tuple(pool)


_SIX_ASSEMBLY_POOL: tuple[dict, ...] = _six_assembly_pool()


def _build_24_14(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """24.14 micro-proof assembly + QED audit -- CERTIFIES-TODAY, C3, proof_graph.

    6 | <expr> for every integer n, assembled from a parity leaf (mod 2) and a
    mod-3 leaf glued over the coprime moduli 2 and 3. The target expression is
    drawn from a pool of true statements (three-consecutive-integer products at
    several shifts, plus n(n+1)(2n+1) and n(n+1)(n+5)); each entry's parity and
    mod-3 case lines are recomputed so the trace varies and every line is true
    by construction. C3 is a structural (proof_graph) certificate, so the pool's
    truth is guaranteed here rather than externally recomputed.
    """

    entry = rng.choice(_SIX_ASSEMBLY_POOL)
    target = entry["target"]
    (m2_r0, m2_f0), (m2_r1, m2_f1) = entry["mod2"]
    (m3_r0, m3_f0), (m3_r1, m3_f1), (m3_r2, m3_f2) = entry["mod3"]
    answer = f"6 | {target}"
    steps = (
        _step(f"given: preconditions={{P0}}; P0: n integer; target=6 | {target}", "given"),
        _step("goal: assemble(parity,mod3)→target", "goal"),
        _step("recognize: proof_leaf=declared", "recognize"),
        _step("claim: P0 : n ∈ ℤ", "claim"),
        _step("branch: n mod 2 in {0,1}", "branch"),
        _step(f"case: n=={m2_r0} mod 2 -> 2 | {m2_f0}", "case"),
        _step(f"case: n=={m2_r1} mod 2 -> 2 | {m2_f1}", "case"),
        _step("lemma: L_two = parity ⟹ ∃ even factor", "lemma"),
        _step("depends_on: L_two <- {P0}", "depends_on"),
        _step("branch_exhaustive: modulus=2; residues={0,1}", "branch_exhaustive"),
        _step("verified_by: L_two <- branch_exhaustive:modulus=2,residues={0,1}", "verified_by"),
        _step("branch: n mod 3 in {0,1,2}", "branch"),
        _step(f"case: n=={m3_r0} mod 3 -> 3 | {m3_f0}", "case"),
        _step(f"case: n=={m3_r1} mod 3 -> 3 | {m3_f1}", "case"),
        _step(f"case: n=={m3_r2} mod 3 -> 3 | {m3_f2}", "case"),
        _step("lemma: L_three mod-3 residues force a factor divisible by 3", "lemma"),
        _step("depends_on: L_three <- {P0}", "depends_on"),
        _step("branch_exhaustive: modulus=3; residues={0,1,2}", "branch_exhaustive"),
        _step("verified_by: L_three <- branch_exhaustive:modulus=3,residues={0,1,2}", "verified_by"),
        _step("assemble: target <- {L_two,L_three}", "assemble"),
        _step("check: deps={L_two,L_three}; branches_exhaustive=single", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Prove 6 divides {target} for every integer n by assembling a parity leaf and a mod-3 leaf.",
            "Assemble the parity and mod-3 residue leaves to certify 6 | {target}.",
            "Close the micro-proof that {target} is always divisible by 6.",
            "Audit and assemble the two coprime-modulus leaves proving 6 | {target}.",
        ),
        target=target,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


# ---------------------------------------------------------------------------
# Stage 25 -- REFUTE (contradiction / refutation)
# ---------------------------------------------------------------------------


# 25.3 refutes a quadratic NON-residue congruence x^2==t (mod m) by CLASSICAL RAA
# (assume a solution exists, contradict the recomputed square-residue table,
# discharge the double negation). The substage's lesson is the classical_raa /
# double-negation TACTIC (title: "Classical by_contra + double-negation
# discharge"), contrasted against 25.1's proof_of_negation on the same kind of
# vehicle. Soundness is INDEPENDENT of this generator: the
# nt_quadratic_residue_contradiction oracle recomputes the full square table mod m
# and confirms t is genuinely a non-residue; the assert below is a generation guard.
#
# HISTORY: the old design proved the field property "n^2==0 mod p => n==0 mod p"
# by dumping one `case:` line per residue (p+10 steps) -> ~686 tokens, which
# AMPUTATED the training target past the 512-token ceiling, and it was UNSOUND
# (the branch_exhaustive coverage check never verified the per-residue arithmetic
# -- see proof_graph.py:556 / z3_backend.py:154, both coverage-only). The
# field-property universal over nonzero residues cannot be soundly certified
# compactly without a primality oracle, so it was replaced by the non-residue
# vehicle: same classical_raa tactic, now a constant 20-step trace soundly
# recomputed by the QR oracle. Moduli <=8 keep the residue lists inside the
# 512-token ceiling with margin (m=11,12 -> >512).
_RAA_NONRESIDUE_MODULI: tuple[int, ...] = (3, 4, 5, 7)


def _build_25_3(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """25.3 Classical by_contra + double-negation discharge -- CERTIFIES-TODAY, C3.

    Family: a quadratic non-residue congruence x^2==t (mod m) has no integer
    solution. Proof by CLASSICAL RAA: assume H_neg (a solution exists); branch
    over the residue classes mod m (L_cases, coverage-certified by the
    branch_exhaustive z3 obligation) and consult the square-residue table (L_qr,
    INDEPENDENTLY recomputed by ``nt_quadratic_residue_contradiction``) to reach a
    contradiction; discharge the double negation to conclude no_solution. The
    ``contradiction_type=classical_raa`` discharge (``formal_contradiction_type``)
    is the substage's distinguishing tactic vs 25.1's proof_of_negation. m and the
    non-residue target t vary per instance -> many distinct answers.

    Two genuinely independent load-bearing leaves (partition + QR recompute) ->
    honest C3, same as 25.8/25.9; the old exhaustive-clash design was honest-C2
    only because its single "leaf" was a coverage check with no independent
    recompute.
    """

    m = rng.choice(_RAA_NONRESIDUE_MODULI)
    square_residues = sorted({(v * v) % m for v in range(m)})
    non_residues = [t for t in range(m) if t not in square_residues]
    t = rng.choice(non_residues)
    assert t not in square_residues, "x^2==t mod m must be genuinely unsolvable"
    all_residues = _braces(range(m))
    qr_set = _braces(square_residues)
    answer = f"x^2!={t} mod {m}"
    steps = (
        _step(f"given: preconditions={{P0,G}}; P0: x integer; G: no integer x has x^2=={t} mod {m}; target=no_solution", "given"),
        _step("goal: target : classical_raa(¬target)", "goal"),
        _step("recognize: proof_leaf=declared", "recognize"),
        _step("claim: P0 = x ∈ ℤ", "claim"),
        _step(f"claim: G = target no_solution for x^2=={t} mod {m}", "claim"),
        _step(f"claim: H_neg = assume(∃x: x^2=={t} mod {m}); negation of target", "claim"),
        _step(f"branch: x mod {m} in residue_classes", "branch"),
        _step(f"lemma: L_cases mod {m} classes partition ℤ", "lemma"),
        _step("depends_on: L_cases <- {P0}", "depends_on"),
        _step(f"branch_exhaustive: modulus={m}; residues={all_residues}", "branch_exhaustive"),
        _step(f"verified_by: L_cases <- branch_exhaustive:modulus={m},residues={all_residues}", "verified_by"),
        _step(f"lemma: L_qr quadratic residue x^2!={t} mod {m}", "lemma"),
        _step("depends_on: L_qr <- {H_neg,L_cases}", "depends_on"),
        _step(
            f"check: expected_refutation=quadratic_residue; mode=assumption_to_contradiction; "
            f"modulus={m}; target={t}; residues={qr_set}",
            "check",
        ),
        _step("check: contradiction_type=classical_raa; assumes=H_neg; contradicts=G; discharge=double_negation", "check"),
        _step("verified_by: L_qr <- nt_quadratic_residue_contradiction", "verified_by"),
        _step("assemble: contradiction <- {L_cases,L_qr}", "assemble"),
        _step("conclude: target follows from not(not(target)) by raa_discharge", "conclude"),
        _step("check: deps={L_cases,L_qr}; branches_exhaustive=single", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "By classical contradiction, show x^2=={t} mod {m} has no solution.",
            "Assume x^2=={t} mod {m} and derive a contradiction.",
            "Prove x^2=={t} (mod {m}) is unsolvable by classical RAA.",
            "Certify by classical by_contra: no x has x^2=={t} mod {m}.",
            "Discharge the double negation for x^2=={t} mod {m}.",
            "Why is x^2=={t} mod {m} unsolvable? Assume a solution and clash.",
            "Rule out x^2=={t} (mod {m}) by classical contradiction.",
            "Show {t} is a non-residue mod {m}, so x^2=={t} mod {m} is unsolvable.",
        ),
        t=t,
        m=m,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


# Moduli whose square-residue table misses at least one residue class, so a
# genuine non-residue target always exists. Non-residue counts: 3->1, 4->2,
# 5->2, 7->3, 8->5, 9->5, 11->5, 12->8. The certifying oracle
# (nt_quadratic_residue_contradiction) recomputes the FULL square table for
# any modulus>1, so every emitted (modulus, target) pair is machine-verified
# at certification time, not just at generation time.
_QR_MODULI: tuple[int, ...] = (3, 4, 5, 7, 8, 9, 11, 12)


def _build_25_8(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """25.8 QR-contradiction, varied modulus -- CERTIFIES-TODAY, C3, nt_quadratic_residue_contradiction.

    Modulus drawn from ``_QR_MODULI``; target is a non-residue recomputed from
    the real square table each instance, and the oracle independently
    recomputes the same table when certifying.
    """

    modulus = rng.choice(_QR_MODULI)
    residues = sorted({(v * v) % modulus for v in range(modulus)})
    non_residues = [t for t in range(modulus) if t not in residues]
    assert non_residues, "every _QR_MODULI entry must have a quadratic non-residue"
    target = rng.choice(non_residues)
    all_residues_braces = _braces(range(modulus))
    residues_field = _braces(residues)
    answer = f"x^2!={target} mod {modulus}"
    steps = (
        _step(f"given: preconditions={{P0,H}}; P0: x integer; H: x^2=={target} mod {modulus}", "given"),
        _step("goal: assemble(contradiction) ⟵ residue_leaves", "goal"),
        _step("recognize: proof_leaf=declared", "recognize"),
        _step("claim: P0 : x ∈ ℤ (typed branch)", "claim"),
        _step("claim: H : ¬branch (assumed)", "claim"),
        _step(f"branch: x mod {modulus} in {all_residues_braces}", "branch"),
        _step(f"lemma: L_cases residue classes modulo {modulus} cover every integer", "lemma"),
        _step("depends_on: L_cases <- {P0}", "depends_on"),
        _step(f"branch_exhaustive: modulus={modulus}; residues={all_residues_braces}", "branch_exhaustive"),
        _step(f"verified_by: L_cases <- branch_exhaustive:modulus={modulus},residues={all_residues_braces}", "verified_by"),
        _step("lemma: L_qr : square-residue table; refuted(H)", "lemma"),
        _step("depends_on: L_qr <- {H,L_cases}", "depends_on"),
        _step(
            f"check: expected_refutation=quadratic_residue; mode=assumption_to_contradiction; "
            f"modulus={modulus}; target={target}; residues={residues_field}",
            "check",
        ),
        _step("check: contradiction_type=proof_of_negation; discharges=H", "check"),
        _step("verified_by: L_qr <- nt_quadratic_residue_contradiction", "verified_by"),
        _step("assemble: contradiction <- {L_cases,L_qr}", "assemble"),
        _step("check: deps={L_cases,L_qr}; branches_exhaustive=single", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Show no integer x satisfies x^2=={target} (mod {modulus}), assembling the contradiction from checked residue leaves.",
            "Assemble the residue-table contradiction proving x^2!={target} mod {modulus} for every integer x.",
            "Certify that x^2=={target} mod {modulus} is impossible using the exhaustive residue leaves.",
            "Refute x^2=={target} (mod {modulus}) by the full square-residue table.",
            "Using the full square-residue table mod {modulus}, prove no integer x has x^2=={target}.",
            "Why is {target} unreachable as a square mod {modulus}? Assemble the residue contradiction.",
            "Rule out x^2=={target} (mod {modulus}) for every integer x by exhausting the residue classes.",
            "Derive the impossibility of x^2=={target} mod {modulus} from the checked quadratic-residue leaves.",
        ),
        target=target,
        modulus=modulus,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


_MIN_CE_PRIMES: tuple[int, ...] = (2, 3, 5, 7, 11, 13)


def _build_25_11(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """25.11 minimal counterexample -- CERTIFIES-TODAY, C2, nt_descent_measure_decrease.

    Composite m=a*b (a prime, b>=2) varied per instance; descent measure
    m -> a is always a strict, nonnegative decrease since a is a proper
    factor of m.
    """

    a = rng.choice(_MIN_CE_PRIMES)
    b = rng.randint(2, 25)
    m = a * b
    assert 0 <= a < m
    answer = f"{a} | {m}"
    steps = (
        _step(
            "given: preconditions={P0}; P0: S = {n : n>=2, n has no prime factor}; "
            "assume S nonempty; target=S empty",
            "given",
        ),
        _step("goal: derive a contradiction from a least element of S", "goal"),
        _step("recognize: strategy=infinite_descent", "recognize"),
        _step("claim: P0 : (S,<) typed", "claim"),
        _step("claim: H_min = m=min(S) : wf(ℕ)", "claim"),
        _step("lemma: L_split = m≥2, ∄ prime factor ⟹ m=a·b, 1<a<m", "lemma"),
        _step("depends_on: L_split <- {H_min}", "depends_on"),
        _step(
            f"descent_step: parent=m; child=a; mu=value; measure_before={m}; measure_after={a}; instance={m}={a}*{b}",
            "descent_step",
        ),
        _step("check: wf mu=value; codomain=Nat; strict_decrease=true", "check"),
        _step("lemma: L_desc a<m lies outside S, so a has a prime factor p, and p | m", "lemma"),
        _step("depends_on: L_desc <- {L_split,P0}", "depends_on"),
        _step("check: contradiction_type=proof_of_negation; discharges=H_min", "check"),
        _step("conclude: S is empty, every n>=2 has a prime factor", "conclude"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Prove every integer n>=2 has a prime factor, using a least counterexample at m={m}={a}*{b}.",
            "Derive a contradiction from a least element of the no-prime-factor set, instance m={m}={a}*{b}.",
            "Certify the descent from a minimal counterexample m={m} to a strictly smaller witness {a}.",
            "Show every n>=2 has a prime factor via well-ordering, witnessed at m={m}={a}*{b}.",
            "Assume m={m}={a}*{b} is the least integer without a prime factor, and derive the contradiction.",
            "By well-ordering, take the least counterexample m={m}={a}*{b} and show a smaller one exists.",
            "How does the witness {a} strictly below m={m}={a}*{b} refute minimality of the counterexample?",
            "Establish that every n>=2 has a prime factor, descending from the minimal counterexample m={m}={a}*{b}.",
        ),
        m=m,
        a=a,
        b=b,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


_COPRIME_DESCENT_PRIMES: tuple[int, ...] = (3, 5, 7, 23, 29, 31, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97)


_DESCENT_SQUARE_MULTIPLIERS: tuple[int, ...] = (4, 9, 16, 25, 36, 49)


def _build_25_13(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """25.13 coprime descent DECISION -- CERTIFIES-TODAY, C2.

    BLEND (2026-07-22, "no stage should be all negatives"): the stage used to
    emit ONLY the prime-coefficient contradiction (constant answer "∄ ℤ⁺
    solution"), so a model could learn "x^2=Dy^2 -> no solution" without ever
    checking whether D is squarefree. It now decides x^2=D*y^2 for a coefficient
    D that is EITHER a squarefree prime (descent refutes -> no primitive
    solution) OR a perfect square (D=k^2 gives the explicit witness family
    x=k*y, so descent is invalid). D determines the verdict, so the model must
    actually run the perfect-square check. Both verdicts are oracle-recomputed:
    the prime lane by nt_symbolic_descent (coprime_descent), the square lane by
    nt_square_multiplier_reject (square_multiplier_reject; requires the
    ``squarefree(...) false`` and ``x=ky`` witness lines and answer "descent
    invalid"). Question phrasing is NEUTRAL for both so it never leaks D's class.
    Prime pool leading digit stays 2-9 (the coprime_descent given-regex).
    """

    if selected == "square_multiplier_reject":
        coeff = rng.choice(_DESCENT_SQUARE_MULTIPLIERS)
        root = math.isqrt(coeff)
        assert root * root == coeff
        answer = "descent invalid"
        steps = (
            _step(f"given: x,y positive integers; x^2={coeff}y^2", "given"),
            _step("goal: squarefree(d)? before descent", "goal"),
            _step("recognize: strategy=infinite_descent", "recognize"),
            _step("claim: H_sol assume descent refutes (x,y)>0", "claim"),
            _step(f"check: {coeff}={root}^2 so squarefree({coeff}) false", "check"),
            _step(f"check: x={root}y gives x^2={root}^2y^2={coeff}y^2, a positive solution family", "check"),
            _step(f"answer: {answer}", "answer"),
        )
    else:  # coprime_descent
        coeff = rng.choice(_COPRIME_DESCENT_PRIMES)
        assert _is_prime(coeff)
        assert str(coeff)[0] in "23456789"
        answer = NO_POSITIVE_INTEGER_SOLUTION
        steps = (
            _step(f"given: x,y positive integers; gcd(x,y)=1; x^2={coeff}y^2", "given"),
            _step("goal: contradiction ⟵ primitive_solution", "goal"),
            _step("recognize: strategy=infinite_descent", "recognize"),
            _step("claim: H_sol assume a primitive positive solution (x,y)", "claim"),
            _step(f"descent_step: {coeff}|x^2 forces {coeff}|x; x={coeff}z gives {coeff}z^2=y^2 forces {coeff}|y", "descent_step"),
            _step(f"check: {coeff}|x and {coeff}|y contradict gcd(x,y)=1", "check"),
            _step("check: contradiction_type=proof_of_negation; discharges=H_sol", "check"),
            _step(f"answer: {answer}", "answer"),
        )
    # NEUTRAL phrasing for both branches -- must not presuppose whether D is
    # squarefree, or the perfect-square check becomes unlearnable.
    question = _question(
        rng,
        (
            "Decide whether x^2={coeff}y^2 has a coprime positive integer solution: refute by descent or exhibit the witness family.",
            "Does x^2={coeff}y^2 admit a positive integer solution with gcd(x,y)=1? Certify your verdict.",
            "Test x^2={coeff}y^2 for a primitive positive solution -- descend to a contradiction or give the explicit family.",
            "Is the multiplier {coeff} squarefree? Decide whether x^2={coeff}y^2 has a coprime positive solution accordingly.",
            "Determine the solvability of x^2={coeff}y^2 over coprime positive integers and certify it.",
            "Refute or resolve x^2={coeff}y^2 for positive integers x,y with gcd(x,y)=1.",
            "Check x^2={coeff}y^2: does prime-power descent refute it, or is {coeff} a perfect square with an explicit solution?",
            "Classify x^2={coeff}y^2 -- descent contradiction or square-multiplier witness family?",
        ),
        coeff=coeff,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


# ---------------------------------------------------------------------------
# Stage 26 -- DESCENT (descent / infinite processes)
# ---------------------------------------------------------------------------


def _build_26_5(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """26.5 monovariant termination -- CERTIFIES-TODAY, C2, nt_descent_measure_decrease.

    n -> n - lpd(n) (lpd = largest proper divisor) chain from a varied
    starting value n0; every move's measure decrease is recomputed from the
    real lpd function, not hardcoded.
    """

    n0 = rng.randint(6, 60)
    move_steps: list[ReasoningStep] = []
    n = n0
    guard = 0
    while n > 1 and guard < 60:
        lpd = _largest_proper_divisor(n)
        nxt = n - lpd
        assert 0 <= nxt < n
        move_steps.append(
            _step(
                f"descent_step: parent={n}; child={nxt}; mu=value; measure_before={n}; measure_after={nxt}",
                "descent_step",
            )
        )
        n = nxt
        guard += 1
    moves = len(move_steps)
    answer = f"terminates in {moves} moves"
    steps = (
        _step(f"given: move n -> n - lpd(n), lpd = largest proper divisor; start={n0}; halt when n=1", "given"),
        _step("goal: wf(μ) strict ↓ : ℕ", "goal"),
        _step("recognize: strategy=invariant_strategy", "recognize"),
        _step("claim: M0 = μ(n)=n : ℕ", "claim"),
        *move_steps,
        _step("check: wf mu=value; codomain=Nat; strict_decrease=true", "check"),
        _step(f"check: halt state n=1 reached in {moves} moves", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Repeatedly subtract the largest proper divisor from {n0} until reaching 1. Certify termination.",
            "Certify termination of n -> n - lpd(n) starting at n={n0}.",
            "Show the largest-proper-divisor subtraction run from {n0} strictly decreases to 1.",
            "Verify the monovariant termination proof for the run starting at n={n0}.",
            "Starting from n={n0}, prove the lpd-subtraction chain halts at 1.",
            "Does n -> n - lpd(n) starting at {n0} strictly decrease every step until it halts? Certify it.",
            "Exhibit the monovariant that certifies termination of the run beginning at n={n0}.",
            "Track n -> n - lpd(n) from {n0} to 1 and confirm the measure strictly decreases at each move.",
        ),
        n0=n0,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


# Unrolled iterations of the x^2=2y^2 even-descent. Iteration i applies the
# SAME lemma instance to the pair produced by iteration i-1:
#   a^2=2b^2 (a,b>0)  =>  a^2 even => a even; a=2c => 4c^2=2b^2 => b^2=2c^2,
#   so b^2 even forces b even, and (b,c) is a positive solution with b<a
#   (b^2 = a^2/2 < a^2). Chain of pairs: (x,y) -> (y,z) -> (z,w) -> (w,v).
# Every line is a conditional consequence of the assumed solution -- standard
# descent semantics, identical in form to the single shipped iteration. Lines
# stay purely symbolic (no mu=/measure_before=/measure_after= fields) so the
# descent_wf recompute path is not rerouted, and iteration 1 carries the
# literal "x=2z forces y even" surface the nt_symbolic_descent oracle pins.
_EVEN_DESCENT_CHAIN: tuple[tuple[str, str], ...] = (
    (
        "descent_step: x^2 even forces x even; x=2z forces y even; y^2=2z^2",
        "descent_step: (y,z) is a positive solution with y<x",
    ),
    (
        "descent_step: y^2 even forces y even; y=2w forces z even; z^2=2w^2",
        "descent_step: (z,w) is a positive solution with z<y",
    ),
    (
        "descent_step: z^2 even forces z even; z=2v forces w even; w^2=2v^2",
        "descent_step: (w,v) is a positive solution with w<z",
    ),
)


def _build_26_9(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """26.9 infinite descent DECISION -- CERTIFIES-TODAY, C2.

    BLEND (2026-07-22, "no stage should be all negatives"): was ONLY the
    sqrt(2)-irrationality even-descent on x^2=2y^2 (constant answer "∄ ℤ⁺
    solution"). It now decides x^2=D*y^2 where D is EITHER 2 (even-descent
    refutes -> no positive solution, the sqrt(2) proof, certified by
    nt_symbolic_descent's even_descent path which fixes coefficient 2 and the
    "x=2z forces y even" surface) OR a perfect square k^2 (explicit witness
    x=k*y, descent invalid, certified by nt_square_multiplier_reject). D
    determines the verdict so the model must run the perfect-square check;
    question phrasing is NEUTRAL so it never leaks D's class. The even-descent
    trace is one descent step with one hypothesis label (2026-11-06: the drawn
    depth and label were hidden choices).
    """

    if selected == "square_multiplier_reject":
        coeff = rng.choice(_DESCENT_SQUARE_MULTIPLIERS)
        root = math.isqrt(coeff)
        assert root * root == coeff
        answer = "descent invalid"
        steps = (
            _step(f"given: x,y positive integers; x^2={coeff}y^2", "given"),
            _step("goal: squarefree(d)? before descent", "goal"),
            _step("recognize: strategy=infinite_descent", "recognize"),
            _step("claim: H_sol assume descent refutes (x,y)>0", "claim"),
            _step(f"check: {coeff}={root}^2 so squarefree({coeff}) false", "check"),
            _step(f"check: x={root}y gives x^2={root}^2y^2={coeff}y^2, a positive solution family", "check"),
            _step(f"answer: {answer}", "answer"),
        )
    else:  # even_descent (coefficient fixed at 2 by the oracle regex)
        coeff = 2
        # One label and one descent step: the question fixes neither a label nor a depth,
        # and one step (a smaller positive solution) already contradicts the least x.
        # A drawn label and a drawn depth 1-3 were hidden choices (Q-DSL W3); the two
        # discarded picks keep the draw stream, so the question wording is unchanged.
        rng.choice(("H_sol", "H_assume", "H_least"))
        rng.choice((1, 2, 3))
        hyp_name = "H_sol"
        depth = 1
        descent_lines = tuple(
            _step(text, "descent_step")
            for iteration in _EVEN_DESCENT_CHAIN[:depth]
            for text in iteration
        )
        answer = NO_POSITIVE_INTEGER_SOLUTION
        steps = (
            _step("given: x,y positive integers; x^2=2y^2", "given"),
            _step("goal: ¬∃ (x,y)>0 : descent", "goal"),
            _step("recognize: strategy=infinite_descent", "recognize"),
            _step(f"claim: {hyp_name} = ∃(x,y)>0, least x : wf(ℕ)", "claim"),
            *descent_lines,
            _step("check: wf mu=x; codomain=Nat; strict_decrease=true", "check"),
            _step(f"check: contradiction_type=proof_of_negation; discharges={hyp_name}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
    # NEUTRAL phrasing for both branches -- never presuppose D's squarefreeness.
    question = _question(
        rng,
        (
            "Decide whether x^2={coeff}y^2 has a positive integer solution: descend to a contradiction or exhibit the witness family.",
            "Is sqrt({coeff}) irrational? Equivalently, decide whether x^2={coeff}y^2 has a positive integer solution, and certify it.",
            "Test x^2={coeff}y^2 for a positive solution -- infinite descent, or an explicit x=ky family if {coeff} is a square.",
            "Determine whether x^2={coeff}y^2 admits positive integers x,y, and certify the verdict.",
            "Classify x^2={coeff}y^2: descent refutation, or square-multiplier witness because {coeff} is a perfect square?",
            "From x^2={coeff}y^2, either produce a strictly smaller positive solution (contradiction) or give the solution family.",
        ),
        coeff=coeff,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


# ---------------------------------------------------------------------------
# Stage 27 -- GEO (geometry predicates)
# ---------------------------------------------------------------------------


def _build_27_4(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """27.4 directed angle arithmetic -- CERTIFIES-TODAY, C2, geometry_directed_angle.

    (A +/- B) mod 180 with both operands and the operator varied per
    instance and recomputed exactly as the oracle does.

    SNR fixes (2026-07-23): (1) EVERY question template now discloses the
    operator {op}. The old "Recompute ... from A and B" template omitted it,
    making the +/- an unguessable coin flip on ~24% of instances and capping
    the whole stage at ~88% accuracy (info-theoretic, not capacity). (2) The
    mod-180 reduction is now decomposed: the raw sum/difference and the single
    +/-180 wrap are each shown as one transformation instead of one magic jump
    from `(A op B) mod 180` straight to the reduced answer.
    """

    a = rng.randint(0, 179)
    b = rng.randint(0, 179)
    op = rng.choice(("+", "-"))
    raw = a + b if op == "+" else a - b
    expected = raw % 180
    answer = str(expected)
    steps = [
        _step(f"given: angle(l,m)={a}°, angle(n,p)={b}°", "given"),
        _step(f"goal: x=(angle(l,m){op}angle(n,p)) mod 180", "goal"),
        _step("recognize: strategy=theorem_recognition_mixed", "recognize"),
        _step(f"derive_property: equation=x=({a}°{op}{b}°) mod 180", "derive_property"),
        # No magic jump: show the raw arithmetic, then the single modular wrap.
        # `eval:` is the canonical trace_dsl evaluate-to-value op (whitelisted).
        _step(f"eval: {a}°{op}{b}°={raw}°", "eval"),
    ]
    if raw != expected:
        # a+b in [0,358] -> at most one subtraction of 180; a-b in [-179,179]
        # -> at most one addition of 180. Exactly one wrap step either way.
        wrap_op = "-" if raw >= 180 else "+"
        steps.append(_step(f"eval: {raw}°{wrap_op}180°={expected}°", "eval"))
    steps.extend(
        (
            _step(f"check: final directed_angle(x)={expected}°", "check"),
            _step(f"answer: {answer}", "answer"),
        )
    )
    question = _question(
        rng,
        (
            "Directed angles mod 180°: angle(l,m)={a}°, angle(n,p)={b}°. Compute dang x = angle(l,m){op}angle(n,p).",
            "Compute the directed angle x=(angle(l,m){op}angle(n,p)) mod 180 for {a}° and {b}°.",
            "Certify the directed-angle sum/difference for {a}° {op} {b}°, mod 180.",
            "Given angle(l,m)={a}° and angle(n,p)={b}°, recompute directed_angle(x)=angle(l,m){op}angle(n,p) mod 180.",
        ),
        a=a,
        b=b,
        op=op,
    )
    return _problem(question=question, steps=tuple(steps), answer=answer, spec=spec, problem_type=selected, numeric_answer=float(expected))


def _build_27_8(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """27.8 power of a point -- CERTIFIES-TODAY, C2, geometry_cyclic_predicate + theorem_preconditions.

    Secant products PA*PB=PC*PD varied per instance: PA,PB drawn at random,
    PC a random divisor of their product and PD the matching cofactor.
    """

    pa = rng.randint(2, 20)
    pb = rng.randint(2, 20)
    product = pa * pb
    divisors = [d for d in range(1, product + 1) if product % d == 0]
    pc = rng.choice(divisors)
    pd = product // pc
    assert pa * pb == pc * pd
    # Answer channel carries the common power PA*PB (the load-bearing scalar the
    # cyclic converse hinges on), recomputed and pinned independently by the
    # geometry oracle's _cyclic_power_check (2026-07-20 diversity upgrade). The
    # concyclicity verdict stays the trace goal; the numeric power varies.
    answer = str(product)
    steps = (
        _step(f"given: P outside the circle; PA={pa}, PB={pb}, PC={pc}, PD={pd}", "given"),
        _step("goal: cyclic(A,B,C,D)", "goal"),
        _step("recognize: strategy=theorem_recognition_mixed", "recognize"),
        _step(
            "precondition_check: id=PC1 theorem=power_point_converse "
            "required={distinct_points,rays_through_P} known={distinct_points,rays_through_P}",
            "precondition_check",
        ),
        _step("apply_theorem: theorem=power_point_converse check=PC1", "apply_theorem"),
        _step(f"derive_property: equation={pa}*{pb}={pc}*{pd}", "derive_property"),
        _step(f"derive_property: power=PA*PB={pa}*{pb}={product}", "derive_property"),
        _step("check: final cyclic(A,B,C,D)", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Secants from P meet a circle so that PA={pa}, PB={pb}, PC={pc}, PD={pd}. Conclude cyclic(A,B,C,D) and report the common power PA*PB.",
            "Given equal secant products PA*PB={pa}*{pb} and PC*PD={pc}*{pd}, certify cyclic(A,B,C,D) and compute the shared power of the point.",
            "Use the converse power-of-a-point theorem on PA={pa}, PB={pb}, PC={pc}, PD={pd}; give the common power PA*PB.",
            "Certify concyclicity from PA={pa}, PB={pb}, PC={pc}, PD={pd} via power of a point and state PA*PB.",
            "With PA={pa}, PB={pb}, PC={pc}, PD={pd} from external point P, conclude A,B,C,D lie on one circle; what is the power PA*PB?",
            "Why do PA={pa}, PB={pb}, PC={pc}, PD={pd} force cyclic(A,B,C,D)? Invoke the converse power-of-a-point theorem and give PA*PB.",
            "From equal products PA*PB and PC*PD ({pa}*{pb}={pc}*{pd}), derive that A,B,C,D are concyclic and compute their common power.",
            "Apply power of a point in reverse: PA={pa}, PB={pb}, PC={pc}, PD={pd} imply cyclic(A,B,C,D); report PA*PB.",
        ),
        pa=pa,
        pb=pb,
        pc=pc,
        pd=pd,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected, numeric_answer=float(product))


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

_SPECS: tuple[_Spec, ...] = (
    _Spec("24.1", "atoms_normalize_24_1", "AtomsNormalizeGenerator", "Given/Goal Normalize & Closure", Domain.COMPETITION, ("core",), _build_24_1),
    _Spec("24.2", "atoms_claim_extraction_24_2", "AtomsClaimExtractionGenerator", "Claim Extraction", Domain.ALGEBRA, ("core",), _build_24_2),
    _Spec("24.3", "atoms_dependency_edges_24_3", "AtomsDependencyEdgesGenerator", "Dependency Edges", Domain.COMPETITION, ("core",), _build_24_3),
    _Spec("24.6", "atoms_disjunction_cases_24_6", "AtomsDisjunctionCasesGenerator", "Disjunction Cases", Domain.NUMBER_THEORY, ("core",), _build_24_6),
    _Spec("24.11", "atoms_lemma_precondition_24_11", "AtomsLemmaPreconditionGenerator", "Lemma + Precondition Discharge", Domain.ALGEBRA, ("core",), _build_24_11),
    _Spec("24.12", "atoms_precondition_repair_24_12", "AtomsPreconditionRepairGenerator", "Multi-Precondition Repair", Domain.COMPETITION, ("core",), _build_24_12),
    _Spec("24.14", "atoms_micro_assembly_24_14", "AtomsMicroAssemblyGenerator", "Micro-Proof Assembly & QED Audit", Domain.NUMBER_THEORY, ("core",), _build_24_14),
    _Spec("25.3", "refute_classical_raa_25_3", "RefuteClassicalRaaGenerator", "Classical by_contra + double-negation discharge", Domain.COMPETITION, ("core",), _build_25_3),
    _Spec("25.8", "refute_qr_25_8", "RefuteQrContradictionGenerator", "Residue Impossibility, Varied Modulus", Domain.NUMBER_THEORY, ("core",), _build_25_8),
    _Spec("25.11", "refute_min_counterexample_25_11", "RefuteMinCounterexampleGenerator", "Minimal Counterexample", Domain.NUMBER_THEORY, ("core",), _build_25_11),
    _Spec("25.13", "refute_coprime_descent_25_13", "RefuteCoprimeDescentGenerator", "Coprime Descent Contradiction", Domain.NUMBER_THEORY, ("coprime_descent", "square_multiplier_reject"), _build_25_13),
    _Spec("26.5", "descent_monovariant_26_5", "DescentMonovariantGenerator", "Monovariant Termination", Domain.NUMBER_THEORY, ("core",), _build_26_5),
    _Spec("26.9", "descent_even_26_9", "DescentEvenGenerator", "Infinite Descent, wf-Explicit", Domain.NUMBER_THEORY, ("even_descent", "square_multiplier_reject"), _build_26_9),
    _Spec("27.4", "geo_directed_angle_27_4", "GeoDirectedAngleGenerator", "Directed Angle Arithmetic mod pi", Domain.GEOMETRY, ("core",), _build_27_4),
    _Spec("27.8", "geo_power_of_point_27_8", "GeoPowerOfPointGenerator", "Power of a Point", Domain.GEOMETRY, ("core",), _build_27_8),
)

for _spec in _SPECS:
    _register(_spec)
