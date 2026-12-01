import random
from dataclasses import replace

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry


def _problem(
    *,
    steps: tuple[str, ...],
    answer: str,
    problem_type: str,
    stage: str = "16.7",
    numeric_answer: float | None = None,
) -> Problem:
    return Problem(
        question_template="number theory fixture",
        steps=tuple(ReasoningStep(content=step) for step in steps),
        answer=answer,
        stage=stage,
        domain=Domain.NUMBER_THEORY,
        problem_type=problem_type,
        difficulty=1.0,
        numeric_answer=numeric_answer,
    )


def _report(problem: Problem):
    return build_certification_report(problem, required_level="C2", use_z3=False)


def _check(report, kind: str):
    return next(check for check in report.checks if check.kind == kind)


def _check_id(report, check_id: str):
    return next(check for check in report.checks if check.id == check_id)


def _replace_step(problem: Problem, old: str, new: str) -> Problem:
    steps = tuple(
        replace(step, content=new if step.content == old else step.content)
        for step in problem.steps
    )
    return replace(problem, steps=steps)


def test_crt_pair_oracle_accepts_compatible_and_incompatible_pairs():
    compatible = _problem(
        steps=(
            "given: x==2 mod 6, x==8 mod 9",
            "goal: merge a non-coprime CRT pair",
            "signals: moduli have shared gcd",
            "recognize: strategy=crt_construction, cue=noncoprime_pair",
            "precondition_check: moduli>1 and gcd=3",
            "case: residue_gap=6 divisible by gcd=3",
            "construct: x==8 mod 18",
            "check: constructed residue satisfies both congruences",
        ),
        answer="8 mod 18",
        problem_type="compatible_pair",
        stage="16.9",
    )
    incompatible = _problem(
        steps=(
            "given: residue_a=2 mod 6, residue_b=3 mod 9",
            "goal: decide whether the CRT system is compatible",
            "signals: shared gcd requires residues agree modulo gcd",
            "recognize: strategy=crt_construction, cue=noncoprime_compatibility_gate",
            "normalize: gcd(6, 9)=3",
            "case: 3-2 not divisible by 3",
            "reject: incompatible residue classes",
            "check: no integer can have two different residues modulo the shared gcd",
        ),
        answer="no solution",
        problem_type="incompatible_non_coprime_crt",
    )

    for problem in (compatible, incompatible):
        report = _report(problem)
        assert report.accepted, report.checks
        assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
        assert _check(report, "crt_compatibility").status.value == "verified"


def test_crt_pair_oracle_refutes_bad_constructed_residue():
    problem = _problem(
        steps=(
            "given: x==2 mod 6, x==8 mod 9",
            "goal: merge a non-coprime CRT pair",
            "signals: moduli have shared gcd",
            "recognize: strategy=crt_construction, cue=noncoprime_pair",
            "precondition_check: moduli>1 and gcd=3",
            "case: residue_gap=6 divisible by gcd=3",
            "construct: x==14 mod 18",
            "check: constructed residue satisfies both congruences",
        ),
        answer="14 mod 18",
        problem_type="compatible_pair",
        stage="16.9",
    )

    report = _report(problem)

    assert not report.accepted
    assert _check(report, "crt_compatibility").status.value == "refuted"


