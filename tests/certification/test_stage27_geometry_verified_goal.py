"""Tests for the stage-27 geometry ops added to the verified_goal payload oracle.

Covers the gate extension (stage 27 routes to check id
``verified_geometry_predicates``) and the six exact-integer predicate ops:
concyclic_det, directed_angle_eq, tangent_line_circle, ratio_product_one,
cross_ratio_eq, similar_orientation. Every op has a certifying payload and a
refuting payload.
"""

from __future__ import annotations

import base64
import json
from dataclasses import replace

from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.certification.oracles._answer_bind import expected_answer
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ReasoningStep

_SURFACE = "A=(0,0), B=(4,0), C=(4,4), D=(0,4)"
_ANSWER = "predicate certified"


def _fixture_answer(checks: list[dict], stage: str) -> str:
    # The oracle now binds problem.answer to the recomputed canonical answer for
    # bound substages; carry that answer so positive fixtures certify. Ops with
    # no binder under this substage stay unbound (placeholder is fine).
    return expected_answer(stage, checks) or _ANSWER


def _payload(checks: list[dict], *, stage: str = "27.5", answer: str | None = None) -> str:
    data = {
        "check_id": "verified_geometry_predicates",
        "family": "geometry_predicate_fixture",
        "substage": stage,
        "answer": answer if answer is not None else _fixture_answer(checks, stage),
        "certifies_leaf": "L_geo",
        "surface": _SURFACE,
        "checks": checks,
    }
    encoded = base64.urlsafe_b64encode(json.dumps(data).encode("utf-8")).decode("ascii")
    return f"b64:{encoded}"


def _problem(checks: list[dict], *, stage: str = "27.5") -> Problem:
    answer = _fixture_answer(checks, stage)
    steps = (
        f"given: {_SURFACE}",
        "goal: certify the synthetic predicate with one coordinate certificate leaf",
        "signals: exact integer predicate certificate",
        "recognize: strategy=geometry_leaf_verification",
        "claim: P0 integer coordinates are declared",
        "prove_leaf: L_geo verified_goal family=geometry_predicate_fixture",
        f"check: verified_goal data={_payload(checks, stage=stage, answer=answer)}",
        "verified_by: L_geo <- verified_geometry_predicates",
        f"answer: {answer}",
    )
    return Problem(
        question_template="fixture",
        steps=tuple(ReasoningStep(content=step) for step in steps),
        answer=answer,
        stage=stage,
        domain=Domain.GEOMETRY,
        problem_type="geometry_predicate_fixture",
        difficulty=1.0,
    )


def _check(report, check_id: str):
    return next(check for check in report.checks if check.id == check_id)


def _assert_certifies(checks: list[dict]):
    report = build_certification_report(_problem(checks), policy="olympiad_certified")
    payload_check = _check(report, "verified_geometry_predicates")
    assert payload_check.status.value == "verified", payload_check.details
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    return report


def _assert_refutes(checks: list[dict]):
    report = build_certification_report(_problem(checks), policy="olympiad_certified")
    payload_check = _check(report, "verified_geometry_predicates")
    assert payload_check.status.value == "refuted", payload_check.details
    assert not report.accepted
    return report


def test_concyclic_det_certifies_square_vertices():
    # (0,0),(4,0),(4,4),(0,4) lie on the circle centered (2,2), r^2=8.
    _assert_certifies(
        [
            {"op": "concyclic_det", "a": [0, 0], "b": [4, 0], "c": [4, 4], "d": [0, 4], "expected": True},
            # Exclude the collinear degeneracy on three of the points.
            {"op": "det_zero", "a": [0, 0], "b": [4, 0], "c": [4, 4], "expected": False},
        ]
    )


def test_concyclic_det_refutes_off_circle_point():
    _assert_refutes(
        [
            {"op": "concyclic_det", "a": [0, 0], "b": [4, 0], "c": [4, 4], "d": [1, 2], "expected": True},
        ]
    )


def test_directed_angle_eq_certifies_tan_equality_mod_pi():
    # dang((1,0),(1,1)) = dang((2,0),(3,3)) = 45 degrees mod 180.
    _assert_certifies(
        [
            {"op": "directed_angle_eq", "u1": [1, 0], "v1": [1, 1], "u2": [2, 0], "v2": [3, 3], "expected": True},
            # The 90-degree case: both dot products vanish.
            {"op": "directed_angle_eq", "u1": [1, 0], "v1": [0, 1], "u2": [1, 1], "v2": [-1, 1], "expected": True},
        ]
    )


