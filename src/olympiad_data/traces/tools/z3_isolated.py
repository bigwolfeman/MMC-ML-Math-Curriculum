"""Fault-isolated Z3 obligation runner.

Z3 is a native library. On certain ill-typed formulas it does not raise a
catchable Python exception — it prints an internal assertion to stderr and calls
``abort()``, sending SIGABRT/SIGSEGV to the *whole* process. Inside a multi-day
training run that certifies generated problems, a single such input kills the
run (observed: z3 4.16.0 ``generic_model_converter.cpp:34`` /
``ast.cpp:383 UNEXPECTED CODE WAS REACHED`` during a stage-16 holdout eval).

This module runs every obligation inside a persistent *worker subprocess* so a
solver ``abort()`` can only ever kill the worker. The parent detects the dead
pipe (or a wall-clock timeout), returns an ``UNKNOWN`` result, and respawns the
worker for the next call. Correct verdicts (``VERIFIED`` / ``REFUTED`` /
``UNKNOWN`` / ``ERROR`` / ``UNAVAILABLE``) are pickled straight through, so the
only behavioural change versus the in-process path is that a crash/hang becomes
``UNKNOWN`` instead of a fatal signal.

Design notes:
- The worker is a *freshly spawned* interpreter (``sys.executable``), never a
  fork of the training process, so it never inherits a CUDA/torch context.
- Workers are ``threading.local`` — the async curriculum loader runs several
  threads and each gets its own worker, so there is no cross-thread lock
  contention on the solver pipe.
- A short-circuit env toggle (``OLYMPIAD_Z3_ISOLATION=0``) runs in-process for
  debugging/tests.
"""

from __future__ import annotations

import atexit
import json
import os
import selectors
import struct
import subprocess
import sys
import threading
import weakref

from olympiad_data.traces.tools.obligations import (
    VerificationObligation,
    VerificationResult,
    VerificationStatus,
)

# Wall-clock margin added on top of the obligation's own solver timeout before
# the parent gives up on a response (covers spawn latency, pickling, and a solver
# that ignores its internal timeout). Kept generous because these calls are rare.
_RESPONSE_MARGIN_S = 5.0
_HEADER = struct.Struct(">I")
_MAX_MESSAGE_BYTES = 8 * 1024 * 1024

_thread_local = threading.local()
_all_workers: "weakref.WeakSet[_Z3Worker]" = weakref.WeakSet()
_workers_lock = threading.Lock()


def isolation_enabled() -> bool:
    """Whether obligations run in an isolated worker (default) or in-process."""

    return os.environ.get("OLYMPIAD_Z3_ISOLATION", "1").strip().lower() not in {
        "0",
        "false",
        "no",
        "off",
    }


def verify_obligation_isolated(
    obligation: VerificationObligation,
    *,
    timeout_ms: int = 1000,
) -> VerificationResult:
    """Verify one obligation, isolating any native Z3 abort from this process.

    Falls back to the in-process backend when isolation is disabled via
    ``OLYMPIAD_Z3_ISOLATION=0``.
    """

    if not isolation_enabled():
        from olympiad_data.traces.tools.z3_backend import verify_obligation

        return verify_obligation(obligation, timeout_ms=timeout_ms)

    worker = _get_worker()
    return worker.verify(obligation, timeout_ms=timeout_ms)


def _get_worker() -> "_Z3Worker":
    worker = getattr(_thread_local, "worker", None)
    if worker is None:
        worker = _Z3Worker()
        _thread_local.worker = worker
        with _workers_lock:
            _all_workers.add(worker)
    return worker


def _tuplify(value: object) -> object:
    """Recursively restore tuples from JSON arrays.

    Every collection in an obligation payload is built as a ``tuple`` by the
    builders in ``obligations.py`` and the backends assert ``isinstance(_, tuple)``
    on them, so JSON arrays must be converted back to tuples on the far side.
    """

    if isinstance(value, list):
        return tuple(_tuplify(item) for item in value)
    if isinstance(value, dict):
        return {key: _tuplify(item) for key, item in value.items()}
    return value


def _unknown(
    obligation: VerificationObligation,
    message: str,
    detail: str,
) -> VerificationResult:
    return VerificationResult(
        status=VerificationStatus.UNKNOWN,
        obligation=obligation,
        message=message,
        details=(detail,),
    )


