from __future__ import annotations

import random
from dataclasses import replace

import pytest

from olympiad_data.generators.geometry import (  # noqa: F401
    circle_strategy,
    foundations_strategy,
    missing_topics,
    question_variants,
    synthesis_strategy,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces import GeometryTraceValidationReport, verify_geometry_trace


CANONICAL_STAGE9_10_11_GENERATORS = (
    "angle_chase_triangle_9_1",
    "parallel_angle_chase_9_2",
    "isosceles_angle_chase_9_3",
    "right_triangle_altitude_9_4",
    "similar_triangle_ratio_9_5",
    "area_ratio_common_height_9_6",
    "special_right_triangle_9_7",
    "heron_exact_area_9_8",
    "angle_bisector_theorem_9_9",
    "inscribed_angle_10_1",
    "cyclic_quadrilateral_10_2",
    "tangent_chord_angle_10_3",
    "chord_intersection_power_10_4",
    "secant_tangent_power_10_5",
    "tangent_lengths_equal_10_6",
    "radical_axis_power_10_7",
    "external_secant_tangent_angle_10_8",
    "line_circle_strategy_10_9",
    "ceva_ratio_11_1",
    "menelaus_ratio_11_2",
    "centroid_median_ratio_11_3",
    "coordinate_line_intersection_11_4",
    "affine_section_ratio_11_5",
    "reflection_rotation_11_6",
    "shoelace_area_11_7",
    "ptolemy_cyclic_11_8",
    "stewart_median_11_9",
    "mass_points_11_10",
    "homothety_scale_11_11",
    "inversion_power_11_12",
    "angle_bisector_ratio_11_13",
    "theorem_recognition_11_14",
    "auxiliary_construction_discovery_11_15",
)


def _problem(generator_name: str, *, problem_type: str | None = None, seed: int = 0):
    return GeneratorRegistry.get(generator_name).generate(
        problem_type=problem_type,
        _rng=random.Random(seed),
    )


def _with_content(steps, index: int, content: str):
    mutated = list(steps)
    mutated[index] = replace(mutated[index], content=content)
    return tuple(mutated)


def _with_contents(steps, replacements: dict[int, str]):
    mutated = list(steps)
    for index, content in replacements.items():
        mutated[index] = replace(mutated[index], content=content)
    return tuple(mutated)


@pytest.mark.parametrize("generator_name", CANONICAL_STAGE9_10_11_GENERATORS)
def test_validator_accepts_real_stage9_10_11_generator_trace_surfaces(generator_name):
    problem = _problem(generator_name, seed=0)

    report = verify_geometry_trace(problem.steps)

    assert isinstance(report, GeometryTraceValidationReport)
    assert report.valid is True
    assert report.errors == ()
    assert report.checked_steps == len(problem.steps)
    assert report.theorem_key is not None


@pytest.mark.parametrize("generator_name", CANONICAL_STAGE9_10_11_GENERATORS)
def test_validator_accepts_each_reachable_stage9_10_11_problem_type(generator_name):
    generator = GeneratorRegistry.get(generator_name)
    for seed, problem_type in enumerate(generator.problem_types, start=123):
        problem = generator.generate(problem_type=problem_type, _rng=random.Random(seed))

        report = verify_geometry_trace(problem.steps)

        assert report.valid is True, (generator_name, problem_type, report.errors)


@pytest.mark.parametrize(
    ("generator_name", "problem_type", "theorem_key"),
    (
        ("angle_chase_triangle_9_1", "triangle_sum", "triangle_angle_sum"),
        ("angle_chase_triangle_9_1", "exterior_angle", "exterior_angle_theorem"),
        ("inscribed_angle_10_1", "angle_from_arc", "inscribed_angle_theorem"),
        ("inscribed_angle_10_1", "arc_from_angle", "inscribed_angle_theorem"),
        ("angle_bisector_theorem_9_9", "split_opposite_side", "angle_bisector_theorem"),
        ("external_secant_tangent_angle_10_8", "external_angle_from_arcs", "external_angle_arc_difference"),
        ("line_circle_strategy_10_9", "line_circle_intersection", "substitute_line_into_circle"),
    ),
)
def test_validator_recomputes_first_slice_numeric_invariants(generator_name, problem_type, theorem_key):
    problem = _problem(generator_name, problem_type=problem_type, seed=0)

    report = verify_geometry_trace(problem.steps)

    assert report.valid is True
    assert report.errors == ()
    assert report.theorem_key == theorem_key


def test_heron_slice_is_structural_and_reports_that_limit():
    problem = _problem("heron_exact_area_9_8", problem_type="surd_area", seed=0)

    report = verify_geometry_trace(problem.steps)

    assert report.valid is True
    assert report.errors == ()
    assert report.theorem_key == "heron_formula"
    assert any("structural validation only" in warning for warning in report.warnings)


def test_bad_prefix_order_is_rejected():
    problem = _problem("angle_chase_triangle_9_1", problem_type="triangle_sum", seed=0)
    reordered = (problem.steps[1], problem.steps[0], *problem.steps[2:])

    report = verify_geometry_trace(reordered)

    assert report.valid is False
    assert any("expected proof-state order" in error for error in report.errors)


def test_missing_required_proof_state_fields_are_rejected():
    problem = _problem("angle_chase_triangle_9_1", problem_type="triangle_sum", seed=0)
    without_goal = tuple(step for step in problem.steps if not step.content.startswith("goal:"))

    report = verify_geometry_trace(without_goal)

    assert report.valid is False
    assert any("trace must include a goal:" in error for error in report.errors)


def test_unsupported_theorem_key_is_rejected():
    problem = _problem("angle_chase_triangle_9_1", problem_type="triangle_sum", seed=0)
    steps = _with_content(problem.steps, 2, "use: fake_geometry_theorem")

    report = verify_geometry_trace(steps)

    assert report.valid is False
    assert any("unsupported geometry theorem key" in error for error in report.errors)


@pytest.mark.parametrize(
    ("generator_name", "problem_type", "step_index", "bad_content", "expected_error"),
    (
        ("parallel_angle_chase_9_2", "corresponding", 0, "given: corresponding(angle1=90°,angle2)", "parallel-line predicate"),
        ("cyclic_quadrilateral_10_2", "opposite_angle", 0, "given: angle(A)=90°", "cyclic predicate"),
        ("tangent_chord_angle_10_3", "angle_from_arc", 0, "given: chord(AB), arc_AB=90°", "tangent-chord predicate"),
        ("ptolemy_cyclic_11_8", "rectangle_diagonal", 0, "given: rectangle(ABCD)", "cyclic predicate"),
        ("line_circle_strategy_10_9", "line_circle_intersection", 0, "given: circle(x²+y²=r²)", "circle-line predicate"),
        ("auxiliary_construction_discovery_11_15", "median_parallel_witness", 0, "given: BC known", "auxiliary witness"),
    ),
)
def test_missing_theorem_preconditions_are_rejected_before_use(
    generator_name,
    problem_type,
    step_index,
    bad_content,
    expected_error,
):
    problem = _problem(generator_name, problem_type=problem_type, seed=0)
    steps = _with_content(problem.steps, step_index, bad_content)

    report = verify_geometry_trace(steps)

    assert report.valid is False
    assert any(expected_error in error for error in report.errors)


def test_post_use_fact_is_not_accepted_as_ptolemy_precondition():
    problem = _problem("ptolemy_cyclic_11_8", problem_type="rectangle_diagonal", seed=0)
    steps = _with_contents(
        problem.steps,
        {
            0: "given: rectangle(ABCD)",
            3: "fact: cyclic(ABCD)",
        },
    )

    report = verify_geometry_trace(steps)

    assert report.valid is False
    assert any("missing cyclic predicate before use step" in error for error in report.errors)


def test_unresolved_trace_slots_are_rejected():
    problem = _problem("angle_chase_triangle_9_1", problem_type="triangle_sum", seed=0)
    steps = _with_content(problem.steps, 0, "given: {{GEOMETRY_FIND_QUERY}}")

    report = verify_geometry_trace(steps)

    assert report.valid is False
    assert any("unresolved trace slot marker" in error for error in report.errors)


def test_malformed_equation_wrapper_is_rejected():
    problem = _problem("angle_chase_triangle_9_1", problem_type="triangle_sum", seed=0)
    steps = _with_content(problem.steps, 4, "$A+B+C=180°")

    report = verify_geometry_trace(steps)

    assert report.valid is False
    assert any("malformed LaTeX equation wrapper" in error for error in report.errors)


def test_degenerate_triangle_angles_are_rejected():
    problem = _problem("angle_chase_triangle_9_1", problem_type="triangle_sum", seed=0)
    steps = _with_content(problem.steps, 0, "given: angle(A)=100°, angle(B)=80°")

    report = verify_geometry_trace(steps)

    assert report.valid is False
    assert any("nondegenerate triangle" in error for error in report.errors)


def test_degenerate_triangle_sides_are_rejected_for_heron():
    problem = _problem("heron_exact_area_9_8", problem_type="integer_area", seed=0)
    steps = _with_content(problem.steps, 5, "$s=(1+2+3)/2=3$")

    report = verify_geometry_trace(steps)

    assert report.valid is False
    assert any("triangle inequalities" in error for error in report.errors)


def test_bad_directed_arc_precondition_is_rejected():
    problem = _problem("external_secant_tangent_angle_10_8", problem_type="external_angle_from_arcs", seed=0)
    steps = _with_content(problem.steps, 5, "$m∠P=(98°−100°)/2$")

    report = verify_geometry_trace(steps)

    assert report.valid is False
    assert any("directed arc precondition" in error for error in report.errors)


def test_auxiliary_construction_without_concrete_witness_is_rejected():
    problem = _problem("auxiliary_construction_discovery_11_15", problem_type="median_parallel_witness", seed=0)
    steps = _with_content(problem.steps, 3, "fact: midpoint_exists")

    report = verify_geometry_trace(steps)

    assert report.valid is False
    assert any("missing concrete construction witness" in error for error in report.errors)


@pytest.mark.parametrize(
    ("generator_name", "problem_type", "step_index", "bad_content", "expected_error"),
    (
        ("angle_chase_triangle_9_1", "triangle_sum", 7, "$C=13°$", "triangle_angle_sum"),
        ("angle_chase_triangle_9_1", "exterior_angle", 6, "$x=121°$", "exterior_angle_theorem"),
        ("inscribed_angle_10_1", "angle_from_arc", 6, "$∠ABC=7°$", "inscribed_angle_theorem"),
        ("angle_bisector_theorem_9_9", "split_opposite_side", 6, "$DC=64·25/(15+25)=41$", "angle_bisector_theorem"),
        ("external_secant_tangent_angle_10_8", "external_angle_from_arcs", 6, "$m∠P=2°$", "external_angle_arc_difference"),
        ("line_circle_strategy_10_9", "line_circle_intersection", 6, "$(x,y)=(−81, 60), (81, 60)$", "substitute_line_into_circle"),
    ),
)
def test_theorem_specific_numeric_defects_are_rejected(
    generator_name,
    problem_type,
    step_index,
    bad_content,
    expected_error,
):
    problem = _problem(generator_name, problem_type=problem_type, seed=0)
    steps = _with_content(problem.steps, step_index, bad_content)

    report = verify_geometry_trace(steps)

    assert report.valid is False
    assert any(expected_error in error for error in report.errors)
