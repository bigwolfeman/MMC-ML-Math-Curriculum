import random
import re

from olympiad_data.core.types import Domain
from olympiad_data.generators.combinatorics import deep_strategy  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace


STAGE15_20_GENERATORS = {
    "15.10": "restricted_permutations_15_10",
    "15.11": "derangements_15_11",
    "15.12": "stars_bars_bounds_15_12",
    "15.13": "catalan_lattice_paths_15_13",
    "15.14": "generating_function_basics_15_14",
    "15.15": "expectation_linearity_15_15",
    "15.16": "degree_feasibility_15_16",
    "15.17": "tree_degree_facts_15_17",
    "15.18": "extremal_construction_witness_15_18",
    "20.1": "rook_polynomials_board_ie_20_1",
    "20.2": "burnside_fixed_point_20_2",
    "20.3": "polya_lite_color_orbits_20_3",
    "20.4": "graph_coloring_constraints_20_4",
    "20.5": "matchings_hall_lite_20_5",
    "20.6": "trees_prufer_degree_20_6",
    "20.7": "ramsey_turan_seeds_20_7",
    "20.8": "generating_functions_ii_20_8",
    "20.9": "partitions_q_lite_20_9",
    "20.10": "catalan_reflection_ii_20_10",
    "20.11": "probabilistic_method_seeds_20_11",
    "20.12": "extremal_combinatorics_proofs_20_12",
    "20.13": "invariant_coloring_proofs_20_13",
    "20.14": "bijection_construction_proofs_20_14",
    "20.15": "combinatorics_multi_lemma_assembly_20_15",
}


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


class _ChoiceRng:
    def __init__(self, *values):
        self._values = list(values)

    def choice(self, options):
        if self._values:
            value = self._values.pop(0)
            assert value in options
            return value
        return options[0]

    def randint(self, low, high):
        if self._values:
            value = self._values.pop(0)
            assert low <= value <= high
            return value
        return low


def test_stage15_20_generators_register_exact_substages():
    for stage_id, name in STAGE15_20_GENERATORS.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [name]


def test_stage15_20_generators_emit_valid_strategy_traces():
    for stage_id, name in STAGE15_20_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(40):
            problem = gen.generate(difficulty=0.1, _rng=random.Random(seed))
            report = verify_strategy_trace(problem.steps)
            surface = _surface(problem)

            assert problem.stage == stage_id
            assert problem.domain == Domain.COMBINATORICS
            assert problem.difficulty == 1.0
            assert problem.problem_type in gen.problem_types
            if stage_id.startswith("15."):
                # 15.10-18 rewrite: compact executed word-problem traces.
                assert 5 <= len(problem.steps) <= 10
                assert any(st.content.startswith(("use:", "route:")) for st in problem.steps)
            else:
                # 2026-09-04: the band-20 single-leaf branch lost two constant
                # oracle-ceremony lines, so its floor moved from 9 to 7.
                assert 7 <= len(problem.steps) <= 14
            assert report.valid, report.errors
            assert "{{" not in surface
            assert "}}" not in surface
            assert "TODO" not in surface
            assert "placeholder" not in surface.lower()


def test_stage15_20_problem_types_are_reachable():
    for name in STAGE15_20_GENERATORS.values():
        gen = GeneratorRegistry.get(name)
        for seed, problem_type in enumerate(gen.problem_types, start=1520):
            problem = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
            report = verify_strategy_trace(problem.steps)

            assert problem.problem_type == problem_type
            assert report.valid, report.errors


def test_stage15_20_edge_markers_and_witnesses_surface():
    combined = "\n".join(
        _surface(GeneratorRegistry.get(name).generate(_rng=random.Random(seed)))
        for name in STAGE15_20_GENERATORS.values()
        for seed in range(100)
    )

    assert "0" in combined
    assert "1" in combined
    # 15.10-18 rewrite: concrete executed surfaces replace the liturgy prose.
    assert "wit:" in combined                       # 15.18 extremal witness
    assert "cycle len" in combined or "orbit(" in combined or "C_" in combined or "D_" in combined
    assert "assemble: target <- {L1,L2}" in combined


def test_stage15_12_zero_boxes_are_explicit_edges():
    """15.12 rewrite: the k=0 (zero-box) stratum is an explicit gate/qed edge with
    a computed answer of 0 (placing a positive total in 0 boxes is impossible)."""
    generator = GeneratorRegistry.get("stars_bars_bounds_15_12")

    zero_box_samples = []
    for seed in range(400):
        problem = generator.generate(_rng=random.Random(seed))
        given = next(s.content for s in problem.steps if s.content.startswith("given:"))
        if "0 boxes" in given:
            zero_box_samples.append(problem)

    assert zero_box_samples, "no zero-box (k=0) stratum sampled in 400 draws"
    for problem in zero_box_samples:
        surface = _surface(problem)
        assert problem.answer == "0"
        assert "0 boxes" in surface
        assert "count = 0" in surface or "> 0 ✗" in surface
        assert verify_strategy_trace(problem.steps).valid


def test_stage20_5_hall_lite_uses_visible_bounded_model():
    generator = GeneratorRegistry.get("matchings_hall_lite_20_5")

    for seed in range(40):
        problem = generator.generate(problem_type="edge", _rng=random.Random(seed))
        surface = _surface(problem)
        given_match = re.search(r"given: n=(\d+), colors=(\d+)\b", surface)
        model_match = re.search(r"left_size=(\d+), right_size=(\d+)", surface)

        assert given_match, surface
        assert model_match, surface
        n, colors = map(int, given_match.groups())
        left, right = map(int, model_match.groups())
        assert 1 <= n <= 6
        assert 1 <= colors <= 6
        assert (left, right) == (n, colors)
        assert "n=99" not in surface
        assert "n=100" not in surface
        assert "colors=9" not in surface
        assert "colors=10" not in surface
        assert "clipped" not in surface


def test_stage20_7_ramsey_seed_has_no_unrelated_sampled_parameters():
    generator = GeneratorRegistry.get("ramsey_turan_seeds_20_7")

    for seed, problem_type in enumerate(generator.problem_types, start=2070):
        problem = generator.generate(problem_type=problem_type, _rng=random.Random(seed))
        surface = _surface(problem)

        assert "R(3,3)" in surface
        assert "red_clique_size=3" in surface
        assert "blue_clique_size=3" in surface
        assert "n=" not in surface
        assert "colors=" not in surface
        assert problem.answer == "6"
