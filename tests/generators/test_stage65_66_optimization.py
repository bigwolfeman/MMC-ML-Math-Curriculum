import random
import re
from collections import Counter

from olympiad_data.core.types import Domain
from olympiad_data.generators.optimization import foundations_convex as FOUNDATIONS_CONVEX
from olympiad_data.generators.registry import GeneratorRegistry


ObjectiveDomainGates65_1 = FOUNDATIONS_CONVEX.ObjectiveDomainGates65_1
FiniteCandidateOptimization65_2 = FOUNDATIONS_CONVEX.FiniteCandidateOptimization65_2
QuadraticVertexOptimization65_3 = FOUNDATIONS_CONVEX.QuadraticVertexOptimization65_3
BoundaryInteriorOptimization65_4 = FOUNDATIONS_CONVEX.BoundaryInteriorOptimization65_4
MonotonicityOptimization65_5 = FOUNDATIONS_CONVEX.MonotonicityOptimization65_5
OptimizationAssembly65_6 = FOUNDATIONS_CONVEX.OptimizationAssembly65_6
ConvexSetMembership66_1 = FOUNDATIONS_CONVEX.ConvexSetMembership66_1
ConvexFunctionGates66_2 = FOUNDATIONS_CONVEX.ConvexFunctionGates66_2
FirstOrderOptimality66_3 = FOUNDATIONS_CONVEX.FirstOrderOptimality66_3
SubgradientLite66_4 = FOUNDATIONS_CONVEX.SubgradientLite66_4
ProjectionConvexSets66_5 = FOUNDATIONS_CONVEX.ProjectionConvexSets66_5
ConvexOptimizationAssembly66_6 = FOUNDATIONS_CONVEX.ConvexOptimizationAssembly66_6


GENERATOR_CASES = (
    ("65.1", "objective_domain_gates_65_1", ObjectiveDomainGates65_1),
    ("65.2", "finite_candidate_optimization_65_2", FiniteCandidateOptimization65_2),
    ("65.3", "quadratic_vertex_optimization_65_3", QuadraticVertexOptimization65_3),
    ("65.4", "boundary_interior_optimization_65_4", BoundaryInteriorOptimization65_4),
    ("65.5", "monotonicity_optimization_65_5", MonotonicityOptimization65_5),
    ("65.6", "optimization_assembly_65_6", OptimizationAssembly65_6),
    ("66.1", "convex_set_membership_66_1", ConvexSetMembership66_1),
    ("66.2", "convex_function_gates_66_2", ConvexFunctionGates66_2),
    ("66.3", "first_order_optimality_66_3", FirstOrderOptimality66_3),
    ("66.4", "subgradient_lite_66_4", SubgradientLite66_4),
    ("66.5", "projection_convex_sets_66_5", ProjectionConvexSets66_5),
    ("66.6", "convex_optimization_assembly_66_6", ConvexOptimizationAssembly66_6),
)

# Genuinely invariant answers: literal, unaffected by any of the 2026-07-25
# parametrization work (65.1/65.2/65.5/65.6/66.1/66.3/66.4/66.5/66.6), because
# the case is mathematically forced to this outcome regardless of the drawn
# constants (an infeasible/empty-domain gate, or a categorical membership
# fact whose type name IS the outcome). 65.3/65.4(cubic case)/66.2 are owned
# by other agents and untouched, so their exact pins stay as-is.
EXPECTED_ANSWERS = {
    "reciprocal_empty_gate": "no feasible x",
    "assembly_empty_convex_domain": "no feasible x",
    "assembly_infeasible_gate": "no feasible x",
}

