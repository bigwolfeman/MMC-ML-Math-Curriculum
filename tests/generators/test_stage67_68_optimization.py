from __future__ import annotations

import ast
import itertools
import math
import random
import re
from fractions import Fraction

from olympiad_data.core.types import Domain
from olympiad_data.generators.optimization import constrained_discrete as cd
from olympiad_data.generators.registry import GeneratorRegistry

_fmt = cd._fmt


EXPECTED = {
    "67.1": ("optimization_lagrange_67_1", Domain.ALGEBRA),
    "67.2": ("optimization_kkt_67_2", Domain.ALGEBRA),
    "67.3": ("optimization_lp_vertices_67_3", Domain.ALGEBRA),
    "67.4": ("optimization_dual_bounds_67_4", Domain.ALGEBRA),
    "67.5": ("optimization_strong_duality_67_5", Domain.ALGEBRA),
    "67.6": ("optimization_constrained_assembly_67_6", Domain.ALGEBRA),
    "68.1": ("optimization_greedy_68_1", Domain.COMBINATORICS),
    "68.2": ("optimization_shortest_path_68_2", Domain.COMBINATORICS),
    "68.3": ("optimization_mst_68_3", Domain.COMBINATORICS),
    "68.4": ("optimization_matching_68_4", Domain.COMBINATORICS),
    "68.5": ("optimization_integer_programming_68_5", Domain.COMBINATORICS),
    "68.6": ("optimization_combinatorial_assembly_68_6", Domain.COMBINATORICS),
}

FORBIDDEN_TRACE_TOKENS = (
    "because",
    "therefore",
    "strategy",
    "route",
    "selected",
    "removing",
    "through",
    "TODO",
    "FIXME",
    "placeholder",
)


