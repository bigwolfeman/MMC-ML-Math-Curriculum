"""Crash-isolated worker pool and JSONL helpers for RL rollout jobs."""

from __future__ import annotations

import hashlib
import os
import threading
import time
import traceback
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from dataclasses import dataclass, field, replace
try:
    from enum import StrEnum
except ImportError:
    from strenum import StrEnum  # type: ignore[no-redef]
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence

from olympiad_data.rl.security import stable_json_dumps, to_jsonable


class WorkerJobKind(StrEnum):
    ROLLOUT = "rollout"
    PROMPT = "prompt"


class WorkerJobStatus(StrEnum):
    OK = "ok"
    ERROR = "error"


@dataclass(frozen=True, slots=True)
class WorkerJob:
    job_id: str
    kind: WorkerJobKind | str = WorkerJobKind.ROLLOUT
    payload: Mapping[str, object] = field(default_factory=dict)
    seed: int | None = None

    def __post_init__(self) -> None:
        if not self.job_id:
            raise ValueError("job_id must be non-empty")
        object.__setattr__(self, "kind", WorkerJobKind(self.kind))
        if self.seed is not None and self.seed < 0:
            raise ValueError("seed must be non-negative")

    def with_seed(self, seed: int) -> "WorkerJob":
        return replace(self, seed=seed)


@dataclass(frozen=True, slots=True)
class WorkerJobOutput:
    payload: object
    token_count: int = 0

    def __post_init__(self) -> None:
        if self.token_count < 0:
            raise ValueError("token_count must be non-negative")


@dataclass(frozen=True, slots=True)
class WorkerJobError:
    error_type: str
    message: str
    traceback: str

    @classmethod
    def from_exception(cls, exc: Exception) -> "WorkerJobError":
        return cls(
            error_type=type(exc).__name__,
            message=str(exc),
            traceback="".join(traceback.format_exception(type(exc), exc, exc.__traceback__)),
        )

    def to_json_dict(self) -> dict[str, object]:
        return {
            "error_type": self.error_type,
            "message": self.message,
            "traceback": self.traceback,
        }


@dataclass(frozen=True, slots=True)
class WorkerJobResult:
    job_id: str
    kind: WorkerJobKind
    seed: int
    status: WorkerJobStatus
    payload: object | None
    error: WorkerJobError | None
    token_count: int
    elapsed_ms: float

    @property
    def ok(self) -> bool:
        return self.status is WorkerJobStatus.OK

    def to_json_dict(self) -> dict[str, object]:
        return {
            "job_id": self.job_id,
            "kind": self.kind.value,
            "seed": self.seed,
            "status": self.status.value,
            "payload": to_jsonable(self.payload),
            "error": None if self.error is None else self.error.to_json_dict(),
            "token_count": self.token_count,
            "elapsed_ms": self.elapsed_ms,
        }


@dataclass(frozen=True, slots=True)
class WorkerPoolMetrics:
    submitted: int
    completed: int
    succeeded: int
    failed: int
    rollout_jobs: int
    prompt_jobs: int
    output_tokens: int
    elapsed_seconds: float
    jobs_per_sec: float
    rollouts_per_sec: float
    tokens_per_sec: float
    max_workers: int
    max_queue_size: int

    def to_json_dict(self) -> dict[str, object]:
        return {
            "submitted": self.submitted,
            "completed": self.completed,
            "succeeded": self.succeeded,
            "failed": self.failed,
            "rollout_jobs": self.rollout_jobs,
            "prompt_jobs": self.prompt_jobs,
            "output_tokens": self.output_tokens,
            "elapsed_seconds": self.elapsed_seconds,
            "jobs_per_sec": self.jobs_per_sec,
            "rollouts_per_sec": self.rollouts_per_sec,
            "tokens_per_sec": self.tokens_per_sec,
            "max_workers": self.max_workers,
            "max_queue_size": self.max_queue_size,
        }


@dataclass(frozen=True, slots=True)
class WorkerPoolRunResult:
    results: tuple[WorkerJobResult, ...]
    metrics: WorkerPoolMetrics


WorkerHandler = Callable[[WorkerJob], object]
TokenCounter = Callable[[object], int]


