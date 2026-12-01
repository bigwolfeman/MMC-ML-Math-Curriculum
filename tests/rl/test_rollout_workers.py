from __future__ import annotations

import json
import threading
import time

import pytest

from olympiad_data.rl.workers import (
    CrashSafeJsonlWriter,
    RolloutWorkerPool,
    WorkerJob,
    WorkerJobKind,
    WorkerJobOutput,
    WorkerJobStatus,
    append_jsonl_records,
    assign_deterministic_seeds,
    deterministic_job_seed,
    replace_jsonl_records,
)


def test_worker_crash_marks_only_affected_job_as_error():
    jobs = (
        WorkerJob("rollout-a"),
        WorkerJob("rollout-bad"),
        WorkerJob("prompt-c", kind=WorkerJobKind.PROMPT),
    )

    def handler(job: WorkerJob) -> WorkerJobOutput:
        if job.job_id == "rollout-bad":
            raise RuntimeError("boom for this rollout only")
        return WorkerJobOutput(
            {"job_id": job.job_id, "seed": job.seed},
            token_count=7,
        )

    run = RolloutWorkerPool(max_workers=2, max_queue_size=1, base_seed=99).run(jobs, handler)

    assert [result.job_id for result in run.results] == ["rollout-a", "rollout-bad", "prompt-c"]
    assert [result.status for result in run.results] == [
        WorkerJobStatus.OK,
        WorkerJobStatus.ERROR,
        WorkerJobStatus.OK,
    ]
    assert run.results[0].payload == {"job_id": "rollout-a", "seed": run.results[0].seed}
    assert run.results[1].payload is None
    assert run.results[1].error is not None
    assert run.results[1].error.error_type == "RuntimeError"
    assert run.results[1].error.message == "boom for this rollout only"
    assert run.results[2].payload == {"job_id": "prompt-c", "seed": run.results[2].seed}
    assert run.metrics.completed == 3
    assert run.metrics.succeeded == 2
    assert run.metrics.failed == 1
    assert run.metrics.output_tokens == 14


def test_deterministic_seeds_are_stable_by_job_id_and_preserve_explicit_seed():
    jobs = (
        WorkerJob("alpha"),
        WorkerJob("beta", seed=12345),
        WorkerJob("gamma"),
    )

    first = assign_deterministic_seeds(jobs, base_seed=777)
    second = assign_deterministic_seeds(tuple(reversed(jobs)), base_seed=777)
    second_by_id = {job.job_id: job.seed for job in second}

    assert first[0].seed == deterministic_job_seed(777, "alpha")
    assert first[1].seed == 12345
    assert first[2].seed == deterministic_job_seed(777, "gamma")
    assert {job.job_id: job.seed for job in first} == second_by_id
    assert assign_deterministic_seeds(jobs, base_seed=778)[0].seed != first[0].seed


def test_partial_jsonl_remains_valid_when_interrupted_between_writes(tmp_path):
    path = tmp_path / "rollouts.jsonl"

    def interrupted_records():
        yield {"rollout_id": "ok-1", "status": "ok"}
        raise InterruptedError("simulated interruption before next JSONL record")

    with pytest.raises(InterruptedError):
        append_jsonl_records(path, interrupted_records())

    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0]) == {"rollout_id": "ok-1", "status": "ok"}

    CrashSafeJsonlWriter(path).write({"rollout_id": "ok-2", "status": "ok"})
    assert [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] == [
        {"rollout_id": "ok-1", "status": "ok"},
        {"rollout_id": "ok-2", "status": "ok"},
    ]


def test_replace_jsonl_records_keeps_old_file_when_new_rows_fail(tmp_path):
    path = tmp_path / "events.jsonl"
    replace_jsonl_records(path, [{"event": "old"}])

    def broken_rows():
        yield {"event": "new"}
        raise RuntimeError("stop before replace")

    with pytest.raises(RuntimeError):
        replace_jsonl_records(path, broken_rows())

    assert [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] == [
        {"event": "old"},
    ]


def test_worker_metrics_emit_counters_and_throughput_rates():
    jobs = (
        WorkerJob("r1", kind=WorkerJobKind.ROLLOUT),
        WorkerJob("r2", kind=WorkerJobKind.ROLLOUT),
        WorkerJob("p1", kind=WorkerJobKind.PROMPT),
    )

    def handler(job: WorkerJob) -> dict[str, int | str]:
        return {"job_id": job.job_id, "output_tokens": 5}

    metrics = RolloutWorkerPool(max_workers=1, base_seed=11).run(jobs, handler).metrics
    payload = metrics.to_json_dict()

    assert payload["submitted"] == 3
    assert payload["completed"] == 3
    assert payload["succeeded"] == 3
    assert payload["failed"] == 0
    assert payload["rollout_jobs"] == 2
    assert payload["prompt_jobs"] == 1
    assert payload["output_tokens"] == 15
    assert payload["rollouts_per_sec"] > 0.0
    assert payload["tokens_per_sec"] > 0.0


def test_worker_pool_respects_max_worker_concurrency():
    lock = threading.Lock()
    active = 0
    max_active = 0
    jobs = tuple(WorkerJob(f"job-{index}") for index in range(8))

    def handler(job: WorkerJob) -> WorkerJobOutput:
        nonlocal active, max_active
        with lock:
            active += 1
            max_active = max(max_active, active)
        time.sleep(0.01)
        with lock:
            active -= 1
        return WorkerJobOutput({"job_id": job.job_id})

    RolloutWorkerPool(max_workers=2, max_queue_size=0, base_seed=1).run(jobs, handler)

    assert max_active == 2
