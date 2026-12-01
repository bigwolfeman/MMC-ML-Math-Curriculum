#!/usr/bin/env python3
"""
AsyncCurriculumLoader - Async data loading for curriculum training.

This module provides an asynchronous data loading wrapper around the
CurriculumSampler that eliminates CPU bottlenecks during training.

Architecture:
    ┌─────────────────────────────────────────────────────────────┐
    │              Training Loop (GPU)                            │
    │    - Receives pre-loaded batches                           │
    │    - Non-blocking transfer with pinned memory              │
    └───────────────────────────────┬─────────────────────────────┘
                                    │ Batches ready instantly
    ┌───────────────────────────────▼─────────────────────────────┐
    │              AsyncCurriculumLoader                          │
    │    - Background thread(s) prepare batches                  │
    │    - Prefetch queue holds N batches ready                  │
    │    - Pin memory for fast GPU transfer                      │
    └───────────────────────────────┬─────────────────────────────┘
                                    │ Async fetch
    ┌───────────────────────────────▼─────────────────────────────┐
    │              CurriculumSampler + ShardManager               │
    └─────────────────────────────────────────────────────────────┘

Performance Impact:
    Before: GPU idle during ~60-80% of step (waiting for CPU)
    After:  GPU runs continuously, batches pre-loaded in queue

Usage:
    >>> sampler = CurriculumSampler(shard_manager, current_stage=1)
    >>> loader = AsyncCurriculumLoader(
    ...     sampler, batch_size=32, prefetch_count=4, num_workers=2
    ... )
    >>> for batch in loader:
    ...     batch = batch.to(device, non_blocking=True)
    ...     # Train on batch
"""

from __future__ import annotations

import logging
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, Future
from dataclasses import dataclass
from queue import Queue, Empty, Full
from typing import TYPE_CHECKING, Any, Optional, Iterator

import torch

if TYPE_CHECKING:
    from .curriculum_sampler import CurriculumSampler, SamplerBatch


__all__ = [
    "AsyncCurriculumLoader",
    "PrefetchedBatch",
]


logger = logging.getLogger(__name__)


@dataclass
class PrefetchedBatch:
    """
    A pre-fetched batch with pinned memory.

    Attributes:
        input_ids: Token IDs [batch_size, seq_len], pinned memory
        attention_mask: Attention masks [batch_size, seq_len], pinned memory
        labels: Training labels [batch_size, seq_len], pinned memory
        stages: Stage for each sample (Python list, no pinning needed)
        problem_types: Problem type for each sample
        current_count: Number from current stage
        review_count: Number from review stages
        preview_count: Number from preview stage
        fetch_time_ms: Time spent fetching this batch
    """
    input_ids: torch.Tensor
    attention_mask: torch.Tensor
    labels: torch.Tensor
    stages: list
    problem_types: list
    current_count: int
    review_count: int
    preview_count: int
    auxiliary_count: int = 0
    source_names: list = None
    source_roles: list = None
    sampler_state_after: dict[str, Any] | None = None
    fetch_time_ms: float = 0.0
    # Backward loss scale from token-budget batching; None for fixed batches.
    loss_scale: float | None = None
    # Per-row channel (True = tool row); None when tool variants are off.
    tool_rows: torch.Tensor | None = None
    tool_count: int = 0
    # bool [B, T]: boxed answer content (think_boxed record format); None otherwise.
    answer_mask: torch.Tensor | None = None

    def __post_init__(self) -> None:
        if self.source_names is None:
            self.source_names = []
        if self.source_roles is None:
            self.source_roles = []

    @property
    def batch_size(self) -> int:
        return self.input_ids.size(0)

    def to(self, device: torch.device, non_blocking: bool = True) -> "PrefetchedBatch":
        """
        Move tensors to device.

        With pinned memory and non_blocking=True, this returns immediately
        while the transfer happens asynchronously via DMA.

        Args:
            device: Target device
            non_blocking: Use async transfer (requires pinned memory)

        Returns:
            New PrefetchedBatch with tensors on device
        """
        return PrefetchedBatch(
            input_ids=self.input_ids.to(device, non_blocking=non_blocking),
            attention_mask=self.attention_mask.to(device, non_blocking=non_blocking),
            labels=self.labels.to(device, non_blocking=non_blocking),
            stages=self.stages,
            problem_types=self.problem_types,
            current_count=self.current_count,
            review_count=self.review_count,
            preview_count=self.preview_count,
            auxiliary_count=self.auxiliary_count,
            source_names=list(self.source_names),
            source_roles=list(self.source_roles),
            sampler_state_after=self.sampler_state_after,
            fetch_time_ms=self.fetch_time_ms,
            loss_scale=self.loss_scale,
            tool_rows=(
                None if self.tool_rows is None
                else self.tool_rows.to(device, non_blocking=non_blocking)
            ),
            tool_count=self.tool_count,
            answer_mask=(
                None if self.answer_mask is None
                else self.answer_mask.to(device, non_blocking=non_blocking)
            ),
        )


