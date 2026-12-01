"""Tests for the descent/wf/invariant/induction NEW-OP verifiers (stages 25-26).

Every op gets (a) a correct trace reaching its intended level and (b) at
least one wrong trace the op REFUTES — a verifier that cannot reject the
wrong case is theater.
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


def _wf_steps(descent_step: str) -> tuple[str, ...]:
    return (
        "given: state=(8,2); move=jump to (2,0); target=termination",
        "goal: certify the jump strictly decreases a Nat measure",
        "signals: strictly decreasing Nat measure on concrete states",
        "recognize: strategy=infinite_descent",
        "claim: P0 concrete integer states are declared",
        descent_step,
        "check: wf mu=sum; codomain=Nat; strict_decrease=true",
        "answer: measure drops",
    )


def test_descent_wf_recomputes_mu_on_concrete_states():
    problem = _problem(
        steps=_wf_steps(
            "descent_step: parent=(8,2); child=(2,0); mu=sum; measure_before=10; measure_after=2"
        ),
        answer="measure drops",
        stage="26.9",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "descent_wf")
    assert check.status.value == "verified", check.details
    assert "numeric_mu_audits=1" in check.details
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_descent_wf_refutes_self_reported_measure_lie():
    # mu(child)=sum((2,0))=2, but the trace claims measure_after=1.
    problem = _problem(
        steps=_wf_steps(
            "descent_step: parent=(8,2); child=(2,0); mu=sum; measure_before=10; measure_after=1"
        ),
        answer="measure drops",
        stage="26.9",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "descent_wf")
    assert check.status.value == "refuted"
    assert any("measure_after=1" in detail for detail in check.details)
    assert not report.accepted


def test_descent_wf_refutes_non_decreasing_measure():
    # mu(parent)=10, mu(child)=15: measures recompute but do not decrease.
    problem = _problem(
        steps=_wf_steps(
            "descent_step: parent=(8,2); child=(12,3); mu=sum; measure_before=10; measure_after=15"
        ),
        answer="measure drops",
        stage="26.9",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "descent_wf")
    assert check.status.value == "refuted"
    assert any("strictly decrease" in detail for detail in check.details)
    assert not report.accepted


def test_descent_wf_symbolic_chain_reports_unknown_not_verified():
    problem = _problem(
        steps=(
            "given: x,y positive integers; x^2=2y^2",
            "goal: show no positive solution exists by infinite descent",
            "signals: parity forcing, halving descent",
            "recognize: strategy=infinite_descent",
            "claim: H_sol assume a positive solution with least x by well-ordering",
            "descent_step: x^2 even forces x even; x=2z forces y even; y^2=2z^2",
            "check: wf mu=x; codomain=Nat; strict_decrease=true",
            "answer: no positive integer solutions",
        ),
        answer="no positive integer solutions",
        stage="26.9",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "descent_wf")
    assert check.status.value == "unknown"


# Honest-tier reconcile (2026-07-20, maintainer honest-C3 policy): a single descent_wf
# leaf is GENUINELY SINGLE-LEAF -> honest C2, not C3 (C3 needs >=2 independently
# recomputed leaves, and there is no honest second descent leaf here). The trace
# drops the lemma-graph liturgy (assemble:/depends_on:) that used to trip
# _requires_proof_assembly_level into an unreachable C3; the prove_leaf + wf
# check + verified_by lines still make the descent_wf oracle INDEPENDENTLY
# recompute the measure drop and bind certifies_leaf=L_WF at honest C2. Mirrors
# the reclassified 26.14 generator.
_WF_ASSEMBLY_STEPS = (
    "given: preconditions={P0}; states=(8,2) and (2,0); target=termination",
    "goal: certify termination from the wf leaf",
    "signals: strictly decreasing Nat measure, one certified leaf",
    "recognize: strategy=infinite_descent",
    "claim: P0 concrete integer states are declared",
    "lemma: L_WF the jump measure is a strictly decreasing Nat measure",
    "prove_leaf: L_WF descent_wf mu=sum; codomain=Nat",
    "descent_step: parent=(8,2); child=(2,0); mu=sum; measure_before=10; measure_after=2",
    "check: wf mu=sum; codomain=Nat; strict_decrease=true",
    "verified_by: L_WF <- descent_wf",
    "check: single wf leaf certified; strict_decrease=true",
    "answer: 10->2",
)


def test_descent_wf_leaf_binding_certifies_c2():
    problem = _problem(
        steps=_WF_ASSEMBLY_STEPS,
        answer="10->2",
        stage="26.14",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    wf_check = _check(report, "descent_wf")
    assert wf_check.status.value == "verified"
    # descent_wf independently recomputes the measure drop and binds the leaf.
    assert "certifies_leaf=L_WF" in wf_check.details
    # Honest single-leaf descent is C2; C3 requires >=2 independently
    # recomputed leaves.
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert report.accepted, report.checks


def test_descent_wf_assembly_with_bad_measure_is_rejected():
    steps = tuple(
        step.replace("measure_after=2", "measure_after=1")
        if step.startswith("descent_step:")
        else step
        for step in _WF_ASSEMBLY_STEPS
    )
    problem = _problem(steps=steps, answer="proof leaf assembled", stage="26.14")

    report = build_certification_report(problem, policy="curriculum_certified")

    assert _check(report, "descent_wf").status.value == "refuted"
    assert not report.accepted
    assert report.achieved_level is CertificationLevel.C0_SHAPE_VALID


def test_least_element_recomputed_over_explicit_set():
    problem = _problem(
        steps=(
            "given: set S={12,7,91,45}",
            "goal: name the least element of S",
            "signals: finite set, well-ordering anchor",
            "recognize: strategy=extremal_principle",
            "check: least_element set={12,7,91,45}; least=7",
            "answer: 7",
        ),
        answer="7",
        stage="26.1",
        numeric_answer=7.0,
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    assert _check(report, "least_element").status.value == "verified"
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_least_element_refutes_wrong_minimum():
    problem = _problem(
        steps=(
            "given: set S={12,7,91,45}",
            "goal: name the least element of S",
            "signals: finite set, well-ordering anchor",
            "recognize: strategy=extremal_principle",
            "check: least_element set={12,7,91,45}; least=12",
            "answer: 12",
        ),
        answer="12",
        stage="26.1",
        numeric_answer=12.0,
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "least_element")
    assert check.status.value == "refuted"
    assert any("min(set)=7" in detail for detail in check.details)
    assert not report.accepted


def _invariant_steps(check_line: str) -> tuple[str, ...]:
    return (
        "given: board=8x8 minus opposite corners; cells=62; black=30; white=32; move=place one domino",
        "goal: show no perfect domino tiling exists",
        "signals: conserved color balance per move, unequal endpoint counts",
        "recognize: strategy=invariant_strategy",
        "claim: H_til assume a perfect tiling exists",
        "claim: I0 invariant phi = black_covered - white_covered changes by 0 per domino",
        "invariant: phi(empty)=0; phi(full tiling)=30-32=-2",
        "prove_leaf: L_inv invariant_leaf phi=color_balance",
        check_line,
        "check: contradiction_type=proof_of_negation; discharges=H_til",
        "answer: no tiling exists",
    )


def test_invariant_unreachability_recomputed_exactly():
    problem = _problem(
        steps=_invariant_steps(
            "check: invariant phi start=0; per_move_delta=0; required_end=-2; reachable=false"
        ),
        answer="no tiling exists",
        stage="26.6",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "invariant_preserved")
    assert check.status.value == "verified"
    assert "certifies_leaf=L_inv" in check.details
    assert _check(report, "formal_contradiction_type").status.value == "verified"
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_invariant_refutes_wrong_reachability_claim():
    # start + k*0 == -2 has no solution, so reachable=true is a lie.
    problem = _problem(
        steps=_invariant_steps(
            "check: invariant phi start=0; per_move_delta=0; required_end=-2; reachable=true"
        ),
        answer="no tiling exists",
        stage="26.6",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "invariant_preserved")
    assert check.status.value == "refuted"
    assert not report.accepted


def test_invariant_refutes_false_divisibility_unreachability():
    # 0 + k*3 == 9 IS solvable (k=3), so reachable=false is a lie.
    problem = _problem(
        steps=_invariant_steps(
            "check: invariant phi start=0; per_move_delta=3; required_end=9; reachable=false"
        ),
        answer="no tiling exists",
        stage="26.6",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    assert _check(report, "invariant_preserved").status.value == "refuted"
    assert not report.accepted


def _induction_steps(leaf_line: str, check_line: str) -> tuple[str, ...]:
    # Actual mathematical notation: the trace carries the real closed form
    # (S(n)=n(n+1)/2) and the real step increment ((k+1)) as expressions, not
    # pre-computed scalars. The verifier checks the step as a general
    # polynomial identity in k, not one sampled instance.
    return (
        'given: statement="forall n>=1, S(n)=n(n+1)/2"; base S(1)=1; domain=Nat',
        "goal: certify base case and the general induction step for the summation formula",
        "signals: actual closed form, general polynomial step identity",
        "recognize: family=weak_induction; route=base_then_step",
        "claim: B1 base case S(1) equals the closed form at n=1",
        "claim: IH induction hypothesis S(k)=k(k+1)/2 for fixed k>=1",
        "claim: ST step target S(k+1)=(k+1)(k+2)/2",
        "rewrite: S(k+1)=S(k)+(k+1)",
        "substitute: S(k+1)=k(k+1)/2+(k+1)",
        "factor: S(k+1)=(k+1)(k+2)/2",
        leaf_line,
        check_line,
        "answer: induction skeleton certified",
    )


_INDUCTION_LEAF = (
    "prove_leaf: L_ind induction_skeleton closed_form=n(n+1)/2; var=n; "
    "base=1; base_value=1; step_var=k; step_increment=(k+1)"
)
_INDUCTION_CHECK = (
    "check: induction closed_form=n(n+1)/2; var=n; base=1; base_value=1; "
    "step_var=k; step_increment=(k+1)"
)


def test_induction_skeleton_certifies_general_step_identity():
    problem = _problem(
        steps=_induction_steps(_INDUCTION_LEAF, _INDUCTION_CHECK),
        answer="induction skeleton certified",
        stage="26.2",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_induction_skeleton")
    assert check.status.value == "verified", check.details
    assert "certifies_leaf=L_ind" in check.details
    assert any("step_identity=F(k)+((k+1))==F(k+1)" in detail for detail in check.details)
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_induction_skeleton_certifies_product_family():
    # F(n) = n^2 (sum of first n odd numbers); step increment is 2k+1.
    leaf = (
        "prove_leaf: L_ind induction_skeleton closed_form=n^2; var=n; "
        "base=1; base_value=1; step_var=k; step_increment=2*k+1"
    )
    check = (
        "check: induction closed_form=n^2; var=n; base=1; base_value=1; "
        "step_var=k; step_increment=2*k+1"
    )
    steps = (
        'given: statement="forall n>=1, sum of first n odd numbers = n^2"; base=1; domain=Nat',
        "goal: certify the odd-number summation induction",
        "signals: actual closed form, general polynomial step identity",
        "recognize: family=weak_induction; route=base_then_step",
        "claim: B1 base case at n=1 equals 1",
        "claim: IH hypothesis holds at k",
        "claim: ST step target at k+1",
        "rewrite: T(k+1)=T(k)+(2*k+1)",
        leaf,
        check,
        "answer: induction skeleton certified",
    )
    problem = _problem(steps=steps, answer="induction skeleton certified", stage="26.2")

    report = build_certification_report(problem, policy="curriculum_certified")

    assert _check(report, "formal_induction_skeleton").status.value == "verified"
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_induction_skeleton_refutes_non_identity_step():
    # F(k) + (k+2) is NOT F(k+1) for F(n)=n(n+1)/2; the step is not an identity.
    bad_leaf = _INDUCTION_LEAF.replace("step_increment=(k+1)", "step_increment=(k+2)")
    bad_check = _INDUCTION_CHECK.replace("step_increment=(k+1)", "step_increment=(k+2)")
    problem = _problem(
        steps=_induction_steps(bad_leaf, bad_check),
        answer="induction skeleton certified",
        stage="26.2",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_induction_skeleton")
    assert check.status.value == "refuted"
    assert any("not a polynomial identity" in detail for detail in check.details)
    assert not report.accepted


def test_induction_skeleton_refutes_wrong_closed_form_coefficient():
    # F(n)=n(n+2)/2 does not satisfy F(k)+(k+1)==F(k+1), and F(1)=3/2 != base_value.
    bad_leaf = _INDUCTION_LEAF.replace("closed_form=n(n+1)/2", "closed_form=n(n+2)/2")
    bad_check = _INDUCTION_CHECK.replace("closed_form=n(n+1)/2", "closed_form=n(n+2)/2")
    problem = _problem(
        steps=_induction_steps(bad_leaf, bad_check),
        answer="induction skeleton certified",
        stage="26.2",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    assert _check(report, "formal_induction_skeleton").status.value == "refuted"
    assert not report.accepted


def test_induction_skeleton_refutes_wrong_base_value():
    # The closed form gives F(1)=1, so a stated base_value of 2 is a lie.
    bad_leaf = _INDUCTION_LEAF.replace("base_value=1", "base_value=2")
    bad_check = _INDUCTION_CHECK.replace("base_value=1", "base_value=2")
    problem = _problem(
        steps=_induction_steps(bad_leaf, bad_check),
        answer="induction skeleton certified",
        stage="26.2",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_induction_skeleton")
    assert check.status.value == "refuted"
    assert any("base case fails" in detail for detail in check.details)
    assert not report.accepted


def _divisibility_steps(leaf_line: str, check_line: str) -> tuple[str, ...]:
    return (
        'given: statement="forall n>=0, 6 | n^3-n"; domain=Int',
        "goal: certify the divisibility induction for n^3-n",
        "signals: base divisible, step difference divisible for every residue",
        "recognize: family=weak_induction; route=base_then_step",
        "claim: B1 base case at n=0 is divisible by 6",
        "claim: IH hypothesis 6 | k^3-k",
        "claim: ST step difference is divisible by 6",
        leaf_line,
        check_line,
        "answer: divisibility induction certified",
    )


_DIV_LEAF = (
    "prove_leaf: L_div induction_skeleton kind=divisibility; expr=n^3-n; "
    "var=n; base=0; divisor=6; step_var=k"
)
_DIV_CHECK = (
    "check: induction kind=divisibility; expr=n^3-n; var=n; base=0; divisor=6; step_var=k"
)


def test_divisibility_induction_certifies_via_residue_sweep():
    problem = _problem(
        steps=_divisibility_steps(_DIV_LEAF, _DIV_CHECK),
        answer="divisibility induction certified",
        stage="26.3",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_induction_skeleton")
    assert check.status.value == "verified", check.details
    assert any("residues_checked=0..5" in detail for detail in check.details)
    assert "certifies_leaf=L_div" in check.details
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_divisibility_induction_refutes_non_divisible_step():
    # 6 does NOT divide F(k+1)-F(k) for F(n)=n^2 (difference 2k+1 is odd), so the
    # step fails at some residues even though F(0)=0 is divisible by 6.
    bad_leaf = _DIV_LEAF.replace("expr=n^3-n", "expr=n^2")
    bad_check = _DIV_CHECK.replace("expr=n^3-n", "expr=n^2")
    problem = _problem(
        steps=_divisibility_steps(bad_leaf, bad_check),
        answer="divisibility induction certified",
        stage="26.3",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_induction_skeleton")
    assert check.status.value == "refuted"
    assert any("step fails" in detail for detail in check.details)
    assert not report.accepted


def test_divisibility_induction_refutes_non_divisible_base():
    # F(n)=n^3-n+1: step is fine (difference unchanged) but F(0)=1 is not div by 6.
    bad_leaf = _DIV_LEAF.replace("expr=n^3-n", "expr=n^3-n+1")
    bad_check = _DIV_CHECK.replace("expr=n^3-n", "expr=n^3-n+1")
    problem = _problem(
        steps=_divisibility_steps(bad_leaf, bad_check),
        answer="divisibility induction certified",
        stage="26.3",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_induction_skeleton")
    assert check.status.value == "refuted"
    assert any("base case fails" in detail for detail in check.details)
    assert not report.accepted


def _structural_steps(leaf_line: str, check_line: str) -> tuple[str, ...]:
    return (
        'given: structure=binary_string; property=P over all binary strings',
        "goal: certify the structural induction coverage over binary strings",
        "signals: base cases and one step per constructor",
        "recognize: family=structural_induction; route=base_then_constructors",
        "claim: B0 base case empty string satisfies P",
        "case: append0 -> P(s) implies P(s append 0)",
        "case: append1 -> P(s) implies P(s append 1)",
        leaf_line,
        check_line,
        "answer: structural coverage certified",
    )


_STRUCT_LEAF = (
    "prove_leaf: L_str induction_skeleton kind=structural; structure=binary_string; "
    "base_cases={empty}; constructors={append0,append1}"
)
_STRUCT_CHECK = (
    "check: induction kind=structural; structure=binary_string; "
    "base_cases={empty}; constructors={append0,append1}; covers=complete"
)


def test_structural_induction_certifies_full_constructor_coverage():
    problem = _problem(
        steps=_structural_steps(_STRUCT_LEAF, _STRUCT_CHECK),
        answer="structural coverage certified",
        stage="26.4",
    )

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_induction_skeleton")
    assert check.status.value == "verified", check.details
    assert "certifies_leaf=L_str" in check.details
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_structural_induction_refutes_missing_constructor_step():
    # Drop the append1 step line: coverage is incomplete.
    steps = tuple(
        step for step in _structural_steps(_STRUCT_LEAF, _STRUCT_CHECK)
        if "append1 ->" not in step
    )
    problem = _problem(steps=steps, answer="structural coverage certified", stage="26.4")

    report = build_certification_report(problem, policy="curriculum_certified")

    check = _check(report, "formal_induction_skeleton")
    assert check.status.value == "refuted"
    assert any("append1 has no step line" in detail for detail in check.details)
    assert not report.accepted


# ---------------------------------------------------------------------------
# Induction strategy keys (26.2 weak, 26.3 strong), 2026-11-06. The strategy
# validator required a supported key and these were missing, so every 26.2/26.3
# draw failed certification and a run stopped at the stage.
# ---------------------------------------------------------------------------

_WEAK = (
    "given: S(n)=Σ_{i=1}^{n} 5*i(i+1); n>=1",
    "goal: closed form of S(n)",
    "recognize: strategy=weak_induction; route=base_then_step",
    "use: hockey_stick Σ_{i=1}^{n} i(i+1)=n(n+1)(n+2)/3",
    "eval: S(n)=5*n(n+1)(n+2)/3",
    "claim: B1 = S(1)=5*1*2=10=5*1*2*3/3",
    "claim: IH = S(k)=5*k(k+1)(k+2)/3",
    "rewrite: S(k+1)=S(k)+5*(k+1)(k+2)=5*k(k+1)(k+2)/3+5*(k+1)(k+2)",
    "rewrite: S(k+1)=5*(k+1)(k+2)*(k/3+1)=5*(k+1)(k+2)(k+3)/3",
    "prove_leaf: L_ind induction_skeleton closed_form=5*n(n+1)(n+2)/3; var=n; base=1; base_value=10; "
    "step_var=k; step_increment=5*(k+1)(k+2)",
    "check: induction closed_form=5*n(n+1)(n+2)/3; var=n; base=1; base_value=10; step_var=k; "
    "step_increment=5*(k+1)(k+2)",
    "answer: S(n)=5*n(n+1)(n+2)/3",
)

_STRONG = (
    "given: a(1)=14; a(2)=29; a(k+1)=2*a(k)-a(k-1)+6 for k>=2",
    "goal: closed form of a(n)",
    "recognize: strategy=strong_induction; route=two_bases_then_step",
    "eval: e=6/2=3",
    "claim: B1 = F(1)=3+6+5=14=a(1)",
    "claim: B2 = F(2)=12+12+5=29=a(2)",
    "claim: IH = ∀j≤k, a(j)=3*j^2+6*j+5",
    "rewrite: a(k+1)=2*(3*k^2+6*k+5)-(3*k^2+2)+6=3*k^2+12*k+14",
    "prove_leaf: L_ind induction_skeleton kind=two_step; closed_form=3*n^2+6*n+5; var=n; bases={1,2}; "
    "base_values={14,29}; step_var=k; recurrence=2*u1-u0+6",
    "check: induction kind=two_step; closed_form=3*n^2+6*n+5; var=n; bases={1,2}; base_values={14,29}; "
    "step_var=k; recurrence=2*u1-u0+6",
    "answer: a(n)=3*n^2+6*n+5",
)


def _cert(steps, stage, answer):
    return build_certification_report(_problem(steps=steps, answer=answer, stage=stage), policy="curriculum_certified")


def _swap(steps, old, new):
    return tuple(step.replace(old, new) for step in steps)


def test_weak_induction_key_certifies_the_stated_sum():
    report = _cert(_WEAK, "26.2", "S(n)=5*n(n+1)(n+2)/3")
    assert report.accepted, [c.message for c in report.checks]
    assert _check(report, "formal_induction_skeleton").status.value == "verified"
    assert _check(report, "induction_statement").status.value == "verified"
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_strong_induction_key_certifies_both_bases_and_the_two_step_rule():
    report = _cert(_STRONG, "26.3", "a(n)=3*n^2+6*n+5")
    assert report.accepted, [c.message for c in report.checks]
    assert _check(report, "formal_induction_skeleton").status.value == "verified"
    assert _check(report, "induction_statement").status.value == "verified"


def test_strong_induction_refutes_a_closed_form_that_misses_the_second_base():
    # F(n)=3n^2+6n+6 gives F(1)=15 and F(2)=30, not the leaf's base values 14 and 29.
    steps = _swap(_STRONG, "closed_form=3*n^2+6*n+5", "closed_form=3*n^2+6*n+6")
    report = _cert(steps, "26.3", "a(n)=3*n^2+6*n+5")
    assert _check(report, "formal_induction_skeleton").status.value == "refuted"
    assert not report.accepted


def test_strong_induction_refutes_a_leaf_rule_that_is_not_the_given_rule():
    # Tamper only the GIVEN rule: the leaf still recomputes, but it no longer proves the question.
    steps = _swap(_STRONG, "a(k+1)=2*a(k)-a(k-1)+6 for k>=2", "a(k+1)=2*a(k)-a(k-1)+8 for k>=2")
    report = _cert(steps, "26.3", "a(n)=3*n^2+6*n+5")
    assert _check(report, "induction_statement").status.value == "refuted"
    assert not report.accepted


def test_weak_induction_refutes_a_leaf_increment_that_is_not_the_summand():
    # Tamper only the GIVEN summand: the leaf still recomputes, but its base and increment
    # are those of 5*i(i+1), not of the stated sum.
    steps = _swap(_WEAK, "given: S(n)=Σ_{i=1}^{n} 5*i(i+1)", "given: S(n)=Σ_{i=1}^{n} 5*i(i+2)")
    report = _cert(steps, "26.2", "S(n)=5*n(n+1)(n+2)/3")
    assert _check(report, "induction_statement").status.value == "refuted"
    assert not report.accepted


def test_induction_refutes_an_answer_that_is_not_the_certified_closed_form():
    steps = _swap(_WEAK, "answer: S(n)=5*n(n+1)(n+2)/3", "answer: S(n)=5*n(n+1)(n+2)/2")
    report = _cert(steps, "26.2", "S(n)=5*n(n+1)(n+2)/2")
    assert _check(report, "induction_statement").status.value == "refuted"
    assert not report.accepted


def test_a_one_predecessor_step_labelled_strong_is_rejected():
    # The old 26.3: `strategy=strong_induction` over a closed_form (one-predecessor) leaf.
    steps = _swap(_WEAK, "strategy=weak_induction", "strategy=strong_induction")
    report = _cert(steps, "26.3", "S(n)=5*n(n+1)(n+2)/3")
    assert report.trace_report.errors
    assert any("kind=two_step" in error for error in report.trace_report.errors)
    assert not report.accepted


def test_an_induction_key_without_its_leaf_is_rejected():
    steps = tuple(s for s in _WEAK if not s.startswith(("prove_leaf:", "check: induction")))
    steps = steps[:-1] + ("check: recompute",) + steps[-1:]
    report = _cert(steps, "26.2", "S(n)=5*n(n+1)(n+2)/3")
    assert any("induction_skeleton" in error for error in report.trace_report.errors)
    assert not report.accepted
