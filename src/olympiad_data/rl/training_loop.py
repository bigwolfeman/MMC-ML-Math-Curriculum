"""Multi-step RL loop coordination over rollout, trainer, curriculum, and checkpoints."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal, Protocol

import torch

from olympiad_data.rl.checkpointing import (
    RLCheckpointLoadResult,
    RLCheckpointManifest,
    load_rl_checkpoint,
    save_rl_checkpoint,
)
from olympiad_data.rl.curriculum import CurriculumController, CurriculumMetric, CurriculumUpdate
from olympiad_data.rl.schema import RolloutRecord
from olympiad_data.rl.telemetry import AdaptationDecision


RolloutRegenerationCadence = Literal["outer_epoch", "train_step", "fixed_replay"]
CurriculumObservationMode = Literal["eval", "train_and_eval"]
LoopEventType = Literal[
    "checkpoint_loaded",
    "rollout_regenerated",
    "train_step",
    "eval_rollout",
    "curriculum_update",
    "checkpoint_saved",
]


class RolloutProducer(Protocol):
    def __call__(
        self,
        *,
        split: str,
        outer_epoch: int,
        global_step: int,
        rollout_generation: int,
    ) -> Any:
        raise NotImplementedError


class TrainingStepRunner(Protocol):
    def train_step(self, *, rollout_result: Any, step: int) -> Mapping[str, object]:
        raise NotImplementedError


@dataclass(frozen=True, slots=True)
class RLTrainingLoopConfig:
    run_id: str
    config_hash: str
    outer_epochs: int
    train_steps_per_epoch: int
    rollout_regeneration: RolloutRegenerationCadence = "outer_epoch"
    eval_every_epochs: int | None = 1
    checkpoint_every_epochs: int | None = 1
    checkpoint_root: Path | None = None
    curriculum_observation: CurriculumObservationMode = "eval"
    timestamp_ms: int = 0
    verify_eval_no_weight_update: bool = False

    def __post_init__(self) -> None:
        if not self.run_id:
            raise ValueError("run_id must be non-empty")
        if not self.config_hash:
            raise ValueError("config_hash must be non-empty")
        if self.outer_epochs < 0:
            raise ValueError("outer_epochs must be non-negative")
        if self.train_steps_per_epoch < 1:
            raise ValueError("train_steps_per_epoch must be >= 1")
        if self.eval_every_epochs is not None and self.eval_every_epochs < 1:
            raise ValueError("eval_every_epochs must be None or >= 1")
        if self.checkpoint_every_epochs is not None and self.checkpoint_every_epochs < 1:
            raise ValueError("checkpoint_every_epochs must be None or >= 1")
        if self.rollout_regeneration not in {"outer_epoch", "train_step", "fixed_replay"}:
            raise ValueError(f"unsupported rollout_regeneration: {self.rollout_regeneration!r}")
        if self.curriculum_observation not in {"eval", "train_and_eval"}:
            raise ValueError(f"unsupported curriculum_observation: {self.curriculum_observation!r}")


@dataclass(frozen=True, slots=True)
class RLLoopState:
    next_outer_epoch: int
    global_step: int
    rollout_generation: int
    last_checkpoint: Path | None = None

    def to_checkpoint_cursor(self) -> dict[str, object]:
        return {
            "next_outer_epoch": self.next_outer_epoch,
            "global_step": self.global_step,
            "rollout_generation": self.rollout_generation,
        }


@dataclass(frozen=True, slots=True)
class RLLoopEvent:
    event_type: LoopEventType
    outer_epoch: int | None
    global_step: int
    rollout_generation: int
    payload: Mapping[str, object] = field(default_factory=dict)

    def to_report_dict(self) -> dict[str, object]:
        return {
            "event_type": self.event_type,
            "outer_epoch": self.outer_epoch,
            "global_step": self.global_step,
            "rollout_generation": self.rollout_generation,
            "payload": dict(self.payload),
        }


@dataclass(frozen=True, slots=True)
class RLTrainingLoopResult:
    state: RLLoopState
    events: tuple[RLLoopEvent, ...]
    train_metrics: tuple[Mapping[str, object], ...]
    eval_metrics: tuple[Mapping[str, object], ...]
    curriculum_metrics: tuple[Mapping[str, object], ...]
    curriculum_decisions: tuple[Mapping[str, object], ...]
    checkpoints: tuple[RLCheckpointManifest, ...]
    resume: RLCheckpointLoadResult | None = None

    def events_for_report(self) -> tuple[dict[str, object], ...]:
        return tuple(event.to_report_dict() for event in self.events)


def run_rl_training_loop(
    config: RLTrainingLoopConfig,
    *,
    rollout_producer: RolloutProducer,
    trainer: TrainingStepRunner,
    model: torch.nn.Module,
    optimizer: torch.optim.Optimizer,
    curriculum_controller: CurriculumController | None = None,
    scheduler: Any | None = None,
    resume_from: str | Path | None = None,
    allow_config_drift: bool = False,
    curriculum_state_getter: Callable[[], Any | None] | None = None,
    curriculum_state_loader: Callable[[Any], None] | None = None,
) -> RLTrainingLoopResult:
    """Run a deterministic outer/inner RL loop with checkpoint and curriculum hooks."""

    events: list[RLLoopEvent] = []
    train_metrics: list[Mapping[str, object]] = []
    eval_metrics: list[Mapping[str, object]] = []
    curriculum_metrics: list[Mapping[str, object]] = []
    curriculum_decisions: list[Mapping[str, object]] = []
    checkpoints: list[RLCheckpointManifest] = []

    state = RLLoopState(next_outer_epoch=0, global_step=0, rollout_generation=0)
    resume_result: RLCheckpointLoadResult | None = None
    if resume_from is not None:
        resume_result = load_rl_checkpoint(
            resume_from,
            model=model,
            optimizer=optimizer,
            expected_config_hash=config.config_hash,
            scheduler=scheduler,
            allow_config_drift=allow_config_drift,
        )
        state = _state_from_resume(resume_result, checkpoint_path=resume_from, fallback_generation=0)
        if resume_result.curriculum_state is not None and curriculum_state_loader is not None:
            curriculum_state_loader(resume_result.curriculum_state)
        events.append(
            RLLoopEvent(
                event_type="checkpoint_loaded",
                outer_epoch=None,
                global_step=state.global_step,
                rollout_generation=state.rollout_generation,
                payload={
                    "checkpoint": str(_manifest_dir(resume_from)),
                    "manifest_step": resume_result.manifest.step,
                    "run_id": resume_result.manifest.run_id,
                },
            )
        )

    cached_train_rollouts: Any | None = None
    if state.next_outer_epoch >= config.outer_epochs:
        return RLTrainingLoopResult(
            state=state,
            events=tuple(events),
            train_metrics=(),
            eval_metrics=(),
            curriculum_metrics=(),
            curriculum_decisions=(),
            checkpoints=(),
            resume=resume_result,
        )

    for outer_epoch in range(state.next_outer_epoch, config.outer_epochs):
        if config.rollout_regeneration in {"outer_epoch", "fixed_replay"} and (
            cached_train_rollouts is None or config.rollout_regeneration == "outer_epoch"
        ):
            state, cached_train_rollouts = _regenerate_rollouts(
                config,
                rollout_producer,
                state,
                events,
                split="train",
                outer_epoch=outer_epoch,
                reason=config.rollout_regeneration,
            )

        for inner_step in range(config.train_steps_per_epoch):
            train_rollouts = cached_train_rollouts
            if config.rollout_regeneration == "train_step":
                state, train_rollouts = _regenerate_rollouts(
                    config,
                    rollout_producer,
                    state,
                    events,
                    split="train",
                    outer_epoch=outer_epoch,
                    reason="train_step",
                )
            if train_rollouts is None:
                raise RuntimeError("train rollouts were not generated before train_step")

            next_step = state.global_step + 1
            raw_metrics = trainer.train_step(rollout_result=train_rollouts, step=next_step)
            step_metrics = _train_metrics(
                raw_metrics,
                outer_epoch=outer_epoch,
                inner_step=inner_step,
                global_step=next_step,
                rollout_generation=state.rollout_generation,
            )
            train_metrics.append(step_metrics)
            state = RLLoopState(
                next_outer_epoch=outer_epoch,
                global_step=next_step,
                rollout_generation=state.rollout_generation,
                last_checkpoint=state.last_checkpoint,
            )
            events.append(
                RLLoopEvent(
                    event_type="train_step",
                    outer_epoch=outer_epoch,
                    global_step=state.global_step,
                    rollout_generation=state.rollout_generation,
                    payload=step_metrics,
                )
            )
            if config.curriculum_observation == "train_and_eval":
                update = _observe_curriculum(
                    curriculum_controller,
                    train_rollouts,
                    config=config,
                    split="train",
                    timestamp_offset=len(events),
                )
                _record_curriculum_update(
                    update,
                    events,
                    curriculum_metrics,
                    curriculum_decisions,
                    outer_epoch=outer_epoch,
                    global_step=state.global_step,
                    rollout_generation=state.rollout_generation,
                    split="train",
                    record_count=len(_rollout_records(train_rollouts)),
                )

        if _should_run_epoch_gate(config.eval_every_epochs, outer_epoch):
            eval_state_before = _model_state_snapshot(model) if config.verify_eval_no_weight_update else None
            state, eval_rollouts = _regenerate_rollouts(
                config,
                rollout_producer,
                state,
                events,
                split="eval",
                outer_epoch=outer_epoch,
                reason="eval",
            )
            if eval_state_before is not None:
                _assert_model_state_unchanged(model, eval_state_before)
            records = _rollout_records(eval_rollouts)
            eval_row = {
                "phase": "eval",
                "outer_epoch": outer_epoch,
                "global_step": state.global_step,
                "rollout_generation": state.rollout_generation,
                "num_rollouts": len(records),
            }
            eval_metrics.append(eval_row)
            events.append(
                RLLoopEvent(
                    event_type="eval_rollout",
                    outer_epoch=outer_epoch,
                    global_step=state.global_step,
                    rollout_generation=state.rollout_generation,
                    payload=eval_row,
                )
            )
            update = _observe_curriculum(
                curriculum_controller,
                eval_rollouts,
                config=config,
                split="eval",
                timestamp_offset=len(events),
            )
            _record_curriculum_update(
                update,
                events,
                curriculum_metrics,
                curriculum_decisions,
                outer_epoch=outer_epoch,
                global_step=state.global_step,
                rollout_generation=state.rollout_generation,
                split="eval",
                record_count=len(records),
            )

        state = RLLoopState(
            next_outer_epoch=outer_epoch + 1,
            global_step=state.global_step,
            rollout_generation=state.rollout_generation,
            last_checkpoint=state.last_checkpoint,
        )
        if config.checkpoint_root is not None and _should_run_epoch_gate(config.checkpoint_every_epochs, outer_epoch):
            checkpoint_dir = Path(config.checkpoint_root) / f"step_{state.global_step:08d}"
            manifest = save_rl_checkpoint(
                checkpoint_dir,
                run_id=config.run_id,
                step=state.global_step,
                model=model,
                optimizer=optimizer,
                config_hash=config.config_hash,
                scheduler=scheduler,
                curriculum_state=curriculum_state_getter() if curriculum_state_getter is not None else None,
                rollout_cursor=state.to_checkpoint_cursor(),
                parent_checkpoint=state.last_checkpoint,
            )
            checkpoints.append(manifest)
            state = RLLoopState(
                next_outer_epoch=state.next_outer_epoch,
                global_step=state.global_step,
                rollout_generation=state.rollout_generation,
                last_checkpoint=checkpoint_dir,
            )
            events.append(
                RLLoopEvent(
                    event_type="checkpoint_saved",
                    outer_epoch=outer_epoch,
                    global_step=state.global_step,
                    rollout_generation=state.rollout_generation,
                    payload={
                        "checkpoint": str(checkpoint_dir),
                        "step": manifest.step,
                        "next_outer_epoch": state.next_outer_epoch,
                    },
                )
            )

    return RLTrainingLoopResult(
        state=state,
        events=tuple(events),
        train_metrics=tuple(train_metrics),
        eval_metrics=tuple(eval_metrics),
        curriculum_metrics=tuple(curriculum_metrics),
        curriculum_decisions=tuple(curriculum_decisions),
        checkpoints=tuple(checkpoints),
        resume=resume_result,
    )


def _regenerate_rollouts(
    config: RLTrainingLoopConfig,
    rollout_producer: RolloutProducer,
    state: RLLoopState,
    events: list[RLLoopEvent],
    *,
    split: str,
    outer_epoch: int,
    reason: str,
) -> tuple[RLLoopState, Any]:
    generation = state.rollout_generation + 1
    rollouts = rollout_producer(
        split=split,
        outer_epoch=outer_epoch,
        global_step=state.global_step,
        rollout_generation=generation,
    )
    next_state = RLLoopState(
        next_outer_epoch=state.next_outer_epoch,
        global_step=state.global_step,
        rollout_generation=generation,
        last_checkpoint=state.last_checkpoint,
    )
    events.append(
        RLLoopEvent(
            event_type="rollout_regenerated",
            outer_epoch=outer_epoch,
            global_step=state.global_step,
            rollout_generation=generation,
            payload={
                "split": split,
                "reason": reason,
                "run_id": config.run_id,
            },
        )
    )
    return next_state, rollouts


def _train_metrics(
    raw_metrics: Mapping[str, object],
    *,
    outer_epoch: int,
    inner_step: int,
    global_step: int,
    rollout_generation: int,
) -> dict[str, object]:
    metrics = dict(raw_metrics)
    metrics.update(
        {
            "phase": "train",
            "outer_epoch": outer_epoch,
            "inner_step": inner_step,
            "global_step": global_step,
            "rollout_generation": rollout_generation,
        }
    )
    return metrics


def _observe_curriculum(
    curriculum_controller: CurriculumController | None,
    rollout_result: Any,
    *,
    config: RLTrainingLoopConfig,
    split: str,
    timestamp_offset: int,
) -> CurriculumUpdate:
    if curriculum_controller is None:
        return CurriculumUpdate(metrics=(), decisions=())
    metrics: list[CurriculumMetric] = []
    decisions: list[AdaptationDecision] = []
    for index, record in enumerate(_rollout_records(rollout_result)):
        update = curriculum_controller.observe_rollout(
            record,
            run_id=f"{config.run_id}:{split}",
            timestamp_ms=config.timestamp_ms + timestamp_offset + index,
        )
        metrics.extend(update.metrics)
        decisions.extend(update.decisions)
    return CurriculumUpdate(metrics=tuple(metrics), decisions=tuple(decisions))


def _record_curriculum_update(
    update: CurriculumUpdate,
    events: list[RLLoopEvent],
    curriculum_metrics: list[Mapping[str, object]],
    curriculum_decisions: list[Mapping[str, object]],
    *,
    outer_epoch: int,
    global_step: int,
    rollout_generation: int,
    split: str,
    record_count: int,
) -> None:
    metric_rows = tuple(_curriculum_metric_row(metric, split=split) for metric in update.metrics)
    decision_rows = tuple(_curriculum_decision_row(decision, split=split) for decision in update.decisions)
    curriculum_metrics.extend(metric_rows)
    curriculum_decisions.extend(decision_rows)
    events.append(
        RLLoopEvent(
            event_type="curriculum_update",
            outer_epoch=outer_epoch,
            global_step=global_step,
            rollout_generation=rollout_generation,
            payload={
                "split": split,
                "record_count": record_count,
                "metric_count": len(metric_rows),
                "decision_count": len(decision_rows),
                "metrics": metric_rows,
                "decisions": decision_rows,
            },
        )
    )


def _curriculum_metric_row(metric: CurriculumMetric, *, split: str) -> dict[str, object]:
    return {
        "split": split,
        "name": metric.name,
        "labels": dict(metric.labels),
        "value": metric.value,
        "count": metric.count,
        "ready": metric.ready,
    }


def _curriculum_decision_row(decision: AdaptationDecision, *, split: str) -> dict[str, object]:
    return {
        "split": split,
        "kind": decision.kind.value,
        "reason": decision.reason,
        "labels": dict(decision.labels),
        "metric_value": decision.metric_value,
    }


def _rollout_records(rollout_result: Any) -> tuple[RolloutRecord, ...]:
    if isinstance(rollout_result, Sequence) and not isinstance(rollout_result, (str, bytes, bytearray)):
        if all(isinstance(item, RolloutRecord) for item in rollout_result):
            return tuple(rollout_result)
    records = getattr(rollout_result, "records", None)
    if records is None:
        sample = getattr(rollout_result, "sample", None)
        records = getattr(sample, "records", None)
    if records is None:
        eval_result = getattr(rollout_result, "eval", None)
        records = getattr(eval_result, "records", None)
    if records is None:
        raise TypeError("rollout_result must expose records, sample.records, eval.records, or be a RolloutRecord sequence")
    if not isinstance(records, Sequence) or isinstance(records, (str, bytes, bytearray)):
        raise TypeError("rollout records must be a sequence")
    if not all(isinstance(item, RolloutRecord) for item in records):
        raise TypeError("rollout records must contain RolloutRecord instances")
    return tuple(records)


def _state_from_resume(
    result: RLCheckpointLoadResult,
    *,
    checkpoint_path: str | Path,
    fallback_generation: int,
) -> RLLoopState:
    cursor = result.rollout_cursor
    if isinstance(cursor, Mapping):
        next_outer_epoch = int(cursor.get("next_outer_epoch", 0))
        global_step = int(cursor.get("global_step", result.manifest.step))
        rollout_generation = int(cursor.get("rollout_generation", fallback_generation))
    else:
        next_outer_epoch = 0
        global_step = result.manifest.step
        rollout_generation = fallback_generation
    if global_step < result.manifest.step:
        raise ValueError(
            f"rollout cursor global_step {global_step} cannot be behind manifest step {result.manifest.step}"
        )
    return RLLoopState(
        next_outer_epoch=next_outer_epoch,
        global_step=global_step,
        rollout_generation=rollout_generation,
        last_checkpoint=_manifest_dir(checkpoint_path),
    )


def _should_run_epoch_gate(every_epochs: int | None, outer_epoch: int) -> bool:
    return every_epochs is not None and (outer_epoch + 1) % every_epochs == 0


def _manifest_dir(checkpoint_path: str | Path) -> Path:
    path = Path(checkpoint_path)
    return path if path.is_dir() else path.parent


def _model_state_snapshot(model: torch.nn.Module) -> dict[str, torch.Tensor]:
    return {key: value.detach().clone() for key, value in model.state_dict().items()}


def _assert_model_state_unchanged(model: torch.nn.Module, before: Mapping[str, torch.Tensor]) -> None:
    after = model.state_dict()
    if after.keys() != before.keys():
        raise RuntimeError("eval rollout changed model state_dict keys")
    for key, before_value in before.items():
        if not torch.equal(after[key], before_value):
            raise RuntimeError(f"eval rollout changed model state for {key!r}")
