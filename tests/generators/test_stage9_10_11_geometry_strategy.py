import random
import re

from olympiad_data.core.formatter import ProblemFormatter
from olympiad_data.core.types import Domain
from olympiad_data.generators.geometry import (  # noqa: F401
    circle_strategy,
    foundations_strategy,
    missing_topics,
    question_variants,
    synthesis_strategy,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import PHRASE_BANKS, WordSpinner


GENERATOR_BOUNDS = {
    "9.1": ("angle_chase_triangle_9_1", 7, 8),
    "9.2": ("parallel_angle_chase_9_2", 6, 8),
    "9.3": ("isosceles_angle_chase_9_3", 8, 8),
    "9.4": ("right_triangle_altitude_9_4", 8, 8),
    "9.5": ("similar_triangle_ratio_9_5", 8, 8),
    "9.6": ("area_ratio_common_height_9_6", 8, 8),
    "9.7": ("special_right_triangle_9_7", 7, 8),
    "9.8": ("heron_exact_area_9_8", 7, 7),
    "9.9": ("angle_bisector_theorem_9_9", 7, 7),
    "10.1": ("inscribed_angle_10_1", 7, 8),
    "10.2": ("cyclic_quadrilateral_10_2", 8, 8),
    "10.3": ("tangent_chord_angle_10_3", 7, 8),
    "10.4": ("chord_intersection_power_10_4", 8, 8),
    "10.5": ("secant_tangent_power_10_5", 8, 8),
    "10.6": ("tangent_lengths_equal_10_6", 8, 8),
    "10.7": ("radical_axis_power_10_7", 8, 8),
    "10.8": ("external_secant_tangent_angle_10_8", 7, 7),
    "10.9": ("line_circle_strategy_10_9", 7, 7),
    "10.10": ("radian_native_bridge_10_10", 7, 7),
    "10.11": ("trig_radian_triangle_bridge_10_11", 7, 7),
    "10.12": ("trig_function_density_10_12", 5, 8),
    "10.13": ("trig_geometry_applications_10_13", 6, 8),
    "11.1": ("ceva_ratio_11_1", 7, 7),
    "11.2": ("menelaus_ratio_11_2", 7, 7),
    "11.3": ("centroid_median_ratio_11_3", 7, 7),
    "11.4": ("coordinate_line_intersection_11_4", 8, 8),
    "11.5": ("affine_section_ratio_11_5", 7, 7),
    "11.6": ("reflection_rotation_11_6", 5, 5),
    "11.7": ("shoelace_area_11_7", 7, 7),
    "11.8": ("ptolemy_cyclic_11_8", 7, 8),
    "11.9": ("stewart_median_11_9", 7, 7),
    "11.10": ("mass_points_11_10", 7, 7),
    "11.11": ("homothety_scale_11_11", 7, 7),
    "11.12": ("inversion_power_11_12", 7, 7),
    "11.13": ("angle_bisector_ratio_11_13", 7, 7),
    "11.14": ("theorem_recognition_11_14", 6, 6),
    "11.15": ("auxiliary_construction_discovery_11_15", 6, 6),
    "11.16": ("complex_radian_rotation_bridge_11_16", 6, 7),
    "11.17": ("coordinate_set_notation_bridge_11_17", 6, 10),
    "11.18": ("complex_plane_notation_bridge_11_18", 6, 9),
    "11.19": ("vector_matrix_geometry_bridge_11_19", 7, 10),
}

DSL_PREFIXES = (
    "given:",
    "goal:",
    "use:",
    "fact:",
    "equation:",
    "substitute:",
    "solve:",
    "check:",
)
COMPACT_DSL_PREFIXES = ("fact:", "check:", "solve:")
TRACE_FORBIDDEN_SUBSTRINGS = (
    "recognition_signal",
    "matched_key=",
    "theorem=",
    "angle subtending",
    "line is tangent at one point",
    "construct(perpendicular bisector)",
    "construct(angle bisector",
    "construct(circumcircle ABC)",
    "construct(altitude AH)",
    "construct(line_l through",
    "construct(M on BC",
    "copying a corresponding angle",
)
WORDY_MATH_STEP_RE = re.compile(r"\$[^$]*\b[a-zA-Z]{2,}\s+[a-zA-Z]{2,}\b[^$]*\$")
DECIMAL_RADIAN_RE = re.compile(r"(?:\d+\.\d+\s*π|π\s*/\s*\d+\.\d+|3\.14)")
RADIAN_CONVERSION_RE = re.compile(r"\d+°=(?:\d+)?π(?:/\d+)?|0°=0")
RADIAN_ANGLE_GENERATORS = (
    "angle_chase_triangle_9_1",
    "parallel_angle_chase_9_2",
    "isosceles_angle_chase_9_3",
    "inscribed_angle_10_1",
    "cyclic_quadrilateral_10_2",
    "tangent_chord_angle_10_3",
    "external_secant_tangent_angle_10_8",
)


def _surface(problem):
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def _trace_surface(problem):
    return "\n".join([problem.answer, *(step.content for step in problem.steps)])


def _canonical_step(content: str) -> bool:
    return (
        content.startswith("$") and content.endswith("$")
    ) or content.startswith(DSL_PREFIXES)


def test_geometry_strategy_generators_register_exact_substages():
    for stage_id, (name, _min_steps, _max_steps) in GENERATOR_BOUNDS.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [name]


def test_geometry_strategy_generators_generate_clean_bounded_traces():
    for stage_id, (name, min_steps, max_steps) in GENERATOR_BOUNDS.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(30):
            problem = gen.generate(difficulty=0.1, _rng=random.Random(seed))
            surface = _surface(problem)

            assert problem.stage == stage_id
            assert problem.domain == Domain.GEOMETRY
            assert problem.difficulty == 1.0
            assert problem.problem_type in gen.problem_types
            assert min_steps <= len(problem.steps) <= max_steps
            assert problem.question_template
            assert problem.answer
            assert "{{" not in _trace_surface(problem)
            assert "}}" not in _trace_surface(problem)
            assert "\\text" not in "\n".join(step.content for step in problem.steps)
            assert "TODO" not in surface
            assert "placeholder" not in surface.lower()
            assert all(_canonical_step(step.content) for step in problem.steps)


def test_geometry_strategy_problem_types_are_reachable():
    for _stage_id, (name, min_steps, max_steps) in GENERATOR_BOUNDS.items():
        gen = GeneratorRegistry.get(name)
        for seed, problem_type in enumerate(gen.problem_types, start=100):
            problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(seed))
            assert problem.problem_type == problem_type
            assert min_steps <= len(problem.steps) <= max_steps
            assert "{{" not in _trace_surface(problem)
            assert "}}" not in _trace_surface(problem)


