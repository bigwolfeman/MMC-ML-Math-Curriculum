"""Shared fixture builders for the stage 71-84 breadth verified_goal op tests.

Builds a minimal colon-envelope Problem (PLAN §1.2 shape) carrying a single
``check: verified_goal data=b64:...`` payload, then asserts through the real
``build_certification_report`` path: positive payloads must certify C2 and
negative payloads must REFUTE (fail-closed). No oracle internals are called
directly — the tests exercise the same path production certification uses.
"""

from __future__ import annotations

import base64
import json

from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.certification.oracles._answer_bind import expected_answer
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ReasoningStep

_ANSWER = "certified"


def encode_payload(data: dict) -> str:
    encoded = base64.urlsafe_b64encode(
        json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).decode("ascii")
    return f"b64:{encoded}"


def breadth_problem(
    checks: list[dict],
    *,
    stage: str,
    check_id: str,
    domain: Domain = Domain.COMPETITION,
) -> Problem:
    family = f"breadth_fixture_{stage.replace('.', '_')}"
    surface = f"fixture data for substage {stage}"
    # The oracle now binds problem.answer to the recomputed canonical answer for
    # bound substages. Positive fixtures must therefore carry that answer; for a
    # substage/op combination with no binder the fixture falls back to the
    # placeholder (still unbound, still accepted). Refute fixtures corrupt a
    # check, so the op refutes before answer-binding regardless of this value.
    answer = expected_answer(stage, checks) or _ANSWER
    payload = {
        "check_id": check_id,
        "family": family,
        "substage": stage,
        "answer": answer,
        "certifies_leaf": "L_fix",
        "surface": surface,
        "checks": checks,
    }
    steps = (
        f"given: family={family}; {surface}",
        f"goal: certify substage {stage} fixture leaf",
        "signals: exact finite data are exposed for independent recomputation",
        f"case: {family}/standard",
        "legal_transform: verified_goal finite_leaf declared",
        "claim: P0 structured finite data are declared",
        f"prove_leaf: L_fix verified_goal family={family}",
        f"check: verified_goal data={encode_payload(payload)}",
        f"verified_by: L_fix <- {check_id}",
        f"answer: {answer}",
    )
    return Problem(
        question_template="fixture",
        steps=tuple(ReasoningStep(content=step) for step in steps),
        answer=answer,
        stage=stage,
        domain=domain,
        problem_type=f"{family}_leaf",
        difficulty=1.0,
    )


def _payload_check(report, check_id: str):
    return next(check for check in report.checks if check.id == check_id)


def assert_certifies(checks: list[dict], *, stage: str, check_id: str):
    report = build_certification_report(
        breadth_problem(checks, stage=stage, check_id=check_id),
        required_level="C2",
        use_z3=False,
    )
    payload_check = _payload_check(report, check_id)
    assert payload_check.status.value == "verified", payload_check.details
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert report.accepted
    return report


def assert_refutes(checks: list[dict], *, stage: str, check_id: str):
    report = build_certification_report(
        breadth_problem(checks, stage=stage, check_id=check_id),
        required_level="C2",
        use_z3=False,
    )
    payload_check = _payload_check(report, check_id)
    assert payload_check.status.value == "refuted", (
        f"expected refutation, got {payload_check.status.value}: {payload_check.details}"
    )
    assert not report.accepted
    return report
