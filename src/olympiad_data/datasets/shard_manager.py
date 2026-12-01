"""
ShardManager - RAM-cached problem shards for high-throughput training.

This module provides ShardManager, the performance backbone for training.
It pre-generates and caches tokenized problems in RAM, eliminating the
CPU bottleneck of on-the-fly generation.

Architecture:
    ┌─────────────────────────────────────────────────────────┐
    │                   ShardManager                           │
    │  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
    │  │ Stage 1  │  │ Stage 2  │  │ Stage N  │  ...          │
    │  │ Shard    │  │ Shard    │  │ Shard    │              │
    │  │ 10K probs│  │ 10K probs│  │ 10K probs│              │
    │  └──────────┘  └──────────┘  └──────────┘              │
    │        ↓ Async regeneration when depleted               │
    └─────────────────────────────────────────────────────────┘

Key Features:
- Pre-tokenized tensors ready for GPU transfer
- Background thread regenerates depleted shards
- Multi-stage support for 70-20-10 curriculum mixing
- Memory-efficient: only active stages cached
- Thread-safe for concurrent access

Example:
    >>> from olympiad_data.datasets import ShardManager
    >>> manager = ShardManager(
    ...     tokenizer=tokenizer,
    ...     word_spinner=spinner,
    ...     formatter=formatter,
    ...     shard_size=10000,
    ... )
    >>> manager.warmup(stages=[1, 2])  # Pre-generate shards
    >>> sample = manager.get_sample(stage=1)  # Fast RAM lookup
"""

from __future__ import annotations

import json
import hashlib
import logging
import multiprocessing as mp
import os
import threading
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, Future
from dataclasses import asdict, is_dataclass
from dataclasses import dataclass, field, replace
from pathlib import Path
from queue import Queue, Empty
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple, TYPE_CHECKING

import torch

# Import generators to trigger registration (must happen before using GeneratorRegistry)
import olympiad_data.generators  # noqa: F401
from olympiad_data.core.record_format import RecordFormatConfig
from olympiad_data.datasets.sample_draw import spin_sample, stage_digit_limits
from olympiad_data.core.constants import (
    DEFAULT_GENERATION_DIFFICULTY,
    normalize_generation_difficulty,
)
# The sample length gate lives in `synthetic` so the on-the-fly dataset and
# this shard path share ONE token-length rule (repair-queue D-9).
from olympiad_data.datasets.synthetic import (
    DEFAULT_MAX_LENGTH_ATTEMPTS,
    LENGTH_GATE_POLICIES,
    LengthGateTelemetry,
    SampleTooLongError,
    answer_span_mask,
    check_token_length,
    clip_tokenized_sample,
)

if TYPE_CHECKING:
    from olympiad_data.generators.base import ProblemGenerator
    from olympiad_data.language import WordSpinner
    from olympiad_data.core.formatter import ProblemFormatter


__all__ = [
    "ShardManager",
    "Shard",
    "ShardConfig",
    "ShardStats",
]


logger = logging.getLogger(__name__)


def _stable_stage_seed(stage: int | str) -> int:
    digest = hashlib.blake2b(str(stage).encode("utf-8"), digest_size=8).digest()
    return int.from_bytes(digest, "little")


@dataclass
class ShardConfig:
    """
    Configuration for shard generation.

    Attributes:
        shard_size: Number of problems per shard (default 10000)
        max_seq_len: Maximum sequence length for tokenization
        prefetch_threshold: Regenerate when usage exceeds this % (default 0.8)
        num_workers: Background workers for generation (default 2)
        max_cached_shards: Maximum shards to keep in memory (default 15)
        generation_workers: Parallel workers for sample generation within a shard (default 4)
        require_certification: If True, every sample must pass certification
            before word spinning, formatting, or tokenization.
        min_certification_level: Optional minimum certification level passed to
            the certification package.
        certification_manifest: If True in certified mode, write an accepted
            report summary manifest per generated shard.
        certification_manifest_dir: Directory for certification manifests.
            Defaults to data/certification_manifests when certification is
            required and manifests are enabled.
        quarantine_dir: Optional directory for rejected sample diagnostics.
        max_certification_attempts: Bounded attempts per shard slot before
            certified generation fails closed.
        enforce_length_gate: If True (default), a formatted sample longer than
            max_seq_len is REJECTED and resampled instead of right-clipped.
            The clip lands on the trailing `<|A|>...<|/A|>` block, and answer
            tokens carry 10-15x loss weight, so clipping puts that weighting on
            an amputated answer (repair-queue D-9). Set False only to
            reproduce the pre-repair behaviour.
        max_length_attempts: Bounded resample budget per shard slot. Bounded so
            a stage that can NEVER fit surfaces instead of spinning forever.
        length_gate_policy: What happens once that budget is exhausted --
            "clip" (right-truncate, but counted in telemetry and logged at
            ERROR naming the stage) or "error" (fail closed, raising
            SampleTooLongError). Default "clip" preserves shard shape and lets
            a run continue while making the loss visible; the real fix for a
            structurally-overlong stage is per-stage instance shrinking.
    """
    shard_size: int = 10000
    max_seq_len: int = 512
    prefetch_threshold: float = 0.8
    num_workers: int = 2
    max_cached_shards: int = 15
    generation_workers: int = 1  # Parallel sample generation within a shard (keep low to avoid CPU contention)
    # Priority-warmup fan-out across PROCESSES. Certified generation is pure-Python
    # (GIL-bound), so a multi-substage warmup (e.g. a stage's mixed preview over all
    # its substages) is serialized on one core unless generated in separate processes.
    # 0 = auto (cpu_count-2). 1 or negative disables (sequential). Only used when a
    # warmup entails >= 2 fresh shards at once.
    parallel_warmup_workers: int = 0
    require_certification: bool = False
    min_certification_level: str | None = None
    certification_policy: str | None = "olympiad_certified"
    certification_manifest: bool = True
    certification_manifest_dir: Path | None = None
    quarantine_dir: Path | None = None
    max_certification_attempts: int = 3
    enforce_length_gate: bool = True
    max_length_attempts: int = DEFAULT_MAX_LENGTH_ATTEMPTS
    length_gate_policy: str = "clip"


def _certify_problem_for_training(
    problem: Any,
    *,
    required_level: Any = None,
    policy: Any = "olympiad_certified",
) -> Any:
    """Call the certification package lazily so legacy sharding has no dependency."""
    try:
        from olympiad_data.certification import certify_problem
    except ImportError as exc:
        raise RuntimeError(
            "require_certification=True but olympiad_data.certification is not available"
        ) from exc

    return certify_problem(problem, required_level=required_level, policy=policy)


def _unwrap_certified_problem(certified: Any) -> Any:
    """Accept either CertifiedProblem-like wrappers or a direct Problem."""
    return getattr(certified, "problem", certified)


def _json_safe(value: Any) -> Any:
    """Convert dataclass/enums/tuples into JSON-safe manifest values."""
    if is_dataclass(value):
        return _json_safe(asdict(value))
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    if hasattr(value, "value"):
        return _json_safe(value.value)
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


@dataclass
class ShardStats:
    """
    Statistics for shard usage.

    Attributes:
        stage: Stage number for this shard
        total_samples: Total samples generated
        samples_consumed: Samples returned to training
        regeneration_count: Times this shard was regenerated
        generation_time_ms: Time to generate in milliseconds
        last_access: Timestamp of last access
    """
    stage: int
    total_samples: int = 0
    samples_consumed: int = 0
    regeneration_count: int = 0
    generation_time_ms: float = 0.0
    last_access: float = field(default_factory=time.time)

    @property
    def usage_ratio(self) -> float:
        """Ratio of consumed to total samples."""
        if self.total_samples == 0:
            return 1.0
        return self.samples_consumed / self.total_samples


