#!/usr/bin/env python3
"""
WandB Integration for Olympiad-AI
==================================

Provides WandB experiment tracking for teacher-forced curriculum training.

Features:
    - Initialization with full config logging
    - Step-by-step metric logging
    - Graduation event logging with alerts
    - Checkpoint artifact management
    - GPU memory tracking

Example:
    >>> from olympiad_data.training.wandb_logger import init_wandb, log_step_metrics
    >>> init_wandb(config)
    >>> log_step_metrics(step=100, metrics={"loss": 0.5}, curriculum=state)
"""

import os

import torch
from datetime import datetime
from typing import Any, Dict, Optional, TYPE_CHECKING

from ..curriculum.stages import MAX_STAGE

# Try to import wandb, but make it optional
try:
    import wandb
    WANDB_AVAILABLE = True
except ImportError:
    WANDB_AVAILABLE = False
    wandb = None

if TYPE_CHECKING:
    from ..curriculum import CurriculumState


def _to_python(value: Any) -> Any:
    """Convert tensor to Python scalar for logging."""
    if torch.is_tensor(value):
        return value.item()
    return value


class WandBLogger:
    """
    WandB logger for Olympiad-AI training.

    Handles all WandB interactions including initialization, logging,
    and cleanup. Can run in offline mode if WandB is not available.
    """

    def __init__(
        self,
        project: str = "olympiad-ai",
        run_name: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None,
        tags: Optional[list] = None,
        entity: Optional[str] = None,
        offline: bool = False,
    ):
        """
        Initialize WandB logger.

        Args:
            project: WandB project name
            run_name: Name for this run (auto-generated if None)
            config: Configuration dict to log
            tags: Tags for the run
            offline: Whether to run in offline mode
        """
        self.enabled = WANDB_AVAILABLE
        self.offline = offline
        self.project = project
        self.run_name = run_name or f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self._run = None

        if self.enabled:
            init_kwargs = {
                "project": project,
                "name": self.run_name,
                "config": config or {},
                "tags": tags or ["teacher-forcing", "curriculum", "math"],
                "reinit": "finish_previous",
            }
            if entity:
                init_kwargs["entity"] = entity
            if offline:
                os.environ.setdefault("WANDB_MODE", "offline")
                init_kwargs["mode"] = "offline"
            self._run = wandb.init(**init_kwargs)
        else:
            print("[WandB] Disabled (wandb not available)")

    @property
    def run(self):
        """Get the WandB run object."""
        return self._run

    def log(
        self,
        metrics: Dict[str, Any],
        step: Optional[int] = None,
    ) -> None:
        """
        Log metrics to WandB.

        Args:
            metrics: Dictionary of metrics to log
            step: Optional step number
        """
        if self.enabled and self._run is not None:
            wandb.log(metrics, step=step)

    def log_step_metrics(
        self,
        step: int,
        metrics: Dict[str, Any],
        curriculum: Optional["CurriculumState"] = None,
    ) -> None:
        """
        Log training step metrics with comprehensive curriculum and optimizer info.

        Args:
            step: Current training step
            metrics: Training metrics from train_step
            curriculum: Optional curriculum state for logging

        Metrics tracked:
            - Core losses (NLL, generator total)
            - Learning rate (with scheduler tracking)
            - Gradient norms (per-component and total)
            - Curriculum state (stage, accuracy per stage, mixing weights)
            - Performance (throughput, memory usage)
        """
        # Convert tensor metrics to Python scalars (deferred sync from train_step)
        loss_nll = _to_python(metrics.get("loss_nll", 0))
        loss_gen = _to_python(metrics.get("loss_gen", 0))

        log_dict = {
            # Core losses
            "train/loss_nll": loss_nll,
            "train/loss_gen": loss_gen,
        }

        # Loss component breakdown (only if loss_gen is nonzero)
        if loss_gen > 1e-8:
            log_dict["loss_breakdown/nll_ratio"] = loss_nll / loss_gen

        # Learning rate tracking (key addition)
        if "learning_rate" in metrics:
            log_dict["optim/learning_rate"] = metrics["learning_rate"]

        # Gradient norms (if provided by trainer)
        if "grad_norm_gen" in metrics:
            log_dict["optim/grad_norm_gen"] = metrics["grad_norm_gen"]
        if "grad_norm_total" in metrics:
            log_dict["optim/grad_norm_total"] = metrics["grad_norm_total"]
        if "grad_norm" in metrics:
            log_dict["optim/grad_norm"] = metrics["grad_norm"]

        # Answer token weighting metrics (if enabled)
        if "weight/answer_tokens" in metrics:
            log_dict["weighting/answer_tokens"] = metrics["weight/answer_tokens"]
        if "weight/answer_pct" in metrics:
            log_dict["weighting/answer_pct"] = metrics["weight/answer_pct"]
        if "weight/loss_weighted" in metrics:
            log_dict["weighting/loss_weighted"] = _to_python(metrics["weight/loss_weighted"])
        if "weight/loss_unweighted" in metrics:
            log_dict["weighting/loss_unweighted"] = _to_python(metrics["weight/loss_unweighted"])
        if "weight/weight_mean" in metrics:
            log_dict["weighting/weight_mean"] = metrics["weight/weight_mean"]

        # Sharp logits metrics (focal loss + margin loss)
        if "weight/focal_ce" in metrics:
            log_dict["train/focal_ce"] = _to_python(metrics["weight/focal_ce"])
        if "weight/margin_loss" in metrics:
            log_dict["train/margin_loss"] = _to_python(metrics["weight/margin_loss"])

        # Performance
        log_dict["perf/samples_per_sec"] = metrics.get("samples_per_sec", 0)
        if "tokens_per_sec" in metrics:
            log_dict["perf/tokens_per_sec"] = metrics["tokens_per_sec"]
        if "step_time_ms" in metrics:
            log_dict["perf/step_time_ms"] = metrics["step_time_ms"]

        # Comprehensive GPU memory tracking
        if torch.cuda.is_available():
            try:
                log_dict["perf/gpu_memory_allocated_gb"] = torch.cuda.memory_allocated() / 1e9
                log_dict["perf/gpu_memory_max_allocated_gb"] = torch.cuda.max_memory_allocated() / 1e9
                log_dict["perf/gpu_memory_reserved_gb"] = torch.cuda.memory_reserved() / 1e9

                # Memory utilization percentage
                total_mem = torch.cuda.get_device_properties(0).total_memory
                if total_mem > 0:
                    log_dict["perf/gpu_utilization_pct"] = (
                        torch.cuda.memory_allocated() / total_mem * 100
                    )
                    log_dict["perf/gpu_memory_free_gb"] = (
                        total_mem / 1e9 - torch.cuda.memory_allocated() / 1e9
                    )
            except Exception as exc:
                log_dict["perf/gpu_memory_error"] = str(exc)

        # Comprehensive curriculum metrics
        if curriculum is not None:
            log_dict["curriculum/stage"] = curriculum.current_stage
            log_dict["curriculum/total_problems_seen"] = getattr(
                curriculum, "total_problems_seen", 0
            )
            log_dict["curriculum/total_steps"] = getattr(
                curriculum, "total_steps", step
            )

            # Get stage-specific accuracies (comprehensive - all stages with data)
            if hasattr(curriculum, "get_stage_accuracy"):
                for stage in range(1, MAX_STAGE + 1):
                    acc = curriculum.get_stage_accuracy(stage)
                    if acc is not None and acc > 0:
                        log_dict[f"curriculum/stage_{stage}_acc"] = acc

            # Current stage accuracy prominently
            if hasattr(curriculum, "current_stage_accuracy"):
                log_dict["curriculum/current_accuracy"] = curriculum.current_stage_accuracy
            elif hasattr(curriculum, "get_stage_accuracy"):
                current_acc = curriculum.get_stage_accuracy(curriculum.current_stage)
                if current_acc is not None:
                    log_dict["curriculum/current_accuracy"] = current_acc

            # Mixing weights (70-20-10 adaptive tracking)
            if hasattr(curriculum, "mixing_weights"):
                weights = curriculum.mixing_weights
                if hasattr(weights, "current"):
                    log_dict["mixing/current_pct"] = weights.current
                    log_dict["mixing/review_pct"] = weights.review
                    log_dict["mixing/preview_pct"] = weights.preview
            elif hasattr(curriculum, "get_mixing_weights"):
                weights = curriculum.get_mixing_weights()
                if weights:
                    log_dict["mixing/current_pct"] = weights.get("current", 0.70)
                    log_dict["mixing/review_pct"] = weights.get("review", 0.20)
                    log_dict["mixing/preview_pct"] = weights.get("preview", 0.10)

            # Graduation progress tracking
            if hasattr(curriculum, "samples_until_graduation"):
                log_dict["curriculum/samples_until_grad"] = curriculum.samples_until_graduation
            if hasattr(curriculum, "graduation_threshold"):
                log_dict["curriculum/graduation_threshold"] = curriculum.graduation_threshold

            # Time on current stage
            if hasattr(curriculum, "steps_on_current_stage"):
                log_dict["curriculum/steps_on_stage"] = curriculum.steps_on_current_stage

            # Sample counts per stage
            if hasattr(curriculum, "get_stage_sample_count"):
                for stage in range(1, min(curriculum.current_stage + 2, MAX_STAGE + 1)):
                    count = curriculum.get_stage_sample_count(stage)
                    if count is not None and count > 0:
                        log_dict[f"curriculum/stage_{stage}_samples"] = count

        self.log(log_dict, step=step)

    def log_graduation(
        self,
        old_stage: int,
        new_stage: int,
        step: int,
        accuracy: float,
    ) -> None:
        """
        Log curriculum graduation event with alert.

        Args:
            old_stage: Previous stage
            new_stage: New stage
            step: Step at which graduation occurred
            accuracy: Accuracy that triggered graduation
        """
        self.log({
            "graduation/from_stage": old_stage,
            "graduation/to_stage": new_stage,
            "graduation/step": step,
            "graduation/accuracy": accuracy,
        }, step=step)

        # Send alert
        if self.enabled and self._run is not None:
            wandb.alert(
                title=f"Stage {old_stage} Graduated",
                text=f"Advanced to Stage {new_stage} at step {step:,} with {accuracy:.1%} accuracy",
                level=wandb.AlertLevel.INFO,
            )

    def log_regression(
        self,
        old_stage: int,
        new_stage: int,
        step: int,
        accuracy: float,
    ) -> None:
        """
        Log curriculum regression event.

        Args:
            old_stage: Previous stage
            new_stage: New stage (lower)
            step: Step at which regression occurred
            accuracy: Accuracy that triggered regression
        """
        self.log({
            "regression/from_stage": old_stage,
            "regression/to_stage": new_stage,
            "regression/step": step,
            "regression/accuracy": accuracy,
        }, step=step)

        if self.enabled and self._run is not None:
            wandb.alert(
                title=f"Stage {old_stage} Regression",
                text=f"Regressed to Stage {new_stage} at step {step:,} with {accuracy:.1%} accuracy",
                level=wandb.AlertLevel.WARN,
            )

    def log_checkpoint(
        self,
        checkpoint_path: str,
        step: int,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Log checkpoint as WandB artifact.

        Args:
            checkpoint_path: Path to checkpoint file
            step: Training step
            metadata: Optional metadata to attach
        """
        if self.enabled and self._run is not None:
            artifact = wandb.Artifact(
                name=f"checkpoint-{step}",
                type="model",
                metadata=metadata or {},
            )
            artifact.add_file(checkpoint_path)
            self._run.log_artifact(artifact)

    def log_config(self, config: Dict[str, Any]) -> None:
        """
        Update run config.

        Args:
            config: Configuration dictionary to add
        """
        if self.enabled and self._run is not None:
            wandb.config.update(config)

    def finish(self) -> None:
        """Finish the WandB run."""
        if self.enabled and self._run is not None:
            wandb.finish()
            self._run = None


# Convenience functions for functional API

_global_logger: Optional[WandBLogger] = None


def init_wandb(
    project: str = "olympiad-ai",
    run_name: Optional[str] = None,
    config: Optional[Dict[str, Any]] = None,
    tags: Optional[list] = None,
    entity: Optional[str] = None,
    offline: bool = False,
) -> WandBLogger:
    """
    Initialize global WandB logger.

    Args:
        project: WandB project name
        run_name: Name for this run
        config: Configuration dict
        tags: Tags for the run
        offline: Whether to run offline

    Returns:
        WandBLogger instance
    """
    global _global_logger
    _global_logger = WandBLogger(
        project=project,
        run_name=run_name,
        config=config,
        tags=tags,
        entity=entity,
        offline=offline,
    )
    return _global_logger


def log_step_metrics(
    step: int,
    metrics: Dict[str, Any],
    curriculum: Optional["CurriculumState"] = None,
) -> None:
    """Log step metrics using global logger."""
    if _global_logger is not None:
        _global_logger.log_step_metrics(step, metrics, curriculum)


def log_graduation(
    old_stage: int,
    new_stage: int,
    step: int,
    accuracy: float,
) -> None:
    """Log graduation using global logger."""
    if _global_logger is not None:
        _global_logger.log_graduation(old_stage, new_stage, step, accuracy)


def log_regression(
    old_stage: int,
    new_stage: int,
    step: int,
    accuracy: float,
) -> None:
    """Log regression using global logger."""
    if _global_logger is not None:
        _global_logger.log_regression(old_stage, new_stage, step, accuracy)


def finish_wandb() -> None:
    """Finish global WandB logger."""
    global _global_logger
    if _global_logger is not None:
        _global_logger.finish()
        _global_logger = None


def get_wandb_logger() -> Optional[WandBLogger]:
    """Get the global WandB logger."""
    return _global_logger
