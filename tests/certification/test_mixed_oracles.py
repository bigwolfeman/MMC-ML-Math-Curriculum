import random

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.core.types import Domain
from olympiad_data.generators import olympiad_capstone  # noqa: F401
from olympiad_data.generators.base import Problem, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry


def _problem(
    *,
    steps: tuple[str, ...],
    answer: str = "am_gm_direct",
    stage: str = "17.7",
    domain: Domain = Domain.GEOMETRY,
    problem_type: str = "stage17_exact_mixed_fixture",
) -> Problem:
    return Problem(
        question_template="fixture",
        steps=tuple(ReasoningStep(content=step) for step in steps),
        answer=answer,
        stage=stage,
        domain=domain,
        problem_type=problem_type,
        difficulty=1.0,
        symbolic_answer=answer,
    )


def _exact_am_gm_steps() -> tuple[str, ...]:
    return (
        "given: family=stage17_mixed_strategy; positive_terms=true; fixed_product=true",
        "goal: choose theorem first move",
        "signals: objects=positive_terms; target=bound",
        "recognize: strategy=theorem_recognition_mixed, cue=first_move_discriminator",
        "choose_strategy: am_gm_direct",
        "first_move: pair_terms;equality_case",
        "precondition_check: selected=am_gm_direct; requires={positive_terms,fixed_product}; true={positive_terms,fixed_product}",
        "reject: jensen_without_convexity; requires={convexity}; known={convexity=false}",
        "reject: ptolemy; requires={cyclic_quad}; known={cyclic_quad=false}",
        "check_fit: selected=am_gm_direct; first_move=pair_terms",
    )


def test_exact_stage17_mixed_theorem_recognition_reaches_c2():
    problem = _problem(steps=_exact_am_gm_steps())

    report = build_certification_report(problem, required_level="C2", use_z3=False)

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert any(check.id == "stage17_mixed_strategy_selected_preconditions" for check in report.checks)
    assert any(check.id.startswith("stage17_mixed_strategy_reject_") for check in report.checks)


def test_exact_stage17_nt_theorem_choice_reaches_c2():
    problem = _problem(
        stage="17.10",
        domain=Domain.NUMBER_THEORY,
        answer="inverse_mod",
        problem_type="nt_theorem_choice_exact_fixture",
        steps=(
            "given: family=stage17_mixed_strategy; modulus_positive=true; gcd_is_one=true",
            "goal: choose theorem first move",
            "signals: objects=congruence; target=inverse",
            "recognize: strategy=theorem_recognition_mixed, cue=gcd_gate",
            "choose_strategy: inverse_mod",
            "first_move: compute gcd gate before selecting inverse/CRT/Euler",
            "precondition_check: selected=inverse_mod; requires={modulus_positive,gcd_is_one}; true={modulus_positive,gcd_is_one}",
            "reject: inverse_mod_without_gcd_check; requires={gcd_unknown}; known={gcd_unknown=false}",
            "reject: euler_without_coprime_gate; requires={coprime_unchecked}; known={coprime_unchecked=false}",
            "check_fit: selected=inverse_mod; first_move=gcd_gate",
        ),
    )

    report = build_certification_report(problem, required_level="C2", use_z3=False)

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_stage17_selected_false_precondition_blocks_c2():
    steps = tuple(
        step.replace("positive_terms=true", "positive_terms=false").replace(
            "true={positive_terms,fixed_product}",
            "true={fixed_product}",
        )
        for step in _exact_am_gm_steps()
    )
    problem = _problem(steps=steps)

    report = build_certification_report(problem, required_level="C2", use_z3=False)

    assert not report.accepted
    assert report.achieved_level is CertificationLevel.C0_SHAPE_VALID
    assert any(
        check.id == "stage17_mixed_strategy_selected_preconditions"
        and check.status.value == "refuted"
        for check in report.checks
    )


def test_stage17_rejected_distractor_must_have_false_precondition():
    steps = tuple(
        step.replace("known={convexity=false}", "known={convexity=true}")
        for step in _exact_am_gm_steps()
    )
    problem = _problem(steps=steps)

    report = build_certification_report(problem, required_level="C2", use_z3=False)

    assert not report.accepted
    assert report.achieved_level is CertificationLevel.C0_SHAPE_VALID
    assert any(
        check.id.startswith("stage17_mixed_strategy_reject_")
        and check.status.value == "refuted"
        for check in report.checks
    )


def test_exact_stage17_generator_sample_reaches_c2():
    # Route-then-execute rewrite (family_17): the 17.7 generator now executes
    # the chosen opening (here AM-GM) to a computed answer and the oracle
    # recomputes it from cert_payload.
    problem = GeneratorRegistry.get("theorem_recognition_mixed_17_7").generate(
        problem_type="am_gm",
        _rng=random.Random(17),
    )

    report = build_certification_report(problem, required_level="C2", use_z3=False)

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert any(check.id == "stage17_route_execution" for check in report.checks)


def test_exact_capstone_stage17_sample_reaches_c2():
    # 17.8 migrated to route-then-execute (family_17): executes AM-GM to a
    # computed minimum, rejecting Jensen (unchecked convexity) in a gate ✗ line.
    problem = GeneratorRegistry.get("inequality_first_move_distractors_17_8").generate(
        _rng=random.Random(17),
    )

    report = build_certification_report(problem, required_level="C2", use_z3=False)

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert any(check.id == "stage17_route_execution" for check in report.checks)