def test_inverse_and_linear_congruence_oracles_recompute_exactly():
    inverse = _problem(
        steps=(
            "given: solve 7u==1 mod 40",
            "goal: find a modular inverse",
            "signals: inverse exists exactly when gcd(value,modulus)=1",
            "recognize: strategy=crt_construction, cue=invertibility_gate",
            "normalize: gcd(7, 40)=1",
            "construct: u=23",
            "check: 7*23 mod 40=1",
        ),
        answer="23",
        problem_type="modular_inverse_exists",
    )
    blocked = _problem(
        steps=(
            "given: solve 6u==1 mod 10",
            "goal: decide whether an inverse exists",
            "signals: inverse requires coefficient coprime to modulus",
            "recognize: strategy=crt_construction, cue=invertibility_gate",
            "precondition_check: modulus>1 and gcd=2",
            "reject: gcd is not 1",
            "check: left side is divisible by gcd but rhs=1 is not",
        ),
        answer="no inverse",
        problem_type="inverse_blocked",
        stage="16.10",
    )
    linear = _problem(
        steps=(
            "given: solve 6x==8 mod 10",
            "goal: solve a non-coprime linear congruence",
            "signals: coefficient and modulus have gcd greater than 1",
            "recognize: strategy=gcd_normalization, cue=linear_congruence_gcd_gate",
            "precondition_check: modulus>1 and gcd=2 divides rhs",
            "normalize: divide by gcd -> 3x==4 mod 5",
            "construct: solutions mod 10 are {3, 8}",
            "check: every listed residue satisfies the original congruence",
        ),
        answer="{3, 8}",
        problem_type="linear_congruence_many",
        stage="16.10",
    )

    for problem, kind in ((inverse, "modular_inverse"), (blocked, "modular_inverse"), (linear, "linear_congruence")):
        report = _report(problem)
        assert report.accepted, report.checks
        assert _check(report, kind).status.value == "verified"


def test_residue_table_oracle_checks_coverage_and_answer_set():
    problem = _problem(
        steps=(
            "given: x^2==3 mod 7",
            "goal: use a finite residue table",
            "signals: small modulus makes all square residues enumerable",
            "recognize: strategy=modular_obstruction, cue=residue_table_contradiction",
            "choose_modulus: 7 with square_residues={0, 1, 2, 4}",
            "case: target=3 not in table",
            "check: no residue class squares to target",
        ),
        answer="no solution",
        problem_type="small_table",
        stage="16.13",
    )

    report = _report(problem)

    assert report.accepted, report.checks
    assert _check(report, "residue_table").status.value == "verified"


def test_residue_table_oracle_refutes_incomplete_square_table():
    problem = _problem(
        steps=(
            "given: x^2==2 mod 7",
            "goal: use a finite residue table",
            "signals: small modulus makes all square residues enumerable",
            "recognize: strategy=modular_obstruction, cue=residue_table_contradiction",
            "choose_modulus: 7 with square_residues={0, 1, 4}",
            "case: target=3 not in table",
            "check: no residue class squares to target",
        ),
        answer="no solution",
        problem_type="small_table",
        stage="16.13",
    )

    report = _report(problem)

    assert not report.accepted
    assert _check(report, "residue_table").status.value == "refuted"


def test_residue_table_oracle_refutes_target_that_is_actually_square():
    problem = _problem(
        steps=(
            "given: x^2==2 mod 7",
            "goal: use a finite residue table",
            "signals: small modulus makes all square residues enumerable",
            "recognize: strategy=modular_obstruction, cue=residue_table_contradiction",
            "choose_modulus: 7 with square_residues={0, 1, 2, 4}",
            "case: target=2 not in table",
            "check: no residue class squares to target",
        ),
        answer="no solution",
        problem_type="small_table",
        stage="16.13",
    )

    report = _report(problem)

    assert not report.accepted
    assert _check(report, "residue_table").status.value == "refuted"