def test_geometry_strategy_traces_do_not_leak_prose_or_lookup_keys():
    for _stage_id, (name, _min_steps, _max_steps) in GENERATOR_BOUNDS.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(120):
            problem = gen.generate(difficulty=1.0, _rng=random.Random(seed))
            trace = _trace_surface(problem)

            for forbidden in TRACE_FORBIDDEN_SUBSTRINGS:
                assert forbidden not in trace
            assert not WORDY_MATH_STEP_RE.search(trace)
            for content in (step.content for step in problem.steps):
                if content.startswith(COMPACT_DSL_PREFIXES):
                    assert " " not in content.split(":", 1)[1].strip()

        for seed, problem_type in enumerate(gen.problem_types, start=500):
            problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(seed))
            trace = _trace_surface(problem)

            for forbidden in TRACE_FORBIDDEN_SUBSTRINGS:
                assert forbidden not in trace
            assert not WORDY_MATH_STEP_RE.search(trace)
            for content in (step.content for step in problem.steps):
                if content.startswith(COMPACT_DSL_PREFIXES):
                    assert " " not in content.split(":", 1)[1].strip()


def test_geometry_strategy_render_smoke_all_substages():
    spinner = WordSpinner(PHRASE_BANKS, seed=0, strict=True)
    formatter = ProblemFormatter()
    for seed, (stage_id, (name, _min_steps, _max_steps)) in enumerate(GENERATOR_BOUNDS.items()):
        problem = GeneratorRegistry.get(name).generate(difficulty=1.0, _rng=random.Random(seed))
        rendered = formatter.format(spinner.spin_problem(problem)).text
        assert problem.stage == stage_id
        assert "<|S|>" in rendered
        assert "<|A|>" in rendered
        assert "{{" not in rendered
        assert "}}" not in rendered


