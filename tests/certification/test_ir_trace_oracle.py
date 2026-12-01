"""Band 85's certification is only worth having if it REFUTES a broken trace.

The ledger's recurring lesson is that certification proves the answer is right,
not that the trace derives it -- and that a `symbolic_answer` compared against
the generator's own metadata certifies nothing at all. So every test here that
asserts acceptance is paired with a tamper that must be rejected, and the
tampers are the point.
"""

from __future__ import annotations

import dataclasses
import random

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.certification import build_certification_report
from olympiad_data.certification.ir_trace import is_ir_bridge_certification_stage
from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.core.types import ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.tools import VerificationStatus

LANES = (
    "ir_bridge_gsm8k_85_1",
    "ir_bridge_gsm8k_85_2",
    "ir_bridge_gsm8k_85_3",
    "ir_bridge_gsm8k_85_4",
    "ir_bridge_gsm8k_85_5",
)

IR_CHECK_IDS = {
    "ir_defined_before_use",
    "ir_execute_recovers_answer",
    "ir_facts_grounded",
    "ir_no_derived_as_given",
    "ir_no_dead_steps",
    "ir_perturbation",
    "ir_round_trip",
}


def _problem(name: str, seed: int):
    return GeneratorRegistry.get(name).generate(
        _rng=random.Random(seed), difficulty=1.0
    )


def _report(problem):
    return build_certification_report(problem, policy="olympiad_certified")


def _refuted(report):
    return {
        check.id
        for check in report.checks
        if check.status is VerificationStatus.REFUTED
    }


def test_band_85_routes_to_the_ir_verifier():
    assert is_ir_bridge_certification_stage("85.1")
    assert is_ir_bridge_certification_stage("85")
    assert not is_ir_bridge_certification_stage("84.10")
    assert not is_ir_bridge_certification_stage("8.5")


@pytest.mark.parametrize("name", LANES)
def test_clean_samples_certify_at_c1_via_the_ir_battery(name):
    for seed in range(40):
        report = _report(_problem(name, seed))
        assert report.accepted, f"{name} seed {seed}: {report.checks}"
        assert report.achieved_level is CertificationLevel.C1_ANSWER_ORACLE
        ran = {check.id for check in report.checks}
        missing = IR_CHECK_IDS - ran
        assert not missing, (
            f"{name}: the IR battery did not run {sorted(missing)}; acceptance "
            "would rest on trace shape alone"
        )


@pytest.mark.parametrize("name", LANES)
def test_c1_does_not_come_from_a_self_comparison(name):
    """`_symbolic_answer_check` compares `symbolic_answer` to `answer`, which is
    a tautology when a generator sets both. Band 85 must leave them unset so the
    only route to C1 is the executor re-deriving the answer.
    """

    problem = _problem(name, 0)
    assert problem.numeric_answer is None
    assert problem.symbolic_answer is None
    ran = {check.id for check in _report(problem).checks}
    assert "symbolic_answer" not in ran
    assert "numeric_answer" not in ran


@pytest.mark.parametrize("name", LANES)
def test_a_wrong_answer_is_refuted(name):
    problem = _problem(name, 1)
    tampered = dataclasses.replace(problem, answer=str(problem.answer) + "7")
    report = _report(tampered)
    assert not report.accepted
    assert "trace_shape" in _refuted(report)


@pytest.mark.parametrize("name", LANES)
def test_tampered_arithmetic_is_refuted(name):
    """The trace is re-parsed and compared by semantic signature, so a single
    corrupted compute line is caught -- not merely a corrupted payload.
    """

    problem = _problem(name, 2)
    steps = list(problem.steps)
    target = next(
        index
        for index, step in enumerate(steps)
        if "=" in step.content
        and not step.content.startswith(("given:", "derive:", "goal:", "answer:"))
    )
    head = steps[target].content.rsplit("= ", 1)[0]
    steps[target] = ReasoningStep(content=f"{head}= 999999")
    report = _report(dataclasses.replace(problem, steps=tuple(steps)))
    assert not report.accepted
    assert "trace_shape" in _refuted(report)


def test_a_fact_less_record_still_routes_to_the_full_trace_lane():
    """Every quantity spelled out ("two boxes of fourteen pencils") grounds as a
    relation literal, so the record has no facts and its trace opens on
    `derive:` rather than `given:`. The lane discriminator used to key off a
    leading `given:` and mis-routed these into compute-replay, which refused
    them for not being their own proof steps -- 2 of every 150 draws in 85.1.
    0.5% of the pool is fact-less, so this is small but permanent.
    """

    from olympiad_data.generators.ir_bridge import load_ir_pool

    fact_less = [
        record
        for records in load_ir_pool().values()
        for record in records
        if not record.facts
    ]
    assert fact_less, "no fact-less records in the pool; this test needs restating"
    assert len(fact_less) < 2000, "fact-less records should be a small minority"

    from olympiad_data.certification.ir_trace import verify_ir_trace
    from olympiad_data.generators.cert_payload import encode_cert_payload
    from olympiad_data.ir.render import render_trace
    from olympiad_data.ir.serialize import record_to_dict
    from olympiad_data.generators.base import Problem
    from olympiad_data.core.types import Domain

    for record in fact_less[:20]:
        steps = tuple(
            ReasoningStep(content=line)
            for line in render_trace(record).splitlines()
        )
        assert not steps[0].content.startswith("given:")
        problem = Problem(
            question_template=record.natural_question,
            steps=steps,
            answer=record.answer,
            stage="85.1",
            domain=Domain.ALGEBRA,
            problem_type="ir_bridge_shallow",
            difficulty=1.0,
            cert_payload=encode_cert_payload(record_to_dict(record)),
        )
        report = verify_ir_trace(problem)
        assert report.valid, f"{record.problem_id}: {report.errors}"


def test_dropping_the_derivation_is_refuted():
    """A trace that states givens and jumps to the answer is the magic-jump
    failure this whole band exists to avoid.
    """

    problem = _problem("ir_bridge_gsm8k_85_2", 3)
    kept = tuple(
        step for step in problem.steps if not step.content.startswith("derive:")
    )
    assert len(kept) < len(problem.steps)
    report = _report(dataclasses.replace(problem, steps=kept))
    assert not report.accepted


@pytest.mark.parametrize("name", LANES)
def test_a_missing_payload_is_refuted_not_waved_through(name):
    problem = _problem(name, 4)
    report = _report(dataclasses.replace(problem, cert_payload=None))
    assert not report.accepted
    assert "trace_shape" in _refuted(report)


@pytest.mark.parametrize("name", LANES)
def test_a_payload_from_a_different_record_is_refuted(name):
    """Guards the seam: the payload certifies, the trace certifies, but they
    describe different problems.
    """

    problem = _problem(name, 5)
    other = _problem(name, 6)
    assert problem.cert_payload != other.cert_payload
    report = _report(dataclasses.replace(problem, cert_payload=other.cert_payload))
    assert not report.accepted


def test_the_strategy_validator_would_have_rejected_every_clean_trace():
    """Why band 85 needed its own verifier at all.

    If this ever starts passing, `verify_strategy_trace` learned the IR grammar
    and the dispatch in `certifier.py` should be re-examined rather than left as
    a silent no-op branch.
    """

    from olympiad_data.traces.strategy import verify_strategy_trace

    problem = _problem("ir_bridge_gsm8k_85_1", 7)
    assert not verify_strategy_trace(problem.steps, use_z3=False).valid