def test_expected_quadratic_residue_refutation_certifies_only_with_contradiction_marker():
    # 2026-07-19 honest-C3 reconcile: C3 requires >=2 genuine leaves (the maintainer's
    # FINAL policy). The QR refutation (L_qr) is now assembled with a
    # load-bearing mod-7 residue coverage (L_cases, which L_qr depends on), so
    # the contradiction proof honestly reaches C3 — the shape stage 19.7 emits.
    problem = _problem(
        steps=(
            "given: assume x^2==3 mod 7 for a contradiction",
            "goal: assemble the contradiction leaf into a proof",
            "signals: false modular branch must be marked as assumption-to-contradiction",
            "recognize: strategy=proof_assembly, cue=number_theory_refutation_leaf",
            "claim: P0 integer square branch assumption",
            "lemma: L_cases residue classes mod 7 cover integers",
            "lemma: L_qr quadratic residue contradiction",
            "depends_on: L_cases <- {P0}",
            "depends_on: L_qr <- {P0,L_cases}",
            (
                "check: expected_refutation=quadratic_residue; "
                "mode=assumption_to_contradiction; modulus=7; target=3; "
                "residues={0,1,2,4}"
            ),
            "verified_by: L_cases <- branch_exhaustive:modulus=7,residues={0,1,2,3,4,5,6}",
            "verified_by: L_qr <- nt_quadratic_residue_contradiction",
            "assemble: target <- {L_qr,L_cases}",
            "check: deps={L_qr,L_cases}; branches_exhaustive=single",
            "answer: contradiction assembled",
        ),
        answer="contradiction assembled",
        problem_type="quadratic_residue_contradiction",
        stage="23.5",
    )

    report = build_certification_report(problem, required_level="C3", use_z3=False)

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C3_PROOF_ASSEMBLY
    contradiction = next(
        check for check in report.checks if check.id == "nt_quadratic_residue_contradiction"
    )
    assert contradiction.status.value == "verified"
    leaf_check = next(check for check in report.checks if check.id == "proof_leaf_certificates")
    assert leaf_check.status.value == "verified"
    assert leaf_check.details == (
        "L_cases->branch_exhaustive:7",
        "L_qr->nt_quadratic_residue_contradiction",
    )


def test_quadratic_residue_refutation_without_contradiction_marker_is_poison():
    problem = _problem(
        steps=(
            "given: assume x^2==3 mod 7 for a contradiction",
            "goal: assemble the contradiction leaf into a proof",
            "signals: false modular branch must be marked as assumption-to-contradiction",
            "recognize: strategy=proof_assembly, cue=number_theory_refutation_leaf",
            "claim: P0 integer square branch assumption",
            "lemma: L_qr quadratic residue contradiction",
            "depends_on: L_qr <- {P0}",
            (
                "check: expected_refutation=quadratic_residue; modulus=7; "
                "target=3; residues={0,1,2,4}"
            ),
            "verified_by: L_qr <- nt_quadratic_residue_contradiction",
            "assemble: target <- {L_qr}",
            "check: deps={L_qr}; branches_exhaustive=single",
            "answer: contradiction assembled",
        ),
        answer="contradiction assembled",
        problem_type="quadratic_residue_contradiction",
        stage="23.5",
    )

    report = build_certification_report(problem, required_level="C3", use_z3=False)

    assert not report.accepted
    contradiction = next(
        check for check in report.checks if check.id == "nt_quadratic_residue_contradiction"
    )
    assert contradiction.status.value == "refuted"
    assert report.achieved_level is CertificationLevel.C0_SHAPE_VALID


def test_descent_measure_oracle_accepts_strict_nonnegative_decrease():
    problem = _problem(
        steps=(
            "given: minimal positive solution has descent measure 25",
            "goal: certify the descent step reaches a smaller nonnegative measure",
            "signals: infinite descent requires a strict well-founded decrease",
            "recognize: strategy=infinite_descent, cue=measure_decrease",
            "descent_step: measure_before=25; measure_after=16",
            "check: descent measure is nonnegative before and after and strictly decreases",
        ),
        answer="smaller solution",
        problem_type="descent_measure_decrease",
        stage="23.7",
    )

    report = _report(problem)

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert _check(report, "descent_measure").status.value == "verified"


def test_descent_measure_oracle_refutes_non_decrease():
    problem = _problem(
        steps=(
            "given: minimal positive solution has descent measure 25",
            "goal: certify the descent step reaches a smaller nonnegative measure",
            "signals: infinite descent requires a strict well-founded decrease",
            "recognize: strategy=infinite_descent, cue=measure_decrease",
            "descent_step: measure_before=25; measure_after=25",
            "check: descent measure is nonnegative before and after and strictly decreases",
        ),
        answer="smaller solution",
        problem_type="descent_measure_decrease",
        stage="23.7",
    )

    report = _report(problem)

    assert not report.accepted
    assert _check(report, "descent_measure").status.value == "refuted"