# Property/shape patterns for problem_types that were fully hardcoded lookup
# tables before 2026-07-25 (see scratchpad/lookup_table_brief.md) and are now
# parametrized per-call. A literal string pin cannot survive parametrization
# by construction; instead these regexes pin the mathematical SHAPE of the
# answer (e.g. "<number> at x=<point>") so a generator bug that emits a
# malformed or empty answer still fails the test.
EXPECTED_ANSWER_PATTERNS = {
    "reciprocal_min_gate": r"^-?\d+(/\d+)? at x=-?\d+$",
    "finite_tie_argmax": r"^\d+ at x=-\d+,\d+$",
    "finite_rational_min": r"^-?\d+(/\d+)? at x=-?\d+/2$",
    "constant_all_min": r"^-?\d+ at every x in \[-?\d+,-?\d+\]$",
    "assembly_domain_filter_min": r"^-?\d+(/\d+)? at x=-?\d+$",
    "fraction_stationary_global_min": r"^-?\d+(/\d+)? at x=-?\d+(/\d+)?$",
    "max_affine_subgradient": r"^-?\d+(/\d+)? at x=-?\d+(/\d+)?$",
    "line_projection": r"^\(-?\d+(/\d+)?,-?\d+(/\d+)?\)$",
    # 2026-07-25 rebuild of 65.3/66.1/66.2. Each of these three used to hold a
    # literal pin here or in EXPECTED_ANSWERS; parametrising the draw makes a
    # literal impossible by construction, so the pin becomes the answer SHAPE.
    # Each shape is strictly more informative than the old literal was: it
    # requires the derived NUMBER to be present, which is precisely what the
    # rebuild added (the old answers were "1/2 at x=1/2", "not in D" and "not
    # convex" -- constants a generator bug could not have disturbed).
    "quadratic_vertex_min": r"^-?\d+(/\d+)? at x=-?\d+$",
    "cubic_boundary_interior_min": r"^-?\d+ at x=-?\d+(,-?\d+)*$",
    "quadratic_fraction_vertex": r"^-?\d+(/\d+)? at x=-?\d+/\d+$",
    "quadratic_vertex_interval_endpoint": r"^-?\d+ at x=-?\d+$",
    "quadratic_gate_linear": r"^-?\d+ at x=-?\d+$",
    "box_membership_out": r"^margin=-\d+, not in D$",
    "box_membership_in": r"^margin=\d+, in D$",
    "halfspace_membership_out": r"^margin=-\d+, not in D$",
    "segment_convex_combo": r"^t=\d+/\d+, in segment$",
    "segment_outside": r"^t=-?\d+(/\d+)?, not in segment$",
    "segment_off_line": r"^no t, not in segment$",
    "concave_quadratic_not_convex": r"^f''=-\d+, not convex$",
    "quadratic_convex_second_derivative": r"^f''=\d+, convex$",
    "diagonal_hessian_indefinite": r"^lambda_min=-\d+, not convex$",
    "cubic_convex_region": r"^convex on (\[-?\d+(/\d+)?,inf\)|\(-inf,-?\d+(/\d+)?\])$",
}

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
)


MINUS = "\u2212"


def _ascii(text: str) -> str:
    """Fold the emitted U+2212 back to ASCII before parsing.

    Since 2026-07-25 every 65/66 surface renders minus as U+2212 (see
    foundations_convex._glyph). These checks are about mathematical shape, not
    about the glyph, so they normalise first -- the same fold the production
    grader applies in core.text_norm.fold_dashes. The glyph itself is asserted
    directly in tests/generators/test_trace_quality_65_66.py.
    """
    return text.replace(MINUS, "-")


def _trace(problem) -> str:
    return _ascii("\n".join(step.content for step in problem.steps))


