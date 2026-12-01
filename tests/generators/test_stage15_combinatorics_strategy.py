"""Stage 15.1-9 combinatorics strategy tests (2026-07-20 trace-grammar rewrite).

The old ``signals:``/``legal_transform:``/``model_as:`` liturgy contract is gone;
these lanes now build through ``trace_dsl`` with grounded questions, computed
answers, and an oracle that independently recomputes each result. Constant-answer
lanes were removed (15.2 expected_fixed_points, 15.4 catalan, 15.7 ramsey) and the
15.7 duplicate_residue lane became a computed threshold.
"""

import math
import random
import re

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.core.types import Domain
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace


STAGE15_GENERATORS = {
    "15.1": "complement_counting_15_1",
    "15.2": "double_counting_15_2",
    "15.3": "bijection_strategy_15_3",
    "15.4": "recurrence_state_15_4",
    "15.5": "invariant_strategy_15_5",
    "15.6": "extremal_principle_15_6",
    "15.7": "pigeonhole_15_7",
    "15.8": "graph_interpretation_15_8",
    "15.9": "inclusion_exclusion_audit_15_9",
}

EXPECTED_PROBLEM_TYPES = {
    "complement_counting_15_1": {"not_divisible_count", "at_least_one_fixed_point", "named_people_not_adjacent"},
    "double_counting_15_2": {"regular_graph_edges", "tree_degree_sum", "committee_incidence"},
    "bijection_strategy_15_3": {"subsets_containing_marked_element", "lattice_paths", "partition_conjugation"},
    "recurrence_state_15_4": {"monomer_domino_tilings", "compositions_1_2_3", "generating_function_two_coin_partitions"},
    "invariant_strategy_15_5": {"parity_reachability", "domino_coloring_obstruction", "checker_jump_color"},
    "extremal_principle_15_6": {"minimize_max_box_load", "turan_triangle_free_edges", "max_edges_bounded_degree"},
    "pigeonhole_15_7": {"some_box_at_least", "duplicate_residue", "force_box_at_least_k"},
    "graph_interpretation_15_8": {"complete_graph_edges", "tree_edges", "tree_colorings", "perfect_matchings"},
    "inclusion_exclusion_audit_15_9": {"three_divisibility_sets", "derangements_inclusion_exclusion", "rook_forbidden_diagonal"},
}

DECISION_TYPES = {"parity_reachability", "domino_coloring_obstruction", "checker_jump_color"}

# Old liturgy markers that the rewrite deletes outright.
FORBIDDEN_MARKERS = ("signals:", "legal_transform:", "model_as:", "recognize:", "strategy=", "route=", "cue=", "branch=")


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def _trace_surface(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


def test_stage15_generators_register_exact_substages():
    for stage_id, name in STAGE15_GENERATORS.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [name]


def test_stage15_problem_types_match_expected_sets():
    for stage_id, name in STAGE15_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        assert set(gen.problem_types) == EXPECTED_PROBLEM_TYPES[name], stage_id


def test_stage15_generators_emit_valid_trace_dsl_grammar():
    for stage_id, name in STAGE15_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(80):
            problem = gen.generate(difficulty=0.2, _rng=random.Random(seed))
            surface = _surface(problem)
            trace = _trace_surface(problem)
            report = verify_strategy_trace(problem.steps)

            assert problem.stage == stage_id
            assert problem.domain == Domain.COMBINATORICS
            assert problem.difficulty == 1.0
            assert problem.problem_type in gen.problem_types
            assert 5 <= len(problem.steps) <= 10
            assert report.valid, report.errors
            # canonical trace_dsl grammar: a route:/use: tactic step, no old liturgy.
            assert any(step.content.startswith(("use:", "route:")) for step in problem.steps)
            for marker in FORBIDDEN_MARKERS:
                assert marker not in trace, (name, marker, trace)
            assert problem.steps[0].content.startswith("given:")
            assert problem.steps[-1].content.startswith("answer:")
            for junk in ("{{", "}}", "TODO"):
                assert junk not in surface
            assert "placeholder" not in surface.lower()


def test_stage15_problem_types_are_reachable():
    for name in STAGE15_GENERATORS.values():
        gen = GeneratorRegistry.get(name)
        for seed, problem_type in enumerate(gen.problem_types, start=500):
            problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(seed))
            assert problem.problem_type == problem_type
            assert verify_strategy_trace(problem.steps).valid


