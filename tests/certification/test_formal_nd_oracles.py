"""Tests for the ATOMS/REFUTE NEW-OP verifiers (stages 24-25).

Covers formal_nd_schema, formal_contradiction_type, the witness ops,
formal_unfold_check, formal_rewrite_chain and nt_euclid_witness. Every op
has a positive certification test and at least one REFUTE test.
"""

from __future__ import annotations

from mmc.certification import CertificationLevel, build_certification_report
from mmc.core.types import Domain
from mmc.generators.base import Problem, ReasoningStep


def _problem(
    *,
    steps: tuple[str, ...],
    answer: str,
    stage: str,
    problem_type: str = "proof_machinery_fixture",
    numeric_answer: float | None = None,
) -> Problem:
    return Problem(
        question_template="fixture",
        steps=tuple(ReasoningStep(content=step) for step in steps),
        answer=answer,
        stage=stage,
        domain=Domain.COMPETITION,
        problem_type=problem_type,
        difficulty=1.0,
        numeric_answer=numeric_answer,
    )


def _check(report, check_id: str):
    return next(check for check in report.checks if check.id == check_id)


# ---------------------------------------------------------------------------
# formal_nd_schema (24.5 / 24.7)
# ---------------------------------------------------------------------------

_FORALL_INTRO_STEPS = (
    'given: statement="forall n:Int, n^2>=0"; domain=Int',
    "goal: introduce the universal variable and leave one open goal on a fresh symbol",
    "signals: eigenvariable freshness, scope audit, no witness leakage",
    "recognize: strategy=givens_goal_normalization",
    "normalize: vars={n0:Int}; hypotheses={}; target=T1",
    "claim: T1 = n0^2 >= 0",
    "legal_transform: forall_intro binder=n; eigenvariable=n0; fresh={n0}",
    "check: nd_scope eigenvariable=n0; fresh_in=statement; open_goals={T1}",
    "check: nd_close T1 by=square_nonneg; open_goals={}",
    "answer: forall introduced",
)


def test_nd_schema_certifies_forall_intro_with_fresh_eigenvariable():
    problem = _problem(steps=_FORALL_INTRO_STEPS, answer="forall introduced", stage="24.7")

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_nd_schema")
    assert check.status.value == "verified", check.details
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_nd_schema_refutes_escaped_eigenvariable():
    steps = tuple(step.replace("n0", "n") for step in _FORALL_INTRO_STEPS)
    problem = _problem(steps=steps, answer="forall introduced", stage="24.7")

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_nd_schema")
    assert check.status.value == "refuted"
    assert any("not fresh" in detail for detail in check.details)
    assert not report.accepted


def test_nd_schema_refutes_open_goal_at_qed():
    steps = tuple(step for step in _FORALL_INTRO_STEPS if not step.startswith("check: nd_close"))
    problem = _problem(steps=steps, answer="forall introduced", stage="24.7")

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_nd_schema")
    assert check.status.value == "refuted"
    assert any("open goals" in detail for detail in check.details)
    assert not report.accepted


# ---------------------------------------------------------------------------
# formal_contradiction_type (24.9 / 25.3) — classical RAA rides a full C3 trace
# ---------------------------------------------------------------------------