def test_directed_angle_eq_refutes_unequal_angles():
    # 45 degrees vs arctan(2): not equal mod pi.
    _assert_refutes(
        [
            {"op": "directed_angle_eq", "u1": [1, 0], "v1": [1, 1], "u2": [1, 0], "v2": [1, 2], "expected": True},
        ]
    )


def test_directed_angle_eq_refutes_zero_direction_vector():
    _assert_refutes(
        [
            {"op": "directed_angle_eq", "u1": [0, 0], "v1": [1, 1], "u2": [1, 0], "v2": [1, 1], "expected": True},
        ]
    )


def test_tangent_line_circle_certifies_exact_tangency():
    # Line y=2 through (-3,2),(5,2) is tangent to the circle centered (0,0), r^2=4.
    _assert_certifies(
        [
            {"op": "tangent_line_circle", "p": [-3, 2], "q": [5, 2], "center": [0, 0], "radius2": 4, "expected": True},
        ]
    )


def test_tangent_line_circle_refutes_secant_line():
    _assert_refutes(
        [
            {"op": "tangent_line_circle", "p": [-3, 2], "q": [5, 2], "center": [0, 0], "radius2": 5, "expected": True},
        ]
    )


def test_ratio_product_one_certifies_ceva_and_menelaus():
    _assert_certifies(
        [
            {"op": "ratio_product_one", "ratios": [[1, 2], [4, 3], [3, 2]], "sign": 1, "expected": True},
            {"op": "ratio_product_one", "ratios": [[-1, 2], [4, 3], [3, 2]], "sign": -1, "expected": True},
        ]
    )


def test_ratio_product_one_refutes_broken_product():
    _assert_refutes(
        [
            {"op": "ratio_product_one", "ratios": [[1, 2], [4, 3], [1, 1]], "sign": 1, "expected": True},
        ]
    )


def test_ratio_product_one_refutes_zero_denominator():
    _assert_refutes(
        [
            {"op": "ratio_product_one", "ratios": [[1, 0]], "sign": 1, "expected": True},
        ]
    )


def test_cross_ratio_eq_certifies_harmonic_quadruple():
    # (0,6;2,-6) = -1 on the parameterized line.
    _assert_certifies(
        [
            {"op": "cross_ratio_eq", "t": [0, 6, 2, -6], "equals": [-1, 1], "expected": True},
        ]
    )


def test_cross_ratio_eq_refutes_non_harmonic_quadruple():
    _assert_refutes(
        [
            {"op": "cross_ratio_eq", "t": [0, 6, 2, 5], "equals": [-1, 1], "expected": True},
        ]
    )


def test_cross_ratio_eq_refutes_repeated_parameter():
    _assert_refutes(
        [
            {"op": "cross_ratio_eq", "t": [0, 6, 6, -6], "equals": [-1, 1], "expected": True},
        ]
    )


def test_similar_orientation_certifies_spiral_similarity():
    # Multiplication by 1+2i maps (0,0),(1,0),(0,1) to (0,0),(1,2),(-2,1).
    _assert_certifies(
        [
            {
                "op": "similar_orientation",
                "a": [0, 0], "b": [1, 0], "c": [0, 1],
                "a2": [0, 0], "b2": [1, 2], "c2": [-2, 1],
                "expected": True,
            },
            # Orientation-reversing variant: reflection across the x-axis.
            {
                "op": "similar_orientation",
                "a": [0, 0], "b": [1, 0], "c": [0, 1],
                "a2": [0, 0], "b2": [1, 0], "c2": [0, -1],
                "reflect": True,
                "expected": True,
            },
        ]
    )


def test_similar_orientation_refutes_non_similar_triangles():
    _assert_refutes(
        [
            {
                "op": "similar_orientation",
                "a": [0, 0], "b": [1, 0], "c": [0, 1],
                "a2": [0, 0], "b2": [1, 2], "c2": [1, 1],
                "expected": True,
            },
        ]
    )


def test_stage_27_payload_binds_answer_and_stage():
    # A payload emitted for another substage must not certify here.
    report = build_certification_report(
        _problem(
            [{"op": "concyclic_det", "a": [0, 0], "b": [4, 0], "c": [4, 4], "d": [0, 4], "expected": True}],
            stage="27.5",
        ),
        policy="olympiad_certified",
    )
    assert _check(report, "verified_geometry_predicates").status.value == "verified"

    mismatched = replace(
        _problem(
            [{"op": "concyclic_det", "a": [0, 0], "b": [4, 0], "c": [4, 4], "d": [0, 4], "expected": True}],
            stage="27.5",
        ),
        stage="27.6",
    )
    report = build_certification_report(mismatched, policy="olympiad_certified")
    check = _check(report, "verified_geometry_predicates")
    assert check.status.value == "refuted"
    assert any("stage binding" in detail for detail in check.details)