def _surface(problem) -> str:
    return _ascii("\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)]))


def _question_frame(question: str) -> str:
    frame = re.sub(r"\$[^$]*\$", "$M$", _ascii(question))
    frame = re.sub(r"-?\d+(?:/\d+)?", "#", frame)
    return frame


def test_stage65_66_optimization_registers_on_import():
    for stage, registry_name, cls in GENERATOR_CASES:
        assert registry_name in GeneratorRegistry.for_stage(stage, instantiate=False)
        assert GeneratorRegistry.get(registry_name).__class__ is cls


def test_stage65_66_optimization_problem_types_are_reachable_and_clean():
    for stage, _registry_name, cls in GENERATOR_CASES:
        gen = cls()
        assert len(gen.problem_types) >= 4

        for seed, problem_type in enumerate(gen.problem_types, start=65000):
            problem = gen.generate(problem_type=problem_type, difficulty=0.25, _rng=random.Random(seed))
            trace = _trace(problem)
            surface = _surface(problem)

            assert problem.stage == stage
            assert problem.domain == Domain.ALGEBRA
            assert problem.difficulty == 1.0
            assert problem.problem_type == problem_type
            assert problem.question_template
            assert problem.answer
            assert problem.symbolic_answer == problem.answer
            assert "{{" not in surface
            assert "}}" not in surface
            assert "TODO" not in surface
            assert "FIXME" not in surface
            assert "placeholder" not in surface.lower()
            assert all(step.content.startswith("$") and step.content.endswith("$") for step in problem.steps)
            for forbidden in FORBIDDEN_TRACE_TOKENS:
                assert forbidden not in trace.lower(), (stage, problem_type, forbidden, trace)


def test_stage65_66_optimization_selected_exact_answers():
    by_type = {problem_type: cls() for _stage, _name, cls in GENERATOR_CASES for problem_type in cls().problem_types}

    for problem_type, expected_answer in EXPECTED_ANSWERS.items():
        problem = by_type[problem_type].generate(problem_type=problem_type, _rng=random.Random(1234))
        assert _ascii(problem.answer) == expected_answer
        assert problem.symbolic_answer == problem.answer

    for problem_type, pattern in EXPECTED_ANSWER_PATTERNS.items():
        problem = by_type[problem_type].generate(problem_type=problem_type, _rng=random.Random(1234))
        assert re.match(pattern, _ascii(problem.answer)), (problem_type, problem.answer, pattern)
        assert problem.symbolic_answer == problem.answer


def test_stage65_66_optimization_trace_atoms_cover_requested_surfaces():
    surfaces = []
    for _stage, _registry_name, cls in GENERATOR_CASES:
        gen = cls()
        for index, problem_type in enumerate(gen.problem_types):
            surfaces.append(_surface(gen.generate(problem_type=problem_type, _rng=random.Random(66000 + index))))
    joined = "\n".join(surfaces)

    # Atoms with no embedded numbers even after parametrization.
    for atom in (
        "inc:D",
        "z in [x,y]",
        "H=diag(",
    ):
        assert atom in joined

    # Atoms whose surrounding numbers are now drawn per-call (65.1/65.2/65.6/
    # 66.3/66.4/66.5/66.6): pin the invariant part of the format instead of
    # the literal instance, per the no-theater rule (parametrizing broke the
    # literal string; weakening the check to nothing is not acceptable, so
    # the shape/marker is asserted instead -- see scratchpad/lookup_table_brief.md).
    for pattern in (
        r"gate:x!=-?\d+",  # 65.1 reciprocal_min_gate pole gate
        r"argmax=\{-\d+,\d+\}",  # 65.2 finite_tie_argmax
        r"obj=f\(x\)=x\^2[+-]\d+/x",  # 65.6 assembly_finite_gate_min
        r"f'\(x\)=0 -> x=-?\d+(/\d+)?",  # 66.3 fraction_stationary_global_min (and siblings)
        r"partial f\([^)]*\)=\[-1,1\]",  # 66.4 max_affine_subgradient (slopes are fixed +-1)
        r"Pi_D\(z\)=\(-?\d+,-?\d+\)",  # 66.5 box_projection
        r"Pi_D\(-?\d+\)=-?\d+",  # 66.6 assembly_convex_boundary
        # 65.3: the vertex formula must SUBSTITUTE the drawn b and a. The old
        # pin was the literal "x_v=-b/(2a)=2/4=1/2", where the 2/4 was a
        # hand-written constant unrelated to any drawn coefficient.
        r"x_v=-b/\(2a\)=-\(?-?\d+\)?/\(2·\(?-?\d+\)?\)",
        # ...and the second line must PERFORM that division (operator, not a
        # fraction bar) and land on the reduced value.
        r"x_v=-?\d+÷\(?-?\d+\)?=-?\d+(/\d+)?",
        r"margin=min\(-?\d+,-?\d+,-?\d+,-?\d+\)=-?\d+",  # 66.1 box margin
        r"t=\(z_\d-y_\d\)/\(x_\d-y_\d\)",  # 66.1 segment parameter recovery
        r"f''\(x\)=-?\d+x[+-]\d+",  # 66.2 cubic_convex_region: f'' is affine, not constant
        r"f'\(x\)=3x\^2-\d+",  # 65.4 cubic_boundary_interior_min, parametrized 2026-07-25
    ):
        assert re.search(pattern, joined), pattern


def test_stage65_66_optimization_question_diversity():
    frames = Counter()
    for _stage, _registry_name, cls in GENERATOR_CASES:
        gen = cls()
        for seed in range(36):
            problem = gen.generate(_rng=random.Random(70000 + seed))
            frames[_question_frame(problem.question_template)] += 1

    assert len(frames) >= 48
    assert max(frames.values()) / sum(frames.values()) <= 0.10
