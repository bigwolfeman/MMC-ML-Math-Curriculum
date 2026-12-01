"""
olympiad_data.datasets
======================

PyTorch datasets for training mathematical reasoning models.

This module provides the core dataset classes for training, including:

- SyntheticMathDataset: Infinite iterator of tokenized math problems
- MaskedTokenizer: Progressive vocabulary revelation
- Collation functions: For batching samples

The dataset integrates the full olympiad_data pipeline:
    Generator -> Spinner -> Formatter -> Tokenizer -> Dataset

Example - Basic Usage:
    >>> from olympiad_data.datasets import create_training_dataset
    >>> from torch.utils.data import DataLoader
    >>>
    >>> dataset, tokenizer = create_training_dataset(stage=1)
    >>> loader = DataLoader(dataset, batch_size=32)
    >>> for batch in loader:
    ...     # batch["input_ids"], batch["attention_mask"], batch["labels"]
    ...     pass

Example - Custom Setup:
    >>> from olympiad_data.datasets import (
    ...     SyntheticMathDataset,
    ...     MaskedTokenizer,
    ...     create_collate_fn,
    ... )
    >>> from olympiad_data.curriculum import CurriculumMixer
    >>> from olympiad_data.language import WordSpinner, PHRASE_BANKS
    >>> from olympiad_data.core.formatter import ProblemFormatter
    >>> from transformers import AutoTokenizer
    >>>
    >>> # Set up components
    >>> base_tokenizer = AutoTokenizer.from_pretrained("gpt2")
    >>> tokenizer = MaskedTokenizer(base_tokenizer, tier=2)
    >>> mixer = CurriculumMixer(current_stage=1)
    >>> spinner = WordSpinner(PHRASE_BANKS)
    >>> formatter = ProblemFormatter()
    >>>
    >>> # Create dataset
    >>> dataset = SyntheticMathDataset(
    ...     tokenizer=tokenizer,
    ...     curriculum_mixer=mixer,
    ...     word_spinner=spinner,
    ...     formatter=formatter,
    ... )
"""

from .synthetic import (
    SyntheticMathDataset,
    create_training_dataset,
    TokenizedSample,
)

from .tokenizer import (
    MaskedTokenizer,
    VocabularyTier,
    TIER_TOKENS,
    STAGE_TO_TIER,
    get_tier_for_stage,
)

from .collate import (
    math_collate_fn,
    create_collate_fn,
    BatchedSamples,
    pad_sequence_custom,
)

from .shard_manager import (
    ShardManager,
    Shard,
    ShardConfig,
    ShardStats,
)

from .batching import (
    DynamicBatchingConfig,
    TokenBudgetPlan,
    WindowedTokenBudgetBatcher,
    collate_records,
)

from .curriculum_sampler import (
    CurriculumSampler,
    SamplerConfig,
    SamplerBatch,
)

from .async_loader import (
    AsyncCurriculumLoader,
    PrefetchedBatch,
    DataLoaderWrapper,
)


__all__ = [
    # Dataset
    "SyntheticMathDataset",
    "create_training_dataset",
    "TokenizedSample",
    # Tokenizer
    "MaskedTokenizer",
    "VocabularyTier",
    "TIER_TOKENS",
    "STAGE_TO_TIER",
    "get_tier_for_stage",
    # Collation
    "math_collate_fn",
    "create_collate_fn",
    "BatchedSamples",
    "pad_sequence_custom",
    # Shard Manager (high-performance)
    "ShardManager",
    "Shard",
    "ShardConfig",
    "ShardStats",
    # Token-budget batching
    "DynamicBatchingConfig",
    "TokenBudgetPlan",
    "WindowedTokenBudgetBatcher",
    "collate_records",
    # Curriculum Sampler
    "CurriculumSampler",
    "SamplerConfig",
    "SamplerBatch",
    # Async Loader (high-performance)
    "AsyncCurriculumLoader",
    "PrefetchedBatch",
    "DataLoaderWrapper",
]
