"""
olympiad_data.curriculum
========================

Curriculum management for progressive math training.

This module provides stage definitions, progression tracking, and mixing
strategies for generating training data according to the 70-20-10 curriculum:
- 70% current focus (new difficulty level)
- 20% spaced review (previously mastered)
- 10% future preview (one level ahead)

Components:
    - StageConfig: Configuration for each curriculum stage
    - CurriculumState: Tracks learner progress and mastery per stage
    - CurriculumMixer: Main interface for problem generation with mixing
    - STAGE_CONFIGS: Pre-defined configurations for all main stages

New Training Components (from curriculum_training_spec.md):
    - StageMetrics: Rolling window accuracy tracking (1000 samples)
    - CurriculumState (state.py): Training state with 98% graduation threshold
    - CurriculumSampler: Batch sampling with inverse mastery weighting
    - Checkpoint utilities: Save/load curriculum state

Example - Basic usage:
    >>> from olympiad_data.curriculum import CurriculumMixer
    >>> mixer = CurriculumMixer(current_stage=3)
    >>> problem = mixer.generate_single()
    >>> print(problem.stage)  # 2, 3, or 4 based on mixing

Example - With state tracking:
    >>> from olympiad_data.curriculum import CurriculumMixer, CurriculumState
    >>> state = CurriculumState()
    >>> mixer = CurriculumMixer(state=state)
    >>> batch = mixer.generate_batch_result(32)
    >>> for problem in batch.problems:
    ...     correct = evaluate(problem)
    ...     state.record_result(correct, stage=problem.stage)
    >>> if state.should_advance():
    ...     state.advance()

Example - New training system:
    >>> from olympiad_data.curriculum import (
    ...     StageMetrics, TrainingCurriculumState, CurriculumSampler,
    ...     save_curriculum_checkpoint, load_curriculum_checkpoint,
    ... )
    >>> state = TrainingCurriculumState()  # 98% graduation, 85% regression
    >>> sampler = CurriculumSampler(state)
    >>> batch = sampler.sample_batch(32)  # 70-20-10 mixing
"""

from .stages import (
    StageConfig,
    STAGE_CONFIGS,
    get_stage_config,
    get_mastery_threshold,
    get_allowed_stages,
    MAX_STAGE,
    get_substages,
    has_substages,
    is_substage,
    get_parent_stage,
)

from .progression import (
    CurriculumState,
    MasteryRecord,
    ROLLING_WINDOW_SIZE,
    MIN_WINDOW_PROBLEMS,
)

from .mixer import (
    CurriculumMixer,
    MixingWeights,
    MixerStats,
    BatchResult,
)

# New training curriculum components
from .metrics import (
    StageMetrics,
    WINDOW_SIZE,
    MIN_SAMPLES_FOR_GRADUATION,
    GROK_LOSS_THRESHOLD,
    GROK_WINDOW_SIZE,
)

from .state import (
    CurriculumState as TrainingCurriculumState,
    StageId,
    GRADUATION_THRESHOLD,
    REGRESSION_THRESHOLD,
    get_next_stage,
    get_all_stages_up_to,
    is_at_max_stage,
)

from .sampler import (
    CurriculumSampler,
    TrainingBatch,
)

from .checkpoint import (
    save_curriculum_checkpoint,
    load_curriculum_checkpoint,
    checkpoint_exists,
    get_checkpoint_info,
)

__all__ = [
    # Stage configuration
    "StageConfig",
    "STAGE_CONFIGS",
    "get_stage_config",
    "get_mastery_threshold",
    "get_allowed_stages",
    # Progression tracking (original)
    "CurriculumState",
    "MasteryRecord",
    "ROLLING_WINDOW_SIZE",
    "MIN_WINDOW_PROBLEMS",
    # Mixing (original)
    "CurriculumMixer",
    "MixingWeights",
    "MixerStats",
    "BatchResult",
    # New training curriculum (metrics.py)
    "StageMetrics",
    "WINDOW_SIZE",
    "MIN_SAMPLES_FOR_GRADUATION",
    "GROK_LOSS_THRESHOLD",
    "GROK_WINDOW_SIZE",
    # New training curriculum (state.py)
    "TrainingCurriculumState",
    "StageId",
    "GRADUATION_THRESHOLD",
    "REGRESSION_THRESHOLD",
    "get_next_stage",
    "get_all_stages_up_to",
    "is_at_max_stage",
    # Stage helper functions (from stages.py)
    "MAX_STAGE",
    "get_substages",
    "has_substages",
    "is_substage",
    "get_parent_stage",
    # New training curriculum (sampler.py)
    "CurriculumSampler",
    "TrainingBatch",
    # New training curriculum (checkpoint.py)
    "save_curriculum_checkpoint",
    "load_curriculum_checkpoint",
    "checkpoint_exists",
    "get_checkpoint_info",
]
