from __future__ import annotations

from types import SimpleNamespace

from olympiad_data.core.constants import DEFAULT_GENERATION_DIFFICULTY
from olympiad_data.core.types import Domain, Problem, ReasoningStep
from olympiad_data.curriculum.mixer import CurriculumMixer
from olympiad_data.curriculum.sampler import CurriculumSampler
from olympiad_data.generators.arithmetic.addition import SingleDigitAdditionGenerator
from olympiad_data.generators.base import Problem as BaseProblem
from olympiad_data.generators.base import ReasoningStep as BaseReasoningStep
from olympiad_data.runs.schema import (
    CheckpointStrategy,
    CompletionCriteria,
    RunConfig,
    StageSpec,
)


class CapturingGenerator:
    def __init__(self) -> None:
        self.seen_difficulties: list[float] = []

    def generate(self, difficulty: float = 0.5, **kwargs) -> Problem:
        self.seen_difficulties.append(difficulty)
        return Problem(
            question_template="{{COMPUTE_QUERY}} $1 + 1$?",
            steps=(ReasoningStep("$1 + 1 = 2$"),),
            answer="2",
            stage=1,
            domain=Domain.ARITHMETIC,
            problem_type="capture",
            difficulty=difficulty,
        )


def test_core_problem_metadata_normalizes_legacy_difficulty() -> None:
    problem = Problem(
        question_template="{{COMPUTE_QUERY}} $1 + 1$?",
        steps=(ReasoningStep("$1 + 1 = 2$"),),
        answer="2",
        stage=1,
        domain=Domain.ARITHMETIC,
        problem_type="metadata",
        difficulty=0.3,
    )

    assert problem.difficulty == DEFAULT_GENERATION_DIFFICULTY


def test_generator_base_problem_metadata_normalizes_legacy_difficulty() -> None:
    problem = BaseProblem(
        question_template="{{COMPUTE_QUERY}} $1 + 1$?",
        steps=(BaseReasoningStep("$1 + 1 = 2$"),),
        answer="2",
        stage=1,
        domain=Domain.ARITHMETIC,
        problem_type="metadata",
        difficulty=0.3,
    )

    assert problem.difficulty == DEFAULT_GENERATION_DIFFICULTY


def test_real_generator_normalizes_problem_metadata_from_legacy_call() -> None:
    problem = SingleDigitAdditionGenerator().generate(difficulty=0.3)

    assert problem.difficulty == DEFAULT_GENERATION_DIFFICULTY


def test_curriculum_sampler_passes_frozen_difficulty_for_current_and_lookback() -> None:
    generator = CapturingGenerator()
    state = SimpleNamespace(
        current_stage=2,
        max_stage=11,
        get_accuracy=lambda stage: 0.5,
        get_previous_stages=lambda: [1],
    )
    sampler = CurriculumSampler(state=state, difficulty=0.3, seed=123)
    sampler._get_generators_for_stage = lambda stage: [generator]  # type: ignore[method-assign]

    current, _, _ = sampler.sample_single(force_stage=2, force_category="current")
    lookback, _, _ = sampler.sample_single(force_stage=1, force_category="lookback")

    assert generator.seen_difficulties == [
        DEFAULT_GENERATION_DIFFICULTY,
        DEFAULT_GENERATION_DIFFICULTY,
    ]
    assert current.difficulty == DEFAULT_GENERATION_DIFFICULTY
    assert lookback.difficulty == DEFAULT_GENERATION_DIFFICULTY
    assert sampler.difficulty == DEFAULT_GENERATION_DIFFICULTY


def test_curriculum_mixer_freezes_category_difficulty_adjustments() -> None:
    mixer = CurriculumMixer(current_stage=2, difficulty=0.3, seed=123)

    assert mixer._get_difficulty_for_stage(2, "current") == DEFAULT_GENERATION_DIFFICULTY
    assert mixer._get_difficulty_for_stage(1, "review") == DEFAULT_GENERATION_DIFFICULTY
    assert mixer._get_difficulty_for_stage(3, "preview") == DEFAULT_GENERATION_DIFFICULTY

    mixer.set_difficulty(0.5)
    assert mixer.difficulty == DEFAULT_GENERATION_DIFFICULTY


def test_run_config_normalizes_legacy_default_difficulty() -> None:
    config = RunConfig(
        name="difficulty_freeze",
        description="Legacy difficulty config should not affect runtime generation",
        stages=[StageSpec(stage_id="5.2.1", description="One-step equations")],
        default_completion=CompletionCriteria(mode="steps", max_steps=100),
        default_checkpoint=CheckpointStrategy(mode="never"),
        default_difficulty=0.5,
    )

    assert config.default_difficulty == DEFAULT_GENERATION_DIFFICULTY
    assert config.get_stage_difficulty("5.2.1") == DEFAULT_GENERATION_DIFFICULTY
