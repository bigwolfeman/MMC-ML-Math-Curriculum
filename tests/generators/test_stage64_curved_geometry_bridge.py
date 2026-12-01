import random
import re
from collections import Counter
from fractions import Fraction

from olympiad_data.core.types import Domain
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS
from olympiad_data.generators.geometry import curved_geometry_bridge  # noqa: F401
from olympiad_data.generators.geometry.curved_geometry_bridge import _fmt_pi
from olympiad_data.generators.registry import GeneratorRegistry


# Step counts are bounded by the DECLARED curriculum contract for each stage
# rather than by whatever the generator happened to emit when the test was
# written. Widening these generators to real problem families lengthened some
# derivations (64.7's degree conversion now shows one line per angle); pinning
# the observed count would have made "derive more of the answer" fail the
# suite, which is exactly backwards.
GENERATORS = {
    "spherical_radian_geometry_64_7": "64.7",
    "hyperbolic_disk_half_plane_64_8": "64.8",
    "lorentz_klein_model_64_9": "64.9",
    "hyperbolic_model_conversion_64_10": "64.10",
    "sphere_cone_calculus_geometry_64_11": "64.11",
    "curved_geometry_assembly_64_13": "64.13",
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


def test_stage64_curved_generators_register_on_import():
    for name, stage in GENERATORS.items():
        assert GeneratorRegistry.for_stage(stage, instantiate=False) == [name]
        assert GeneratorRegistry.get(name).stage == stage


def test_stage64_curved_problem_types_are_reachable_and_clean():
    for name, stage in GENERATORS.items():
        config = SUBSTAGE_CONFIGS[stage]
        min_steps, max_steps = config.min_steps, config.max_steps
        gen = GeneratorRegistry.get(name)
        assert len(gen.problem_types) >= 4

        for seed, problem_type in enumerate(gen.problem_types, start=64700):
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


def test_stage64_curved_question_diversity_is_question_side():
    for name in GENERATORS:
        gen = GeneratorRegistry.get(name)
        frames = Counter(_question_frame(gen.generate(_rng=random.Random(64800 + seed)).question_template) for seed in range(240))
        assert len(frames) >= 8, name
        assert max(frames.values()) / sum(frames.values()) <= 0.35, name


def _branch_surfaces(name: str, problem_type: str, seeds: int = 60) -> str:
    gen = GeneratorRegistry.get(name)
    return "\n".join(
        _surface(gen.generate(problem_type=problem_type, _rng=random.Random(seed))) for seed in range(seeds)
    )


def test_stage64_curved_edges_surface():
    # These used to pin the single instance each branch emitted ("90°=π/2",
    # "X=(5/4,3/4,0)"). Those literals were the DEFECT: the branch could only
    # ever produce them. Each assertion below now pins the mathematical edge
    # the branch exists to teach and requires it to be REACHABLE across seeds,
    # which a re-frozen lookup table would fail just as loudly.
    degree_conversions = _branch_surfaces("spherical_radian_geometry_64_7", "excess_from_degrees")
    assert re.search(r"\$A=\d+π/180=", degree_conversions)
    antipodal = _branch_surfaces("spherical_radian_geometry_64_7", "antipodal_not_unique")
    assert "n_geo=∞" in antipodal and "unique=false" in antipodal
    assert "n_geo=1" in antipodal and "unique=true" in antipodal

    boundary = _branch_surfaces("hyperbolic_disk_half_plane_64_8", "disk_boundary_reject")
    assert "P∈D=true" in boundary and "P∈D=false" in boundary
    radial = _branch_surfaces("hyperbolic_disk_half_plane_64_8", "disk_radial_distance")
    assert len(set(re.findall(r"\$d=(ln\(\d+\))\$", radial))) >= 5
    half_plane = _branch_surfaces("hyperbolic_disk_half_plane_64_8", "upper_half_plane_boundary")
    assert "gate: y>0 = false" in half_plane and "gate: y>0 = true" in half_plane
    geodesic = _branch_surfaces("hyperbolic_disk_half_plane_64_8", "orthogonal_circle_geodesic")
    assert "geo=true" in geodesic and "geo=false" in geodesic

    membership = _branch_surfaces("lorentz_klein_model_64_9", "hyperboloid_membership")
    assert "B(X,X)=X0²−X1²−X2²" in membership
    assert "X∈H=true" in membership and "X∈H=false" in membership
    light_cone = _branch_surfaces("lorentz_klein_model_64_9", "light_cone")
    assert "null=true" in light_cone and "null=false" in light_cone
    klein = _branch_surfaces("lorentz_klein_model_64_9", "klein_boundary")
    assert "Q∈K=false" in klein and "Q∈K=true" in klein

    reject = _branch_surfaces("hyperbolic_model_conversion_64_10", "boundary_conversion_reject")
    assert "gate: q≠0 = false" in reject and "X=undefined" in reject
    to_hyperboloid = _branch_surfaces("hyperbolic_model_conversion_64_10", "poincare_to_hyperboloid")
    assert "X0=(1+r²)/q=" in to_hyperboloid
    to_klein = _branch_surfaces("hyperbolic_model_conversion_64_10", "poincare_to_klein")
    assert "k=2p/(1+r²)" in to_klein

    area_volume = _branch_surfaces("sphere_cone_calculus_geometry_64_11", "sphere_area_volume")
    assert "$R=0$" in area_volume  # the degenerate sphere is still reachable
    lateral = _branch_surfaces("sphere_cone_calculus_geometry_64_11", "cone_lateral_area")
    assert "ell²=" in lateral
    assert "$r=0,h=" in lateral  # degenerate needle cone
    parameter = _branch_surfaces("sphere_cone_calculus_geometry_64_11", "sphere_parameter_point")
    assert "θ=0" in parameter
    assert len(set(re.findall(r"sin\(θ\)=(−?\d+)", parameter))) >= 3
    # 64.13's poincare_to_distance and cone_section_volume were fixed single
    # instances (always "ln(2)" / "64π/3"); now parametrised by k / height,
    # so pin the PROPERTY (recomputed from the drawn value) instead of one
    # literal draw -- see Ai-notes lookup-table-widening fix.
    curved_13 = GeneratorRegistry.get("curved_geometry_assembly_64_13")
    for seed in range(30):
        distance_problem = curved_13.generate(problem_type="poincare_to_distance", _rng=random.Random(seed))
        assert re.fullmatch(r"ln\([2-8]\)", distance_problem.answer), distance_problem.answer

        volume_problem = curved_13.generate(problem_type="cone_section_volume", _rng=random.Random(seed))
        volume_trace = "\n".join(step.content for step in volume_problem.steps)
        height = int(re.search(r"\$z=(-?\d+)\$", volume_trace).group(1))
        assert volume_problem.answer == _fmt_pi(Fraction(height**3, 3))
