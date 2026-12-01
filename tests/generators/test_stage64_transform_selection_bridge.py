import random
import re
from collections import Counter

from olympiad_data.core.types import Domain
from olympiad_data.generators.geometry.transform_selection_bridge import TransformSelectionBridgeGenerator
from olympiad_data.generators.registry import GeneratorRegistry


FORBIDDEN_TRACE_TOKENS = (
    "because",
    "therefore",
    " use ",
    " using ",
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
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def _question_frame(question: str) -> str:
    frame = re.sub(r"\$[^$]*\$", "$M$", question)
    frame = re.sub(r"-?\d+(?:,\d{3})*", "#", frame)
    return frame


def test_stage64_transform_selection_registers_on_import():
    assert GeneratorRegistry.for_stage("64.12", instantiate=False) == ["transform_selection_bridge_64_12"]
    assert GeneratorRegistry.get("transform_selection_bridge_64_12").stage == "64.12"


def test_stage64_transform_selection_problem_types_are_reachable_and_clean():
    gen = TransformSelectionBridgeGenerator()
    assert len(gen.problem_types) >= 6

    for seed, problem_type in enumerate(gen.problem_types, start=64120):
        problem = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
        trace = _trace(problem)
        surface = _surface(problem)

        assert problem.stage == "64.12"
        assert problem.domain == Domain.GEOMETRY
        assert problem.difficulty == 1.0
        assert problem.problem_type == problem_type
        assert 4 <= len(problem.steps) <= 5
        assert problem.question_template
        assert problem.answer
        assert problem.symbolic_answer == problem.answer
        assert "{{" not in surface
        assert "}}" not in surface
        assert "TODO" not in surface
        assert "placeholder" not in surface.lower()
        assert all(step.content.startswith("$") and step.content.endswith("$") for step in problem.steps)
        for forbidden in FORBIDDEN_TRACE_TOKENS:
            assert forbidden not in trace.lower()


def test_stage64_transform_selection_question_diversity_is_question_side():
    gen = TransformSelectionBridgeGenerator()
    frames = Counter(_question_frame(gen.generate(_rng=random.Random(65000 + seed)).question_template) for seed in range(240))
    assert len(frames) >= 12
    assert max(frames.values()) / sum(frames.values()) <= 0.20


def test_stage64_transform_selection_edges_surface():
    # The old assertions pinned the six constant trace lines this stage used to
    # emit ("PGL:CR=true"), which is precisely what made it a 5-answer lookup.
    # Each family's defining invariant is now COMPUTED, so the assertions pin
    # the computation and require both sides of every classification gate to be
    # reachable across seeds.
    gen = TransformSelectionBridgeGenerator()

    def branch(problem_type: str, seeds: int = 80) -> str:
        return "\n".join(_surface(gen.generate(problem_type=problem_type, _rng=random.Random(s))) for s in range(seeds))

    cross_ratio = branch("cross_ratio_pgl")
    assert "CR=((x1−x3)(x2−x4))/((x2−x3)(x1−x4))" in cross_ratio

    parallel = branch("parallel_affine")
    assert "gate: (p,q)=(0,0) = true" in parallel and "gate: (p,q)=(0,0) = false" in parallel
    assert "fam=affine" in parallel and "fam=projective" in parallel

    distance = branch("distance_euclidean")
    assert "AᵀA=[[a²+c²,ab+cd],[ab+cd,b²+d²]]" in distance
    assert "AᵀA=I→fam=Euclidean" in distance
    assert "→fam=similarity" in distance and "AᵀA≠k²I→fam=affine" in distance

    similarity = branch("angle_similarity")
    assert "AᵀA=" in similarity and "=k²I" in similarity
    assert len(set(re.findall(r"k²=\d+,k=(\d+)", similarity))) >= 5

    mobius = branch("general_circle_mobius")
    assert "gate: c≠0 = true" in mobius

    area = branch("area_scale_affine")
    assert "det(A)=ad−bc" in area
    assert "area'=|det(A)|area" in area