def test_generated_vieta_second_root_reaches_c2_and_refutes_bad_jump():
    problem = GeneratorRegistry.get("vieta_jumping_ii_23_8").generate(
        _rng=random.Random(0)
    )

    report = _report(problem)

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert _check(report, "vieta_descent").status.value == "verified"

    bad = _problem(
        steps=(
            "given: t^2-7t+10=0 has root 5",
            "goal: produce the smaller Vieta root",
            "signals: monic integer quadratic preserves integral roots",
            "recognize: strategy=vieta_jumping, cue=second_root_descent",
            "jump: t'=7-5=3",
            "check: roots multiply to 10 and t'<root",
        ),
        answer="3",
        problem_type="second_root_descent",
        stage="23.8",
        numeric_answer=3.0,
    )
    bad_report = _report(bad)

    assert not bad_report.accepted
    assert _check(bad_report, "vieta_descent").status.value == "refuted"


def test_generated_pell_recurrence_reaches_c2_and_refutes_bad_candidate():
    problem = GeneratorRegistry.get("pell_recurrence_solutions_23_9").generate(
        problem_type="next_solution",
        _rng=random.Random(0),
    )

    report = _report(problem)

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert _check(report, "pell_recurrence").status.value == "verified"

    bad = _problem(
        steps=(
            "given: minimal Pell solution (3, 2) for D=2",
            "goal: construct the next positive solution",
            "signals: multiply by the fundamental unit once",
            "recognize: strategy=bounding_integer_solutions, cue=pell_recurrence_step",
            "construct: next=(17, 11)",
            "check: 17^2-2*11^2=1",
        ),
        answer="(17, 11)",
        problem_type="next_solution",
        stage="23.9",
    )
    bad_report = _report(bad)

    assert not bad_report.accepted
    assert _check(bad_report, "pell_recurrence").status.value == "refuted"


def test_multiplicative_function_oracle_recomputes_from_factorization():
    problem = _problem(
        steps=(
            "given: n=36",
            "goal: compute phi(n), tau(n), sigma(n)",
            "signals: multiplicative functions factor over prime powers",
            "recognize: strategy=order_modulo, cue=arithmetic_function_factorization",
            "precondition_check: n positive and factorization=2^2*3^2",
            "construct: phi=12, tau=9, sigma=91",
            "check: local prime-power factors multiply",
        ),
        answer="phi=12, tau=9, sigma=91",
        problem_type="phi_tau_sigma",
        stage="16.12",
    )

    report = _report(problem)

    assert report.accepted, report.checks
    assert _check(report, "multiplicative_functions").status.value == "verified"


def test_multiplicative_function_oracle_refutes_bad_sigma():
    problem = _problem(
        steps=(
            "given: n=36",
            "goal: compute phi(n), tau(n), sigma(n)",
            "signals: multiplicative functions factor over prime powers",
            "recognize: strategy=order_modulo, cue=arithmetic_function_factorization",
            "precondition_check: n positive and factorization=2^2*3^2",
            "construct: phi=12, tau=9, sigma=92",
            "check: local prime-power factors multiply",
        ),
        answer="phi=12, tau=9, sigma=92",
        problem_type="phi_tau_sigma",
        stage="16.12",
    )

    report = _report(problem)

    assert not report.accepted
    assert _check(report, "multiplicative_functions").status.value == "refuted"


