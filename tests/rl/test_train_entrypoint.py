from __future__ import annotations

import json
from pathlib import Path

import pytest
from hydra import compose, initialize_config_dir
from omegaconf import OmegaConf

from olympiad_data.rl import train_entrypoint

NEW_MORPH_SMOKE_CONFIGS = (
    "morph_seed_direct_answer_smoke",
    "morph_seed_reflect_retry_smoke",
    "morph_seed_direct_answer_credit_smoke",
    "morph_seed_stage5_example_reflect_retry_smoke",
)


def _valid_config() -> dict:
    return {
        "schema_version": 1,
        "run": {
            "bundle": {
                "schema_version": 1,
                "name": "entrypoint_fixture",
                "run_id": "entrypoint-fixture-001",
                "selection": {"ref": "reflect_retry_stage5"},
                "counts": {"sample": 2, "eval": 1},
                "output_root": "outputs/rl",
            }
        },
        "model": {"adapter": "model_adapter", "checkpoint_ref": None, "dtype": "bf16"},
        "runtime": {
            "kind": "model_adapter",
            "generation": {"max_new_tokens": 64, "temperature": 0.0},
        },
        "optimizer": {"name": "adamw", "lr": 1.0e-6},
        "loss": {"name": "grpo_reflection_credit_v1", "clip_epsilon": 0.2},
        "train": {"max_steps": 1, "report": {"enable": False}},
        "wandb": {
            "enable": False,
            "project": "olympiad-ai-rl",
            "mode": "disabled",
            "tags": ["rl", "smoke"],
        },
    }


def _compose_rl_config(config_name: str):
    config_dir = Path.cwd() / "configs" / "rl"
    with initialize_config_dir(version_base=None, config_dir=str(config_dir)):
        return compose(config_name=config_name)


def test_hydra_composes_smoke_config_and_validation_accepts_it():
    cfg = _compose_rl_config("train_smoke_one_step")

    plain = train_entrypoint.config_to_plain_dict(cfg)
    train_entrypoint.validate_train_config(plain)

    assert plain["run"]["bundle"]["counts"] == {"sample": 2, "eval": 1}
    assert plain["train"]["max_steps"] == 1
    assert plain["wandb"]["enable"] is False
    assert plain["wandb"]["mode"] == "disabled"


@pytest.mark.parametrize("config_name", NEW_MORPH_SMOKE_CONFIGS)
def test_hydra_composes_morph_smoke_configs_and_validation_accepts_them(config_name):
    cfg = _compose_rl_config(config_name)
    plain = train_entrypoint.config_to_plain_dict(cfg)
    train_entrypoint.validate_train_config(plain)

    resolved_yaml = OmegaConf.to_yaml(cfg, resolve=True)
    assert "${" not in resolved_yaml
    assert plain["model"]["registry_name"] == "morph_seed"
    assert plain["model"]["model_kind"] == "torch_state_dict"
    assert plain["model"]["checkpoint_state_key"] == "generator_state_dict"
    assert plain["model"]["strict"] is True
    assert plain["wandb"]["enable"] is True
    assert plain["wandb"]["mode"] == "offline"
    assert plain["train"]["preflight"]["tokenize_prompts"] is True


def test_train_bundle_loader_accepts_inline_registered_selection():
    plain = train_entrypoint.config_to_plain_dict(_compose_rl_config("morph_seed_direct_answer_smoke"))

    bundle = train_entrypoint.load_train_run_bundle(plain["run"])

    assert bundle.config.name == "morph_seed_direct_answer_smoke"
    assert bundle.config.selection_ref == "morph_seed_direct_answer_smoke_selection"
    assert bundle.selection.rollout.id == "direct_answer_reward_v1"
    assert bundle.selection.loss.id == "grpo_reflection_credit_v1"
    assert bundle.sample_count == 2
    assert bundle.eval_count == 1


def test_validation_fails_loudly_when_required_train_key_is_missing():
    cfg = _valid_config()
    cfg["train"] = {}

    with pytest.raises(ValueError, match="train is missing required keys"):
        train_entrypoint.validate_train_config(cfg)


def test_validation_rejects_non_boolean_preflight_toggle():
    cfg = _valid_config()
    cfg["train"]["preflight"] = {"tokenize_prompts": "yes"}

    with pytest.raises(ValueError, match="train.preflight.tokenize_prompts"):
        train_entrypoint.validate_train_config(cfg)