# Honest-tier reconcile (2026-07-20, maintainer honest-C3 policy): classical RAA over
# a residue table is GENUINELY SINGLE-LEAF (one exhaustive case split discharges
# the negated target), so it is honest C2, not C3 -- C3 needs >=2 independently
# recomputed leaves. The trace drops the lemma:+depends_on:+assemble: liturgy
# (which used to trip _requires_proof_assembly_level into an unreachable C3) and
# keeps the classical-RAA content: negated-target claim, exhaustive residue
# branch (modular_branch_exhaustive solver = the independent leaf), the
# classical_raa contradiction_type tag, and the double-negation discharge.
_RAA_STEPS = (
    "given: preconditions={P0,G}; P0: n integer; G: n^2==0 mod 2; target=n==0 mod 2",
    "goal: prove the target by classical contradiction on its negation",
    "signals: negated-target assumption, parity square table, double-negation discharge",
    "recognize: strategy=contradiction_skeleton",
    "claim: P0 integer parameter is typed",
    "claim: G even-square hypothesis is declared",
    "claim: H_neg assume n==1 mod 2, the negation of the target",
    "branch: n mod 2 in {0,1}",
    "case: n==0 mod 2 -> n^2==0 mod 2, consistent with G",
    "case: n==1 mod 2 -> n^2==1 mod 2, contradicting G",
    "branch_exhaustive: modulus=2; residues={0,1}",
    "check: contradiction_type=classical_raa; assumes=H_neg; contradicts=G; discharge=double_negation",
    "conclude: target follows from not(not(target)) by raa_discharge",
    "check: residue cases cover mod 2; branches_exhaustive=single",
    "answer: n==0 mod 2",
)


def test_classical_raa_typing_verifies_on_certified_c2_trace():
    problem = _problem(steps=_RAA_STEPS, answer="n==0 mod 2", stage="25.3")

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_contradiction_type")
    assert check.status.value == "verified", check.details
    # Honest single-leaf classical RAA is C2 (one exhaustive residue case split
    # certified by the modular_branch_exhaustive solver); C3 requires >=2 leaves.
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert report.accepted, report.checks


def test_classical_raa_refutes_missing_discharge_line():
    steps = tuple(step for step in _RAA_STEPS if "by raa_discharge" not in step)
    problem = _problem(steps=steps, answer="n==0 mod 2 by contradiction", stage="25.3")

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_contradiction_type")
    assert check.status.value == "refuted"
    assert any("raa_discharge" in detail for detail in check.details)
    assert not report.accepted


