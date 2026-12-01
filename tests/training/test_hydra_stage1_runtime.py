import os
from pathlib import Path
import subprocess
import sys

import pytest
import torch
from hydra import compose, initialize_config_dir

from olympiad_data.training.hydra_runtime import (
    build_run_config,
    flatten_training_config,
    resolved_container,
    validate_resolved_training_config,
    validate_stage1_data,
)
from train_olympiad import create_generator_optimizer
from olympiad_data.curriculum.stages import MAX_STAGE, SIBLING_STAGE_IDS
from olympiad_data.vocab.runtime_resolver import enumerate_runtime_stage_ids


ROOT = Path(__file__).resolve().parents[2]


def _resolved():
    with initialize_config_dir(version_base="1.3", config_dir=str(ROOT / "configs")):
        config = compose(
            config_name="train/morph_seed_512_math_v2",
            overrides=["runtime.output_dir=/tmp/olympiad-stage1-test"],
        )
    return resolved_container(config)


def test_stage1_hydra_config_reaches_production_runtime_contract():
    flat = flatten_training_config(_resolved())

    assert flat["model"] == "morph_seed"
    assert "retention_gate_init" in flat["_declared_model_fields"]
    assert "hc_init_gain" in flat["_declared_model_fields"]
    assert (flat["d_model"], flat["d_ff"], flat["vocab_size"]) == (
        512,
        1408,
        49169,
    )
    assert (
        flat["n_layers"],
        flat["n_prelude"],
        flat["n_core"],
        flat["n_coda"],
    ) == (4, 4, 0, 0)
    assert flat["optimizer_name"] == "adamw"
    assert flat["optimizer_resume_policy"] == "strict"
    assert flat["no_wandb"] is False
    assert flat["optimizer_beta1"] == 0.9
    assert flat["optimizer_beta2"] == 0.999
    assert "optimizer_alpha_cap" not in flat
    assert flat["stage1_target_nonpad_tokens"] == 150_000_000
    assert flat["stage1_checkpoint_every_tokens"] == 25_000_000
    assert flat["stage1_full_vocab"] is True
    assert flat["auxiliary_stage1_weight"] == 1.0
    assert flat["auxiliary_post_stage1_weight"] == 0.0
    assert flat["require_certification"] is True
    assert flat["num_workers"] == 1
    assert flat["sample_every"] == 0
    assert flat["eval_every"] == 100
    assert flat["curriculum_holdout_batch_size"] == 25
    assert flat["curriculum_holdout_max_gen_tokens"] == 512
    assert flat["curriculum_holdout_seed_offset"] == 1592650257
    assert flat["stage1_milestone_eval"]["enabled"] is False
    assert flat["stage1_milestone_eval"]["token_milestones"] == []
    children = {child["name"]: child for child in flat["auxiliary_children"]}
    assert children["olympiad_formal_preview"]["role"] == "formal_math"
    assert children["olympiad_formal_preview"]["stage1_weight"] == 35.0
    assert children["paraphrase_invariance"]["role"] == "language_augmentation"
    assert "no_professor_forcing" not in flat
    # `forcing: teacher` is the config's declared value; resolving it must not raise.
    config = _resolved()
    assert config["trainer"]["forcing"] == "teacher"
    flatten_training_config(config)


def test_forcing_professor_is_rejected_by_hydra_runtime():
    config = _resolved()
    config["trainer"]["forcing"] = "professor"
    with pytest.raises(ValueError, match="trainer.forcing"):
        flatten_training_config(config)


def test_stage1_hydra_config_constructs_and_steps_real_adamw():
    flat = flatten_training_config(_resolved())
    parameter = torch.nn.Parameter(torch.tensor([1.0]))
    optimizer = create_generator_optimizer(
        [parameter],
        config=flat,
        learning_rate=flat["learning_rate"],
        weight_decay=flat["weight_decay"],
    )

    parameter.square().sum().backward()
    optimizer.step()

    assert isinstance(optimizer, torch.optim.AdamW)
    assert optimizer.param_groups[0]["betas"] == (0.9, 0.999)
    assert set(optimizer.state[parameter]) == {"step", "exp_avg", "exp_avg_sq"}


