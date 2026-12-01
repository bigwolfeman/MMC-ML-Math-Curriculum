from __future__ import annotations

import random
import re

from olympiad_data.core.types import Domain
from olympiad_data.generators.geometry import complex_plane_bridge
from olympiad_data.generators.registry import GeneratorRegistry


GENERATOR_NAME = "complex_plane_notation_bridge_11_18"
FORBIDDEN_TRACE_WORDS = (
    "because",
    "therefore",
    "so",
    "use",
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


class IndexRng:
    def __init__(self, *indices: int):
        self.indices = list(indices)

    def choice(self, values):
        if not self.indices:
            return values[0]
        return values[self.indices.pop(0) % len(values)]


def _trace(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *_trace(problem).splitlines()])


def _normalized_question(question: str) -> str:
    text = re.sub(r"-?\d+(?:/\d+)?", "#", question)
    text = re.sub(r"omega_#", "omega_#", text)
    return text


def test_stage11_complex_plane_bridge_registers_by_direct_import():
    assert complex_plane_bridge.ComplexPlaneNotationBridgeGenerator().stage == "11.18"
    assert GeneratorRegistry.for_stage("11.18", instantiate=False) == [GENERATOR_NAME]
    generator = GeneratorRegistry.get(GENERATOR_NAME)
    assert generator.stage == "11.18"
    assert generator.domain is Domain.GEOMETRY


def test_stage11_complex_plane_problem_types_are_reachable_and_bounded():
    generator = GeneratorRegistry.get(GENERATOR_NAME)
    assert len(generator.problem_types) >= 10

    for index, problem_type in enumerate(generator.problem_types):
        problem = generator.generate(problem_type=problem_type, difficulty=0.0, _rng=random.Random(111800 + index))
        surface = _surface(problem)

        assert problem.stage == "11.18"
        assert problem.domain is Domain.GEOMETRY
        assert problem.problem_type == problem_type
        assert problem.difficulty == 1.0
        assert problem.symbolic_answer == problem.answer
        # 2026-09-04: `use:` carries a rule key, not the registry name.
        assert 6 <= len(problem.steps) <= 9
        assert "notation_bridge" not in "\n".join(step.content for step in problem.steps)
        assert [step.content.split(":", 1)[0] for step in problem.steps[:3]] == [
            "given", "goal", "use"
        ]
        assert all(step.content.startswith("$") and step.content.endswith("$")
                   for step in problem.steps[3:])
        assert "{{" not in surface
        assert "}}" not in surface
        assert "TODO" not in surface
        assert "placeholder" not in surface.lower()


def test_stage11_complex_plane_trace_bodies_have_no_forbidden_nlp():
    generator = GeneratorRegistry.get(GENERATOR_NAME)
    pattern = re.compile(r"\b(" + "|".join(re.escape(word) for word in FORBIDDEN_TRACE_WORDS) + r")\b", re.I)

    for problem_type in generator.problem_types:
        for seed in range(30):
            problem = generator.generate(problem_type=problem_type, _rng=random.Random(seed))
            trace = "\n".join(step.content for step in problem.steps[3:])
            assert not pattern.search(trace), (problem_type, seed, trace)


def test_stage11_complex_plane_question_variety_is_in_question_surface_not_trace_prose():
    generator = GeneratorRegistry.get(GENERATOR_NAME)
    frames = [
        _normalized_question(generator.generate(_rng=random.Random(seed)).question_template)
        for seed in range(200)
    ]
    unique_frames = set(frames)
    most_common_count = max(frames.count(frame) for frame in unique_frames)

    assert len(unique_frames) >= 12
    assert most_common_count / len(frames) <= 0.35


def test_stage11_complex_plane_edge_cases_surface_in_seed_sweep():
    generator = GeneratorRegistry.get(GENERATOR_NAME)
    surface = "\n".join(
        _surface(generator.generate(problem_type=problem_type, _rng=random.Random(seed)))
        for problem_type in generator.problem_types
        for seed in range(60)
    )

    assert "0+0i" in surface
    assert "-1+0i" in surface or "-6+0i" in surface
    assert "0+1i" in surface
    assert "conj(conj(z))=z" in surface
    assert "arg(z)=undefined" in surface
    assert "arg(z)=pi" in surface
    assert "t=2pi*7/6=7pi/3" in surface
    assert "t mod 2pi=pi/3" in surface
    assert "|z|=0" in surface
    assert "(z+w)/2" in surface


def test_stage11_complex_plane_selected_outputs_are_exact():
    generator = GeneratorRegistry.get(GENERATOR_NAME)

    cases = {
        "rect_components": (IndexRng(0, 0), "-3"),
        "conjugate_bridge": (IndexRng(1, 0), "2+3i"),
        "modulus_bridge": (IndexRng(1, 0), "0"),
        "argument_gate": (IndexRng(0, 0), "undefined"),
        "multiply_by_i": (IndexRng(0, 0), "-3+2i"),
        "multiply_by_minus_i": (IndexRng(0, 0), "3-2i"),
        "polar_conversion": (IndexRng(4, 0), "1+sqrt(3)i"),
        "roots_unity_mod": (IndexRng(2, 0), "cos(pi/3)+i sin(pi/3)"),
        "plane_distance": (IndexRng(0, 0), "5"),
        "plane_midpoint": (IndexRng(2, 0), "0+3/2i"),
    }

    for problem_type, (rng, expected) in cases.items():
        problem = generator.generate(problem_type=problem_type, _rng=rng)
        assert problem.answer == expected, (problem_type, _surface(problem))
