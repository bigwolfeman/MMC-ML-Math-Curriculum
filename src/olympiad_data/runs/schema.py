"""
olympiad_data.runs.schema
=========================

Core dataclasses for the run configuration system.

This module defines the schema for specifying training runs:

1. **CompletionCriteria**: When to consider a substage complete
   - AIME accuracy mode: consecutive perfect evaluations
   - Steps mode: fixed step count
   - Loss mode: loss threshold reached

2. **CheckpointStrategy**: When/how to save checkpoints
   - interval: save every N steps
   - on_complete: save when substage completes
   - on_enter: save when entering substage
   - never: no checkpoints for this substage

3. **StageSpec**: Configuration for a single substage
   - References decimal stage IDs (e.g., "2.1", "2.2")
   - Can override run defaults or use them via None

4. **RunConfig**: Complete configuration for a training run
   - Ordered list of stages with explicit sequencing
   - Default completion/checkpoint strategies
   - Training parameter overrides

All dataclasses are mutable (not frozen) to allow incremental construction
before final validation, unlike the immutable generator configs.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional
import re

from olympiad_data.core.constants import (
    DEFAULT_GENERATION_DIFFICULTY,
    normalize_generation_difficulty,
)


__all__ = [
    "CompletionCriteria",
    "StageMix",
    "TIMEOUT_POLICIES",
    "CheckpointStrategy",
    "StageSpec",
    "RunConfig",
    "is_bundle_stage_id",
]


# =============================================================================
# Stage ID Validation
# =============================================================================

# Valid stage ID patterns:
# - Integer stages: "0", "1", "2", ..., "19"
# - Decimal substages: "2.1", "2.2", "3.1", etc.
# - Legacy letter substages (for migration): "2a", "2b", etc.
STAGE_ID_PATTERN = re.compile(
    r"^(?:"
    r"\d{1,2}"                    # Integer stage (0-19)
    r"|"
    r"\d{1,2}(?:\.\d+)+"           # Decimal substage (2.1), sub-substage (2.10.1), or deeper (3.15.3.1)
    r"|"
    r"\d{1,2}[a-z]+"              # Legacy letter substage (2a, 2aa, etc.)
    r")$"
)

BUNDLE_STAGE_ID_PATTERN = re.compile(r"^bundle\.[A-Za-z0-9][A-Za-z0-9_.-]*$")


def is_bundle_stage_id(stage_id: str) -> bool:
    """Return True if stage_id names a run-config pseudo-substage bundle."""
    return isinstance(stage_id, str) and BUNDLE_STAGE_ID_PATTERN.match(stage_id) is not None


def validate_stage_id(stage_id: str) -> None:
    """
    Validate stage ID format.

    Args:
        stage_id: Stage identifier to validate

    Raises:
        ValueError: If stage_id is not a valid format

    Examples:
        >>> validate_stage_id("2.1")  # OK
        >>> validate_stage_id("12")   # OK
        >>> validate_stage_id("2a")   # OK (legacy)
        >>> validate_stage_id("foo")  # ValueError
    """
    if not STAGE_ID_PATTERN.match(stage_id):
        raise ValueError(
            f"Invalid stage_id format: {stage_id!r}. "
            f"Expected integer (0-19), decimal substage (2.1), "
            f"sub-substage (2.10.1), or legacy letter (2a)"
        )


def validate_bundle_stage_id(stage_id: str) -> None:
    """
    Validate bundle stage ID format.

    Bundle IDs are run-config-only pseudo-substages. They deliberately use a
    separate namespace so generator/shard stage validation still catches real
    stage typos.
    """
    if not is_bundle_stage_id(stage_id):
        raise ValueError(
            f"Invalid bundle stage_id format: {stage_id!r}. "
            "Expected bundle.<name> (for example bundle.20.core)"
        )


def validate_stage_or_bundle_id(stage_id: str) -> None:
    """Validate either a real stage ID or a run-config bundle stage ID."""
    if is_bundle_stage_id(stage_id):
        validate_bundle_stage_id(stage_id)
    else:
        validate_stage_id(stage_id)


# =============================================================================
# CompletionCriteria
# =============================================================================

@dataclass
class CompletionCriteria:
    """
    When to consider a substage complete.

    Five modes are supported:

    1. **aime_accuracy**: Complete after N consecutive perfect AIME evaluations.
       This is the primary mode for curriculum advancement.

    2. **steps**: Complete after a fixed number of training steps.
       Useful for time-boxed stages or debugging.

    3. **loss**: Complete when loss drops below a threshold.
       Useful for fine-tuning stages where accuracy isn't the metric.

    4. **token_budget**: Complete after an exact number of non-padding tokens.
       This is used for fixed-compute pretraining phases such as Stage 1.

    5. **samples**: Complete after an exact number of training examples consumed.
       Batch-size invariant (fixes data exposure, lets the step count float with
       batch). Used for fixed-exposure warmup/preview phases, e.g. showing a whole
       stage's bundle before per-substage graduation.

    Attributes:
        mode: Completion mode ("aime_accuracy", "steps", "loss", "token_budget",
            or "samples")
        consecutive_perfect_evals: Required consecutive 100% AIME evals (mode="aime_accuracy")
        max_steps: Step count for completion (mode="steps")
        loss_threshold: Loss threshold for completion (mode="loss")
        target_nonpad_tokens: Non-padding tokens for completion (mode="token_budget")
        target_samples: Training examples for completion (mode="samples")
        timeout_steps: Optional safety limit after this many steps (all modes).
            ``None`` disables the timeout.

    Example:
        >>> # Require 3 consecutive perfect AIME evaluations
        >>> criteria = CompletionCriteria(
        ...     mode="aime_accuracy",
        ...     consecutive_perfect_evals=3,
        ...     timeout_steps=50_000,
        ... )

        >>> # Fixed step count
        >>> criteria = CompletionCriteria(
        ...     mode="steps",
        ...     max_steps=10_000,
        ... )

        >>> # Loss threshold
        >>> criteria = CompletionCriteria(
        ...     mode="loss",
        ...     loss_threshold=0.01,
        ...     timeout_steps=100_000,
        ... )
    """

    mode: Literal["aime_accuracy", "steps", "loss", "token_budget", "samples"]
    consecutive_perfect_evals: Optional[int] = None
    max_steps: Optional[int] = None
    loss_threshold: Optional[float] = None
    target_nonpad_tokens: Optional[int] = None
    target_samples: Optional[int] = None
    timeout_steps: Optional[int] = 100_000
    # mode="loss": number of held-out evaluations averaged against
    # loss_threshold. The loss is the token NLL of a held-out batch of the
    # stage (fresh DSL seeds and held-out tool rows), never the training
    # batch; see CompletionTracker.record_heldout_loss.
    loss_window: int = 3
    # What a timeout does. "stop" raises and ends the run (the historical
    # behaviour). "advance" marks the stage not graduated, logs it and moves
    # to the next stage.
    on_timeout: Literal["stop", "advance"] = "stop"

    def __post_init__(self) -> None:
        """Validate completion criteria configuration."""
        # Validate mode
        valid_modes = ("aime_accuracy", "steps", "loss", "token_budget", "samples")
        if self.mode not in valid_modes:
            raise ValueError(
                f"mode must be one of {valid_modes}, got {self.mode!r}"
            )
        if self.on_timeout not in TIMEOUT_POLICIES:
            raise ValueError(
                f"on_timeout must be one of {TIMEOUT_POLICIES}, got {self.on_timeout!r}"
            )
        if not isinstance(self.loss_window, int) or self.loss_window < 1:
            raise ValueError(f"loss_window must be an int >= 1, got {self.loss_window!r}")
        if self.on_timeout == "advance" and self.timeout_steps is None:
            raise ValueError("on_timeout='advance' needs timeout_steps (the step cap)")

        # Mode-specific validation
        if self.mode == "aime_accuracy":
            if self.consecutive_perfect_evals is None:
                raise ValueError(
                    "consecutive_perfect_evals required for mode='aime_accuracy'"
                )
            if self.consecutive_perfect_evals < 1:
                raise ValueError(
                    f"consecutive_perfect_evals must be >= 1, got {self.consecutive_perfect_evals}"
                )

        elif self.mode == "steps":
            if self.max_steps is None:
                raise ValueError("max_steps required for mode='steps'")
            if self.max_steps < 1:
                raise ValueError(f"max_steps must be >= 1, got {self.max_steps}")

        elif self.mode == "loss":
            if self.loss_threshold is None:
                raise ValueError("loss_threshold required for mode='loss'")
            if self.loss_threshold <= 0:
                raise ValueError(
                    f"loss_threshold must be > 0, got {self.loss_threshold}"
                )

        elif self.mode == "token_budget":
            if self.target_nonpad_tokens is None:
                raise ValueError(
                    "target_nonpad_tokens required for mode='token_budget'"
                )
            if self.target_nonpad_tokens < 1:
                raise ValueError(
                    "target_nonpad_tokens must be >= 1, got "
                    f"{self.target_nonpad_tokens}"
                )

        elif self.mode == "samples":
            if self.target_samples is None:
                raise ValueError("target_samples required for mode='samples'")
            if self.target_samples < 1:
                raise ValueError(
                    f"target_samples must be >= 1, got {self.target_samples}"
                )

        # Validate timeout_steps
        if self.timeout_steps is not None and self.timeout_steps < 1:
            raise ValueError(
                f"timeout_steps must be >= 1, got {self.timeout_steps}"
            )

        # Warn if timeout is less than max_steps (but don't error)
        if (
            self.mode == "steps"
            and self.max_steps is not None
            and self.timeout_steps is not None
        ):
            if self.timeout_steps < self.max_steps:
                # timeout_steps takes precedence, this is intentional
                pass

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for YAML serialization."""
        result: Dict[str, Any] = {"mode": self.mode}

        if self.mode == "aime_accuracy":
            result["consecutive_perfect_evals"] = self.consecutive_perfect_evals
        elif self.mode == "steps":
            result["max_steps"] = self.max_steps
        elif self.mode == "loss":
            result["loss_threshold"] = self.loss_threshold
        elif self.mode == "token_budget":
            result["target_nonpad_tokens"] = self.target_nonpad_tokens
        elif self.mode == "samples":
            result["target_samples"] = self.target_samples

        if self.timeout_steps != 100_000:  # Only include if non-default
            result["timeout_steps"] = self.timeout_steps
        if self.mode == "loss" and self.loss_window != 3:
            result["loss_window"] = self.loss_window
        if self.on_timeout != "stop":
            result["on_timeout"] = self.on_timeout

        return result

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CompletionCriteria":
        """Create from dictionary (YAML deserialization)."""
        return cls(**data)


