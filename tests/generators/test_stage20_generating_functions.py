import random

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.generators.registry import GeneratorRegistry


def test_stage20_generating_function_partition_and_bijection_families_certify():
    for stage in ("20.8", "20.9", "20.10", "20.14"):
        name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
        generator = GeneratorRegistry.get(name)
        for seed in range(20):
            problem = generator.generate(_rng=random.Random(seed))
            report = build_certification_report(problem, policy="olympiad_certified")

            assert report.accepted, (stage, seed, problem.problem_type, report.checks)
            assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_stage20_9_distinct_odd_partition_regression_nine_has_eight_states():
    name = GeneratorRegistry.for_stage("20.9", instantiate=False)[0]
    problem = GeneratorRegistry.get(name).generate(problem_type="edge", _rng=random.Random(0))
    report = build_certification_report(problem, policy="olympiad_certified")
    surface = "\n".join(step.content for step in problem.steps)

    assert "given: n=9" in surface
    assert "distinct_partitions↔odd_part_partitions" in surface
    assert problem.answer == "8"
    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF

