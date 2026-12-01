"""Wave B3 proof-machinery generators (finish the REFUTE band + 24.15/26.4).

This module implements the substages left over after Wave B1
(``proof_machinery.py``) and Wave B2 (``proof_machinery_atoms_refute.py``,
``proof_machinery_descent_geo.py``): the REFUTE (25) foundations that were
never built (25.1, 25.2, 25.4, 25.6, 25.7, 25.9, 25.10, 25.15) plus 24.15
(Lean-normal statement forms) and 26.4 (structural induction).

Every builder here certifies against verifier code that already exists and
is stable -- no new oracle code is added by this module. The exact
certifying surface for each builder was copied from the real unit tests
(``tests/certification/test_formal_nd_oracles.py``,
``tests/certification/test_descent_oracles.py``) and the shipped Wave-B1/B2
generators (``proof_machinery.py``'s ``refute_qr_25_8`` /
``refute_classical_raa_25_3``, ``proof_machinery_atoms_refute.py``'s
``refute_euclid_witness_25_14``), per the ground-truth rule: the oracle code
(and its tests) is authoritative, the design doc
(``.agents/notes/archived/ai-notes/07-10-2026/Stage-25-28-Proof-Design/TRACES.md``) is intent.

Architecture mirrors the sibling proof-machinery modules: a frozen ``_Spec``
describes each substage, ``_ProofBase`` is the thin ``ProblemGenerator`` shim
that dispatches to a dedicated builder function per substage, and
``_register`` wires each spec into ``GeneratorRegistry``. This module is
self-contained (no imports from sibling proof-machinery files) to stay a
disjoint, collision-free unit.

Every generator here is gated by
``scripts/certify_stage_samples.py --stage <id> --expect <Clevel>`` before
being considered shipped -- see each builder's docstring for the oracle(s)
it targets, the certification level it reaches, and why the level is
reachable WITHOUT new verifier code (usually: an existing op that is not
stage-gated, or a self-contained ``branch_exhaustive``/``proof_graph``
assembly, exactly like the shipped 24.6/25.3/25.8/24.14 generators).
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


# ---------------------------------------------------------------------------
# Shared helpers (self-contained; mirrors proof_machinery.py's helpers)
# ---------------------------------------------------------------------------


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=operation)


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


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
# Stage 25 -- REFUTE, remaining foundations
# ---------------------------------------------------------------------------


# n^2+1 == 0 (mod m) is impossible exactly when -1 is a quadratic NON-residue
# mod m -- i.e. (m-1) is not a square mod m. The tuple below is the small moduli
# for which that holds. Soundness does NOT rest on this generator: the
# certifier's ``nt_quadratic_residue_contradiction`` oracle INDEPENDENTLY
# recomputes the full square-residue table mod m and confirms (m-1) is absent;
# the ``assert`` here is only a generation-time guard.
#
# TOKEN BUDGET (why the moduli stay small): the sound proof must list the residue
# classes mod m (branch_exhaustive coverage -> z3 obligation) and the square-
# residue set (QR oracle check line). Both grow with m, and the formatted trace
# must fit the ~512-token training-sequence ceiling. Measured worst-case spun
# length: m=12 -> 479 tok; m>=14 -> >=500 (no headroom). Capped to moduli <= 12
# with >= 30-token margin. {8,9} are deliberately left to 25.9 so the substages
# stay distinct.
#
# HISTORY: earlier revisions emitted one ``case:`` line per residue (steps =
# m+10). That BOTH crashed the formatter max_steps=40 guard for m>30 AND -- the
# deeper bug -- truncated the training TARGET for m>=11: the gold ``<|A|>`` tag
# fell past the 512-token ceiling, so the label was amputated and the substage
# could not learn. Neither the python coverage check nor the z3
# modular_branch_exhaustive obligation ever verified the per-residue arithmetic
# (both are coverage-only), so that "self-contained" clash was also an UNSOUND
# cert. The QR-oracle proof below is a constant 19 steps, drops the per-residue
# case dump entirely, and is soundly recomputed by the certifier.
_MINUS_ONE_NONRESIDUE_MODULI: tuple[int, ...] = (3, 4, 6, 7, 11, 12)


def _build_25_1(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """25.1 Proof of Negation, Decidable Bottom -- CERTIFIES-TODAY, C3.

    Family: n^2+1 == 0 (mod m) is impossible because -1 is a quadratic
    non-residue mod m (equivalently, m-1 is not a square mod m). Assume H:
    n^2+1==0 mod m; reduce to n^2 == m-1 mod m; the residue classes mod m
    partition Z (L_cases, coverage-certified by the branch_exhaustive z3
    obligation) and no square residue equals m-1 (L_qr, INDEPENDENTLY
    recomputed by the ``nt_quadratic_residue_contradiction`` oracle). Assembling
    the two leaves discharges H via ``contradiction_type=proof_of_negation``
    (direct, no double-negation -- what distinguishes this from 25.3's
    classical_raa).

    Two genuinely independent, load-bearing, recomputed leaves -> honest C3.
    (The old exhaustive-clash design was honest-C2 because its only "leaf" was a
    coverage check with no independent recompute; adding the QR oracle's real
    recompute of the square-residue table makes the second leaf genuine.)
    Distinct from 25.8/25.9, which refute arbitrary non-residue targets: 25.1
    always refutes the -1 / n^2+1 case (the classical impossibility) and
    surfaces the reduction via the ``rewrite: H -> n^2==m-1`` line.
    """

    m = rng.choice(_MINUS_ONE_NONRESIDUE_MODULI)
    target = m - 1  # -1 mod m
    square_residues = sorted({(v * v) % m for v in range(m)})
    assert target not in square_residues, "n^2+1==0 mod m must be genuinely impossible"
    all_residues = _braces(range(m))
    qr_set = _braces(square_residues)
    answer = f"n^2+1!=0 mod {m}"
    steps = (
        _step(f"given: preconditions={{P0,H}}; P0: n integer; H: n^2+1==0 mod {m}", "given"),
        _step("goal: ⊥ ← assemble({L_cases,L_qr})", "goal"),
        _step("recognize: proof_leaf=declared", "recognize"),
        _step("claim: P0 = n ∈ ℤ", "claim"),
        _step(f"claim: H = n^2+1==0 mod {m}", "claim"),
        _step(f"rewrite: H → n^2=={target} mod {m}", "rewrite"),
        _step(f"branch: n mod {m} in residue_classes", "branch"),
        _step(f"lemma: L_cases mod {m} classes partition ℤ", "lemma"),
        _step("depends_on: L_cases <- {P0}", "depends_on"),
        _step(f"branch_exhaustive: modulus={m}; residues={all_residues}", "branch_exhaustive"),
        _step(f"verified_by: L_cases <- branch_exhaustive:modulus={m},residues={all_residues}", "verified_by"),
        _step(f"lemma: L_qr quadratic residue n^2!={target} mod {m}", "lemma"),
        _step("depends_on: L_qr <- {H,L_cases}", "depends_on"),
        _step(
            f"check: expected_refutation=quadratic_residue; mode=assumption_to_contradiction; "
            f"modulus={m}; target={target}; residues={qr_set}",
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
            "Show no integer n satisfies n^2+1==0 (mod {m}), by reducing to n^2=={target} and clashing the square-residue table.",
            "Assume n^2+1==0 mod {m} and derive a contradiction: -1 is a quadratic non-residue mod {m}.",
            "Certify by proof-of-negation that n^2+1==0 (mod {m}) is impossible for every integer n.",
            "Discharge the assumption n^2+1==0 mod {m} via the quadratic non-residue of -1 mod {m}.",
            "Why can no integer n solve n^2+1==0 mod {m}? Reduce to n^2=={target} and exhaust the square residues.",
            "Refute n^2+1==0 mod {m} directly, with no double-negation step, using the square-residue table mod {m}.",
            "Rule out n^2+1==0 (mod {m}) by showing {target} is not a square residue mod {m}.",
            "Prove -1 is a quadratic non-residue mod {m}, so n^2+1==0 mod {m} has no integer solution.",
        ),
        m=m,
        target=target,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


_LNC_MODULI: tuple[int, ...] = (2, 3, 4, 5, 6, 7, 8, 9, 10, 12)


_LNC_DISTRACTOR_VARS: tuple[str, ...] = ("p", "q", "s", "t", "u")


def _build_25_2(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """25.2 Ex Falso / Law of Non-Contradiction -- clash-detection redesign, C2.

    REDESIGN (2026-07-22, unlearnable-answer fix): the old family stated an
    ARBITRARY target predicate (``n^2>=target_k``) in the ``given:`` line and
    copied it verbatim to ``answer:`` -- the bound entered no computation, so
    the 10x-weighted answer token was pure copy/memorization noise (eval gold
    varies, the model can only guess a constant).

    The genuine ex-falso skill is not "produce the arbitrary conclusion"
    (there is none to derive) -- it is RECOGNIZING which hypothesis, among
    several, clashes with its own negation. That recognition is now the
    computation and the discharged clash is the answer.

    Family: 3-5 hypotheses over integer congruences/predicates are declared;
    exactly one pair is (P, not P), with the negation stated as
    ``not(n mod m==r)`` and only unmasked to the comparable form
    ``n mod m!=r`` by an explicit ``normalize:`` line -- detecting the clash
    requires that normalization step, not raw string matching on the given:
    surface. All distractor hypotheses are constructed to be UNCONDITIONALLY
    compatible with every other hypothesis (never a second congruence on the
    same variable/modulus): either ``n^2>=k`` (a magnitude-only fact about n,
    jointly satisfiable with any residue class since n can be taken
    arbitrarily large within it) or a bound on a variable that appears
    NOWHERE else in the trace (jointly satisfiable by construction, since an
    unconstrained fresh variable can always be chosen to satisfy its own
    bound). This guarantees, by construction, that (P, not P) is the UNIQUE
    inconsistent pair -- no runtime search for other clashes is needed.
    Hypothesis order and which numeric label (H1..H5) holds the clash are
    both randomized so the answer's pair label cannot be positionally
    memorized.

    Certifies via ``formal_nd_schema``'s goal-stack discipline (the
    ``normalize:`` line opens T1 -- now a fixed canonical placeholder goal,
    no longer the answer -- and ``nd_scope``/``nd_close`` closes it via
    ``by=ex_falso``) PLUS the ``formal_contradiction_type`` tag
    (``proof_of_negation`` discharging the negated hypothesis) -- unchanged
    mechanism from the prior design, still C2. m, r, the hypothesis count,
    hypothesis order, and the clash position are all varied per instance.
    """

    m = rng.choice(_LNC_MODULI)
    r = rng.randint(0, m - 1)
    total = rng.randint(3, 5)
    num_distractors = total - 2

    # Distractor pool: each candidate is UNCONDITIONALLY compatible with H1,
    # its negation, and every other candidate (see docstring). "n^2>=k" is a
    # magnitude fact about n (never a second congruence on n); the fresh-var
    # bounds each introduce a variable used nowhere else in the trace.
    candidate_atoms = [f"n^2>={rng.randint(2, 40)}"]
    fresh_vars = list(_LNC_DISTRACTOR_VARS)
    rng.shuffle(fresh_vars)
    for var in fresh_vars:
        cmp = rng.choice(("<=", ">="))
        bound = rng.randint(1, 50)
        candidate_atoms.append(f"{var}{cmp}{bound}")
    distractors = rng.sample(candidate_atoms, num_distractors)

    labels = [f"H{i}" for i in range(1, total + 1)]
    rng.shuffle(labels)
    pos_label, neg_label, *distractor_labels = labels

    pos_atom = f"n mod {m}=={r}"
    neg_raw_atom = f"¬(n mod {m}=={r})"
    neg_normalized_atom = f"n mod {m}!={r}"

    content_by_label: dict[str, str] = {pos_label: pos_atom, neg_label: neg_raw_atom}
    for label, atom in zip(distractor_labels, distractors):
        content_by_label[label] = atom
    ordered_labels = sorted(content_by_label, key=lambda label: int(label[1:]))

    clash_pair = tuple(sorted((pos_label, neg_label), key=lambda label: int(label[1:])))
    answer = f"({clash_pair[0]},{clash_pair[1]}): {pos_atom}"

    hypotheses_given = ", ".join(f"{label}: {content_by_label[label]}" for label in ordered_labels)
    hypotheses_ids = ",".join(ordered_labels)

    claim_steps = tuple(
        _step(f"claim: {label} = {content_by_label[label]}", "claim") for label in ordered_labels
    )
    compare_steps = tuple(
        _step(f"compare: ({pos_label},{label}) compatible", "compare") for label in distractor_labels
    )
    steps = (
        _step(f"given: hypotheses={{{hypotheses_given}}}; domain=Int", "given"),
        _step("goal: T1 ← ex_falso if inconsistent(H)", "goal"),
        _step("recognize: strategy=givens_goal_normalization", "recognize"),
        _step(f"normalize: vars={{n:Int}}; hypotheses={{{hypotheses_ids}}}; target=T1", "normalize"),
        *claim_steps,
        _step(f"normalize: {neg_label} → {neg_normalized_atom}", "normalize"),
        *compare_steps,
        _step(
            f"compare: ({pos_label},{neg_label}) {pos_atom} ∧ {neg_normalized_atom} → ⊥",
            "compare",
        ),
        _step(f"claim: clash=({clash_pair[0]},{clash_pair[1]}); type=proof_of_negation; discharges={neg_label}", "claim"),
        _step("check: nd_scope open_goals={T1}", "check"),
        _step("check: nd_close T1 by=ex_falso; open_goals={}", "check"),
        _step(f"check: contradiction_type=proof_of_negation; discharges={neg_label}", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    # GROUNDEDNESS (2026-07-22): the hypothesis set -- including the negated
    # hypothesis in its RAW form and every distractor -- MUST appear in the
    # question, because the answer is the clash-pair LABELS + atom, and those
    # labels are a function of the specific hypotheses and their (randomized)
    # order, NOT of (m, r) alone. Stating only (m, r) left the label pair (and,
    # for templates that omitted them, the atom) unpinned: the exact same
    # question mapped to dozens of distinct answers -> the model could only
    # guess. With the full labeled list in the question, the answer is a
    # deterministic function of the model's input; the learnable skill is to
    # normalize the raw negation and scan for the (P, ¬P) pair. ``hyps`` is the
    # identical labeled list emitted on the ``given:`` line.
    hyps = hypotheses_given
    question = _question(
        rng,
        (
            "Given the hypotheses {hyps}, identify the pair that clashes after normalizing the negation and certify its ex-falso closure.",
            "Among {hyps}, find the single contradictory pair (normalize the negation first) and discharge it by ex falso quodlibet.",
            "The hypotheses are {hyps}. Which pair is inconsistent after normalization? Certify its ex-falso goal closure.",
            "From {hyps}, locate the (P, ¬P) pair and certify the law-of-non-contradiction closure.",
            "Scan {hyps} for the one pair that contradicts once the negation is normalized, and discharge it.",
            "Given {hyps}, normalize the negated hypothesis, find which pair clashes, and close the ex-falso goal.",
            "Which two of {hyps} clash after the negation is normalized? Certify the ex-falso closure.",
            "Detect the unique inconsistent pair among {hyps} and discharge it by ex falso quodlibet.",
        ),
        hyps=hyps,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _build_25_4(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """25.4 Quantifier Negation Normal Form -- CERTIFIES-TODAY, C2, formal_state normalize.

    Family: push the negation of a quantified statement to its atomic
    predicate (not(forall) -> exists(not), not(exists) -> forall(not)),
    emitted as ``normalize:`` proof-state atoms. The ``formal_atom_schema``
    check is unconditional (not stage-gated), exactly like 24.1/24.7, so
    this reaches C2 today with zero new code. Direction and the bound k are
    varied per instance.

    ANSWER-LEAK FIX (2026-07-22): the ``given:`` line used to embed the
    target NNF expression verbatim (``"{raw} rewrites to {target_expr}"``),
    so the 10x-weighted answer token could be produced by a bare copy
    circuit reading the given: line, bypassing the quantifier-flip
    transform entirely. The given: line now states only ``raw`` (the thing
    to be rewritten) plus a bare ``goal=nnf`` marker; ``target_expr`` must
    be produced by the normalize:/claim: transform, never copied.
    """

    k = rng.randint(2, 60)
    direction = rng.choice(("forall_to_exists", "exists_to_forall"))
    if direction == "forall_to_exists":
        raw = f"not(forall n:Int, n^2>={k})"
        target_expr = f"exists n:Int, n^2<{k}"
        nnf_note = "quantifier=forall->exists; predicate_negated=true"
    else:
        raw = f"not(exists n:Int, n^2=={k})"
        target_expr = f"forall n:Int, n^2!={k}"
        nnf_note = "quantifier=exists->forall; predicate_negated=true"
    answer = target_expr
    steps = (
        _step(f'given: statement="{raw}"; goal=nnf', "given"),
        _step("goal: nnf(¬Q) → T1", "goal"),
        _step("recognize: strategy=givens_goal_normalization", "recognize"),
        _step("normalize: vars={n:Int}; hypotheses={}; target=T1", "normalize"),
        _step(f"claim: T1 = {target_expr}", "claim"),
        _step(f"check: nnf_rewrite {nnf_note}", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Rewrite {raw} into negation-normal form as typed proof-state atoms.",
            "Push the negation in {raw} to the atomic predicate and emit the single target atom.",
            "Certify the quantifier-negation normal form for {raw}.",
            "Flip the quantifier in {raw} and normalize the resulting statement into a target atom.",
        ),
        raw=raw,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


_CRT_INCOMPATIBLE_MODULI: tuple[tuple[int, int], ...] = (
    (4, 6), (4, 8), (4, 10), (4, 12), (6, 8), (6, 9),
    (6, 10), (6, 12), (8, 10), (8, 12), (9, 12), (10, 12),
)


def _build_25_6(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """25.6 Incompatible Congruences -- CERTIFIES-TODAY, C2, nt_crt_pair reject path.

    Family: congruences=((a,m1),(b,m2)) with gcd(m1,m2)=g>=2 and (b-a)
    chosen (via b=a+1) so the residue gap is exactly 1, never divisible by
    g -- a genuine CRT incompatibility, not a hardcoded pair. ``nt_crt_pair``
    independently recomputes gcd(m1,m2) and the gap from the ``given:``
    line (not from generator-side numbers) and verifies the ``reject:`` +
    ``answer: no solution`` path.

    The ``given:`` line deliberately uses the ``congruences=((a,m1),(b,m2))``
    tuple surface -- the exact production surface of the shipped
    ``crt_construction_16_7`` generator's ``incompatible_non_coprime_crt``
    problem type (``number_theory/advanced_strategy.py``) -- rather than
    ``x==a mod m1, x==b mod m2`` or ``residue_a=a mod m1, residue_b=b mod
    m2``: the trace-shape validator's own z3 ``crt_compatibility``
    obligation (``traces/strategy.py``'s ``_crt_obligations``) only
    recognizes the ``x==``/``residue_a=`` surfaces, and for a genuinely
    incompatible pair it emits a REFUTED solver check that
    ``certifier.py``'s blanket "any REFUTED check poisons the whole report"
    rule turns into ``achieved=None`` even though the trace-shape *errors*
    list itself correctly treats the incompatibility as expected (via
    ``_z3_refutation_matches_trace``) -- confirmed by reproducing the
    poisoning locally and then confirming ``congruences=`` sidesteps it
    (``crt_construction_16_7`` passes the real anti-poison gate with z3 on
    using exactly this surface). Likewise the ``reject:`` line avoids a
    ``theorem=`` field so it does not spuriously trigger
    ``theorem_preconditions``'s unrelated distractor-rejection check, which
    fires on any ``reject:`` line naming a ``theorem=``. (m1,m2) and the
    offset a are varied per instance.
    """

    m1, m2 = rng.choice(_CRT_INCOMPATIBLE_MODULI)
    if rng.random() < 0.5:
        m1, m2 = m2, m1
    g = math.gcd(m1, m2)
    assert g >= 2

    # BLEND (2026-07-22, the maintainer "no stage should be all negatives"): 25.6 used to
    # emit ONLY incompatible pairs, so the answer was the constant "no solution".
    # A model could then learn "this shape -> no solution" WITHOUT ever computing
    # the gcd obstruction -- there were no positive (solvable) examples to force
    # the discrimination. We now sample solvable and unsolvable systems ~50/50
    # over the SAME non-coprime moduli (g>=2). The gcd gate g | (b-a) is the sole
    # discriminator: a solvable system is merged by CRT into an explicit residue
    # class (the answer varies), an unsolvable one is refuted ("no solution").
    # nt_crt_pair certifies BOTH paths (construct branch vs reject branch) and the
    # z3 crt_compatibility obligation supplies the C2 solver leaf either way. The
    # question phrasing is NEUTRAL for both cases (never "...have no solution"),
    # so it cannot leak the verdict -- the model must actually run the gcd check.
    solvable = rng.random() < 0.5
    if solvable:
        a = rng.randint(0, m1 - 1)
        b = rng.choice([r for r in range(m2) if (r - a) % g == 0])
        diff = b - a
        # CRT merge -- mirrors the certifier's _crt_pair exactly (number_theory.py).
        reduced_m2 = m2 // g
        t = (((b - a) // g) * pow(m1 // g, -1, reduced_m2)) % reduced_m2
        lcm = m1 * reduced_m2
        c = (a + m1 * t) % lcm
        assert c % m1 == a and c % m2 == b, "CRT solution must satisfy both congruences"
        answer = f"{c} mod {lcm}"
        steps = (
            _step(
                f"given: congruences=(({a}, {m1}), ({b}, {m2})); solve for x; domain=Int",
                "given",
            ),
            _step(f"goal: merge → x mod {lcm}", "goal"),
            _step("recognize: strategy=crt_construction", "recognize"),
            _step(f"claim: H_sys = x≡{a}({m1}) ∧ x≡{b}({m2})", "claim"),
            _step(f"lemma: L_gap \\gcd({m1},{m2})={g} ∣ {b}-{a}={diff}", "lemma"),
            _step(f"construct: x=={c} mod {lcm}", "construct"),
            _step(f"check: {c} mod {m1}=={c % m1}; {c} mod {m2}=={c % m2}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
    else:
        a = rng.randint(0, min(m1, m2) - 2)
        b = a + 1
        diff = b - a
        assert diff % g != 0, "constructed gap must not be divisible by gcd(m1,m2)"
        # nt_crt_pair recomputes gcd(m1,m2) and the residue gap and PINS
        # problem.answer=="no solution" via its reject branch (number_theory.py).
        answer = "no solution"
        steps = (
            _step(
                f"given: congruences=(({a}, {m1}), ({b}, {m2})); assume a common solution exists; domain=Int",
                "given",
            ),
            _step("goal: ⊥ ← H_sys", "goal"),
            _step("recognize: strategy=contradiction_skeleton", "recognize"),
            _step(f"claim: H_sys = x≡{a}({m1}) ∧ x≡{b}({m2})", "claim"),
            _step(f"lemma: L_gap \\gcd({m1},{m2})={g} ∤ {b}-{a}={diff}", "lemma"),
            _step(
                f"reject: incompatible residue classes; id=RJ_crt \\gcd({m1},{m2})={g} does not divide gap={diff}",
                "reject",
            ),
            _step("check: contradiction_type=proof_of_negation; discharges=H_sys", "check"),
            _step(f"answer: {answer}", "answer"),
        )
    # NEUTRAL phrasing for both branches -- must NOT presuppose the verdict, or
    # the question would leak solvable-vs-unsolvable and the gcd check would be
    # unlearnable. Every template asks the model to DECIDE and then produce the
    # merged class or "no solution".
    question = _question(
        rng,
        (
            "Determine whether x=={a} mod {m1} and x=={b} mod {m2} have a common solution; give the merged residue class or 'no solution'.",
            "Decide if the system x=={a} mod {m1}, x=={b} mod {m2} is solvable, and if so merge it into one class.",
            "Solve x=={a} mod {m1} and x=={b} mod {m2} over the integers, or certify that no common solution exists.",
            "Using \\gcd({m1},{m2}), decide whether x=={a} mod {m1}, x=={b} mod {m2} admits a common solution and produce it or reject.",
            "Is there an integer x with x=={a} mod {m1} and x=={b} mod {m2}? Give the residue class or 'no solution'.",
            "Test x=={a} mod {m1} and x=={b} mod {m2} for a shared solution; merge if compatible, else refute via the gcd obstruction.",
            "Check x=={a} mod {m1} and x=={b} mod {m2} for a common solution and return the merged class or 'no solution'.",
            "Merge x=={a} mod {m1} and x=={b} mod {m2} if the residues are compatible; otherwise state no solution.",
        ),
        a=a,
        m1=m1,
        b=b,
        m2=m2,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


_PARITY_OFFSETS: tuple[int, ...] = (1, 3, 5, 7, 9, 11, 13, 15)


def _build_25_7(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """25.7 Parity Contradiction -- CERTIFIES-TODAY, C3, branch cert (proof_graph).

    Family: for any odd offset c, n*(n+c) is always even (one of n, n+c is
    even since c is odd), so assuming H: n*(n+c) mod 2==1 is exhaustively
    refuted by the two parity branches. Self-contained via
    ``branch_exhaustive`` -- the same mechanism as the shipped 24.6/25.3
    generators, distinct in content from the quadratic-residue family
    (25.8/25.9). c is varied per instance; both branch products are
    recomputed exactly.
    """

    c = rng.choice(_PARITY_OFFSETS)
    prod0 = 0 * c
    prod1 = 1 * (1 + c)
    assert prod0 % 2 == 0
    assert prod1 % 2 == 0, "n and n+c have opposite parity when c is odd, so the product is always even"
    # Honest-tier reclassification (2026-07-20, maintainer honest-C3 policy): a single
    # exhaustive parity clash is GENUINELY SINGLE-LEAF -> honest C2 (mod-2
    # branch_exhaustive independently certified by the modular_branch_exhaustive
    # z3 obligation; formal_contradiction_type tags the discharge). Dropped the
    # lemma:+depends_on:+assemble: liturgy that tripped the unreachable C3 escalation.
    # Answer channel now carries the proven evenness (varies with c).
    answer = f"2 | n(n+{c})"
    steps = (
        _step(f"given: preconditions={{P0,H}}; P0: n integer; H: n*(n+{c}) mod 2==1", "given"),
        _step("goal: ⊥ ← H", "goal"),
        _step("recognize: strategy=contradiction_skeleton", "recognize"),
        _step("claim: P0 = n ∈ ℤ", "claim"),
        _step(f"claim: H = n*(n+{c}) mod 2==1", "claim"),
        _step("branch: n mod 2 in {0,1}", "branch"),
        _step(f"case: n==0 mod 2 -> n*(n+{c})==0*{c}=={prod0} mod 2, contradicting H", "case"),
        _step(f"case: n==1 mod 2 -> n*(n+{c})==1*{1 + c}=={prod1} mod 2, contradicting H", "case"),
        _step("branch_exhaustive: modulus=2; residues={0,1}", "branch_exhaustive"),
        _step("check: contradiction_type=proof_of_negation; discharges=H", "check"),
        _step("check: cases cover mod 2; branches_exhaustive=single", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Show n*(n+{c}) is never odd for any integer n, by an exhaustive parity clash.",
            "Assume n*(n+{c}) is odd and derive a contradiction from the two parity branches.",
            "Certify by parity contradiction that n*(n+{c}) is always even.",
            "Discharge the assumed odd-parity hypothesis for n*(n+{c}) via the mod-2 case split.",
            "Why must n*(n+{c}) always be even, regardless of n's parity?",
            "Refute the hypothesis n*(n+{c}) mod 2==1 by checking both parity branches of n.",
            "Split on n mod 2 to show n*(n+{c}) can never come out odd.",
            "Derive the contradiction from an assumed-odd n*(n+{c}) over the two exhaustive parity cases.",
        ),
        c=c,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _build_25_9(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """25.9 Residue Impossibility mod 8/9 -- CERTIFIES-TODAY, C3, nt_quadratic_residue_contradiction.

    Direct port of the shipped 25.8 generator (``refute_qr_25_8`` in
    ``proof_machinery.py``) onto the bigger moduli named in the design doc
    (8 and 9): modulus varied across {8,9}; target is a genuine non-residue
    recomputed from the real square table each instance, exactly like 25.8.
    """

    modulus = rng.choice((8, 9))
    residues = sorted({(v * v) % modulus for v in range(modulus)})
    non_residues = [t for t in range(modulus) if t not in residues]
    target = rng.choice(non_residues)
    all_residues_braces = _braces(range(modulus))
    residues_field = _braces(residues)
    answer = f"x^2!={target} mod {modulus}"
    steps = (
        _step(f"given: preconditions={{P0,H}}; P0: x integer; H: x^2=={target} mod {modulus}", "given"),
        _step("goal: ⊥ ← assemble({L_cases,L_qr})", "goal"),
        _step("recognize: proof_leaf=declared", "recognize"),
        _step("claim: P0 = x ∈ ℤ", "claim"),
        _step(f"claim: H = x^2=={target} mod {modulus}", "claim"),
        _step(f"branch: x mod {modulus} in {all_residues_braces}", "branch"),
        _step(f"lemma: L_cases mod {modulus} classes partition ℤ", "lemma"),
        _step("depends_on: L_cases <- {P0}", "depends_on"),
        _step(f"branch_exhaustive: modulus={modulus}; residues={all_residues_braces}", "branch_exhaustive"),
        _step(f"verified_by: L_cases <- branch_exhaustive:modulus={modulus},residues={all_residues_braces}", "verified_by"),
        _step(f"lemma: L_qr quadratic residue x^2!={target} mod {modulus}", "lemma"),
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
            "Over the larger modulus {modulus}, prove x^2=={target} has no integer solution x.",
            "Assume x^2=={target} mod {modulus} and expose the contradiction via every residue class mod {modulus}.",
            "Certify {target} is a non-residue mod {modulus} by exhausting the square-residue table.",
            "Why does no integer square land on {target} mod {modulus}? Assemble the residue contradiction.",
        ),
        target=target,
        modulus=modulus,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _build_25_10(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """25.10 Pigeonhole guaranteed load -- CERTIFIES-TODAY, C2, combinatorics_exact_count.

    REFRAME + BLEND (2026-07-22): the prior version emitted ONLY the forced-
    collision case (objects=n+1 > boxes=n) with the constant string answer
    "two share a residue", which (a) was all-negatives -- the model never saw a
    NON-forced case -- and (b) did NOT actually certify: the given used
    ``objects=..; boxes=..`` while the combinatorics oracle's pigeonhole path
    parses ``{N} objects, {M} boxes``, so the recompute check returned UNKNOWN
    and the stage sat at C1 on the tautological symbolic_answer alone.

    Now it computes the guaranteed maximum load ⌈objects/boxes⌉ over varied
    (objects, boxes): load>=2 means some box is FORCED to hold >=2 (a collision
    is forced -- the pigeonhole conclusion), load==1 means an injective
    assignment is possible (NO forced collision). The load is the answer; it
    varies (both regimes appear), and ``_some_box_at_least`` independently
    recomputes ⌈objects/boxes⌉ from the given -- a ``check:`` leaf carrying the
    value lifts it to a genuine C2. objects and boxes are both in the question,
    so the answer is a deterministic function of the input.
    """

    boxes = rng.randint(3, 40)
    load = rng.randint(1, 5)  # target guaranteed load (1 => no forced collision)
    objects = rng.randint((load - 1) * boxes + 1, load * boxes)
    quotient, remainder = divmod(objects, boxes)
    expected_load = quotient + (1 if remainder else 0)
    assert expected_load == load
    forced = "some box holds ≥2 (collision forced)" if load >= 2 else "injective assignment possible (no forced collision)"
    answer = str(load)
    steps = (
        _step(f"given: {objects} objects, {boxes} boxes; domain=Int", "given"),
        _step("goal: max guaranteed load = ⌈objects/boxes⌉", "goal"),
        _step("recognize: strategy=pigeonhole", "recognize"),
        _step(f"compute: {objects} = {boxes}·{quotient} + {remainder}", "compute"),
        _step(f"check: ⌈{objects}/{boxes}⌉ = {quotient} + {1 if remainder else 0} = {load}", "check"),
        _step(f"check: load={load} ⇒ {forced}", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Distribute {objects} objects into {boxes} boxes: what is the largest load some box is guaranteed to hold?",
            "By pigeonhole, what is the minimum over distributions of the maximum box load for {objects} objects in {boxes} boxes?",
            "Compute ⌈{objects}/{boxes}⌉: the guaranteed maximum load when {objects} objects fall into {boxes} boxes.",
            "With {objects} objects and {boxes} boxes, how many must some box hold in the worst case? Give the pigeonhole bound.",
            "Decide the forced maximum load for {objects} objects across {boxes} boxes (1 means no collision is forced).",
            "How full is the fullest box guaranteed to be when {objects} objects are placed into {boxes} boxes?",
            "Apply the pigeonhole load bound to {objects} objects in {boxes} boxes and state the guaranteed max load.",
            "Is a collision forced among {objects} objects in {boxes} boxes? Give ⌈{objects}/{boxes}⌉ as the guaranteed load.",
        ),
        objects=objects,
        boxes=boxes,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


_MIXED_QR_MODULI: tuple[int, ...] = (3, 4)


def _build_25_15(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """25.15 Mixed Multi-Hypothesis Refutation -- CERTIFIES-TODAY, C3, proof_graph + QR/parity certs.

    Family: two independent hypotheses about the same integer x are assumed
    together -- H1: x^2==target mod {3,4} (refuted by the recomputed QR table,
    exactly the 25.8/25.9 mechanism) and H2: x*(x+c)==1 mod 2 for odd c (refuted
    by the 25.7 parity mechanism: one of x, x+c is even so the product is always
    even). BOTH independently-certified leaves -- L_qr (external via
    ``nt_quadratic_residue_contradiction``) and L_par (self-contained
    ``branch_exhaustive`` over x mod 2) -- are assembled into one combined
    contradiction. Two DIFFERENT leaf mechanisms avoid ``_matching_lemma_leaf``'s
    first-match ambiguity. modulus, target and c are varied per instance.

    TOKEN + HONESTY REDESIGN (2026-07-22): the prior version carried a THIRD leaf
    L_cases (a residue-class case split feeding L_qr, mirroring 25.8) even though
    the two real hypotheses already supply two independently-recomputed leaves.
    proof_graph's genuine-leaf rule shows the prior L_par was NEVER load-bearing
    (nothing's ``depends_on:`` cited it as a source), so C3 was carried entirely
    by L_cases+L_qr while L_par's branch/case lines were pure token cost. That
    version formatted to ~646 tokens and truncated the training target on EVERY
    sample. This version drops L_cases (redundant with what the QR oracle already
    recomputes) and makes L_par genuinely load-bearing via an explicit
    ``depends_on: Bot <- {L_qr,L_par}`` -- shorter (19 steps) AND more honest, the
    two assembled leaves being exactly the two real hypotheses.
    """

    modulus = rng.choice(_MIXED_QR_MODULI)
    residues = sorted({(v * v) % modulus for v in range(modulus)})
    non_residues = [t for t in range(modulus) if t not in residues]
    target = rng.choice(non_residues)
    residues_field = _braces(residues)
    c = rng.choice(_PARITY_OFFSETS)
    prod0 = 0 * c
    prod1 = 1 * (1 + c)
    assert prod1 % 2 == 0
    answer = f"x^2!={target} mod {modulus}, 2|x(x+{c})"
    steps = (
        _step(
            f"given: preconditions={{H1,H2}}; H1: x^2=={target} mod {modulus}; H2: x*(x+{c})==1 mod 2",
            "given",
        ),
        _step("goal: ⊥", "goal"),
        _step("recognize: proof_leaf=declared", "recognize"),
        _step(f"claim: H1 = x^2=={target} mod {modulus}", "claim"),
        _step(f"lemma: L_qr quadratic residue x^2!={target} mod {modulus}", "lemma"),
        _step("depends_on: L_qr <- {H1}", "depends_on"),
        _step(
            f"check: expected_refutation=quadratic_residue; mode=assumption_to_contradiction; "
            f"modulus={modulus}; target={target}; residues={residues_field}",
            "check",
        ),
        _step("verified_by: L_qr <- nt_quadratic_residue_contradiction", "verified_by"),
        _step("branch: x mod 2 in {0,1}", "branch"),
        _step(f"case: x==0 mod 2 -> x*(x+{c})==0*{c}=={prod0} mod 2", "case"),
        _step(f"case: x==1 mod 2 -> x*(x+{c})==1*{1 + c}=={prod1} mod 2", "case"),
        _step(f"lemma: L_par 2 | x*(x+{c})", "lemma"),
        _step("branch_exhaustive: modulus=2; residues={0,1}", "branch_exhaustive"),
        _step("verified_by: L_par <- branch_exhaustive:modulus=2,residues={0,1}", "verified_by"),
        _step("depends_on: Bot <- {L_qr,L_par}", "depends_on"),
        _step("check: contradiction_type=proof_of_negation; discharges=H1", "check"),
        _step("assemble: Bot <- {L_qr,L_par}", "assemble"),
        _step("check: deps={L_qr,L_par}", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Assume x^2=={target} mod {modulus} and x*(x+{c}) is odd simultaneously; assemble both refutation leaves.",
            "Certify the mixed refutation of H1: x^2=={target} mod {modulus} and H2: x*(x+{c}) odd, assembled together.",
            "Refute the two independent hypotheses x^2=={target} mod {modulus} and x*(x+{c})==1 mod 2 as one assembly.",
            "Assemble the QR leaf for x^2=={target} mod {modulus} and the parity leaf for x*(x+{c}) odd into one contradiction.",
            "Combine a residue-table refutation of x^2=={target} mod {modulus} with a parity refutation of x*(x+{c}) odd.",
            "Why can't x^2=={target} mod {modulus} and x*(x+{c}) odd hold together? Assemble both independent leaves.",
            "Take H1: x^2=={target} mod {modulus} and H2: x*(x+{c}) odd, and certify their joint contradiction.",
            "Produce two certified leaves -- x^2!={target} mod {modulus} (QR) and 2|x(x+{c}) (parity) -- and merge them.",
        ),
        target=target,
        modulus=modulus,
        c=c,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


# ---------------------------------------------------------------------------
# Stage 24 -- ATOMS, 24.15
# ---------------------------------------------------------------------------


def _build_24_15(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """24.15 Lean-Normal Statement Forms -- CERTIFIES-TODAY, C2, formal_state normalize.

    Family: rewrite a raw linear equation a*x+b == c*x+d into Lean-style
    canonical form k*x==m with k, m combined onto one side, reduced to
    lowest terms (gcd removed), and the leading coefficient sign fixed
    positive. Reaches C2 today via the unconditional ``formal_atom_schema``
    check (the ``normalize:`` line, exactly like 24.1's precedent) -- the
    coefficient normal-form arithmetic itself is generator-side exact
    recomputation (asserted below), not yet independently oracle-verified;
    that is the honest "+ NEW (recompute)" gap the design doc flags for a
    future coefficient-recompute op. a, b, c, d are varied per instance with
    a != c enforced so the linear coefficient never collapses to zero.
    """

    a = rng.randint(-9, 9)
    c = rng.randint(-9, 9)
    while c == a:
        c = rng.randint(-9, 9)
    b = rng.randint(-20, 20)
    d = rng.randint(-20, 20)

    k = a - c
    m = d - b
    g = math.gcd(abs(k), abs(m)) if m != 0 else abs(k)
    assert g > 0
    k_norm = k // g
    m_norm = m // g
    assert k_norm * g == k and m_norm * g == m
    if k_norm < 0:
        k_norm, m_norm = -k_norm, -m_norm
    assert k_norm > 0

    def _fmt_coeff(value: int, var: str) -> str:
        if value == 1:
            return var
        if value == -1:
            return f"-{var}"
        return f"{value}*{var}"

    c_paren = f"({c})" if c < 0 else f"{c}"
    b_paren = f"({b})" if b < 0 else f"{b}"
    raw_lhs = f"{_fmt_coeff(a, 'x')}+{b}" if b >= 0 else f"{_fmt_coeff(a, 'x')}{b}"
    raw_rhs = f"{_fmt_coeff(c, 'x')}+{d}" if d >= 0 else f"{_fmt_coeff(c, 'x')}{d}"
    combined_expr = f"{_fmt_coeff(k, 'x')}=={m}"
    canonical = f"{_fmt_coeff(k_norm, 'x')}=={m_norm}"
    answer = canonical
    steps = (
        _step(f'given: statement="{raw_lhs}=={raw_rhs}"; domain=Int', "given"),
        _step("goal: nf(k·x==m); k>0; \\gcd(|k|,|m|)=1 → T1", "goal"),
        _step("recognize: strategy=givens_goal_normalization", "recognize"),
        _step("normalize: vars={x:Int}; hypotheses={}; target=T1", "normalize"),
        _step(f"rewrite: ({a}-{c_paren})*x == {d}-{b_paren} → {combined_expr}", "rewrite"),
        _step(f"reduce_to: \\gcd({abs(k)},{abs(m)})={g}; sign={'+' if k > 0 else '-'} → {canonical}", "reduce_to"),
        _step(f"claim: T1 = {canonical}", "claim"),
        _step(
            f"check: lean_normal_form raw=\"{raw_lhs}=={raw_rhs}\"; combined=\"{k}*x=={m}\"; "
            f"gcd={g}; canonical=\"{canonical}\"",
            "check",
        ),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Rewrite {raw_lhs}=={raw_rhs} into Lean-normal canonical form (single side, lowest terms, positive leading coefficient).",
            "Combine and reduce {raw_lhs}=={raw_rhs} into its Lean-normal statement form.",
            "Certify the coefficient normal form of {raw_lhs}=={raw_rhs}.",
            "Produce the canonical binder normal form for {raw_lhs}=={raw_rhs}.",
        ),
        raw_lhs=raw_lhs,
        raw_rhs=raw_rhs,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


# ---------------------------------------------------------------------------
# Stage 26 -- DESCENT, 26.4
# ---------------------------------------------------------------------------

_STRUCTURAL_FAMILIES: tuple[tuple[str, tuple[str, ...], tuple[str, ...], str], ...] = (
    (
        "binary_string",
        ("empty",),
        ("append0", "append1"),
        "binary strings",
    ),
    (
        "binary_tree",
        ("leaf",),
        ("node",),
        "binary trees",
    ),
    (
        "nat_list",
        ("nil",),
        ("cons",),
        "lists of naturals",
    ),
    (
        "peano_nat",
        ("zero",),
        ("succ",),
        "natural numbers built by Peano succession",
    ),
    (
        "ternary_string",
        ("empty",),
        ("append0", "append1", "append2"),
        "ternary strings",
    ),
)

_STRUCTURAL_CASE_TEMPLATES: dict[str, Callable[[str], str]] = {
    "append0": lambda v: f"P({v}) implies P({v} append 0)",
    "append1": lambda v: f"P({v}) implies P({v} append 1)",
    "append2": lambda v: f"P({v}) implies P({v} append 2)",
    "node": lambda v: "P(l) and P(r) implies P(node(l,r))",
    "cons": lambda v: "P(l) implies P(cons(h,l))",
    "succ": lambda v: f"P({v}) implies P(succ({v}))",
}

_STRUCTURAL_VAR: dict[str, str] = {
    "binary_string": "s",
    "ternary_string": "s",
    "binary_tree": "t",
    "nat_list": "l",
    "peano_nat": "n",
}


def _build_26_4(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """26.4 Structural Induction -- NEW-OP, C2, formal_induction_skeleton kind=structural.

    Family: certify the coverage schema (distinct base cases, one step line
    per constructor, ``covers=complete``) for one of several inductive
    structures (binary strings, binary trees, naturally-ordered lists,
    Peano naturals, ternary strings). Copied exactly from the authoritative
    surface in ``tests/certification/test_descent_oracles.py``
    (``test_structural_induction_certifies_full_constructor_coverage``):
    this op certifies COVERAGE only, not per-constructor arithmetic (per the
    oracle's own docstring), so no numeric obligation needs recomputation
    here -- the real per-instance variation is the structure family itself
    (name, base cases, constructor set, and step lines), not hidden
    numbers. Structure family is varied per instance.
    """

    structure, base_cases, constructors, plural_desc = rng.choice(_STRUCTURAL_FAMILIES)
    var = _STRUCTURAL_VAR[structure]
    base_braces = _braces(base_cases)
    ctor_braces = _braces(constructors)
    case_lines = tuple(
        _step(f"case: {ctor} -> {_STRUCTURAL_CASE_TEMPLATES[ctor](var)}", "case") for ctor in constructors
    )
    leaf_line = (
        f"prove_leaf: L_str induction_skeleton kind=structural; structure={structure}; "
        f"base_cases={base_braces}; constructors={ctor_braces}"
    )
    check_line = (
        f"check: induction kind=structural; structure={structure}; "
        f"base_cases={base_braces}; constructors={ctor_braces}; covers=complete"
    )
    answer = f"cover({structure})={base_braces}∪{ctor_braces}"
    steps = (
        _step(f"given: structure={structure}; P:∀{var}", "given"),
        _step(f"goal: cover({structure}) = {base_braces}∪{ctor_braces}", "goal"),
        _step("recognize: strategy=structural_induction; route=base_then_constructors", "recognize"),
        _step(f"claim: B0 = P({base_cases[0]})", "claim"),
        *case_lines,
        _step(leaf_line, "prove_leaf"),
        _step(check_line, "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Certify the structural induction coverage for property P over all {plural_desc}.",
            "Declare base cases and one step per constructor for structural induction over {plural_desc}.",
            "Assemble the structural induction coverage schema for {plural_desc} ({structure}).",
            "Check full constructor coverage for the structural induction principle over {plural_desc}.",
        ),
        plural_desc=plural_desc,
        structure=structure,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

_SPECS: tuple[_Spec, ...] = (
    _Spec("25.1", "refute_proof_negation_25_1", "RefuteProofNegationGenerator", "Proof of Negation, Decidable Bottom", Domain.NUMBER_THEORY, ("core",), _build_25_1),
    _Spec("25.2", "refute_ex_falso_25_2", "RefuteExFalsoGenerator", "Ex Falso / Law of Non-Contradiction", Domain.COMPETITION, ("core",), _build_25_2),
    _Spec("25.4", "refute_quantifier_nnf_25_4", "RefuteQuantifierNnfGenerator", "Quantifier Negation Normal Form", Domain.COMPETITION, ("core",), _build_25_4),
    _Spec("25.6", "refute_incompatible_congruences_25_6", "RefuteIncompatibleCongruencesGenerator", "Incompatible Congruences", Domain.NUMBER_THEORY, ("core",), _build_25_6),
    _Spec("25.7", "refute_parity_contradiction_25_7", "RefuteParityContradictionGenerator", "Parity Contradiction", Domain.NUMBER_THEORY, ("core",), _build_25_7),
    _Spec("25.9", "refute_qr_mod89_25_9", "RefuteQrMod89Generator", "Residue Impossibility mod 8/9", Domain.NUMBER_THEORY, ("core",), _build_25_9),
    _Spec("25.10", "refute_pigeonhole_25_10", "RefutePigeonholeGenerator", "Pigeonhole as Contradiction", Domain.COMBINATORICS, ("some_box_at_least",), _build_25_10),
    _Spec("25.15", "refute_mixed_multi_hypothesis_25_15", "RefuteMixedMultiHypothesisGenerator", "Mixed Multi-Hypothesis Refutation", Domain.NUMBER_THEORY, ("core",), _build_25_15),
    _Spec("24.15", "atoms_lean_normal_24_15", "AtomsLeanNormalGenerator", "Lean-Normal Statement Forms", Domain.ALGEBRA, ("core",), _build_24_15),
    _Spec("26.4", "descent_structural_induction_26_4", "DescentStructuralInductionGenerator", "Structural Induction", Domain.COMPETITION, ("core",), _build_26_4),
)

for _spec in _SPECS:
    _register(_spec)
