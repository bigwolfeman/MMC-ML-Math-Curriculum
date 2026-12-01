from __future__ import annotations

from dataclasses import dataclass
from types import SimpleNamespace

import pytest

from olympiad_data.core.types import Domain, Problem, ReasoningStep
from olympiad_data.curriculum.sampler import CurriculumSampler


def _problem(problem_type: str = "certified_probe", stage: int = 2) -> Problem:
    return Problem(
        question_template="{{COMPUTE_QUERY}} $1 + 1$?",
        steps=(ReasoningStep("$1 + 1 = 2$"),),
        answer="2",
        stage=stage,
        domain=Domain.ARITHMETIC,
        problem_type=problem_type,
        difficulty=0.5,
    )


class FixedGenerator:
    def __init__(self, problem: Problem) -> None:
        self.problem = problem
        self.calls = 0

    def generate(self, **kwargs) -> Problem:
        self.calls += 1
        return self.problem


@dataclass(frozen=True)
class CertifiedProblem:
    problem: Problem
    report: object


def _state(current_stage: int = 2) -> SimpleNamespace:
    return SimpleNamespace(
        current_stage=current_stage,
        max_stage=3,
        get_accuracy=lambda stage: 0.5,
        get_previous_stages=lambda: [1],
    )


def test_certified_sampler_raises_on_certification_failure_without_fallback(monkeypatch) -> None:
    stage_2_generator = FixedGenerator(_problem(problem_type="reject_me", stage=2))
    stage_1_generator = FixedGenerator(_problem(problem_type="fallback_would_be_wrong", stage=1))
    requested_stages: list[int] = []

    def fake_generators(stage):
        requested_stages.append(stage)
        if stage == 2:
            return [stage_2_generator]
        if stage == 1:
            return [stage_1_generator]
        return []

    def reject(problem, *, required_level=None, policy=None):
        assert policy == "olympiad_certified"
        raise RuntimeError("oracle rejected")

    sampler = CurriculumSampler(
        state=_state(),
        certification_required=True,
        min_certification_level="C2_proof_leaf",
        seed=7,
    )
    monkeypatch.setattr(sampler, "_get_generators_for_stage", fake_generators)
    monkeypatch.setattr(
        "olympiad_data.curriculum.sampler._certify_problem_for_training",
        reject,
    )

    with pytest.raises(RuntimeError, match="Certification failed for stage 2, problem_type=reject_me"):
        sampler.sample_single(force_stage=2, force_category="current")

    assert requested_stages == [2]
    assert stage_2_generator.calls == 1
    assert stage_1_generator.calls == 0


def test_certified_sampler_returns_only_accepted_problem(monkeypatch) -> None:
    problem = _problem(problem_type="accepted", stage=2)
    generator = FixedGenerator(problem)
    reports: list[object] = []

    def accept(problem, *, required_level=None, policy=None):
        assert policy == "olympiad_certified"
        report = SimpleNamespace(required_level=required_level, accepted=True)
        reports.append(report)
        return CertifiedProblem(problem=problem, report=report)

    sampler = CurriculumSampler(
        state=_state(),
        certification_required=True,
        min_certification_level="C1_answer_oracle",
        seed=11,
    )
    monkeypatch.setattr(sampler, "_get_generators_for_stage", lambda stage: [generator])
    monkeypatch.setattr(
        "olympiad_data.curriculum.sampler._certify_problem_for_training",
        accept,
    )

    sampled, stage, category = sampler.sample_single(force_stage=2, force_category="current")

    assert sampled is problem
    assert stage == 2
    assert category == "current"
    assert generator.calls == 1
    assert reports[0].required_level == "C1_answer_oracle"


def test_certified_sampler_accepts_real_stage24_lean_backed_data() -> None:
    sampler = CurriculumSampler(
        state=_state(current_stage=28),
        certification_required=True,
        seed=13,
    )

    sampled, stage, category = sampler.sample_single(force_stage="28.15", force_category="current")

    assert sampled.stage == "28.15"
    assert stage == "28.15"
    assert category == "current"
