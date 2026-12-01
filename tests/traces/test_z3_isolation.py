"""Fault-isolation contract for the Z3 obligation worker.

Z3 can ``abort()`` the whole process on ill-typed formulas (observed: z3 4.16.0
``generic_model_converter.cpp:34`` during a stage-16 holdout eval, which SIGSEGV'd
a multi-day training run). These tests pin the guarantee that the certification
solver can never again take down its host process, while still returning correct
verdicts on the happy path.
"""

from __future__ import annotations

import struct
import sys
import textwrap

import pytest

from olympiad_data.traces.tools import (
    VerificationStatus,
    crt_compatibility,
    finite_function_table_consistency,
    modular_branch_exhaustive,
    simple_graph_degree,
    verify_obligation,
    verify_obligation_isolated,
)
from olympiad_data.traces.tools import z3_isolated

pytest.importorskip("z3")

_HEADER = struct.Struct(">I")

_PARITY_OBLIGATIONS = (
    crt_compatibility(((2, 5), (3, 7))),            # coprime, compatible -> VERIFIED
    crt_compatibility(((0, 6), (1, 8))),            # gap 1 not divisible by gcd 2
    simple_graph_degree(vertices=4, degree=2),      # 4-cycle
    simple_graph_degree(vertices=3, degree=2),      # triangle
    modular_branch_exhaustive(modulus=3, residues=(0, 1, 2)),  # covers
    modular_branch_exhaustive(modulus=3, residues=(0, 1)),     # gap -> REFUTED
    finite_function_table_consistency(((1, 2), (1, 2), (3, 4))),  # consistent
    finite_function_table_consistency(((1, 2), (1, 5))),         # conflict -> REFUTED
)


@pytest.mark.parametrize("obligation", _PARITY_OBLIGATIONS)
def test_isolated_matches_in_process(obligation):
    """The isolated worker returns the same verdict as the in-process backend."""

    in_process = verify_obligation(obligation)
    isolated = verify_obligation_isolated(obligation)
    assert isolated.status is in_process.status
    # The result carries the original obligation (payload tuples intact).
    assert isolated.obligation == obligation


def _write_stub(tmp_path, body: str):
    stub = tmp_path / "stub_worker.py"
    stub.write_text(
        "import os, sys, struct, time\n"
        "H = struct.Struct('>I')\n"
        "def read_frame():\n"
        "    hdr = sys.stdin.buffer.read(4)\n"
        "    if len(hdr) < 4:\n"
        "        raise SystemExit(0)\n"
        "    (n,) = H.unpack(hdr)\n"
        "    return sys.stdin.buffer.read(n)\n"
        + textwrap.indent(textwrap.dedent(body), "")
    )
    return [sys.executable, str(stub)]


def test_worker_abort_becomes_unknown_and_respawns(tmp_path):
    """A native abort in the worker yields UNKNOWN; the parent survives."""

    command = _write_stub(tmp_path, "read_frame()\nos.abort()\n")
    worker = z3_isolated._Z3Worker(command=command)
    try:
        result = worker.verify(crt_compatibility(((2, 5), (3, 7))), timeout_ms=1000)
        assert result.status is VerificationStatus.UNKNOWN
        assert "crash" in result.message.lower()
    finally:
        worker.close()

    # The process is obviously still alive (we are running), and a fresh real
    # worker still produces correct verdicts after a crash.
    recovered = verify_obligation_isolated(crt_compatibility(((2, 5), (3, 7))))
    assert recovered.status is VerificationStatus.VERIFIED


def test_worker_hang_times_out_to_unknown(tmp_path, monkeypatch):
    """A worker that never responds yields UNKNOWN within the wall-clock budget."""

    monkeypatch.setattr(z3_isolated, "_RESPONSE_MARGIN_S", 1.0)
    command = _write_stub(tmp_path, "read_frame()\ntime.sleep(3600)\n")
    worker = z3_isolated._Z3Worker(command=command)
    try:
        result = worker.verify(crt_compatibility(((2, 5), (3, 7))), timeout_ms=0)
        assert result.status is VerificationStatus.UNKNOWN
        assert "timed out" in result.message.lower()
    finally:
        worker.close()


def test_worker_unavailable_status_passes_through(tmp_path):
    """An UNAVAILABLE verdict from the worker reaches the parent unchanged.

    This is the status a real z3-less environment returns, and require_z3 stages
    rely on it to reject; isolation must not silently upgrade it.
    """

    command = _write_stub(
        tmp_path,
        "import json\n"
        "read_frame()\n"
        "out = json.dumps({'status': 'unavailable', 'message': 'no z3', 'details': []}).encode()\n"
        "sys.stdout.buffer.write(H.pack(len(out)))\n"
        "sys.stdout.buffer.write(out)\n"
        "sys.stdout.buffer.flush()\n"
        "read_frame()\n",
    )
    worker = z3_isolated._Z3Worker(command=command)
    try:
        result = worker.verify(crt_compatibility(((2, 5), (3, 7))), timeout_ms=1000)
        assert result.status is VerificationStatus.UNAVAILABLE
        assert result.message == "no z3"
    finally:
        worker.close()


def test_isolation_toggle_falls_back_in_process(monkeypatch):
    """OLYMPIAD_Z3_ISOLATION=0 runs in-process (no worker spawned)."""

    monkeypatch.setenv("OLYMPIAD_Z3_ISOLATION", "0")
    assert not z3_isolated.isolation_enabled()
    result = verify_obligation_isolated(crt_compatibility(((2, 5), (3, 7))))
    assert result.status is VerificationStatus.VERIFIED
