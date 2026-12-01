import random

import olympiad_data.generators  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry


FORBIDDEN_TRACE_MARKERS = (
    "lane=",
    "route=",
    "stage=",
    "selected=",
    "choose_strategy:",
    "reject-invalid lane",
    "recognition_signal(",
    "matched_key=",
    "strategy=",
    "recognize:",
    "cue=",
)


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def test_stage5_6_targeted_branch_families_are_reachable_without_trace_markers():
    expected_types = {
        "5.6.2": {
            "mdist_single_lg",
            "mdist_single_lg_zero_inner",
            "mdist_single_lg_zero_outer",
            "mdist_single_lg_negative_solution",
            "mdist_single_lg_boundary_solution",
        },
        "6.6.3": {
            "system_general_eliminate_x",
            "system_general_eliminate_y",
            "system_general_zero_solution",
            "system_general_negative_solution",
            "system_general_boundary_coefficients",
        },
        "6.17.2": {
            "function_transformations_point",
            "function_transformations_scale",
            "function_transformations_horizontal_shift",
            "function_transformations_vertical_shift",
        },
    }

    for stage, wanted in expected_types.items():
        generator_name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
        gen = GeneratorRegistry.get(generator_name)
        seen = {
            gen.generate(difficulty=1.0, _rng=random.Random(seed)).problem_type
            for seed in range(160)
        }

        assert wanted <= seen

        for problem_type in wanted:
            problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(9001))
            surface = _surface(problem)

            assert problem.problem_type == problem_type
            assert not any(marker in surface for marker in FORBIDDEN_TRACE_MARKERS), surface


def test_stage6_general_systems_never_emit_zero_elimination_division():
    gen = GeneratorRegistry.get("alg_system_general")
    for problem_type in gen.problem_types:
        for seed in range(120):
            problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(seed))
            surface = _surface(problem)

            assert "÷ 0" not in surface
            assert "÷ −0" not in surface
            assert "divide_x" in {step.operation for step in problem.steps} or "divide_y" in {
                step.operation for step in problem.steps
            }
