import random

from olympiad_data.core.formatter import ProblemFormatter
from olympiad_data.generators.geometry import circle_strategy  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import PHRASE_BANKS, WordSpinner


STAGE10_CIRCLE_GENERATORS = {
    "10.1": "inscribed_angle_10_1",
    "10.2": "cyclic_quadrilateral_10_2",
    "10.3": "tangent_chord_angle_10_3",
    "10.4": "chord_intersection_power_10_4",
    "10.5": "secant_tangent_power_10_5",
    "10.6": "tangent_lengths_equal_10_6",
    "10.7": "radical_axis_power_10_7",
}

DSL_PREFIXES = ("given:", "goal:", "use:", "fact:")
QUERY_SLOTS = ("{{GEOMETRY_FIND_QUERY}}", "{{GEOMETRY_DETERMINE_QUERY}}", "{{GEOMETRY_RECOVER_QUERY}}")


def _trace(problem):
    return "\n".join(step.content for step in problem.steps)


def test_stage10_circle_generators_keep_exact_registry_names_and_stages():
    for stage, name in STAGE10_CIRCLE_GENERATORS.items():
        assert GeneratorRegistry.for_stage(stage, instantiate=False) == [name]

        problem = GeneratorRegistry.get(name).generate(_rng=random.Random(0))
        assert problem.stage == stage


def test_stage10_circle_traces_start_with_canonical_proof_state():
    for name in STAGE10_CIRCLE_GENERATORS.values():
        gen = GeneratorRegistry.get(name)
        for seed in range(20):
            problem = gen.generate(_rng=random.Random(seed))
            prefix = problem.steps[:4]

            assert tuple(step.content.split(":", 1)[0] + ":" for step in prefix) == DSL_PREFIXES
            assert [step.operation for step in prefix] == ["given", "goal", "use_theorem", "fact"]
            assert all(not step.content.startswith("$") for step in prefix)
            assert all(step.content.startswith(DSL_PREFIXES) for step in prefix)
            assert problem.steps[4].content.startswith("$")
            assert "{{" not in _trace(problem)
            assert "}}" not in _trace(problem)


def test_stage10_circle_question_slots_spin_but_traces_remain_slot_free():
    spinner = WordSpinner(PHRASE_BANKS, seed=0, strict=True)
    formatter = ProblemFormatter()

    for name in STAGE10_CIRCLE_GENERATORS.values():
        gen = GeneratorRegistry.get(name)
        for seed, problem_type in enumerate(gen.problem_types, start=100):
            problem = gen.generate(problem_type=problem_type, _rng=random.Random(seed))

            assert any(slot in problem.question_template for slot in QUERY_SLOTS)
            assert "{{" not in _trace(problem)
            assert "}}" not in _trace(problem)

            spun = spinner.spin_problem(problem)
            rendered = formatter.format(spun).text

            assert "{{" not in spun.question
            assert "}}" not in spun.question
            assert "{{" not in rendered
            assert "}}" not in rendered