class _Z3Worker:
    """Owns one long-lived solver subprocess and a request/response pipe."""

    def __init__(self, command: list[str] | None = None) -> None:
        self._proc: subprocess.Popen[bytes] | None = None
        self._selector: selectors.BaseSelector | None = None
        # Overridable only so tests can point at a stub worker that aborts on
        # demand; production always uses the module's own worker entry point.
        self._command = command or [
            sys.executable,
            "-m",
            "olympiad_data.traces.tools.z3_isolated",
            "--z3-worker",
        ]

    # -- lifecycle ---------------------------------------------------------
    def _ensure_started(self) -> None:
        if self._proc is not None and self._proc.poll() is None:
            return
        self._shutdown()
        # A fresh interpreter running this module as ``__main__`` in worker mode.
        # stderr -> DEVNULL so a z3 abort does not spam the training console;
        # the parent surfaces a single concise warning instead.
        self._proc = subprocess.Popen(
            self._command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            bufsize=0,
            env=_worker_env(),
        )
        self._selector = selectors.DefaultSelector()
        self._selector.register(self._proc.stdout, selectors.EVENT_READ)

    def _shutdown(self) -> None:
        if self._selector is not None:
            try:
                self._selector.close()
            except Exception:
                pass
            self._selector = None
        proc = self._proc
        self._proc = None
        if proc is None:
            return
        for stream in (proc.stdin, proc.stdout):
            try:
                if stream is not None:
                    stream.close()
            except Exception:
                pass
        if proc.poll() is None:
            try:
                proc.kill()
            except Exception:
                pass
        try:
            proc.wait(timeout=2.0)
        except Exception:
            pass

    close = _shutdown

    # -- request/response --------------------------------------------------
    def verify(
        self,
        obligation: VerificationObligation,
        *,
        timeout_ms: int,
    ) -> VerificationResult:
        try:
            self._ensure_started()
            self._send(obligation, timeout_ms)
            payload = self._recv(_RESPONSE_MARGIN_S + max(timeout_ms, 0) / 1000.0)
        except _WorkerCrash as exc:
            self._shutdown()
            sys.stderr.write(
                f"[z3-isolated] worker died on obligation kind={obligation.kind!r} "
                f"({exc}); returning UNKNOWN and respawning\n"
            )
            sys.stderr.flush()
            return _unknown(obligation, "z3 worker crashed", str(exc))
        except _WorkerTimeout as exc:
            self._shutdown()
            sys.stderr.write(
                f"[z3-isolated] worker timed out on obligation kind={obligation.kind!r} "
                f"({exc}); returning UNKNOWN and respawning\n"
            )
            sys.stderr.flush()
            return _unknown(obligation, "z3 worker timed out", str(exc))

        result = self._decode(payload, obligation)
        return result

    def _send(self, obligation: VerificationObligation, timeout_ms: int) -> None:
        assert self._proc is not None and self._proc.stdin is not None
        blob = json.dumps(
            {
                "kind": obligation.kind,
                "payload": dict(obligation.payload),
                "timeout_ms": int(timeout_ms),
            }
        ).encode("utf-8")
        try:
            self._proc.stdin.write(_HEADER.pack(len(blob)))
            self._proc.stdin.write(blob)
            self._proc.stdin.flush()
        except (BrokenPipeError, OSError) as exc:
            raise _WorkerCrash(f"write failed: {exc!r}") from exc

    def _recv(self, deadline_s: float) -> bytes:
        header = self._read_exact(_HEADER.size, deadline_s)
        (length,) = _HEADER.unpack(header)
        if length == 0 or length > _MAX_MESSAGE_BYTES:
            raise _WorkerCrash(f"invalid response frame length {length}")
        return self._read_exact(length, deadline_s)

    def _read_exact(self, count: int, deadline_s: float) -> bytes:
        import time

        assert self._proc is not None and self._proc.stdout is not None
        assert self._selector is not None
        chunks: list[bytes] = []
        remaining = count
        end = time.monotonic() + deadline_s
        while remaining > 0:
            budget = end - time.monotonic()
            if budget <= 0:
                raise _WorkerTimeout(f"no response within {deadline_s:.1f}s")
            events = self._selector.select(timeout=budget)
            if not events:
                # Timed out waiting for readability; distinguish a dead worker.
                if self._proc.poll() is not None:
                    raise _WorkerCrash(f"exited with code {self._proc.returncode}")
                raise _WorkerTimeout(f"no response within {deadline_s:.1f}s")
            chunk = self._proc.stdout.read(remaining)
            if not chunk:
                # EOF: worker closed the pipe / aborted mid-write.
                code = self._proc.poll()
                raise _WorkerCrash(
                    f"pipe closed (exit code {code})" if code is not None else "pipe closed"
                )
            chunks.append(chunk)
            remaining -= len(chunk)
        return b"".join(chunks)

    def _decode(
        self,
        payload: bytes,
        obligation: VerificationObligation,
    ) -> VerificationResult:
        try:
            wire = json.loads(payload.decode("utf-8"))
            status = VerificationStatus(wire["status"])
            message = str(wire["message"])
            details = tuple(str(item) for item in wire.get("details", ()))
        except Exception as exc:  # pragma: no cover - defensive
            self._shutdown()
            return _unknown(obligation, "z3 worker sent an undecodable response", repr(exc))
        # Reuse the parent's original obligation object so the result carries the
        # exact payload (tuples intact) rather than a JSON round-tripped copy.
        return VerificationResult(
            status=status,
            obligation=obligation,
            message=message,
            details=details,
        )


