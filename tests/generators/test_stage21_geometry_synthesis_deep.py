import random
import re
from fractions import Fraction

from olympiad_data.core.types import Domain
from olympiad_data.generators.geometry import synthesis_deep  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import STRATEGY_DSL_PREFIXES, verify_strategy_trace
import olympiad_data.generators.geometry.synthesis_deep as synthesis_deep


STAGE21_GENERATORS = {
    "21.1": "directed_angles_21_1",
    "21.2": "prove_cyclic_21_2",
    "21.3": "prove_tangent_parallel_21_3",
    "21.4": "auxiliary_point_21_4",
    "21.5": "auxiliary_parallel_perpendicular_21_5",
    "21.6": "spiral_similarity_21_6",
    "21.7": "miquel_configurations_21_7",
    "21.8": "simson_pedal_21_8",
    "21.9": "euler_ninepoint_orthocenter_21_9",
    "21.10": "incenter_excenter_21_10",
    "21.11": "inversion_circle_line_21_11",
    "21.12": "homothety_scale_chain_21_12",
    "21.13": "barycentric_mass_synthesis_21_13",
    "21.14": "complex_plane_geometry_21_14",
    "21.15": "geometry_multi_lemma_assembly_21_15",
}

def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def _trace(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


def _canonical_step(content: str) -> bool:
    return (content.startswith("$") and content.endswith("$")) or content.startswith(STRATEGY_DSL_PREFIXES)


def _parse_number(text: str) -> float:
    normalized = text.replace("°", "").replace(",", "").replace("−", "-").strip()
    return float(Fraction(normalized))


def _assert_trace_contract(problem) -> None:
    contents = [step.content for step in problem.steps]
    surface = "\n".join(contents)
    for forbidden in ("strategy=", "strategy: key=", "recognize:", "cue=", "route=", "branch="):
        assert forbidden not in surface
    assert any(step.startswith("route:") for step in contents), contents
    if problem.stage == "21.15":
        # Honest single-leaf cyclic opposite-angle relation (mirrors 19.9): the
        # spurious lemma:/depends_on:/assemble: framing was dropped, the answer
        # carries the COMPUTED opposite angle (not the constant "assembled"), and
        # angle_C is never stated in the question/given (no answer leak).
        assert contents[0].startswith("given:"), contents
        assert "angle_C" not in contents[0], contents[0]
        assert any(step.startswith("goal:") for step in contents)
        assert any(step == "normalize: convention=directed_angle_mod_180" for step in contents)
        assert any(step.startswith("use_theorem:") for step in contents)
        assert any(step.startswith("derive_property: angle_C=180°-angle_A=") for step in contents)
        assert any(step == "check: final cyclic_opposite_angles=180" for step in contents)
        assert not any(step.startswith("lemma:") for step in contents)
        assert not any(step.startswith("assemble:") for step in contents)
        assert not any(step.startswith("depends_on:") for step in contents)
        assert contents[-1].startswith("answer: "), contents[-1]
        assert contents[-1] != "answer: assembled", contents[-1]
        # answer is a computed integer angle, not a status string
        assert problem.answer.lstrip("−-").replace(",", "").isdigit(), problem.answer
        precondition_index = next(i for i, step in enumerate(contents) if step.startswith("precondition_check:"))
        use_index = next(i for i, step in enumerate(contents) if step.startswith("use_theorem:"))
        assert precondition_index < use_index
        assert all(_canonical_step(step) for step in contents)
        report = verify_strategy_trace(problem.steps)
        assert report.valid, report.errors
        return

    assert contents[0].startswith("given:"), contents
    assert any(step.startswith("goal:") for step in contents)
    # 2026-09-04: the directed-angle convention is declared only where the
    # gated theorem reasons with angles; on a midpoint or a power-of-a-point
    # stage it governed nothing and was pure ceremony.
    gate = next(step for step in contents if step.startswith("route: theorem_gate use="))
    theorem = gate.split("use=", 1)[1].split(";", 1)[0]
    declares_convention = any(step == "normalize: convention=directed_angle_mod_180" for step in contents)
    assert declares_convention == (theorem in synthesis_deep._ANGLE_THEOREMS), (problem.stage, theorem, contents)
    assert any(step.startswith("construct:") and "witness=" in step for step in contents)
    assert any(step.startswith("check: nondegenerate(") for step in contents)
    assert any(step.startswith("precondition_check:") for step in contents)
    assert any(step.startswith("use_theorem:") for step in contents)
    assert contents[-1].startswith("check: final"), contents[-1]
    assert all(_canonical_step(step) for step in contents)
    report = verify_strategy_trace(problem.steps)
    assert report.valid, report.errors

    precondition_index = next(i for i, step in enumerate(contents) if step.startswith("precondition_check:"))
    use_index = next(i for i, step in enumerate(contents) if step.startswith("use_theorem:"))
    assert precondition_index < use_index


def test_stage21_generators_register_exact_substages():
    for stage_id, name in STAGE21_GENERATORS.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [name]


def test_stage21_generators_generate_required_synthesis_trace_contract():
    for stage_id, name in STAGE21_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(40):
            problem = gen.generate(difficulty=0.2, _rng=random.Random(seed))
            surface = _surface(problem)

            assert problem.stage == stage_id
            assert problem.domain == Domain.GEOMETRY
            assert problem.difficulty == 1.0
            assert problem.problem_type in gen.problem_types
            if stage_id == "21.15":
                assert len(problem.steps) == 10
            else:
                assert 9 <= len(problem.steps) <= 13
            assert problem.question_template
            assert problem.answer
            assert "{{" not in _trace(problem)
            assert "}}" not in _trace(problem)
            assert "\\text" not in _trace(problem)
            assert "TODO" not in surface
            assert "placeholder" not in surface.lower()
            _assert_trace_contract(problem)


def test_stage21_problem_types_are_reachable_and_keep_contract():
    for name in STAGE21_GENERATORS.values():
        gen = GeneratorRegistry.get(name)
        for seed, problem_type in enumerate(gen.problem_types, start=2100):
            problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(seed))

            assert problem.problem_type == problem_type
            _assert_trace_contract(problem)


