import random

from olympiad_data.core.formatter import ProblemFormatter
from olympiad_data.core.types import Domain
from olympiad_data.generators.geometry import missing_topics
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import PHRASE_BANKS, WordSpinner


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

EXPECTED = {
    "9.8": (missing_topics.HeronExactAreaGenerator, "heron_exact_area_9_8", 7, 7),
    "9.9": (missing_topics.AngleBisectorTheoremGenerator, "angle_bisector_theorem_9_9", 7, 7),
    "10.8": (missing_topics.ExternalSecantTangentAngleGenerator, "external_secant_tangent_angle_10_8", 7, 7),
    "10.9": (missing_topics.LineCircleStrategyGenerator, "line_circle_strategy_10_9", 7, 7),
    "10.10": (missing_topics.RadianNativeBridgeGenerator, "radian_native_bridge_10_10", 7, 7),
    "10.11": (missing_topics.TrigRadianTriangleBridgeGenerator, "trig_radian_triangle_bridge_10_11", 7, 7),
}


def _canonical_step(content: str) -> bool:
    return (content.startswith("$") and content.endswith("$")) or content.startswith(DSL_PREFIXES)


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def _trace_surface(problem) -> str:
    return "\n".join([problem.answer, *(step.content for step in problem.steps)])


def test_missing_geometry_generators_register_when_module_is_imported():
    for stage_id, (_cls, name, _min_steps, _max_steps) in EXPECTED.items():
        assert name in GeneratorRegistry.for_stage(stage_id, instantiate=False)
        assert GeneratorRegistry.get(name).stage == stage_id


def test_missing_geometry_generators_direct_instantiation_metadata_and_trace_shape():
    for stage_id, (cls, _name, min_steps, max_steps) in EXPECTED.items():
        gen = cls()
        for seed in range(20):
            problem = gen.generate(difficulty=0.1, _rng=random.Random(seed))
            surface = _surface(problem)

            assert problem.stage == stage_id
            assert problem.domain == Domain.GEOMETRY
            assert problem.difficulty == 1.0
            assert problem.problem_type in gen.problem_types
            assert min_steps <= len(problem.steps) <= max_steps
            assert problem.question_template
            assert problem.answer
            assert problem.symbolic_answer == problem.answer
            assert "{{" not in _trace_surface(problem)
            assert "}}" not in _trace_surface(problem)
            assert "TODO" not in surface
            assert "placeholder" not in surface.lower()
            assert all(_canonical_step(step.content) for step in problem.steps)


def test_missing_geometry_questions_spin_cleanly():
    spinner = WordSpinner(PHRASE_BANKS, seed=1, strict=True)
    formatter = ProblemFormatter()

    for _stage_id, (cls, _name, _min_steps, _max_steps) in EXPECTED.items():
        gen = cls()
        for seed, problem_type in enumerate(gen.problem_types, start=30):
            problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(seed))
            assert "{{GEOMETRY_" in problem.question_template

            rendered = formatter.format(spinner.spin_problem(problem)).text
            assert "{{" not in rendered
            assert "}}" not in rendered