def test_geometry_angle_substages_emit_exact_symbolic_radians_across_seeds():
    for name in RADIAN_ANGLE_GENERATORS:
        gen = GeneratorRegistry.get(name)
        radian_surfaces = []
        for seed in range(800):
            problem = gen.generate(difficulty=1.0, _rng=random.Random(seed))
            surface = _surface(problem)
            assert not DECIMAL_RADIAN_RE.search(surface)

            if "π" not in surface:
                continue

            radian_surfaces.append(surface)
            assert problem.difficulty == 1.0
            assert RADIAN_CONVERSION_RE.search(_trace_surface(problem))

        assert radian_surfaces, name


def test_stage11_reflection_rotation_covers_missing_symbolic_primitives():
    gen = GeneratorRegistry.get("reflection_rotation_11_6")

    rotate_270 = gen.generate(problem_type="rotate_270", difficulty=1.0, _rng=random.Random(0))
    assert rotate_270.answer == "(9, −1)"
    assert "rot=3π/2" in rotate_270.question_template
    assert "$(1,9)→(9,−1)$" in _trace_surface(rotate_270)

    rotate_360 = gen.generate(problem_type="rotate_360", difficulty=1.0, _rng=random.Random(0))
    assert rotate_360.answer == "(1, 9)"
    assert "rot=2π" in rotate_360.question_template
    assert "$(1,9)→(1,9)$" in _trace_surface(rotate_360)

    complex_unit = gen.generate(problem_type="complex_unit_rotation", difficulty=1.0, _rng=random.Random(0))
    complex_trace = _trace_surface(complex_unit)
    assert complex_unit.answer == "−1"
    assert "unit $rot=−1$ from angle $π$" in complex_unit.question_template
    assert "$w=z·rot=−1$" in complex_trace

    root_trace = gen.generate(problem_type="root_of_unity_trace", difficulty=1.0, _rng=random.Random(0))
    assert root_trace.answer == "−1"
    assert "root=−1" in root_trace.question_template
    assert "$n=2;k=5;root=−1$" in _trace_surface(root_trace)
    assert "$root^5=−1$" in _trace_surface(root_trace)

    directed = gen.generate(problem_type="directed_angle_mod_2pi", difficulty=1.0, _rng=random.Random(0))
    assert directed.answer == "π/2"
    assert "mod_2π" in _surface(directed)
    assert "5π/2_mod_2π=π/2" in _trace_surface(directed)
    assert not DECIMAL_RADIAN_RE.search(_surface(directed))

    directed_surfaces = [
        _surface(gen.generate(problem_type="directed_angle_mod_2pi", difficulty=1.0, _rng=random.Random(seed)))
        for seed in range(40)
    ]
    assert any("−π/" in surface for surface in directed_surfaces)
    assert all(not DECIMAL_RADIAN_RE.search(surface) for surface in directed_surfaces)


def test_geometry_strategy_edge_weighting_surfaces_boundaries():
    joined = {}
    for name, *_ in (bounds for bounds in GENERATOR_BOUNDS.values()):
        gen = GeneratorRegistry.get(name)
        joined[name] = "\n".join(
            _surface(gen.generate(difficulty=1.0, _rng=random.Random(seed)))
            for seed in range(220)
        )

    assert "1°" in joined["angle_chase_triangle_9_1"] or "2°" in joined["angle_chase_triangle_9_1"]
    assert "90°" in joined["parallel_angle_chase_9_2"]
    assert "1,000" in joined["right_triangle_altitude_9_4"]
    assert "99/100" in joined["similar_triangle_ratio_9_5"] or "100/99" in joined["similar_triangle_ratio_9_5"]
    assert "1,000" in joined["heron_exact_area_9_8"]
    assert "999" in joined["angle_bisector_theorem_9_9"]
    assert "179°" in joined["inscribed_angle_10_1"] or "178°" in joined["inscribed_angle_10_1"]
    assert "1,000" in joined["secant_tangent_power_10_5"]
    assert "358°" in joined["external_secant_tangent_angle_10_8"] or "356°" in joined["external_secant_tangent_angle_10_8"]
    assert "1,000" in joined["line_circle_strategy_10_9"]
    assert "π/6" in joined["radian_native_bridge_10_10"] or "2π" in joined["radian_native_bridge_10_10"]
    assert "√3/2" in joined["trig_radian_triangle_bridge_10_11"]
    assert "99/100" in joined["ceva_ratio_11_1"] or "100/99" in joined["ceva_ratio_11_1"]
    assert "0" in joined["reflection_rotation_11_6"]
    assert "1,000" in joined["shoelace_area_11_7"]
    assert "1,000" in joined["ptolemy_cyclic_11_8"]
    assert "1,000" in joined["stewart_median_11_9"]
    assert "99" in joined["mass_points_11_10"] or "100" in joined["mass_points_11_10"]
    assert "99/100" in joined["homothety_scale_11_11"] or "100/99" in joined["homothety_scale_11_11"]
    assert "1,000" in joined["inversion_power_11_12"]
    assert "99" in joined["angle_bisector_ratio_11_13"] or "100" in joined["angle_bisector_ratio_11_13"]
    assert "parallel" in joined["auxiliary_construction_discovery_11_15"]
    assert "2π" in joined["complex_radian_rotation_bridge_11_16"]