def test_wandb_init_receives_full_resolved_config_when_enabled(monkeypatch):
    cfg = _valid_config()
    cfg["wandb"] = {
        "enable": True,
        "project": "olympiad-ai-rl",
        "mode": "offline",
        "tags": ["rl", "smoke"],
    }
    cfg = train_entrypoint.config_to_plain_dict(OmegaConf.create(cfg))
    calls = []

    def fake_init_wandb(*, project, run_name, config, tags, offline):
        calls.append(
            {
                "project": project,
                "run_name": run_name,
                "config": config,
                "tags": tags,
                "offline": offline,
            }
        )
        return object()

    monkeypatch.setattr(train_entrypoint, "init_wandb", fake_init_wandb)

    run = train_entrypoint.init_wandb_from_config(cfg)

    assert run is not None
    assert len(calls) == 1
    assert calls[0]["project"] == "olympiad-ai-rl"
    assert calls[0]["run_name"] == "entrypoint-fixture-001"
    assert calls[0]["offline"] is True
    assert calls[0]["tags"] == ["rl", "smoke"]
    assert calls[0]["config"] == cfg
    assert calls[0]["config"]["optimizer"]["lr"] == pytest.approx(1.0e-6)
    assert calls[0]["config"]["runtime"]["generation"]["max_new_tokens"] == 64


def test_wandb_init_receives_full_resolved_morph_smoke_config_when_enabled(monkeypatch):
    cfg = train_entrypoint.config_to_plain_dict(_compose_rl_config("morph_seed_reflect_retry_smoke"))
    calls = []

    def fake_init_wandb(*, project, run_name, config, tags, offline):
        calls.append(
            {
                "project": project,
                "run_name": run_name,
                "config": config,
                "tags": tags,
                "offline": offline,
            }
        )
        return object()

    monkeypatch.setattr(train_entrypoint, "init_wandb", fake_init_wandb)

    run = train_entrypoint.init_wandb_from_config(cfg)

    assert run is not None
    assert len(calls) == 1
    assert calls[0]["project"] == "olympiad-ai-rl"
    assert calls[0]["run_name"] == "morph-seed-reflect-retry-smoke-001"
    assert calls[0]["offline"] is True
    assert calls[0]["tags"] == ["rl", "morph-seed", "reflect-retry", "smoke"]
    assert calls[0]["config"] == cfg
    assert calls[0]["config"]["model"]["kwargs"]["d_model"] == 512
    vocab_meta = json.loads(Path("data/vocab_map/v3/meta.json").read_text())
    assert calls[0]["config"]["model"]["kwargs"]["vocab_size"] == vocab_meta["compact_vocab_size"]
    assert calls[0]["config"]["model"]["tokenizer"]["vocab_map"] == "data/vocab_map/v3"


def test_smoke_run_calls_runner_and_trainer_hooks_with_expected_counts(monkeypatch):
    cfg = _valid_config()
    seen = {"runner": [], "trainer": []}
    runtime = object()
    rollout_result = object()

    class FakeTrainer:
        def train_step(self, *, rollout_result, step):
            seen["trainer"].append((rollout_result, step))
            return {"loss": 0.25, "step": step}

    def fake_build_policy_runtime(*, model_config, runtime_config):
        assert model_config["dtype"] == "bf16"
        assert runtime_config["kind"] == "model_adapter"
        return runtime

    def fake_run_rollout_bundle(bundle, *, policy_runtime):
        seen["runner"].append((bundle, policy_runtime))
        return rollout_result

    def fake_build_trainer(config, *, policy_runtime):
        assert config["optimizer"]["name"] == "adamw"
        assert policy_runtime is runtime
        return FakeTrainer()

    monkeypatch.setattr(train_entrypoint, "build_policy_runtime", fake_build_policy_runtime)
    monkeypatch.setattr(train_entrypoint, "run_rollout_bundle", fake_run_rollout_bundle)
    monkeypatch.setattr(train_entrypoint, "build_trainer", fake_build_trainer)

    result = train_entrypoint.run_rl_training(OmegaConf.create(cfg))

    assert len(seen["runner"]) == 1
    bundle, policy_runtime = seen["runner"][0]
    assert policy_runtime is runtime
    assert bundle.sample_count == 2
    assert bundle.eval_count == 1
    assert seen["trainer"] == [(rollout_result, 0)]
    assert result.rollout is rollout_result
    assert result.train_metrics == ({"loss": 0.25, "step": 0},)
    assert result.wandb_run is None
    assert result.report_path is None
    assert result.checkpoint_path is None


