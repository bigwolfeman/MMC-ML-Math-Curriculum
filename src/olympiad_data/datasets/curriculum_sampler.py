"""
CurriculumSampler - Shard-backed 70-30-0 curriculum sampling.

This module provides CurriculumSampler, the main interface for training
data sampling. It integrates ShardManager with curriculum logic to
provide efficient mixing across pre-generated shards.

Default mixing: 70-30-0 (no preview). Pass --preview flag to use 70-20-10.

The sampler eliminates the CPU bottleneck by pulling from RAM-cached
shards rather than generating problems on-the-fly.

Architecture:
    ┌─────────────────────────────────────────────────────────┐
    │              CurriculumSampler                           │
    │  - 70% samples from current stage shard                 │
    │  - 30% samples from review stage shards (default)       │
    │  - 0% samples from preview stage shard (default)        │
    └─────────────────────────────────────────────────────────┘
            │ Pulls from RAM-cached shards
            ↓
    ┌─────────────────────────────────────────────────────────┐
    │                   ShardManager                           │
    │  Stage 1 │ Stage 2 │ Stage 3 │ ... │ Stage 11           │
    └─────────────────────────────────────────────────────────┘

Example:
    >>> from olympiad_data.datasets import CurriculumSampler, ShardManager
    >>> manager = ShardManager(tokenizer, spinner, formatter)
    >>> sampler = CurriculumSampler(manager, current_stage=1)
    >>> sampler.warmup()
    >>> for step in range(1000):
    ...     batch = sampler.get_batch(32)
    ...     # Train on batch
    ...     accuracy = evaluate(batch)
    ...     sampler.record_accuracy(accuracy)
"""

from __future__ import annotations

import logging
import math
import random
import time
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Any, Callable, Dict, List, Optional, Tuple, Union, TYPE_CHECKING

import torch

from olympiad_data.datasets.batching import (
    DynamicBatchingConfig,
    WindowedTokenBudgetBatcher,
    collate_records,
)
from olympiad_data.datasets.nlp_source import NLP_STAGE
from olympiad_data.datasets.tool_variants import (
    CHANNEL_DSL,
    MISSING_STAGE_POLICIES,
    tool_fraction,
)
from olympiad_data.runs.schema import StageMix

from olympiad_data.core.constants import (
    DEFAULT_GENERATION_DIFFICULTY,
    normalize_generation_difficulty,
)

if TYPE_CHECKING:
    from .shard_manager import ShardManager
    from olympiad_data.curriculum import CurriculumState

from olympiad_data.curriculum.stages import (
    get_substages,
    has_substages,
    is_substage,
    get_next_substage,
    get_parent_stage,
    get_stage_config,
    MAX_STAGE,
)

# Type alias for stage identifiers (int for legacy, str for sub-stages like "2a")
StageId = Union[int, str]


def _get_stage_order(stage: StageId) -> int:
    """Convert stage to numeric order value for comparisons.

    Integer stages map to multiples of 100 (e.g., stage 2 = 200).
    Substages use parent*100 + letter offset (e.g., "2a" = 201, "3g" = 307).
    """
    if isinstance(stage, int):
        return stage * 100
    if is_substage(stage):
        parent = get_parent_stage(stage)
        if parent is None:
            return 0
        # Extract letter suffix and convert to offset
        suffix = stage[len(str(parent)):]  # "2a" -> "a", "3b" -> "b"
        offset = ord(suffix) - ord('a') + 1  # a=1, b=2, etc.
        return parent * 100 + offset  # "2a" = 201, "3g" = 307
    return 0


def _stage_to_numeric(stage: StageId) -> float:
    """Convert stage to numeric value for comparisons.

    Integer stages map directly. String sub-stages map to parent + fraction:
    - "2a" -> 2.01, "2b" -> 2.02, etc. (letter suffix)
    - "3.1" -> 3.1, "3.1.1" -> 3.101, "2.15" -> 2.15, "3.10.2" -> 3.102 (dotted notation)
    """
    if isinstance(stage, int):
        return float(stage)
    if isinstance(stage, str):
        if is_substage(stage):
            parent = get_parent_stage(stage)
            if parent is not None:
                # Handle special substage formats like "overfit-2a", "overfit-0"
                if stage.startswith("overfit"):
                    # Overfit stages sort after their parent stage
                    # "overfit-0" = 0.99, "overfit-2" = 2.98, "overfit-2a" = 2.99
                    if stage.endswith("a"):
                        return parent + 0.99
                    return parent + 0.98
                # Check for dotted notation: "3.1", "3.1.1", "2.15", "3.10.2"
                if "." in stage:
                    parts = stage.split(".")
                    try:
                        # First part is the parent stage
                        base = float(parts[0])
                        if len(parts) == 2:
                            # "3.1" -> 3.01, "2.15" -> 2.15, "3.10" -> 3.10
                            return base + float(parts[1]) / 100.0
                        elif len(parts) >= 3:
                            # "3.1.1" -> 3.0101, "3.10.2" -> 3.1002
                            # Substage/100 + sub-substage/10000 ensures values stay < parent+1
                            substage = float(parts[1])
                            subsubstage = float(parts[2])
                            return base + substage / 100.0 + subsubstage / 10000.0
                    except (ValueError, IndexError):
                        pass
                # Standard letter substages: "2a" -> "a", "3b" -> "b"
                suffix = stage[len(str(parent)):]
                if len(suffix) == 1 and suffix.isalpha():
                    offset = ord(suffix) - ord('a') + 1  # a=1, b=2, etc.
                    return parent + (offset * 0.01)  # "2a" = 2.01, "3g" = 3.07
        # Try parsing as int string
        try:
            return float(int(stage))
        except ValueError:
            pass
    return 1.0  # Fallback


def _stage_greater_than(stage: StageId, value: int) -> bool:
    """Check if stage is greater than an integer value."""
    return _stage_to_numeric(stage) > value


def _stage_less_than(stage: StageId, value: int) -> bool:
    """Check if stage is less than an integer value."""
    return _stage_to_numeric(stage) < value


def _stage_ge(stage: StageId, value: int) -> bool:
    """Check if stage is >= an integer value."""
    return _stage_to_numeric(stage) >= value


def _stage_le(stage: StageId, value: int) -> bool:
    """Check if stage is <= an integer value."""
    return _stage_to_numeric(stage) <= value


def _should_include_in_review(stage_id: StageId) -> bool:
    """Check if a stage should be included in review/lookback.

    Excludes stages with exclude_from_review=True (e.g., overfit stages).
    """
    try:
        config = get_stage_config(stage_id)
        return not getattr(config, 'exclude_from_review', False)
    except (KeyError, AttributeError):
        return True  # Include by default if we can't check


def _get_previous_stages(current: StageId) -> List[StageId]:
    """Get all stages before the current one.

    Handles any substage by using the stages.py helper functions.
    Excludes stages marked with exclude_from_review=True.
    """
    stages: List[StageId] = []

    if is_substage(current):
        parent = get_parent_stage(current)
        if parent is None:
            return stages

        # Add all integer stages before the parent stage
        for s in range(1, parent):
            # Add the integer stage if it has no substages
            if not has_substages(s):
                if _should_include_in_review(s):
                    stages.append(s)
            else:
                # Add all substages of this stage (excluding overfit stages)
                for sub in get_substages(s):
                    if _should_include_in_review(sub):
                        stages.append(sub)

        # Add substages of the parent stage that come before current
        parent_substages = get_substages(parent)
        if current in parent_substages:
            idx = parent_substages.index(current)
            for sub in parent_substages[:idx]:
                if _should_include_in_review(sub):
                    stages.append(sub)

    elif isinstance(current, int):
        for s in range(1, current):
            # Add the integer stage if it has no substages
            if not has_substages(s):
                if _should_include_in_review(s):
                    stages.append(s)
            else:
                # Add all substages of this stage (excluding overfit stages)
                for sub in get_substages(s):
                    if _should_include_in_review(sub):
                        stages.append(sub)

    return stages


def _get_all_review_stages(current: StageId) -> List[StageId]:
    """Every live stage except `current` -- lookback that runs FORWARD too.

    `_get_previous_stages` is strictly backward: `range(1, parent)` plus the
    parent's substages that precede `current`. That is right for a first pass
    through the curriculum, where a later stage has not been taught yet and
    reviewing it would be teaching it out of order.

    It is WRONG for a repair pass. Once the schedule has been run to completion
    (band 84, 2026-07-31) the model has seen everything, and a re-run that only
    revisits the ~470 substages whose generators changed still needs the other
    ~630 in review -- including the ones numerically AHEAD of wherever the
    repair schedule currently sits. Retraining 24.3.3 while 80.1 silently drops
    out of the review pool is how the repair pass causes the forgetting it was
    meant to avoid.

    Enabled by `SamplerConfig.lookback_all_stages`. Off by default, so a
    first-pass run keeps the ordered behaviour.
    """
    stages: List[StageId] = []
    for s in range(1, MAX_STAGE + 1):
        if not has_substages(s):
            if s != current and _should_include_in_review(s):
                stages.append(s)
            continue
        for sub in get_substages(s):
            if sub != current and _should_include_in_review(sub):
                stages.append(sub)
    return stages


def _get_next_stage(current: StageId) -> StageId:
    """Get the next stage after the current one.

    Progression rules:
    - Integer stages with substages: stage N -> first substage (e.g., 1 -> "2a" if stage 2 has substages)
    - Substages: current -> next substage, or next integer if at end
    - Integer stages without substages: N -> N+1
    """
    if isinstance(current, int):
        next_int = current + 1
        # Check if next integer stage has substages
        if has_substages(next_int):
            substages = get_substages(next_int)
            if substages:
                return substages[0]  # e.g., stage 1 -> "2a"
        return next_int

    if is_substage(current):
        parent = get_parent_stage(current)
        if parent is None:
            return current

        # Try to get next substage within same parent
        next_sub = get_next_substage(current)
        if next_sub is not None:
            # Verify next substage has same parent (not jumping to different stage)
            next_parent = get_parent_stage(next_sub)
            if next_parent == parent:
                return next_sub

        # At end of substages for this parent, go to next integer stage
        next_int = parent + 1
        # Check if next integer stage has substages
        if has_substages(next_int):
            substages = get_substages(next_int)
            if substages:
                return substages[0]
        return next_int

    return current


__all__ = [
    "CurriculumSampler",
    "SamplerConfig",
    "SamplerBatch",
    "StageId",
]


logger = logging.getLogger(__name__)


