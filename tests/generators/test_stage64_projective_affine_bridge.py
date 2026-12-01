import random
import re
from collections import Counter

from olympiad_data.core.types import Domain
from olympiad_data.curriculum.stages import get_stage_config
from olympiad_data.generators.geometry import projective_affine_bridge  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry


# Step budgets are NOT restated here. They used to be, and they drifted from
# `curriculum/stages.py` the moment either side moved: this file asserted
# 64.4 <= 6 lines while the curriculum declared 7. One source of truth.
GENERATORS = {
    "homogeneous_incidence_64_1": "64.1",
    "projective_lines_duality_64_2": "64.2",
    "cross_ratio_harmonic_64_3": "64.3",
    "affine_invariants_64_4": "64.4",
    "inversive_geometry_system_64_5": "64.5",
    "mobius_transform_seeds_64_6": "64.6",
}

FORBIDDEN_TRACE_TOKENS = (
    "because",
    "therefore",
    " use ",
    " using ",
    "remove",
    "removing",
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
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def _question_frame(question: str) -> str:
    frame = re.sub(r"\$[^$]*\$", "$M$", question)
    frame = re.sub(r"-?\d+(?:,\d{3})*", "#", frame)
    return frame


def test_stage64_projective_affine_generators_register_on_import():
    for name, stage in GENERATORS.items():
        assert GeneratorRegistry.for_stage(stage, instantiate=False) == [name]
        assert GeneratorRegistry.get(name).stage == stage


def test_stage64_projective_affine_problem_types_are_reachable_and_clean():
    for name, stage in GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        config = get_stage_config(stage)
        min_steps, max_steps = config.min_steps, config.max_steps
        assert len(gen.problem_types) >= 4

        for seed, problem_type in enumerate(gen.problem_types, start=64010):
            problem = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
            trace = _trace(problem)
            surface = _surface(problem)

            assert problem.stage == stage
            assert problem.domain == Domain.GEOMETRY
            assert problem.difficulty == 1.0
            assert problem.problem_type == problem_type
            assert min_steps <= len(problem.steps) <= max_steps
            assert problem.question_template
            assert problem.answer
            assert problem.symbolic_answer == problem.answer
            assert "{{" not in surface
            assert "}}" not in surface
            assert "TODO" not in surface
            assert "placeholder" not in surface.lower()
            assert all(step.content.startswith("$") and step.content.endswith("$") for step in problem.steps)
            for forbidden in FORBIDDEN_TRACE_TOKENS:
                assert forbidden not in trace.lower(), (name, problem_type, forbidden, trace)


def test_stage64_projective_affine_question_diversity_is_question_side():
    for name in GENERATORS:
        gen = GeneratorRegistry.get(name)
        frames = Counter(_question_frame(gen.generate(_rng=random.Random(64100 + seed)).question_template) for seed in range(240))
        assert len(frames) >= 8, name
        assert max(frames.values()) / sum(frames.values()) <= 0.35, name


def _sampled_surface(name: str, samples: int = 240) -> str:
    """Every lane, many seeds.

    The old version rendered ONE seed per problem_type and asserted fixed
    strings on it. That was only ever green because each degenerate branch was
    a hardcoded constant; now that the branches decide their verdict from a
    drawn configuration, "the singular case is reachable" is a statement about
    the DISTRIBUTION, and a one-seed probe cannot make it. Asserting the
    property over a sample is the stronger claim, not the weaker one.
    """
    gen = GeneratorRegistry.get(name)
    return "\n".join(
        _surface(gen.generate(_rng=random.Random(64200 + seed))) for seed in range(samples)
    )


def test_stage64_projective_affine_edges_surface():
    surfaces = {name: _sampled_surface(name) for name in GENERATORS}

    assert "[0:0:0]" in surfaces["homogeneous_incidence_64_1"]
    # infinity_point now computes the verdict from z (true iff z==0); assert the
    # stable step structure rather than a fixed outcome.
    assert "P∞=" in surfaces["homogeneous_incidence_64_1"]
    assert "ch:z=0 = " in surfaces["homogeneous_incidence_64_1"]
    # A pencil of parallels meets on z=0; the direction point varies with the
    # normal, so pin the defining property (a zero third coordinate) instead of
    # one representative.
    assert ":0]" in surfaces["projective_lines_duality_64_2"]
    assert "undefined" in surfaces["projective_lines_duality_64_2"]
    assert "CR=undefined" in surfaces["cross_ratio_harmonic_64_3"]
    assert "harmonic=true" in surfaces["cross_ratio_harmonic_64_3"]
    assert "harmonic=false" in surfaces["cross_ratio_harmonic_64_3"]
    # Both determinant verdicts must be reachable: the singular case used to be
    # a hardcoded matrix, so "false" was guaranteed and "true" impossible.
    assert "invertible=true" in surfaces["affine_invariants_64_4"]
    assert "invertible=false" in surfaces["affine_invariants_64_4"]
    # Likewise the angle gate: a similarity preserves the right angle, a
    # generic affine map does not, and both families are drawn.
    assert "gate: T(u)·T(v)=0 = true" in surfaces["affine_invariants_64_4"]
    assert "gate: T(u)·T(v)=0 = false" in surfaces["affine_invariants_64_4"]
    assert "P'=undefined" in surfaces["inversive_geometry_system_64_5"]
    assert "l\\{O}" in surfaces["inversive_geometry_system_64_5"]
    assert "inv(c)=line" in surfaces["inversive_geometry_system_64_5"]
    assert "gate: den≠0 = false" in surfaces["mobius_transform_seeds_64_6"]
    assert "w=∞" in surfaces["mobius_transform_seeds_64_6"]
