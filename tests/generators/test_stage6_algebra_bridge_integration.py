import random

import olympiad_data.generators  # noqa: F401
from olympiad_data.curriculum.stages import get_substage_config
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import PHRASE_BANKS, WordSpinner


NEW_STAGE6_GENERATORS = {
    "6.17.1": "quadratic_features",
    "6.17.2": "function_transformations",
    "6.17.3": "rational_function_features",
    "6.18.1": "quadratic_sign_chart_ineq",
    "6.18.2": "rational_sign_chart_ineq",
    "6.19.1": "discriminant_parameter_cases",
    "6.19.2": "vieta_root_transform",
    "6.20.1": "algebra_identity_simplify",
    "6.21.1": "algebra_modeling_6_21_1",
    "6.21.2": "exponential_modeling_6_21_2",
    "6.22.1": "scientific_notation_arithmetic_6_22_1",
    "6.22.2": "significant_figures_6_22_2",
    "6.22.3": "large_formula_evaluation_6_22_3",
    "6.22.4": "large_quadratic_evaluation_6_22_4",
    "6.22.5": "large_linear_equations_6_22_5",
}


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def test_stage6_bridge_substages_register_through_package_imports():
    for stage_id, generator_name in NEW_STAGE6_GENERATORS.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [generator_name]


def test_stage6_bridge_generators_generate_strict_spun_step_bounded_traces():
    for stage_id, generator_name in NEW_STAGE6_GENERATORS.items():
        cfg = get_substage_config(stage_id)
        gen = GeneratorRegistry.get(generator_name)
        for seed in range(30):
            problem = gen.generate(difficulty=1.0, _rng=random.Random(seed))
            question = WordSpinner(PHRASE_BANKS, seed=seed, strict=True).spin(problem.question_template)

            assert question
            assert "{{" not in question
            assert problem.stage == stage_id
            assert cfg.min_steps <= len(problem.steps) <= cfg.max_steps
            assert problem.answer
            assert all(step.content.startswith("$") and step.content.endswith("$") for step in problem.steps)


def test_stage6_bridge_edge_families_are_reachable():
    samples = {
        name: "\n".join(
            _surface(GeneratorRegistry.get(name).generate(difficulty=1.0, _rng=random.Random(seed)))
            for seed in range(160)
        )
        for name in NEW_STAGE6_GENERATORS.values()
    }

    assert "0" in samples["quadratic_features"]
    assert "1,000" in samples["function_transformations"] or "1,000,000" in samples["function_transformations"]
    assert "domain" in samples["rational_function_features"]

    assert "∅" in samples["quadratic_sign_chart_ineq"]
    assert "≠ 0" in samples["rational_sign_chart_ineq"]
    assert "k =" in samples["discriminant_parameter_cases"]
    assert "1/α" in samples["vieta_root_transform"]
    assert "^3" in samples["algebra_identity_simplify"]

    assert "0%" in samples["algebra_modeling_6_21_1"]
    assert "99%" in samples["exponential_modeling_6_21_2"]
    assert "9.99" in samples["scientific_notation_arithmetic_6_22_1"]
    assert "least significant figures" in samples["significant_figures_6_22_2"]
    assert "99,999" in samples["large_formula_evaluation_6_22_3"]
    assert "999" in samples["large_quadratic_evaluation_6_22_4"]
    assert "99,999" in samples["large_linear_equations_6_22_5"]