class RolloutWorkerPool:
    """Bounded local worker pool for rollout and prompt jobs."""

    def __init__(self, *, max_workers: int, max_queue_size: int = 0, base_seed: int = 0):
        if max_workers < 1:
            raise ValueError("max_workers must be >= 1")
        if max_queue_size < 0:
            raise ValueError("max_queue_size must be >= 0")
        if base_seed < 0:
            raise ValueError("base_seed must be non-negative")
        self.max_workers = max_workers
        self.max_queue_size = max_queue_size
        self.base_seed = base_seed

    def run(
        self,
        jobs: Sequence[WorkerJob],
        handler: WorkerHandler,
        *,
        token_counter: TokenCounter | None = None,
    ) -> WorkerPoolRunResult:
        assigned_jobs = assign_deterministic_seeds(jobs, base_seed=self.base_seed)
        _validate_unique_job_ids(assigned_jobs)
        start = time.perf_counter()
        max_in_flight = self.max_workers + self.max_queue_size
        futures: dict[Future[WorkerJobResult], WorkerJob] = {}
        pending_index = 0
        results_by_id: dict[str, WorkerJobResult] = {}

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            pending_index = _submit_until_bound(
                executor,
                assigned_jobs,
                handler,
                token_counter,
                futures,
                pending_index,
                max_in_flight=max_in_flight,
            )
            while futures:
                done, _ = wait(futures, return_when=FIRST_COMPLETED)
                for future in done:
                    job = futures.pop(future)
                    try:
                        result = future.result()
                    except Exception as exc:
                        result = _error_result_from_exception(job, exc, elapsed_ms=0.0)
                    results_by_id[job.job_id] = result
                pending_index = _submit_until_bound(
                    executor,
                    assigned_jobs,
                    handler,
                    token_counter,
                    futures,
                    pending_index,
                    max_in_flight=max_in_flight,
                )

        elapsed = max(time.perf_counter() - start, 0.0)
        ordered_results = tuple(results_by_id[job.job_id] for job in assigned_jobs)
        return WorkerPoolRunResult(
            results=ordered_results,
            metrics=_build_metrics(
                ordered_results,
                elapsed_seconds=elapsed,
                max_workers=self.max_workers,
                max_queue_size=self.max_queue_size,
            ),
        )


class CrashSafeJsonlWriter:
    """Append complete JSONL records and fsync each committed line."""

    def __init__(self, path: str | Path, *, fsync: bool = True):
        self.path = Path(path)
        self.fsync = fsync
        self._lock = threading.Lock()

    def write(self, payload: object) -> None:
        append_jsonl_record(self.path, payload, fsync=self.fsync, lock=self._lock)

    def write_many(self, payloads: Iterable[object]) -> int:
        count = 0
        for payload in payloads:
            self.write(payload)
            count += 1
        return count


