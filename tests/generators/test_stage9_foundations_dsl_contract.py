import random

from olympiad_data.core.formatter import ProblemFormatter
from olympiad_data.core.types import Domain
from olympiad_data.generators.geometry import foundations_strategy  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import PHRASE_BANKS, WordSpinner


STAGE9_GENERATORS = {
    "9.1": "angle_chase_triangle_9_1",
    "9.2": "parallel_angle_chase_9_2",
    "9.3": "isosceles_angle_chase_9_3",
    "9.4": "right_triangle_altitude_9_4",
    "9.5": "similar_triangle_ratio_9_5",
    "9.6": "area_ratio_common_height_9_6",
    "9.7": "special_right_triangle_9_7",
}

DSL_PREFIXES = ("given:", "goal:", "use:", "fact:")
QUERY_SLOTS = ("{{GEOMETRY_FIND_QUERY}}", "{{GEOMETRY_DETERMINE_QUERY}}", "{{GEOMETRY_RECOVER_QUERY}}")


def _trace(problem):
    return "\n".join(step.content for step in problem.steps)


def test_stage9_foundations_register_exact_generators():
    for stage_id, generator_name in STAGE9_GENERATORS.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [generator_name]


def test_stage9_foundations_use_proof_state_dsl_before_symbolic_steps():
    for stage_id, generator_name in STAGE9_GENERATORS.items():
        gen = GeneratorRegistry.get(generator_name)
        for seed, problem_type in enumerate(gen.problem_types, start=20):
            problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(seed))
            trace = _trace(problem)

            assert problem.stage == stage_id
            assert problem.domain == Domain.GEOMETRY
            assert problem.problem_type == problem_type
            assert len(problem.steps) >= 6
            assert tuple(step.content.split(" ", 1)[0] for step in problem.steps[:4]) == DSL_PREFIXES
            assert all(not step.content.startswith("$") for step in problem.steps[:4])
            assert any(step.content.startswith("$") and step.content.endswith("$") for step in problem.steps[4:])
            assert "{{" not in trace
            assert "}}" not in trace


def test_stage9_foundations_questions_spin_query_slots():
    spinner = WordSpinner(PHRASE_BANKS, seed=0, strict=True)
    formatter = ProblemFormatter()

    for seed, generator_name in enumerate(STAGE9_GENERATORS.values(), start=100):
        gen = GeneratorRegistry.get(generator_name)
        for offset, problem_type in enumerate(gen.problem_types):
            problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(seed + offset))
            assert any(slot in problem.question_template for slot in QUERY_SLOTS)

            rendered = formatter.format(spinner.spin_problem(problem)).text
            assert "{{" not in rendered
            assert "}}" not in rendered
            assert "<|S|>" in rendered
            assert "<|A|>" in rendered
