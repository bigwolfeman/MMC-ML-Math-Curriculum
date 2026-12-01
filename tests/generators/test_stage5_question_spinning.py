import random

import olympiad_data.generators  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import PHRASE_BANKS, WordSpinner


def _spun_questions(generator_name: str, *, math_seeds=range(20), spin_count: int = 12) -> list[str]:
    # Sample several math seeds, not one: some generators vary their question
    # phrasing at generation time (rng.choice over templates), so probing a single
    # generated problem only exercises whichever template that one seed happened to
    # pick. Spinning each sampled problem then also exercises the {{...}} slot
    # diversity. Together this measures the generator's real question variety.
    gen = GeneratorRegistry.get(generator_name)
    questions = []
    for math_seed in math_seeds:
        problem = gen.generate(difficulty=1.0, _rng=random.Random(math_seed))
        for seed in range(spin_count):
            questions.append(WordSpinner(PHRASE_BANKS, seed=seed, strict=True).spin(problem.question_template))
    return questions


def _count_present(questions: list[str], variants: set[str]) -> int:
    return sum(1 for variant in variants if any(variant in question for question in questions))


def test_stage5_coordinate_question_templates_do_not_pin_old_endings():
    checks = {
        "slope_from_points": [
            "the slope through",
        ],
        "slope_intercept_form": [
            "slope-intercept form $",
        ],
        "write_line_equation": [
            "the equation through",
            "with slope $",
        ],
        "parallel_perpendicular": [
            ": parallel, perpendicular, or neither",
        ],
    }

    for generator_name, banned_fragments in checks.items():
        problem = GeneratorRegistry.get(generator_name).generate(
            difficulty=1.0,
            _rng=random.Random(17),
        )
        assert "{{" in problem.question_template
        for fragment in banned_fragments:
            assert fragment not in problem.question_template


def test_stage5_coordinate_question_spinning_varies_tails():
    slope_questions = _spun_questions("slope_from_points")
    assert all("{{" not in question for question in slope_questions)
    assert len(set(slope_questions)) >= 6
    assert _count_present(
        slope_questions,
        {" and ", " with ", " to ", "paired with", "and the point", "together with"},
    ) >= 4

    intercept_questions = _spun_questions("slope_intercept_form")
    assert all("{{" not in question for question in intercept_questions)
    assert len(set(intercept_questions)) >= 6
    assert _count_present(
        intercept_questions,
        {
            "into slope-intercept form",
            "to slope-intercept form",
            "to y = mx + b",
            "into y = mx + b form",
            "to a slope-intercept equation",
        },
    ) >= 4

    line_questions = _spun_questions("write_line_equation")
    assert all("{{" not in question for question in line_questions)
    assert len(set(line_questions)) >= 6
    assert _count_present(
        line_questions,
        {"with slope", "and slope", "whose slope is", "using slope", "if the slope is", "for slope"},
    ) >= 4

    relation_questions = _spun_questions("parallel_perpendicular")
    assert all("{{" not in question for question in relation_questions)
    assert len(set(relation_questions)) >= 6
    assert _count_present(
        relation_questions,
        {
            "as parallel, perpendicular, or neither",
            "among parallel, perpendicular, and neither",
            "using parallel/perpendicular/neither",
            "with choices parallel, perpendicular, neither",
            "as either parallel, perpendicular, or neither",
        },
    ) >= 4


def test_slope_from_points_does_not_repeat_reduced_fraction_step():
    problem = GeneratorRegistry.get("slope_from_points").generate(
        difficulty=1.0,
        _rng=random.Random(123),
    )
    step_texts = [step.content for step in problem.steps]
    assert step_texts.count("$m = 3/7$") == 1


def test_stage5_function_question_spinning_varies_domain_and_inverse_prompts():
    domain_questions = _spun_questions("func_domain")
    assert all("{{" not in question for question in domain_questions)
    assert len(set(domain_questions)) >= 5
    assert _count_present(
        domain_questions,
        {
            "domain of",
            "allowed inputs for",
            "input restrictions for",
            "valid inputs for",
            "excluded inputs for",
            "domain restrictions on",
        },
    ) >= 4

    inverse_questions = _spun_questions("func_inverse_linear")
    assert all("{{" not in question for question in inverse_questions)
    assert len(set(inverse_questions)) >= 5
    assert _count_present(
        inverse_questions,
        {
            "inverse of",
            "inverse for",
            "inverse function of",
            "f⁻¹ for",
            "inverse function for",
        },
    ) >= 4
