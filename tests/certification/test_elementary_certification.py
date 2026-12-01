from __future__ import annotations

import random
from dataclasses import replace

import olympiad_data.generators  # noqa: F401 - register generators
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.rl import compile_experiment_tasks, load_rl_selection


def _sample_problem(stage: str, seed: int = 123):
    name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
    return GeneratorRegistry.get(name).generate(difficulty=1.0, _rng=random.Random(seed))


def test_stage5_symbolic_scratchpad_accepts_olympiad_policy_without_proof_language():
    problem = _sample_problem("5.1.1")

    report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)

    assert report.accepted, report.checks
    assert report.policy_name == "olympiad_certified"
    assert report.required_level is CertificationLevel.C0_SHAPE_VALID
    assert report.achieved_level is CertificationLevel.C1_ANSWER_ORACLE
    assert any(check.backend == "elementary" and check.status.value == "verified" for check in report.checks)


def test_stage5_fraction_answer_oracle_reaches_c1():
    problem = _sample_problem("5.10.1")

    report = build_certification_report(problem, required_level="C1", use_z3=False)

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C1_ANSWER_ORACLE
    assert any(check.id == "numeric_answer" and check.status.value == "verified" for check in report.checks)


def test_stage5_bad_numeric_metadata_rejects_c1():
    problem = _sample_problem("5.1.1")
    poisoned = replace(problem, numeric_answer=float(problem.numeric_answer or 0.0) + 1.0)

    report = build_certification_report(poisoned, required_level="C1", use_z3=False)

    assert not report.accepted
    assert any(check.id == "numeric_answer" and check.status.value == "refuted" for check in report.checks)


def test_stage5_equation_trace_without_check_rejects_shape():
    problem = _sample_problem("5.2.1")
    broken = replace(problem, steps=problem.steps[:-1])

    report = build_certification_report(broken, policy="olympiad_certified", use_z3=False)

    assert not report.accepted
    assert any("must include a check step" in check.message for check in report.checks)


def test_stage5_rl_config_now_compiles_with_certification_enabled():
    selection = load_rl_selection("reflect_retry_stage5")

    compiled = compile_experiment_tasks(selection, count=1, split="sample")

    assert selection.source.require_certification
    assert compiled[0].certification_report is not None
    assert compiled[0].certification_report.accepted
