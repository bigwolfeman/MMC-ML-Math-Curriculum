"""Hydra-compatible RL training entrypoint.

This module owns orchestration only: config validation, optional W&B setup,
rollout execution through the public runner API, and a lazily imported trainer
hook for bounded smoke training steps.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from omegaconf import DictConfig, OmegaConf

from olympiad_data.rl.run_config import RLRunBundle, RLRunConfig, build_run_output_dir, load_rl_run_config
from olympiad_data.rl.runner import RolloutBundleResult, run_rollout_bundle
from olympiad_data.rl.security import stable_json_dumps, to_jsonable
from olympiad_data.rl.selection import RLExperimentSelection


@dataclass(frozen=True, slots=True)
class RLTrainEntryResult:
    rollout: RolloutBundleResult
    train_metrics: tuple[Mapping[str, Any], ...]
    wandb_run: Any | None
    report_path: Path | None = None
    checkpoint_path: Path | None = None


def run_rl_training(cfg: DictConfig | Mapping[str, Any]) -> RLTrainEntryResult:
    """Run the configured RL rollout/training smoke path."""

    full_config = config_to_plain_dict(cfg)
    validate_train_config(full_config)
    wandb_run = init_wandb_from_config(full_config)

    policy_runtime = build_policy_runtime(
        model_config=full_config["model"],
        runtime_config=full_config["runtime"],
    )
    bundle = load_train_run_bundle(full_config["run"])
    preflight_metrics = _maybe_run_preflight(full_config, bundle=bundle, policy_runtime=policy_runtime)
    rollout = run_rollout_bundle(bundle, policy_runtime=policy_runtime)

    max_steps = full_config["train"]["max_steps"]
    trainer = None
    metrics: tuple[Mapping[str, Any], ...] = ()
    checkpoint_path: Path | None = None
    if max_steps > 0:
        trainer = build_trainer(full_config, policy_runtime=policy_runtime)
        _maybe_resume_training(full_config, trainer=trainer)
        metrics = run_training_steps(trainer, rollout, max_steps=max_steps)
        checkpoint_path = _maybe_save_checkpoint(full_config, trainer=trainer, final_step=max_steps)

    report_path = _maybe_write_report(full_config, rollout=rollout, train_metrics=metrics)
    _log_wandb_run_summary(
        wandb_run,
        rollout=rollout,
        train_metrics=metrics,
        preflight_metrics=preflight_metrics,
        report_path=report_path,
        checkpoint_path=checkpoint_path,
    )
    return RLTrainEntryResult(
        rollout=rollout,
        train_metrics=metrics,
        wandb_run=wandb_run,
        report_path=report_path,
        checkpoint_path=checkpoint_path,
    )


def config_to_plain_dict(cfg: DictConfig | Mapping[str, Any]) -> dict[str, Any]:
    container = OmegaConf.to_container(OmegaConf.create(cfg), resolve=True)
    if not isinstance(container, dict):
        raise ValueError("RL train config must resolve to a mapping")
    return container


def validate_train_config(config: Mapping[str, Any]) -> None:
    _require_mapping(config, "rl train config")
    _require_keys(
        config,
        {"schema_version", "run", "model", "runtime", "optimizer", "loss", "train", "wandb"},
        "rl train config",
    )
    if config["schema_version"] != 1:
        raise ValueError("rl train config schema_version must be 1")

    _validate_run_config(config["run"])
    _require_mapping(config["model"], "model")
    _validate_runtime_config(config["runtime"])
    _require_mapping(config["optimizer"], "optimizer")
    _require_mapping(config["loss"], "loss")
    _validate_train_section(config["train"])
    _validate_wandb_section(config["wandb"])


def init_wandb_from_config(config: Mapping[str, Any]) -> Any | None:
    wandb_config = config["wandb"]
    if not wandb_config["enable"]:
        return None
    if wandb_config["mode"] == "disabled":
        raise ValueError("wandb.mode='disabled' conflicts with wandb.enable=true")

    return init_wandb(
        project=wandb_config["project"],
        run_name=_run_name(config),
        config=dict(config),
        tags=list(wandb_config["tags"]),
        offline=wandb_config["mode"] == "offline",
    )


def init_wandb(
    *,
    project: str,
    run_name: str | None,
    config: dict[str, Any],
    tags: list[str],
    offline: bool,
) -> Any:
    from olympiad_data.training.wandb_logger import init_wandb as _init_wandb

    return _init_wandb(
        project=project,
        run_name=run_name,
        config=config,
        tags=tags,
        offline=offline,
    )


def load_train_run_bundle(run_config: Mapping[str, Any]) -> RLRunBundle:
    if "bundle" in run_config:
        bundle_config = run_config["bundle"]
        if not isinstance(bundle_config, Mapping):
            raise ValueError("run.bundle must be a mapping")
        selection_config = bundle_config.get("selection")
        if isinstance(selection_config, Mapping) and "ref" not in selection_config:
            selection = RLExperimentSelection.from_dict(selection_config)
            normalized_bundle = dict(bundle_config)
            normalized_bundle["selection"] = {"ref": selection.name}
            config = RLRunConfig.from_dict(normalized_bundle)
            return RLRunBundle(
                config=config,
                selection=selection,
                output_dir=build_run_output_dir(config),
            )
        return load_rl_run_config(bundle_config)
    return load_rl_run_config(run_config["bundle_ref"])


def build_policy_runtime(
    *,
    model_config: Mapping[str, Any],
    runtime_config: Mapping[str, Any],
) -> Any:
    kind = runtime_config["kind"]
    if kind == "scripted":
        outputs = runtime_config.get("outputs")
        _require_mapping(outputs, "runtime.outputs")
        from olympiad_data.rl.rollout import ScriptedPolicyRuntime

        return ScriptedPolicyRuntime(outputs)
    if kind in {"model_adapter", "torch_model_adapter"}:
        try:
            from olympiad_data.rl.model_adapter import build_policy_runtime as adapter_build_policy_runtime
        except ImportError as exc:
            raise RuntimeError(
                "runtime.kind='model_adapter' requires "
                "olympiad_data.rl.model_adapter.build_policy_runtime"
            ) from exc
        return adapter_build_policy_runtime(model_config=model_config, runtime_config=runtime_config)
    raise ValueError(f"unsupported runtime.kind: {kind!r}")


def build_trainer(config: Mapping[str, Any], *, policy_runtime: Any) -> Any:
    try:
        from olympiad_data.rl.trainer import build_rl_trainer
    except ImportError as exc:
        raise RuntimeError(
            "train.max_steps > 0 requires olympiad_data.rl.trainer.build_rl_trainer"
        ) from exc
    return build_rl_trainer(config=config, policy_runtime=policy_runtime)


def run_training_steps(
    trainer: Any,
    rollout_result: RolloutBundleResult,
    *,
    max_steps: int,
) -> tuple[Mapping[str, Any], ...]:
    train_step = getattr(trainer, "train_step", None)
    if not callable(train_step):
        raise TypeError("RL trainer must provide train_step(rollout_result=..., step=...)")

    metrics: list[Mapping[str, Any]] = []
    for step in range(max_steps):
        step_metrics = train_step(rollout_result=rollout_result, step=step)
        if step_metrics is None:
            metrics.append({})
        elif isinstance(step_metrics, Mapping):
            metrics.append(dict(step_metrics))
        else:
            raise TypeError("RL trainer train_step must return a mapping or None")
    return tuple(metrics)


def _maybe_write_report(
    config: Mapping[str, Any],
    *,
    rollout: RolloutBundleResult,
    train_metrics: Sequence[Mapping[str, Any]],
) -> Path | None:
    report_config = config["train"].get("report", {"enable": True})
    if report_config is None:
        report_config = {"enable": True}
    _require_mapping(report_config, "train.report")
    if not bool(report_config.get("enable", True)):
        return None
    report_path = report_config.get("path")
    from olympiad_data.rl.reports import write_run_report

    return write_run_report(
        rollout,
        path=Path(report_path) if report_path is not None else None,
        train_metrics=train_metrics,
    )


def _maybe_run_preflight(
    config: Mapping[str, Any],
    *,
    bundle: RLRunBundle,
    policy_runtime: Any,
) -> Mapping[str, int]:
    preflight_config = config["train"].get("preflight", {})
    if preflight_config is None:
        preflight_config = {}
    _require_mapping(preflight_config, "train.preflight")
    metrics: dict[str, int] = {}
    if bool(preflight_config.get("tokenize_prompts", False)):
        from olympiad_data.rl.preflight import preflight_rollout_tokenization

        result = preflight_rollout_tokenization(bundle, policy_runtime=policy_runtime)
        metrics["tokenized_texts"] = result.checked_texts
        metrics["tokenized_tokens"] = result.checked_tokens
    return metrics


def _maybe_save_checkpoint(
    config: Mapping[str, Any],
    *,
    trainer: Any,
    final_step: int,
) -> Path | None:
    checkpoint_config = config["train"].get("checkpoint")
    if not checkpoint_config:
        return None
    _require_mapping(checkpoint_config, "train.checkpoint")
    if not bool(checkpoint_config.get("enable", False)):
        return None
    model = getattr(trainer, "model", None)
    optimizer = getattr(trainer, "optimizer", None)
    if model is None or optimizer is None:
        raise TypeError("checkpointing requires trainer.model and trainer.optimizer")

    output_dir = Path(_require_nonempty_str(checkpoint_config.get("output_dir"), "train.checkpoint.output_dir"))
    run_id = _checkpoint_run_id(config)
    checkpoint_dir = output_dir / run_id / f"step_{final_step:08d}"
    from olympiad_data.rl.checkpointing import save_rl_checkpoint

    save_rl_checkpoint(
        checkpoint_dir,
        run_id=run_id,
        step=final_step,
        model=model,
        optimizer=optimizer,
        config_hash=_config_hash(config),
    )
    return checkpoint_dir


def _maybe_resume_training(config: Mapping[str, Any], *, trainer: Any) -> None:
    checkpoint_config = config["train"].get("checkpoint")
    if not checkpoint_config:
        return
    _require_mapping(checkpoint_config, "train.checkpoint")
    if not bool(checkpoint_config.get("resume", False)):
        return
    resume_from = checkpoint_config.get("resume_from")
    if resume_from is None:
        raise ValueError("train.checkpoint.resume=true requires train.checkpoint.resume_from")
    model = getattr(trainer, "model", None)
    optimizer = getattr(trainer, "optimizer", None)
    if model is None or optimizer is None:
        raise TypeError("checkpoint resume requires trainer.model and trainer.optimizer")
    from olympiad_data.rl.checkpointing import load_rl_checkpoint

    load_rl_checkpoint(
        resume_from,
        model=model,
        optimizer=optimizer,
        expected_config_hash=_config_hash(config),
        allow_config_drift=bool(checkpoint_config.get("allow_config_drift", False)),
    )


def _log_wandb_run_summary(
    wandb_run: Any | None,
    *,
    rollout: RolloutBundleResult,
    train_metrics: Sequence[Mapping[str, Any]],
    preflight_metrics: Mapping[str, int] | None = None,
    report_path: Path | None,
    checkpoint_path: Path | None,
) -> None:
    if wandb_run is None:
        return
    log_fn = getattr(wandb_run, "log", None)
    if not callable(log_fn):
        return
    terminal_counts: dict[str, int] = {}
    for record in rollout.sample.records:
        terminal_counts[record.terminal_status.value] = terminal_counts.get(record.terminal_status.value, 0) + 1
    payload: dict[str, Any] = {
        "rl/sample_rollouts": len(rollout.sample.records),
        "rl/train_steps": len(train_metrics),
    }
    if rollout.eval is not None:
        payload["rl/eval_rollouts"] = len(rollout.eval.records)
    for status, count in terminal_counts.items():
        payload[f"rl/sample_terminal/{status}"] = count
    from olympiad_data.rl.reports import summarize_branch_metrics

    for branch, count in summarize_branch_metrics(rollout.sample.records).items():
        payload[f"rl/sample_branch/{branch}"] = count
    for key, value in (preflight_metrics or {}).items():
        payload[f"rl/preflight/{key}"] = value
    if train_metrics:
        final_metrics = train_metrics[-1]
        for key, value in final_metrics.items():
            if isinstance(value, (int, float, str, bool)) or value is None:
                payload[f"rl/final_train/{key}"] = value
    if report_path is not None:
        payload["rl/report_path"] = str(report_path)
    if checkpoint_path is not None:
        payload["rl/checkpoint_path"] = str(checkpoint_path)
    log_fn(payload)


def _checkpoint_run_id(config: Mapping[str, Any]) -> str:
    name = _run_name(config)
    if name is not None:
        return name
    return "rl-run"


def _config_hash(config: Mapping[str, Any]) -> str:
    payload = stable_json_dumps(to_jsonable(config))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _validate_run_config(value: object) -> None:
    _require_mapping(value, "run")
    has_bundle = "bundle" in value
    has_bundle_ref = "bundle_ref" in value
    if has_bundle == has_bundle_ref:
        raise ValueError("run must define exactly one of bundle or bundle_ref")
    if has_bundle_ref:
        _require_nonempty_str(value["bundle_ref"], "run.bundle_ref")
    if has_bundle:
        _require_mapping(value["bundle"], "run.bundle")


def _validate_runtime_config(value: object) -> None:
    _require_mapping(value, "runtime")
    _require_keys(value, {"kind"}, "runtime")
    _require_nonempty_str(value["kind"], "runtime.kind")
    if value["kind"] == "scripted":
        _require_keys(value, {"outputs"}, "runtime")
        _require_mapping(value["outputs"], "runtime.outputs")


def _validate_train_section(value: object) -> None:
    _require_mapping(value, "train")
    _require_keys(value, {"max_steps"}, "train")
    max_steps = value["max_steps"]
    if not isinstance(max_steps, int) or isinstance(max_steps, bool):
        raise ValueError("train.max_steps must be an integer")
    if max_steps < 0:
        raise ValueError("train.max_steps must be >= 0")
    checkpoint = value.get("checkpoint")
    if checkpoint is not None:
        _require_mapping(checkpoint, "train.checkpoint")
        if "enable" in checkpoint and not isinstance(checkpoint["enable"], bool):
            raise ValueError("train.checkpoint.enable must be a boolean")
        if "resume" in checkpoint and not isinstance(checkpoint["resume"], bool):
            raise ValueError("train.checkpoint.resume must be a boolean")
        if checkpoint.get("enable", False):
            _require_nonempty_str(checkpoint.get("output_dir"), "train.checkpoint.output_dir")
        if checkpoint.get("resume", False):
            _require_nonempty_str(checkpoint.get("resume_from"), "train.checkpoint.resume_from")
    report = value.get("report")
    if report is not None:
        _require_mapping(report, "train.report")
        if "enable" in report and not isinstance(report["enable"], bool):
            raise ValueError("train.report.enable must be a boolean")
    preflight = value.get("preflight")
    if preflight is not None:
        _require_mapping(preflight, "train.preflight")
        if "tokenize_prompts" in preflight and not isinstance(preflight["tokenize_prompts"], bool):
            raise ValueError("train.preflight.tokenize_prompts must be a boolean")


def _validate_wandb_section(value: object) -> None:
    _require_mapping(value, "wandb")
    _require_keys(value, {"enable", "project", "mode", "tags"}, "wandb")
    if not isinstance(value["enable"], bool):
        raise ValueError("wandb.enable must be a boolean")
    _require_nonempty_str(value["project"], "wandb.project")
    mode = _require_nonempty_str(value["mode"], "wandb.mode")
    if mode not in {"online", "offline", "disabled"}:
        raise ValueError("wandb.mode must be one of: online, offline, disabled")
    if not isinstance(value["tags"], Sequence) or isinstance(value["tags"], (str, bytes)):
        raise ValueError("wandb.tags must be a list of strings")
    for index, tag in enumerate(value["tags"]):
        _require_nonempty_str(tag, f"wandb.tags[{index}]")


def _run_name(config: Mapping[str, Any]) -> str | None:
    run_config = config["run"]
    if "bundle" not in run_config:
        return None
    bundle = run_config["bundle"]
    if not isinstance(bundle, Mapping):
        return None
    run_id = bundle.get("run_id")
    if isinstance(run_id, str) and run_id.strip():
        return run_id.strip()
    name = bundle.get("name")
    return name.strip() if isinstance(name, str) and name.strip() else None


def _require_keys(value: Mapping[str, Any], required: set[str], section: str) -> None:
    missing = sorted(required.difference(str(key) for key in value))
    if missing:
        raise ValueError(f"{section} is missing required keys: {missing}")


def _require_mapping(value: object, section: str) -> None:
    if not isinstance(value, Mapping):
        raise ValueError(f"{section} must be a mapping")


def _require_nonempty_str(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value.strip()


def main(cfg: DictConfig) -> RLTrainEntryResult:
    return run_rl_training(cfg)


try:
    import hydra
except ImportError:
    hydra = None


if hydra is not None:
    main = hydra.main(
        version_base=None,
        config_path="../../../configs/rl",
        config_name="train_smoke_one_step",
    )(main)


if __name__ == "__main__":
    if hydra is None:
        raise RuntimeError("hydra-core is required to run the RL training entrypoint")
    main()