def deterministic_job_seed(base_seed: int, job_id: str) -> int:
    if base_seed < 0:
        raise ValueError("base_seed must be non-negative")
    if not job_id:
        raise ValueError("job_id must be non-empty")
    digest = hashlib.sha256(f"{base_seed}\0{job_id}".encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big") % (2**31)


def assign_deterministic_seeds(jobs: Sequence[WorkerJob], *, base_seed: int) -> tuple[WorkerJob, ...]:
    return tuple(
        job if job.seed is not None else job.with_seed(deterministic_job_seed(base_seed, job.job_id))
        for job in jobs
    )


def append_jsonl_record(
    path: str | Path,
    payload: object,
    *,
    fsync: bool = True,
    lock: threading.Lock | None = None,
) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    line = stable_json_dumps(payload) + "\n"
    write_lock = lock or threading.Lock()
    with write_lock:
        with target.open("a", encoding="utf-8") as handle:
            handle.write(line)
            handle.flush()
            if fsync:
                os.fsync(handle.fileno())


def append_jsonl_records(path: str | Path, payloads: Iterable[object], *, fsync: bool = True) -> int:
    writer = CrashSafeJsonlWriter(path, fsync=fsync)
    return writer.write_many(payloads)


def replace_jsonl_records(path: str | Path, payloads: Iterable[object], *, fsync: bool = True) -> int:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(f".{target.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    count = 0
    try:
        with tmp.open("w", encoding="utf-8") as handle:
            for payload in payloads:
                handle.write(stable_json_dumps(payload) + "\n")
                count += 1
            handle.flush()
            if fsync:
                os.fsync(handle.fileno())
        os.replace(tmp, target)
        if fsync:
            _fsync_parent(target)
    except Exception:
        if tmp.exists():
            tmp.unlink()
        raise
    return count


def _execute_job(
    job: WorkerJob,
    handler: WorkerHandler,
    token_counter: TokenCounter | None,
) -> WorkerJobResult:
    if job.seed is None:
        raise ValueError(f"job {job.job_id!r} reached worker without a seed")
    start = time.perf_counter()
    try:
        raw_output = handler(job)
        payload, token_count = _normalize_output(raw_output, token_counter)
        return WorkerJobResult(
            job_id=job.job_id,
            kind=job.kind,
            seed=job.seed,
            status=WorkerJobStatus.OK,
            payload=payload,
            error=None,
            token_count=token_count,
            elapsed_ms=(time.perf_counter() - start) * 1000.0,
        )
    except Exception as exc:
        return _error_result_from_exception(job, exc, elapsed_ms=(time.perf_counter() - start) * 1000.0)


def _submit_until_bound(
    executor: ThreadPoolExecutor,
    jobs: Sequence[WorkerJob],
    handler: WorkerHandler,
    token_counter: TokenCounter | None,
    futures: dict[Future[WorkerJobResult], WorkerJob],
    pending_index: int,
    *,
    max_in_flight: int,
) -> int:
    while pending_index < len(jobs) and len(futures) < max_in_flight:
        job = jobs[pending_index]
        futures[executor.submit(_execute_job, job, handler, token_counter)] = job
        pending_index += 1
    return pending_index


def _normalize_output(output: object, token_counter: TokenCounter | None) -> tuple[object, int]:
    if isinstance(output, WorkerJobOutput):
        payload = output.payload
        token_count = output.token_count
    else:
        payload = output
        token_count = _infer_token_count(output)
    if token_counter is not None:
        token_count = token_counter(payload)
    if token_count < 0:
        raise ValueError("token_count must be non-negative")
    return payload, token_count


def _infer_token_count(output: object) -> int:
    if not isinstance(output, Mapping):
        return 0
    for key in ("token_count", "tokens", "output_tokens", "completion_tokens"):
        value = output.get(key)
        if isinstance(value, int):
            return value
    return 0


def _error_result_from_exception(job: WorkerJob, exc: Exception, *, elapsed_ms: float) -> WorkerJobResult:
    seed = job.seed
    if seed is None:
        seed = deterministic_job_seed(0, job.job_id)
    return WorkerJobResult(
        job_id=job.job_id,
        kind=job.kind,
        seed=seed,
        status=WorkerJobStatus.ERROR,
        payload=None,
        error=WorkerJobError.from_exception(exc),
        token_count=0,
        elapsed_ms=elapsed_ms,
    )


def _build_metrics(
    results: Sequence[WorkerJobResult],
    *,
    elapsed_seconds: float,
    max_workers: int,
    max_queue_size: int,
) -> WorkerPoolMetrics:
    completed = len(results)
    succeeded = sum(1 for result in results if result.status is WorkerJobStatus.OK)
    failed = completed - succeeded
    rollout_jobs = sum(1 for result in results if result.kind is WorkerJobKind.ROLLOUT)
    prompt_jobs = sum(1 for result in results if result.kind is WorkerJobKind.PROMPT)
    output_tokens = sum(result.token_count for result in results)
    denominator = elapsed_seconds if elapsed_seconds > 0.0 else 1e-12
    return WorkerPoolMetrics(
        submitted=completed,
        completed=completed,
        succeeded=succeeded,
        failed=failed,
        rollout_jobs=rollout_jobs,
        prompt_jobs=prompt_jobs,
        output_tokens=output_tokens,
        elapsed_seconds=elapsed_seconds,
        jobs_per_sec=completed / denominator,
        rollouts_per_sec=rollout_jobs / denominator,
        tokens_per_sec=output_tokens / denominator,
        max_workers=max_workers,
        max_queue_size=max_queue_size,
    )


def _validate_unique_job_ids(jobs: Sequence[WorkerJob]) -> None:
    seen: set[str] = set()
    duplicates: list[str] = []
    for job in jobs:
        if job.job_id in seen:
            duplicates.append(job.job_id)
        seen.add(job.job_id)
    if duplicates:
        raise ValueError(f"worker job ids must be unique, duplicates: {sorted(set(duplicates))}")


def _fsync_parent(path: Path) -> None:
    fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