def test_valuation_oracles_cover_lte_and_zero_domain_gate():
    p2_lte = _problem(
        steps=(
            "given: prime=2, base=9, exponent=24",
            "goal: decide whether p=2 LTE applies",
            "signals: odd base and even exponent trigger p=2 LTE",
            "recognize: strategy=valuation_lifting, cue=p2_lte_branch",
            "precondition_check: base odd, exponent even, input nonzero",
            "valuation: result=6",
            "check: v_2(a-1)+v_2(a+1)+v_2(n)-1 applied",
        ),
        answer="6",
        problem_type="p2_lte",
        stage="16.17",
        numeric_answer=6.0,
    )
    zero = _problem(
        steps=(
            "given: prime=3, value=0",
            "goal: decide whether finite valuation exists",
            "signals: zero is divisible by every prime power",
            "recognize: strategy=valuation_lifting, cue=valuation_domain_gate",
            "precondition_check: prime=3 is valid but input is zero",
            "valuation: prime=3 zero_input is not finite",
            "reject: finite p-adic valuation of zero is undefined",
            "check: no maximal exponent exactly divides zero",
        ),
        answer="undefined",
        problem_type="zero_reject",
        stage="16.17",
    )

    for problem in (p2_lte, zero):
        report = _report(problem)
        assert report.accepted, report.checks
        assert _check(report, "valuation").status.value == "verified"


def test_generator_samples_from_stage16_and_23_target_families_reach_c2_without_z3():
    cases = (
        ("crt_construction_16_7", "two_modulus_crt"),
        ("non_coprime_crt_16_9", "compatible_pair"),
        ("modular_inverse_gcd_16_10", "linear_congruence_many"),
        ("multiplicative_functions_16_12", "phi_tau_sigma"),
        ("quadratic_residues_16_13", "small_table"),
        ("padic_edge_cases_16_17", "p2_lte"),
        ("crt_compatibility_graph_23_3", "compatible_graph"),
        ("multiplicative_functions_proofs_23_4", "n_equals_one"),
        ("quadratic_residue_contradictions_23_5", "legendre_reject"),
        ("lte_padic_proofs_23_6", "zero_reject"),
    )

    for name, problem_type in cases:
        problem = GeneratorRegistry.get(name).generate(problem_type=problem_type, _rng=random.Random(0))
        report = _report(problem)
        assert report.accepted, (name, problem_type, report.checks)
        assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_generated_euler_fermat_wilson_stage23_reaches_c2_for_all_families():
    cases = {
        "euler_valid": "nt_euler_power",
        "euler_invalid": "nt_euler_precondition",
        "fermat_prime": "nt_fermat_power",
        "wilson_prime": "nt_wilson_factorial",
    }
    gen = GeneratorRegistry.get("euler_fermat_wilson_23_1")

    for index, (problem_type, check_id) in enumerate(cases.items()):
        problem = gen.generate(problem_type=problem_type, _rng=random.Random(index))
        report = _report(problem)

        assert report.accepted, (problem_type, report.checks)
        assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
        assert _check_id(report, check_id).status.value == "verified"


def test_euler_fermat_wilson_oracles_refute_bad_arithmetic_and_preconditions():
    bad_euler = _problem(
        steps=(
            "given: base=2, exponent=24, modulus=9",
            "goal: decide whether Euler reduction is legal",
            "recognize: strategy=order_modulo, cue=euler_precondition_gate",
            "precondition_check: gcd(base,modulus)=1",
            "reject: Euler theorem requires gcd=1",
            "check: do not reduce exponent modulo phi without invertibility",
        ),
        answer="Euler invalid",
        problem_type="euler_invalid",
        stage="23.1",
    )
    bad_fermat = _problem(
        steps=(
            "given: prime=7, base=3, exponent=8",
            "goal: compute a power modulo a prime",
            "recognize: strategy=order_modulo, cue=fermat_precondition_gate",
            "precondition_check: modulus is prime and base not 0 mod prime",
            "rewrite: exponent mod p-1 is 1",
            "check: residue=2",
        ),
        answer="2",
        problem_type="fermat_prime",
        stage="23.1",
    )
    bad_wilson = _problem(
        steps=(
            "given: prime=7",
            "goal: compute (p-1)! modulo p",
            "recognize: strategy=order_modulo, cue=wilson_precondition_gate",
            "precondition_check: modulus is prime",
            "rewrite: (p-1)!==-1 mod p=5",
            "check: residue=5",
        ),
        answer="5",
        problem_type="wilson_prime",
        stage="23.1",
    )

    for problem, check_id in (
        (bad_euler, "nt_euler_precondition"),
        (bad_fermat, "nt_fermat_power"),
        (bad_wilson, "nt_wilson_factorial"),
    ):
        report = _report(problem)
        assert not report.accepted
        assert _check_id(report, check_id).status.value == "refuted"


