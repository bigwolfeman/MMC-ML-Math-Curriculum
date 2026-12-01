import math
import random
import re

from olympiad_data.generators.geometry import circle_strategy, foundations_strategy  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry


DECIMAL_NUMBER_RE = re.compile(r"\d+\.\d+")
RADIAN_CONVERSION_RE = re.compile(r"\d+°=(?:\d+)?π(?:/\d+)?")


def _surface(problem):
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def _problem(name, problem_type, seed):
    return GeneratorRegistry.get(name).generate(problem_type=problem_type, _rng=random.Random(seed))


def test_stage9_active_angle_chases_emit_exact_radian_variants():
    cases = (
        ("angle_chase_triangle_9_1", "triangle_sum", 184, "π/6", 8, math.pi / 6),
        ("parallel_angle_chase_9_2", "same_side", 2, "π/4", 8, math.pi / 4),
        ("isosceles_angle_chase_9_3", "vertex_from_base", 11, "π/2", 8, math.pi / 2),
    )

    for name, problem_type, seed, expected_answer, expected_steps, expected_numeric in cases:
        problem = _problem(name, problem_type, seed)
        surface = _surface(problem)

        assert problem.answer == expected_answer
        assert math.isclose(problem.numeric_answer, expected_numeric)
        assert len(problem.steps) == expected_steps
        assert "π" in surface
        assert "°" not in problem.question_template
        assert "°" not in problem.answer
        assert RADIAN_CONVERSION_RE.search("\n".join(step.content for step in problem.steps))
        assert not DECIMAL_NUMBER_RE.search(surface)


def test_stage10_circle_angle_generators_emit_exact_radian_variants():
    cases = (
        ("inscribed_angle_10_1", "angle_from_arc", 11, "π/4", 7, math.pi / 4),
        ("cyclic_quadrilateral_10_2", "opposite_angle", 19, "π/2", 8, math.pi / 2),
        ("tangent_chord_angle_10_3", "angle_from_arc", 11, "π/4", 7, math.pi / 4),
    )

    for name, problem_type, seed, expected_answer, expected_steps, expected_numeric in cases:
        problem = _problem(name, problem_type, seed)
        surface = _surface(problem)

        assert problem.answer == expected_answer
        assert math.isclose(problem.numeric_answer, expected_numeric)
        assert len(problem.steps) == expected_steps
        assert "π" in surface
        assert "°" not in problem.question_template
        assert "°" not in problem.answer
        assert RADIAN_CONVERSION_RE.search("\n".join(step.content for step in problem.steps))
        assert not DECIMAL_NUMBER_RE.search(surface)


def test_radian_unit_selection_is_deterministic_for_seeded_problem_type():
    first = _problem("angle_chase_triangle_9_1", "right_complement", 6)
    second = _problem("angle_chase_triangle_9_1", "right_complement", 6)

    assert _surface(first) == _surface(second)
    assert first.numeric_answer == second.numeric_answer
    assert first.answer == "π/3"


def test_no_unanchored_radian_variant_for_equiangular_no_measure_question():
    problem = _problem("angle_chase_triangle_9_1", "equiangular_check", 0)
    surface = _surface(problem)

    assert problem.answer == "60°"
    assert "π" not in surface
