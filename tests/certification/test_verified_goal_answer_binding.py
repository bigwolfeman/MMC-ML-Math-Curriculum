"""Answer-binding contract for the legacy verified_goal roots (27 + 71-84).

AuditC proved the legacy payload path certified a *coordinated wrong answer*:
the generator emits a wrong final answer whose intermediate checks stay
self-consistent (e.g. a tiny sufficiency witness ``delta=1/999999``) and the
oracle only echoed ``data["answer"] == problem.answer``. These tests lock in the
fix: the oracle now RECOMPUTES the canonical answer and REFUTES a mismatch.

Each case (a) generates a genuine problem and asserts it certifies, then
(b) corrupts BOTH ``problem.answer`` and the payload ``answer`` field to a
wrong-but-internally-consistent value and asserts the verified_goal check now
REFUTES. The 72.1 case additionally coordinates the answer-bearing witness field
(the exact AuditC exploit).
"""

from __future__ import annotations

import base64
import json
import random
from dataclasses import replace

import pytest

from olympiad_data.certification import build_certification_report
from olympiad_data.generators.base import ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
import olympiad_data.generators  # noqa: F401  (populate the registry)


def _generator_for(stage: str):
    for name in GeneratorRegistry.list_all():
        try:
            gen = GeneratorRegistry.get(name)
        except Exception:  # noqa: BLE001 - skip un-instantiable registrations
            continue
        if str(getattr(gen, "stage", "")) == stage:
            return gen
    raise AssertionError(f"no generator registered for stage {stage}")


def _decode(payload: str):
    return json.loads(base64.urlsafe_b64decode(payload[4:].encode()).decode())


def _encode(data) -> str:
    blob = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
    return "b64:" + base64.urlsafe_b64encode(blob).decode()


def _vg_refuted(report) -> bool:
    return any(
        str(getattr(c, "kind", "")) == "verified_goal_payload" and c.status.value == "refuted"
        for c in report.checks
    )


def _vg_verified(report) -> bool:
    checks = [c for c in report.checks if str(getattr(c, "kind", "")) == "verified_goal_payload"]
    return bool(checks) and all(c.status.value == "verified" for c in checks)


def _corrupt(problem, wrong_answer: str, mutate=None):
    data = _decode(problem.cert_payload)
    payloads = [data] if isinstance(data, dict) else data
    if mutate is not None:
        mutate(payloads)
    for entry in payloads:  # coordinated: payload answer matches problem answer
        entry["answer"] = wrong_answer
    encoded = _encode(payloads[0] if isinstance(data, dict) else payloads)
    steps = tuple(
        ReasoningStep(content=(f"answer: {wrong_answer}" if str(s.content).startswith("answer:") else str(s.content)))
        for s in problem.steps
    )
    return replace(
        problem, steps=steps, answer=wrong_answer, symbolic_answer=wrong_answer, cert_payload=encoded
    )


def _tiny_delta(payloads):
    # AuditC: a sufficiency-valid but non-canonical witness in the answer-bearing
    # check. The eps_delta_linear op accepts any 0 < delta <= eps/|slope|.
    for entry in payloads:
        for check in entry.get("checks", []):
            if check.get("op") == "eps_delta_linear":
                check["delta"] = [1, 999999]


# (stage, wrong_answer, coordinated_check_mutation)
_CASES = [
    ("72.1", "delta=1/999999", _tiny_delta),   # the exact AuditC exploit
    ("72.7", "delta=1/999999", _tiny_delta),
    ("27.5", "not_concyclic(A,B,C,D)", None),  # structural verdict lie
    ("27.1", "degenerate", None),
    ("27.2", "on_line(P,A,B)_LIE", None),
    ("71.2", "N=1", None),                      # witness answer lie (too-small N)
    ("71.7", "diverges_LIE", None),
    # Breadth band (recompute ops): answer diverges from op-recomputed value.
    ("73.2", "z^2=99+99i", None),
    ("74.5", "mst=99999", None),
    ("77.4", "x1=99999", None),
    ("80.2", "I=99999", None),
    ("81.1", "metric_LIE", None),               # topology verdict lie
    ("83.3", "x=999 mod 35", None),             # CRT residue lie
    ("84.6", "inv=99999", None),                # modular-inverse witness lie
]


@pytest.mark.parametrize("stage,wrong,mutate", _CASES)
def test_coordinated_wrong_answer_refutes(stage, wrong, mutate):
    gen = _generator_for(stage)
    # Find a seed whose correct output certifies (branchy generators vary).
    correct = None
    for seed in range(40):
        candidate = gen.generate(_rng=random.Random(seed * 41 + 5))
        report = build_certification_report(candidate, use_z3=False)
        if _vg_verified(report) and candidate.answer != wrong:
            correct = candidate
            break
    assert correct is not None, f"no certifying correct sample for {stage}"

    corrupted = _corrupt(correct, wrong, mutate)
    report = build_certification_report(corrupted, use_z3=False)
    assert _vg_refuted(report), (
        f"{stage}: coordinated wrong answer {wrong!r} was not refuted; "
        f"vg checks = {[(c.id, c.status.value) for c in report.checks if 'verified_goal' in str(c.kind)]}"
    )


def test_72_1_correct_still_certifies():
    """Guard the empty-diff side: the canonical 72.1 answer still certifies."""
    gen = _generator_for("72.1")
    for seed in range(20):
        problem = gen.generate(_rng=random.Random(seed))
        report = build_certification_report(problem, use_z3=False)
        assert _vg_verified(report), f"72.1 seed {seed} lost its C2 leaf"