@dataclass
class SamplerConfig:
    """
    Configuration for curriculum sampling.

    Attributes:
        current_weight: Weight for current stage (default 0.70)
        review_weight: Weight for review/lookback stages (default 0.30)
        preview_weight: Weight for preview stage (default 0.0, disabled)
        disable_preview: If True, disable lookahead (default True, 70-30-0 mixing)
        adaptive_weights: Adjust weights based on accuracy
        graduation_threshold: Accuracy threshold for advancement
        regression_threshold: Accuracy threshold for regression
        min_samples_for_graduation: Minimum samples before graduation
        difficulty: Base difficulty level
        excluded_lookback_stages: Stages to exclude from lookback (e.g., {"1", "2a"})
        lookback_weight_enabled: If True, weak previous stages receive bounded
            upweighting inside the review/lookback bucket only. Default False.
        lookback_weight_target_accuracy: Accuracy target used to compute a deficit.
        lookback_weight_min_observations: Minimum per-stage observations before
            adaptive lookback weighting is trusted for that stage.
        lookback_weight_max_multiplier: Hard cap on per-stage lookback multiplier.
        lookback_weight_gain: Linear gain applied to the accuracy deficit before
            clamping. Kept small so remedial lookback cannot dominate the mix.
        nlp_source: Optional NLPCorpusSource for continue-pretrain / forgetting probes.
            When set (and nlp_weight > 0), a fraction of each batch is drawn from
            this general-text corpus instead of the math curriculum. Default None
            (pure-math, unchanged behavior).
        nlp_weight: Fraction of samples drawn from nlp_source (0..1). The remaining
            (1 - nlp_weight) mass keeps the current/review/preview math split. For a
            math "look-back" concentration of X%, set nlp_weight = 1 - X. Default 0.0.
        auxiliary_source: Named pretokenized mixture used by the production joint
            curriculum. Unlike the legacy single-corpus NLP path, every emitted
            sample retains its configured source name and role.
        auxiliary_weight: Fixed top-level mass assigned to auxiliary_source before
            current/review/preview selection inside the Olympiad branch.
        background_warmup_review_limit: Number of non-priority review/preview shards
            queued during sampler warmup. Keep this bounded so startup cannot flood
            CPU tokenization and starve the live training loop.
    """
    current_weight: float = 0.70
    review_weight: float = 0.30
    preview_weight: float = 0.0
    disable_preview: bool = True  # Default: disabled (70-30-0). Set False to use 70-20-10
    adaptive_weights: bool = True
    graduation_threshold: float = 0.98
    regression_threshold: float = 0.85
    min_samples_for_graduation: int = 1000
    difficulty: float = DEFAULT_GENERATION_DIFFICULTY
    excluded_lookback_stages: frozenset = field(default_factory=frozenset)
    # Draw review from the WHOLE curriculum, not just stages before `current`.
    # For a repair re-run over an already-completed schedule -- see
    # `_get_all_review_stages`. Off by default; a first pass must stay ordered.
    lookback_all_stages: bool = False
    lookback_weight_enabled: bool = False
    lookback_weight_target_accuracy: float = 0.95
    lookback_weight_min_observations: int = 6
    lookback_weight_max_multiplier: float = 2.0
    lookback_weight_gain: float = 2.0
    nlp_source: Optional[Any] = None
    nlp_weight: float = 0.0
    auxiliary_source: Optional[Any] = None
    auxiliary_weight: float = 0.0
    stage1_stage_id: str | None = None
    stage1_auxiliary_weight: float | None = None
    post_stage1_auxiliary_weight: float | None = None
    hierarchical_bundle_ids: frozenset[str] = field(default_factory=frozenset)
    stage1_auxiliary_profile: Optional[Dict[str, float]] = None
    post_stage1_auxiliary_profile: Optional[Dict[str, float]] = None
    background_warmup_review_limit: int = 4
    # Token-budget batching for training batches (see datasets/batching.py).
    # Disabled by default: next_training_batch() is then get_batch().
    dynamic_batching: DynamicBatchingConfig = field(default_factory=DynamicBatchingConfig)
    # Tool variants (Spec 02 §7.1.3, datasets/tool_variants.py). With fraction
    # 0 (default) nothing below changes a draw. With fraction f > 0, exactly
    # floor(f * n) of the first n current-slice draws of each stage are rows of
    # `tool_pool` (a ToolRecordPool), so the DSL share never falls below 1 - f.
    tool_variant_fraction: float = 0.0
    tool_pool: Optional[Any] = None
    tool_variant_missing_stage: str = "error"
    # Per-stage batch composition (runs.schema.StageMix), keyed by run-config
    # stage id. A stage in this map ignores the weights above: it draws
    # web_text_pct from the external source, new_pct from its own members
    # (tool_fraction of them tool rows) and replay_pct uniformly from
    # mix.replay_stages as DSL rows. Empty: nothing changes.
    stage_mixes: Dict[str, StageMix] = field(default_factory=dict)
    # RunConfig.lookback_positions(): backward lookback of an unmixed stage
    # keeps only real stages the run schedules BEFORE the current stage. Empty
    # (no run config): lookback is the registry walk alone, as before.
    run_stage_positions: Dict[str, int] = field(default_factory=dict)
    member_first_positions: Dict[str, int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Preserve legacy difficulty config while freezing runtime value."""
        self.difficulty = normalize_generation_difficulty(self.difficulty)
        self.lookback_weight_target_accuracy = min(
            1.0,
            max(0.0, float(self.lookback_weight_target_accuracy)),
        )
        self.lookback_weight_min_observations = max(
            1,
            int(self.lookback_weight_min_observations),
        )
        self.lookback_weight_max_multiplier = max(
            1.0,
            float(self.lookback_weight_max_multiplier),
        )
        self.lookback_weight_gain = max(0.0, float(self.lookback_weight_gain))
        self.background_warmup_review_limit = max(
            0,
            int(self.background_warmup_review_limit),
        )
        self.nlp_weight = float(self.nlp_weight)
        self.auxiliary_weight = float(self.auxiliary_weight)
        if not 0.0 <= self.nlp_weight <= 1.0:
            raise ValueError(f"nlp_weight must be in [0,1], got {self.nlp_weight}")
        if not 0.0 <= self.auxiliary_weight <= 1.0:
            raise ValueError(
                f"auxiliary_weight must be in [0,1], got {self.auxiliary_weight}"
            )
        if self.auxiliary_source is not None and self.nlp_source is not None:
            raise ValueError("configure auxiliary_source or legacy nlp_source, not both")
        self.tool_variant_fraction = float(self.tool_variant_fraction)
        if not 0.0 <= self.tool_variant_fraction < 1.0:
            raise ValueError(
                f"tool_variant_fraction must be in [0,1), got {self.tool_variant_fraction}"
            )
        self.stage_mixes = {str(k): v for k, v in dict(self.stage_mixes).items()}
        for stage_id, mix in self.stage_mixes.items():
            if not isinstance(mix, StageMix):
                raise TypeError(f"stage_mixes[{stage_id!r}] must be StageMix, got {type(mix).__name__}")
        mixed_tool = any(mix.tool_fraction > 0.0 for mix in self.stage_mixes.values())
        mixed_web = any(mix.web_text_pct > 0.0 for mix in self.stage_mixes.values())
        if (self.tool_variant_fraction > 0.0 or mixed_tool) and self.tool_pool is None:
            raise ValueError(
                f"tool_variant_fraction={self.tool_variant_fraction} or a stage mix "
                "with tool_fraction > 0 needs a tool_pool"
            )
        if self.tool_variant_fraction == 0.0 and not mixed_tool and self.tool_pool is not None:
            raise ValueError("tool_pool is set but tool_variant_fraction is 0 and no stage mix draws tool rows")
        if mixed_web and self.auxiliary_source is None and self.nlp_source is None:
            raise ValueError("a stage mix with web_text_pct > 0 needs an auxiliary_source")
        if self.tool_variant_missing_stage not in MISSING_STAGE_POLICIES:
            raise ValueError(
                f"tool_variant_missing_stage must be one of {MISSING_STAGE_POLICIES}, "
                f"got {self.tool_variant_missing_stage!r}"
            )
        for field_name in ("stage1_auxiliary_weight", "post_stage1_auxiliary_weight"):
            value = getattr(self, field_name)
            if value is not None and not 0.0 <= float(value) <= 1.0:
                raise ValueError(f"{field_name} must be in [0,1], got {value}")


@dataclass
class SamplerBatch:
    """
    A batch of samples from the curriculum sampler.

    Attributes:
        input_ids: Token IDs [batch_size, seq_len]
        attention_mask: Attention masks [batch_size, seq_len]
        labels: Training labels [batch_size, seq_len]
        stages: Stage for each sample (int or string sub-stage)
        problem_types: Problem type for each sample
        current_count: Number from current stage
        review_count: Number from review stages
        preview_count: Number from preview stage
    """
    input_ids: torch.Tensor
    attention_mask: torch.Tensor
    labels: torch.Tensor
    stages: List[Union[int, str]]  # Support both int and string sub-stages
    problem_types: List[str]
    current_count: int
    review_count: int
    preview_count: int
    nlp_count: int = 0  # samples drawn from an NLP corpus (continue-pretrain phase)
    auxiliary_count: int = 0
    source_names: List[str] = field(default_factory=list)
    source_roles: List[str] = field(default_factory=list)
    # Backward loss scale from token-budget batching; None for fixed batches.
    loss_scale: Optional[float] = None
    # Per-row channel, bool [B] (True = tool row). None when tool variants are
    # off, so the default batch is exactly what it was before they existed.
    tool_rows: Optional[torch.Tensor] = None
    tool_count: int = 0
    # bool [B, T]: the tokens of each row's boxed answer content. Set only by
    # the think_boxed record format (answer span by character offsets); None
    # in the <|A|> formats, whose weighter finds the span from the tag ids.
    answer_mask: Optional[torch.Tensor] = None

    @property
    def batch_size(self) -> int:
        """Number of samples in batch."""
        return self.input_ids.size(0)

    def to(self, device: torch.device) -> "SamplerBatch":
        """Move tensors to device."""
        return SamplerBatch(
            input_ids=self.input_ids.to(device),
            attention_mask=self.attention_mask.to(device),
            labels=self.labels.to(device),
            stages=self.stages,
            problem_types=self.problem_types,
            current_count=self.current_count,
            review_count=self.review_count,
            preview_count=self.preview_count,
            nlp_count=self.nlp_count,
            auxiliary_count=self.auxiliary_count,
            source_names=list(self.source_names),
            source_roles=list(self.source_roles),
            loss_scale=self.loss_scale,
            tool_rows=None if self.tool_rows is None else self.tool_rows.to(device),
            tool_count=self.tool_count,
            answer_mask=None if self.answer_mask is None else self.answer_mask.to(device),
        )

    def pin_memory(self) -> "SamplerBatch":
        """Pin tensors in memory for faster GPU transfer."""
        return SamplerBatch(
            input_ids=self.input_ids.pin_memory(),
            attention_mask=self.attention_mask.pin_memory(),
            labels=self.labels.pin_memory(),
            stages=self.stages,
            problem_types=self.problem_types,
            current_count=self.current_count,
            review_count=self.review_count,
            preview_count=self.preview_count,
            nlp_count=self.nlp_count,
            auxiliary_count=self.auxiliary_count,
            source_names=list(self.source_names),
            source_roles=list(self.source_roles),
            loss_scale=self.loss_scale,
            tool_rows=None if self.tool_rows is None else self.tool_rows.pin_memory(),
            tool_count=self.tool_count,
            answer_mask=None if self.answer_mask is None else self.answer_mask.pin_memory(),
        )


def _strip_shard_padding(record: Dict[str, Any]) -> Dict[str, Any]:
    """Cut a right-padded shard row back to its content length (CPU tensors)."""
    content_len = int(record["attention_mask"].sum().item())
    if content_len < record["input_ids"].shape[0]:
        record["input_ids"] = record["input_ids"][:content_len]
        record["attention_mask"] = record["attention_mask"][:content_len]
        record["labels"] = record["labels"][:content_len]
        if "answer_mask" in record:
            record["answer_mask"] = record["answer_mask"][:content_len]
    return record


class CurriculumSampler:
    """
    Shard-backed curriculum sampler with 70-30-0 mixing (default).

    CurriculumSampler is the main interface for training data sampling.
    It pulls samples from ShardManager shards according to the curriculum
    mixing strategy:

    - 70% current: Problems at current curriculum stage
    - 30% review: Problems from previously mastered stages (default)
    - 0% preview: Problems from the next stage (disabled by default)

    The sampler tracks accuracy per stage and handles automatic
    graduation and regression based on performance.

    Attributes:
        shard_manager: ShardManager for sample retrieval
        current_stage: Current focus stage (1-11)
        config: SamplerConfig with mixing weights
        curriculum_state: Optional CurriculumState for full tracking

    Example:
        >>> sampler = CurriculumSampler(
        ...     shard_manager=manager,
        ...     current_stage=1,
        ... )
        >>> sampler.warmup()
        >>> batch = sampler.get_batch(32)
        >>> print(f"Current: {batch.current_count}, Review: {batch.review_count}")
    """

    def __init__(
        self,
        shard_manager: "ShardManager",
        current_stage: StageId = 1,
        config: Optional[SamplerConfig] = None,
        curriculum_state: Optional["CurriculumState"] = None,
        bundle_stage_map: Optional[Dict[str, List[str]]] = None,
        seed: Optional[int] = None,
    ):
        """
        Initialize CurriculumSampler.

        Args:
            shard_manager: ShardManager instance for sample retrieval
            current_stage: Initial curriculum stage (1-11 or "2a"-"2i" for sub-stages)
            config: SamplerConfig for tuning
            curriculum_state: Optional CurriculumState for full tracking
            bundle_stage_map: Optional mapping from bundle stage IDs to real substages
            seed: Random seed for reproducibility
        """
        self.shard_manager = shard_manager
        # Handle both int and string stages
        if isinstance(current_stage, int):
            self._current_stage: StageId = max(1, min(11, current_stage))
        else:
            self._current_stage = current_stage  # String sub-stage like "2a"
        self.config = config or SamplerConfig()
        self.curriculum_state = curriculum_state
        self.bundle_stage_map = {
            str(stage_id): list(member_stages)
            for stage_id, member_stages in (bundle_stage_map or {}).items()
        }
        for stage_id, mix in self.config.stage_mixes.items():
            if mix.member_groups is None:
                continue
            members = sorted(str(m) for m in self.bundle_stage_map.get(stage_id, [stage_id]))
            grouped = sorted(m for group in mix.member_groups for m in group)
            if grouped != members:
                raise ValueError(
                    f"stage_mixes[{stage_id!r}].member_groups must partition the stage's "
                    f"members {members}, got {mix.member_groups}"
                )
        self._rng = random.Random(seed)
        self._batcher_seed = seed

        # Fixed top-level non-Olympiad allocation. The named auxiliary path is
        # production; nlp_source/nlp_weight remains a backward-compatible probe.
        if self.config.auxiliary_source is not None:
            self._external_source = self.config.auxiliary_source
            self._external_weight = self.config.auxiliary_weight
            self._external_category = "auxiliary"
        else:
            self._external_source = self.config.nlp_source
            self._external_weight = self.config.nlp_weight
            self._external_category = "nlp"
        self._set_external_weight_for_stage(self._current_stage)
        self._nlp_active = self._external_source is not None and self._external_weight > 0.0

        # Accuracy tracking (simple rolling window) - supports both int and str keys
        self._accuracy_window: Dict[StageId, List[float]] = {}
        self._window_size = 100

        # Sample counts - supports both int and str keys
        self._total_samples = 0
        self._samples_per_stage: Dict[StageId, int] = {}

        # Effective weights (may be adjusted)
        self._effective_weights = self._calculate_weights()

        # Token-budget batcher: None keeps fixed-size training batches.
        self._batcher: Optional[WindowedTokenBudgetBatcher] = (
            WindowedTokenBudgetBatcher(self.config.dynamic_batching, seed=seed)
            if self.config.dynamic_batching.enabled
            else None
        )

        # Tool variants. Off (fraction 0) touches no RNG and adds no record
        # key, batch field or state key. On, the row choice uses its own RNG
        # stream, so the sampler's category/stage draws stay the ones a
        # DSL-only run makes; the quota per stage is exact arithmetic.
        self._tool_pool = self.config.tool_pool
        self._tool_active = self._tool_pool is not None
        # think_boxed record format: records carry answer_mask and batches
        # gain an answer_mask field. Read from the shard manager's formatter so
        # the sampler and the shards cannot disagree.
        self._answer_spans = (
            getattr(getattr(shard_manager, "formatter", None), "record_format", None) is not None
        )
        self._tool_fraction = tool_fraction(self.config.tool_variant_fraction)
        self._tool_rng = random.Random(f"tool-variants:{seed}")
        # member stage -> [current-slice draws, tool rows among them]
        self._tool_quota: Dict[str, List[int]] = {}
        # member stage -> current-slice draws that had no admitted row (report policy)
        self._tool_missing: Dict[str, int] = {}
        self._tool_checked_stages: set = set()

        logger.debug(
            f"CurriculumSampler initialized: stage={self._current_stage}, "
            f"weights={self.config.current_weight:.0%}/{self.config.review_weight:.0%}/{self.config.preview_weight:.0%}"
        )

    @property
    def current_stage(self) -> StageId:
        """Get current curriculum stage (int or string sub-stage)."""
        if self.curriculum_state:
            return self.curriculum_state.current_stage
        return self._current_stage

    @current_stage.setter
    def current_stage(self, value: StageId) -> None:
        """Set current stage (int or string sub-stage)."""
        if isinstance(value, int):
            value = max(1, min(11, value))
        self._current_stage = value
        if self.curriculum_state:
            self.curriculum_state.current_stage = value
        self._set_external_weight_for_stage(value)
        self._nlp_active = self._external_source is not None and self._external_weight > 0.0
        self._effective_weights = self._calculate_weights()

    def _stage_mix(self, stage: Optional[StageId] = None) -> Optional[StageMix]:
        """The StageMix of ``stage`` (default: the current stage), or None."""
        key = str(self.current_stage if stage is None else stage)
        return self.config.stage_mixes.get(key)

    def _run_scheduled_before(self, stages: List[StageId]) -> List[StageId]:
        """``stages`` the run schedules before the current stage (see SamplerConfig)."""
        position = self.config.run_stage_positions.get(str(self.current_stage))
        if position is None:
            return stages
        first = self.config.member_first_positions
        return [s for s in stages if first.get(str(s), position) < position]

    def _set_external_weight_for_stage(self, stage: StageId) -> None:
        mix = self.config.stage_mixes.get(str(stage))
        if mix is not None and self._external_source is not None:
            # A mixed stage owns its web-text share; the child profile is the
            # post-Stage-1 one.
            self._external_weight = mix.web_text_pct
            profile = self.config.post_stage1_auxiliary_profile
            if profile is not None and self.config.auxiliary_source is not None:
                self._external_source.set_weights(profile)
            return
        if self.config.auxiliary_source is None:
            return
        if (
            self.config.stage1_stage_id is not None
            and str(stage) == self.config.stage1_stage_id
            and self.config.stage1_auxiliary_weight is not None
        ):
            self._external_weight = float(self.config.stage1_auxiliary_weight)
            profile = self.config.stage1_auxiliary_profile
        elif self.config.post_stage1_auxiliary_weight is not None:
            self._external_weight = float(self.config.post_stage1_auxiliary_weight)
            profile = self.config.post_stage1_auxiliary_profile
        else:
            profile = None
        if profile is not None:
            if not hasattr(self._external_source, "set_weights"):
                raise TypeError("stage-dependent auxiliary profile requires source.set_weights()")
            self._external_source.set_weights(profile)

    def warmup(self, extra_stages: Optional[List[StageId]] = None) -> None:
        """
        Pre-generate shards for training.

        Priority shards (current stage) are generated synchronously.
        Review and preview shards are generated in background threads
        so training can start immediately.

        Args:
            extra_stages: Additional stages to pre-generate
        """
        # A fully precomputed Stage 1 mixture deliberately owns 100% of the
        # batch. Do not expand its all-curriculum pseudo-stage into hundreds of
        # 10k-item RAM shards that cannot be sampled in this phase anyway.
        if self._nlp_active and self._external_weight >= 1.0 and not extra_stages:
            logger.debug("No formal shard warmup needed (external mixture owns 100%% of batch)")
            return

        stages = self._expand_stage_list(self._get_required_stages())
        if extra_stages:
            # Merge, avoiding duplicates
            existing = {str(s) for s in stages}
            for s in extra_stages:
                for expanded in self._expand_stage_for_sampling(s):
                    if str(expanded) not in existing:
                        stages.append(expanded)
                        existing.add(str(expanded))
        # Sort by numeric value
        stages.sort(key=lambda s: _stage_to_numeric(s))

        # Filter out stages that use fixed datasets (don't need warmup)
        from olympiad_data.curriculum.fixed_dataset import get_fixed_dataset
        stages_needing_warmup = [s for s in stages if get_fixed_dataset(str(s)) is None]

        if stages_needing_warmup:
            # Only the current stage needs to be ready before training starts
            # Review/preview shards generate in a bounded background window. A full
            # previous-stage backlog can saturate CPU tokenization and leave the GPU
            # waiting for batches.
            mix = self._stage_mix()
            # A tool-only stage trains no DSL row of its members: no priority shard.
            priority = (
                []
                if mix is not None and mix.tool_fraction >= 1.0
                else self._expand_stage_for_sampling(self.current_stage)
            )
            warmup_stages = self._bounded_warmup_stages(
                stages_needing_warmup,
                priority,
            )
            logger.debug(
                "Stage %s shard plan: current=%d, background<=%d",
                self.current_stage,
                len(priority),
                len(warmup_stages) - len(priority),
            )
            self.shard_manager.warmup(
                warmup_stages,
                difficulty=self.config.difficulty,
                priority_stages=priority,
            )
        else:
            logger.debug("No warmup needed (using fixed datasets)")

    def _bounded_warmup_stages(
        self,
        stages: List[StageId],
        priority: List[StageId],
    ) -> List[StageId]:
        """Return priority shards plus a small recent background lookback window."""
        priority_keys = {str(stage) for stage in priority}
        selected: List[StageId] = []
        selected_keys = set()

        for stage in priority:
            key = str(stage)
            if key not in selected_keys:
                selected.append(stage)
                selected_keys.add(key)

        limit = self.config.background_warmup_review_limit
        mix = self._stage_mix()
        if mix is not None and mix.replay_stages:
            # A mixed stage replays exactly its window: queue all of it, so
            # the shards warm in the background instead of one by one on draw.
            limit = max(limit, len(mix.replay_stages))
        if limit <= 0:
            return selected

        background = [
            stage
            for stage in stages
            if str(stage) not in priority_keys
        ]
        background.sort(key=lambda stage: _stage_to_numeric(stage), reverse=True)

        for stage in background[:limit]:
            key = str(stage)
            if key not in selected_keys:
                selected.append(stage)
                selected_keys.add(key)

        return selected

    def _get_required_stages(self) -> List[StageId]:
        """Get list of stages needed for current curriculum position."""
        mix = self._stage_mix()
        if mix is not None:
            # A mixed stage reviews its replay pool, nothing else. A tool-only
            # stage draws no DSL row of its members, so their shards are not
            # generated (its DSL eval batches use generate_evaluation_batch).
            stages: List[StageId] = [] if mix.tool_fraction >= 1.0 else [self.current_stage]
            stages.extend(mix.replay_stages or [])
            return list(dict.fromkeys(stages))
        stages = [self.current_stage]

        # Review stages. With `lookback_all_stages` this is the whole
        # curriculum, so the required-stage list (and therefore the shard set)
        # grows from "everything behind me" to "everything". Shard readiness is
        # already lazy and `_select_problem` falls back to the current stage
        # when nothing is ready, so this widens the pool rather than blocking
        # startup -- but it IS a materially larger working set. See
        # `_get_all_review_stages`.
        if self.config.lookback_all_stages:
            review = _get_all_review_stages(self.current_stage)
        elif _stage_greater_than(self.current_stage, 1):
            review = self._run_scheduled_before(_get_previous_stages(self.current_stage))
        else:
            review = []
        # Drop what the review draw itself would drop (`_select_problem` filters
        # `excluded_lookback_stages` before choosing). Required stages drive
        # SHARD WARMUP, so leaving them in means generating and tokenizing
        # shards that can never be sampled. That was harmless while the
        # exclusion list was ["1"]; on a repair re-run the list is every stage
        # being retrained -- 445 of 1,103 on 2026-08-01 -- and the waste is the
        # majority of the warmup. The CURRENT stage is added above and is not
        # filtered here: on a repair re-run it is itself in the exclusion list,
        # and it is drawn from the current-focus bucket, not review.
        excluded = self.config.excluded_lookback_stages
        if excluded:
            review = [s for s in review if str(s) not in excluded]
        stages.extend(review)

        # Preview stage (only if not disabled and not at max)
        if _stage_less_than(self.current_stage, 11) and not self.config.disable_preview:
            stages.append(_get_next_stage(self.current_stage))

        # Remove duplicates while preserving order
        seen = set()
        unique_stages = []
        for s in stages:
            key = str(s)  # Use string for set membership
            if key not in seen:
                seen.add(key)
                unique_stages.append(s)
        return unique_stages

    def _expand_stage_for_sampling(self, stage: StageId) -> List[StageId]:
        """Expand a pseudo-stage bundle into real shard-backed substages."""
        member_stages = self.bundle_stage_map.get(str(stage))
        if member_stages:
            return list(member_stages)
        return [stage]

    def _expand_stage_list(self, stages: List[StageId]) -> List[StageId]:
        expanded: List[StageId] = []
        seen = set()
        for stage in stages:
            for member in self._expand_stage_for_sampling(stage):
                key = str(member)
                if key not in seen:
                    seen.add(key)
                    expanded.append(member)
        return expanded

    def _select_bundle_member(self, stage: StageId) -> StageId:
        members = self._expand_stage_for_sampling(stage)
        if len(members) == 1:
            return members[0]
        mix = self.config.stage_mixes.get(str(stage))
        if mix is not None and mix.member_groups is not None:
            # A group is one unit (StageMix.member_groups): a uniform group,
            # then a uniform member of it. __init__ checked the partition.
            by_key = {str(member): member for member in members}
            group = self._rng.choice(mix.member_groups)
            return by_key[self._rng.choice(group)]
        if str(stage) in self.config.hierarchical_bundle_ids:
            by_parent: Dict[str, List[StageId]] = {}
            for member in members:
                parent = str(member).split(".", 1)[0]
                by_parent.setdefault(parent, []).append(member)
            selected_parent = self._rng.choice(sorted(by_parent))
            return self._rng.choice(by_parent[selected_parent])
        return self._rng.choice(members)

    def _ready_for_sampling(self, stage: StageId) -> bool:
        """Return True when every real shard behind ``stage`` is resident."""
        has_ready_stage = getattr(self.shard_manager, "has_ready_stage", None)
        if has_ready_stage is None:
            return True
        return all(has_ready_stage(member) for member in self._expand_stage_for_sampling(stage))

    def _ready_stages_for_sampling(self, stages: List[StageId]) -> List[StageId]:
        return [stage for stage in stages if self._ready_for_sampling(stage)]

    def _calculate_weights(self) -> Tuple[float, float, float]:
        """
        Calculate effective sampling weights.

        Adjusts weights based on accuracy if adaptive_weights is enabled.
        If disable_preview is True, preview weight is redistributed to current.

        Returns:
            Tuple of (current_weight, review_weight, preview_weight)
        """
        mix = self._stage_mix()
        if mix is not None:
            # Fixed shares, no adaptation: the math part (1 - web_text_pct)
            # splits new:replay exactly as configured.
            math = mix.new_pct + mix.replay_pct
            return (mix.new_pct / math, mix.replay_pct / math, 0.0)

        base_current = self.config.current_weight
        base_review = self.config.review_weight
        base_preview = self.config.preview_weight

        # If preview disabled (default), use base weights (70-30-0)
        # Preview weight gets redistributed when needed
        if self.config.disable_preview:
            base_preview = 0.0  # Ensure no preview sampling

        if not self.config.adaptive_weights:
            return (base_current, base_review, base_preview)

        # Get current stage accuracy
        current_accuracy = self._get_rolling_accuracy(self.current_stage)

        if current_accuracy is None:
            return (base_current, base_review, base_preview)

        # Adjust weights based on performance
        if current_accuracy >= self.config.graduation_threshold:
            if self.config.disable_preview:
                # Preview disabled (default 70-30-0): shift toward current
                boost = min(0.05, current_accuracy - self.config.graduation_threshold + 0.02)
                review = max(0.10, base_review - boost)
                current = 1.0 - review
                preview = 0.0
            else:
                # Normal: shift toward preview
                boost = min(0.1, current_accuracy - self.config.graduation_threshold + 0.02)
                preview = min(0.25, base_preview + boost)
                review = max(0.10, base_review - boost / 2)
                current = 1.0 - preview - review

        elif current_accuracy < self.config.regression_threshold:
            # Struggling: shift toward review
            deficit = self.config.regression_threshold - current_accuracy
            boost = min(0.15, deficit * 0.5)
            review = min(0.35, base_review + boost)
            if self.config.disable_preview:
                preview = 0.0
                current = 1.0 - review
            else:
                preview = max(0.05, base_preview - boost / 2)
                current = 1.0 - preview - review

        else:
            # Normal range
            current = base_current
            review = base_review
            preview = base_preview

        return (current, review, preview)

    def _select_category(self) -> str:
        """
        Select sampling category based on weights.

        Returns:
            "nlp", "current", "review", or "preview"
        """
        # NLP continue-pretrain: draw the NLP fraction first; the remaining mass
        # keeps the math current/review/preview split at its configured proportions.
        if self._nlp_active and self._rng.random() < self._external_weight:
            return self._external_category

        r = self._rng.random()
        current_w, review_w, preview_w = self._effective_weights

        if r < current_w:
            return "current"
        elif r < current_w + review_w:
            return "review"
        else:
            return "preview"

    def _select_stage(self, category: str) -> StageId:
        """
        Select specific stage for a category.

        Args:
            category: "current", "review", or "preview"

        Returns:
            Stage identifier (int or string sub-stage)
        """
        if category in {"nlp", "auxiliary"}:
            return NLP_STAGE  # self-contained; not fetched from a math shard

        mix = self._stage_mix()
        if mix is not None:
            if category == "current":
                return self._select_bundle_member(self.current_stage)
            if category == "review":
                # Uniform over the stage's replay window, whether or not
                # their shard is resident: draw_records generates a missing
                # shard, so the replay share is the configured one, not the
                # share of stages that happen to be warm.
                return self._rng.choice(mix.replay_stages)
            raise ValueError(f"category {category!r} cannot be drawn under a stage mix")

        # Bundle IDs are run-config pseudo-stages, not nodes in the legacy
        # curriculum graph. While a bundle is active, every math category draws
        # from configured real member substages so preview/review helpers never
        # request a shard named "bundle.*".
        if str(self.current_stage) in self.bundle_stage_map:
            return self._select_bundle_member(self.current_stage)

        if category == "current":
            return self._select_bundle_member(self.current_stage)

        elif category == "review":
            if not _stage_greater_than(self.current_stage, 1):
                return self._select_bundle_member(self.current_stage)  # No review stages at stage 1

            review_stages = (
                _get_all_review_stages(self.current_stage)
                if self.config.lookback_all_stages
                else self._run_scheduled_before(_get_previous_stages(self.current_stage))
            )
            if not review_stages:
                return self._select_bundle_member(self.current_stage)

            # Filter out excluded lookback stages
            if self.config.excluded_lookback_stages:
                review_stages = [
                    s for s in review_stages
                    if str(s) not in self.config.excluded_lookback_stages
                ]
                if not review_stages:
                    return self._select_bundle_member(self.current_stage)  # All review stages excluded

            ready_review_stages = self._ready_stages_for_sampling(review_stages)
            if ready_review_stages:
                review_stages = ready_review_stages
            else:
                return self._select_bundle_member(self.current_stage)

            weights = self._review_stage_weights(review_stages)

            selected = self._rng.choices(review_stages, weights=weights)[0]
            return self._select_bundle_member(selected)

        else:  # preview
            if _stage_ge(self.current_stage, 11):
                return 11
            preview_stage = _get_next_stage(self.current_stage)
            if self._ready_for_sampling(preview_stage):
                return self._select_bundle_member(preview_stage)
            return self._select_bundle_member(self.current_stage)

    def get_sample(self) -> Dict[str, Any]:
        """
        Get a single sample using curriculum mixing.

        Returns:
            Dictionary with input_ids, attention_mask, labels, stage, problem_type
        """
        # Check for fixed dataset (overfit stages)
        from olympiad_data.curriculum.fixed_dataset import get_fixed_dataset
        fixed_dataset = get_fixed_dataset(str(self.current_stage))

        if fixed_dataset is not None:
            # Use fixed dataset instead of generator/shard
            problem = fixed_dataset.get_next()
            # Word spin and format (using shard manager's components)
            # For overfit stages, skip word spinning (pure symbolic)
            formatted = self.shard_manager.formatter.format(problem)
            # Tokenize (match shard_manager pattern)
            tokenizer = self.shard_manager.tokenizer

            if hasattr(tokenizer, "encode"):
                token_ids = tokenizer.encode(formatted.text, add_special_tokens=True)
            else:
                encoded = tokenizer(formatted.text, return_tensors=None)
                token_ids = encoded["input_ids"]

            # Add EOS if needed
            eos_token_id = getattr(self.shard_manager, 'eos_token_id', None)
            if eos_token_id is not None and token_ids[-1] != eos_token_id:
                token_ids = token_ids + [eos_token_id]

            seq_len = len(token_ids)
            attention_mask = [1] * seq_len
            labels_list = list(token_ids)

            sample = {
                "input_ids": torch.tensor(token_ids, dtype=torch.long),
                "attention_mask": torch.tensor(attention_mask, dtype=torch.long),
                "labels": torch.tensor(labels_list, dtype=torch.long),
                "stage": self.current_stage,
                "problem_type": "fixed_dataset",
                "category": "current",
            }
            self._total_samples += 1
            self._samples_per_stage[self.current_stage] = self._samples_per_stage.get(self.current_stage, 0) + 1
            return sample

        if self._tool_active:
            raise RuntimeError(
                "get_sample() does not apply tool-variant mixing; use "
                "draw_records/get_batch/next_training_batch"
            )

        # Normal path: use generators/shards
        category = self._select_category()

        # NLP sample: self-contained, no shard fetch.
        if category in {"nlp", "auxiliary"}:
            sample = self._external_source.get_sample()
            self._total_samples += 1
            self._samples_per_stage[NLP_STAGE] = self._samples_per_stage.get(NLP_STAGE, 0) + 1
            return sample

        stage = self._select_stage(category)

        # Ensure shard exists
        self.shard_manager.ensure_stages([stage], self.config.difficulty)

        sample = self.shard_manager.get_sample(stage)
        sample["category"] = category

        # Track
        self._total_samples += 1
        self._samples_per_stage[stage] = self._samples_per_stage.get(stage, 0) + 1

        return sample

    def state_dict(self) -> Dict[str, Any]:
        """Exact sampler/source state for checkpoint resume."""
        state: Dict[str, Any] = {
            "version": 1,
            "current_stage": self.current_stage,
            "rng_state": self._rng.getstate(),
            "accuracy_window": {
                str(stage): list(values) for stage, values in self._accuracy_window.items()
            },
            "total_samples": self._total_samples,
            "samples_per_stage": {
                str(stage): int(value) for stage, value in self._samples_per_stage.items()
            },
            "external_weight": self._external_weight,
        }
        if self._external_source is not None:
            if not hasattr(self._external_source, "state_dict"):
                raise TypeError("configured external source does not implement state_dict()")
            state["external_source"] = self._external_source.state_dict()
        if hasattr(self.shard_manager, "state_dict"):
            state["shard_manager"] = self.shard_manager.state_dict()
        if self._batcher is not None:
            state["batcher"] = self._batcher.state_dict()
        if self._tool_active:
            state["tool_variants"] = {
                "fraction": self.config.tool_variant_fraction,
                "pool_fingerprint": self._tool_pool.fingerprint,
                "rng_state": self._tool_rng.getstate(),
                "quota": {stage: list(value) for stage, value in self._tool_quota.items()},
                "missing": dict(self._tool_missing),
            }
        return state

    def load_state_dict(self, state: Dict[str, Any]) -> None:
        """Restore exact category selection and external-stream position."""
        self._restore_state(state, live=False)

    def restore_live_state(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Rollback speculative prefetch without cold-regenerating cached shards."""
        return self._restore_state(state, live=True)

    def _restore_state(self, state: Dict[str, Any], *, live: bool) -> Dict[str, Any]:
        """Restore sampler state through either the cold or live shard path."""
        self.current_stage = state["current_stage"]
        expected_weight = self._external_weight
        checkpoint_weight = float(state["external_weight"])
        if checkpoint_weight != expected_weight:
            raise ValueError(
                f"external mixture weight changed across resume: "
                f"checkpoint={checkpoint_weight} runtime={expected_weight}"
            )
        self._rng.setstate(state["rng_state"])
        self._accuracy_window = {
            stage: list(values) for stage, values in state["accuracy_window"].items()
        }
        self._total_samples = int(state["total_samples"])
        self._samples_per_stage = {
            stage: int(value) for stage, value in state["samples_per_stage"].items()
        }
        if "batcher" in state:
            if self._batcher is None:
                raise ValueError(
                    "checkpoint carries token-budget batcher state (pending "
                    "records) but dynamic_batching is disabled at runtime; "
                    "enable it with the checkpoint's settings to resume exactly"
                )
            self._batcher.load_state_dict(state["batcher"])
        elif self._batcher is not None:
            # A fixed-batch checkpoint has nothing pending: start a fresh window.
            self._batcher = WindowedTokenBudgetBatcher(
                self._batcher.config,
                seed=self._batcher_seed,
                loss_mass_fn=self._batcher.loss_mass_fn,
            )
        self._restore_tool_state(state.get("tool_variants"))
        if "external_source" in state:
            if self._external_source is None or not hasattr(self._external_source, "load_state_dict"):
                raise TypeError("checkpoint has external source state but runtime source cannot restore it")
            self._external_source.load_state_dict(state["external_source"])
        if "shard_manager" in state:
            method_name = "restore_live_state" if live else "load_state_dict"
            restore = getattr(self.shard_manager, method_name, None)
            if restore is None:
                raise TypeError(
                    f"sampler state requires shard_manager.{method_name}(), "
                    "but the runtime manager does not implement it"
                )
            if live:
                # Mid-training boundary rollback: the manager already holds the
                # resident shards, so restore_live_state only regenerates what is
                # genuinely missing — no lazy hint needed.
                report = restore(state["shard_manager"])
            else:
                # Cold resume: only the current training stage is needed to start.
                # Review/lookback shards regenerate on demand (like a fresh start),
                # avoiding the synchronous regen+certify of the entire resident set
                # (which grows with curriculum depth — 128 shards deep in the run).
                report = restore(
                    state["shard_manager"], hot_stages={self.current_stage}
                )
            return report if isinstance(report, dict) else {}
        return {}

    def _restore_tool_state(self, tool_state: Optional[Dict[str, Any]]) -> None:
        """Restore the tool-variant stream, or refuse a resume that changes it.

        A checkpoint from a run without tool variants may resume with them on
        (that is how a pilot starts from a trained DSL checkpoint): the quota
        starts at zero. Every other mismatch raises.
        """
        if tool_state is None:
            if self._tool_active:
                logger.warning(
                    "checkpoint has no tool-variant state; tool variants start "
                    "fresh at fraction %s", self.config.tool_variant_fraction,
                )
                self._tool_rng = random.Random(f"tool-variants:{self._batcher_seed}")
                self._tool_quota = {}
                self._tool_missing = {}
                self._tool_checked_stages = set()
            return
        if not self._tool_active:
            raise ValueError(
                "checkpoint carries tool-variant state but tool_variant_fraction is 0 "
                "at runtime; resume with the checkpoint's tool settings"
            )
        if float(tool_state["fraction"]) != self.config.tool_variant_fraction:
            raise ValueError(
                "tool_variant_fraction changed across resume: "
                f"checkpoint={tool_state['fraction']} runtime={self.config.tool_variant_fraction}"
            )
        if tool_state["pool_fingerprint"] != self._tool_pool.fingerprint:
            raise ValueError(
                "tool pool changed across resume: checkpoint fingerprint "
                f"{tool_state['pool_fingerprint']} runtime {self._tool_pool.fingerprint}"
            )
        rng_state = tool_state["rng_state"]
        self._tool_rng.setstate((rng_state[0], tuple(rng_state[1]), rng_state[2]))
        self._tool_quota = {stage: [int(v[0]), int(v[1])] for stage, v in tool_state["quota"].items()}
        self._tool_missing = {stage: int(v) for stage, v in tool_state["missing"].items()}
        self._tool_checked_stages = set()

    def get_batch(self, batch_size: int) -> SamplerBatch:
        """
        Get a fixed-size batch of samples using curriculum mixing.

        Draws ``batch_size`` records (see ``draw_records``) and right-pads them
        to the longest one. Training should call ``next_training_batch``, which
        uses this method unless token-budget batching is enabled.

        Args:
            batch_size: Number of samples to return

        Returns:
            SamplerBatch with tensors and metadata
        """
        return self._collate(self.draw_records(batch_size), length_quantum=1)

    def next_training_batch(self, batch_size: int) -> SamplerBatch:
        """The next training batch under the configured batching policy.

        With ``config.dynamic_batching.enabled`` false (the default) this is
        exactly ``get_batch(batch_size)``. With it true, ``batch_size`` is not
        used: the token-budget batcher draws a window of records with the same
        mixing and emits variable-size batches that obey
        ``B * T_padded <= dynamic_batching.max_tokens``.
        """
        if self._batcher is None:
            return self.get_batch(batch_size)
        planned = self._batcher.next_batch(str(self.current_stage), self.draw_records)
        return self._collate(
            planned.records,
            length_quantum=self._batcher.config.length_quantum,
            loss_scale=planned.loss_scale,
        )

    @property
    def dynamic_batching_enabled(self) -> bool:
        return self._batcher is not None

    def set_loss_mass_fn(self, loss_mass_fn: Callable[[torch.Tensor], float]) -> None:
        """Give the token-budget batcher the trainer's loss-normalizer mass.

        Required before the first training batch when dynamic batching is on
        (see ``TeacherForcingTrainer.loss_mass_fn``). Raises when it is off, so
        a caller cannot believe it configured something that does not run.
        """
        if self._batcher is None:
            raise RuntimeError("set_loss_mass_fn needs dynamic_batching.enabled=true")
        self._batcher.loss_mass_fn = loss_mass_fn

    def _collate(
        self,
        records: List[Dict[str, Any]],
        *,
        length_quantum: int,
        loss_scale: Optional[float] = None,
    ) -> SamplerBatch:
        collated = collate_records(
            records,
            pad_token_id=getattr(self.shard_manager, "pad_token_id", 0),
            length_quantum=length_quantum,
            channel_aware=self._tool_active,
            answer_spans=self._answer_spans,
        )
        return SamplerBatch(**collated, loss_scale=loss_scale)

    def draw_records(self, count: int) -> List[Dict[str, Any]]:
        """
        Draw ``count`` unpadded records with curriculum mixing.

        OPTIMIZED: Groups samples by stage and fetches in batches to reduce
        lock contention and improve throughput.

        Each record is a dict with 1-D ``input_ids``, ``attention_mask`` and
        ``labels`` (shard padding stripped), plus ``stage``, ``problem_type``,
        ``category``, ``source_name`` and ``source_role``. The RNG draws are
        the ones ``get_batch(count)`` has always made, in the same order.
        """
        # Check for fixed dataset (overfit stages)
        from olympiad_data.curriculum.fixed_dataset import get_fixed_dataset
        fixed_dataset = get_fixed_dataset(str(self.current_stage))

        if fixed_dataset is not None:
            records = self._draw_fixed_dataset_records(fixed_dataset, count)
            if self._tool_active:
                if self._stage_tool_fraction()[0] > 0:
                    # Overfit datasets have no admitted pool: the coverage check
                    # raises under "error" and records the miss under "report".
                    self._check_tool_coverage(self.current_stage)
                    missing = str(self.current_stage)
                    self._tool_missing[missing] = self._tool_missing.get(missing, 0) + len(records)
                for record in records:
                    record["channel"] = CHANNEL_DSL
            return records

        # Normal path: use generators/shards (+ optional NLP continue-pretrain mixing)
        # Pre-determine categories for the batch.
        categories = [self._select_category() for _ in range(count)]

        # NLP samples are self-contained (fixed length, no shard fetch); pull them
        # up front, keyed by batch index, so we can slot them back in order.
        nlp_samples: Dict[int, Dict[str, Any]] = {}
        if self._nlp_active:
            for i, cat in enumerate(categories):
                if cat in {"nlp", "auxiliary"}:
                    nlp_samples[i] = self._external_source.get_sample()

        # Stages only for math (non-nlp) positions.
        stages = [
            NLP_STAGE if categories[i] in {"nlp", "auxiliary"} else self._select_stage(categories[i])
            for i in range(count)
        ]

        # Tool variants: some current-slice positions take an admitted tool row
        # instead of a shard row. Empty (and no RNG touched) when off.
        tool_records = self._draw_tool_positions(categories, stages) if self._tool_active else {}

        # Ensure all needed math shards exist (exclude the NLP sentinel).
        math_stages = [
            s for i, s in enumerate(stages)
            if categories[i] not in {"nlp", "auxiliary"} and i not in tool_records
        ]
        unique_stages = list(set(math_stages))
        if unique_stages:
            self.shard_manager.ensure_stages(unique_stages, self.config.difficulty)

        # OPTIMIZATION: Group samples by stage and fetch in batches
        # This reduces lock acquisitions from O(batch_size) to O(num_unique_stages)
        from collections import Counter
        stage_counts = Counter(math_stages)

        # Fetch batches per stage (single lock acquisition per stage)
        stage_batches = {}
        stage_indices = {s: 0 for s in unique_stages}  # Track consumption per stage
        for stage, stage_count in stage_counts.items():
            batch_data = self.shard_manager.get_batch(stage, stage_count)
            stage_batches[stage] = batch_data
            # Track stats
            self._samples_per_stage[stage] = self._samples_per_stage.get(stage, 0) + stage_count

        # Reassemble in original order
        records: List[Dict[str, Any]] = []
        for i, (cat, stage) in enumerate(zip(categories, stages)):
            if cat in {"nlp", "auxiliary"}:
                s = nlp_samples[i]
                records.append(_strip_shard_padding({
                    "input_ids": s["input_ids"],
                    "attention_mask": s["attention_mask"],
                    "labels": s["labels"],
                    "stage": stage,
                    "problem_type": s.get("problem_type", cat),
                    "category": cat,
                    "source_name": s.get("source_name", "nlp"),
                    "source_role": s.get("source_role", "nlp"),
                }))
                if self._answer_spans:
                    # A text row has no answer: nothing in it takes the answer weight.
                    records[-1]["answer_mask"] = torch.zeros(
                        records[-1]["input_ids"].shape[0], dtype=torch.bool
                    )
                self._samples_per_stage[NLP_STAGE] = self._samples_per_stage.get(NLP_STAGE, 0) + 1
                if self._tool_active:
                    records[-1]["channel"] = CHANNEL_DSL
                continue

            if i in tool_records:
                records.append(tool_records[i])
                self._samples_per_stage[stage] = self._samples_per_stage.get(stage, 0) + 1
                continue

            idx = stage_indices[stage]
            batch_data = stage_batches[stage]
            record = {
                "input_ids": batch_data["input_ids"][idx],
                "attention_mask": batch_data["attention_mask"][idx],
                "labels": batch_data["labels"][idx],
                "stage": stage,
                "problem_type": (
                    batch_data["problem_types"][idx] if "problem_types" in batch_data else "unknown"
                ),
                "category": cat,
                "source_name": "olympiad",
                "source_role": cat,
            }
            if "answer_mask" in batch_data:
                record["answer_mask"] = batch_data["answer_mask"][idx]
            records.append(_strip_shard_padding(record))
            if self._tool_active:
                records[-1]["channel"] = CHANNEL_DSL
            stage_indices[stage] += 1

        self._total_samples += count
        return records

    def _check_tool_coverage(self, current_stage: StageId) -> None:
        """Once per current stage: every member it samples needs admitted rows.

        Policy "error" raises here, at the first draw of the stage, naming
        the members without rows. Policy "report" logs them once and trains
        those members on DSL rows only; ``get_stats()["tool_variants"]``
        and the sampler state count the missed slots.
        """
        key = str(current_stage)
        if key in self._tool_checked_stages:
            return
        members = [str(m) for m in self._expand_stage_for_sampling(current_stage)]
        missing = [m for m in members if not self._tool_pool.has_stage(m)]
        mix = self._stage_mix(current_stage)
        if missing and mix is not None and mix.tool_fraction >= 1.0:
            # A tool-only stage cannot fall back to DSL rows: they would be
            # old DSL records inside the "new" slice. The composer lists only
            # members with training rows, so this is a pool that changed.
            raise ValueError(
                f"tool-only stage {key} has members without admitted training rows "
                f"in {self._tool_pool.pool_dir}: {missing[:12]}"
                f"{' ...' if len(missing) > 12 else ''}; recompose the schedule "
                "against this pool"
            )
        if missing:
            message = (
                f"tool fraction {self._stage_tool_fraction()[0]} but the "
                f"tool pool ({self._tool_pool.pool_dir}) has no admitted rows for "
                f"{len(missing)}/{len(members)} member stage(s) of current stage "
                f"{key}: {missing[:12]}{' ...' if len(missing) > 12 else ''}"
            )
            if self.config.tool_variant_missing_stage == "error":
                raise ValueError(
                    message + ". Admit rows for them, or set "
                    "tool_variant_missing_stage=report to train them DSL-only."
                )
            logger.warning("%s; those members train DSL-only (policy=report)", message)
        self._tool_checked_stages.add(key)

    def _draw_tool_positions(
        self,
        categories: List[str],
        stages: List[StageId],
    ) -> Dict[int, Dict[str, Any]]:
        """Pick the current-slice positions that become tool rows, and draw them.

        Quota per member stage, exact: position i of stage s is a tool row iff
        ``floor(f * n) > t``, where n counts the current-slice draws of s so
        far (this one included) and t the tool rows among them. So after any
        number of draws, the tool rows of s are exactly ``floor(f * n)``. The
        row itself is uniform over the stage's admitted rows (with
        replacement), from the tool RNG.
        """
        fraction, quota_prefix = self._stage_tool_fraction()
        if fraction == 0:
            return {}
        self._check_tool_coverage(self.current_stage)
        chosen: Dict[int, Dict[str, Any]] = {}
        for i, (category, stage) in enumerate(zip(categories, stages)):
            if category != "current":
                continue
            member = str(stage)
            if not self._tool_pool.has_stage(member):
                self._tool_missing[member] = self._tool_missing.get(member, 0) + 1
                continue
            quota = self._tool_quota.setdefault(quota_prefix + member, [0, 0])
            quota[0] += 1
            if math.floor(fraction * quota[0]) > quota[1]:
                quota[1] += 1
                rows = self._tool_pool.rows(member)
                row = rows[self._tool_rng.randrange(len(rows))]
                chosen[i] = self._tool_pool.make_record(row, stage=stage, category=category)
        return chosen

    def _stage_tool_fraction(self) -> Tuple[Fraction, str]:
        """(tool fraction of the current slice, quota key prefix) for this stage.

        A mixed stage uses its own fraction and its own quota counters
        (``"<stage>::<member>"``), so a member trained at 0 in one phase and
        at 1 in another gets the exact share of each. An unmixed stage uses
        the run-level fraction and the historical per-member keys.
        """
        mix = self._stage_mix()
        if mix is not None:
            return tool_fraction(mix.tool_fraction), f"{self.current_stage}::"
        return self._tool_fraction, ""

    def _draw_fixed_dataset_records(self, fixed_dataset: Any, count: int) -> List[Dict[str, Any]]:
        """Records from a fixed overfit dataset (no word spinning)."""
        problems = fixed_dataset.get_batch(count)
        formatter = self.shard_manager.formatter
        tokenizer = self.shard_manager.tokenizer
        eos_token_id = getattr(self.shard_manager, 'eos_token_id', None)

        records: List[Dict[str, Any]] = []
        for problem in problems:
            formatted = formatter.format(problem)

            if self._answer_spans:
                # think_boxed: the shard tokenizer is the one path that finds
                # the answer span by offsets.
                tokens = self.shard_manager._tokenize(formatted)
                records.append({
                    **tokens,
                    "stage": self.current_stage,
                    "problem_type": "fixed_dataset",
                    "category": "current",
                    "source_name": "olympiad",
                    "source_role": "current",
                })
                continue

            # Tokenize (match shard_manager pattern)
            if hasattr(tokenizer, "encode"):
                token_ids = tokenizer.encode(formatted.text, add_special_tokens=True)
            else:
                encoded = tokenizer(formatted.text, return_tensors=None)
                token_ids = encoded["input_ids"]

            # Add EOS if needed
            if eos_token_id is not None and token_ids[-1] != eos_token_id:
                token_ids = token_ids + [eos_token_id]

            seq_len = len(token_ids)

            # CRITICAL FIX: Apply masking to labels (mask question, supervise scratch+answer)
            # Find token position where scratch pad starts
            # This matches the logic in synthetic.py:239-244
            prefix = formatted.text[:formatted.scratch_start_idx]
            if hasattr(tokenizer, "encode"):
                prefix_tokens = tokenizer.encode(prefix, add_special_tokens=True)
            else:
                encoded = tokenizer(prefix, return_tensors=None)
                prefix_tokens = encoded["input_ids"]

            input_end_token_pos = min(len(prefix_tokens), len(token_ids))

            # Create labels: -100 for input (masked), token_ids for scratch+answer
            labels = [-100] * input_end_token_pos + token_ids[input_end_token_pos:]
            labels = labels[:seq_len]  # Ensure same length

            records.append({
                "input_ids": torch.tensor(token_ids, dtype=torch.long),
                "attention_mask": torch.ones(seq_len, dtype=torch.long),
                "labels": torch.tensor(labels, dtype=torch.long),
                "stage": self.current_stage,
                "problem_type": "fixed_dataset",
                "category": "current",
                "source_name": "olympiad",
                "source_role": "current",
            })

        # Track
        self._total_samples += len(problems)
        self._samples_per_stage[self.current_stage] = self._samples_per_stage.get(self.current_stage, 0) + len(problems)
        return records

    def get_batch_for_stages(
        self,
        stages: List[StageId],
        batch_size: int,
        category: str = "current",
    ) -> SamplerBatch:
        """
        Get a batch sampled uniformly from explicit real stages.

        Used by run-config bundle evaluation: completion remains keyed by the
        bundle ID, but eval examples must come from the configured member
        substages instead of a shard named after the bundle.
        """
        expanded_stages = self._expand_stage_list(stages)
        if not expanded_stages:
            raise ValueError("stages cannot be empty")

        selected_stages = [self._rng.choice(expanded_stages) for _ in range(batch_size)]
        self.shard_manager.ensure_stages(selected_stages, self.config.difficulty)

        from collections import Counter
        stage_counts = Counter(selected_stages)
        unique_stages = list(stage_counts)
        stage_batches = {}
        stage_indices = {stage: 0 for stage in unique_stages}

        for stage, count in stage_counts.items():
            batch_data = self.shard_manager.get_batch(stage, count)
            stage_batches[stage] = batch_data
            self._samples_per_stage[stage] = self._samples_per_stage.get(stage, 0) + count

        input_ids_list = []
        attention_mask_list = []
        labels_list = []
        problem_types = []

        for stage in selected_stages:
            idx = stage_indices[stage]
            batch_data = stage_batches[stage]
            input_ids_list.append(batch_data["input_ids"][idx])
            attention_mask_list.append(batch_data["attention_mask"][idx])
            labels_list.append(batch_data["labels"][idx])
            problem_types.append(batch_data["problem_types"][idx] if "problem_types" in batch_data else "unknown")
            stage_indices[stage] += 1

        self._total_samples += batch_size

        pad_token_id = getattr(self.shard_manager, 'pad_token_id', 0)
        for i in range(len(input_ids_list)):
            content_len = attention_mask_list[i].sum().item()
            if content_len < len(input_ids_list[i]):
                input_ids_list[i] = input_ids_list[i][:content_len]
                attention_mask_list[i] = attention_mask_list[i][:content_len]
                labels_list[i] = labels_list[i][:content_len]

        max_len = max(len(ids) for ids in input_ids_list)
        padded_input_ids = []
        padded_attention_mask = []
        padded_labels = []

        for ids, mask, labels in zip(input_ids_list, attention_mask_list, labels_list):
            pad_len = max_len - len(ids)
            if pad_len > 0:
                padded_input_ids.append(torch.cat([ids, torch.full((pad_len,), pad_token_id, dtype=torch.long)]))
                padded_attention_mask.append(torch.cat([mask, torch.zeros(pad_len, dtype=torch.long)]))
                padded_labels.append(torch.cat([labels, torch.full((pad_len,), -100, dtype=torch.long)]))
            else:
                padded_input_ids.append(ids)
                padded_attention_mask.append(mask)
                padded_labels.append(labels)

        current_count = batch_size if category == "current" else 0
        review_count = batch_size if category == "review" else 0
        preview_count = batch_size if category == "preview" else 0

        return SamplerBatch(
            input_ids=torch.stack(padded_input_ids),
            attention_mask=torch.stack(padded_attention_mask),
            labels=torch.stack(padded_labels),
            stages=selected_stages,
            problem_types=problem_types,
            current_count=current_count,
            review_count=review_count,
            preview_count=preview_count,
            nlp_count=0,
        )

    def get_evaluation_batch_for_stages(
        self,
        stages: List[StageId],
        batch_size: int,
        *,
        eval_seed: int,
    ) -> SamplerBatch:
        """Build a current-stage-only holdout without mutating sampler state."""
        expanded_stages = self._expand_stage_list(stages)
        if not expanded_stages:
            raise ValueError("evaluation stages cannot be empty")
        selected_stages = [
            expanded_stages[index % len(expanded_stages)]
            for index in range(batch_size)
        ]
        from collections import Counter

        stage_counts = Counter(selected_stages)
        stage_batches = {
            stage: self.shard_manager.generate_evaluation_batch(
                stage,
                count,
                eval_seed=int(eval_seed),
                difficulty=self.config.difficulty,
            )
            for stage, count in stage_counts.items()
        }
        stage_indices = {stage: 0 for stage in stage_counts}
        ids_list: List[torch.Tensor] = []
        mask_list: List[torch.Tensor] = []
        labels_list: List[torch.Tensor] = []
        problem_types: List[str] = []
        for stage in selected_stages:
            index = stage_indices[stage]
            source = stage_batches[stage]
            ids_list.append(source["input_ids"][index])
            mask_list.append(source["attention_mask"][index])
            labels_list.append(source["labels"][index])
            problem_types.append(source["problem_types"][index])
            stage_indices[stage] += 1

        max_len = max(tensor.shape[0] for tensor in ids_list)
        pad_id = getattr(self.shard_manager, "pad_token_id", 0)

        def _pad(tensor: torch.Tensor, value: int) -> torch.Tensor:
            if tensor.shape[0] == max_len:
                return tensor
            return torch.cat(
                (
                    tensor,
                    torch.full(
                        (max_len - tensor.shape[0],),
                        value,
                        dtype=tensor.dtype,
                    ),
                )
            )

        return SamplerBatch(
            input_ids=torch.stack([_pad(tensor, pad_id) for tensor in ids_list]),
            attention_mask=torch.stack([_pad(tensor, 0) for tensor in mask_list]),
            labels=torch.stack([_pad(tensor, -100) for tensor in labels_list]),
            stages=selected_stages,
            problem_types=problem_types,
            current_count=batch_size,
            review_count=0,
            preview_count=0,
            nlp_count=0,
            source_names=["certified_holdout"] * batch_size,
            source_roles=["evaluation"] * batch_size,
        )

    def _heldout_tool_units(self, stage_id: StageId, tool_members: List[str]) -> List[List[str]]:
        """The units the held-out tool rows walk: the stage's member groups
        (``StageMix.member_groups``) cut to the members with held-out rows, or
        one unit per member when the stage has no groups.

        Raises:
            ValueError: a group has no member with a held-out row, so the
                group could never be scored.
        """
        mix = self.config.stage_mixes.get(str(stage_id))
        if mix is None or mix.member_groups is None:
            return [[member] for member in tool_members]
        scored = set(tool_members)
        units: List[List[str]] = []
        for group in mix.member_groups:
            kept = [member for member in group if member in scored]
            if not kept:
                raise ValueError(
                    f"stage {stage_id}: member group {group} has no held-out tool row in "
                    f"{self._tool_pool.pool_dir}; the group cannot be scored"
                )
            units.append(kept)
        return units

    def get_heldout_batch(
        self,
        stage_id: StageId,
        members: List[StageId],
        batch_size: int,
        *,
        eval_seed: int,
    ) -> SamplerBatch:
        """The held-out batch a loss-graduated stage is scored on.

        The batch has the channel shares the stage trains on: ``round(f * B)``
        held-out tool rows (``ToolRecordPool.heldout_rows``: rows whose split
        key the training draws never use, ``tool_variants.is_heldout_row``) and the rest fresh-seed DSL rows of
        ``members`` (``get_evaluation_batch_for_stages``: the certified
        disjoint-seed holdout). ``f`` is the stage's tool fraction. Replay and
        web text are not part of it: the loss measures the stage's own data.
        Sampler state (RNG, cursors, quotas) is not touched.

        The tool rows walk the stage's units (``_heldout_tool_units``: its
        member groups, else one unit per member) round-robin; when there are
        more units than tool rows, each eval scores a seeded sample of them.

        Raises:
            ValueError: the stage trains tool rows but none of ``members`` has
                a held-out row, so its tool channel cannot be scored.
        """
        if batch_size < 1:
            raise ValueError(f"batch_size must be >= 1, got {batch_size}")
        members = [str(m) for m in self._expand_stage_list(list(members))]
        if not members:
            raise ValueError(f"stage {stage_id} has no members to score")
        mix = self.config.stage_mixes.get(str(stage_id))
        fraction = (
            Fraction(0)
            if not self._tool_active
            else tool_fraction(mix.tool_fraction) if mix is not None
            else self._tool_fraction
        )
        records: List[Dict[str, Any]] = []
        n_tool = 0
        if fraction > 0:
            tool_members = [m for m in members if self._tool_pool.has_heldout(m)]
            if not tool_members:
                raise ValueError(
                    f"stage {stage_id} trains tool rows (fraction {fraction}) but none of "
                    f"its members has a held-out row in {self._tool_pool.pool_dir} "
                    f"(holdout_modulus={self._tool_pool.holdout_modulus}): {members[:12]}"
                )
            n_tool = int(round(fraction * batch_size))
            rng = random.Random(f"heldout-tool:{int(eval_seed)}")
            units = self._heldout_tool_units(stage_id, tool_members)
            if len(units) > n_tool:
                # More units than tool rows: walking from unit 0 would score
                # the first n_tool units at every eval and the rest never
                # (band 2 has 52 members, the batch 25 rows). A seeded sample
                # without replacement scores a fresh subset at each eval.
                order = rng.sample(units, n_tool)
            else:
                order = [units[index % len(units)] for index in range(n_tool)]
            for unit in order:
                member = unit[0] if len(unit) == 1 else rng.choice(unit)
                rows = self._tool_pool.heldout_rows(member)
                record = self._tool_pool.make_record(
                    rows[rng.randrange(len(rows))], stage=member, category="current"
                )
                record["source_name"] = "heldout_tool"
                record["source_role"] = "evaluation"
                records.append(record)
        n_dsl = batch_size - n_tool
        if n_dsl:
            dsl = self.get_evaluation_batch_for_stages(members, n_dsl, eval_seed=eval_seed)
            for row in range(n_dsl):
                length = int(dsl.attention_mask[row].sum())
                records.append({
                    "input_ids": dsl.input_ids[row, :length],
                    "attention_mask": dsl.attention_mask[row, :length],
                    "labels": dsl.labels[row, :length],
                    "stage": dsl.stages[row],
                    "problem_type": dsl.problem_types[row],
                    "category": "current",
                    "source_name": "certified_holdout",
                    "source_role": "evaluation",
                    "channel": CHANNEL_DSL,
                })
        collated = collate_records(
            records,
            pad_token_id=getattr(self.shard_manager, "pad_token_id", 0),
            channel_aware=True,
        )
        return SamplerBatch(**collated)

    def record_accuracy(self, accuracy: float, stage: Optional[StageId] = None) -> None:
        """
        Record accuracy for curriculum tracking.

        Used for graduation/regression decisions.

        Args:
            accuracy: Accuracy value (0.0-1.0)
            stage: Stage to record for (default: current stage)
        """
        stage = stage or self.current_stage

        if stage not in self._accuracy_window:
            self._accuracy_window[stage] = []

        window = self._accuracy_window[stage]
        window.append(accuracy)

        # Keep window size bounded
        if len(window) > self._window_size:
            window.pop(0)

        # Update curriculum state if available
        if self.curriculum_state:
            self.curriculum_state.record_result(stage, accuracy >= 0.5)

        # Update effective weights
        self._effective_weights = self._calculate_weights()

    def record_batch_results(
        self,
        batch: SamplerBatch,
        accuracies: List[float],
    ) -> None:
        """
        Record accuracy results for a batch.

        Args:
            batch: The batch that was evaluated
            accuracies: Accuracy for each sample in the batch
        """
        for stage, acc in zip(batch.stages, accuracies):
            if stage not in self._accuracy_window:
                self._accuracy_window[stage] = []
            self._accuracy_window[stage].append(acc)
            if len(self._accuracy_window[stage]) > self._window_size:
                self._accuracy_window[stage].pop(0)

        self._effective_weights = self._calculate_weights()

    def record_stage_accuracies(
        self,
        stages: List[StageId],
        accuracies: List[float],
        *,
        update_effective_weights: bool = False,
    ) -> None:
        """
        Record per-sample stage accuracy without requiring a full SamplerBatch.

        Used by eval/lookback health tracking: this feeds the lookback weighting
        controller while keeping current/review/preview bucket masses unchanged
        unless explicitly requested.
        """
        for stage, acc in zip(stages, accuracies):
            if stage not in self._accuracy_window:
                self._accuracy_window[stage] = []
            self._accuracy_window[stage].append(float(acc))
            if len(self._accuracy_window[stage]) > self._window_size:
                self._accuracy_window[stage].pop(0)

        if update_effective_weights:
            self._effective_weights = self._calculate_weights()

    def _get_rolling_accuracy(self, stage: StageId) -> Optional[float]:
        """Get rolling accuracy for a stage."""
        if stage not in self._accuracy_window:
            return None
        window = self._accuracy_window[stage]
        if not window:
            return None
        return sum(window) / len(window)

    def _lookback_observation_count(self, stage: StageId) -> int:
        """Number of observations available for lookback weighting."""
        if stage in self._accuracy_window:
            return len(self._accuracy_window[stage])
        if self.curriculum_state is not None:
            metrics = self.curriculum_state.stage_metrics.get(stage)
            if metrics is not None:
                return int(metrics.sample_count)
        return 0

    def _lookback_accuracy(self, stage: StageId) -> Optional[float]:
        """Accuracy signal used by adaptive lookback weighting."""
        accuracy = self._get_rolling_accuracy(stage)
        if accuracy is not None:
            return accuracy
        if self.curriculum_state is not None:
            metrics = self.curriculum_state.stage_metrics.get(stage)
            if metrics is not None and metrics.sample_count > 0:
                return float(metrics.accuracy)
        return None

    def _review_stage_weight(self, stage: StageId) -> float:
        """
        Bounded review-stage multiplier.

        This intentionally changes only the distribution inside the existing
        lookback bucket. The bucket's total mass is still owned by
        current/review/preview weights, so one weak old stage cannot consume the
        whole batch mix.
        """
        if not self.config.lookback_weight_enabled:
            return 1.0

        if self._lookback_observation_count(stage) < self.config.lookback_weight_min_observations:
            return 1.0

        accuracy = self._lookback_accuracy(stage)
        if accuracy is None:
            return 1.0

        deficit = max(0.0, self.config.lookback_weight_target_accuracy - accuracy)
        multiplier = 1.0 + self.config.lookback_weight_gain * deficit
        return min(self.config.lookback_weight_max_multiplier, max(1.0, multiplier))

    def _review_stage_weights(self, stages: List[StageId]) -> List[float]:
        """Return review selection weights for candidate lookback stages."""
        return [self._review_stage_weight(stage) for stage in stages]

    def check_graduation(self) -> Dict[str, Any]:
        """
        Check if ready for graduation or regression.

        Returns:
            Dictionary with:
            - should_graduate: True if ready to advance
            - should_regress: True if should go back
            - current_accuracy: Current stage accuracy
            - samples_at_stage: Samples seen at current stage
        """
        current_accuracy = self._get_rolling_accuracy(self.current_stage)
        samples_at_stage = self._samples_per_stage.get(self.current_stage, 0)

        result = {
            "should_graduate": False,
            "should_regress": False,
            "current_accuracy": current_accuracy,
            "samples_at_stage": samples_at_stage,
            "current_stage": self.current_stage,
        }

        if current_accuracy is None:
            return result

        # Check graduation
        if (samples_at_stage >= self.config.min_samples_for_graduation and
            current_accuracy >= self.config.graduation_threshold and
            _stage_less_than(self.current_stage, 11)):
            result["should_graduate"] = True

        # Check regression
        if (samples_at_stage >= self._window_size and
            current_accuracy < self.config.regression_threshold and
            _stage_greater_than(self.current_stage, 1)):
            result["should_regress"] = True

        return result

    def advance(self) -> bool:
        """
        Advance to next curriculum stage.

        Returns:
            True if advanced, False if already at max
        """
        if _stage_ge(self.current_stage, 11):
            return False

        old_stage = self.current_stage
        self.current_stage = _get_next_stage(old_stage)

        # Warmup new stage shards
        new_stages: List[StageId] = [self.current_stage]
        if _stage_less_than(self.current_stage, 11):
            new_stages.append(_get_next_stage(self.current_stage))
        self.shard_manager.ensure_stages(new_stages, self.config.difficulty)

        logger.debug(f"Advanced from stage {old_stage} to {self.current_stage}")
        return True

    def regress(self) -> bool:
        """
        Regress to previous curriculum stage.

        Returns:
            True if regressed, False if already at min
        """
        if _stage_le(self.current_stage, 1):
            return False

        old_stage = self.current_stage
        # Get previous stage
        previous_stages = _get_previous_stages(self.current_stage)
        if previous_stages:
            self.current_stage = previous_stages[-1]  # Last previous stage
        else:
            self.current_stage = 1

        logger.warning(f"Regressed from stage {old_stage} to {self.current_stage}")
        return True

    def set_stage(self, stage: StageId) -> None:
        """
        Set curriculum stage directly.

        Args:
            stage: New stage (1-11 or "2a"-"2i" for sub-stages)
        """
        if isinstance(stage, int):
            stage = max(1, min(11, stage))
        self.current_stage = stage
        self.warmup()

    def get_stats(self) -> Dict[str, Any]:
        """Get sampler statistics."""
        return {
            "current_stage": self.current_stage,
            "total_samples": self._total_samples,
            "samples_per_stage": dict(self._samples_per_stage),
            "effective_weights": {
                "current": self._effective_weights[0],
                "review": self._effective_weights[1],
                "preview": self._effective_weights[2],
            },
            "stage_accuracies": {
                stage: self._get_rolling_accuracy(stage)
                for stage in self._accuracy_window
            },
            "lookback_weight_enabled": self.config.lookback_weight_enabled,
            "shard_manager": self.shard_manager.get_summary(),
            "tool_variants": self.tool_variant_stats(),
        }

    def tool_variant_stats(self) -> Optional[Dict[str, Any]]:
        """Realized tool share per member stage; None when tool variants are off.

        ``current_slice_draws``/``tool_rows`` count the current-slice draws of
        stages with admitted rows; ``missing_stage_draws`` counts current-slice
        draws of stages without rows (trained DSL-only under policy "report").
        """
        if not self._tool_active:
            return None
        return {
            "fraction": self.config.tool_variant_fraction,
            "pool_fingerprint": self._tool_pool.fingerprint,
            "current_slice_draws": {s: q[0] for s, q in self._tool_quota.items()},
            "tool_rows": {s: q[1] for s, q in self._tool_quota.items()},
            "missing_stage_draws": dict(self._tool_missing),
        }

    def __repr__(self) -> str:
        w = self._effective_weights
        return (
            f"CurriculumSampler(stage={self.current_stage}, "
            f"weights={w[0]:.0%}/{w[1]:.0%}/{w[2]:.0%}, "
            f"samples={self._total_samples})"
        )