# =============================================================================
# StageMix
# =============================================================================

TIMEOUT_POLICIES = ("stop", "advance")


@dataclass
class StageMix:
    """What one stage's training batches are made of (a per-stage override).

    A stage without a mix trains the way every stage always has: the sampler's
    run-level current/review/preview weights, backward lookback over the
    curriculum graph, and the run-level tool fraction. A stage with a mix
    draws, per record:

    - ``web_text_pct``: a web-text row from the auxiliary source.
    - ``new_pct``: a record of the stage itself (a bundle member). Within this
      slice, ``tool_fraction`` of each member's draws are admitted tool rows
      (exact quota, datasets/tool_variants.py); 1.0 means tool rows only.
    - ``replay_pct``: a DSL record of one of ``replay_stages`` (uniform), real
      stages the run trained earlier. The composer gives each stage a window
      of the replayed phase (curriculum/phase_compose.py): a whole phase of
      ~1,100 stages cannot be resident at once (the shard cache holds 128), so
      uniform replay over all of it would regenerate a shard on most draws.

    The three shares sum to 1. Adaptive weighting is off for a mixed stage, so
    the configured shares are the shares drawn.

    ``member_groups`` (optional) partitions the stage's members into groups,
    each a set of old stages that the stage trains as one unit (maintainer
    2026-10-05: band 2 in Python is a copying problem, so its digit rungs are
    one unit, not one each). A ``new_pct`` draw then picks a group uniformly
    and a member of it uniformly, and the held-out tool rows walk the groups,
    so every group is scored. None: members are drawn uniformly, as before.
    The groups must partition the stage's members exactly
    (``StageSpec.__post_init__``; the sampler checks again).
    """

    new_pct: float
    replay_pct: float = 0.0
    web_text_pct: float = 0.0
    tool_fraction: float = 0.0
    replay_stages: Optional[List[str]] = None
    member_groups: Optional[List[List[str]]] = None

    def __post_init__(self) -> None:
        for name in ("new_pct", "replay_pct", "web_text_pct", "tool_fraction"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"{name} must be a number, got {type(value).__name__}")
            if not 0.0 <= float(value) <= 1.0:
                raise ValueError(f"{name} must be in [0, 1], got {value}")
            setattr(self, name, float(value))
        total = self.new_pct + self.replay_pct + self.web_text_pct
        if abs(total - 1.0) > 1e-9:
            raise ValueError(
                "new_pct + replay_pct + web_text_pct must be 1, got "
                f"{self.new_pct} + {self.replay_pct} + {self.web_text_pct} = {total}"
            )
        if self.new_pct <= 0.0:
            raise ValueError("new_pct must be > 0: a stage must train on its own data")
        if self.replay_stages is not None:
            self.replay_stages = [str(stage) for stage in self.replay_stages]
            for stage in self.replay_stages:
                validate_stage_id(stage)
            if len(set(self.replay_stages)) != len(self.replay_stages):
                raise ValueError("replay_stages lists a stage twice")
        if self.replay_pct > 0.0 and not self.replay_stages:
            raise ValueError("replay_pct > 0 needs replay_stages (the stages replayed)")
        if self.replay_pct == 0.0 and self.replay_stages is not None:
            raise ValueError(
                "replay_stages is set but replay_pct is 0; a declared replay pool "
                "that is never drawn reads as configured behaviour"
            )
        if self.member_groups is not None:
            if not isinstance(self.member_groups, (list, tuple)) or not self.member_groups:
                raise ValueError("member_groups must be a non-empty list of member lists")
            groups: List[List[str]] = []
            seen: set = set()
            for group in self.member_groups:
                if isinstance(group, str) or not isinstance(group, (list, tuple)) or not group:
                    raise ValueError(f"member_groups entry must be a non-empty list, got {group!r}")
                members = [str(stage) for stage in group]
                for stage in members:
                    validate_stage_id(stage)
                    if stage in seen:
                        raise ValueError(f"member_groups lists {stage} twice")
                    seen.add(stage)
                groups.append(members)
            self.member_groups = groups

    def to_dict(self) -> Dict[str, Any]:
        result: Dict[str, Any] = {
            "new_pct": self.new_pct,
            "replay_pct": self.replay_pct,
            "web_text_pct": self.web_text_pct,
            "tool_fraction": self.tool_fraction,
        }
        if self.replay_stages is not None:
            result["replay_stages"] = list(self.replay_stages)
        if self.member_groups is not None:
            result["member_groups"] = [list(group) for group in self.member_groups]
        return result

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StageMix":
        return cls(**data)