class Shard:
    """
    A RAM-cached collection of pre-tokenized problems.

    Each shard contains pre-tokenized samples for a single curriculum
    stage, ready for immediate GPU transfer. Shards are indexed for
    random access and track consumption for regeneration triggering.

    Attributes:
        stage: Curriculum stage (1-11)
        input_ids: Tensor of token IDs [shard_size, seq_len]
        attention_mask: Tensor of attention masks [shard_size, seq_len]
        labels: Tensor of labels [shard_size, seq_len]
        problem_types: List of problem type strings
        difficulties: Tensor of difficulty values [shard_size]

    Note: seq_len is dynamically determined per shard based on the actual
    maximum sequence length in that batch, not the configured max_seq_len.
    This eliminates padding waste and prevents distribution shift.

    The shard maintains an internal cursor for sequential access and
    supports both sequential and random indexing.
    """

    def __init__(
        self,
        stage: int,
        input_ids: torch.Tensor,
        attention_mask: torch.Tensor,
        labels: torch.Tensor,
        problem_types: List[str],
        difficulties: torch.Tensor,
        generation_epoch: int = 0,
        permutation_seed: int | None = None,
        answer_mask: torch.Tensor | None = None,
    ):
        """
        Initialize a Shard.

        Args:
            stage: Curriculum stage (1-11)
            input_ids: Token IDs tensor [N, seq_len]
            attention_mask: Attention mask tensor [N, seq_len]
            labels: Labels tensor [N, seq_len]
            problem_types: Problem type identifiers
            difficulties: Difficulty values [N]
            generation_epoch: Monotonic per-stage shard generation number
            permutation_seed: Optional seed for a local, reproducible sample order
            answer_mask: bool [N, seq_len], True on the tokens of the boxed
                answer content (think_boxed record format only; None in the
                <|A|> formats, whose answer span is found from the tag ids)
        """
        if answer_mask is not None and answer_mask.shape != input_ids.shape:
            raise ValueError(
                f"answer_mask shape {tuple(answer_mask.shape)} != input_ids shape {tuple(input_ids.shape)}"
            )
        self.stage = stage
        self.generation_epoch = int(generation_epoch)
        self.input_ids = input_ids
        self.attention_mask = attention_mask
        self.labels = labels
        self.answer_mask = answer_mask
        self.problem_types = problem_types
        self.difficulties = difficulties

        self._cursor = 0
        self._size = input_ids.size(0)
        self._lock = threading.Lock()

        # Shuffle indices for random access
        if permutation_seed is None:
            self._indices = torch.randperm(self._size)
        else:
            permutation_rng = torch.Generator(device="cpu")
            permutation_rng.manual_seed(int(permutation_seed) & ((1 << 63) - 1))
            self._indices = torch.randperm(self._size, generator=permutation_rng)

    def __len__(self) -> int:
        """Number of samples in the shard."""
        return self._size

    @property
    def consumed(self) -> int:
        """Number of samples consumed."""
        with self._lock:
            return self._cursor

    @property
    def remaining(self) -> int:
        """Number of samples remaining."""
        return self._size - self.consumed

    @property
    def usage_ratio(self) -> float:
        """Ratio of consumed samples."""
        return self.consumed / self._size if self._size > 0 else 1.0

    def get_sample(self) -> Dict[str, Any]:
        """
        Get next sample from the shard.

        Uses shuffled indices for pseudo-random access while maintaining
        sequential cursor for consumption tracking.

        Returns:
            Dictionary with input_ids, attention_mask, labels, stage, problem_type
        """
        with self._lock:
            if self._cursor >= self._size:
                # Reshuffle and reset for next epoch
                self._indices = torch.randperm(self._size)
                self._cursor = 0

            idx = self._indices[self._cursor].item()
            self._cursor += 1

        sample = {
            "input_ids": self.input_ids[idx],
            "attention_mask": self.attention_mask[idx],
            "labels": self.labels[idx],
            "stage": self.stage,
            "problem_type": self.problem_types[idx],
            "difficulty": self.difficulties[idx].item(),
        }
        if self.answer_mask is not None:
            sample["answer_mask"] = self.answer_mask[idx]
        return sample

    def get_batch(self, batch_size: int) -> Dict[str, Any]:
        """
        Get a batch of samples from the shard.

        Args:
            batch_size: Number of samples to return

        Returns:
            Dictionary with batched tensors
        """
        with self._lock:
            # Handle wraparound
            if self._cursor + batch_size > self._size:
                self._indices = torch.randperm(self._size)
                self._cursor = 0

            batch_indices = self._indices[self._cursor:self._cursor + batch_size]
            self._cursor += batch_size

        # PERF: Convert indices to list once to avoid repeated .item() calls
        indices_list = batch_indices.tolist()
        batch = {
            "input_ids": self.input_ids[batch_indices],
            "attention_mask": self.attention_mask[batch_indices],
            "labels": self.labels[batch_indices],
            "stages": [self.stage] * batch_size,
            "problem_types": [self.problem_types[i] for i in indices_list],
            "difficulties": self.difficulties[batch_indices],
        }
        if self.answer_mask is not None:
            batch["answer_mask"] = self.answer_mask[batch_indices]
        return batch

    def reset(self) -> None:
        """Reset cursor and reshuffle."""
        with self._lock:
            self._cursor = 0
            self._indices = torch.randperm(self._size)

    def state_dict(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "cursor": int(self._cursor),
                "indices": self._indices.clone(),
                "size": int(self._size),
                "generation_epoch": int(self.generation_epoch),
            }

    def load_state_dict(self, state: Dict[str, Any]) -> None:
        state_epoch = int(state.get("generation_epoch", self.generation_epoch))
        if state_epoch != self.generation_epoch:
            raise ValueError(
                "checkpoint shard generation epoch does not match regenerated shard: "
                f"checkpoint={state_epoch} runtime={self.generation_epoch}"
            )
        indices = state["indices"]
        if torch.is_tensor(indices):
            indices = indices.detach().cpu().to(torch.long)
        else:
            indices = torch.as_tensor(indices, dtype=torch.long)
        cursor = int(state["cursor"])
        if int(state["size"]) != self._size or indices.shape != (self._size,):
            raise ValueError("checkpoint shard size/permutation does not match regenerated shard")
        if cursor < 0 or cursor > self._size:
            raise ValueError(f"checkpoint shard cursor out of range: {cursor}")
        if not torch.equal(torch.sort(indices).values, torch.arange(self._size)):
            raise ValueError("checkpoint shard permutation is invalid")
        with self._lock:
            self._indices = indices.clone()
            self._cursor = cursor

    def memory_bytes(self) -> int:
        """Estimate memory usage in bytes."""
        return (
            self.input_ids.element_size() * self.input_ids.numel() +
            self.attention_mask.element_size() * self.attention_mask.numel() +
            self.labels.element_size() * self.labels.numel() +
            self.difficulties.element_size() * self.difficulties.numel() +
            (0 if self.answer_mask is None else self.answer_mask.numel())
        )


# =============================================================================
# Parallel priority-warmup workers (spawn processes; sidestep the GIL)
# =============================================================================
# Per-worker process-global generation context, built ONCE per worker via the
# ProcessPoolExecutor initializer (heavy tokenizer/formatter/generators loaded
# once, then reused for every shard that worker handles). Uses 'spawn' (fork +
# the HF Rust tokenizer can deadlock, and the parent holds a live CUDA context).
_WARMUP_WK: Dict[str, Any] = {}


def _warmup_worker_init(tokenizer_name: str, format_mode: str, seed: Optional[int],
                        config: "ShardConfig",
                        record_format: Optional[RecordFormatConfig] = None) -> None:
    """Build a per-worker ShardManager identical to the parent's generation path.

    Shards are tokenized with the BASE tokenizer (the compact/masked vocab is
    applied later at model output), so rebuilding via build_augmented_tokenizer
    reproduces byte-for-byte identical token ids.
    """
    from olympiad_data.vocab import build_augmented_tokenizer
    from olympiad_data.language import create_spinner

    tokenizer, formatter = build_augmented_tokenizer(
        tokenizer_name=tokenizer_name, format_mode=format_mode, verbose=False,
        record_format=record_format,
    )
    _WARMUP_WK["manager"] = ShardManager(
        tokenizer=tokenizer,
        word_spinner=create_spinner(seed=seed or 0),
        formatter=formatter,
        config=config,
        seed=seed,
    )


def _warmup_worker_generate(task: Tuple[Any, float, int]) -> Dict[str, Any]:
    """Generate one shard for (stage, difficulty, generation_epoch) in a worker.

    Returns picklable pieces (Shard holds a threading.Lock, so the object itself
    is not returned); the parent reconstructs the Shard deterministically.
    """
    stage, difficulty, generation_epoch = task
    manager = _WARMUP_WK["manager"]
    shard = manager._generate_shard(stage, difficulty, generation_epoch=generation_epoch)
    return {
        "stage": stage,
        "input_ids": shard.input_ids,
        "attention_mask": shard.attention_mask,
        "labels": shard.labels,
        "answer_mask": shard.answer_mask,
        "problem_types": shard.problem_types,
        "difficulties": shard.difficulties,
        "generation_epoch": shard.generation_epoch,
        # Length-gate counters die with the worker process unless returned.
        "length_gate": manager.length_gate.snapshot(),
    }