@dataclass
class _WorkerFailure:
    worker_name: str
    message: str
    traceback_text: str


class AsyncCurriculumLoader:
    """
    Asynchronous data loader for curriculum training.

    This loader uses background threads to prefetch batches while the GPU
    is training, eliminating the CPU bottleneck that causes low GPU utilization.

    Key features:
    - Prefetch queue: N batches are pre-loaded and waiting
    - Pinned memory: Fast async GPU transfer
    - Background workers: Parallel batch preparation
    - Thread-safe: Safe for single-GPU training

    Args:
        sampler: CurriculumSampler instance
        batch_size: Batch size
        prefetch_count: Number of batches to prefetch (default 4)
        num_workers: Background worker threads (default 2)
        pin_memory: Pin tensors in memory for GPU transfer (default True)

    Example:
        >>> loader = AsyncCurriculumLoader(sampler, batch_size=32)
        >>> for batch in loader:
        ...     batch = batch.to(device, non_blocking=True)
        ...     outputs = model(batch.input_ids)
        ...     loss.backward()
    """

    def __init__(
        self,
        sampler: "CurriculumSampler",
        batch_size: int,
        prefetch_count: int = 4,
        num_workers: int = 2,
        pin_memory: bool = True,
    ):
        self.sampler = sampler
        self.batch_size = batch_size
        self.prefetch_count = prefetch_count
        self.num_workers = num_workers
        self.pin_memory = pin_memory and torch.cuda.is_available()

        # Prefetch queue
        self._queue: Queue[PrefetchedBatch] = Queue(maxsize=prefetch_count)
        self._worker_failures: Queue[_WorkerFailure] = Queue()
        self._shutdown = False
        self._workers: list[threading.Thread] = []
        self._sampler_lock = threading.Lock()

        # Statistics
        self._batches_produced = 0
        self._total_fetch_time_ms = 0.0

        # Start workers
        self._start_workers()

        logger.info(
            f"AsyncCurriculumLoader started: batch_size={batch_size}, "
            f"prefetch={prefetch_count}, workers={num_workers}, "
            f"pin_memory={self.pin_memory}"
        )

    def _start_workers(self) -> None:
        """Start background worker threads."""
        for i in range(self.num_workers):
            worker = threading.Thread(
                target=self._worker_loop,
                name=f"async_loader_worker_{i}",
                daemon=True,
            )
            worker.start()
            self._workers.append(worker)

    def _worker_loop(self) -> None:
        """Worker thread main loop."""
        while not self._shutdown:
            try:
                batch = self._fetch_batch()
                # Block until queue has space (with timeout to check shutdown)
                while not self._shutdown:
                    try:
                        self._queue.put(batch, timeout=0.1)
                        break
                    except Full:
                        continue
            except Exception as e:
                if not self._shutdown:
                    failure = _WorkerFailure(
                        worker_name=threading.current_thread().name,
                        message=str(e),
                        traceback_text=traceback.format_exc(),
                    )
                    self._worker_failures.put(failure)
                    self._shutdown = True
                    logger.error(
                        "AsyncCurriculumLoader worker failed: %s\n%s",
                        failure.message,
                        failure.traceback_text,
                    )
                    break

    def _fetch_batch(self) -> PrefetchedBatch:
        """Fetch and prepare a single batch."""
        start = time.perf_counter()

        # CurriculumSampler owns mutable RNG/counters and drives ShardManager
        # cache/regeneration state. Keep that critical section serialized; the
        # async loader still overlaps generation/pinning with GPU work via the
        # queue without letting multiple worker threads mutate sampler state at
        # once.
        with self._sampler_lock:
            # next_training_batch is get_batch(batch_size) unless token-budget
            # batching is enabled; then the batch size varies per batch and the
            # batcher's pending window is part of sampler_state_after.
            sampler_batch = self.sampler.next_training_batch(self.batch_size)
            sampler_state_after = self.sampler.state_dict()

        # Create tensors (already stacked by sampler)
        input_ids = sampler_batch.input_ids
        attention_mask = sampler_batch.attention_mask
        labels = sampler_batch.labels
        tool_rows = sampler_batch.tool_rows
        answer_mask = sampler_batch.answer_mask

        # Pin memory if enabled
        if self.pin_memory:
            input_ids = input_ids.pin_memory()
            attention_mask = attention_mask.pin_memory()
            labels = labels.pin_memory()
            if tool_rows is not None:
                tool_rows = tool_rows.pin_memory()
            if answer_mask is not None:
                answer_mask = answer_mask.pin_memory()

        fetch_time_ms = (time.perf_counter() - start) * 1000

        self._batches_produced += 1
        self._total_fetch_time_ms += fetch_time_ms

        return PrefetchedBatch(
            input_ids=input_ids,
            attention_mask=attention_mask,
            labels=labels,
            stages=sampler_batch.stages,
            problem_types=sampler_batch.problem_types,
            current_count=sampler_batch.current_count,
            review_count=sampler_batch.review_count,
            preview_count=sampler_batch.preview_count,
            auxiliary_count=sampler_batch.auxiliary_count,
            source_names=list(sampler_batch.source_names),
            source_roles=list(sampler_batch.source_roles),
            sampler_state_after=sampler_state_after,
            fetch_time_ms=fetch_time_ms,
            loss_scale=sampler_batch.loss_scale,
            tool_rows=tool_rows,
            tool_count=sampler_batch.tool_count,
            answer_mask=answer_mask,
        )

    def get_batch(self, timeout: float = 300.0) -> PrefetchedBatch:
        """
        Get the next pre-loaded batch.

        This should return almost instantly since batches are pre-loaded
        in the background.

        Args:
            timeout: Maximum wait time in seconds

        Returns:
            PrefetchedBatch ready for GPU transfer

        Raises:
            RuntimeError: If queue is empty after timeout
        """
        deadline = time.monotonic() + timeout
        while True:
            self._raise_worker_failure_if_any()
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                self._raise_timeout(timeout)
            try:
                return self._queue.get(timeout=min(0.5, remaining))
            except Empty:
                if not any(worker.is_alive() for worker in self._workers):
                    self._raise_worker_failure_if_any()
                    raise RuntimeError(
                        "Data loading stopped: all async loader workers exited "
                        f"with queue_size={self._queue.qsize()}, "
                        f"batches_produced={self._batches_produced}."
                    )
                continue

    def _raise_worker_failure_if_any(self) -> None:
        try:
            failure = self._worker_failures.get_nowait()
        except Empty:
            return
        raise RuntimeError(
            "Async data loader worker failed before producing the next batch: "
            f"{failure.worker_name}: {failure.message}\n"
            f"{failure.traceback_text}"
        )

    def _raise_timeout(self, timeout: float) -> None:
        worker_states = ", ".join(
            f"{worker.name}:alive={worker.is_alive()}" for worker in self._workers
        )
        raise RuntimeError(
            f"Data loading timeout after {timeout}s. Workers may be slow or blocked. "
            f"queue_size={self._queue.qsize()}, batches_produced={self._batches_produced}, "
            f"worker_states=[{worker_states}]"
        )

    def __iter__(self) -> Iterator[PrefetchedBatch]:
        """Iterate over batches (infinite iterator)."""
        return self

    def __next__(self) -> PrefetchedBatch:
        """Get next batch."""
        if self._shutdown:
            raise StopIteration
        return self.get_batch()

    def get_stats(self) -> dict:
        """Get loader statistics."""
        avg_fetch = (
            self._total_fetch_time_ms / self._batches_produced
            if self._batches_produced > 0 else 0.0
        )
        return {
            "batches_produced": self._batches_produced,
            "avg_fetch_time_ms": avg_fetch,
            "queue_size": self._queue.qsize(),
            "prefetch_count": self.prefetch_count,
            "num_workers": self.num_workers,
        }

    def shutdown(self, join_timeout: float = 300.0) -> None:
        """Shutdown loader, wait for every worker, and discard prefetched data.

        Waiting for the workers is a correctness requirement at curriculum
        boundaries.  A worker still inside ``sampler.get_batch()`` mutates the
        sampler RNG/cursors; returning while it is alive makes an exact restore
        race with that mutation and can leak old-stage batches after graduation.
        """
        start = time.perf_counter()
        self._shutdown = True

        deadline = time.monotonic() + join_timeout
        for worker in self._workers:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            worker.join(timeout=remaining)

        alive = [worker.name for worker in self._workers if worker.is_alive()]
        if alive:
            raise RuntimeError(
                "AsyncCurriculumLoader failed to stop workers within "
                f"{join_timeout}s: {alive}"
            )

        # Clear queue
        discarded = 0
        while not self._queue.empty():
            try:
                self._queue.get_nowait()
                discarded += 1
            except Empty:
                break

        logger.debug(
            "AsyncCurriculumLoader stopped: discarded_prefetch=%d, wait_ms=%.1f",
            discarded,
            (time.perf_counter() - start) * 1000.0,
        )

    def __del__(self):
        """Cleanup on deletion."""
        if hasattr(self, "_shutdown") and not self._shutdown:
            self.shutdown()