def test_entrypoint_writes_report_logs_wandb_and_saves_checkpoint(monkeypatch, tmp_path):
    cfg = _valid_config()
    cfg["train"] = {
        "max_steps": 1,
        "report": {"enable": True, "path": str(tmp_path / "report.md")},
        "checkpoint": {
            "enable": True,
            "output_dir": str(tmp_path / "checkpoints"),
            "resume": False,
        },
    }
    cfg["wandb"] = {
        "enable": True,
        "project": "olympiad-ai-rl",
        "mode": "offline",
        "tags": ["rl", "entrypoint"],
    }
    runtime = object()
    report_path = tmp_path / "report.md"
    checkpoint_calls = []
    report_calls = []
    wandb_logs = []

    class Terminal:
        value = "success"

    class Record:
        terminal_status = Terminal()

    class Sample:
        records = (Record(),)

    class Rollout:
        sample = Sample()
        eval = None

    rollout_result = Rollout()

    class FakeModel:
        def state_dict(self):
            return {"weight": 1}

    class FakeOptimizer:
        def state_dict(self):
            return {"lr": 0.1}

    class FakeTrainer:
        model = FakeModel()
        optimizer = FakeOptimizer()

        def train_step(self, *, rollout_result, step):
            assert isinstance(rollout_result, Rollout)
            return {"loss": 0.25, "grad_norm": 0.5, "step": step}

    class FakeWandbRun:
        def log(self, payload):
            wandb_logs.append(dict(payload))

    def fake_build_policy_runtime(*, model_config, runtime_config):
        del model_config, runtime_config
        return runtime

    def fake_run_rollout_bundle(bundle, *, policy_runtime):
        assert policy_runtime is runtime
        assert bundle.sample_count == 2
        return rollout_result

    def fake_build_trainer(config, *, policy_runtime):
        assert policy_runtime is runtime
        assert config["train"]["checkpoint"]["enable"] is True
        return FakeTrainer()

    def fake_write_run_report(result, *, path=None, train_metrics=(), **kwargs):
        report_calls.append({"result": result, "path": path, "train_metrics": tuple(train_metrics), "kwargs": kwargs})
        assert result is rollout_result
        assert path == report_path
        report_path.write_text("# report\n", encoding="utf-8")
        return report_path

    def fake_save_rl_checkpoint(checkpoint_dir, **kwargs):
        checkpoint_calls.append({"checkpoint_dir": checkpoint_dir, **kwargs})
        return object()

    monkeypatch.setattr(train_entrypoint, "build_policy_runtime", fake_build_policy_runtime)
    monkeypatch.setattr(train_entrypoint, "run_rollout_bundle", fake_run_rollout_bundle)
    monkeypatch.setattr(train_entrypoint, "build_trainer", fake_build_trainer)
    monkeypatch.setattr(train_entrypoint, "init_wandb", lambda **kwargs: FakeWandbRun())
    monkeypatch.setattr("olympiad_data.rl.reports.write_run_report", fake_write_run_report)
    monkeypatch.setattr("olympiad_data.rl.checkpointing.save_rl_checkpoint", fake_save_rl_checkpoint)

    result = train_entrypoint.run_rl_training(OmegaConf.create(cfg))

    assert result.report_path == report_path
    assert result.checkpoint_path == tmp_path / "checkpoints" / "entrypoint-fixture-001" / "step_00000001"
    assert report_calls[0]["train_metrics"] == ({"loss": 0.25, "grad_norm": 0.5, "step": 0},)
    assert checkpoint_calls[0]["checkpoint_dir"] == result.checkpoint_path
    assert checkpoint_calls[0]["run_id"] == "entrypoint-fixture-001"
    assert checkpoint_calls[0]["step"] == 1
    assert checkpoint_calls[0]["model"] is FakeTrainer.model
    assert checkpoint_calls[0]["optimizer"] is FakeTrainer.optimizer
    assert isinstance(checkpoint_calls[0]["config_hash"], str)
    assert len(checkpoint_calls[0]["config_hash"]) == 64
    assert wandb_logs
    assert wandb_logs[0]["rl/sample_rollouts"] == 1
    assert wandb_logs[0]["rl/train_steps"] == 1
    assert wandb_logs[0]["rl/sample_terminal/success"] == 1
    assert wandb_logs[0]["rl/sample_branch/success"] == 1
    assert wandb_logs[0]["rl/final_train/loss"] == 0.25
    assert wandb_logs[0]["rl/report_path"] == str(report_path)
    assert wandb_logs[0]["rl/checkpoint_path"] == str(result.checkpoint_path)


def test_entrypoint_runs_tokenization_preflight_before_rollouts(monkeypatch):
    cfg = _valid_config()
    cfg["train"] = {"max_steps": 0, "preflight": {"tokenize_prompts": True}, "report": {"enable": False}}
    seen = []
    runtime = object()
    rollout_result = object()

    def fake_preflight(bundle, *, policy_runtime):
        seen.append(("preflight", bundle.sample_count, policy_runtime))
        return type("Result", (), {"checked_texts": 3, "checked_tokens": 12})()

    def fake_run_rollout_bundle(bundle, *, policy_runtime):
        seen.append(("rollout", bundle.sample_count, policy_runtime))
        return rollout_result

    monkeypatch.setattr(train_entrypoint, "build_policy_runtime", lambda **kwargs: runtime)
    monkeypatch.setattr("olympiad_data.rl.preflight.preflight_rollout_tokenization", fake_preflight)
    monkeypatch.setattr(train_entrypoint, "run_rollout_bundle", fake_run_rollout_bundle)

    result = train_entrypoint.run_rl_training(OmegaConf.create(cfg))

    assert result.rollout is rollout_result
    assert seen == [("preflight", 2, runtime), ("rollout", 2, runtime)]