class _WorkerCrash(RuntimeError):
    """The worker process died (native abort / broken pipe)."""


class _WorkerTimeout(RuntimeError):
    """The worker did not respond within the wall-clock budget."""


def _worker_env() -> dict[str, str]:
    env = dict(os.environ)
    # Avoid infinite recursion if the worker itself imported this path.
    env["OLYMPIAD_Z3_ISOLATION"] = "0"
    # Keep the child single-threaded and deterministic; z3 obligations are tiny.
    env.setdefault("OMP_NUM_THREADS", "1")
    # Propagate the parent's import roots so the spawned interpreter can import
    # ``olympiad_data`` regardless of whether the package is pip-installed or the
    # parent set up ``sys.path`` manually (e.g. ``sys.path.insert(0, "src")``).
    existing = env.get("PYTHONPATH", "")
    roots = [path for path in sys.path if path]
    if existing:
        roots.append(existing)
    seen: set[str] = set()
    ordered = [root for root in roots if not (root in seen or seen.add(root))]
    env["PYTHONPATH"] = os.pathsep.join(ordered)
    return env


@atexit.register
def _shutdown_all_workers() -> None:
    with _workers_lock:
        workers = list(_all_workers)
    for worker in workers:
        try:
            worker.close()
        except Exception:
            pass


def _worker_main() -> int:
    """Worker entry point: read framed obligations, verify, write framed results."""

    # Import inside the worker so the parent never imports z3.
    from olympiad_data.traces.tools.z3_backend import verify_obligation

    stdin = sys.stdin.buffer
    stdout = sys.stdout.buffer

    def _read_exact(count: int) -> bytes | None:
        chunks: list[bytes] = []
        remaining = count
        while remaining > 0:
            chunk = stdin.read(remaining)
            if not chunk:
                return None
            chunks.append(chunk)
            remaining -= len(chunk)
        return b"".join(chunks)

    while True:
        header = _read_exact(_HEADER.size)
        if header is None:
            return 0
        (length,) = _HEADER.unpack(header)
        body = _read_exact(length)
        if body is None:
            return 0
        request = json.loads(body.decode("utf-8"))
        obligation = VerificationObligation(
            kind=request["kind"],
            payload=_tuplify(request["payload"]),
        )
        # verify_obligation has its own try/except for Python-level errors; only a
        # native abort escapes, which simply kills this process (handled by parent).
        result = verify_obligation(obligation, timeout_ms=int(request["timeout_ms"]))
        out = json.dumps(
            {
                "status": result.status.value,
                "message": result.message,
                "details": list(result.details),
            }
        ).encode("utf-8")
        stdout.write(_HEADER.pack(len(out)))
        stdout.write(out)
        stdout.flush()


if __name__ == "__main__":
    if "--z3-worker" in sys.argv:
        raise SystemExit(_worker_main())
    raise SystemExit("z3_isolated is a worker module; run via verify_obligation_isolated()")
