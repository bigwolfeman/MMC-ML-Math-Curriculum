import random

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.generators.registry import GeneratorRegistry


def test_stage20_graph_coloring_matching_and_extremal_families_certify():
    for stage in ("20.4", "20.5", "20.6", "20.7", "20.11", "20.12", "20.13"):
        name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
        generator = GeneratorRegistry.get(name)
        for seed in range(20):
            problem = generator.generate(_rng=random.Random(seed))
            report = build_certification_report(problem, policy="olympiad_certified")

            assert report.accepted, (stage, seed, problem.problem_type, report.checks)
            assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_stage20_hall_lite_edges_include_impossible_and_possible_cases():
    name = GeneratorRegistry.for_stage("20.5", instantiate=False)[0]
    generator = GeneratorRegistry.get(name)
    answers = {
        generator.generate(_rng=random.Random(seed)).answer
        for seed in range(80)
    }

    assert {"0", "1"}.issubset(answers)

