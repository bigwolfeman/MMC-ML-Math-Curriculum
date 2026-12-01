from __future__ import annotations

import random
from dataclasses import replace

import olympiad_data.generators.boolean_logic  # noqa: F401
import olympiad_data.generators.discrete_structures  # noqa: F401
import olympiad_data.generators.probability_stats  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.generators.registry import GeneratorRegistry


STAGE_IDS = tuple(
    [f"31.{index}" for index in range(1, 16)]
    + [f"34.{index}" for index in range(1, 13)]
    + [f"35.{index}" for index in range(1, 14)]
)


def _first_check(report, check_id: str):
    return next(check for check in report.checks if check.id == check_id)


def _generator_name(stage_id: str) -> str:
    return GeneratorRegistry.for_stage(stage_id, instantiate=False)[0]


def _problem(stage_id: str, *, edge: bool = False):
    # problem_type=None now samples a random case (data diversity), so pin the
    # base ("standard") case explicitly when a deterministic non-edge problem is
    # wanted — the generator's first problem_type is the base case.
    generator = GeneratorRegistry.get(_generator_name(stage_id))
    return generator.generate(
        problem_type="edge" if edge else generator.problem_types[0],
        _rng=random.Random(9000 + len(stage_id)),
    )


def test_stage31_34_35_generated_domains_certify_positive_and_edge_cases():
    for stage_id in STAGE_IDS:
        for edge in (False, True):
            problem = _problem(stage_id, edge=edge)
            report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)

            assert report.accepted, (stage_id, edge, report.checks)
            assert report.achieved_level in {
                CertificationLevel.C2_PROOF_LEAF,
                CertificationLevel.C3_PROOF_ASSEMBLY,
            }


def test_stage31_probability_stats_refutes_wrong_answer_and_keeps_denominator_zero_explicit():
    edge_problem = _problem("31.3", edge=True)
    edge_report = build_certification_report(edge_problem, policy="olympiad_certified", use_z3=False)
    exact = _first_check(edge_report, "probability_stats_exact")
    assert edge_problem.answer == "undefined"
    assert edge_report.accepted
    assert "leaf_answer=undefined" in exact.details

    tampered = replace(edge_problem, answer="0")
    report = build_certification_report(tampered, policy="olympiad_certified", use_z3=False)
    assert not report.accepted
    assert _first_check(report, "probability_stats_exact").status.value == "refuted"


def test_stage34_boolean_logic_refutes_wrong_answer_and_covers_boundary_logic():
    # New grammar: verdicts come from SAMPLED formulas, so scan seeds for each
    # classification outcome and for the vacuous forall rather than pinning one
    # seed to a fixed answer.
    classify_gen = GeneratorRegistry.get(_generator_name("34.6"))
    by_answer: dict[str, object] = {}
    for seed in range(400):
        problem = classify_gen.generate(_rng=random.Random(seed))
        by_answer.setdefault(problem.answer, problem)
    assert {"tautology", "contradiction", "satisfiable"} <= set(by_answer)

    forall_gen = GeneratorRegistry.get(_generator_name("34.8"))
    vacuous = next(
        p for seed in range(400)
        for p in [forall_gen.generate(problem_type="edge", _rng=random.Random(seed))]
        # 34.8 answers a certificate since 2026-07-25: `true,checked=N`.
        # The vacuous domain is the N=0 case.
        if p.answer == "true,checked=0" and "D=[]" in p.question_template
    )

    for problem in (*by_answer.values(), vacuous):
        report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)
        assert report.accepted, (problem.stage, problem.answer, report.checks)

    taut = by_answer["tautology"]
    tampered = replace(taut, answer="contradiction", symbolic_answer="contradiction")
    report = build_certification_report(tampered, policy="olympiad_certified", use_z3=False)
    assert not report.accepted
    assert _first_check(report, "boolean_logic_exact").status.value == "refuted"


def test_stage35_discrete_structures_refutes_wrong_answer_and_covers_empty_partition():
    # New grammar samples data, so scan seeds for both partition verdicts.
    part_gen = GeneratorRegistry.get(_generator_name("35.7"))
    by_answer: dict[str, object] = {}
    for seed in range(400):
        problem = part_gen.generate(_rng=random.Random(seed))
        by_answer.setdefault(problem.answer, problem)
    assert {"partition", "not_partition"} <= set(by_answer)

    for problem in by_answer.values():
        report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)
        assert report.accepted, (problem.answer, report.checks)

    good = by_answer["partition"]
    tampered = replace(good, answer="not_partition", symbolic_answer="not_partition")
    report = build_certification_report(tampered, policy="olympiad_certified", use_z3=False)
    assert not report.accepted
    assert _first_check(report, "discrete_structures_exact").status.value == "refuted"


def test_stage31_34_35_assembly_leaves_bind_external_certificates_for_c3():
    # Honest-C3 policy: each assembly is a GENUINE 2-leaf assembly whose two
    # leaves are independently recomputed by the oracle (one verified check per
    # leaf, each carrying a certifies_leaf= detail), bound into a valid DAG.
    cases = (
        ("31.15", ("prob_event", "prob_complement")),
        ("34.12", ("bool_true_rows", "bool_classification")),
        ("35.13", ("disc_injective", "disc_surjective")),
    )
    for stage_id, leaf_checks in cases:
        problem = _problem(stage_id)
        report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)
        graph = _first_check(report, "proof_leaf_certificates")

        assert report.accepted, (stage_id, report.checks)
        assert report.achieved_level is CertificationLevel.C3_PROOF_ASSEMBLY, (stage_id, report.achieved_level)
        for cid in leaf_checks:
            leaf = _first_check(report, cid)
            assert leaf.status.value == "verified", (stage_id, cid)
            assert any(detail.startswith("certifies_leaf=") for detail in leaf.details)
        assert graph.status.value == "verified"