def test_missing_geometry_problem_types_are_reachable_and_theorem_results_are_exact():
    heron = missing_topics.HeronExactAreaGenerator()
    assert heron.generate(problem_type="integer_area", _rng=random.Random(0)).problem_type == "integer_area"
    assert heron.generate(problem_type="surd_area", _rng=random.Random(0)).problem_type == "surd_area"
    assert heron.generate(problem_type="integer_area", _rng=random.Random(0)).answer == "210"
    assert "√" in heron.generate(problem_type="surd_area", _rng=random.Random(0)).answer

    bisector = missing_topics.AngleBisectorTheoremGenerator()
    assert bisector.generate(problem_type="split_opposite_side", _rng=random.Random(1)).answer == "99, 100"
    assert bisector.generate(problem_type="reject_bad_split", _rng=random.Random(1)).answer == "reject claim"

    external = missing_topics.ExternalSecantTangentAngleGenerator()
    assert external.generate(_rng=random.Random(0)).answer == "1°"

    strategy = missing_topics.LineCircleStrategyGenerator()
    assert strategy.generate(problem_type="line_circle_intersection", _rng=random.Random(0)).answer == "(−80, 60), (80, 60)"
    assert strategy.generate(problem_type="circle_equation", _rng=random.Random(0)).answer == "x²+y²=10,000"

    radians = missing_topics.RadianNativeBridgeGenerator()
    assert radians.generate(problem_type="degree_to_radian", _rng=random.Random(0)).answer == "3π/2"
    assert radians.generate(problem_type="radian_to_degree", _rng=random.Random(0)).answer == "270°"
    assert radians.generate(problem_type="coterminal_mod_2pi", _rng=random.Random(0)).answer == "3π/2"
    assert radians.generate(problem_type="exact_sin_ratio_recovery", _rng=random.Random(0)).answer == "−1/2"
    assert radians.generate(problem_type="exact_cos_ratio_recovery", _rng=random.Random(0)).answer == "−√2/2"
    assert radians.generate(problem_type="inverse_sin_exact_angle", _rng=random.Random(0)).answer == "π/3"
    assert radians.generate(problem_type="inverse_cos_exact_angle", _rng=random.Random(0)).answer == "π/3"
    assert radians.generate(problem_type="law_of_sines_radian", _rng=random.Random(0)).answer == "6√2"
    assert radians.generate(problem_type="law_of_cosines_radian", _rng=random.Random(0)).answer == "5√3"
    assert radians.generate(problem_type="arc_length_radian", _rng=random.Random(0)).answer == "12π"
    assert radians.generate(problem_type="sector_area_radian", _rng=random.Random(0)).answer == "100π/3"
    assert radians.generate(problem_type="angular_speed_from_revolutions", _rng=random.Random(0)).answer == "6π rad/min"
    assert radians.generate(problem_type="revolution_to_radian", _rng=random.Random(0)).answer == "10π rad"
    assert radians.generate(problem_type="reject_degree_angle_in_radian_formula", _rng=random.Random(0)).answer == "reject_degree_angle"
    assert radians.generate(problem_type="mixed_degree_radian_sum", _rng=random.Random(0)).answer == "4π/3"
    assert radians.generate(problem_type="reject_mixed_degree_radian_law", _rng=random.Random(0)).answer == "reject_mixed_units"

    for problem_type in radians.problem_types:
        for seed in range(20):
            trace = _trace_surface(radians.generate(problem_type=problem_type, _rng=random.Random(seed)))
            assert ";" not in trace

    trig = missing_topics.TrigRadianTriangleBridgeGenerator()
    assert trig.generate(problem_type="sin_exact_ratio", _rng=random.Random(0)).answer == "1"
    assert trig.generate(problem_type="cos_exact_ratio", _rng=random.Random(0)).answer == "1/2"
    assert trig.generate(problem_type="inverse_sin_exact", _rng=random.Random(0)).answer == "π/2"
    assert trig.generate(problem_type="inverse_cos_exact", _rng=random.Random(0)).answer == "π/3"
    assert trig.generate(problem_type="law_sines_radian", _rng=random.Random(0)).answer == "8"
    assert trig.generate(problem_type="law_cosines_radian", _rng=random.Random(0)).answer == "98"
    assert trig.generate(problem_type="reject_deg_in_trig", _rng=random.Random(0)).answer == "reject_unit"


def test_missing_geometry_boundary_values_surface_in_curated_cases():
    joined = {
        name: "\n".join(_surface(cls().generate(difficulty=1.0, _rng=random.Random(seed))) for seed in range(80))
        for _stage_id, (cls, name, _min_steps, _max_steps) in EXPECTED.items()
    }

    assert "99" in joined["heron_exact_area_9_8"]
    assert "1,000" in joined["heron_exact_area_9_8"]
    assert "999" in joined["angle_bisector_theorem_9_9"]
    assert "1,000" in joined["angle_bisector_theorem_9_9"]
    assert "100°" in joined["external_secant_tangent_angle_10_8"]
    assert "358°" in joined["external_secant_tangent_angle_10_8"]
    assert "100" in joined["line_circle_strategy_10_9"]
    assert "1,000" in joined["line_circle_strategy_10_9"]
    assert "π/6" in joined["radian_native_bridge_10_10"]
    assert "2π" in joined["radian_native_bridge_10_10"]
    assert "√3/2" in joined["radian_native_bridge_10_10"]
    assert "law_sin" in joined["radian_native_bridge_10_10"]
    assert "reject_mixed_units" in joined["radian_native_bridge_10_10"]
    assert "rad/min" in joined["radian_native_bridge_10_10"]
    assert "√3/2" in joined["trig_radian_triangle_bridge_10_11"]
    assert "law_sines" in joined["trig_radian_triangle_bridge_10_11"]