# =============================================================================
# CheckpointStrategy
# =============================================================================

@dataclass
class CheckpointStrategy:
    """
    When/how to save checkpoints for a substage.

    Four modes are supported:

    1. **interval**: Save every N steps. Most common for long stages.

    2. **on_complete**: Save only when the substage completes.
       Good for short stages where you only need the final result.

    3. **on_enter**: Save when entering the substage.
       Good for creating restore points before risky training.

    4. **never**: No checkpoints for this substage.
       Use for debugging or very short stages.

    Attributes:
        mode: Checkpoint mode ("interval", "on_complete", "on_enter", "never")
        interval_steps: Steps between checkpoints (mode="interval" only)
        save_optimizer: Include optimizer state in checkpoint
        save_curriculum: Include curriculum state in checkpoint

    Example:
        >>> # Save every 1000 steps
        >>> strategy = CheckpointStrategy(
        ...     mode="interval",
        ...     interval_steps=1000,
        ...     save_optimizer=True,
        ... )

        >>> # Save only on completion
        >>> strategy = CheckpointStrategy(
        ...     mode="on_complete",
        ...     save_optimizer=False,  # Smaller checkpoints
        ... )
    """

    mode: Literal["interval", "on_complete", "on_enter", "never"]
    interval_steps: Optional[int] = None
    save_optimizer: bool = True
    save_curriculum: bool = True

    def __post_init__(self) -> None:
        """Validate checkpoint strategy configuration."""
        # Validate mode
        valid_modes = ("interval", "on_complete", "on_enter", "never")
        if self.mode not in valid_modes:
            raise ValueError(
                f"mode must be one of {valid_modes}, got {self.mode!r}"
            )

        # Mode-specific validation
        if self.mode == "interval":
            if self.interval_steps is None:
                raise ValueError("interval_steps required for mode='interval'")
            if self.interval_steps < 1:
                raise ValueError(
                    f"interval_steps must be >= 1, got {self.interval_steps}"
                )

        # Validate boolean types
        if not isinstance(self.save_optimizer, bool):
            raise TypeError(
                f"save_optimizer must be bool, got {type(self.save_optimizer).__name__}"
            )
        if not isinstance(self.save_curriculum, bool):
            raise TypeError(
                f"save_curriculum must be bool, got {type(self.save_curriculum).__name__}"
            )

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for YAML serialization."""
        result: Dict[str, Any] = {"mode": self.mode}

        if self.mode == "interval":
            result["interval_steps"] = self.interval_steps

        # Only include non-default values
        if not self.save_optimizer:
            result["save_optimizer"] = False
        if not self.save_curriculum:
            result["save_curriculum"] = False

        return result

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CheckpointStrategy":
        """Create from dictionary (YAML deserialization)."""
        return cls(**data)


# =============================================================================
# StageSpec
# =============================================================================

@dataclass
class StageSpec:
    """
    Configuration for a single substage in a run.

    Each StageSpec defines how a substage should be trained, including
    completion criteria, checkpoint strategy, and difficulty settings.
    Settings can be explicitly specified or left as None to use run defaults.

    Attributes:
        stage_id: Substage identifier (e.g., "2.1", "2.2", "3.1")
        description: Human-readable documentation of what this stage covers
        sample_stages: Real substages to sample when stage_id is a bundle
        eval_stages: Real substages to evaluate when stage_id is a bundle
        completion: When to complete this stage (None = use run default)
        checkpoint: Checkpoint strategy (None = use run default)
        difficulty: Fixed difficulty level 0.0-1.0 (None = use run default)
        difficulty_schedule: How difficulty progresses ("linear", "cosine", "step", None)
        current_focus_pct: Percent of batch from current stage (None = use run default)
        review_pct: Percent of batch from review stages (None = use run default)
        exclude_from_lookback: If True, this stage is never included in review/lookback batches

    Example:
        >>> spec = StageSpec(
        ...     stage_id="2.1",
        ...     description="Two-digit addition with carrying",
        ...     completion=CompletionCriteria(
        ...         mode="aime_accuracy",
        ...         consecutive_perfect_evals=3,
        ...     ),
        ...     checkpoint=CheckpointStrategy(mode="on_complete"),
        ...     difficulty=0.5,
        ... )
    """

    stage_id: str
    description: str
    sample_stages: Optional[List[str]] = None
    eval_stages: Optional[List[str]] = None
    completion: Optional[CompletionCriteria] = None
    checkpoint: Optional[CheckpointStrategy] = None
    difficulty: Optional[float] = None
    difficulty_schedule: Optional[Literal["linear", "cosine", "step"]] = None
    current_focus_pct: Optional[float] = None
    review_pct: Optional[float] = None
    exclude_from_lookback: bool = False  # Never include in review batches
    # Phase label of a phased schedule (curriculum/phase_compose.py), e.g. "A".
    phase: Optional[str] = None
    # Per-stage batch composition; None keeps the run-level mixing.
    mix: Optional[StageMix] = None

    def __post_init__(self) -> None:
        """Validate stage specification."""
        # Validate stage_id
        if not isinstance(self.stage_id, str):
            raise TypeError(
                f"stage_id must be str, got {type(self.stage_id).__name__}"
            )
        if not self.stage_id.strip():
            raise ValueError("stage_id cannot be empty")
        validate_stage_or_bundle_id(self.stage_id)

        # Validate description
        if not isinstance(self.description, str):
            raise TypeError(
                f"description must be str, got {type(self.description).__name__}"
            )
        if not self.description.strip():
            raise ValueError("description cannot be empty")

        # Validate bundle member lists. Normal stages default both lists to
        # [stage_id]; bundles must name at least one real generator stage.
        if self.sample_stages is None:
            self.sample_stages = [self.stage_id]
        if self.eval_stages is None:
            self.eval_stages = [self.stage_id]

        self._validate_stage_list("sample_stages", self.sample_stages)
        self._validate_stage_list("eval_stages", self.eval_stages)

        if self.is_bundle:
            if not self.sample_stages:
                raise ValueError("bundle sample_stages cannot be empty")
            if not self.eval_stages:
                raise ValueError("bundle eval_stages cannot be empty")
        else:
            if self.sample_stages != [self.stage_id]:
                raise ValueError(
                    "sample_stages is only supported for bundle stage IDs"
                )
            if self.eval_stages != [self.stage_id]:
                raise ValueError(
                    "eval_stages is only supported for bundle stage IDs"
                )

        # Validate difficulty if provided
        if self.difficulty is not None:
            if not isinstance(self.difficulty, (int, float)):
                raise TypeError(
                    f"difficulty must be float, got {type(self.difficulty).__name__}"
                )
            if not (0.0 <= self.difficulty <= 1.0):
                raise ValueError(
                    f"difficulty must be in [0.0, 1.0], got {self.difficulty}"
                )

        # Validate difficulty_schedule if provided
        valid_schedules = ("linear", "cosine", "step")
        if self.difficulty_schedule is not None:
            if self.difficulty_schedule not in valid_schedules:
                raise ValueError(
                    f"difficulty_schedule must be one of {valid_schedules}, "
                    f"got {self.difficulty_schedule!r}"
                )

        # Validate mixing percentages if provided
        if self.current_focus_pct is not None:
            if not isinstance(self.current_focus_pct, (int, float)):
                raise TypeError(
                    f"current_focus_pct must be float, got {type(self.current_focus_pct).__name__}"
                )
            if not (0.0 <= self.current_focus_pct <= 1.0):
                raise ValueError(
                    f"current_focus_pct must be in [0.0, 1.0], got {self.current_focus_pct}"
                )

        if self.review_pct is not None:
            if not isinstance(self.review_pct, (int, float)):
                raise TypeError(
                    f"review_pct must be float, got {type(self.review_pct).__name__}"
                )
            if not (0.0 <= self.review_pct <= 1.0):
                raise ValueError(
                    f"review_pct must be in [0.0, 1.0], got {self.review_pct}"
                )

        # Validate completion and checkpoint types if provided
        if self.completion is not None and not isinstance(self.completion, CompletionCriteria):
            raise TypeError(
                f"completion must be CompletionCriteria, got {type(self.completion).__name__}"
            )
        if self.checkpoint is not None and not isinstance(self.checkpoint, CheckpointStrategy):
            raise TypeError(
                f"checkpoint must be CheckpointStrategy, got {type(self.checkpoint).__name__}"
            )
        if self.mix is not None and not isinstance(self.mix, StageMix):
            raise TypeError(f"mix must be StageMix, got {type(self.mix).__name__}")
        if self.mix is not None and self.mix.member_groups is not None:
            members = list(self.sample_stages or [self.stage_id])
            grouped = [stage for group in self.mix.member_groups for stage in group]
            if sorted(grouped) != sorted(members):
                raise ValueError(
                    f"stage {self.stage_id}: mix.member_groups must partition its members; "
                    f"ungrouped {sorted(set(members) - set(grouped))}, "
                    f"not members {sorted(set(grouped) - set(members))}"
                )
        if self.phase is not None and (not isinstance(self.phase, str) or not self.phase.strip()):
            raise ValueError(f"phase must be a non-empty str, got {self.phase!r}")

    @staticmethod
    def _validate_stage_list(field_name: str, stages: List[str]) -> None:
        if not isinstance(stages, list):
            raise TypeError(f"{field_name} must be list, got {type(stages).__name__}")
        for stage_id in stages:
            if not isinstance(stage_id, str):
                raise TypeError(
                    f"{field_name} entries must be str, got {type(stage_id).__name__}"
                )
            validate_stage_id(stage_id)

    @property
    def is_bundle(self) -> bool:
        """Whether this StageSpec is a run-config pseudo-substage bundle."""
        return is_bundle_stage_id(self.stage_id)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for YAML serialization."""
        result: Dict[str, Any] = {
            "stage_id": self.stage_id,
            "description": self.description,
        }

        if self.is_bundle:
            result["sample_stages"] = list(self.sample_stages or [])
            result["eval_stages"] = list(self.eval_stages or [])
        if self.completion is not None:
            result["completion"] = self.completion.to_dict()
        if self.checkpoint is not None:
            result["checkpoint"] = self.checkpoint.to_dict()
        if self.difficulty is not None:
            result["difficulty"] = self.difficulty
        if self.difficulty_schedule is not None:
            result["difficulty_schedule"] = self.difficulty_schedule
        if self.current_focus_pct is not None:
            result["current_focus_pct"] = self.current_focus_pct
        if self.review_pct is not None:
            result["review_pct"] = self.review_pct
        if self.exclude_from_lookback:  # Only include if True
            result["exclude_from_lookback"] = True
        if self.phase is not None:
            result["phase"] = self.phase
        if self.mix is not None:
            result["mix"] = self.mix.to_dict()

        return result

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StageSpec":
        """Create from dictionary (YAML deserialization)."""
        # Handle nested objects
        data = data.copy()
        if "completion" in data and data["completion"] is not None:
            data["completion"] = CompletionCriteria.from_dict(data["completion"])
        if "checkpoint" in data and data["checkpoint"] is not None:
            data["checkpoint"] = CheckpointStrategy.from_dict(data["checkpoint"])
        if "mix" in data and data["mix"] is not None:
            data["mix"] = StageMix.from_dict(data["mix"])
        return cls(**data)