def test_generated_exponential_diophantine_stage23_reaches_c2_for_all_families():
    gen = GeneratorRegistry.get("exponential_diophantine_assembly_23_11")
    cases = {
        "bounded_unique": "nt_exponential_bounded_search",
        "parity_reject": "nt_exponential_parity",
    }

    for index, (problem_type, check_id) in enumerate(cases.items()):
        problem = gen.generate(problem_type=problem_type, _rng=random.Random(index))
        report = _report(problem)

        assert report.accepted, (problem_type, report.checks)
        assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
        assert _check_id(report, check_id).status.value == "verified"


def test_exponential_diophantine_oracles_refute_bad_candidates_and_parity():
    bad_bounded = _problem(
        steps=(
            "given: 2^x+3^y=17 with x,y>=0",
            "goal: solve by exponent bounds",
            "recognize: strategy=bounding_integer_solutions, cue=exponential_bound_then_test",
            "bound: 0<=x<=4, 0<=y<=2",
            "case: solution_candidates=[(4, 1)]",
            "check: listed candidates are exactly the bounded solutions",
        ),
        answer="[(4, 1)]",
        problem_type="bounded_unique",
        stage="23.11",
    )
    bad_parity = _problem(
        steps=(
            "given: 2^x+2^y=10 with x,y>=1",
            "goal: reject by parity",
            "recognize: strategy=modular_obstruction, cue=exponential_parity",
            "choose_modulus: 2",
            "case: left_side==0 mod 2",
            "check: right_side=10 is 1 mod 2",
        ),
        answer="no solution",
        problem_type="parity_reject",
        stage="23.11",
    )

    for problem, check_id in (
        (bad_bounded, "nt_exponential_bounded_search"),
        (bad_parity, "nt_exponential_parity"),
    ):
        report = _report(problem)
        assert not report.accepted
        assert _check_id(report, check_id).status.value == "refuted"


def test_nt_multi_lemma_crt_then_euler_reaches_c3_and_refutes_bad_leaf():
    problem = GeneratorRegistry.get("nt_multi_lemma_assembly_23_12").generate(
        problem_type="crt_then_euler",
        _rng=random.Random(0),
    )

    report = build_certification_report(problem, required_level="C3")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C3_PROOF_ASSEMBLY
    assert _check_id(report, "nt_crt_pair").status.value == "verified"
    assert _check_id(report, "nt_euler_power").status.value == "verified"
    assert _check_id(report, "proof_leaf_certificates").details == (
        "L_crt->nt_crt_pair",
        "L_euler->nt_euler_power",
    )

    bad = _replace_step(
        problem,
        next(step.content for step in problem.steps if step.content.startswith("lemma: L_euler")),
        "lemma: L_euler gcd(11, 35)=1 and phi=25",
    )
    bad_report = build_certification_report(bad, required_level="C3")

    assert not bad_report.accepted
    assert _check_id(bad_report, "nt_euler_power").status.value == "refuted"


def test_nt_multi_lemma_residue_then_descent_rejects_unverified_leaf_certificate():
    problem = GeneratorRegistry.get("nt_multi_lemma_assembly_23_12").generate(
        problem_type="residue_then_descent",
        _rng=random.Random(0),
    )
    bad = _replace_step(
        problem,
        "verified_by: L1 <- nt_prime_square_descent",
        "verified_by: L1 <- nt_missing_descent",
    )

    report = build_certification_report(bad, required_level="C3")

    assert not report.accepted
    leaf_check = _check_id(report, "proof_leaf_certificates")
    assert leaf_check.status.value == "unknown"
    assert any("nt_missing_descent" in detail for detail in leaf_check.details)


