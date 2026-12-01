import random
import re

import olympiad_data.generators.algebra.strategy_bridge as strategy_bridge
from olympiad_data.core.types import Domain
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import PHRASE_BANKS
from olympiad_data.language.spinner import WordSpinner


GENERATOR_EXPECTATIONS = [
    (
        "strategy_substitution_7_1",
        strategy_bridge.StrategySubstitutionGenerator,
        "7.1",
        6,
        6,
    ),
    (
        "hidden_factorization_7_2",
        strategy_bridge.HiddenFactorizationGenerator,
        "7.2",
        4,
        4,
    ),
    (
        "symmetric_expression_7_3",
        strategy_bridge.SymmetricExpressionGenerator,
        "7.3",
        3,
        3,
    ),
    (
        "vieta_transform_7_4",
        strategy_bridge.VietaTransformStrategyGenerator,
        "7.4",
        4,
        6,
    ),
    (
        "bounding_inequality_7_5",
        strategy_bridge.BoundingInequalityGenerator,
        "7.5",
        4,
        5,
    ),
    (
        "parameter_cases_7_6",
        strategy_bridge.ParameterCasesStrategyGenerator,
        "7.6",
        4,
        4,
    ),
    (
        "functional_equation_7_7",
        strategy_bridge.FunctionalEquationGenerator,
        "7.7",
        4,
        5,
    ),
]


def _full_text(problem):
    return "\n".join(
        [
            problem.question_template,
            problem.answer,
            *(step.content for step in problem.steps),
        ]
    )


def test_strategy_bridge_generators_register_and_emit_real_traces():
    for seed, (name, cls, stage, min_steps, max_steps) in enumerate(
        GENERATOR_EXPECTATIONS,
        start=1,
    ):
        registered = GeneratorRegistry.get(name)
        assert registered.__class__ is cls

        problem = registered.generate(difficulty=0.2, _rng=random.Random(seed))

        assert problem.stage == stage
        assert problem.domain == Domain.ALGEBRA
        assert problem.problem_type in registered.problem_types
        assert problem.difficulty == 1.0
        assert problem.answer
        assert min_steps <= len(problem.steps) <= max_steps
        assert all(step.content.startswith("$") and step.content.endswith("$") for step in problem.steps)
        # The QUESTION is allowed to carry `{{SLOT}}` markers -- that is how
        # every other band gets its question-language diversity, and band 7
        # gained it in the D-7 repair. What must hold is that each marker is a
        # REGISTERED bank, so it actually resolves on the training path; an
        # unregistered name is left verbatim in the trained text (the D-6
        # `{{SOLVE}}` bug) because the training spinner is non-strict.
        spun_question = WordSpinner(PHRASE_BANKS, seed=7, strict=True).spin(
            problem.question_template
        )
        assert "{{" not in spun_question and "}}" not in spun_question

        # The TRACE and the ANSWER must never carry a marker: the DSL is
        # canonical and word-spinning it is the defect, not the fix.
        trace_text = "\n".join([problem.answer, *(s.content for s in problem.steps)])
        assert "{{" not in trace_text
        assert "}}" not in trace_text
        assert "TODO" not in _full_text(problem)
        assert "placeholder" not in _full_text(problem).lower()


def test_substitution_samples_repeated_root_zero_and_magnitude_edges():
    gen = strategy_bridge.StrategySubstitutionGenerator()
    samples = [gen.generate(_rng=random.Random(seed)) for seed in range(1, 700)]
    traces = "\n".join(_full_text(problem) for problem in samples)

    assert re.search(r"\(u [−+] [\d,]+\)² = 0|\(u\)² = 0", traces)
    assert re.search(r"u = x(?! [−+])", traces)
    assert any(border in traces for border in ["9", "10", "99", "100", "999", "1,000"])


def test_hidden_factorization_samples_repeated_and_zero_roots():
    gen = strategy_bridge.HiddenFactorizationGenerator()
    samples = [gen.generate(_rng=random.Random(seed)) for seed in range(1, 900)]
    traces = "\n".join(_full_text(problem) for problem in samples)

    assert "x = 0" in traces
    assert re.search(r"\(x [−+] [\d,]+\)\(x [−+] [\d,]+\) = 0", traces)
    assert any(border in traces for border in ["99", "100", "999", "1,000"])


def test_symmetric_expression_samples_zero_negative_and_large_products():
    gen = strategy_bridge.SymmetricExpressionGenerator()
    samples = [gen.generate(_rng=random.Random(seed)) for seed in range(1, 600)]
    traces = "\n".join(_full_text(problem) for problem in samples)

    assert "p = xy = 0" in traces
    assert "p = xy = −" in traces
    assert any(border in traces for border in ["10,000", "99,000", "100,000", "999,000"])
    assert "x³ + y³ = s³ − 3ps" in traces
    assert "(x − y)² = s² − 4p" in traces


def test_vieta_transform_samples_repeated_roots_zero_sum_and_fraction_outputs():
    gen = strategy_bridge.VietaTransformStrategyGenerator()
    samples = [gen.generate(_rng=random.Random(seed)) for seed in range(1, 900)]
    traces = "\n".join(_full_text(problem) for problem in samples)

    assert re.search(r"x² [−+] [\d,]+ = 0", traces), "zero-sum source equation did not appear"
    assert re.search(r"z² .*[/].* = 0", traces), "fractional transformed equation did not appear"
    assert "s = α + β" in traces
    assert "d = (α" in traces


def test_bounding_samples_zero_square_sign_boundary_and_magnitude_edges():
    gen = strategy_bridge.BoundingInequalityGenerator()
    samples = [gen.generate(_rng=random.Random(seed)) for seed in range(1, 600)]
    traces = "\n".join(_full_text(problem) for problem in samples)

    assert "$x² ≥ 0$" in traces
    assert "x = 0 →" in traces
    assert "≥ −" in traces
    assert any(border in traces for border in ["999", "1,000", "10,000"])


def test_parameter_cases_samples_all_real_and_empty_special_branches():
    gen = strategy_bridge.ParameterCasesStrategyGenerator()
    samples = [gen.generate(_rng=random.Random(seed)) for seed in range(1, 700)]
    traces = "\n".join(_full_text(problem) for problem in samples)

    assert f"x ∈ {strategy_bridge.REAL}" in traces
    assert strategy_bridge.EMPTY in traces
    assert "m ≠ 0" in traces or "m = 0" in traces
    assert any(border in traces for border in ["9", "10", "99", "100", "999", "1,000"])


def test_functional_equation_samples_zero_coefficients_and_large_n_edges():
    gen = strategy_bridge.FunctionalEquationGenerator()
    samples = [gen.generate(_rng=random.Random(seed)) for seed in range(1, 700)]
    traces = "\n".join(_full_text(problem) for problem in samples)

    assert "f(1)=0" in traces or "f(1) = 0" in traces
    assert "+0xy" in traces or "− 0n" in traces or "+ 0n" in traces
    assert "f(1,000)" in traces
    assert "0 + 1 + ⋯" in traces
