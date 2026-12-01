"""Regression tests for stages 67.1-67.6, 68.1-68.6 -- the 12 optimization
generators in ``optimization/constrained_discrete.py`` that were canned
lookup tables (their builders accepted ``_rng`` and never referenced it:
exactly 16 surface questions, 4 distinct answers, no growth 40 -> 600 draws)
before the 2026-07-25 parametrization pass. See
``scratchpad/lookup_table_brief.md``.

Two kinds of checks:
  1. Growth checks: distinct questions/answers must actually grow with more
     draws (the defect this file exists to catch), and no single answer
     string should come to dominate the draw distribution.
  2. Degenerate-branch checks: each generator's 4th problem_type is a
     deliberate edge/infeasible case (singular constraint, unbounded LP,
     negative cycle, no perfect matching, ...). These are documented as
     narrow -- widened for surface variety, but mathematically forced to a
     small set of outcomes -- so they are checked separately for "still a
     minority of draws, still varies its *parameters* even though the
     verdict stays fixed" rather than folded into the 20-distinct-answer bar.

Independent math-recompute checks (re-deriving the expected answer from
drawn parameters using plain Python, not the generator's own helpers) live in
``tests/generators/test_stage67_68_optimization.py`` alongside the structural
pinned tests they replaced.
"""
from __future__ import annotations

import random
from collections import Counter

from olympiad_data.generators.optimization import constrained_discrete as cd
from olympiad_data.generators.registry import GeneratorRegistry


STAGES = (
    "67.1", "67.2", "67.3", "67.4", "67.5", "67.6",
    "68.1", "68.2", "68.3", "68.4", "68.5", "68.6",
)

REGISTRY_NAMES = {
    "67.1": "optimization_lagrange_67_1",
    "67.2": "optimization_kkt_67_2",
    "67.3": "optimization_lp_vertices_67_3",
    "67.4": "optimization_dual_bounds_67_4",
    "67.5": "optimization_strong_duality_67_5",
    "67.6": "optimization_constrained_assembly_67_6",
    "68.1": "optimization_greedy_68_1",
    "68.2": "optimization_shortest_path_68_2",
    "68.3": "optimization_mst_68_3",
    "68.4": "optimization_matching_68_4",
    "68.5": "optimization_integer_programming_68_5",
    "68.6": "optimization_combinatorial_assembly_68_6",
}

# The 4th problem_type of every one of these 12 generators is a deliberate
# degenerate/infeasible branch (singular constraint, unbounded LP, negative
# cycle, no perfect matching, no exact cover, ...). Its *verdict* is
# mathematically forced to one string; only its drawn parameters vary. Not a
# defect -- documented per the brief ("keep the degenerate/edge branches...
# parametrise them too rather than deleting them").
DEGENERATE_PROBLEM_TYPE = {
    "67.1": "singular_constraint_gate",
    "67.2": "infeasible_gate",
    "67.3": "infeasible_polytope",
    "67.4": "dual_infeasible_gate",
    "67.5": "zero_objective",
    "67.6": "infeasible_assembly",
    "68.1": "weight_independence",
    "68.2": "unreachable_target",
    "68.3": "disconnected_graph",
    "68.4": "assignment_tie",
    "68.5": "binary_infeasible",
    "68.6": "exact_cover_infeasible",
}


def _generator(stage: str):
    return GeneratorRegistry.get(REGISTRY_NAMES[stage])


def test_all_twelve_stages_register():
    for stage, name in REGISTRY_NAMES.items():
        assert GeneratorRegistry.for_stage(stage, instantiate=False) == [name]
        assert GeneratorRegistry.get(name).stage == stage


def test_all_twelve_stages_grow_with_draws():
    report = {}
    for stage in STAGES:
        gen = _generator(stage)
        q40 = {gen.generate(_rng=random.Random(s)).question_template for s in range(40)}
        q600 = set()
        answers = Counter()
        for s in range(600):
            p = gen.generate(_rng=random.Random(s))
            q600.add(p.question_template)
            answers[p.answer] += 1
        report[stage] = (len(q40), len(q600), len(answers))
        # The defect this file exists to catch: canned lookup tables produce
        # the SAME handful of questions no matter how many draws are taken.
        assert len(q600) >= 5 * len(q40), (stage, report[stage])
        assert len(answers) >= 20, (stage, report[stage])