# =============================================================================
# RunConfig
# =============================================================================

@dataclass
class RunConfig:
    """
    Complete configuration for a training run.

    A RunConfig orchestrates the full training pipeline:
    - Which substages to train and how (mixed or sequential)
    - Default completion/checkpoint behavior
    - Training hyperparameter overrides
    - Lookback exclusions for batch sampling
    - Resume behavior

    The stages list defines which stages are included. In "mixed" mode (default),
    all stages are trained together with batch mixing. In "sequential" mode,
    stages are trained one at a time until completion.

    Attributes:
        name: Run name for logging and checkpoints
        description: Human-readable description of this run's purpose
        stages: Ordered list of stage specifications
        default_completion: Fallback completion criteria
        default_checkpoint: Fallback checkpoint strategy
        default_difficulty: Legacy default difficulty field. Runtime generation
            normalizes difficulty to the canonical default.
        mode: Training mode - "mixed" (all stages together) or "sequential" (one at a time)
        exclude_from_lookback: Global list of stage IDs to never include in review batches
        batch_size: Override training batch size (None = use TrainingConfig default)
        learning_rate: Override learning rate (None = use TrainingConfig default)
        eval_every: Override eval frequency (None = use TrainingConfig default)
        resume_from_stage: Stage ID to resume from (None = start from beginning)
        skip_completed: Skip stages that appear completed in curriculum state
        epochs: Number of times to repeat this config (1 = run once)
        next_config: Path/name of config to load after all epochs complete
        reset_state_each_epoch: Reset completion trackers between epochs
        carry_optimizer_state: Keep optimizer/scheduler state across epochs
        trained_before: Real stages an earlier segment of this run trained
            (set by ``slice_stages``). They count as scheduled before the
            first stage for replay validation and for backward lookback.

    Example:
        >>> config = RunConfig(
        ...     name="arithmetic_v1",
        ...     description="Full arithmetic curriculum through stage 2",
        ...     mode="mixed",  # All stages trained together
        ...     stages=[
        ...         StageSpec("2.1", "Two-digit addition"),
        ...         StageSpec("2.2", "Two-digit subtraction"),
        ...         StageSpec("2.3", "Three-digit addition"),
        ...     ],
        ...     default_completion=CompletionCriteria(
        ...         mode="aime_accuracy",
        ...         consecutive_perfect_evals=3,
        ...     ),
        ...     default_checkpoint=CheckpointStrategy(
        ...         mode="interval",
        ...         interval_steps=5000,
        ...     ),
        ...     exclude_from_lookback=["1"],  # Don't review format-only stage
        ... )
    """

    name: str
    description: str
    stages: List[StageSpec]
    default_completion: CompletionCriteria
    default_checkpoint: CheckpointStrategy
    default_difficulty: float = DEFAULT_GENERATION_DIFFICULTY

    # Training mode
    mode: Literal["mixed", "sequential"] = "mixed"

    # Lookback exclusions (global - per-stage adds to this)
    exclude_from_lookback: List[str] = field(default_factory=list)

    # Training parameter overrides
    batch_size: Optional[int] = None
    learning_rate: Optional[float] = None
    eval_every: Optional[int] = None

    # WandB project override (None = use trainer default / CLI). CLI --wandb-project
    # still takes precedence; this lets a run config route to e.g. "MORPH-Math".
    wandb_project: Optional[str] = None

    # Resume behavior
    resume_from_stage: Optional[str] = None
    skip_completed: bool = True

    # Chain loading options
    epochs: int = 1                          # Times to repeat this config (1 = run once)
    next_config: Optional[str] = None        # Path/name of config to load after completion
    reset_state_each_epoch: bool = True      # Reset completion trackers between epochs
    carry_optimizer_state: bool = True       # Keep optimizer/scheduler state across epochs

    # Real stages trained before this config's first stage (a sliced run).
    trained_before: List[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Validate run configuration."""
        # Validate name
        if not isinstance(self.name, str):
            raise TypeError(f"name must be str, got {type(self.name).__name__}")
        if not self.name.strip():
            raise ValueError("name cannot be empty")

        # Validate description
        if not isinstance(self.description, str):
            raise TypeError(
                f"description must be str, got {type(self.description).__name__}"
            )
        if not self.description.strip():
            raise ValueError("description cannot be empty")

        # Validate stages
        if not isinstance(self.stages, list):
            raise TypeError(f"stages must be list, got {type(self.stages).__name__}")
        if not self.stages:
            raise ValueError("stages list cannot be empty")
        for i, stage in enumerate(self.stages):
            if not isinstance(stage, StageSpec):
                raise TypeError(
                    f"stages[{i}] must be StageSpec, got {type(stage).__name__}"
                )

        # Check for duplicate stage IDs
        stage_ids = [s.stage_id for s in self.stages]
        if len(stage_ids) != len(set(stage_ids)):
            seen = set()
            duplicates = []
            for sid in stage_ids:
                if sid in seen:
                    duplicates.append(sid)
                seen.add(sid)
            raise ValueError(f"Duplicate stage IDs: {duplicates}")

        # Validate default_completion
        if not isinstance(self.default_completion, CompletionCriteria):
            raise TypeError(
                f"default_completion must be CompletionCriteria, "
                f"got {type(self.default_completion).__name__}"
            )

        # Validate default_checkpoint
        if not isinstance(self.default_checkpoint, CheckpointStrategy):
            raise TypeError(
                f"default_checkpoint must be CheckpointStrategy, "
                f"got {type(self.default_checkpoint).__name__}"
            )

        # Validate default_difficulty
        if not isinstance(self.default_difficulty, (int, float)):
            raise TypeError(
                f"default_difficulty must be float, "
                f"got {type(self.default_difficulty).__name__}"
            )
        if not (0.0 <= self.default_difficulty <= 1.0):
            raise ValueError(
                f"default_difficulty must be in [0.0, 1.0], got {self.default_difficulty}"
            )
        self.default_difficulty = normalize_generation_difficulty(self.default_difficulty)

        # Validate optional training params
        if self.batch_size is not None:
            if not isinstance(self.batch_size, int):
                raise TypeError(
                    f"batch_size must be int, got {type(self.batch_size).__name__}"
                )
            if self.batch_size < 1:
                raise ValueError(f"batch_size must be >= 1, got {self.batch_size}")

        if self.learning_rate is not None:
            if not isinstance(self.learning_rate, (int, float)):
                raise TypeError(
                    f"learning_rate must be float, got {type(self.learning_rate).__name__}"
                )
            if self.learning_rate <= 0:
                raise ValueError(
                    f"learning_rate must be > 0, got {self.learning_rate}"
                )

        if self.eval_every is not None:
            if not isinstance(self.eval_every, int):
                raise TypeError(
                    f"eval_every must be int, got {type(self.eval_every).__name__}"
                )
            if self.eval_every < 1:
                raise ValueError(f"eval_every must be >= 1, got {self.eval_every}")

        # Validate resume_from_stage
        if self.resume_from_stage is not None:
            if not isinstance(self.resume_from_stage, str):
                raise TypeError(
                    f"resume_from_stage must be str, "
                    f"got {type(self.resume_from_stage).__name__}"
                )
            validate_stage_or_bundle_id(self.resume_from_stage)
            # Verify it's in our stages list
            if self.resume_from_stage not in stage_ids:
                raise ValueError(
                    f"resume_from_stage '{self.resume_from_stage}' not found in stages. "
                    f"Available: {stage_ids}"
                )

        # Validate skip_completed
        if not isinstance(self.skip_completed, bool):
            raise TypeError(
                f"skip_completed must be bool, got {type(self.skip_completed).__name__}"
            )

        # Validate mode
        valid_modes = ("mixed", "sequential")
        if self.mode not in valid_modes:
            raise ValueError(f"mode must be one of {valid_modes}, got {self.mode!r}")

        # Validate exclude_from_lookback
        if not isinstance(self.exclude_from_lookback, list):
            raise TypeError(
                f"exclude_from_lookback must be list, got {type(self.exclude_from_lookback).__name__}"
            )
        for excl_id in self.exclude_from_lookback:
            if not isinstance(excl_id, str):
                raise TypeError(
                    f"exclude_from_lookback entries must be str, got {type(excl_id).__name__}"
                )

        # Validate chain loading options
        if not isinstance(self.epochs, int):
            raise TypeError(f"epochs must be int, got {type(self.epochs).__name__}")
        if self.epochs < 1:
            raise ValueError(f"epochs must be >= 1, got {self.epochs}")

        if self.next_config is not None and not isinstance(self.next_config, str):
            raise TypeError(
                f"next_config must be str or None, got {type(self.next_config).__name__}"
            )

        if not isinstance(self.reset_state_each_epoch, bool):
            raise TypeError(
                f"reset_state_each_epoch must be bool, got {type(self.reset_state_each_epoch).__name__}"
            )

        if not isinstance(self.carry_optimizer_state, bool):
            raise TypeError(
                f"carry_optimizer_state must be bool, got {type(self.carry_optimizer_state).__name__}"
            )

        # Replay is of stages the run trained earlier: a replayed stage must be
        # sampled by a stage before the one replaying it (or trained before a
        # sliced config's first stage).
        self.trained_before = [str(stage) for stage in self.trained_before]
        first_seen: Dict[str, int] = {stage: -1 for stage in self.trained_before}
        for index, stage in enumerate(self.stages):
            if stage.mix is not None and stage.mix.replay_stages:
                later = [s for s in stage.mix.replay_stages if first_seen.get(s, index) >= index]
                if later:
                    raise ValueError(
                        f"stage {stage.stage_id} replays {len(later)} stage(s) no earlier "
                        f"stage of the run samples: {later[:12]}"
                    )
            for member in stage.sample_stages or [stage.stage_id]:
                first_seen.setdefault(str(member), index)

    # -------------------------------------------------------------------------
    # Stage Access Methods
    # -------------------------------------------------------------------------

    def get_stage(self, stage_id: str) -> StageSpec:
        """
        Get a stage specification by ID.

        Args:
            stage_id: Stage identifier to find

        Returns:
            StageSpec for the requested stage

        Raises:
            KeyError: If stage_id not found
        """
        for stage in self.stages:
            if stage.stage_id == stage_id:
                return stage
        raise KeyError(f"Stage not found: {stage_id}")

    def get_stage_completion(self, stage_id: str) -> CompletionCriteria:
        """
        Get effective completion criteria for a stage.

        Returns the stage's completion criteria if specified,
        otherwise returns the run's default_completion.

        Args:
            stage_id: Stage identifier

        Returns:
            CompletionCriteria to use for this stage
        """
        stage = self.get_stage(stage_id)
        return stage.completion if stage.completion is not None else self.default_completion

    def get_stage_checkpoint(self, stage_id: str) -> CheckpointStrategy:
        """
        Get effective checkpoint strategy for a stage.

        Returns the stage's checkpoint strategy if specified,
        otherwise returns the run's default_checkpoint.

        Args:
            stage_id: Stage identifier

        Returns:
            CheckpointStrategy to use for this stage
        """
        stage = self.get_stage(stage_id)
        return stage.checkpoint if stage.checkpoint is not None else self.default_checkpoint

    def get_stage_difficulty(self, stage_id: str) -> float:
        """
        Get effective difficulty for a stage.

        Args:
            stage_id: Stage identifier

        Returns:
            Difficulty value (0.0-1.0)
        """
        stage = self.get_stage(stage_id)
        legacy_value = stage.difficulty if stage.difficulty is not None else self.default_difficulty
        return normalize_generation_difficulty(legacy_value)

    def is_bundle(self, stage_id: str) -> bool:
        """Return True if the configured stage is a pseudo-substage bundle."""
        return self.get_stage(stage_id).is_bundle

    def get_sample_stages(self, stage_id: str) -> List[str]:
        """Get real substages used for training samples for a configured stage."""
        return list(self.get_stage(stage_id).sample_stages or [stage_id])

    def get_eval_stages(self, stage_id: str) -> List[str]:
        """Get real substages used for evaluation for a configured stage."""
        return list(self.get_stage(stage_id).eval_stages or [stage_id])

    def get_bundle_map(self) -> Dict[str, List[str]]:
        """Return bundle_id -> real sample substages for sampler expansion."""
        return {
            stage.stage_id: list(stage.sample_stages or [])
            for stage in self.stages
            if stage.is_bundle
        }

    @property
    def stage_ids(self) -> List[str]:
        """Get ordered list of stage IDs."""
        return [s.stage_id for s in self.stages]

    def phase_sample_stages(self, phase: str) -> List[str]:
        """Real stages sampled by the stages of ``phase``, in run order, once each."""
        seen: Dict[str, None] = {}
        for stage in self.stages:
            if stage.phase == phase:
                for member in stage.sample_stages or [stage.stage_id]:
                    seen.setdefault(str(member), None)
        return list(seen)

    def lookback_positions(self) -> tuple[Dict[str, int], Dict[str, int]]:
        """(run stage id -> index, real stage -> index of the first stage sampling it).

        The sampler's backward lookback may review a real stage only when the
        run schedules it before the current stage. Without this, lookback walks
        the stage registry and reviews stages the run never trains (sibling
        stages registered under an old band, for example).
        """
        run_positions = {stage.stage_id: index for index, stage in enumerate(self.stages)}
        first: Dict[str, int] = {stage: -1 for stage in self.trained_before}
        for index, stage in enumerate(self.stages):
            for member in stage.sample_stages or [stage.stage_id]:
                first.setdefault(str(member), index)
        return run_positions, first

    def get_stage_mixes(self) -> Dict[str, StageMix]:
        """stage_id -> StageMix for every stage that declares one."""
        return {stage.stage_id: stage.mix for stage in self.stages if stage.mix is not None}

    # -------------------------------------------------------------------------
    # Lookback Methods
    # -------------------------------------------------------------------------

    def get_lookback_exclusions(self) -> set[str]:
        """
        Get all stages excluded from lookback (global + per-stage).

        Combines the global exclude_from_lookback list with any
        per-stage exclusions.

        Returns:
            Set of stage IDs that should never be in review batches
        """
        excluded = set(self.exclude_from_lookback)
        for stage in self.stages:
            if stage.exclude_from_lookback:
                excluded.add(stage.stage_id)
        return excluded

    def get_lookback_stages(self, current_stage: str) -> List[str]:
        """
        Get stages available for lookback sampling.

        Returns stages that:
        1. Come before current_stage in the list
        2. Are not in the exclusion set

        Args:
            current_stage: The stage we're currently training

        Returns:
            List of stage IDs available for lookback/review sampling

        Example:
            >>> config.stage_ids
            ['2.1', '2.2', '2.3', '2.4', '2.5']
            >>> config.exclude_from_lookback
            ['2.2']
            >>> config.get_lookback_stages('2.4')
            ['2.1', '2.3']  # 2.2 excluded, 2.4+ not yet reached
        """
        excluded = self.get_lookback_exclusions()
        ids = self.stage_ids

        if current_stage not in ids:
            raise KeyError(f"Stage not found: {current_stage}")

        current_idx = ids.index(current_stage)
        return [
            sid for sid in ids[:current_idx]
            if sid not in excluded
        ]

    def get_next_stage(self, current_stage_id: str) -> Optional[str]:
        """
        Get the next stage ID after the current one.

        Args:
            current_stage_id: Current stage identifier

        Returns:
            Next stage ID, or None if at end
        """
        ids = self.stage_ids
        try:
            idx = ids.index(current_stage_id)
            if idx + 1 < len(ids):
                return ids[idx + 1]
            return None
        except ValueError:
            raise KeyError(f"Stage not found: {current_stage_id}")

    # -------------------------------------------------------------------------
    # Serialization
    # -------------------------------------------------------------------------

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for YAML serialization."""
        result: Dict[str, Any] = {
            "name": self.name,
            "description": self.description,
            "stages": [s.to_dict() for s in self.stages],
            "default_completion": self.default_completion.to_dict(),
            "default_checkpoint": self.default_checkpoint.to_dict(),
        }

        if self.default_difficulty != DEFAULT_GENERATION_DIFFICULTY:
            result["default_difficulty"] = self.default_difficulty

        if self.mode != "mixed":  # Only include if non-default
            result["mode"] = self.mode

        if self.exclude_from_lookback:  # Only include if non-empty
            result["exclude_from_lookback"] = self.exclude_from_lookback

        if self.batch_size is not None:
            result["batch_size"] = self.batch_size
        if self.learning_rate is not None:
            result["learning_rate"] = self.learning_rate
        if self.eval_every is not None:
            result["eval_every"] = self.eval_every
        if self.wandb_project is not None:
            result["wandb_project"] = self.wandb_project

        if self.resume_from_stage is not None:
            result["resume_from_stage"] = self.resume_from_stage
        if not self.skip_completed:
            result["skip_completed"] = False

        # Chain loading options (only include if non-default)
        if self.epochs != 1:
            result["epochs"] = self.epochs
        if self.next_config is not None:
            result["next_config"] = self.next_config
        if not self.reset_state_each_epoch:
            result["reset_state_each_epoch"] = False
        if not self.carry_optimizer_state:
            result["carry_optimizer_state"] = False
        if self.trained_before:
            result["trained_before"] = list(self.trained_before)

        return result

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "RunConfig":
        """Create from dictionary (YAML deserialization)."""
        data = data.copy()

        # Accept a nested `wandb: {project: ...}` mapping (matches the model-config
        # YAML convention) and flatten it to the `wandb_project` field.
        wandb_block = data.pop("wandb", None)
        if isinstance(wandb_block, dict) and wandb_block.get("project"):
            data.setdefault("wandb_project", wandb_block["project"])

        # Handle nested objects
        data["stages"] = [StageSpec.from_dict(s) for s in data["stages"]]
        data["default_completion"] = CompletionCriteria.from_dict(data["default_completion"])
        data["default_checkpoint"] = CheckpointStrategy.from_dict(data["default_checkpoint"])

        return cls(**data)

    @classmethod
    def from_yaml(cls, path: str | Path) -> "RunConfig":
        """
        Load RunConfig from a YAML file.

        Args:
            path: Path to YAML file

        Returns:
            RunConfig instance

        Raises:
            FileNotFoundError: If file doesn't exist
            yaml.YAMLError: If YAML is invalid
            ValueError/TypeError: If config is invalid
        """
        import yaml

        path = Path(path)
        with open(path, "r") as f:
            data = yaml.safe_load(f)

        return cls.from_dict(data)

    def to_yaml(self, path: str | Path) -> None:
        """
        Save RunConfig to a YAML file.

        Args:
            path: Path to write YAML file
        """
        import yaml

        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "w") as f:
            yaml.dump(
                self.to_dict(),
                f,
                default_flow_style=False,
                sort_keys=False,
                allow_unicode=True,
            )

    def __repr__(self) -> str:
        return (
            f"RunConfig(name={self.name!r}, "
            f"stages={len(self.stages)}, "
            f"default_completion={self.default_completion.mode})"
        )

    # -------------------------------------------------------------------------
    # Stage Slicing
    # -------------------------------------------------------------------------

    def slice_stages(
        self,
        start_stage: Optional[str] = None,
        end_stage: Optional[str] = None
    ) -> "RunConfig":
        """
        Return a new RunConfig with stages sliced to [start, end] inclusive.

        This enables quick iteration by selecting a subset of stages from
        the full config without modifying the YAML file. Used with CLI flags
        --start-stage and --end-stage.

        Args:
            start_stage: First stage to include (None = from beginning)
            end_stage: Last stage to include (None = to end)

        Returns:
            New RunConfig with truncated stages list

        Raises:
            ValueError: If stage not found or start comes after end

        Example:
            >>> full_config = RunConfig.from_yaml("stage2_full.yaml")
            >>> # Config has stages 2.1 through 2.32
            >>> sliced = full_config.slice_stages("2.5", "2.10")
            >>> sliced.stage_ids
            ['2.5', '2.6', '2.7', '2.8', '2.9', '2.10']
        """
        stage_ids = self.stage_ids

        # Find start index
        start_idx = 0
        if start_stage is not None:
            if start_stage not in stage_ids:
                raise ValueError(
                    f"--start-stage '{start_stage}' not in config. "
                    f"Available stages: {stage_ids}"
                )
            start_idx = stage_ids.index(start_stage)

        # Find end index (inclusive)
        end_idx = len(stage_ids)
        if end_stage is not None:
            if end_stage not in stage_ids:
                raise ValueError(
                    f"--end-stage '{end_stage}' not in config. "
                    f"Available stages: {stage_ids}"
                )
            end_idx = stage_ids.index(end_stage) + 1  # +1 for inclusive

        # Validate order
        if start_idx >= end_idx:
            raise ValueError(
                f"--start-stage '{start_stage}' must come before "
                f"--end-stage '{end_stage}' in the config"
            )

        # Create sliced copy
        sliced_stages = self.stages[start_idx:end_idx]

        # Update name to reflect slice
        slice_name = f"{self.name}"
        if start_stage or end_stage:
            slice_name += f"[{start_stage or 'start'}:{end_stage or 'end'}]"

        # Real stages the dropped head trained: a later stage may replay them,
        # and backward lookback may review them.
        trained_before = list(self.trained_before)
        seen = set(trained_before)
        for stage in self.stages[:start_idx]:
            for member in stage.sample_stages or [stage.stage_id]:
                if str(member) not in seen:
                    seen.add(str(member))
                    trained_before.append(str(member))

        # Filter exclude_from_lookback to only include stages in the slice
        sliced_stage_ids = {s.stage_id for s in sliced_stages}
        filtered_exclusions = [
            excl for excl in self.exclude_from_lookback
            if excl in sliced_stage_ids
        ]

        return RunConfig(
            name=slice_name,
            description=self.description,
            stages=sliced_stages,
            default_completion=self.default_completion,
            default_checkpoint=self.default_checkpoint,
            default_difficulty=self.default_difficulty,
            mode=self.mode,
            exclude_from_lookback=filtered_exclusions,
            batch_size=self.batch_size,
            learning_rate=self.learning_rate,
            eval_every=self.eval_every,
            wandb_project=self.wandb_project,
            resume_from_stage=None,  # Reset - doesn't apply to sliced config
            skip_completed=self.skip_completed,
            trained_before=trained_before,
        )
