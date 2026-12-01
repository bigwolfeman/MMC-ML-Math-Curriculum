"""Stage 24-25 proof-machinery generators (ATOMS / REFUTE), Wave B2.

This module implements the SECOND batch of proof-machinery substages: the
ones that certify against the NEW-OP verifiers shipped for
``formal_nd.py`` (``formal_nd_schema``, ``formal_contradiction_type``,
``formal_refutation_witness`` / ``formal_witness_check``,
``formal_unfold_check``, ``formal_rewrite_chain``) and ``number_theory.py``
(``nt_euclid_witness``, the shared ``nt_descent_measure_decrease`` wf
surface), per
``.agents/notes/archived/ai-notes/07-10-2026/Stage-25-28-Proof-Design/TRACES.md`` Appendix A. The
exact certifying surface for every builder here was copied from the real
unit tests (``tests/certification/test_formal_nd_oracles.py``,
``tests/certification/test_descent_oracles.py``) rather than re-derived
from the design doc prose, per the ground-truth rule: the oracle code (and
its tests) is authoritative, the doc is intent.

Architecture mirrors ``proof_machinery.py`` (the Wave-B1 module): a frozen
``_Spec`` describes each substage, ``_ProofBase`` is the thin
``ProblemGenerator`` shim that dispatches to a dedicated builder function
per substage, and ``_register`` wires each spec into ``GeneratorRegistry``.

Every generator here is gated by
``scripts/certify_stage_samples.py --stage <id> --expect <Clevel>`` before
being considered shipped -- see each builder's docstring for the oracle it
targets and the certification level it reaches.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Callable, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry

__all__: list[str] = []


# ---------------------------------------------------------------------------
# Shared helpers (self-contained -- this module intentionally does not
# import from proof_machinery.py to stay a disjoint, collision-free unit).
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
# Stage 24 -- ATOMS (formal proof-state atoms), Wave B2 substages
# ---------------------------------------------------------------------------


def _build_24_4(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """24.4 forward-rewrite-chain -- NEW-OP, C2, ``formal_rewrite_chain``.

    Family: (a+k*b)^2 - (a-k*b)^2 = 4*k*a*b, a true polynomial identity for
    every integer k (expand: a^2+2kab+k^2b^2 minus a^2-2kab+k^2b^2 = 4kab).
    k is varied per instance so the target polynomial's coefficient varies;
    every expression on every ``rewrite:`` line is polynomial-identical to
    the declared target, exactly as ``formal_rewrite_chain`` recomputes.

    KNOWN ISSUE (raised 2026-07-22, deferred by the maintainer the same day, REPAIRED
    2026-08-01 as queue entry D-3) -- answer leak into ``given:``. The ``given:``
    line used to state ``"{expand_lhs} = {target}"``, i.e. the derived RHS
    ``4*k*a*b`` (which is also the 10x-weighted answer) was handed to the model
    as an input premise. A copy circuit could therefore reproduce the answer
    WITHOUT performing the two-step expansion the substage is meant to teach --
    the same family as 25.4's NNF leak, just lower-stakes (the RHS is a
    well-known identity). See memory ``proof-band-answer-leak-24-4`` for the
    broader pattern to watch for in future stages.

    The repair had to be made in TWO places, because the ``given:`` line was
    only the smaller half:

    1. ``given:`` now states the LHS alone, so the RHS has to come out of the
       rewrite edges.
    2. **All eight question templates also stated the answer** -- and stated it
       WRONG. They interpolated ``4{k}ab``, juxtaposing the literal ``4`` and
       the literal ``k`` with no operator, so k=8 rendered ``48ab`` where the
       identity gives ``32ab``. Every draw therefore asked the model to certify
       a false equation and then rewarded it for answering something else. That
       is the ``24.4 questions strip the *`` defect in CLAUDE.md; it is not
       cosmetic. The templates now name the *procedure* (expand this difference
       of squares, one certified rewrite per line) and never the result, which
       is what the pretraining contract asks for: the question fixes the
       procedure, the computation produces the value.

    Groundedness after the repair is unchanged: the answer is a function of k,
    k is stated in the question by every template, and the trace shape is fixed
    at given/goal/recognize/rewrite/rewrite/check/answer for every draw. Gated
    by ``tests/generators/test_proof_machinery_24_4_answer_leak.py``.
    """

    k = rng.randint(2, 12)
    target = f"4*{k}*a*b"
    expand_lhs = f"(a+{k}*b)^2 - (a-{k}*b)^2"
    expand_mid = f"(a^2+2*{k}*a*b+{k}^2*b^2) - (a^2-2*{k}*a*b+{k}^2*b^2)"
    answer = target
    steps = (
        # No `= {target}` here: the target is what the chain has to produce.
        _step(f'given: statement="{expand_lhs}"; domain=Int; k={k}', "given"),
        _step("goal: expand(statement)", "goal"),
        _step("recognize: strategy=identity_construction", "recognize"),
        _step(f"rewrite: {expand_lhs} = {expand_mid}", "rewrite"),
        _step(f"rewrite: {expand_mid} = {target}", "rewrite"),
        # `check:` is the certificate surface `formal_rewrite_chain` parses
        # (target= plus steps=); it states the target only AFTER the two
        # rewrite edges have derived it, so it is a certificate, not a premise.
        _step(f"check: rewrite_chain target={target}; steps=2", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Certify each rewrite edge in the expansion of (a+{k}b)^2-(a-{k}b)^2 as a polynomial identity.",
            "Assemble the forward rewrite chain that expands (a+{k}b)^2-(a-{k}b)^2 to a single monomial.",
            "Show every step of expanding (a+{k}b)^2-(a-{k}b)^2 and state what it lands on.",
            "Certify the equality chain expanding (a+{k}b)^2-(a-{k}b)^2, one rewrite per line.",
            "Expand (a+{k}b)^2-(a-{k}b)^2 one rewrite at a time until no square remains.",
            "Verify, edge by edge, the forward expansion of (a+{k}b)^2-(a-{k}b)^2.",
            "Produce the two-step rewrite chain that reduces (a+{k}b)^2-(a-{k}b)^2 to a monomial.",
            "What does (a+{k}b)^2-(a-{k}b)^2 rewrite to? Certify each intermediate edge.",
        ),
        k=k,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _build_24_5(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """24.5 goal-stack/conjunction-split -- NEW-OP, C2, ``formal_nd_schema``.

    Family: n>=k implies n^2>=k^2 and n^3>=k^3 (true for k>=2 by monotonicity
    of squaring/cubing on nonnegatives). k is varied per instance; the target
    conjunction T1 is split into subgoals T1a/T1b, each closed exactly once,
    then T1 itself is closed by conjunction_intro -- the goal-stack
    discipline ``formal_nd_schema`` recomputes.
    """

    k = rng.randint(2, 12)
    k2 = k * k
    k3 = k**3
    answer = f"n^2>={k2}, n^3>={k3}"
    steps = (
        _step(f'given: statement="n>={k} implies n^2>={k2} and n^3>={k3}"; domain=Int; k={k}', "given"),
        _step("goal: split(T1)->{T1a,T1b}; close_once", "goal"),
        _step("recognize: strategy=givens_goal_normalization", "recognize"),
        _step("normalize: vars={n:Int}; hypotheses={H1}; target=T1", "normalize"),
        _step(f"claim: H1 = n>={k}", "claim"),
        _step(f"claim: T1a = n^2>={k2}", "claim"),
        _step(f"claim: T1b = n^3>={k3}", "claim"),
        _step("check: nd_scope open_goals={T1,T1a,T1b}", "check"),
        _step("check: nd_close T1a by=square_monotone; open_goals={T1,T1b}", "check"),
        _step("check: nd_close T1b by=cube_monotone; open_goals={T1}", "check"),
        _step("check: nd_close T1 by=conjunction_intro; open_goals={}", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Split the conjunction target n^2>={k2} and n^3>={k3} (given n>={k}) into subgoals and close each once.",
            "Assemble the goal-stack for n>={k} implies n^2>={k2} and n^3>={k3} via conjunction split.",
            "Certify the conjunction split and closure for n>={k} implies (n^2>={k2} and n^3>={k3}).",
            "Spawn and close the two subgoals of the conjunction target at k={k}.",
            "Given n>={k}, break n^2>={k2} and n^3>={k3} into separate subgoals and discharge both.",
            "How is the conjunction n^2>={k2} and n^3>={k3} closed from n>={k}? Split it and close each half.",
            "Push the conjunction target onto the goal stack for n>={k} and close n^2>={k2}, n^3>={k3} in turn.",
            "Certify that n>={k} closes both n^2>={k2} and n^3>={k3} via a goal-stack conjunction split.",
        ),
        k=k,
        k2=k2,
        k3=k3,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


_EIGENVAR_LETTERS: tuple[str, ...] = ("n", "m", "x", "t")
_EIGENVAR_POWERS: tuple[int, ...] = (2, 4, 6, 8, 10, 12)


def _build_24_7(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """24.7 forall-intro eigenvariable -- NEW-OP (ND content), C2, ``formal_nd_schema``.

    Family: forall v:Int, v^e>=0 for even e. The bound variable v and the exponent e
    vary per instance; the eigenvariable v0 is checked fresh against the statement and
    the single open goal is closed exactly once, by writing v0^e as the square
    (v0^(e/2))^2. The deliverable is that square form, v^e=(v^(e/2))^2>=0: a fact the
    trace derives (e/2), not the claim the question states (2026-11-06, Q-DSL W4: the
    old answer `v^e>=0` was a copy of the question). It is stated in the binder v, never
    the eigenvariable (formal_nd_schema refutes an eigenvariable escaping into answer:).
    """

    v = rng.choice(_EIGENVAR_LETTERS)
    e = rng.choice(_EIGENVAR_POWERS)
    half = e // 2
    eigenvar = f"{v}0"

    def square(var: str) -> str:
        return f"({var})^2" if half == 1 else f"({var}^{half})^2"

    answer = f"{v}^{e}={square(v)}>=0"
    steps = (
        _step(f'given: statement="forall {v}:Int, {v}^{e}>=0"; domain=Int', "given"),
        _step(f"goal: forall_intro({v})->open(T1); fresh({eigenvar})", "goal"),
        _step("recognize: strategy=givens_goal_normalization", "recognize"),
        _step(f"normalize: vars={{{eigenvar}:Int}}; hypotheses={{}}; target=T1", "normalize"),
        _step(f"claim: T1 = {eigenvar}^{e} >= 0", "claim"),
        _step(f"use: forall_intro binder={v}; eigenvariable={eigenvar}; fresh={{{eigenvar}}}", "use"),
        _step(f"check: nd_scope eigenvariable={eigenvar}; fresh_in=statement; open_goals={{T1}}", "check"),
        _step(f"eval: {e}=2·{half} → {eigenvar}^{e}={square(eigenvar)}", "eval"),
        _step(f"check: nd_close T1 by=square_nonneg; open_goals={{}}", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Introduce the binder of forall {v}:Int, {v}^{e}>=0 with a fresh eigenvariable and close the goal as a square. State {v}^{e} as that square.",
            "Prove forall {v}:Int, {v}^{e}>=0 by forall-intro with a fresh eigenvariable, writing {v}^{e} as the square of a power of {v}. Give the square form.",
            "Certify forall-intro on forall {v}:Int, {v}^{e}>=0 and give the square form of {v}^{e} that closes the open goal.",
            "For forall {v}:Int, {v}^{e}>=0, open the goal with a fresh eigenvariable and close it by rewriting {v}^{e} as a square. Report the square form.",
        ),
        v=v,
        e=e,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _build_24_8(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """24.8 exists-intro witness -- NEW-OP, C2, ``formal_witness_check``.

    Family: exists n:Nat, n^2+n+K composite, witnessed at n=K (value
    K^2+2K=K*(K+2), a clean factor certificate for any K>=2). K is varied
    per instance; the witness is constructed before the existential claim,
    matching the discipline the oracle enforces.
    """

    k = rng.randint(2, 40)
    value = k * k + 2 * k
    cofactor = k + 2
    assert k * cofactor == value
    assert 1 < k < value
    answer = str(value)
    steps = (
        _step(f'given: statement="exists n:Nat, n^2+n+{k} composite"; domain=Nat', "given"),
        _step("goal: wit_before_claim(∃)", "goal"),
        _step("recognize: strategy=contradiction_skeleton", "recognize"),
        _step(f"construct: witness n={k}", "construct"),
        _step(f"prove_leaf: L_wit existence_witness poly=n^2+n+{k}; witness={k}; value={value}; factor={k}", "prove_leaf"),
        _step(f"check: witness_holds value={value}; factor={k}; cofactor={cofactor}; factor_gt_1=true; factor_lt_value=true", "check"),
        _step("conclude: ∃n : composite(value); witnessed", "conclude"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Exhibit a witness before claiming: exists n:Nat, n^2+n+{k} is composite.",
            "Prove exists n:Nat, n^2+n+{k} composite by producing the witness n={k} first.",
            "Certify the existential witness for n^2+n+{k} composite, witness-before-claim.",
            "Find and certify a witness n making n^2+n+{k} composite.",
            "Before asserting exists n:Nat, n^2+n+{k} composite, construct and verify its witness.",
            "Which n makes n^2+n+{k} composite, and how is that witness certified before the claim?",
            "Construct a natural-number witness showing n^2+n+{k} is composite for some n.",
            "Verify a factor certificate for n^2+n+{k}, then conclude the existential claim.",
        ),
        k=k,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _build_24_9(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """24.9 assumption/discharge + contradiction-type intro -- NEW-OP, C2.

    Family: n mod k==0 implies n^2 mod k^2==0 (from 24.1/24.3's family), now
    with a negated-target assumption H_neg typed via
    ``formal_contradiction_type``. k is varied per instance; the schema-only
    contradiction tag combines with the (always-verifying) ``normalize:``
    atom schema to reach C2 -- the tag alone is never sufficient.
    """

    k = rng.randint(2, 12)
    k2 = k * k
    answer = f"n^2 mod {k2}!=0"
    steps = (
        _step(f'given: statement="n mod {k}==0 implies n^2 mod {k2}==0"; domain=Int; k={k}', "given"),
        _step("goal: type(H_neg); discharge=proof_of_negation", "goal"),
        _step("recognize: strategy=givens_goal_normalization", "recognize"),
        _step("normalize: vars={n:Int}; hypotheses={H1,H2}; target=T1", "normalize"),
        _step("claim: H1 = n ∈ ℤ", "claim"),
        _step(f"claim: H2 = n mod {k} == 0", "claim"),
        _step(f"claim: T1 = n^2 mod {k2} == 0", "claim"),
        _step(f"claim: H_neg = ¬T1 : n^2 mod {k2} != 0", "claim"),
        _step("check: contradiction_type=proof_of_negation; discharges=H_neg", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Type the assumption/discharge bookkeeping for refuting n^2 mod {k2}!=0, given n mod {k}==0.",
            "Declare the negated-target assumption and its discharge tag for the k={k} divisibility fact.",
            "Certify the assumption/discharge schema for a proof-by-negation of n^2 mod {k2}==0, k={k}.",
            "Type the contradiction-intro tag over the negated target for k={k}.",
            "For k={k}, declare H_neg as the negation of the target and tag its discharge type.",
            "What typed assumption and discharge tag set up a proof-by-negation of n^2 mod {k2}==0 (k={k})?",
            "Introduce the negated-target hypothesis for the k={k} divisibility claim, with no proof content yet.",
            "Assemble the contradiction-type bookkeeping (assume, tag) for n^2 mod {k2}==0 at k={k}.",
        ),
        k=k,
        k2=k2,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _build_24_10(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """24.10 definition unfold/fold -- NEW-OP, C2, ``formal_unfold_check``.

    Family: def addK(n) := n+K; expression=addK(3)+addK(x), unfolded one
    substitution per line. K (and the generated function name) are varied
    per instance; every substitute line is checked as a single exact
    one-occurrence substitution of the declared body.
    """

    k = rng.randint(2, 19)
    name = f"add{k}"
    param = "n"
    body = f"{param}+{k}"
    expr0 = f"{name}(3)+{name}(x)"
    expr1 = f"3+{k}+{name}(x)"
    expr2 = f"3+{k}+x+{k}"
    answer = expr2
    steps = (
        _step(f"given: def {name}({param}) := {body}; expression={expr0}", "given"),
        _step(f"goal: unfold({name}); one_per_line", "goal"),
        _step("recognize: strategy=givens_goal_normalization", "recognize"),
        _step(f"substitute: unfold {name}: {expr0} -> {expr1}", "substitute"),
        _step(f"substitute: unfold {name}: {expr1} -> {expr2}", "substitute"),
        _step(f"check: unfold_chain def={name}; steps=2", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Unfold {name}(3)+{name}(x) one substitution per line, given {name}(n):=n+{k}.",
            "Certify the definition-unfold chain for {name}(3)+{name}(x) with body n+{k}.",
            "Expand {name}(n):={body_desc} across {name}(3)+{name}(x), one occurrence per line.",
            "Unfold the definition of {name} across both call sites, one substitution at a time.",
            "Given {name}(n):=n+{k}, replace each call in {name}(3)+{name}(x) with its body, one line at a time.",
            "How does {name}(3)+{name}(x) unfold step by step, using {name}(n):=n+{k}?",
            "Substitute the definition {name}(n):={body_desc} into {name}(3)+{name}(x) one call at a time.",
            "Certify each single-occurrence substitution unfolding {name}(3)+{name}(x).",
        ),
        name=name,
        k=k,
        body_desc=f"n+{k}",
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _build_24_13(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """24.13 suffices/backward-reduction -- GATE-EXT + NEW, C2, dep schema + goal-stack.

    Family: k|n implies n^2==0 mod k^2 (24.1/24.3's family), now reduced
    backward: the target T1 is replaced by the sufficient subgoal S1 (n=k*m
    for some integer m), the reduction edge is recorded via ``depends_on:``,
    and the goal stack is closed S1-then-T1. k is varied per instance.
    """

    k = rng.randint(2, 12)
    k2 = k * k
    answer = f"n={k}*m"
    steps = (
        _step(f'given: statement="k|n implies n^2==0 mod k^2"; domain=Int; k={k}', "given"),
        _step("goal: T1<-suffices(S1); record_edge", "goal"),
        _step("recognize: strategy=lemma_dependency_graph", "recognize"),
        _step("normalize: vars={n:Int}; hypotheses={H1,H2}; target=T1", "normalize"),
        _step("claim: H1 = n ∈ ℤ", "claim"),
        _step(f"claim: H2 = n mod {k} == 0", "claim"),
        _step(f"claim: T1 = n^2 mod {k2} == 0", "claim"),
        _step(f"claim: S1 = ∃m∈ℤ : n={k}*m", "claim"),
        _step("depends_on: T1 <- {S1}", "depends_on"),
        _step("check: nd_scope open_goals={T1,S1}", "check"),
        _step("check: nd_close S1 by=given_H2; open_goals={T1}", "check"),
        _step("check: nd_close T1 by=suffices_S1; open_goals={}", "check"),
        _step("check: dependency T1<-{S1}", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Replace the target n^2==0 mod {k2} by a sufficient subgoal and record the reduction edge (k={k}).",
            "Certify the backward reduction of n^2==0 mod {k2} to a sufficient subgoal, k={k}.",
            "Record the suffices-edge reducing the k={k} divisibility target to S1, then close the goal stack.",
            "Show n^2==0 mod {k2} follows once the sufficient subgoal S1 is closed, for k={k}.",
            "For k={k}, reduce n^2==0 mod {k2} backward to a sufficient condition and close both goals in order.",
            "What sufficient subgoal, once closed, discharges n^2==0 mod {k2} for k={k}?",
            "Perform a suffices-style backward reduction on the k={k} divisibility target and record the edge.",
            "Trace how S1 suffices to close T1 for the k={k} instance, then verify the goal stack empties.",
        ),
        k=k,
        k2=k2,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


# ---------------------------------------------------------------------------
# Stage 25 -- REFUTE (contradiction / refutation), Wave B2 substages
# ---------------------------------------------------------------------------


def _build_25_5(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """25.5 refute-universal-by-witness -- NEW-OP, C2, ``formal_refutation_witness``.

    Family: forall n:Nat, n^2+n+K prime, refuted at n=K (value K^2+2K=K*(K+2)
    always composite for K>=2 -- the Euler-polynomial family generalized
    from the fixed K=41 case). K is varied per instance; every arithmetic
    claim (value, factor*cofactor) is recomputed exactly.
    """

    k = rng.randint(2, 40)
    value = k * k + 2 * k
    cofactor = k + 2
    assert k * cofactor == value
    assert 1 < k < value
    answer = f"refuted by n={k}"
    steps = (
        _step(f'given: statement="forall n:Nat, n^2+n+{k} prime"; domain=Nat', "given"),
        _step("goal: refute(∀); witness(composite)", "goal"),
        _step("recognize: strategy=contradiction_skeleton", "recognize"),
        _step(f"claim: S1 = forall n in Nat, prime(n^2+n+{k})", "claim"),
        _step(f"construct: witness n={k}", "construct"),
        _step(f"compute: {k}^2+{k}+{k}={value}", "compute"),
        _step(f"compute: {value}={k}*{cofactor}", "compute"),
        _step(f"prove_leaf: L_wit refutation_witness poly=n^2+n+{k}; witness={k}; value={value}; factor={k}", "prove_leaf"),
        _step(f"check: witness_refutes value={value}; factor={k}; cofactor={cofactor}; factor_gt_1=true; factor_lt_value=true", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Refute: n^2+n+{k} is prime for every natural n.",
            "Show forall n:Nat, n^2+n+{k} prime is false, by exhibiting one composite value.",
            "Certify the refutation of n^2+n+{k} always prime via a single witness.",
            "Find and certify a witness refuting n^2+n+{k} prime for all n.",
            "Is n^2+n+{k} prime for every natural n? Disprove it with one composite instance.",
            "Produce a single n where n^2+n+{k} is composite, refuting the universal primality claim.",
            "Break the claim forall n:Nat, n^2+n+{k} prime by exhibiting and factoring one counterexample.",
            "Refute the Euler-style polynomial claim n^2+n+{k} prime using a witnessed composite value.",
        ),
        k=k,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _vieta_jump_pool() -> tuple[tuple[int, int], ...]:
    """Precompute the (root r, chain index i) instances used by 25.12.

    For k=r^2 the solutions of (a^2+b^2)/(ab+1)=k form the chain a_0=0, a_1=r,
    a_{n+1}=r^2*a_n-a_{n-1}. We jump at index i (a=seq[i], b=seq[i-1],
    a'=seq[i-2]). CRITICAL: i must be >= 4. At i=3, a'=seq[1]=r=sqrt(k), and
    because k is stated in the question, the answer would collapse to the
    trivial shortcut a'=sqrt(k) -- the model could skip the Vieta flip entirely
    (a "magic jump", low SNR). At i>=4, a'=seq[i-2] is a deeper chain element,
    so the ONLY route to the answer is the actual Vieta relation a'=k*b-a. The
    operand bound (b<=3200, a<100000, hence product=b^2-k <~1e7) keeps the
    formatted trace ~<=390 tokens, well under the 512 ceiling.
    """

    jumps: list[tuple[int, int]] = []
    for r in range(2, 6):
        k = r * r
        seq = [0, r]
        while seq[-1] < 300000:
            seq.append(k * seq[-1] - seq[-2])
        for i in range(4, len(seq)):
            if seq[i - 1] <= 3200 and seq[i] < 100000:
                jumps.append((r, i))
    return tuple(jumps)


_VIETA_JUMPS: tuple[tuple[int, int], ...] = _vieta_jump_pool()


def _build_25_12(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """25.12 extremal contradiction (Vieta-jump witness) -- CERTIFIES-TODAY, C2.

    Genuine Vieta-jump on (a^2+b^2)/(ab+1)=k: fixing b, a is one root of the
    monic quadratic t^2-(k*b)*t+(b^2-k)=0; by Vieta the OTHER root a'=k*b-a is
    also an integer solution with strictly smaller sum a'+b, contradicting the
    assumed minimality of (a,b). Instances are sampled from ``_VIETA_JUMPS``
    (root r, jump depth i>=4) so operands stay small (~<=6 digits, trace <=~390
    tokens) -- unlike the old design, which sampled a random depth and produced
    8-digit operands that AMPUTATED the training target past the 512-token
    ceiling (~555 tokens, 35% truncated).

    SOUNDNESS: the certifying oracle is ``nt_vieta_second_root_descent``
    (problem_type=second_root_descent), which INDEPENDENTLY recomputes that
    ``a`` truly solves the quadratic and that a'=total-a with a'*a=product and
    0<=a'<a -- a forged jump value is REFUTED. The old ``descent_step:``/wf
    surface (``nt_descent_measure_decrease``) only re-checked the *reported*
    measure fields for self-consistency and never verified the Vieta flip, so a
    corrupted a' certified anyway. SNR: the jump depth i>=4 guarantees the
    answer a'!=sqrt(k), so the trivial "answer=sqrt(k)" shortcut is impossible
    and the model must perform the Vieta flip a'=k*b-a; the answer is never
    echoed in the question (only a,b,k are). 8 distinct answers.
    """

    r, i = rng.choice(_VIETA_JUMPS)
    k = r * r
    seq = [0, r]
    while len(seq) <= i:
        seq.append(k * seq[-1] - seq[-2])
    a, b = seq[i], seq[i - 1]
    a_prime = k * b - a
    assert a_prime == seq[i - 2]
    assert a * a + b * b == k * (a * b + 1)
    assert a_prime * a_prime + b * b == k * (a_prime * b + 1)
    measure_before = a + b
    measure_after = a_prime + b
    assert 0 <= measure_after < measure_before
    total = k * b
    product = b * b - k
    assert a * a - total * a + product == 0
    assert a_prime == total - a and a_prime * a == product
    answer = str(a_prime)
    steps = (
        _step(
            f"given: (a^2+b^2)/(ab+1)=k; a={a}, b={b}, k={k}; assume (a,b) is the extremal "
            f"least-sum positive solution; t^2-{total}t+{product}=0 has root {a}",
            "given",
        ),
        _step("goal: derive ⊥ from smaller_pair(a',b)", "goal"),
        _step("recognize: strategy=vieta_jumping", "recognize"),
        _step(f"claim: P0 = pair({a},{b}); eq(k={k})", "claim"),
        _step(f"claim: H_min = min_sum({a},{b}) : wf(ℕ)", "claim"),
        _step(f"jump: t'={total}-{a}={a_prime}", "jump"),
        _step(f"verify_solution: ({a_prime}^2+{b}^2)/({a_prime}*{b}+1)={k}", "verify_solution"),
        _step(
            f"descent_step: parent=({a},{b}); child=({a_prime},{b}); mu=sum; "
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
            "For (a^2+b^2)/(ab+1)=k with (a,b)=({a},{b}), k={k}: flip the root in a and land on a smaller pair.",
            "Assuming ({a},{b}) is the least-sum solution to (a^2+b^2)/(ab+1)={k}, derive a smaller one by Vieta jumping.",
            "Certify the extremal contradiction from a={a}, b={b}, k={k}: flip the quadratic root in a and show the measure drops.",
            "Refute the minimality of ({a},{b}) for (a^2+b^2)/(ab+1)={k} by producing a strictly smaller pair.",
            "Given the extremal pair ({a},{b}) at k={k}, Vieta-jump the root in a to the smaller solution.",
            "Why can't ({a},{b}) be the least-sum solution to (a^2+b^2)/(ab+1)={k}? Flip its root and check.",
            "Derive a pair with strictly smaller sum than ({a},{b}) for k={k} by flipping the quadratic root in a.",
            "Contradict the assumed minimality of ({a},{b}) (k={k}) via the Vieta-jump flip in a.",
        ),
        a=a,
        b=b,
        k=k,
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


_EUCLID_PRIME_POOL: tuple[int, ...] = (2, 3, 5, 7, 11, 13, 17, 19, 23)


def _build_25_14(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """25.14 Euclid infinitude/euclid-witness -- NEW-OP, C2, ``nt_euclid_witness``.

    Family: N = p_1*...*p_k + 1 for a varied finite list of distinct primes
    drawn from a pool; N leaves remainder 1 by every listed prime (true by
    construction: each p_i divides the product exactly). The prime list
    (length and members) is varied per instance; the product, primality of
    every list entry, and every remainder are recomputed exactly.
    """

    count = rng.choice((2, 3, 4))
    primes = sorted(rng.sample(_EUCLID_PRIME_POOL, count))
    for p in primes:
        assert _is_prime(p)
    product = 1
    for p in primes:
        product *= p
    n_value = product + 1
    for p in primes:
        assert n_value % p == 1
    product_text = "*".join(str(p) for p in primes)
    answer = str(n_value)
    steps = (
        _step(f"given: primes={_braces(primes)}; assume complete(list)", "given"),
        _step("goal: derive ⊥ from finite(primes)", "goal"),
        _step("recognize: strategy=contradiction_skeleton", "recognize"),
        _step("claim: H_fin assume complete(list)", "claim"),
        _step(f"construct: N={product_text}+1={n_value}", "construct"),
        _step(f"check: euclid_witness primes={_braces(primes)}; N={n_value}; remainders={_braces([1] * count)}", "check"),
        _step("check: contradiction_type=proof_of_negation; discharges=H_fin", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Assume the prime list {primes} is complete; derive a contradiction from N={product_text}+1={n_value}.",
            "Certify the Euclid witness N={product_text}+1={n_value} against the finite prime list {primes}.",
            "Show N={n_value} leaves remainder 1 by every prime in {primes}, refuting the finite-list assumption.",
            "Construct and certify the Euclid infinitude witness for the prime list {primes}.",
        ),
        primes=_braces(primes),
        product_text=product_text,
        n_value=n_value,
    )
    return _problem(
        question=question,
        steps=steps,
        answer=answer,
        spec=spec,
        problem_type=selected,
        numeric_answer=float(n_value),
    )


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

_SPECS: tuple[_Spec, ...] = (
    _Spec("24.4", "atoms_rewrite_chain_24_4", "AtomsRewriteChainGenerator", "Forward Rewrite Chain", Domain.ALGEBRA, ("core",), _build_24_4),
    _Spec("24.5", "atoms_goal_stack_24_5", "AtomsGoalStackGenerator", "Conjunction Split / Goal Stack", Domain.COMPETITION, ("core",), _build_24_5),
    _Spec("24.7", "atoms_forall_intro_24_7", "AtomsForallIntroGenerator", "Forall-Intro Eigenvariable", Domain.COMPETITION, ("core",), _build_24_7),
    _Spec("24.8", "atoms_exists_witness_24_8", "AtomsExistsWitnessGenerator", "Exists-Intro Witness", Domain.NUMBER_THEORY, ("core",), _build_24_8),
    _Spec("24.9", "atoms_contradiction_intro_24_9", "AtomsContradictionIntroGenerator", "Assumption/Discharge + Contradiction-Type Intro", Domain.COMPETITION, ("core",), _build_24_9),
    _Spec("24.10", "atoms_unfold_fold_24_10", "AtomsUnfoldFoldGenerator", "Definition Unfold/Fold", Domain.COMPETITION, ("core",), _build_24_10),
    _Spec("24.13", "atoms_suffices_backward_24_13", "AtomsSufficesBackwardGenerator", "Suffices / Backward Reduction", Domain.COMPETITION, ("core",), _build_24_13),
    _Spec("25.5", "refute_witness_25_5", "RefuteWitnessGenerator", "Refute Universal by Witness", Domain.NUMBER_THEORY, ("core",), _build_25_5),
    _Spec("25.12", "refute_extremal_vieta_25_12", "RefuteExtremalVietaGenerator", "Extremal Contradiction (Vieta-Jump Witness)", Domain.NUMBER_THEORY, ("second_root_descent",), _build_25_12),
    _Spec("25.14", "refute_euclid_witness_25_14", "RefuteEuclidWitnessGenerator", "Euclid Infinitude of Primes", Domain.NUMBER_THEORY, ("core",), _build_25_14),
)

for _spec in _SPECS:
    _register(_spec)