def test_stage21_tangent_boundary_requires_ordered_distinct_secant_points():
    gen = GeneratorRegistry.get("prove_tangent_parallel_21_3")
    for seed in range(80):
        problem = gen.generate(problem_type="tangent_boundary", difficulty=1.0, _rng=random.Random(seed))
        surface = _surface(problem)
        match = re.search(r"PB=([0-9,]+), PC=([0-9,]+)", surface)

        assert match, surface
        pb = int(match.group(1).replace(",", ""))
        pc = int(match.group(2).replace(",", ""))
        assert 0 < pb < pc
        assert "B!=C" in surface
        assert "0<PB<PC" in surface
        assert "ordered_secant_check" in surface


def test_stage21_simson_boundary_does_not_emit_uncomputed_angle_fact():
    gen = GeneratorRegistry.get("simson_pedal_21_8")
    for seed in range(80):
        problem = gen.generate(problem_type="pedal_collinearity_boundary", difficulty=1.0, _rng=random.Random(seed))

        assert "directed_angle(AP,BP)" not in _surface(problem)


def test_stage21_inradius_area_samples_feasible_triangle_data():
    gen = GeneratorRegistry.get("incenter_excenter_21_10")
    for seed in range(80):
        problem = gen.generate(problem_type="inradius_area", difficulty=1.0, _rng=random.Random(seed))
        surface = _surface(problem)
        sides = re.search(r"side_lengths=\((\d+),(\d+),(\d+)\)", surface)
        radius_data = re.search(r"semiperimeter=(\d+), inradius=(\d+)", surface)

        assert sides, surface
        assert radius_data, surface
        a, b, c = (int(value) for value in sides.groups())
        s, r = (int(value) for value in radius_data.groups())
        area = int(problem.answer)
        assert a + b > c
        assert a + c > b
        assert b + c > a
        assert 2 * s == a + b + c
        assert area == r * s
        assert problem.numeric_answer == float(area)
        assert "strict_triangle_inequalities" in surface
        assert "area_by_heron" in surface


