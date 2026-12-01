from __future__ import annotations

import random
import re
from collections import Counter

import olympiad_data.generators.geometry.coordinate_notation_bridge as bridge
from olympiad_data.core.types import Domain
from olympiad_data.generators.registry import GeneratorRegistry


from olympiad_data.generators.geometry.coordinate_notation_bridge import _HEADERS

GENERATOR_NAME = "coordinate_set_notation_bridge_11_17"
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


def _trace(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


def _surface(problem) -> str:
    return "\n".join((problem.question_template, problem.answer, *(step.content for step in problem.steps)))


def _normalized_question(question: str) -> str:
    question = re.sub(r"\$[^$]*\$", "$MATH$", question)
    question = re.sub(r"-?\d+", "N", question)
    return re.sub(r"\s+", " ", question).strip()


def test_coordinate_notation_bridge_registers_by_direct_import():
    assert bridge.CoordinateSetNotationBridgeGenerator().stage == "11.17"
    assert GeneratorRegistry.for_stage("11.17", instantiate=False) == [GENERATOR_NAME]

    gen = GeneratorRegistry.get(GENERATOR_NAME)
    assert isinstance(gen, bridge.CoordinateSetNotationBridgeGenerator)
    assert gen.stage == "11.17"
    assert gen.domain is Domain.GEOMETRY


def test_coordinate_notation_bridge_problem_types_are_reachable():
    gen = GeneratorRegistry.get(GENERATOR_NAME)
    expected = {
        "point_plus_vector",
        "vector_from_points",
        "zero_vector_gate",
        "real_membership",
        "rn_membership_gate",
        "interval_endpoint",
        "interval_empty",
        "set_builder_roster",
        "set_builder_empty",
        "distance",
        "midpoint",
        "locus_line",
        "locus_circle",
        "polar_to_cartesian",
        "cartesian_to_polar",
    }
    assert set(gen.problem_types) == expected

    for seed, problem_type in enumerate(gen.problem_types, start=111700):
        problem = gen.generate(problem_type=problem_type, difficulty=0.0, _rng=random.Random(seed))
        assert problem.problem_type == problem_type
        assert problem.stage == "11.17"
        assert problem.domain is Domain.GEOMETRY
        assert problem.difficulty == 1.0
        assert problem.symbolic_answer == problem.answer
        assert "{{" not in _surface(problem)
        assert "}}" not in _surface(problem)


def test_coordinate_notation_bridge_traces_are_bounded_and_symbolic():
    gen = GeneratorRegistry.get(GENERATOR_NAME)
    for problem_type in gen.problem_types:
        for seed in range(20):
            problem = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
            assert 6 <= len(problem.steps) <= 10, (problem_type, seed, len(problem.steps), _trace(problem))
            # 2026-09-04: `goal:` names the quantity and `use:` the rule key
            # the geometry trace contract validates; both used to be the
            # generator's registry name / problem type.
            assert [step.content.split(":", 1)[0] for step in problem.steps[:3]] == [
                "given", "goal", "use"
            ]
            assert problem.steps[2].content == f"use: {_HEADERS[problem_type][1]}"
            assert all(step.content.startswith("$") and step.content.endswith("$")
                       for step in problem.steps[3:])


def test_coordinate_notation_bridge_trace_bodies_avoid_forbidden_nlp():
    gen = GeneratorRegistry.get(GENERATOR_NAME)
    token_re = re.compile(
        r"(?<![A-Za-z])(" + "|".join(re.escape(word) for word in FORBIDDEN_TRACE_WORDS) + r")(?![A-Za-z])",
        re.IGNORECASE,
    )

    for problem_type in gen.problem_types:
        for seed in range(40):
            problem = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
            trace = "\n".join(step.content for step in problem.steps[3:])
            assert not token_re.search(trace), (problem_type, seed, trace)


def test_coordinate_notation_bridge_question_variety_is_substantial():
    gen = GeneratorRegistry.get(GENERATOR_NAME)
    samples = [gen.generate(_rng=random.Random(seed)) for seed in range(200)]
    normalized = [_normalized_question(problem.question_template) for problem in samples]
    counts = Counter(normalized)

    assert len(counts) >= 24
    assert counts.most_common(1)[0][1] / len(samples) <= 0.20


def test_coordinate_notation_bridge_surfaces_required_edges_and_topics():
    gen = GeneratorRegistry.get(GENERATOR_NAME)
    combined = "\n".join(
        _surface(gen.generate(problem_type=problem_type, _rng=random.Random(seed)))
        for problem_type in gen.problem_types
        for seed in range(80)
    )

    for token in (
        "P=",
        "v=(0,0)",
        "R_dim=1",
        "R^2_dim=2",
        "R^3_dim=3",
        "gate:dim(x)=2=false",
        "I=∅",
        "S=∅",
        "x∈Z",
        "d^2=",
        "M=",
        "L_eq:",
        "(x-h)^2+(y-k)^2=r^2",
        "cos(π/3)=1/2",
        "sin(π/2)=1",
        "(x,y)=(0,0)",
    ):
        assert token in combined
