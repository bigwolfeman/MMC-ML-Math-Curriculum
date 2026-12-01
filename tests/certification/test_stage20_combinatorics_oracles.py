from dataclasses import replace
import random

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.generators.registry import GeneratorRegistry


def test_stage20_15_multi_lemma_assembly_certifies_only_bound_leaves():
    problem = GeneratorRegistry.get("combinatorics_multi_lemma_assembly_20_15").generate(
        _rng=random.Random(0)
    )

    report = build_certification_report(problem, policy="olympiad_certified")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C3_PROOF_ASSEMBLY
    assert any(
        check.kind == "combinatorics_interval_cardinality"
        and "certifies_leaf=L1" in check.details
        for check in report.checks
    )
    assert any(
        check.kind == "combinatorics_exact_count"
        and "certifies_leaf=L2" in check.details
        for check in report.checks
    )


def test_stage20_partition_oracle_refutes_bad_distinct_odd_count():
    problem = GeneratorRegistry.get("partitions_q_lite_20_9").generate(
        problem_type="edge",
        _rng=random.Random(0),
    )
    bad = replace(problem, answer="5", symbolic_answer="5", numeric_answer=5.0)

    report = build_certification_report(bad, policy="olympiad_certified")

    assert not report.accepted
    assert any(
        check.kind == "combinatorics_exact_count"
        and check.status.value == "refuted"
        and "independently_recomputed=8" in check.message
        for check in report.checks
    )