def test_stage15_operation_sequence_is_stable_per_problem_type():
    # Trace targets must be stable per problem_type (no brittle target entropy):
    # the same problem_type produces one op-sequence across seeds.
    for name in STAGE15_GENERATORS.values():
        gen = GeneratorRegistry.get(name)
        for problem_type in gen.problem_types:
            sequences = {
                tuple(step.operation for step in gen.generate(problem_type=problem_type, _rng=random.Random(seed)).steps)
                for seed in range(40)
            }
            assert len(sequences) == 1, (name, problem_type, sequences)


def test_stage15_question_templates_vary():
    for name in STAGE15_GENERATORS.values():
        gen = GeneratorRegistry.get(name)
        heads = {gen.generate(_rng=random.Random(seed)).question_template for seed in range(60)}
        assert len(heads) >= 2, name


def test_stage15_answers_are_not_collapsed():
    # every lane must carry a genuinely computed answer (min 2 distinct over seeds).
    for name in STAGE15_GENERATORS.values():
        gen = GeneratorRegistry.get(name)
        for problem_type in gen.problem_types:
            answers = {gen.generate(problem_type=problem_type, _rng=random.Random(seed)).answer for seed in range(120)}
            assert len(answers) >= 2, (name, problem_type, answers)


def test_stage15_every_lane_certifies_to_c2_and_refutes_tamper():
    from dataclasses import replace

    flips = {
        "reachable": "not reachable", "not reachable": "reachable",
        "possible": "not possible", "not possible": "possible",
        "same color": "opposite color", "opposite color": "same color",
    }
    for name in STAGE15_GENERATORS.values():
        gen = GeneratorRegistry.get(name)
        for problem_type in gen.problem_types:
            for seed in range(12):
                problem = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
                report = build_certification_report(problem, required_level="C2")
                assert report.accepted, (name, problem_type, seed, report.checks)
                assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF, (name, problem_type, seed)

                if problem_type in DECISION_TYPES:
                    bad = flips[problem.answer]
                else:
                    bad = f"{int(problem.answer.replace(',', '')) + 1:,}"
                tampered = build_certification_report(
                    replace(problem, answer=bad, symbolic_answer=bad), required_level="C2"
                )
                assert not tampered.accepted, (name, problem_type, seed, "tamper leaked")


def _value(given: str, pattern: str) -> int:
    match = re.search(pattern, given)
    assert match is not None, given
    return int(match.group(1).replace(",", ""))


def test_stage15_graph_lanes_never_emit_invalid_degrees():
    for name, (problem_type, vpat, dpat) in {
        "double_counting_15_2": ("regular_graph_edges", r"(\d[\d,]*) vertices", r"degree (\d[\d,]*)"),
        "extremal_principle_15_6": ("max_edges_bounded_degree", r"(\d[\d,]*) vertices", r"degree ≤ (\d[\d,]*)"),
    }.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(300):
            problem = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
            given = problem.steps[0].content
            vertices = _value(given, vpat)
            degree = _value(given, dpat)
            assert 0 <= degree <= max(0, vertices - 1), _surface(problem)
            if problem_type == "regular_graph_edges":
                assert (vertices * degree) % 2 == 0, _surface(problem)


def test_stage15_edge_and_verdict_coverage():
    by_type = {}
    for name in STAGE15_GENERATORS.values():
        gen = GeneratorRegistry.get(name)
        for problem_type in gen.problem_types:
            by_type[problem_type] = "\n".join(
                _surface(gen.generate(problem_type=problem_type, _rng=random.Random(seed)))
                for seed in range(800)
            )

    # both verdict branches appear for every decision lane
    assert "reachable" in by_type["parity_reachability"]
    assert "not reachable" in by_type["parity_reachability"]
    assert "possible" in by_type["domino_coloring_obstruction"]
    assert "not possible" in by_type["domino_coloring_obstruction"]
    assert "same color" in by_type["checker_jump_color"]
    assert "opposite color" in by_type["checker_jump_color"]
    # small-count boundaries surface in the recurrence lanes
    assert "1×0 board" in by_type["monomer_domino_tilings"]
    assert "compositions of 0" in by_type["compositions_1_2_3"]
    # large finite-count boundary in complement counting
    assert "1 to 1,000" in by_type["not_divisible_count"]