def test_composed_run_covers_every_real_stage_exactly_once_after_stage1():
    config = _resolved()
    run = build_run_config(config, config_root=ROOT / "configs")
    post_stage1 = [member for stage in run.stages[1:] for member in stage.sample_stages]
    stage1_members = run.stages[0].sample_stages
    # A parent is legitimately absent from the schedule for exactly two reasons:
    # it is *reserved* (stage config exists, generators not written yet) or
    # *retired* (generators exist but the band was folded elsewhere -- band 57
    # into the 24-27 proof-machinery band, per the maintainer's 2026-07-19 ruling). Both
    # are declared in the curriculum config, so this test tracks the declared
    # intent instead of a hardcoded list that silently goes stale.
    excluded_parents = {
        int(parent)
        for key in ("reserved_parent_stages", "retired_parent_stages")
        for parent in config["curriculum"].get(key, {}) or {}
    }
    # 2..MAX_STAGE. The bound was a literal 84 and the comment promised it would
    # move when a band 85 arrived; band 85 (typed-IR bridge,
    # runs/stage85_ir_bridge_bundled.yaml, 2026-08-10) is that band, so it now
    # tracks MAX_STAGE and cannot go stale again. The equality below is still
    # exact, which is the part that matters: a new band nobody scheduled fails
    # here rather than training silently.
    # Sibling stages are registered under old bands, but this (old) schedule
    # does not own them: the SmolLM2 phased configs train them after it
    # (tests/curriculum/test_schedule_compose.py checks the production-wide
    # ownership, tests/curriculum/test_phase_compose.py the phased schedules).
    expected = {
        str(stage)
        for stage in enumerate_runtime_stage_ids(range(2, MAX_STAGE + 1))
        if int(str(stage).split(".", 1)[0]) not in excluded_parents
        and str(stage) not in SIBLING_STAGE_IDS
    }

    assert run.mode == "sequential"
    assert run.description == _resolved()["run"]["description"]
    assert run.exclude_from_lookback == ["bundle.stage1_joint_prior_v1"]
    assert run.default_completion.consecutive_perfect_evals == 3
    aime_completion_targets = {
        run.get_stage_completion(stage.stage_id).consecutive_perfect_evals
        for stage in run.stages
        if run.get_stage_completion(stage.stage_id).mode == "aime_accuracy"
    }
    assert aime_completion_targets == {3}
    assert {
        run.get_stage_completion(stage.stage_id).timeout_steps
        for stage in run.stages
        if run.get_stage_completion(stage.stage_id).mode == "aime_accuracy"
    } == {None}
    assert run.default_checkpoint.interval_steps == 10_000
    assert run.stages[0].completion.mode == "token_budget"
    assert run.stages[0].completion.target_nonpad_tokens == 150_000_000
    assert len(post_stage1) == len(set(post_stage1)) == len(expected)
    assert set(post_stage1) == expected
    assert set(stage1_members) == expected
    # Tail of the schedule: the typed-IR bridge closes the run (was "70.6"
    # before the 71-84 fragment landed 2026-07-31, then "84.10" before the
    # band-85 fragment landed 2026-08-10). 85.5 is the compute-replay lane and
    # is deliberately last -- band 85 consumes the symbolic machinery every
    # earlier band builds, so it cannot precede them.
    assert post_stage1[-1] == "85.5"


def test_run_can_start_directly_at_stage_2_1_without_a_checkpoint():
    config = _resolved()
    config["run"]["resume_from_stage"] = "2.1"
    run = build_run_config(config, config_root=ROOT / "configs")
    assert run.resume_from_stage == "2.1"


def test_stage1_data_preflight_names_every_missing_source(tmp_path):
    config = _resolved()
    with pytest.raises(FileNotFoundError) as exc_info:
        validate_stage1_data(config, project_root=tmp_path)

    message = str(exc_info.value)
    for child in config["data"]["children"]:
        assert child["name"] in message


@pytest.mark.parametrize(
    ("path", "value", "match"),
    [
        (("trainer", "gradient_dtype"), "bf16", "gradient_dtype"),
        (("trainer", "lr_schedule"), "linear", "lr_schedule"),
        (("data", "vocab_size"), 12, "data.vocab_size"),
        (
            ("curriculum", "stage1", "checkpoint_every_tokens"),
            40_000_000,
            "divisible by checkpoint_every_tokens",
        ),
    ],
)
def test_declarative_runtime_rejects_unimplemented_or_inconsistent_values(
    path, value, match
):
    config = _resolved()
    cursor = config
    for key in path[:-1]:
        cursor = cursor[key]
    cursor[path[-1]] = value
    with pytest.raises(ValueError, match=match):
        validate_resolved_training_config(config)


def test_hydra_launch_selects_morph_kernels_before_model_import():
    code = """
from hydra import compose, initialize_config_dir
from pathlib import Path
from olympiad_data.training.hydra_runtime import resolved_container, flatten_training_config
import train_olympiad

root = Path.cwd()
with initialize_config_dir(version_base='1.3', config_dir=str(root / 'configs')):
    config = compose(
        config_name='train/morph_seed_512_math_v2',
        overrides=['runtime.output_dir=/tmp/olympiad-stage1-kernel-test'],
    )
flat = flatten_training_config(resolved_container(config))
train_olympiad.configure_model_runtime_environment(flat)
registry = train_olympiad.get_model_registry()
kwargs = train_olympiad._morph_seed_struct_kwargs('morph_seed', flat)
assert 'morph_seed' in registry.list_models()
assert kwargs['retention_gate_init'] == -6.0
assert kwargs['retention_gate_bias'] == 2.0
assert kwargs['hc_streams'] == 4
assert kwargs['hc_init_gain'] == 0.1
assert __import__('os').environ['DISABLE_FUSED_KERNELS'] == '0'
flat['_declared_model_fields'].append('ignored_fake_field')
try:
    train_olympiad._morph_seed_struct_kwargs('morph_seed', flat)
except ValueError as exc:
    assert 'ignored_fake_field' in str(exc)
else:
    raise AssertionError('ignored Hydra model field did not fail closed')
"""
    env = os.environ.copy()
    env.pop("DISABLE_FUSED_KERNELS", None)
    env["PYTHONPATH"] = str(ROOT / "src")
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_train_olympiad_is_the_only_stage1_training_executable():
    assert not (ROOT / "src" / "train_stage1_curriculum.py").exists()
    source = (ROOT / "src" / "train_olympiad.py").read_text(encoding="utf-8")
    assert 'if "--hydra" in sys.argv' in source
