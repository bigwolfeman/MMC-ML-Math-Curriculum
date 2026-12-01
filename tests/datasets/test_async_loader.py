from __future__ import annotations

from dataclasses import dataclass
import threading
import time

import pytest
import torch

from olympiad_data.datasets.async_loader import AsyncCurriculumLoader


@dataclass
class _SamplerBatch:
    input_ids: torch.Tensor
    attention_mask: torch.Tensor
    labels: torch.Tensor
    stages: list[str]
    problem_types: list[str]
    current_count: int
    review_count: int
    preview_count: int
    auxiliary_count: int = 0
    source_names: list[str] = None
    source_roles: list[str] = None
    loss_scale: float | None = None
    tool_rows: torch.Tensor | None = None
    tool_count: int = 0
    answer_mask: torch.Tensor | None = None


class _GoodSampler:
    def __init__(self):
        self.calls = 0

    def next_training_batch(self, batch_size: int) -> _SamplerBatch:
        self.calls += 1
        ids = torch.arange(batch_size * 4, dtype=torch.long).reshape(batch_size, 4)
        return _SamplerBatch(
            input_ids=ids,
            attention_mask=torch.ones_like(ids),
            labels=ids.clone(),
            stages=["6.21.2"] * batch_size,
            problem_types=["fixture"] * batch_size,
            current_count=batch_size,
            review_count=0,
            preview_count=0,
            source_names=["fixture"] * batch_size,
            source_roles=["current"] * batch_size,
        )

    def state_dict(self):
        return {"calls": self.calls}


class _FailingSampler:
    def next_training_batch(self, batch_size: int) -> _SamplerBatch:
        raise ValueError("fixture sampler failure")


class _ConcurrencyRejectingSampler(_GoodSampler):
    def __init__(self):
        super().__init__()
        self._lock = threading.Lock()

    def next_training_batch(self, batch_size: int) -> _SamplerBatch:
        if not self._lock.acquire(blocking=False):
            raise AssertionError("sampler entered concurrently")
        try:
            time.sleep(0.02)
            return super().next_training_batch(batch_size)
        finally:
            self._lock.release()


class _BlockingSampler(_GoodSampler):
    def __init__(self):
        super().__init__()
        self.entered = threading.Event()
        self.release = threading.Event()

    def next_training_batch(self, batch_size: int) -> _SamplerBatch:
        self.entered.set()
        if not self.release.wait(timeout=2.0):
            raise TimeoutError("test did not release blocking sampler")
        return super().next_training_batch(batch_size)


def test_async_loader_returns_prefetched_batch():
    loader = AsyncCurriculumLoader(
        _GoodSampler(),
        batch_size=3,
        prefetch_count=1,
        num_workers=1,
        pin_memory=False,
    )
    try:
        batch = loader.get_batch(timeout=2.0)
    finally:
        loader.shutdown()

    assert batch.input_ids.shape == (3, 4)
    assert batch.current_count == 3
    assert batch.problem_types == ["fixture", "fixture", "fixture"]
    assert batch.source_names == ["fixture", "fixture", "fixture"]
    assert batch.source_roles == ["current", "current", "current"]
    assert batch.sampler_state_after == {"calls": 1}


class _ToolSampler(_GoodSampler):
    def next_training_batch(self, batch_size: int) -> _SamplerBatch:
        batch = super().next_training_batch(batch_size)
        batch.tool_rows = torch.arange(batch_size) % 2 == 0
        batch.tool_count = int(batch.tool_rows.sum())
        return batch


def test_async_loader_carries_the_tool_channel():
    loader = AsyncCurriculumLoader(
        _ToolSampler(), batch_size=3, prefetch_count=1, num_workers=1, pin_memory=False,
    )
    try:
        batch = loader.get_batch(timeout=2.0)
    finally:
        loader.shutdown()
    assert batch.tool_rows.tolist() == [True, False, True]
    assert batch.tool_count == 2
    moved = batch.to(torch.device("cpu"))
    assert moved.tool_rows.tolist() == [True, False, True] and moved.tool_count == 2


class _AnswerSpanSampler(_GoodSampler):
    def next_training_batch(self, batch_size: int) -> _SamplerBatch:
        batch = super().next_training_batch(batch_size)
        batch.answer_mask = batch.input_ids % 4 == 2
        return batch


def test_async_loader_carries_the_answer_mask():
    loader = AsyncCurriculumLoader(
        _AnswerSpanSampler(), batch_size=3, prefetch_count=1, num_workers=1, pin_memory=False,
    )
    try:
        batch = loader.get_batch(timeout=2.0)
    finally:
        loader.shutdown()
    expected = (torch.arange(12).reshape(3, 4) % 4 == 2).tolist()
    assert batch.answer_mask.tolist() == expected
    assert batch.to(torch.device("cpu")).answer_mask.tolist() == expected


def test_async_loader_surfaces_worker_exception_without_waiting_for_timeout():
    loader = AsyncCurriculumLoader(
        _FailingSampler(),
        batch_size=3,
        prefetch_count=1,
        num_workers=1,
        pin_memory=False,
    )
    try:
        with pytest.raises(RuntimeError, match="fixture sampler failure") as exc_info:
            loader.get_batch(timeout=30.0)
    finally:
        loader.shutdown()

    message = str(exc_info.value)
    assert "Async data loader worker failed" in message
    assert "async_loader_worker_0" in message
    assert "ValueError: fixture sampler failure" in message


def test_async_loader_serializes_sampler_access_across_workers():
    sampler = _ConcurrencyRejectingSampler()
    loader = AsyncCurriculumLoader(
        sampler,
        batch_size=2,
        prefetch_count=4,
        num_workers=4,
        pin_memory=False,
    )
    try:
        batches = [loader.get_batch(timeout=2.0) for _ in range(4)]
    finally:
        loader.shutdown()

    assert len(batches) == 4
    assert sampler.calls >= 4


def test_shutdown_waits_for_inflight_sampler_mutation_before_returning():
    sampler = _BlockingSampler()
    loader = AsyncCurriculumLoader(
        sampler,
        batch_size=2,
        prefetch_count=1,
        num_workers=1,
        pin_memory=False,
    )
    assert sampler.entered.wait(timeout=1.0)

    shutdown_finished = threading.Event()

    def _shutdown() -> None:
        loader.shutdown(join_timeout=2.0)
        shutdown_finished.set()

    thread = threading.Thread(target=_shutdown)
    thread.start()
    time.sleep(0.05)
    assert not shutdown_finished.is_set()

    sampler.release.set()
    thread.join(timeout=1.0)
    assert shutdown_finished.is_set()
    assert sampler.calls == 1
