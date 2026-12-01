from olympiad_data.runs.schema import (
    CheckpointStrategy,
    CompletionCriteria,
    RunConfig,
    StageSpec,
)


def test_train_completion_trackers_are_keyed_by_bundle_id():
    from train_olympiad import create_completion_trackers

    config = RunConfig(
        name="bundle_completion",
        description="Bundle completion tracker test",
        stages=[
            StageSpec(
                "bundle.20.core",
                "Stage 20 bundle",
                sample_stages=["20.1", "20.2"],
                eval_stages=["20.1", "20.2"],
            )
        ],
        default_completion=CompletionCriteria(
            mode="aime_accuracy",
            consecutive_perfect_evals=6,
            timeout_steps=100000,
        ),
        default_checkpoint=CheckpointStrategy(mode="on_complete"),
    )

    trackers = create_completion_trackers(config)

    assert set(trackers) == {"bundle.20.core"}
    assert trackers["bundle.20.core"].mode == "aime_accuracy"
    assert trackers["bundle.20.core"].target == 6


def test_run_config_start_stage_beats_model_config_default():
    from argparse import Namespace

    from train_olympiad import resolve_effective_start_stage

    config = RunConfig(
        name="bundle_start",
        description="Bundle start precedence test",
        stages=[
            StageSpec(
                "bundle.20.core",
                "Stage 20 bundle",
                sample_stages=["20.1", "20.2"],
                eval_stages=["20.1", "20.2"],
            )
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=1000),
        default_checkpoint=CheckpointStrategy(mode="on_complete"),
    )
    args = Namespace(start_stage="1", cli_defaults={"start_stage": "1"})

    assert (
        resolve_effective_start_stage(
            {"curriculum_start_stage": 1},
            args,
            config,
        )
        == "bundle.20.core"
    )


def test_explicit_cli_start_stage_beats_run_config():
    from argparse import Namespace

    from train_olympiad import resolve_effective_start_stage

    config = RunConfig(
        name="bundle_start",
        description="Bundle start CLI precedence test",
        stages=[
            StageSpec(
                "bundle.20.core",
                "Stage 20 bundle",
                sample_stages=["20.1", "20.2"],
                eval_stages=["20.1", "20.2"],
            )
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=1000),
        default_checkpoint=CheckpointStrategy(mode="on_complete"),
    )
    args = Namespace(start_stage="20.1", cli_defaults={"start_stage": "1"})

    assert resolve_effective_start_stage({}, args, config) == "20.1"


def test_run_config_bundle_graduation_advances_in_run_order():
    from train_olympiad import advance_curriculum_stage_for_run_config
    from olympiad_data.curriculum.state import CurriculumState

    config = RunConfig(
        name="bundle_graduation",
        description="Bundle graduation order test",
        stages=[
            StageSpec(
                "bundle.20.core",
                "Stage 20 core bundle",
                sample_stages=["20.1", "20.2"],
                eval_stages=["20.1", "20.2"],
            ),
            StageSpec(
                "bundle.20.proofs",
                "Stage 20 proofs bundle",
                sample_stages=["20.13", "20.14"],
                eval_stages=["20.13", "20.14"],
            ),
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=1000),
        default_checkpoint=CheckpointStrategy(mode="on_complete"),
    )
    state = CurriculumState(current_stage="bundle.20.core")
    state.total_steps = 600

    assert advance_curriculum_stage_for_run_config(state, config) == "bundle.20.proofs"
    assert state.current_stage == "bundle.20.proofs"
    assert state.graduations == [("bundle.20.core", 600)]

    state.total_steps = 1200
    assert advance_curriculum_stage_for_run_config(state, config) is None
    assert state.current_stage == "bundle.20.proofs"
