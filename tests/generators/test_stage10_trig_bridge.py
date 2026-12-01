import importlib
import random
import re
from collections import Counter

from olympiad_data.core.types import Domain
from olympiad_data.generators.registry import GeneratorRegistry


trig_bridge = importlib.import_module("olympiad_data.generators.geometry.trig_bridge")

GENERATORS = {
    "trig_function_density_10_12": ("10.12", 5, 8),
    "trig_geometry_applications_10_13": ("10.13", 6, 8),
}

FORBIDDEN_TRACE_TOKENS = (
    "because",
    "therefore",
    "so",
    "using",
    "remove",
    "removing",
    "substitute",
    "through",
    "strategy",
    "route",
    "selected",
    "lane",
    "recognition",
)


def _trace(problem):
    return "\n".join(step.content for step in problem.steps)


def _surface(problem):
    return "\n".join((problem.question_template, _trace(problem), problem.answer))


def _norm_question(question: str) -> str:
    text = re.sub(r"\$[^$]+\$", "$M$", question)
    text = re.sub(r"\d+", "N", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def test_stage10_trig_bridge_registers_by_direct_import():
    assert trig_bridge.TrigFunctionDensityGenerator
    assert trig_bridge.TrigGeometryApplicationsGenerator

    for name, (stage, _min_steps, _max_steps) in GENERATORS.items():
        assert name in GeneratorRegistry.for_stage(stage, instantiate=False)

        gen = GeneratorRegistry.get(name)
        problem = gen.generate(_rng=random.Random(0))

        assert gen.stage == stage
        assert problem.stage == stage
        assert problem.domain == Domain.GEOMETRY
        assert problem.difficulty == 1.0


def test_stage10_trig_bridge_problem_types_are_reachable():
    for name, (stage, min_steps, max_steps) in GENERATORS.items():
        gen = GeneratorRegistry.get(name)

        for seed, problem_type in enumerate(gen.problem_types, start=100):
            problem = gen.generate(problem_type=problem_type, difficulty=0.0, _rng=random.Random(seed))

            assert problem.problem_type == problem_type
            assert problem.stage == stage
            assert problem.difficulty == 1.0
            assert min_steps <= len(problem.steps) <= max_steps
            assert problem.question_template
            assert problem.answer
            assert "{{" not in _trace(problem)
            assert "}}" not in _trace(problem)


def test_stage10_trig_bridge_default_generation_has_bounded_steps():
    for name, (_stage, min_steps, max_steps) in GENERATORS.items():
        gen = GeneratorRegistry.get(name)

        for seed in range(80):
            problem = gen.generate(difficulty=1.0, _rng=random.Random(seed))
            assert min_steps <= len(problem.steps) <= max_steps


def test_stage10_trig_bridge_trace_bodies_have_no_forbidden_nlp():
    forbidden_re = re.compile(
        r"(?<![A-Za-z])(" + "|".join(re.escape(token) for token in FORBIDDEN_TRACE_TOKENS) + r")(?![A-Za-z])",
        re.IGNORECASE,
    )

    for name in GENERATORS:
        gen = GeneratorRegistry.get(name)
        cases = [
            gen.generate(problem_type=problem_type, _rng=random.Random(seed))
            for seed, problem_type in enumerate(gen.problem_types, start=500)
        ]
        cases.extend(gen.generate(_rng=random.Random(seed)) for seed in range(120))

        for problem in cases:
            for step in problem.steps:
                assert not forbidden_re.search(step.content), step.content
                assert (
                    (step.content.startswith("$") and step.content.endswith("$"))
                    or step.content.startswith(("given:", "goal:", "use:"))
                )
                assert "\\text" not in step.content


def test_stage10_trig_bridge_question_variety_is_substantial():
    for name in GENERATORS:
        gen = GeneratorRegistry.get(name)
        frames = [
            _norm_question(gen.generate(_rng=random.Random(seed)).question_template)
            for seed in range(240)
        ]
        counts = Counter(frames)

        assert len(counts) >= 8
        assert max(counts.values()) / len(frames) <= 0.35


def test_stage10_12_trig_density_edge_cases_are_explicit():
    gen = GeneratorRegistry.get("trig_function_density_10_12")

    zero = gen.generate(problem_type="sin_zero_axis", _rng=random.Random(0))
    assert "t=0" in _trace(zero) or "t=2π" in _trace(zero)
    assert zero.answer == "0"

    tan_undefined = gen.generate(problem_type="tan_undefined_pi_half", _rng=random.Random(0))
    assert "π/2" in _surface(tan_undefined) or "3π/2" in _surface(tan_undefined)
    assert "gate: cos(t)≠0 = false" in _trace(tan_undefined)
    assert tan_undefined.answer == "undefined"

    coterminal = gen.generate(problem_type="coterminal_full_turn", _rng=random.Random(0))
    assert "2π" in _surface(coterminal)
    assert "0≤u<2π=true" in _trace(coterminal)

    conversion = gen.generate(problem_type="degree_radian_value", _rng=random.Random(0))
    assert "°" in _surface(conversion)
    assert "π" in _trace(conversion) or "0°=0" in _trace(conversion)


def test_stage10_13_trig_geometry_edge_cases_are_explicit():
    gen = GeneratorRegistry.get("trig_geometry_applications_10_13")

    vertical = gen.generate(problem_type="slope_angle_vertical", _rng=random.Random(0))
    assert "π/2" in _surface(vertical)
    assert "gate: cos(t)≠0 = false" in _trace(vertical)
    assert vertical.answer == "undefined"

    zero_arc = gen.generate(problem_type="arc_length_zero", _rng=random.Random(0))
    assert "t=0" in _surface(zero_arc)
    assert zero_arc.answer == "0"

    full_turn = gen.generate(problem_type="arc_length_full_turn", _rng=random.Random(0))
    assert "2π" in _surface(full_turn)
    assert full_turn.answer.endswith("π")

    degree_area = gen.generate(problem_type="triangle_area_degree_convert", _rng=random.Random(0))
    assert "°" in _surface(degree_area)
    assert "π" in _trace(degree_area)

    reject = gen.generate(problem_type="reject_degenerate_triangle", _rng=random.Random(0))
    assert "gate: A>0 = false" in _trace(reject)
    assert "valid=false" in _trace(reject)
    assert reject.answer == "reject"
