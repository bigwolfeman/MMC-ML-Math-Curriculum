import random

import olympiad_data.generators.algebra.function_behavior  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry


def test_function_behavior_generators_register_and_generate():
    expected = {
        "quadratic_features": "6.17.1",
        "function_transformations": "6.17.2",
        "rational_function_features": "6.17.3",
    }

    for name, stage in expected.items():
        gen = GeneratorRegistry.get(name)
        problem = gen.generate(difficulty=0.2, _rng=random.Random(0))

        assert problem.stage == stage
        assert problem.difficulty == 1.0
        assert problem.problem_type in gen.problem_types
        assert problem.answer
        assert problem.steps
        assert all(step.content.startswith("$") and step.content.endswith("$") for step in problem.steps)
        assert "TODO" not in problem.question_template
        assert "{{" not in "\n".join(step.content for step in problem.steps)


def test_function_behavior_seed_sweep_covers_branches_and_edge_values():
    branch_markers = {
        "quadratic_features": ["vertex", "axis of symmetry", "range", "y-intercept", "x-intercepts"],
        "function_transformations": ["transformed point", "$a$", "$h$", "$k$"],
        "rational_function_features": [
            "vertical asymptote",
            "horizontal asymptote",
            "domain restriction",
            "hole",
        ],
    }

    for name, markers in branch_markers.items():
        gen = GeneratorRegistry.get(name)
        seen_markers = set()
        saw_zero = False
        saw_magnitude_border = False

        for seed in range(500):
            problem = gen.generate(_rng=random.Random(seed))
            surface = problem.question_template + "\n" + "\n".join(step.content for step in problem.steps)

            for marker in markers:
                if marker in surface:
                    seen_markers.add(marker)
            if "0" in surface:
                saw_zero = True
            if any(token in surface for token in ["999", "1,000", "1,001", "100,000", "1,000,000"]):
                saw_magnitude_border = True

        assert seen_markers == set(markers)
        assert saw_zero
        assert saw_magnitude_border
