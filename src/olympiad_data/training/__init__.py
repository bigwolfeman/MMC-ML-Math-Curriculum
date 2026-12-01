#!/usr/bin/env python3
"""
olympiad_data.training
======================

Training infrastructure for the Olympiad-AI curriculum system.

This module provides the complete training loop implementation including:

- Grading utilities: Answer extraction and correctness computation
- Teacher Forcing: weighted-NLL training step and checkpoint I/O
- WandB integration: Experiment tracking

Teacher Forcing Example:
    >>> from olympiad_data.training import (
    ...     TeacherForcingTrainer,
    ...     TeacherForcingConfig,
    ... )
    >>> trainer = TeacherForcingTrainer(
    ...     config=TeacherForcingConfig(), generator=model, gen_optimizer=optimizer
    ... )
    >>> metrics = trainer.train_step(batch)
"""

from .grading import (
    normalize_answer,
    extract_answer,
    compute_correctness,
    grade_batch,
)

from .teacher_forcing import (
    TeacherForcingConfig,
    TeacherForcingTrainer,
    TrainingBatch,
    materialize_metrics,
)

from .token_weights import (
    TokenWeighter,
)

from .answer_weighter import (
    AnswerTokenWeighter,
)

from .wandb_logger import (
    WandBLogger,
    init_wandb,
    log_step_metrics,
    log_graduation as wandb_log_graduation,
    log_regression,
    finish_wandb,
    get_wandb_logger,
)

from .model_factory import (
    OlympiadModelConfig,
    count_parameters,
    count_parameters_by_module,
    verify_model_config,
    print_model_summary,
)


__all__ = [
    # Grading
    "normalize_answer",
    "extract_answer",
    "compute_correctness",
    "grade_batch",
    # Teacher Forcing
    "TeacherForcingConfig",
    "TeacherForcingTrainer",
    "TrainingBatch",
    "materialize_metrics",
    # Token Weighting
    "TokenWeighter",
    "AnswerTokenWeighter",
    # WandB
    "WandBLogger",
    "init_wandb",
    "log_step_metrics",
    "wandb_log_graduation",
    "log_regression",
    "finish_wandb",
    "get_wandb_logger",
    # Model Factory
    "OlympiadModelConfig",
    "count_parameters",
    "count_parameters_by_module",
    "verify_model_config",
    "print_model_summary",
]
