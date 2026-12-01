from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

import pytest
import torch

from olympiad_data.rl.curriculum import CurriculumController, CurriculumControllerConfig
from olympiad_data.rl.schema import (
    CreditEvent,
    CreditMask,
    PhaseExecutionRecord,
    PhaseKind,
    PhaseStatus,
    RolloutRecord,
    SourceProvenance,
    TerminalStatus,
    TokenSpan,
)
from olympiad_data.rl.training_loop import RLTrainingLoopConfig, run_rl_training_loop


@dataclass(frozen=True, slots=True)
class LoopRollouts:
    split: str
    records: tuple[RolloutRecord, ...]


class ScalarPolicy(torch.nn.Module):
    def __init__(self) -> None:
        super().__init__()
        self.weight = torch.nn.Parameter(torch.tensor([0.0]))


class UpdatingTrainer:
    def __init__(self, model: ScalarPolicy, optimizer: torch.optim.Optimizer) -> None:
        self.model = model
        self.optimizer = optimizer
        self.calls: list[tuple[int, str, float]] = []

    def train_step(self, *, rollout_result: Any, step: int) -> Mapping[str, object]:
        assert isinstance(rollout_result, LoopRollouts)
        assert rollout_result.split == "train"
        before = float(self.model.weight.detach().item())
        self.optimizer.zero_grad(set_to_none=True)
        loss = -self.model.weight.sum() * float(step)
        loss.backward()
        grad_norm = float(self.model.weight.grad.detach().abs().item())
        self.optimizer.step()
        self.optimizer.zero_grad(set_to_none=True)
        after = float(self.model.weight.detach().item())
        self.calls.append((step, rollout_result.split, after))
        return {
            "step_seen": step,
            "loss": float(loss.detach().item()),
            "grad_norm": grad_norm,
            "weight_before": before,
            "weight_after": after,
            "num_rollouts": len(rollout_result.records),
        }


class RecordingProducer:
    def __init__(self, model: ScalarPolicy, *, train_status: TerminalStatus = TerminalStatus.SUCCESS) -> None:
        self.model = model
        self.train_status = train_status
        self.calls: list[dict[str, object]] = []

    def __call__(
        self,
        *,
        split: str,
        outer_epoch: int,
        global_step: int,
        rollout_generation: int,
    ) -> LoopRollouts:
        self.calls.append(
            {
                "split": split,
                "outer_epoch": outer_epoch,
                "global_step": global_step,
                "rollout_generation": rollout_generation,
                "weight": float(self.model.weight.detach().item()),
            }
        )
        status = self.train_status if split == "train" else TerminalStatus.SUCCESS
        return LoopRollouts(
            split=split,
            records=(
                _record(f"{split}-{outer_epoch}-{rollout_generation}", terminal_status=status),
            ),
        )


def _record(rollout_id: str, *, terminal_status: TerminalStatus) -> RolloutRecord:
    span = TokenSpan(policy="solver", phase="attempt", start=0, end=1)
    phase_status = PhaseStatus.COMPLETED if terminal_status is TerminalStatus.SUCCESS else PhaseStatus.REJECTED
    return RolloutRecord(
        rollout_id=rollout_id,
        recipe_id="rl.loop.fixture",
        rollout_graph_id="loop-graph",
        source_provenance=SourceProvenance(
            recipe_id="rl.loop.fixture",
            stage_id="5.1",
            problem_type="loop-fixture",
        ),
        terminal_status=terminal_status,
        phases=(
            PhaseExecutionRecord(
                id="attempt",
                kind=PhaseKind.POLICY_CALL,
                policy="solver",
                status=phase_status,
                input_refs=("source.problem",),
                output_refs=("attempt.completion_text",),
                token_span=span,
                next_phase="done",
            ),
        ),
        credit_events=(
            CreditEvent(
                route="answer_credit",
                value=1.0 if terminal_status is TerminalStatus.SUCCESS else 0.0,
                policy="solver",
                phase="attempt",
                mask=CreditMask.PHASE_TOKENS,
                token_span=span,
            ),
        ),
        exported_artifacts=(),
        hidden_artifact_count=0,
    )


def _loop_config(tmp_path: Path, **overrides: object) -> RLTrainingLoopConfig:
    values: dict[str, object] = {
        "run_id": "loop-run",
        "config_hash": "cfg-loop",
        "outer_epochs": 2,
        "train_steps_per_epoch": 2,
        "checkpoint_root": None,
        "timestamp_ms": 1000,
        "verify_eval_no_weight_update": True,
    }
    values.update(overrides)
    return RLTrainingLoopConfig(**values)