def _trace(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


def test_stage67_68_generators_register_for_each_substage():
    for stage, (name, _domain) in EXPECTED.items():
        assert GeneratorRegistry.for_stage(stage, instantiate=False) == [name]
        assert GeneratorRegistry.get(name).stage == stage


def test_stage67_68_metadata_and_all_problem_types_are_reachable():
    for offset, (stage, (name, domain)) in enumerate(EXPECTED.items(), start=1):
        generator = GeneratorRegistry.get(name)
        assert len(generator.problem_types) >= 4

        for index, problem_type in enumerate(generator.problem_types):
            problem = generator.generate(
                problem_type=problem_type,
                difficulty=0.25,
                _rng=random.Random(67000 + offset * 100 + index),
            )
            trace = _trace(problem)

            assert problem.stage == stage
            assert problem.domain is domain
            assert problem.problem_type == problem_type
            assert problem.difficulty == 1.0
            assert problem.symbolic_answer == problem.answer
            assert len(problem.steps) >= 4
            assert all(step.content.startswith("$") and step.content.endswith("$") for step in problem.steps)
            assert "<|" not in trace
            assert "{{" not in problem.question_template
            assert "}}" not in problem.question_template
            for token in FORBIDDEN_TRACE_TOKENS:
                assert token.lower() not in trace.lower(), (stage, problem_type, token, trace)


def test_stage67_selected_exact_answers():
    """67.1-67.6 now draw their constants from ``_rng``, so a literal-answer
    pin would just re-encode whatever one seed happens to produce. Instead
    each case parses the drawn parameters back out of the (spun) question
    text and independently recomputes the expected answer, then checks it
    over many seeds -- a stronger property than pinning one instance.
    """

    def check_line_quadratic_min(problem) -> None:
        c = Fraction(int(re.search(r"x\+y=(\d+)", problem.question_template).group(1)))
        half = c / 2
        value = half * half * 2
        assert problem.answer == f"{_fmt(value)} at ({_fmt(half)},{_fmt(half)})"

    def check_two_candidate_constraint(problem) -> None:
        k = int(re.search(r"x\^2, x\^2=(\d+)", problem.question_template).group(1))
        m = math.isqrt(k)
        assert m * m == k
        assert problem.answer == f"{k} at x=-{m},{m}"

    def check_active_lower_bound(problem) -> None:
        match = re.search(r"\(x-(\d+)\)\^2, x>=(\d+)", problem.question_template)
        target, bound = int(match.group(1)), int(match.group(2))
        value = Fraction((bound - target) ** 2)
        assert problem.answer == f"{_fmt(value)} at x={bound}"

    def check_inactive_upper_bound(problem) -> None:
        target = int(re.search(r"\(x-(\d+)\)\^2, x<=", problem.question_template).group(1))
        assert problem.answer == f"0 at x={target}"

    def check_polygon_max(problem) -> None:
        match = re.search(
            r"max (\d+)x\+(\d+)y, x>=0,y>=0,x\+y<=(\d+),x<=(\d+)", problem.question_template
        )
        c1, c2, s, t = (int(g) for g in match.groups())
        constraints = ((-1, 0, 0), (0, -1, 0), (1, 1, s), (1, 0, t))
        value, points, _ = cd._best_lp(constraints, (c1, c2), maximize=True)
        assert problem.answer.startswith(f"{_fmt(value)} at ")
        stated_point = problem.answer.split(" at ", 1)[1]
        assert stated_point in {cd._point(p) for p in points}

    def check_tie_edge(problem) -> None:
        s = int(re.search(r"max x\+y, x>=0,y>=0,x\+y<=(\d+)", problem.question_template).group(1))
        assert problem.answer == f"{s} at (0,{s}),({s},0)"

    def check_tight_upper_bound(problem) -> None:
        match = re.search(r"x=\((\d+),(\d+)\), y=\((\d+),(\d+)\)", problem.question_template)
        a, b, c1, c2 = (int(g) for g in match.groups())
        assert problem.answer == f"upper bound {_fmt(Fraction(c1 * a + c2 * b))}"

    def check_min_lp_match(problem) -> None:
        match = re.search(r"min (\d+)x\+(\d+)y, x\+y>=(\d+)", problem.question_template)
        c1, c2, b = (int(g) for g in match.groups())
        expected = Fraction(c1 * b) if c1 <= c2 else Fraction(c2 * b)
        assert problem.answer == _fmt(expected)

    def check_quadratic_kkt_assembly(problem) -> None:
        match = re.search(
            r"\(x-(\d+)\)\^2\+\(y-(\d+)\)\^2, x\+y>=(\d+)", problem.question_template
        )
        a, b, s = (int(g) for g in match.groups())
        gap = Fraction(s - a - b)
        x, y = Fraction(a) + gap / 2, Fraction(b) + gap / 2
        value = (x - a) ** 2 + (y - b) ** 2
        assert problem.answer == f"{_fmt(value)} at {cd._point((x, y))}"

    checks = {
        ("optimization_lagrange_67_1", "line_quadratic_min"): check_line_quadratic_min,
        ("optimization_lagrange_67_1", "two_candidate_constraint"): check_two_candidate_constraint,
        ("optimization_kkt_67_2", "active_lower_bound"): check_active_lower_bound,
        ("optimization_kkt_67_2", "inactive_upper_bound"): check_inactive_upper_bound,
        ("optimization_lp_vertices_67_3", "polygon_max"): check_polygon_max,
        ("optimization_lp_vertices_67_3", "tie_edge"): check_tie_edge,
        ("optimization_dual_bounds_67_4", "tight_upper_bound"): check_tight_upper_bound,
        ("optimization_strong_duality_67_5", "min_lp_match"): check_min_lp_match,
        ("optimization_constrained_assembly_67_6", "quadratic_kkt_assembly"): check_quadratic_kkt_assembly,
    }
    for (name, problem_type), check in checks.items():
        for seed in range(30):
            problem = GeneratorRegistry.get(name).generate(
                problem_type=problem_type, _rng=random.Random(seed)
            )
            check(problem)


def test_stage68_selected_exact_answers():
    """Same independent-recompute contract as the 67.x test above, for 68.x."""

    def check_interval_schedule(problem) -> None:
        intervals = [
            (name, int(s), int(f))
            for name, s, f in re.findall(r"([A-E])\[(\d+),(\d+)\]", problem.question_template)
        ]
        ordered = sorted(intervals, key=lambda item: (item[2], item[1]))
        chosen: list[str] = []
        end = None
        for name, start, finish in ordered:
            if end is None or start >= end:
                chosen.append(name)
                end = finish
        assert problem.answer == f"{len(chosen)}: " + ",".join(chosen)

    def check_coin_counterexample(problem) -> None:
        amount = int(re.search(r"amount (\d+)", problem.question_template).group(1))
        _, greedy_count = cd._coin_greedy_chain((1, 3, 4), amount)
        _, optimum = cd._coin_enumeration((1, 3, 4), amount)
        assert problem.answer == f"greedy={greedy_count}; opt={optimum}"

    def check_dijkstra_nonnegative(problem) -> None:
        match = re.search(
            r"S->A (\d+),S->B (\d+),A->B (\d+),A->T (\d+),B->T (\d+)", problem.question_template
        )
        sa, sb, ab, at, bt = (int(g) for g in match.groups())
        nodes = ("S", "A", "B", "T")
        edges = (("S", "A", sa), ("S", "B", sb), ("A", "B", ab), ("A", "T", at), ("B", "T", bt))
        cost, path = min(cd._simple_paths(nodes, edges, "S", "T"))
        assert problem.answer == f"{_fmt(cost)} via {'->'.join(path)}"

    def check_negative_edge_no_cycle(problem) -> None:
        match = re.search(
            r"S->A (\d+),S->B (\d+),A->B (-?\d+),B->T (\d+),A->T (\d+)", problem.question_template
        )
        sa, sb, ab, bt, at = (int(g) for g in match.groups())
        nodes = ("S", "A", "B", "T")
        edges = (("S", "A", sa), ("S", "B", sb), ("A", "B", ab), ("B", "T", bt), ("A", "T", at))
        cost, path = min(cd._simple_paths(nodes, edges, "S", "T"))
        assert problem.answer == f"{_fmt(cost)} via {'->'.join(path)}"

    def check_kruskal_unique(problem) -> None:
        pairs = re.findall(r"([A-D])([A-D])(\d+)", problem.question_template)
        nodes = ("A", "B", "C", "D")
        edges = tuple((u, v, Fraction(int(w))) for u, v, w in pairs)
        (total, tree), _ = cd._kruskal_ledger(nodes, edges)
        names = ",".join(f"{u}{v}" for u, v, _ in tree)
        assert problem.answer == f"{_fmt(total)}: {names}"

    def check_assignment_3x3(problem) -> None:
        match = re.search(r"costs (\[\[.*?\]\])", problem.question_template)
        costs = tuple(tuple(row) for row in ast.literal_eval(match.group(1)))
        value, perms, _ = cd._assignment_ledger(costs)
        labels = tuple(chr(ord("A") + p) for p in perms[0])
        assert problem.answer == f"{_fmt(value)}: {','.join(labels)}"

    def check_binary_knapsack(problem) -> None:
        match = re.search(
            r"weights ([\d,]+); values ([\d,]+); cap (\d+)", problem.question_template
        )
        weights = tuple(int(v) for v in match.group(1).split(","))
        values = tuple(int(v) for v in match.group(2).split(","))
        cap = int(match.group(3))
        best_value, best_x = max(
            (sum(v for v, bit in zip(values, x) if bit), x)
            for x in itertools.product((0, 1), repeat=len(weights))
            if sum(w for w, bit in zip(weights, x) if bit) <= cap
        )
        assert problem.answer == f"{best_value}: x={best_x}"

    def check_lp_relaxation_gap(problem) -> None:
        match = re.search(
            r"max (\d+)x\+\d+y; (\d+)x\+\d+y<=(\d+); x,y binary", problem.question_template
        )
        c, a, rhs = (int(g) for g in match.groups())
        rhs = Fraction(rhs)
        ip = max(
            c * x + c * y
            for x in (0, 1)
            for y in (0, 1)
            if a * x + a * y <= rhs
        )
        bound = rhs / a
        lp = c * bound
        assert problem.answer == f"IP={_fmt(Fraction(ip))}; LP={_fmt(lp)}"

    def check_vertex_cover_matching_bound(problem) -> None:
        edges = [
            (int(token[0]), int(token[1]))
            for token in problem.question_template.split("path edges ", 1)[1].split(".")[0].split(",")
        ]
        vertices = sorted({v for edge in edges for v in edge})
        min_covers: list[tuple[int, ...]] = []
        for r in range(len(vertices) + 1):
            for candidate in itertools.combinations(vertices, r):
                if all(u in candidate or v in candidate for u, v in edges):
                    min_covers.append(candidate)
            if min_covers:
                break
        assert problem.answer == f"{len(min_covers[0])}: " + "{" + ",".join(
            str(v) for v in sorted(min_covers[0])
        ) + "}"

    def check_tsp_cycle(problem) -> None:
        pairs = re.findall(r"([A-D])([A-D])(\d+)", problem.question_template)
        w = {frozenset((u, v)): int(weight) for u, v, weight in pairs}
        nodes = ("A", "B", "C", "D")
        best_value = None
        best_cycles: list[tuple[str, ...]] = []
        for perm in itertools.permutations(nodes[1:]):
            cycle = (nodes[0], *perm, nodes[0])
            value = sum(w[frozenset((cycle[i], cycle[i + 1]))] for i in range(len(cycle) - 1))
            if best_value is None or value < best_value:
                best_value, best_cycles = value, [cycle]
            elif value == best_value:
                best_cycles.append(cycle)
        best_cycle = min(best_cycles)
        assert problem.answer == f"{best_value}: {'->'.join(best_cycle)}"

    checks = {
        ("optimization_greedy_68_1", "interval_schedule"): check_interval_schedule,
        ("optimization_greedy_68_1", "coin_counterexample"): check_coin_counterexample,
        ("optimization_shortest_path_68_2", "dijkstra_nonnegative"): check_dijkstra_nonnegative,
        ("optimization_shortest_path_68_2", "negative_edge_no_cycle"): check_negative_edge_no_cycle,
        ("optimization_mst_68_3", "kruskal_unique"): check_kruskal_unique,
        ("optimization_matching_68_4", "assignment_3x3"): check_assignment_3x3,
        ("optimization_integer_programming_68_5", "binary_knapsack"): check_binary_knapsack,
        ("optimization_integer_programming_68_5", "lp_relaxation_gap"): check_lp_relaxation_gap,
        ("optimization_combinatorial_assembly_68_6", "vertex_cover_matching_bound"): check_vertex_cover_matching_bound,
        ("optimization_combinatorial_assembly_68_6", "tsp_cycle"): check_tsp_cycle,
    }
    for (name, problem_type), check in checks.items():
        for seed in range(30):
            problem = GeneratorRegistry.get(name).generate(
                problem_type=problem_type, _rng=random.Random(seed)
            )
            check(problem)


def test_stage68_max_cut_trace_never_states_a_suboptimal_mask():
    """Regression: 68.6 used to hardcode ``best_mask=010`` (cut 5) and then
    answer ``mask=011`` (cut 7) -- a trace that contradicted its own answer and
    taught a false intermediate.

    The optimum is recomputed here from the edge weights the trace itself
    states, so the check is independent of the generator's own search.
    """
    generator = GeneratorRegistry.get("optimization_combinatorial_assembly_68_6")
    edge_re = re.compile(r"w(\d)(\d)=(\d+)")
    line_re = re.compile(r"^([01]{3}): (?:∅|\{[0-9,]+\}); (?:[\d+]+=)?(\d+)$")

    for seed in range(25):
        problem = generator.generate(problem_type="max_cut", _rng=random.Random(seed))
        body = [step.content.strip("$") for step in problem.steps]

        edges = [(int(u), int(v), int(w)) for u, v, w in edge_re.findall(body[0])]
        assert edges, f"trace must state the edge weights it optimises over: {body[0]!r}"
        truth = {
            mask: sum(w for u, v, w in edges if ((mask >> u) & 1) != ((mask >> v) & 1))
            for mask in range(1 << 3)
        }
        optimum = max(truth.values())

        # Every enumerated mask line states the correct cut weight for ITS mask,
        # and the whole 2^3 search space is enumerated (not asserted).
        enumerated = {}
        for line in body:
            match = line_re.match(line)
            if match:
                enumerated[int(match.group(1), 2)] = int(match.group(2))
        assert enumerated == truth, f"mask enumeration disagrees with recomputation: {body}"

        # No line anywhere may name a mask that is not optimal as the optimum.
        for line in body:
            if line.startswith("argmax="):
                continue
            for match in re.finditer(r"mask=([01]{3})", line):
                stated = int(match.group(1), 2)
                assert truth[stated] == optimum, (
                    f"line {line!r} names mask {match.group(1)} with cut "
                    f"{truth[stated]}, optimum is {optimum}"
                )

        assert problem.answer == f"{optimum}: mask={min(m for m, v in truth.items() if v == optimum):03b}"
        assert body[-1] == f"opt={problem.answer}"


def test_stage68_combinatorial_searches_are_enumerated_not_asserted():
    """Every stage-68 lane whose skill IS the finite search must show the search.

    Most lanes have a candidate-space size that is invariant under the
    generator's own parametrisation (fixed node/item count), so those keep a
    literal expected count. ``coin_counterexample``/``canonical_coin`` (whose
    enumeration size depends on the drawn amount) and ``set_cover`` (whose
    early-exit point depends on the drawn sets) instead recompute the expected
    count from the parameters the generator actually drew, parsed back out of
    its own trace/question -- an independent check, not a re-assertion of
    whatever the generator did internally.
    """
    fixed_cases = (
        # (registry name, problem_type, line pattern, expected candidate count)
        ("optimization_greedy_68_1", "interval_schedule", r"^[A-E]: \d+[≥<]", 5),
        ("optimization_mst_68_3", "kruskal_unique", r"^[A-D]{2}: c\([A-D]\)[=≠]c\([A-D]\)", 5),
        ("optimization_mst_68_3", "kruskal_tie", r"^[A-D]{2}: c\([A-D]\)[=≠]c\([A-D]\)", 5),
        ("optimization_matching_68_4", "assignment_3x3", r"^[ABC]{3}: \d+\+\d+\+\d+=\d+$", 6),
        ("optimization_matching_68_4", "assignment_tie", r"^[AB]{2}: \d+\+\d+=\d+$", 2),
        ("optimization_matching_68_4", "perfect_matching", r"^L1→R[12],L2→R[12]: ", 2),
        ("optimization_matching_68_4", "impossible_perfect", r"^L1→R[12],L2→R[12]: ", 2),
        ("optimization_integer_programming_68_5", "binary_knapsack", r"^[01]{3}: w=", 8),
        ("optimization_integer_programming_68_5", "lp_relaxation_gap", r"^[01]{2}: \d+·", 4),
        ("optimization_integer_programming_68_5", "binary_infeasible", r"^[01]{2}: \d+\+\d+=", 4),
        ("optimization_combinatorial_assembly_68_6", "tsp_cycle", r"^A(->[A-D]){3}->A: ", 6),
        ("optimization_combinatorial_assembly_68_6", "max_cut", r"^[01]{3}: ", 8),
    )
    for name, problem_type, pattern, expected in fixed_cases:
        for seed in (11, 47, 103):
            problem = GeneratorRegistry.get(name).generate(
                problem_type=problem_type, _rng=random.Random(seed)
            )
            body = [step.content.strip("$") for step in problem.steps]
            matched = [line for line in body if re.match(pattern, line)]
            assert len(matched) == expected, (
                f"{name}/{problem_type}@{seed}: expected {expected} enumerated candidates, "
                f"found {len(matched)} in {body}"
            )

    coin_pattern = r"^\d+·\d+\+\d+·\d+\+1·\d+=\d+; "
    for name, problem_type, coins in (
        ("optimization_greedy_68_1", "coin_counterexample", (1, 3, 4)),
        ("optimization_greedy_68_1", "canonical_coin", (1, 5, 10)),
    ):
        for seed in (11, 47, 103):
            problem = GeneratorRegistry.get(name).generate(
                problem_type=problem_type, _rng=random.Random(seed)
            )
            body = [step.content.strip("$") for step in problem.steps]
            amount = int(re.search(r"n=(\d+)", body[0]).group(1))
            expected_lines, _ = cd._coin_enumeration(coins, amount)
            expected_matched = [line for line in expected_lines if re.match(coin_pattern, line)]
            matched = [line for line in body if re.match(coin_pattern, line)]
            assert len(matched) == len(expected_matched), (
                f"{name}/{problem_type}@{seed}: recomputed {len(expected_matched)} candidates "
                f"for amount={amount}, found {len(matched)} in {body}"
            )

    set_cover_pattern = r"^[A-D](∪[A-D])*=\{"
    for seed in (11, 47, 103):
        problem = GeneratorRegistry.get("optimization_integer_programming_68_5").generate(
            problem_type="set_cover", _rng=random.Random(seed)
        )
        body = [step.content.strip("$") for step in problem.steps]
        sets = dict(re.findall(r"([A-D])=\{([\d,]*)\}", body[0]))
        sets = {name: set(int(v) for v in members.split(",") if v) for name, members in sets.items()}
        universe = set(int(v) for v in re.search(r"U=\{([\d,]*)\}", body[0]).group(1).split(","))
        names = tuple(sorted(sets))
        expected_count = 0
        best = None
        for r in range(1, len(names) + 1):
            for combo in itertools.combinations(names, r):
                covered: set[int] = set()
                for name in combo:
                    covered |= sets[name]
                expected_count += 1
                if covered == universe:
                    best = combo
                    break
            if best is not None:
                break
        matched = [line for line in body if re.match(set_cover_pattern, line)]
        assert len(matched) == expected_count, (
            f"set_cover@{seed}: recomputed {expected_count} candidates from {sets}, "
            f"found {len(matched)} in {body}"
        )


def test_stage68_rejected_candidates_are_shown():
    """A search that only shows its winners hides the comparison being taught.

    ``kruskal_unique``/``kruskal_tie`` (5 edges, |V|-1=3 tree edges -> always
    2 rejects) and ``lp_relaxation_gap`` (rhs is always in (a, 2a), so exactly
    the (1,1) vector always overflows) are invariant under this generator's
    parametrisation, so they keep a literal expected count. ``interval_schedule``
    and ``binary_knapsack`` now draw random instances, so the expected count is
    recomputed independently from the drawn instance instead.
    """
    fixed_cases = {
        ("optimization_mst_68_3", "kruskal_unique"): 2,  # 5 edges, 3 accepted -> 2 rejects
        ("optimization_mst_68_3", "kruskal_tie"): 2,  # 5 edges, 3 accepted -> 2 rejects
        ("optimization_integer_programming_68_5", "lp_relaxation_gap"): 1,  # only (1,1) overflows
    }
    for (name, problem_type), expected in fixed_cases.items():
        for seed in (12, 33, 90):
            problem = GeneratorRegistry.get(name).generate(
                problem_type=problem_type, _rng=random.Random(seed)
            )
            body = [step.content.strip("$") for step in problem.steps]
            rejections = [line for line in body if "✗" in line]
            assert len(rejections) == expected, (
                f"{name}/{problem_type}@{seed}: expected {expected} rejected candidates, "
                f"got {rejections}"
            )

    for seed in (12, 33, 90):
        problem = GeneratorRegistry.get("optimization_greedy_68_1").generate(
            problem_type="interval_schedule", _rng=random.Random(seed)
        )
        body = [step.content.strip("$") for step in problem.steps]
        intervals = [
            (name, int(s), int(f))
            for name, s, f in re.findall(r"([A-E])\[(\d+),(\d+)\]", problem.question_template)
        ]
        ordered = sorted(intervals, key=lambda item: (item[2], item[1]))
        end = None
        expected_rejects = 0
        for _, start, finish in ordered:
            if end is None or start >= end:
                end = finish
            else:
                expected_rejects += 1
        rejections = [line for line in body if "✗" in line]
        assert len(rejections) == expected_rejects, (
            f"interval_schedule@{seed}: recomputed {expected_rejects} rejects from {intervals}, "
            f"got {rejections}"
        )

    for seed in (12, 33, 90):
        problem = GeneratorRegistry.get("optimization_integer_programming_68_5").generate(
            problem_type="binary_knapsack", _rng=random.Random(seed)
        )
        body = [step.content.strip("$") for step in problem.steps]
        match = re.search(
            r"weights ([\d,]+); values ([\d,]+); cap (\d+)", problem.question_template
        )
        weights = tuple(int(v) for v in match.group(1).split(","))
        cap = int(match.group(3))
        expected_rejects = sum(
            1
            for x in itertools.product((0, 1), repeat=len(weights))
            if sum(w for w, bit in zip(weights, x) if bit) > cap
        )
        rejections = [line for line in body if "✗" in line]
        assert len(rejections) == expected_rejects, (
            f"binary_knapsack@{seed}: recomputed {expected_rejects} rejects for "
            f"weights={weights} cap={cap}, got {rejections}"
        )


def test_stage67_68_edge_cases_are_explicit_not_masked():
    cases = {
        ("optimization_kkt_67_2", "infeasible_gate"): "no feasible x",
        ("optimization_lp_vertices_67_3", "infeasible_polytope"): "no feasible point",
        ("optimization_lp_vertices_67_3", "unbounded_ray"): "unbounded",
        ("optimization_dual_bounds_67_4", "dual_infeasible_gate"): "dual infeasible",
        ("optimization_constrained_assembly_67_6", "infeasible_assembly"): "no feasible point",
        ("optimization_shortest_path_68_2", "negative_cycle"): "negative cycle",
        ("optimization_shortest_path_68_2", "unreachable_target"): "no path",
        ("optimization_mst_68_3", "disconnected_graph"): "no spanning tree",
        ("optimization_matching_68_4", "impossible_perfect"): "no perfect matching",
        ("optimization_integer_programming_68_5", "binary_infeasible"): "no feasible binary vector",
        ("optimization_combinatorial_assembly_68_6", "exact_cover_infeasible"): "no exact cover",
    }
    for (name, problem_type), answer in cases.items():
        problem = GeneratorRegistry.get(name).generate(problem_type=problem_type, _rng=random.Random(3))
        trace = _trace(problem)

        assert problem.answer == answer
        assert answer in trace


# 2026-11-06 (W-GFIX39; maintainer ruling of 2026-11-06 on path answers, the 68.2 fix of 7420beb extended): node
# names are joined by `->` (68.3's cycle line wrote U+2212, which the comparator's `fold_dashes` turns into the
# ambiguous hyphen), a matched pair is `L1→R2` in the answer as in the bijection ledger (the answer wrote
# `L1-R2`), and 68.6's tour question states the tour's form, since every tour ties with its reverse.
_NODE_HYPHEN = re.compile(r"(?:[A-D]|[LR]\d)[\u2212\-‐‑‒–—](?:[A-D]|[LR]\d)")


def _draws(name: str, lane: str, n: int = 120):
    generator = GeneratorRegistry.get(name)
    return [generator.generate(problem_type=lane, _rng=random.Random(seed)) for seed in range(n)]


def test_stage68_node_names_are_never_joined_by_a_dash():
    for name, lane in (("optimization_mst_68_3", "cycle_property"), ("optimization_matching_68_4", "perfect_matching"),
                       ("optimization_matching_68_4", "impossible_perfect")):
        for problem in _draws(name, lane):
            text = _trace(problem) + "\n" + problem.answer
            assert not _NODE_HYPHEN.search(text), (lane, _NODE_HYPHEN.search(text).group(0))
    cycle = _draws("optimization_mst_68_3", "cycle_property", 1)[0]
    assert "cycle=A->B->C->A" in _trace(cycle)


def test_stage68_matching_answer_uses_the_ledger_arrow():
    for problem in _draws("optimization_matching_68_4", "perfect_matching"):
        pairs = problem.answer.split(": ", 1)[1].split(",")
        assert all(re.fullmatch(r"L\d→R\d", p) for p in pairs), problem.answer
        assert f"{','.join(pairs)}: " in _trace(problem), problem.answer  # the ledger line of that bijection


def test_stage68_tsp_question_states_the_tour_form_and_the_answer_follows_it():
    for problem in _draws("optimization_combinatorial_assembly_68_6", "tsp_cycle"):
        q = problem.question_template
        assert "shortest tour from A" in q and "alphabetically first optimal tour" in q, q
        weights = dict(re.findall(r"([A-D]{2})(\d+)", q.split(" on ", 1)[1]))
        w = {frozenset(k): int(v) for k, v in weights.items()}
        tours = [("A", *p, "A") for p in itertools.permutations("BCD")]
        cost = {t: sum(w[frozenset(t[i:i + 2])] for i in range(4)) for t in tours}
        best = min(cost.values())
        first = min("->".join(t) for t, c in cost.items() if c == best)
        assert problem.answer == f"{best}: {first}", (q, problem.answer)