def test_stage21_miquel_derives_base_circle_preconditions():
    gen = GeneratorRegistry.get("miquel_configurations_21_7")
    for problem_type in gen.problem_types:
        problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(2107))
        contents = [step.content for step in problem.steps]
        surface = "\n".join(contents)
        witness_index = next(i for i, step in enumerate(contents) if step.startswith("derive_property:") and "circle" in step)
        precondition_index = next(i for i, step in enumerate(contents) if step.startswith("precondition_check: theorem=miquel"))

        assert witness_index < precondition_index
        assert "known={base_circles_well_defined,distinct_intersections}" in surface
        if problem_type == "complete_quadrilateral":
            assert "pairwise_intersections=P12,P13,P14,P23,P24,P34" in surface
            assert "by=pairwise_intersections_and_constructed_base_circles" in surface
        else:
            assert "base_circles=circle(AEF),circle(BFD),circle(CDE)" in surface
            assert "by=constructed_base_circles_and_M" in surface


def test_stage21_multi_lemma_is_honest_single_leaf_with_computed_answer():
    gen = GeneratorRegistry.get("geometry_multi_lemma_assembly_21_15")
    for problem_type in gen.problem_types:
        for seed in range(40):
            problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(seed))
            surface = _surface(problem)

            # The spurious single-leaf "assembly" framing is gone (honest-C3 policy):
            assert "assemble:" not in surface
            assert "lemma:" not in surface
            assert "depends_on:" not in surface
            assert "branch_exhaustive" not in surface
            # answer is the computed opposite angle 180-angle_A, never a status string:
            assert problem.answer != "assembled"
            theta = int(re.search(r"angle_A=([0-9,]+)°", surface).group(1).replace(",", ""))
            assert problem.answer == str(180 - theta)
            assert problem.numeric_answer == float(180 - theta)
            # the question may name the goal angle_C but must NOT state its value:
            assert "angle_C=" not in problem.question_template


def test_stage21_no_status_string_answers_all_substages():
    """Every 21.x answer must be a computed value (number / coordinate), not a
    constant status predicate that collapses the 10x-weighted answer channel."""
    status_prefixes = ("cyclic(", "parallel(", "tangent(", "construct ", "assembled",
                       "M in ", "M lies", "collinear(", "ordered_collinear(",
                       "anti_pedal", "simson_line(")
    for stage_id, name in STAGE21_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        answers = set()
        for problem_type in gen.problem_types:
            for seed in range(60):
                problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(seed))
                assert not problem.answer.startswith(status_prefixes), (stage_id, problem.answer)
                answers.add(problem.answer)
        # no collapsed lane: each substage produces at least two distinct answers
        assert len(answers) >= 2, (stage_id, answers)


def test_stage21_numeric_answers_match_symbolic_answers():
    for name in STAGE21_GENERATORS.values():
        gen = GeneratorRegistry.get(name)
        for seed in range(80):
            problem = gen.generate(difficulty=1.0, _rng=random.Random(seed))
            if problem.numeric_answer is None:
                continue

            assert _parse_number(problem.answer) == problem.numeric_answer
            assert f"={problem.answer}" in _trace(problem) or f"={problem.answer.rstrip('°')}" in _trace(problem)


def test_stage21_edge_markers_surface_in_owned_generators():
    combined = {}
    for name in STAGE21_GENERATORS.values():
        gen = GeneratorRegistry.get(name)
        combined[name] = "\n".join(
            _surface(gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(seed)))
            for problem_type in gen.problem_types
            for seed in range(120)
        )

    all_text = "\n".join(combined.values())

    assert "not_collinear" in all_text
    assert "tangent_secant_boundary" in combined["prove_tangent_parallel_21_3"]
    assert "equal_powers" in combined["prove_cyclic_21_2"]
    assert "signed_ratio" in combined["homothety_scale_chain_21_12"]
    assert "signed_ratio" in combined["barycentric_mass_synthesis_21_13"]
    assert "−" in combined["barycentric_mass_synthesis_21_13"]
    assert "1°" in combined["directed_angles_21_1"] or "2°" in combined["directed_angles_21_1"]
    assert "179°" in combined["directed_angles_21_1"] or "178°" in combined["directed_angles_21_1"]
    assert "O notin line(l)" in combined["inversion_circle_line_21_11"]
