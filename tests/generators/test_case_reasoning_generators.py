import random
import re

import olympiad_data.generators.algebra.case_reasoning as case_reasoning
from olympiad_data.core.types import Domain
from olympiad_data.generators.registry import GeneratorRegistry


GENERATOR_EXPECTATIONS = [
    ("quadratic_sign_chart_ineq", case_reasoning.QuadraticSignChartInequalityGenerator, "6.18.1"),
    ("rational_sign_chart_ineq", case_reasoning.RationalSignChartInequalityGenerator, "6.18.2"),
    ("discriminant_parameter_cases", case_reasoning.DiscriminantParameterCasesGenerator, "6.19.1"),
    ("vieta_root_transform", case_reasoning.VietaRootTransformGenerator, "6.19.2"),
    ("algebra_identity_simplify", case_reasoning.AlgebraIdentitySimplificationGenerator, "6.20.1"),
]


def test_case_reasoning_generators_register_and_emit_real_traces():
    for seed, (name, cls, stage) in enumerate(GENERATOR_EXPECTATIONS, start=1):
        assert GeneratorRegistry.get(name).__class__ is cls
        problem = cls().generate(_rng=random.Random(seed))

        assert problem.stage == stage
        assert problem.domain == Domain.ALGEBRA
        assert problem.answer
        assert problem.steps
        assert all(step.content.startswith("$") and step.content.endswith("$") for step in problem.steps)
        assert "TODO" not in problem.question_template
        assert "placeholder" not in problem.question_template.lower()


def test_quadratic_sign_chart_samples_zero_repeated_adjacent_and_closed_edges():
    gen = case_reasoning.QuadraticSignChartInequalityGenerator()
    samples = [gen.generate(_rng=random.Random(seed)) for seed in range(1, 500)]
    questions = "\n".join(problem.question_template for problem in samples)
    answers = "\n".join(problem.answer for problem in samples)

    assert re.search(r"\([xytmn]\)", questions), "zero root lane did not appear"
    assert "∅" in answers, "strict repeated-root empty-set lane did not appear"
    assert "{" in answers, "inclusive repeated-root singleton lane did not appear"
    assert "[" in answers and "]" in answers, "closed endpoint lane did not appear"
    assert "(99, 100)" in answers or "(−100, −99)" in answers, "adjacent magnitude-border lane did not appear"


def test_rational_sign_chart_samples_denominator_zero_and_boundary_inclusion():
    gen = case_reasoning.RationalSignChartInequalityGenerator()
    samples = [gen.generate(_rng=random.Random(seed)) for seed in range(1, 500)]
    questions = "\n".join(problem.question_template for problem in samples)
    answers = "\n".join(problem.answer for problem in samples)

    assert re.search(r"/\([xytmn]\)", questions), "denominator exclusion at zero did not appear"
    assert "[" in answers or "]" in answers, "inclusive zero endpoint lane did not appear"
    assert "(99, 100)" in answers or "(−100, −99)" in answers, "adjacent magnitude-border lane did not appear"


def test_discriminant_cases_sample_all_case_directions_and_large_borders():
    gen = case_reasoning.DiscriminantParameterCasesGenerator()
    samples = [gen.generate(_rng=random.Random(seed)) for seed in range(1, 500)]
    answers = "\n".join(problem.answer for problem in samples)
    questions = "\n".join(problem.question_template for problem in samples)

    assert "k <" in answers
    assert "k =" in answers
    assert "k >" in answers
    assert "99" in questions or "100" in questions


def test_vieta_samples_all_transform_modes():
    gen = case_reasoning.VietaRootTransformGenerator()
    samples = [gen.generate(_rng=random.Random(seed)) for seed in range(1, 500)]
    questions = "\n".join(problem.question_template for problem in samples)

    assert "Construct the monic quadratic" in questions
    assert "α + 10" in questions or "α − 10" in questions or "α + 9" in questions or "α − 9" in questions
    assert "α^2" in questions
    assert "1/α" in questions


def test_identity_samples_core_identity_families_and_large_constants():
    gen = case_reasoning.AlgebraIdentitySimplificationGenerator()
    samples = [gen.generate(_rng=random.Random(seed)) for seed in range(1, 500)]
    questions = "\n".join(problem.question_template for problem in samples)
    answers = "\n".join(problem.answer for problem in samples)

    assert re.search(r"\)\([^)]*−", questions), "difference-of-squares lane did not appear"
    assert "^2" in questions, "binomial-square lane did not appear"
    assert "^3" in questions, "cube identity lane did not appear"
    assert "10,000" in questions or "1,000,000" in questions or "10,000" in answers