def test_generated_stage23_prime_square_descent_reaches_c3_assembly():
    problem = GeneratorRegistry.get("nt_multi_lemma_assembly_23_12").generate(
        problem_type="residue_then_descent",
        _rng=random.Random(23),
    )

    report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C3_PROOF_ASSEMBLY
    descent = _check_id(report, "nt_prime_square_descent")
    assert descent.status.value == "verified"
    assert "certifies_leaf=L1" in descent.details
    assert "certifies_leaf=L2" in descent.details
    leaf_check = _check_id(report, "proof_leaf_certificates")
    assert leaf_check.status.value == "verified"
    assert leaf_check.details == (
        "L1->nt_prime_square_descent",
        "L2->nt_prime_square_descent",
    )


def test_generated_stage16_number_theory_problem_types_reach_c2():
    for stage_index in range(1, 19):
        stage = f"16.{stage_index}"
        for name in GeneratorRegistry.for_stage(stage, instantiate=False):
            gen = GeneratorRegistry.get(name)
            for offset, problem_type in enumerate(gen.problem_types):
                for seed in (0, 16, 1600 + stage_index + offset):
                    problem = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
                    report = build_certification_report(problem, policy="olympiad_certified")

                    assert report.accepted, (stage, name, problem_type, seed, report.checks)
                    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_stage16_exact_number_theory_leaves_refute_bad_claims():
    gcd_problem = GeneratorRegistry.get("gcd_normalization_16_6").generate(
        problem_type="linear_diophantine_obstruction",
        _rng=random.Random(0),
    )
    bad_gcd = _replace_step(
        gcd_problem,
        next(step.content for step in gcd_problem.steps if "linear_diophantine_gcd" in step.content),
        next(step.content for step in gcd_problem.steps if "linear_diophantine_gcd" in step.content).replace(
            "verdict=no_solution",
            "normalized=1x+1y=1",
        ),
    )
    bad_gcd_report = _report(bad_gcd)
    assert not bad_gcd_report.accepted
    assert _check_id(bad_gcd_report, "nt_linear_diophantine_gcd").status.value == "refuted"

    pell_problem = GeneratorRegistry.get("bounding_integer_solutions_16_8").generate(
        problem_type="pell_first_solution",
        _rng=random.Random(0),
    )
    bad_pell = _replace_step(
        pell_problem,
        next(step.content for step in pell_problem.steps if step.content.startswith("eval: candidate=")),
        "eval: candidate=(1, 1)",
    )
    bad_pell_report = _report(bad_pell)
    assert not bad_pell_report.accepted
    assert _check_id(bad_pell_report, "nt_pell_first_solution").status.value == "refuted"

    choice_problem = GeneratorRegistry.get("nt_recognition_distractors_16_18").generate(
        problem_type="choose_residue",
        _rng=random.Random(0),
    )
    bad_choice = _replace_step(
        choice_problem,
        next(step.content for step in choice_problem.steps if "nt_theorem_choice" in step.content),
        "check: prove_leaf: nt_theorem_choice selected=residue_table rejected=vieta; target=3; modulus=4; residues={0}",
    )
    bad_choice_report = _report(bad_choice)
    assert not bad_choice_report.accepted
    assert _check_id(bad_choice_report, "nt_theorem_choice").status.value == "refuted"


def test_prime_square_descent_refutes_composite_scale_factor():
    original = GeneratorRegistry.get("nt_multi_lemma_assembly_23_12").generate(
        problem_type="residue_then_descent",
        _rng=random.Random(23),
    )
    given = next(step.content for step in original.steps if step.content.startswith("given:"))
    bad = _replace_step(
        original,
        given,
        "given: positive integers x,y satisfy x^2=4y^2",
    )

    report = build_certification_report(bad, policy="olympiad_certified", use_z3=False)

    assert not report.accepted
    descent = _check_id(report, "nt_prime_square_descent")
    assert descent.status.value == "refuted"
    assert any("not prime" in detail for detail in descent.details)
    assert _check_id(report, "proof_leaf_certificates").status.value == "unknown"