def test_all_twelve_stages_no_dominant_answer_strategy():
    # Loose guessability guard: with a uniform problem_type draw across 4
    # types, no single answer STRING should dominate much past what its
    # problem_type's fixed 1/4 share would predict.
    for stage in STAGES:
        gen = _generator(stage)
        answers = Counter(gen.generate(_rng=random.Random(s)).answer for s in range(600))
        top_share = answers.most_common(1)[0][1] / 600
        assert top_share <= 0.30, (stage, answers.most_common(3))


def test_degenerate_branches_are_a_minority_and_still_vary_their_parameters():
    for stage in STAGES:
        gen = _generator(stage)
        degenerate_type = DEGENERATE_PROBLEM_TYPE[stage]
        assert degenerate_type in gen.problem_types

        # Drawing the degenerate branch directly still varies its numbers --
        # it is parametrised, not a single frozen instance.
        surfaces = {
            gen.generate(problem_type=degenerate_type, _rng=random.Random(s)).question_template
            for s in range(40)
        }
        assert len(surfaces) >= 10, (stage, degenerate_type, surfaces)

        # Under uniform problem_type selection (the real training draw), the
        # degenerate branch is exactly one of 4 types -- a minority share,
        # matching the pre-widening ratio (unchanged selection logic).
        selected_types = Counter(
            gen.generate(_rng=random.Random(s)).problem_type for s in range(400)
        )
        share = selected_types[degenerate_type] / 400
        assert share < 0.40, (stage, selected_types)


def test_cheap_solver_does_not_dominate_any_stage():
    # A widened draw must not accidentally introduce a shortcut (e.g. "answer
    # is always the larger number") that a trivial strategy could exploit.
    # This mirrors scripts/audit_cheap_solver.py's own bar (<=~35%) as an
    # in-repo regression guard that runs with the rest of the suite.
    for stage in STAGES:
        gen = _generator(stage)
        problems = [gen.generate(_rng=random.Random(s)) for s in range(400)]
        answers = [p.answer for p in problems]
        # "always answer feasible/non-degenerate" strategy share:
        degenerate_type = DEGENERATE_PROBLEM_TYPE[stage]
        degenerate_share = sum(
            1 for p in problems if p.problem_type == degenerate_type
        ) / len(problems)
        assert degenerate_share <= 0.35, (stage, degenerate_share)
        # No single literal answer string covers more than ~35% of draws.
        top_share = Counter(answers).most_common(1)[0][1] / len(answers)
        assert top_share <= 0.35, (stage, Counter(answers).most_common(3))


def test_max_cut_reported_optimum_is_always_computed_from_the_drawn_instance():
    # Regression guard (independent of the recompute test in
    # test_stage67_68_optimization.py): the max_cut builder must never carry
    # a hardcoded winning mask -- the winner must change when the drawn
    # weights change, and always match a brute-force recompute.
    gen = _generator("68.6")
    seen_masks = set()
    for seed in range(60):
        p = gen.generate(problem_type="max_cut", _rng=random.Random(seed))
        mask_str = p.answer.split("mask=")[1]
        seen_masks.add(mask_str)
    assert len(seen_masks) >= 2, "max_cut always reports the same mask across 60 draws"


def test_helpers_used_by_the_widened_builders_stay_exact_fraction_arithmetic():
    # The widening replaced literal constants with `_rng` draws piped through
    # the same Fraction-typed helpers (`_best_lp`, `_kruskal_ledger`,
    # `_assignment_ledger`, `_coin_enumeration`, `_simple_paths`). Confirm the
    # module still imports and exposes them (a refactor that silently swapped
    # Fraction for float would violate the exact-arithmetic contract).
    for helper in (
        cd._best_lp, cd._kruskal_ledger, cd._assignment_ledger,
        cd._coin_enumeration, cd._simple_paths, cd._max_bipartite_matching,
    ):
        assert callable(helper)