def test_two_outer_epoch_loop_updates_weights_only_in_train_and_collects_eval_curriculum(tmp_path):
    model = ScalarPolicy()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1)
    trainer = UpdatingTrainer(model, optimizer)
    producer = RecordingProducer(model, train_status=TerminalStatus.FAILED)
    curriculum = CurriculumController(
        CurriculumControllerConfig(success_alpha=1.0, success_threshold=1.0, min_count=1)
    )

    result = run_rl_training_loop(
        _loop_config(tmp_path),
        rollout_producer=producer,
        trainer=trainer,
        model=model,
        optimizer=optimizer,
        curriculum_controller=curriculum,
    )

    assert result.state.global_step == 4
    assert [call[0] for call in trainer.calls] == [1, 2, 3, 4]
    assert float(model.weight.detach().item()) == pytest.approx(1.0)
    assert [metric["global_step"] for metric in result.train_metrics] == [1, 2, 3, 4]
    assert [metric["num_rollouts"] for metric in result.eval_metrics] == [1, 1]
    assert {row["split"] for row in result.curriculum_metrics} == {"eval"}
    assert [row["kind"] for row in result.curriculum_decisions] == ["advance_curriculum", "advance_curriculum"]

    eval_calls = [call for call in producer.calls if call["split"] == "eval"]
    assert [call["weight"] for call in eval_calls] == pytest.approx([0.3, 1.0])
    assert [call["rollout_generation"] for call in eval_calls] == [2, 4]


def test_train_step_regeneration_cadence_is_visible_in_loop_events(tmp_path):
    model = ScalarPolicy()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1)
    trainer = UpdatingTrainer(model, optimizer)
    producer = RecordingProducer(model)

    result = run_rl_training_loop(
        _loop_config(
            tmp_path,
            outer_epochs=1,
            train_steps_per_epoch=3,
            rollout_regeneration="train_step",
            eval_every_epochs=None,
        ),
        rollout_producer=producer,
        trainer=trainer,
        model=model,
        optimizer=optimizer,
    )

    regeneration_events = [
        event for event in result.events if event.event_type == "rollout_regenerated" and event.payload["split"] == "train"
    ]
    assert [event.rollout_generation for event in regeneration_events] == [1, 2, 3]
    assert [event.payload["reason"] for event in regeneration_events] == ["train_step", "train_step", "train_step"]
    assert [metric["rollout_generation"] for metric in result.train_metrics] == [1, 2, 3]


def test_checkpoint_resume_restores_model_and_continues_step_numbers_monotonically(tmp_path):
    checkpoint_root = tmp_path / "checkpoints"
    model = ScalarPolicy()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1, momentum=0.9)
    trainer = UpdatingTrainer(model, optimizer)
    producer = RecordingProducer(model)

    first = run_rl_training_loop(
        _loop_config(
            tmp_path,
            outer_epochs=1,
            train_steps_per_epoch=1,
            checkpoint_root=checkpoint_root,
            eval_every_epochs=None,
        ),
        rollout_producer=producer,
        trainer=trainer,
        model=model,
        optimizer=optimizer,
    )
    assert first.state.global_step == 1
    assert first.state.last_checkpoint == checkpoint_root / "step_00000001"

    with torch.no_grad():
        model.weight.fill_(-100.0)
    optimizer.state.clear()

    resumed_trainer = UpdatingTrainer(model, optimizer)
    resumed_producer = RecordingProducer(model)
    resumed = run_rl_training_loop(
        _loop_config(
            tmp_path,
            outer_epochs=3,
            train_steps_per_epoch=1,
            checkpoint_root=checkpoint_root,
            eval_every_epochs=None,
        ),
        rollout_producer=resumed_producer,
        trainer=resumed_trainer,
        model=model,
        optimizer=optimizer,
        resume_from=first.state.last_checkpoint,
    )

    assert resumed.resume is not None
    assert resumed.resume.manifest.step == 1
    assert resumed.state.global_step == 3
    assert [metric["global_step"] for metric in resumed.train_metrics] == [2, 3]
    assert [event.event_type for event in resumed.events[:2]] == ["checkpoint_loaded", "rollout_regenerated"]
    assert resumed_producer.calls[0]["outer_epoch"] == 1
    assert float(model.weight.detach().item()) > 0.0


def test_eval_weight_update_guard_raises_if_eval_rollout_mutates_model(tmp_path):
    class MutatingEvalProducer(RecordingProducer):
        def __call__(
            self,
            *,
            split: str,
            outer_epoch: int,
            global_step: int,
            rollout_generation: int,
        ) -> LoopRollouts:
            rollouts = super().__call__(
                split=split,
                outer_epoch=outer_epoch,
                global_step=global_step,
                rollout_generation=rollout_generation,
            )
            if split == "eval":
                with torch.no_grad():
                    self.model.weight.add_(10.0)
            return rollouts

    model = ScalarPolicy()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1)

    with pytest.raises(RuntimeError, match="eval rollout changed model state"):
        run_rl_training_loop(
            _loop_config(tmp_path, outer_epochs=1, train_steps_per_epoch=1),
            rollout_producer=MutatingEvalProducer(model),
            trainer=UpdatingTrainer(model, optimizer),
            model=model,
            optimizer=optimizer,
        )
