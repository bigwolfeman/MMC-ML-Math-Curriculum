import re
import random

from olympiad_data.generators.geometry.question_variants import (
    TheoremRecognitionGenerator,
    all_theorem_question_templates,
    all_theorem_question_variants,
    templates_for_theorem,
    theorem_keys,
    variants_for_theorem,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import PHRASE_BANKS, WordSpinner


TRACE_DSL_PREFIXES = (
    "given:",
    "goal:",
    "use:",
    "fact:",
    "equation:",
    "substitute:",
    "solve:",
    "check:",
)

ALLOWED_SLOTS = {
    "GEOMETRY_FIND_QUERY",
    "GEOMETRY_DETERMINE_QUERY",
    "GEOMETRY_RECOVER_QUERY",
}
SLOT_PATTERN = re.compile(r"\{\{(\w+)\}\}")


def test_theorem_question_variants_cover_expected_geometry_recognition_topics():
    expected = {
        "cyclic_quadrilateral_opposite_angles",
        "radical_axis_equal_powers",
        "intersecting_chords_power",
        "ceva_concurrency",
        "menelaus_collinearity",
        "similarity",
        "angle_bisector_ratio",
    }

    keys = set(theorem_keys())

    assert expected <= keys
    assert all(len(variants_for_theorem(key)) >= 2 for key in expected)
    assert all(templates_for_theorem(key) for key in expected)


def test_theorem_question_templates_have_only_allowed_geometry_slots_and_no_trace_leakage():
    templates = all_theorem_question_templates()

    assert templates
    for template in templates:
        slots = set(SLOT_PATTERN.findall(template))

        assert slots <= ALLOWED_SLOTS
        assert "{{" not in SLOT_PATTERN.sub("", template)
        assert "}}" not in SLOT_PATTERN.sub("", template)
        assert "\\text" not in template
        assert "TODO" not in template
        assert "placeholder" not in template.lower()
        assert not any(template.lstrip().startswith(prefix) for prefix in TRACE_DSL_PREFIXES)
        assert not any(f" {prefix}" in template for prefix in TRACE_DSL_PREFIXES)


def test_theorem_question_templates_spin_cleanly_with_phrase_banks():
    spinner = WordSpinner(PHRASE_BANKS, seed=123, strict=True)

    for template in all_theorem_question_templates():
        spun = spinner.spin(template)

        assert "{{" not in spun
        assert "}}" not in spun
        assert spun != template
        assert not any(spun.lstrip().startswith(prefix) for prefix in TRACE_DSL_PREFIXES)
        assert not any(f" {prefix}" in spun for prefix in TRACE_DSL_PREFIXES)


def test_variant_records_are_immutable_and_templates_match_helpers():
    records = all_theorem_question_variants()

    assert records
    assert tuple(record.template for record in records) == all_theorem_question_templates()
    assert all(record.theorem_key for record in records)
    assert all(record.theorem_name for record in records)


def test_theorem_recognition_generator_is_active_and_uses_canonical_dsl():
    assert GeneratorRegistry.for_stage("11.14", instantiate=False) == ["theorem_recognition_11_14"]

    gen = TheoremRecognitionGenerator()
    for seed, problem_type in enumerate(gen.problem_types, start=10):
        problem = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
        trace = "\n".join(step.content for step in problem.steps)

        assert problem.stage == "11.14"
        assert problem.problem_type == problem_type
        assert problem.difficulty == 1.0
        assert len(problem.steps) == 6
        assert tuple(step.content.split(":", 1)[0] + ":" for step in problem.steps) == (
            "given:",
            "goal:",
            "use:",
            "fact:",
            "solve:",
            "check:",
        )
        assert problem.answer in {variant.theorem_name for variant in variants_for_theorem(problem_type)}
        assert "{{" not in trace
        assert "}}" not in trace