class ShardManager:
    """
    Manager for RAM-cached training shards.

    ShardManager is the performance backbone of the training pipeline.
    It pre-generates and caches tokenized problems in RAM, providing
    near-instant sample retrieval without CPU generation overhead.

    The manager supports:
    - Multi-stage caching for 70-20-10 curriculum mixing
    - Background regeneration of depleted shards
    - Memory management with configurable limits
    - Thread-safe concurrent access

    Lifecycle:
        1. Initialize with tokenizer and formatters
        2. Call warmup() to pre-generate initial shards
        3. Call get_sample(stage) during training
        4. Manager automatically regenerates depleted shards

    Example:
        >>> manager = ShardManager(
        ...     tokenizer=tokenizer,
        ...     word_spinner=spinner,
        ...     formatter=formatter,
        ... )
        >>> manager.warmup(stages=[1])
        >>> for step in range(1000):
        ...     sample = manager.get_sample(stage=1)
        ...     # Train on sample
    """

    def __init__(
        self,
        tokenizer: Any,
        word_spinner: "WordSpinner",
        formatter: "ProblemFormatter",
        config: Optional[ShardConfig] = None,
        seed: Optional[int] = None,
    ):
        """
        Initialize ShardManager.

        Args:
            tokenizer: Tokenizer instance (MaskedTokenizer or HuggingFace)
            word_spinner: WordSpinner for linguistic variation
            formatter: ProblemFormatter for output formatting
            config: ShardConfig for tuning parameters
            seed: Random seed for reproducibility
        """
        # Store masked tokenizer reference for vocab mask
        self.masked_tokenizer = tokenizer if hasattr(tokenizer, 'get_vocab_mask') else None

        # Use base tokenizer for encoding (no input masking!)
        if hasattr(tokenizer, 'get_base_tokenizer'):
            self.tokenizer = tokenizer.get_base_tokenizer()
            logger.debug("Using base tokenizer for encoding (vocab mask applied at output)")
        else:
            self.tokenizer = tokenizer

        self.word_spinner = word_spinner
        self.formatter = formatter
        self.config = config or ShardConfig()
        self.seed = seed

        if self.config.length_gate_policy not in LENGTH_GATE_POLICIES:
            raise ValueError(
                f"length_gate_policy must be one of {LENGTH_GATE_POLICIES}, "
                f"got {self.config.length_gate_policy!r}"
            )
        if self.config.max_length_attempts < 1:
            raise ValueError(
                f"max_length_attempts must be >= 1, got {self.config.max_length_attempts}"
            )
        #: Sample-length rejection/exhaustion counters (repair-queue D-9). The
        #: visibility half of the gate: a stage that cannot fit under
        #: max_seq_len shows up here instead of being silently clipped.
        self.length_gate = LengthGateTelemetry()

        # Shard storage
        self._shards: Dict[int | str, Shard] = {}
        self._shard_lock = threading.RLock()

        # Statistics
        self._stats: Dict[int | str, ShardStats] = {}

        # A generation epoch identifies the data content of a shard. Epochs are
        # monotonically increasing per stage, so depletion produces fresh data,
        # while checkpoint restore can reconstruct the exact resident shard.
        self._next_generation_epochs: Dict[int | str, int] = {}
        self._committed_generation_epochs: Dict[int | str, int] = {}

        # Background regeneration
        self._executor = ThreadPoolExecutor(
            max_workers=self.config.num_workers,
            thread_name_prefix="shard_gen"
        )
        self._pending_regenerations: Dict[int | str, Future] = {}
        self._shutdown = False

        # Get special token IDs
        self._setup_tokens()

        logger.debug(
            f"ShardManager initialized: shard_size={self.config.shard_size}, "
            f"max_seq_len={self.config.max_seq_len}"
        )

    def _enforce_cache_limit_locked(self, *, protected: Set[int | str] = frozenset()) -> None:
        """Evict least-recently-used resident shards until the configured cap holds."""
        limit = max(1, int(self.config.max_cached_shards))
        while len(self._shards) > limit:
            candidates = [stage for stage in self._shards if stage not in protected]
            if not candidates:
                raise RuntimeError(
                    f"cannot enforce max_cached_shards={limit}; all resident shards are protected"
                )
            victim = min(
                candidates,
                key=lambda stage: self._stats.get(stage, ShardStats(stage=stage)).last_access,
            )
            del self._shards[victim]
            self._stats.pop(victim, None)
            logger.debug("Evicted LRU shard for stage %s", victim)

    def _claim_generation_epoch(self, stage: int | str) -> int:
        """Reserve a unique generation epoch for one stage."""
        with self._shard_lock:
            epoch = int(self._next_generation_epochs.get(stage, 0))
            self._next_generation_epochs[stage] = epoch + 1
            return epoch

    def _commit_generation_epoch_locked(self, shard: Shard) -> None:
        """Record an installed shard as the latest committed stage epoch."""
        stage = shard.stage
        epoch = int(shard.generation_epoch)
        self._committed_generation_epochs[stage] = max(
            epoch,
            int(self._committed_generation_epochs.get(stage, -1)),
        )
        self._next_generation_epochs[stage] = max(
            epoch + 1,
            int(self._next_generation_epochs.get(stage, 0)),
        )

    def _setup_tokens(self) -> None:
        """Set up special token IDs."""
        if hasattr(self.tokenizer, "pad_token_id"):
            self.pad_token_id = self.tokenizer.pad_token_id or 0
        else:
            self.pad_token_id = 0

        if hasattr(self.tokenizer, "eos_token_id"):
            self.eos_token_id = self.tokenizer.eos_token_id
        else:
            self.eos_token_id = None

    def warmup(
        self,
        stages: List[int],
        difficulty: float = DEFAULT_GENERATION_DIFFICULTY,
        progress_callback: Optional[callable] = None,
        priority_stages: Optional[List[int]] = None,
    ) -> None:
        """
        Pre-generate shards for specified stages.

        Priority stages (if specified) are generated synchronously first,
        then remaining stages are generated in background threads to allow
        training to start immediately.

        Args:
            stages: List of curriculum stages to generate
            difficulty: Base difficulty for generation
            progress_callback: Optional callback(stage, progress) for UI
            priority_stages: Stages to generate synchronously before returning.
                If None, ALL stages are generated synchronously (legacy behavior).
        """
        difficulty = normalize_generation_difficulty(difficulty)
        stages_to_generate = [s for s in stages if s not in self._shards]

        if not stages_to_generate:
            logger.debug("All shards already exist, skipping warmup")
            return

        if priority_stages is not None:
            # Split into priority (sync) and background (async)
            priority_set = set(str(s) for s in priority_stages)
            sync_stages = [s for s in stages_to_generate if str(s) in priority_set]
            async_stages = [s for s in stages_to_generate if str(s) not in priority_set]
        else:
            # Legacy behavior: all synchronous
            sync_stages = stages_to_generate
            async_stages = []

        total = len(stages_to_generate)
        generated = 0

        # Generate priority stages synchronously
        if sync_stages:
            logger.debug(
                "Warming up %d priority shards synchronously (%d background)",
                len(sync_stages),
                len(async_stages),
            )
            n_workers = self._parallel_warmup_worker_count(len(sync_stages))
            if n_workers >= 2:
                # GIL-bound certified generation: fan the fresh shards across
                # processes so a mixed multi-substage warmup doesn't serialize on
                # one core. Falls back to sequential on any failure.
                self._parallel_warmup_priority(
                    sync_stages, difficulty, n_workers, progress_callback, total
                )
                generated += len(sync_stages)
            else:
                for stage in sync_stages:
                    self._warmup_single_stage(stage, difficulty)
                    generated += 1
                    if progress_callback:
                        progress_callback(stage, generated / total)

        # Generate remaining stages in background
        if async_stages:
            logger.debug("Queuing %d background shards for generation", len(async_stages))
            for stage in async_stages:
                future = self._executor.submit(
                    self._warmup_single_stage, stage, difficulty
                )
                with self._shard_lock:
                    self._pending_regenerations[stage] = future

    def _warmup_single_stage(self, stage: int, difficulty: float) -> None:
        """Generate and store a single shard for warmup."""
        if stage in self._shards:
            return

        logger.debug("Generating shard for stage %s", stage)
        start = time.time()

        shard = self._generate_shard(stage, difficulty)

        with self._shard_lock:
            self._shards[stage] = shard
            self._commit_generation_epoch_locked(shard)
            self._stats[stage] = ShardStats(
                stage=stage,
                total_samples=len(shard),
                generation_time_ms=(time.time() - start) * 1000,
            )
            self._enforce_cache_limit_locked(protected={stage})

        logger.debug(
            f"Stage {stage} shard ready: {len(shard)} samples, "
            f"{shard.memory_bytes() / 1e6:.1f} MB"
        )

    def _parallel_warmup_worker_count(self, n_stages: int) -> int:
        """Resolve the process fan-out for a priority warmup of ``n_stages`` shards.

        Returns 1 (sequential) when disabled, single-shard, or single-core.
        """
        configured = int(getattr(self.config, "parallel_warmup_workers", 0))
        if configured == 1 or configured < 0 or n_stages < 2:
            return 1
        # Pool startup (spawn + a per-worker tokenizer load) costs a few seconds,
        # so parallelism only pays off when the sequential generation would clearly
        # exceed that. Gate on total sample volume: cheap/small warmups (e.g.
        # eval-size shards) stay sequential and never regress. Measured: 6x400
        # certified was slower parallel (0.2x), 6x10000 was 2.3x faster.
        if n_stages * int(self.config.shard_size) < 30_000:
            return 1
        if configured >= 2:
            cap = configured
        else:  # 0 => auto
            cap = max(1, (os.cpu_count() or 2) - 2)
        return max(1, min(n_stages, cap))

    def _parallel_warmup_priority(
        self,
        sync_stages: List[int],
        difficulty: float,
        n_workers: int,
        progress_callback: Optional[callable] = None,
        total: Optional[int] = None,
    ) -> None:
        """Generate priority warmup shards across processes (GIL-bound generation).

        Generation epochs are claimed in the PARENT (preserving the exact epoch
        bookkeeping and thus byte-identical shards vs the sequential path); each
        worker generates one shard for its assigned (stage, epoch). On ANY failure
        the whole batch falls back to sequential generation so training never
        stalls on a broken pool.
        """
        tasks: List[Tuple[Any, float, int]] = []
        for stage in sync_stages:
            if stage in self._shards:
                continue
            epoch = self._claim_generation_epoch(stage)
            tasks.append((stage, difficulty, epoch))
        if not tasks:
            return

        tokenizer_name = getattr(self.tokenizer, "name_or_path", "bigcode/starcoder2-15b")
        format_mode = getattr(self.formatter, "format_mode", "structured")
        # The think_boxed formatter is rebuilt in the worker from its config
        # (build_augmented_tokenizer adds the same tokens, so the ids agree).
        record_format = getattr(self.formatter, "record_format", None)
        worker_record_format = None if record_format is None else record_format.config
        if worker_record_format is not None:
            format_mode = "structured"
        # Workers must not write certification manifests (parent owns that path and
        # concurrent writers would race); warmup previews are transient anyway.
        worker_config = replace(self.config, certification_manifest=False)

        done = 0
        try:
            ctx = mp.get_context("spawn")
            with ProcessPoolExecutor(
                max_workers=n_workers,
                mp_context=ctx,
                initializer=_warmup_worker_init,
                initargs=(tokenizer_name, format_mode, self.seed, worker_config, worker_record_format),
            ) as pool:
                for result in pool.map(_warmup_worker_generate, tasks):
                    self._store_parallel_shard(result)
                    done += 1
                    if progress_callback and total:
                        progress_callback(result["stage"], done / total)
            logger.debug("Parallel warmup generated %d shards across %d workers",
                         done, n_workers)
        except Exception as exc:  # noqa: BLE001 - resilient fallback, surfaced loudly
            logger.warning(
                "Parallel warmup failed after %d/%d shards (%s: %s); "
                "falling back to sequential for the remainder",
                done, len(tasks), type(exc).__name__, exc,
            )
            for stage, diff, epoch in tasks:
                if stage in self._shards:
                    continue
                shard = self._generate_shard(stage, diff, generation_epoch=epoch)
                self._store_generated_shard(stage, shard)

    def _store_parallel_shard(self, result: Dict[str, Any]) -> None:
        """Reconstruct a Shard from worker pieces and store it (parent-side)."""
        stage = result["stage"]
        generation_epoch = int(result["generation_epoch"])
        worker_gate = result.get("length_gate")
        if worker_gate:
            self.length_gate.merge(worker_gate)
        # Recompute the exact permutation seed the sequential path uses so the
        # in-shard sample order is identical (shard_manager._generate_shard:896).
        stage_seed = _stable_stage_seed(stage)
        epoch_seed = (self.seed or 0) + stage_seed + generation_epoch * 0x9E3779B97F4A7C15
        shard = Shard(
            stage=stage,
            input_ids=result["input_ids"],
            attention_mask=result["attention_mask"],
            labels=result["labels"],
            problem_types=result["problem_types"],
            difficulties=result["difficulties"],
            generation_epoch=generation_epoch,
            permutation_seed=epoch_seed + 0x51A4D,
            answer_mask=result["answer_mask"],
        )
        self._store_generated_shard(stage, shard)

    def _store_generated_shard(self, stage: Any, shard: "Shard") -> None:
        """Install a freshly generated shard into the cache (shared by both paths)."""
        with self._shard_lock:
            self._shards[stage] = shard
            self._commit_generation_epoch_locked(shard)
            self._stats[stage] = ShardStats(
                stage=stage,
                total_samples=len(shard),
                generation_time_ms=0.0,
            )
            self._enforce_cache_limit_locked(protected={stage})

    def _generate_shard(
        self,
        stage: int | str,
        difficulty: float = DEFAULT_GENERATION_DIFFICULTY,
        *,
        generation_epoch: int | None = None,
    ) -> Shard:
        """
        Generate a single shard for a stage with dynamic padding.

        This method uses dynamic padding: it generates all problems first,
        finds the actual maximum sequence length in the batch, then allocates
        tensors to that actual length (capped at config.max_seq_len). This
        eliminates padding waste and prevents distribution shift between
        training (padding-heavy) and generation (no padding).

        Args:
            stage: Curriculum stage
            difficulty: Base difficulty
            generation_epoch: Exact per-stage generation to build. When omitted,
                reserve the next fresh epoch from the live training stream.

        Returns:
            Generated Shard instance
        """
        from olympiad_data.generators.registry import GeneratorRegistry

        difficulty = normalize_generation_difficulty(difficulty)
        if generation_epoch is None:
            generation_epoch = self._claim_generation_epoch(stage)
        generation_epoch = int(generation_epoch)
        if generation_epoch < 0:
            raise ValueError(f"generation_epoch must be non-negative, got {generation_epoch}")

        # Get generators for this stage
        generators = GeneratorRegistry.for_stage(stage)
        if not generators:
            raise RuntimeError(f"No generators registered for stage {stage}")

        # Digit constraints: the same limits the tool-record emitter draws under (sample_draw)
        stage_max_digits, stage_min_digits = stage_digit_limits(stage)

        shard_size = self.config.shard_size
        max_seq_len = self.config.max_seq_len
        generation_workers = self.config.generation_workers

        import random

        if self.config.require_certification and self.config.max_certification_attempts < 1:
            raise ValueError("max_certification_attempts must be >= 1 in certified mode")

        # Pre-generate generator assignments with single RNG (thread-safe prep)
        stage_seed = _stable_stage_seed(stage)
        epoch_seed = (
            (self.seed or 0)
            + stage_seed
            + generation_epoch * 0x9E3779B97F4A7C15
        )
        rng = random.Random(epoch_seed)
        generator_assignments = [rng.choice(generators) for _ in range(shard_size)]

        # Helper function for parallel sample generation
        def generate_single_sample(idx: int) -> Tuple[Dict[str, Any], str, float, Dict[str, Any] | None]:
            """Generate a single sample (thread-safe)."""
            cert_attempts = (
                self.config.max_certification_attempts
                if self.config.require_certification
                else 1
            )
            length_attempts = (
                self.config.max_length_attempts if self.config.enforce_length_gate else 1
            )
            # SEPARATE budgets, deliberately. A certification rejection and a
            # length rejection are different failures; charging them to one
            # counter would silently widen the certification retry budget.
            local_rng = random.Random(epoch_seed + idx)
            last_error: Exception | None = None
            # (tokens, problem_type, difficulty, report_summary, token_len)
            last_overlong: Tuple[Dict[str, Any], str, float, Dict[str, Any] | None, int] | None = None
            attempt = 0
            cert_used = 0
            length_used = 0

            while cert_used < cert_attempts and length_used < length_attempts:
                problem = None
                try:
                    generator = (
                        generator_assignments[idx]
                        if attempt == 0
                        else local_rng.choice(generators)
                    )
                    attempt += 1

                    # Generate problem with stage digit constraints
                    problem = generator.generate(
                        difficulty=difficulty,
                        max_digits=stage_max_digits,
                        min_digits=stage_min_digits,
                        _rng=local_rng,
                    )

                    report_summary: Dict[str, Any] | None = None
                    if self.config.require_certification:
                        certified = _certify_problem_for_training(
                            problem,
                            required_level=self.config.min_certification_level,
                            policy=self.config.certification_policy,
                        )
                        problem = _unwrap_certified_problem(certified)
                        report = getattr(certified, "report", None)
                        if report is None:
                            raise RuntimeError(
                                "Certification returned no report for accepted sample"
                            )
                        report_summary = self._certification_report_summary(
                            report,
                            problem=problem,
                            sample_index=idx,
                        )

                    # Apply word spinning
                    spun_problem = spin_sample(self.word_spinner, problem, sample_seed=epoch_seed + idx)

                    # Format
                    formatted = self.formatter.format(spun_problem)

                    # Tokenize
                    tokens = self._tokenize(formatted)

                    # LENGTH GATE: reject-and-resample rather than clip. The
                    # cut is right-side and the answer block is last, so a
                    # clipped sample teaches an amputated answer at 10-15x
                    # weight. An overlong draw is NOT an exception -- it is a
                    # counted rejection that costs one attempt.
                    if self.config.enforce_length_gate:
                        verdict = check_token_length(tokens["input_ids"], max_seq_len)
                        if not verdict.fits:
                            length_used += 1
                            self.length_gate.record_rejection(stage, verdict.token_len)
                            last_overlong = (
                                tokens,
                                problem.problem_type,
                                problem.difficulty,
                                report_summary,
                                verdict.token_len,
                            )
                            continue

                    return tokens, problem.problem_type, problem.difficulty, report_summary

                except Exception as e:
                    last_error = e
                    cert_used += 1
                    if self.config.require_certification:
                        self._quarantine_rejection(
                            stage=stage,
                            sample_index=idx,
                            attempt=attempt - 1,
                            error=e,
                            problem=problem,
                        )
                        continue

                logger.warning(f"Error generating sample {idx}: {e}")
                return {
                    "input_ids": torch.tensor([self.pad_token_id], dtype=torch.long),
                    "attention_mask": torch.tensor([0], dtype=torch.long),
                    "labels": torch.tensor([-100], dtype=torch.long),
                }, "error", DEFAULT_GENERATION_DIFFICULTY, None

            if last_overlong is not None:
                # Every attempt overflowed. Never silent: count it, name the
                # stage, then apply the configured policy.
                tokens, ptype, diff, report_summary, token_len = last_overlong
                self.length_gate.record_exhaustion(stage, token_len)
                logger.error(
                    "Length gate exhausted for stage %s sample %d after %d attempts: "
                    "%d tokens > max_seq_len=%d. The right-side cut removes the "
                    "answer block; this stage needs a smaller instance.",
                    stage, idx, length_used, token_len, max_seq_len,
                )
                if self.config.length_gate_policy == "error":
                    raise SampleTooLongError(
                        f"stage {stage} sample {idx}: {token_len} tokens exceeds "
                        f"max_seq_len={max_seq_len} after {length_used} attempts"
                    )
                return (
                    clip_tokenized_sample(tokens, max_seq_len),
                    ptype,
                    diff,
                    report_summary,
                )

            raise RuntimeError(
                f"Certified shard generation failed for stage {stage}, sample {idx} "
                f"after {cert_used} attempts"
            ) from last_error

        def produce_formatted(idx: int, salt: int = 0) -> Tuple[Any, str, float]:
            """Generate, spin, and format one sample without tokenizing it.

            The non-certified shard path can then tokenize the full shard in one
            batched tokenizer call. The certified path remains per-sample because
            its quarantine and manifest semantics are correctness-critical.

            ``salt`` selects a *different* instance for the same shard slot; the
            length gate uses it to resample an overlong draw. Salts are a fixed
            deterministic sequence, so a resampled shard is still reproducible
            from ``epoch_seed`` alone (resume-safe).
            """
            # salt == 0 keeps the pre-existing assignment, so a shard with no
            # overlong draws is byte-identical to the pre-gate output.
            generator = (
                generator_assignments[idx]
                if salt == 0
                else random.Random(epoch_seed + idx + salt).choice(generators)
            )
            try:
                problem = generator.generate(
                    difficulty=difficulty,
                    max_digits=stage_max_digits,
                    min_digits=stage_min_digits,
                    _rng=random.Random(epoch_seed + idx + salt),
                )
                spun_problem = spin_sample(self.word_spinner, problem, sample_seed=epoch_seed + idx + salt)
                formatted = self.formatter.format(spun_problem)
                return formatted, problem.problem_type, problem.difficulty
            except Exception as e:  # noqa: BLE001 - matches per-sample error fallback
                logger.warning(f"Error generating sample {idx}: {e}")
                return None, "error", DEFAULT_GENERATION_DIFFICULTY

        def resample_overlong_positions(
            positions: List[int],
            salt: int,
            pool: ThreadPoolExecutor | None,
        ) -> List[Tuple[int, Any, str, float, Dict[str, Any]]]:
            """Redraw + retokenize one round of rejected slots.

            Returns ``(position, formatted, problem_type, difficulty, tokens)``
            for every redrawn slot, including ones that overflowed again -- the
            caller decides, nothing is dropped here.
            """
            if pool is not None:
                redone = list(pool.map(lambda i: produce_formatted(i, salt), positions))
            else:
                redone = [produce_formatted(i, salt) for i in positions]

            ok = [k for k, (formatted, _, _) in enumerate(redone) if formatted is not None]
            retoks = self._tokenize_batch([redone[k][0] for k in ok])
            tok_by_k = dict(zip(ok, retoks))

            out: List[Tuple[int, Any, str, float, Dict[str, Any]]] = []
            for k, (formatted, ptype, diff) in enumerate(redone):
                if formatted is None:
                    # Generation error on the retry: keep the slot's previous
                    # (overlong) sample rather than swapping in an error stub.
                    continue
                out.append((positions[k], formatted, ptype, diff, tok_by_k[k]))
            return out

        # STEP 1: Generate all problems, then tokenize.
        # This also lets us find the actual max sequence length for dynamic padding.
        tokenized_samples: List[Dict[str, Any]] = []
        problem_types: List[str] = []
        difficulties_list: List[float] = []
        certification_summaries: List[Dict[str, Any]] = []
        certification_manifest_samples: List[Dict[str, Any]] | None = None

        if self.config.require_certification:
            if generation_workers > 1:
                with ThreadPoolExecutor(max_workers=generation_workers) as pool:
                    results = list(pool.map(generate_single_sample, range(shard_size)))

                for tokens, ptype, diff, report_summary in results:
                    tokenized_samples.append(tokens)
                    problem_types.append(ptype)
                    difficulties_list.append(diff)
                    if report_summary is not None:
                        certification_summaries.append(report_summary)
            else:
                for i in range(shard_size):
                    tokens, ptype, diff, report_summary = generate_single_sample(i)
                    tokenized_samples.append(tokens)
                    problem_types.append(ptype)
                    difficulties_list.append(diff)
                    if report_summary is not None:
                        certification_summaries.append(report_summary)
        else:
            if generation_workers > 1:
                with ThreadPoolExecutor(max_workers=generation_workers) as pool:
                    produced = list(pool.map(produce_formatted, range(shard_size)))
            else:
                produced = [produce_formatted(i) for i in range(shard_size)]

            good_positions = [i for i, (formatted, _, _) in enumerate(produced) if formatted is not None]
            batch_tokens = self._tokenize_batch([produced[i][0] for i in good_positions])
            tok_by_pos = dict(zip(good_positions, batch_tokens))

            error_sample = {
                "input_ids": torch.tensor([self.pad_token_id], dtype=torch.long),
                "attention_mask": torch.tensor([0], dtype=torch.long),
                "labels": torch.tensor([-100], dtype=torch.long),
            }
            for i, (formatted, ptype, diff) in enumerate(produced):
                problem_types.append(ptype)
                difficulties_list.append(diff)
                tokenized_samples.append(
                    tok_by_pos[i] if formatted is not None else dict(error_sample)
                )

            # LENGTH GATE (batched path): reject-and-resample overlong slots.
            # Bounded rounds, and a round that rescues nothing ends the loop --
            # a stage that structurally cannot fit must surface, not spin.
            if self.config.enforce_length_gate:
                overlong = [
                    i for i in range(shard_size)
                    if problem_types[i] != "error"
                    and not check_token_length(
                        tokenized_samples[i]["input_ids"], max_seq_len
                    ).fits
                ]
                salt = 0
                pool_ctx = (
                    ThreadPoolExecutor(max_workers=generation_workers)
                    if generation_workers > 1 else None
                )
                try:
                    for _round in range(self.config.max_length_attempts - 1):
                        if not overlong:
                            break
                        for i in overlong:
                            self.length_gate.record_rejection(
                                stage, len(tokenized_samples[i]["input_ids"])
                            )
                        salt += 0x9E3779B1
                        rescued = 0
                        still_over: List[int] = []
                        for pos, _fmt, ptype, diff, tokens in resample_overlong_positions(
                            overlong, salt, pool_ctx
                        ):
                            if check_token_length(tokens["input_ids"], max_seq_len).fits:
                                tokenized_samples[pos] = tokens
                                problem_types[pos] = ptype
                                difficulties_list[pos] = diff
                                rescued += 1
                            else:
                                # Keep the newest overlong draw so the exhaustion
                                # log reports a length the retry actually saw.
                                tokenized_samples[pos] = tokens
                                problem_types[pos] = ptype
                                difficulties_list[pos] = diff
                                still_over.append(pos)
                        overlong = still_over
                        if rescued == 0:
                            # No draw fits: more rounds cost time and change nothing.
                            break
                finally:
                    if pool_ctx is not None:
                        pool_ctx.shutdown(wait=True)

                if overlong:
                    lengths = [len(tokenized_samples[i]["input_ids"]) for i in overlong]
                    for i, token_len in zip(overlong, lengths):
                        self.length_gate.record_exhaustion(stage, token_len)
                    logger.error(
                        "Length gate exhausted for stage %s on %d/%d samples after %d "
                        "attempts (max=%d tokens > max_seq_len=%d). The right-side cut "
                        "removes the answer block; this stage needs a smaller instance.",
                        stage, len(overlong), shard_size,
                        self.config.max_length_attempts, max(lengths), max_seq_len,
                    )
                    if self.config.length_gate_policy == "error":
                        raise SampleTooLongError(
                            f"stage {stage}: {len(overlong)}/{shard_size} samples exceed "
                            f"max_seq_len={max_seq_len} after "
                            f"{self.config.max_length_attempts} attempts "
                            f"(longest {max(lengths)} tokens)"
                        )
                    for i in overlong:
                        tokenized_samples[i] = clip_tokenized_sample(
                            tokenized_samples[i], max_seq_len
                        )

        if self.config.require_certification:
            if any(ptype == "error" for ptype in problem_types):
                raise RuntimeError(
                    f"Certified shard generation emitted an error sample for stage {stage}"
                )
            if len(certification_summaries) != shard_size:
                raise RuntimeError(
                    f"Certified shard generation for stage {stage} produced "
                    f"{len(certification_summaries)} reports for {shard_size} samples"
                )
            if self.config.certification_manifest:
                certification_manifest_samples = certification_summaries

        # STEP 2: Find actual maximum sequence length in this shard
        actual_max_len = max(len(sample["input_ids"]) for sample in tokenized_samples)

        # Cap at configured maximum (safety bound). With the length gate on,
        # every surviving sample already fits, so this min() is inert -- it is
        # the last-resort clip for enforce_length_gate=False only. It used to
        # be the ONLY length control on this path, which is D-9.
        actual_max_len = min(actual_max_len, max_seq_len)

        # Log padding efficiency
        avg_len = sum(len(sample["input_ids"]) for sample in tokenized_samples) / shard_size
        padding_saved_pct = 100 * (1 - actual_max_len / max_seq_len) if max_seq_len > 0 else 0
        logger.debug(
            f"Stage {stage} dynamic padding: avg_len={avg_len:.1f}, "
            f"actual_max={actual_max_len}, config_max={max_seq_len}, "
            f"saved={padding_saved_pct:.1f}%"
        )

        # STEP 3: Allocate tensors to ACTUAL max length (not config max!)
        input_ids = torch.full((shard_size, actual_max_len), self.pad_token_id, dtype=torch.long)
        attention_mask = torch.zeros(shard_size, actual_max_len, dtype=torch.long)
        labels = torch.full((shard_size, actual_max_len), -100, dtype=torch.long)
        difficulties = torch.zeros(shard_size, dtype=torch.float)
        # think_boxed records carry a character answer span; the <|A|> formats
        # do not, and their shards hold no answer_mask at all.
        spans = getattr(self.formatter, "record_format", None) is not None
        answer_mask = torch.zeros(shard_size, actual_max_len, dtype=torch.bool) if spans else None

        # STEP 4: Fill tensors from pre-tokenized samples
        for i, (tokens, diff) in enumerate(zip(tokenized_samples, difficulties_list)):
            seq_len = min(len(tokens["input_ids"]), actual_max_len)
            input_ids[i, :seq_len] = tokens["input_ids"][:seq_len]
            attention_mask[i, :seq_len] = tokens["attention_mask"][:seq_len]
            labels[i, :seq_len] = tokens["labels"][:seq_len]
            difficulties[i] = diff
            if answer_mask is not None:
                if "answer_mask" in tokens:
                    answer_mask[i, :seq_len] = tokens["answer_mask"][:seq_len]
                elif bool(tokens["attention_mask"].any()):
                    raise RuntimeError(
                        f"stage {stage} sample {i}: a think_boxed record without an answer span"
                    )

        shard = Shard(
            stage=stage,
            input_ids=input_ids,
            attention_mask=attention_mask,
            labels=labels,
            problem_types=problem_types,
            difficulties=difficulties,
            generation_epoch=generation_epoch,
            permutation_seed=epoch_seed + 0x51A4D,
            answer_mask=answer_mask,
        )
        if certification_manifest_samples is not None:
            self._write_certification_manifest(
                stage=stage,
                required_level=self.config.min_certification_level,
                samples=certification_manifest_samples,
            )
        return shard

    def generate_evaluation_batch(
        self,
        stage: int | str,
        batch_size: int,
        *,
        eval_seed: int,
        difficulty: float = DEFAULT_GENERATION_DIFFICULTY,
    ) -> Dict[str, Any]:
        """Generate a certified seed-disjoint batch without train-state mutation."""
        if batch_size < 1:
            raise ValueError(f"evaluation batch_size must be positive, got {batch_size}")
        eval_config = replace(
            self.config,
            shard_size=int(batch_size),
            num_workers=1,
            max_cached_shards=1,
            generation_workers=1,
            certification_manifest=False,
        )
        eval_manager = ShardManager(
            tokenizer=(self.masked_tokenizer or self.tokenizer),
            word_spinner=self.word_spinner,
            formatter=self.formatter,
            config=eval_config,
            seed=int(eval_seed),
        )
        try:
            shard = eval_manager._generate_shard(stage, difficulty)
            # The eval manager is discarded; keep its length-gate counters.
            self.length_gate.merge(eval_manager.length_gate.snapshot())
            return {
                "input_ids": shard.input_ids.clone(),
                "attention_mask": shard.attention_mask.clone(),
                "labels": shard.labels.clone(),
                "stages": [stage] * batch_size,
                "problem_types": list(shard.problem_types),
                "difficulties": shard.difficulties.clone(),
            }
        finally:
            eval_manager.shutdown()

    def _certification_report_summary(
        self,
        report: Any,
        *,
        problem: Any,
        sample_index: int,
    ) -> Dict[str, Any]:
        """Build the per-sample manifest entry from an accepted report."""
        checks = []
        for check in getattr(report, "checks", ()) or ():
            checks.append(
                {
                    "id": _json_safe(getattr(check, "id", None)),
                    "backend": _json_safe(getattr(check, "backend", None)),
                    "kind": _json_safe(getattr(check, "kind", None)),
                    "status": _json_safe(getattr(check, "status", None)),
                    "message": _json_safe(getattr(check, "message", None)),
                    "details": _json_safe(getattr(check, "details", ())),
                    "elapsed_ms": _json_safe(getattr(check, "elapsed_ms", None)),
                }
            )

        return {
            "index": sample_index,
            "problem_type": getattr(problem, "problem_type", "<unknown>"),
            "stage": _json_safe(getattr(problem, "stage", None)),
            "required_level": _json_safe(getattr(report, "required_level", None)),
            "achieved_level": _json_safe(getattr(report, "achieved_level", None)),
            "policy_name": _json_safe(getattr(report, "policy_name", None)),
            "certifier_version": _json_safe(getattr(report, "certifier_version", None)),
            "checks": checks,
        }

    def _write_certification_manifest(
        self,
        *,
        stage: int,
        required_level: Any,
        samples: List[Dict[str, Any]],
    ) -> None:
        """Persist a per-shard certification manifest for accepted samples."""
        manifest_dir = self.config.certification_manifest_dir
        if manifest_dir is None:
            manifest_dir = Path("data") / "certification_manifests"
        manifest_dir.mkdir(parents=True, exist_ok=True)

        manifest = {
            "stage": str(stage),
            "required_level": _json_safe(required_level),
            "samples": _json_safe(samples),
        }
        manifest_path = manifest_dir / f"stage_{stage}_certification_manifest.json"
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")

    def _quarantine_rejection(
        self,
        *,
        stage: int,
        sample_index: int,
        attempt: int,
        error: Exception,
        problem: Any,
    ) -> None:
        """Optionally persist rejected certified-mode diagnostics."""
        if self.config.quarantine_dir is None:
            return

        self.config.quarantine_dir.mkdir(parents=True, exist_ok=True)
        rejection = {
            "stage": stage,
            "sample_index": sample_index,
            "attempt": attempt,
            "error_type": type(error).__name__,
            "error": str(error),
            "problem_type": getattr(problem, "problem_type", None) if problem is not None else None,
        }
        path = self.config.quarantine_dir / f"stage_{stage}_rejections.jsonl"
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(_json_safe(rejection), sort_keys=True) + "\n")

    def _tokenize(self, formatted) -> Dict[str, torch.Tensor]:
        """
        Tokenize a formatted problem with proper label masking.

        Labels mask the question (input) portion with -100 so we only supervise
        the scratch pad and answer portions. This prevents the model from
        memorizing the question verbatim.

        Args:
            formatted: FormattedProblem instance

        Returns:
            Dictionary with input_ids, attention_mask, labels tensors, plus
            ``answer_mask`` (bool) when the record carries a character answer
            span (think_boxed format, ``formatted.answer_end_idx`` set)
        """
        text = formatted.text
        scratch_char_idx = formatted.scratch_start_idx
        offset_mapping = None

        # Encode with offset mapping to find token boundaries without double-encoding
        # This eliminates the need to re-tokenize the prefix separately
        if hasattr(self.tokenizer, "__call__"):
            # Use __call__ with offset mapping for efficient boundary detection
            encoded = self.tokenizer(
                text,
                return_tensors=None,
                return_offsets_mapping=True,
                add_special_tokens=True,
            )
            token_ids = encoded["input_ids"]
            offset_mapping = encoded.get("offset_mapping")

            if offset_mapping is not None:
                # Find token position where scratch pad starts using offset mapping
                # Each offset is (start_char, end_char) for that token
                input_end_token_pos = 0
                for i, (start, end) in enumerate(offset_mapping):
                    if start >= scratch_char_idx:
                        input_end_token_pos = i
                        break
                    input_end_token_pos = i + 1
            else:
                # Fallback: tokenizer doesn't support offset mapping
                prefix = text[:scratch_char_idx]
                prefix_tokens = self.tokenizer.encode(prefix, add_special_tokens=True)
                input_end_token_pos = len(prefix_tokens)
        elif hasattr(self.tokenizer, "encode"):
            # Legacy path: encode() doesn't support offset mapping
            token_ids = self.tokenizer.encode(text, add_special_tokens=True)
            prefix = text[:scratch_char_idx]
            prefix_tokens = self.tokenizer.encode(prefix, add_special_tokens=True)
            input_end_token_pos = len(prefix_tokens)
        else:
            raise ValueError("Tokenizer must have either __call__ or encode method")

        # Add EOS if needed
        if self.eos_token_id is not None and token_ids[-1] != self.eos_token_id:
            token_ids = token_ids + [self.eos_token_id]
            input_end_token_pos = min(input_end_token_pos, len(token_ids))

        seq_len = len(token_ids)

        # Attention mask: 1 for all content tokens
        attention_mask = [1] * seq_len

        # Clamp input_end_token_pos to valid range
        input_end_token_pos = min(input_end_token_pos, seq_len)

        # Create labels: -100 for input (masked), token_ids for scratch+answer
        labels_list = [-100] * input_end_token_pos + token_ids[input_end_token_pos:]
        labels_list = labels_list[:seq_len]  # Ensure same length

        tokens = {
            "input_ids": torch.tensor(token_ids, dtype=torch.long),
            "attention_mask": torch.tensor(attention_mask, dtype=torch.long),
            "labels": torch.tensor(labels_list, dtype=torch.long),
        }
        answer_mask = answer_span_mask(formatted, offset_mapping, seq_len)
        if answer_mask is not None:
            tokens["answer_mask"] = answer_mask
        return tokens

    def _tokenize_batch(self, formatted_list: List[Any]) -> List[Dict[str, torch.Tensor]]:
        """Batched equivalent of ``_tokenize`` for shard-generation fast path.

        Returns one tokenized sample per formatted input, preserving order. If a
        tokenizer cannot batch or cannot return offset mappings, this falls back
        to the authoritative per-sample `_tokenize` path.
        """
        if not formatted_list:
            return []

        texts = [formatted.text for formatted in formatted_list]
        encoded = None
        if hasattr(self.tokenizer, "__call__"):
            try:
                encoded = self.tokenizer(
                    texts,
                    return_tensors=None,
                    return_offsets_mapping=True,
                    add_special_tokens=True,
                )
            except Exception as e:  # noqa: BLE001 - degrade to correct path
                logger.warning(f"Batched tokenization failed ({e}); using per-sample path")
                encoded = None

        if encoded is None or encoded.get("offset_mapping") is None:
            return [self._tokenize(formatted) for formatted in formatted_list]

        all_ids = encoded["input_ids"]
        all_offsets = encoded["offset_mapping"]

        results: List[Dict[str, torch.Tensor]] = []
        for idx, token_ids in enumerate(all_ids):
            token_ids = list(token_ids)
            scratch_char_idx = formatted_list[idx].scratch_start_idx
            offset_mapping = all_offsets[idx]

            input_end_token_pos = 0
            for i, (start, _end) in enumerate(offset_mapping):
                if start >= scratch_char_idx:
                    input_end_token_pos = i
                    break
                input_end_token_pos = i + 1

            if self.eos_token_id is not None and token_ids[-1] != self.eos_token_id:
                token_ids = token_ids + [self.eos_token_id]
                input_end_token_pos = min(input_end_token_pos, len(token_ids))

            seq_len = len(token_ids)
            attention_mask = [1] * seq_len
            input_end_token_pos = min(input_end_token_pos, seq_len)
            labels_list = [-100] * input_end_token_pos + token_ids[input_end_token_pos:]
            labels_list = labels_list[:seq_len]

            tokens = {
                "input_ids": torch.tensor(token_ids, dtype=torch.long),
                "attention_mask": torch.tensor(attention_mask, dtype=torch.long),
                "labels": torch.tensor(labels_list, dtype=torch.long),
            }
            answer_mask = answer_span_mask(formatted_list[idx], offset_mapping, seq_len)
            if answer_mask is not None:
                tokens["answer_mask"] = answer_mask
            results.append(tokens)

        return results

    def get_sample(self, stage: int) -> Dict[str, Any]:
        """
        Get a sample from the specified stage's shard.

        If the shard doesn't exist, generates it synchronously.
        If the shard is depleted beyond threshold, triggers async regeneration.

        Args:
            stage: Curriculum stage (1-11)

        Returns:
            Dictionary with input_ids, attention_mask, labels, stage, problem_type
        """
        # Fast path: shard already exists (no lock needed for read)
        shard = self._shards.get(stage)

        if shard is None:
            # Check if background generation is pending (from lazy warmup)
            with self._shard_lock:
                future = self._pending_regenerations.get(stage)
            if future is not None and not future.done():
                logger.debug(f"Waiting for background shard: stage {stage}")
                future.result()  # Block until ready
                shard = self._shards.get(stage)

        if shard is None:
            # Slow path: need to generate shard
            with self._shard_lock:
                # Re-check after acquiring lock (another thread may have created it)
                if stage not in self._shards:
                    logger.debug(f"Generating on-demand shard for stage {stage}")
                    shard = self._generate_shard(stage)
                    self._shards[stage] = shard
                    self._commit_generation_epoch_locked(shard)
                    self._stats[stage] = ShardStats(stage=stage, total_samples=len(shard))
                    self._enforce_cache_limit_locked(protected={stage})
                else:
                    shard = self._shards[stage]

        # Check if regeneration needed (outside lock)
        if shard.usage_ratio >= self.config.prefetch_threshold:
            self._trigger_regeneration(stage)

        # Update stats
        if stage in self._stats:
            self._stats[stage].samples_consumed += 1
            self._stats[stage].last_access = time.time()

        return shard.get_sample()

    def get_batch(self, stage: int, batch_size: int) -> Dict[str, Any]:
        """
        Get a batch of samples from the specified stage's shard.

        Args:
            stage: Curriculum stage
            batch_size: Number of samples

        Returns:
            Dictionary with batched tensors
        """
        # Fast path: shard already exists (no lock needed for read)
        shard = self._shards.get(stage)

        if shard is None:
            # Check if background generation is pending (from lazy warmup)
            with self._shard_lock:
                future = self._pending_regenerations.get(stage)
            if future is not None and not future.done():
                logger.debug(f"Waiting for background shard: stage {stage}")
                future.result()  # Block until ready
                shard = self._shards.get(stage)

        if shard is None:
            # Slow path: need to generate shard
            with self._shard_lock:
                # Re-check after acquiring lock
                if stage not in self._shards:
                    shard = self._generate_shard(stage)
                    self._shards[stage] = shard
                    self._commit_generation_epoch_locked(shard)
                    self._stats[stage] = ShardStats(stage=stage, total_samples=len(shard))
                    self._enforce_cache_limit_locked(protected={stage})
                else:
                    shard = self._shards[stage]

        # Check regeneration (outside lock)
        if shard.usage_ratio >= self.config.prefetch_threshold:
            self._trigger_regeneration(stage)

        # Update stats
        if stage in self._stats:
            self._stats[stage].samples_consumed += batch_size
            self._stats[stage].last_access = time.time()

        return shard.get_batch(batch_size)

    def _trigger_regeneration(self, stage: int) -> None:
        """
        Trigger background regeneration for a stage.

        Only triggers if no regeneration is already pending.

        Args:
            stage: Stage to regenerate
        """
        with self._shard_lock:
            if stage in self._pending_regenerations:
                future = self._pending_regenerations[stage]
                if not future.done():
                    return  # Already regenerating

            # Submit regeneration task
            future = self._executor.submit(self._regenerate_shard, stage)
            self._pending_regenerations[stage] = future

    def _regenerate_shard(self, stage: int) -> None:
        """
        Regenerate a shard in background.

        Args:
            stage: Stage to regenerate
        """
        logger.debug(f"Background regeneration started for stage {stage}")
        start = time.time()

        try:
            new_shard = self._generate_shard(stage)

            with self._shard_lock:
                self._shards[stage] = new_shard
                self._commit_generation_epoch_locked(new_shard)
                if stage in self._stats:
                    self._stats[stage].regeneration_count += 1
                    self._stats[stage].total_samples = len(new_shard)
                    self._stats[stage].samples_consumed = 0
                    self._stats[stage].generation_time_ms = (time.time() - start) * 1000
                else:
                    self._stats[stage] = ShardStats(
                        stage=stage,
                        total_samples=len(new_shard),
                        generation_time_ms=(time.time() - start) * 1000,
                    )
                self._enforce_cache_limit_locked(protected={stage})

            logger.debug(
                f"Stage {stage} regenerated: {len(new_shard)} samples, "
                f"{(time.time() - start) * 1000:.0f}ms"
            )

        except Exception as e:
            logger.error(f"Failed to regenerate stage {stage}: {e}")

        finally:
            with self._shard_lock:
                self._pending_regenerations.pop(stage, None)

    def ensure_stages(self, stages: List[int], difficulty: float = 0.5) -> None:
        """
        Ensure shards exist for all specified stages.

        If a shard is being generated in the background (from lazy warmup),
        waits for it to complete. Otherwise generates missing shards synchronously.

        Args:
            stages: List of stages to ensure
            difficulty: Difficulty for new shards
        """
        truly_missing = []
        for s in stages:
            if s in self._shards:
                continue
            # Check if background generation is in progress
            with self._shard_lock:
                future = self._pending_regenerations.get(s)
            if future is not None and not future.done():
                # Wait for background generation to finish
                logger.debug(f"Waiting for background shard generation: stage {s}")
                future.result()  # Block until done
            elif s not in self._shards:
                truly_missing.append(s)

        if truly_missing:
            self.warmup(truly_missing, difficulty=difficulty)

    def has_ready_stage(self, stage: int) -> bool:
        """Return True if a shard is already resident and ready for sampling."""
        with self._shard_lock:
            return stage in self._shards

    def evict_stage(self, stage: int) -> bool:
        """
        Evict a stage's shard from memory.

        Args:
            stage: Stage to evict

        Returns:
            True if evicted, False if not present
        """
        with self._shard_lock:
            if stage in self._shards:
                del self._shards[stage]
                logger.debug(f"Evicted shard for stage {stage}")
                return True
            return False

    def memory_usage_bytes(self) -> int:
        """Total memory usage across all shards."""
        with self._shard_lock:
            return sum(s.memory_bytes() for s in self._shards.values())

    def get_vocab_mask(self, device=None) -> Optional[torch.Tensor]:
        """
        Get vocabulary mask for constraining model outputs.

        Returns:
            Boolean tensor [vocab_size] where True = allowed, or None if no mask
        """
        if self.masked_tokenizer is not None:
            return self.masked_tokenizer.get_vocab_mask(device)
        return None

    def update_vocab_tier(self, stage: int) -> None:
        """
        Update vocabulary tier for a new curriculum stage.

        Args:
            stage: New curriculum stage
        """
        if self.masked_tokenizer is not None:
            self.masked_tokenizer.set_tier_from_stage(stage)
            logger.debug(f"Updated vocab tier to {self.masked_tokenizer.tier} for stage {stage}")

    def get_stats(self) -> Dict[int, ShardStats]:
        """Get statistics for all stages."""
        return dict(self._stats)

    def state_dict(self) -> Dict[str, Any]:
        """Capture exact resident-shard consumption state without shard tensors."""
        with self._shard_lock:
            return {
                "version": 2,
                "seed": self.seed,
                "shard_size": int(self.config.shard_size),
                "stages": tuple(self._shards),
                "shards": {
                    stage: shard.state_dict() for stage, shard in self._shards.items()
                },
                "stats": {
                    stage: {
                        "total_samples": stat.total_samples,
                        "samples_consumed": stat.samples_consumed,
                        "regeneration_count": stat.regeneration_count,
                        "generation_time_ms": stat.generation_time_ms,
                        "last_access": stat.last_access,
                    }
                    for stage, stat in self._stats.items()
                    if stage in self._shards
                },
                # In-flight generations are speculative and intentionally absent.
                # Resume continues at the first epoch after the latest committed
                # shard, whether or not a background future existed at capture.
                "next_generation_epochs": {
                    stage: int(epoch) + 1
                    for stage, epoch in self._committed_generation_epochs.items()
                },
            }

    def _validate_restore_state(self, state: Dict[str, Any]) -> tuple[int | str, ...]:
        """Validate the portable shard-state contract shared by both restore paths."""
        version = int(state.get("version", 1))
        if version not in {1, 2}:
            raise ValueError(f"unsupported shard state version: {version}")
        if int(state["shard_size"]) != int(self.config.shard_size):
            raise ValueError(
                "shard_size changed across resume: "
                f"checkpoint={state['shard_size']} runtime={self.config.shard_size}"
            )
        if state.get("seed") != self.seed:
            raise ValueError(
                f"shard seed changed across resume: checkpoint={state.get('seed')} "
                f"runtime={self.seed}"
            )
        stages = tuple(state["stages"])
        if len(stages) > int(self.config.max_cached_shards):
            raise ValueError("checkpoint resident shards exceed runtime max_cached_shards")
        return stages

    @staticmethod
    def _resident_generation_epoch(state: Dict[str, Any], stage: int | str) -> int:
        """Read a resident epoch, treating legacy fixed-shard snapshots as epoch zero."""
        epoch = int(state["shards"][stage].get("generation_epoch", 0))
        if epoch < 0:
            raise ValueError(f"checkpoint generation epoch is negative for stage {stage}: {epoch}")
        return epoch

    def _restore_generation_epoch_state(
        self,
        stages: tuple[int | str, ...],
        state: Dict[str, Any],
    ) -> None:
        """Restore committed/next epoch counters after resident reconstruction."""
        raw_next = state.get("next_generation_epochs", {})
        next_epochs = {stage: int(epoch) for stage, epoch in raw_next.items()}
        for stage in stages:
            resident_epoch = self._resident_generation_epoch(state, stage)
            next_epochs[stage] = max(
                resident_epoch + 1,
                int(next_epochs.get(stage, 0)),
            )
        if any(epoch < 1 for epoch in next_epochs.values()):
            raise ValueError("checkpoint next generation epochs must be positive")
        self._next_generation_epochs = dict(next_epochs)
        self._committed_generation_epochs = {
            stage: int(next_epoch) - 1 for stage, next_epoch in next_epochs.items()
        }

    @staticmethod
    def _stats_from_state(
        stages: tuple[int | str, ...], state: Dict[str, Any]
    ) -> Dict[int | str, ShardStats]:
        stats: Dict[int | str, ShardStats] = {}
        for stage in stages:
            raw = state["stats"][stage]
            stats[stage] = ShardStats(
                stage=stage,
                total_samples=int(raw["total_samples"]),
                samples_consumed=int(raw["samples_consumed"]),
                regeneration_count=int(raw["regeneration_count"]),
                generation_time_ms=float(raw["generation_time_ms"]),
                last_access=float(raw["last_access"]),
            )
        return stats

    def _quiesce_background_generation(self) -> int:
        """Wait for already-running cache mutations and clear completed futures.

        The async batch workers must be stopped before this method is called. Once
        they are stopped, no new regeneration can be submitted, so waiting here
        establishes a stable cache boundary for an in-process rollback.
        """
        with self._shard_lock:
            pending = list(dict.fromkeys(self._pending_regenerations.values()))
        for future in pending:
            future.result()
        with self._shard_lock:
            self._pending_regenerations = {
                stage: future
                for stage, future in self._pending_regenerations.items()
                if not future.done()
            }
        return len(pending)

    def restore_live_state(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Rollback speculative prefetch state while reusing resident tensors.

        Unlike :meth:`load_state_dict`, this is a same-process operation. It
        restores shard permutations/cursors in place and regenerates only shards
        that were evicted after the saved consumed boundary.
        """
        start = time.perf_counter()
        stages = self._validate_restore_state(state)
        waited_futures = self._quiesce_background_generation()

        with self._shard_lock:
            resident = {stage: self._shards.get(stage) for stage in stages}

        missing = [
            stage
            for stage, shard in resident.items()
            if shard is None
            or int(shard.generation_epoch)
            != self._resident_generation_epoch(state, stage)
        ]
        regenerated = {
            stage: self._generate_shard(
                stage,
                generation_epoch=self._resident_generation_epoch(state, stage),
            )
            for stage in missing
        }
        restored: Dict[int | str, Shard] = {}
        for stage in stages:
            shard = regenerated[stage] if stage in regenerated else resident[stage]
            if shard is None:
                raise RuntimeError(f"failed to restore resident shard for stage {stage}")
            shard.load_state_dict(state["shards"][stage])
            restored[stage] = shard

        stats = self._stats_from_state(stages, state)
        with self._shard_lock:
            speculative_removed = len(set(self._shards) - set(stages))
            self._shards = restored
            self._stats = stats
            self._restore_generation_epoch_state(stages, state)

        return {
            "reused_shards": len(stages) - len(missing),
            "regenerated_shards": len(missing),
            "removed_speculative_shards": speculative_removed,
            "waited_futures": waited_futures,
            "elapsed_ms": (time.perf_counter() - start) * 1000.0,
        }

    def load_state_dict(
        self,
        state: Dict[str, Any],
        hot_stages: Optional[Iterable[int | str]] = None,
    ) -> None:
        """Restore resident-shard cursors, regenerating shard data from seed+epoch.

        LAZY RESUME (``hot_stages`` given): only those stages are regenerated
        synchronously here, with exact cursor+epoch restore, so the first
        training batch is ready in seconds. Every OTHER resident stage is left to
        regenerate ON DEMAND through get_batch()/get_sample() — identical to how a
        fresh start produces its review shards — claiming the restored next-epoch
        counter (see _restore_generation_epoch_state below, which is applied to
        ALL resident stages so on-demand regen is deterministic).

        This fixes a pathological cold-resume cost: deep in the curriculum the
        resident set is the current stage PLUS the entire review/lookback window
        (measured: 128 shards x shard_size 10,000 = 1.28M problems), and
        regenerating+certifying all of them up front is O(hours) and grows every
        stage. Review shards are replay for retention and do not need
        cursor-exact restoration, so on-demand fresh regeneration is correct.

        ``hot_stages=None`` keeps the original behavior — every resident shard is
        regenerated synchronously — for callers/tests that expect a fully warm
        manager immediately after restore.
        """
        stages = self._validate_restore_state(state)

        if hot_stages is None:
            hot: tuple[int | str, ...] = stages
        else:
            wanted = {str(s) for s in hot_stages}
            hot = tuple(stage for stage in stages if str(stage) in wanted)

        regenerated: Dict[int | str, Shard] = {}
        for stage in hot:
            shard = self._generate_shard(
                stage,
                generation_epoch=self._resident_generation_epoch(state, stage),
            )
            shard.load_state_dict(state["shards"][stage])
            regenerated[stage] = shard
        # Stats for warmed stages are restored exactly; cold stages get fresh
        # stats when they first regenerate on demand.
        stats = self._stats_from_state(hot, state)
        with self._shard_lock:
            self._shards = regenerated
            self._stats = stats
            # Epoch counters for ALL resident stages (not just hot) so a cold
            # stage's on-demand regeneration claims the correct next epoch.
            self._restore_generation_epoch_state(stages, state)

    def get_summary(self) -> Dict[str, Any]:
        """Get summary of manager state."""
        # Snapshot outside the shard lock: the gate has its own lock and is
        # written from generation threads.
        length_gate = self.length_gate.snapshot()
        with self._shard_lock:
            memory_bytes = sum(shard.memory_bytes() for shard in self._shards.values())
            return {
                "num_shards": len(self._shards),
                "stages_cached": list(self._shards.keys()),
                "total_memory_mb": memory_bytes / 1e6,
                "pending_regenerations": list(self._pending_regenerations.keys()),
                # D-9: non-zero `exhausted` means some stage is training on a
                # right-clipped (answer-amputated) sample. Watch it.
                "length_gate": length_gate,
                "config": {
                    "shard_size": self.config.shard_size,
                    "max_seq_len": self.config.max_seq_len,
                    "prefetch_threshold": self.config.prefetch_threshold,
                    "enforce_length_gate": self.config.enforce_length_gate,
                    "max_length_attempts": self.config.max_length_attempts,
                    "length_gate_policy": self.config.length_gate_policy,
                },
            }

    def shutdown(self) -> None:
        """Shutdown background workers and release resources."""
        self._shutdown = True
        self._executor.shutdown(wait=True)
        with self._shard_lock:
            self._shards.clear()
            self._pending_regenerations.clear()
            self._next_generation_epochs.clear()
            self._committed_generation_epochs.clear()
        logger.debug("ShardManager shutdown complete")

    def __del__(self):
        """Cleanup on deletion."""
        if hasattr(self, "_executor") and not self._shutdown:
            self._executor.shutdown(wait=False)

    def __repr__(self) -> str:
        return (
            f"ShardManager(shards={len(self._shards)}, "
            f"shard_size={self.config.shard_size}, "
            f"memory={self.memory_usage_bytes() / 1e6:.1f}MB)"
        )