class DataLoaderWrapper:
    """
    PyTorch DataLoader-compatible wrapper for curriculum sampling.

    This provides a standard DataLoader interface while using the shard-based
    curriculum system underneath. Use this if you need compatibility with
    existing training loops that expect a DataLoader.

    Usage:
        >>> from torch.utils.data import DataLoader
        >>> dataset = CurriculumDataset(sampler)
        >>> loader = DataLoader(
        ...     dataset,
        ...     batch_size=32,
        ...     num_workers=4,
        ...     pin_memory=True,
        ...     prefetch_factor=2,
        ...     persistent_workers=True,
        ... )
    """

    def __init__(
        self,
        sampler: "CurriculumSampler",
        batch_size: int,
        num_workers: int = 4,
        prefetch_factor: int = 2,
        pin_memory: bool = True,
    ):
        from torch.utils.data import DataLoader, IterableDataset

        class CurriculumIterableDataset(IterableDataset):
            """Iterable dataset wrapping curriculum sampler."""

            def __init__(self, sampler, batch_size):
                self.sampler = sampler
                self.batch_size = batch_size

            def __iter__(self):
                while True:
                    yield self.sampler.get_batch(self.batch_size)

        self.dataset = CurriculumIterableDataset(sampler, batch_size)
        self.dataloader = DataLoader(
            self.dataset,
            batch_size=None,  # Batch is already formed
            num_workers=num_workers,
            pin_memory=pin_memory,
            prefetch_factor=prefetch_factor if num_workers > 0 else None,
            persistent_workers=num_workers > 0,
        )
        self._iter = None

    def __iter__(self):
        self._iter = iter(self.dataloader)
        return self

    def __next__(self):
        if self._iter is None:
            self._iter = iter(self.dataloader)
        return next(self._iter)