def test_proof_of_negation_refutes_undeclared_discharged_hypothesis():
    problem = _problem(
        steps=(
            "given: preconditions={P0}; P0: x integer",
            "goal: refute the assumed hypothesis",
            "signals: assumption discharge bookkeeping",
            "recognize: strategy=contradiction_skeleton",
            "claim: P0 integer parameter is typed",
            "check: contradiction_type=proof_of_negation; discharges=H_ghost",
            "answer: refuted",
        ),
        answer="refuted",
        stage="24.9",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_contradiction_type")
    assert check.status.value == "refuted"
    assert any("H_ghost" in detail for detail in check.details)
    assert not report.accepted


def test_contradiction_tag_alone_grants_no_level():
    problem = _problem(
        steps=(
            "given: preconditions={H}; H: assumed hypothesis",
            "goal: type the discharge",
            "signals: assumption discharge bookkeeping",
            "recognize: strategy=contradiction_skeleton",
            "claim: H assume not(target) for discharge",
            "check: contradiction_type=proof_of_negation; discharges=H",
            "answer: typed",
        ),
        answer="typed",
        stage="24.9",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    assert _check(report, "formal_contradiction_type").status.value == "verified"
    assert report.achieved_level is CertificationLevel.C0_SHAPE_VALID


# ---------------------------------------------------------------------------
# formal_refutation_witness / formal_witness_check (25.5 / 24.8)
# ---------------------------------------------------------------------------

_REFUTATION_STEPS = (
    'given: statement="forall n:Nat, n^2+n+41 prime"; domain=Nat',
    "goal: refute the universal claim by exhibiting one composite value",
    "signals: witness instantiation, exact arithmetic, factor certificate",
    "recognize: strategy=contradiction_skeleton",
    "claim: S1 = forall n in Nat, prime(n^2+n+41)",
    "construct: witness n=40",
    "compute: 40^2+40+41=1681",
    "compute: 1681=41*41",
    "prove_leaf: L_wit refutation_witness poly=n^2+n+41; witness=40; value=1681; factor=41",
    "check: witness_refutes value=1681; factor=41; cofactor=41; factor_gt_1=true; factor_lt_value=true",
    "answer: refuted by n=40",
)


def test_refutation_witness_recomputes_polynomial_and_factorization():
    problem = _problem(steps=_REFUTATION_STEPS, answer="refuted by n=40", stage="25.5")

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_refutation_witness")
    assert check.status.value == "verified", check.details
    assert "certifies_leaf=L_wit" in check.details
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_refutation_witness_refutes_wrong_value():
    steps = tuple(step.replace("value=1681", "value=1680") for step in _REFUTATION_STEPS)
    problem = _problem(steps=steps, answer="refuted by n=40", stage="25.5")

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_refutation_witness")
    assert check.status.value == "refuted"
    assert any("recomputes to 1681" in detail for detail in check.details)
    assert not report.accepted


def test_refutation_witness_refutes_bad_factorization():
    steps = tuple(step.replace("cofactor=41", "cofactor=40") for step in _REFUTATION_STEPS)
    problem = _problem(steps=steps, answer="refuted by n=40", stage="25.5")

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_refutation_witness")
    assert check.status.value == "refuted"
    assert any("41*40" in detail for detail in check.details)
    assert not report.accepted


_EXISTENCE_STEPS = (
    'given: statement="exists n:Nat, n^2+n+41 composite"; domain=Nat',
    "goal: exhibit a witness before claiming the existential",
    "signals: witness first, exact evaluation, factor certificate",
    "recognize: strategy=contradiction_skeleton",
    "construct: witness n=40",
    "prove_leaf: L_wit existence_witness poly=n^2+n+41; witness=40; value=1681; factor=41",
    "check: witness_holds value=1681; factor=41; cofactor=41; factor_gt_1=true; factor_lt_value=true",
    "conclude: exists n with composite value, witnessed",
    "answer: witness found",
)


def test_existence_witness_certifies_with_witness_before_claim():
    problem = _problem(steps=_EXISTENCE_STEPS, answer="witness found", stage="24.8")

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_witness_check")
    assert check.status.value == "verified", check.details
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_existence_witness_refutes_witness_after_claim():
    steps = list(_EXISTENCE_STEPS)
    construct = steps.pop(4)
    steps.insert(7, construct)  # construct now after the witness_holds check line
    problem = _problem(steps=tuple(steps), answer="witness found", stage="24.8")

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_witness_check")
    assert check.status.value == "refuted"
    assert any("before the witness claim" in detail for detail in check.details)
    assert not report.accepted


# ---------------------------------------------------------------------------
# formal_unfold_check (24.10)
# ---------------------------------------------------------------------------

_UNFOLD_STEPS = (
    "given: def double(n) := n + n; expression=double(3)+double(x)",
    "goal: unfold the definition one substitution per line",
    "signals: one definition substitution per line",
    "recognize: strategy=givens_goal_normalization",
    "substitute: unfold double: double(3)+double(x) -> 3 + 3+double(x)",
    "substitute: unfold double: 3 + 3+double(x) -> 3 + 3+x + x",
    "check: unfold_chain def=double; steps=2",
    "answer: unfolded",
)


def test_unfold_chain_certifies_single_substitution_steps():
    problem = _problem(steps=_UNFOLD_STEPS, answer="unfolded", stage="24.10")

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_unfold_check")
    assert check.status.value == "verified", check.details
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_unfold_chain_refutes_double_substitution_in_one_line():
    problem = _problem(
        steps=(
            "given: def double(n) := n + n; expression=double(3)+double(x)",
            "goal: unfold the definition one substitution per line",
            "signals: one definition substitution per line",
            "recognize: strategy=givens_goal_normalization",
            "substitute: unfold double: double(3)+double(x) -> 3 + 3+x + x",
            "check: unfold_chain def=double; steps=1",
            "answer: unfolded",
        ),
        answer="unfolded",
        stage="24.10",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_unfold_check")
    assert check.status.value == "refuted"
    assert any("single double substitution" in detail for detail in check.details)
    assert not report.accepted


def test_unfold_chain_refutes_wrong_substitution_result():
    steps = tuple(
        step.replace("-> 3 + 3+x + x", "-> 3 + 3+x + x + x") for step in _UNFOLD_STEPS
    )
    problem = _problem(steps=steps, answer="unfolded", stage="24.10")

    report = build_certification_report(problem, policy="curriculum_certified")

    assert _check(report, "formal_unfold_check").status.value == "refuted"
    assert not report.accepted


# ---------------------------------------------------------------------------
# formal_rewrite_chain (24.4)
# ---------------------------------------------------------------------------

_REWRITE_STEPS = (
    'given: statement="(a+b)^2 - (a-b)^2 = 4*a*b"; domain=Int',
    "goal: certify each rewrite edge of the equality chain",
    "signals: one rewrite per line, each edge recomputable",
    "recognize: strategy=identity_construction",
    "rewrite: (a+b)^2 - (a-b)^2 = (a^2+2*a*b+b^2) - (a^2-2*a*b+b^2)",
    "rewrite: (a^2+2*a*b+b^2) - (a^2-2*a*b+b^2) = 4*a*b",
    "check: rewrite_chain target=4*a*b; steps=2",
    "answer: 4*a*b",
)


def test_rewrite_chain_certifies_polynomial_identical_edges():
    problem = _problem(steps=_REWRITE_STEPS, answer="4*a*b", stage="24.4")

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_rewrite_chain")
    assert check.status.value == "verified", check.details
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_rewrite_chain_refutes_non_identical_edge():
    steps = tuple(
        step.replace("= 4*a*b", "= 2*a*b") if step.startswith("rewrite:") else step
        for step in _REWRITE_STEPS
    )
    problem = _problem(steps=steps, answer="4*a*b", stage="24.4")

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_rewrite_chain")
    assert check.status.value == "refuted"
    assert any("not polynomial-identical" in detail for detail in check.details)
    assert not report.accepted


# ---------------------------------------------------------------------------
# nt_euclid_witness (25.14)
# ---------------------------------------------------------------------------

_EUCLID_STEPS = (
    "given: primes={2,3,5}; assume the list is complete",
    "goal: derive a contradiction from the finite prime list",
    "signals: product plus one leaves remainder 1 by each listed prime",
    "recognize: strategy=contradiction_skeleton",
    "claim: H_fin assume the prime list is complete",
    "construct: N=2*3*5+1=31",
    "check: euclid_witness primes={2,3,5}; N=31; remainders={1,1,1}",
    "check: contradiction_type=proof_of_negation; discharges=H_fin",
    "answer: 31",
)


def test_euclid_witness_recomputes_product_primality_and_remainders():
    problem = _problem(
        steps=_EUCLID_STEPS,
        answer="31",
        stage="25.14",
        numeric_answer=31.0,
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "nt_euclid_witness")
    assert check.status.value == "verified", check.details
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_euclid_witness_refutes_wrong_product():
    steps = tuple(step.replace("N=31", "N=30").replace("+1=31", "+1=30") for step in _EUCLID_STEPS)
    problem = _problem(steps=steps, answer="30", stage="25.14", numeric_answer=30.0)

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "nt_euclid_witness")
    assert check.status.value == "refuted"
    assert not report.accepted


def test_euclid_witness_refutes_composite_list_entry():
    steps = tuple(
        step.replace("primes={2,3,5}", "primes={2,3,4}")
        .replace("2*3*5+1=31", "2*3*4+1=25")
        .replace("N=31", "N=25")
        .replace("answer: 31", "answer: 25")
        for step in _EUCLID_STEPS
    )
    problem = _problem(steps=steps, answer="25", stage="25.14", numeric_answer=25.0)

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "nt_euclid_witness")
    assert check.status.value == "refuted"
    assert any("not prime" in detail for detail in check.details)
    assert not report.accepted