_QNUM_RE = re.compile(r"-?\d[\d,]*(?:/\d+)?")
_QVAR_RE = re.compile(r"\b[A-Za-z]\b")


def _question_frame(text: str) -> str:
    """Normalize a spun question to a structural frame (numbers/vars erased)."""
    text = _QNUM_RE.sub("#", text)
    text = _QVAR_RE.sub("v", text)
    return re.sub(r"\s+", " ", text).strip()


# Prose slots that must be neutralized to isolate *structural* (spin_question)
# variety from mere synonym spin. Pinning each to its first variant means the only
# remaining question variation is the hand-authored template alternation.
_PINNED_PROSE_SLOTS = (
    "GEOMETRY_FIND_QUERY",
    "GEOMETRY_DETERMINE_QUERY",
    "GEOMETRY_RECOVER_QUERY",
    "GIVEN_IF",
    "IN_TRIANGLE_ABC",
)


def _verb_pinned_spinner() -> WordSpinner:
    spinner = WordSpinner(PHRASE_BANKS, seed=17, strict=True)
    for slot in _PINNED_PROSE_SLOTS:
        spinner.add_bank(slot, [PHRASE_BANKS[slot][0]])
    return spinner


def test_stage11_questions_spin_cleanly_with_no_unregistered_slots():
    """Strict spin over every stage-11 question resolves all slots — an
    unregistered/misspelled slot or a brace-count error raises/leaks here."""
    strict_spinner = WordSpinner(PHRASE_BANKS, seed=17, strict=True)
    for stage_id, (name, _lo, _hi) in GENERATOR_BOUNDS.items():
        if not stage_id.startswith("11."):
            continue
        gen = GeneratorRegistry.get(name)
        for seed in range(40):
            problem = gen.generate(_rng=random.Random(seed))
            spun = strict_spinner.spin(problem.question_template)
            assert "{{" not in spun and "}}" not in spun, f"{name}: brace leak in {spun!r}"


def test_stage11_each_branch_offers_within_branch_phrasing_variety():
    """With all prose slots pinned (verb synonyms + connectors neutralized), each
    problem_type must still expose >=2 distinct question frames. This is the exact
    guard against the 11.5-class defect: one hardcoded template per branch whose
    only variation was the verb synonym. It fails on the pre-fix code."""
    pinned = _verb_pinned_spinner()
    stage11 = {
        stage_id: name
        for stage_id, (name, _lo, _hi) in GENERATOR_BOUNDS.items()
        if stage_id.startswith("11.")
    }
    assert stage11, "expected stage-11 generators in GENERATOR_BOUNDS"

    for stage_id, name in stage11.items():
        gen = GeneratorRegistry.get(name)
        for problem_type in gen.problem_types:
            frames = set()
            for seed in range(80):
                problem = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
                frames.add(_question_frame(pinned.spin(problem.question_template)))
            assert len(frames) >= 2, (
                f"{name} (stage {stage_id}) problem_type {problem_type!r} exposed only "
                f"{len(frames)} structural frame(s) with synonyms pinned; each branch must "
                "offer real setup/phrasing variety, not a single template."
            )
