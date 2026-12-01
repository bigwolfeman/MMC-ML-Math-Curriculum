"""Stage 15 combinatorics strategy generators (15.1-15.9).

2026-07-20 trace-grammar rewrite (band A, ImplA2). The old ``signals:`` /
``legal_transform:`` / ``model_as:`` liturgy skeleton is DELETED; every trace is
built through :class:`olympiad_data.generators.trace_dsl.Trace` (canonical closed
op vocabulary, grounded literals, computed answers, ``check:`` leaf carrying the
recomputed value). Constant / near-constant answer lanes are removed:

- 15.2 ``expected_fixed_points`` (constant 1) → ``committee_incidence`` (a genuine
  bipartite double count that solves for the population).
- 15.4 ``catalan_parenthesizations`` (duplicated 15.13) → ``compositions_1_2_3``
  (a distinct tribonacci state recurrence, DP unrolled).
- 15.7 ``duplicate_residue`` (constant verdict string) → computed threshold m+1
  (a count, not a decision); ``ramsey_r3_3_party`` (constant, owned by 20.7) →
  ``force_box_at_least_k`` (generalized pigeonhole count b·(k−1)+1).

Questions state all the data the trace consumes (groundedness); the certification
oracle recomputes each answer from the honest generated data and refutes wrong or
out-of-range claims (see certification/oracles/combinatorics.py).
"""

from __future__ import annotations

import math
import random
from typing import Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace

__all__ = [
    "ComplementCountingGenerator",
    "DoubleCountingStrategyGenerator",
    "BijectionStrategyGenerator",
    "RecurrenceStateSelectionGenerator",
    "InvariantStrategyGenerator",
    "ExtremalPrincipleGenerator",
    "PigeonholeGenerator",
    "GraphInterpretationGenerator",
    "InclusionExclusionAuditGenerator",
]


_BORDERS = (0, 1, 2, 3, 9, 10, 11, 99, 100, 101, 999, 1_000)

# D-74 instance bounds (maintainer go-ahead 2026-10-06; W-GEN, measured 2026-10-06). The Lean caps are the largest n
# whose `decide` stays inside the 10 s kernel budget on the 3070 (STYLE §5.5): n! permutations at n = 8 take
# 38-86 s, 2^n subsets at n = 15 take 12.2 s, 2^(n+1) cut sets at n = 12 take 11.4-15.4 s. The other bounds
# keep the worst DSL trace under the 512-token ceiling of the d512 seed (StarCoder2 tokenizer).
PERM_DECIDE_MAX_N = 7
SUBSET_DECIDE_MAX_N = 14
CUT_SET_DECIDE_MAX_N = 11
AT_LEAST_ONE_FIXED_MAX_N = 25
NOT_ADJACENT_MAX_N = 24
MARKED_SUBSET_MAX_N = 80
TILING_MAX_N = 28
TURAN_MAX_N = 120
DUPLICATE_RESIDUE_MAX_M = 150
COMPLETE_GRAPH_MAX_N = 150
MATCHING_MAX_PAIRS = 20
DERANGEMENT_IE_MAX_N = 17
_POS_BORDERS = (1, 2, 3, 9, 10, 11, 99, 100, 1_000)


def _fmt(value: int) -> str:
    return f"{value:,}"


def _choose_border(rng: random.Random, *, positive: bool = False, small: int = 40) -> int:
    pool = list(_POS_BORDERS if positive else _BORDERS)
    low = 1 if positive else 0
    pool.extend(rng.randint(low, small) for _ in range(10))
    return rng.choice(pool)


# D-74 (maintainer go-ahead 2026-10-06): lanes whose Lean statement is decided by enumeration (`decide` over n!
# permutations, 2^n subsets or 2^(n+1) cut sets) stay inside the measured 10 s kernel budget only up to a cap;
# their Lean lane block excludes the larger draws, which only the Python block admits. STYLE §6.4 lets one
# predicate reject at most half of a lane's draws, so 60% of these draws stay at or under the cap.
_LEAN_CAP_SHARE = 0.6


def _lean_capped(rng: random.Random, low: int, cap: int, high: int) -> int:
    """n in [low, cap] (the Lean channel's range) with probability 0.6, else n in (cap, high]."""
    if rng.random() < _LEAN_CAP_SHARE:
        return rng.randint(low, cap)
    return rng.randint(cap + 1, high)


def _choose_type(rng: random.Random, requested: Optional[str], choices: tuple[str, ...]) -> str:
    if requested is None:
        return rng.choice(choices)
    if requested not in choices:
        raise ValueError(f"unsupported problem_type {requested!r}; expected one of {choices!r}")
    return requested


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


def _tilings(n: int) -> int:
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def _tribonacci_compositions(n: int) -> int:
    """Compositions of n into parts from {1,2,3}: C(0)=1, C(1)=1, C(2)=2."""
    vals = [1, 1, 2]
    if n < 3:
        return vals[n]
    for k in range(3, n + 1):
        vals.append(vals[k - 1] + vals[k - 2] + vals[k - 3])
    return vals[n]


def _derangements(n: int) -> int:
    if n == 0:
        return 1
    if n == 1:
        return 0
    a, b = 1, 0
    for k in range(2, n + 1):
        a, b = b, (k - 1) * (a + b)
    return b


def _partitions_with_max_parts(n: int, max_parts: int) -> list[tuple[int, ...]]:
    """All partitions of n into at most ``max_parts`` positive parts (desc order)."""
    result: list[tuple[int, ...]] = []

    def recurse(remaining: int, largest: int, prefix: tuple[int, ...]) -> None:
        if remaining == 0:
            result.append(prefix)
            return
        if len(prefix) >= max_parts:
            return
        top = min(remaining, largest)
        for part in range(top, 0, -1):
            recurse(remaining - part, part, prefix + (part,))

    if n == 0:
        return [()]
    recurse(n, n, ())
    return result


def _partitions_at_most(n: int, max_parts: int) -> int:
    return len(_partitions_with_max_parts(n, max_parts))


def _binom_show(n: int, r: int) -> tuple[str, int]:
    """(display string for C(n,r) with visible factorial work, value)."""
    v = math.comb(n, r)
    if r <= 0 or r >= n:
        return (f"C({_fmt(n)},{_fmt(r)}) = {_fmt(v)}", v)
    num_terms = "·".join(_fmt(n - i) for i in range(r))
    den_terms = "·".join(_fmt(i) for i in range(1, r + 1))
    num = 1
    for i in range(r):
        num *= (n - i)
    den = math.factorial(r)
    return (f"C({_fmt(n)},{_fmt(r)}) = {num_terms}/({den_terms}) = {_fmt(num)}/{_fmt(den)} = {_fmt(v)}", v)


class _Stage15Base(ProblemGenerator):
    @property
    def domain(self) -> Domain:
        return Domain.COMBINATORICS

    def generate_reasoning(self, problem_data):
        return ()

    @staticmethod
    def _problem(
        *,
        question: str,
        steps: tuple[ReasoningStep, ...],
        answer: str,
        stage: str,
        problem_type: str,
        numeric_answer: float | None = None,
    ) -> Problem:
        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=stage,
            domain=Domain.COMBINATORICS,
            problem_type=problem_type,
            difficulty=1.0,
            numeric_answer=numeric_answer,
            symbolic_answer=answer,
        )


# --------------------------------------------------------------------------
# 15.1 complement counting
# --------------------------------------------------------------------------
@GeneratorRegistry.register("complement_counting_15_1")
class ComplementCountingGenerator(_Stage15Base):
    @property
    def stage(self) -> str:
        return "15.1"

    @property
    def problem_types(self) -> list[str]:
        return ["not_divisible_count", "at_least_one_fixed_point", "named_people_not_adjacent"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = _choose_type(rng, problem_type, tuple(self.problem_types))
        return {
            "not_divisible_count": self._not_divisible_count,
            "at_least_one_fixed_point": self._at_least_one_fixed_point,
            "named_people_not_adjacent": self._named_people_not_adjacent,
        }[selected](rng)

    def _not_divisible_count(self, rng: random.Random) -> Problem:
        n = _choose_border(rng)
        divisor = rng.choice((2, 3, 5, 9, 10, 11))
        bad = n // divisor
        ans = n - bad
        q = _question(
            rng,
            (
                "How many integers from 1 to {n} are not divisible by {d}?",
                "Count the integers from 1 to {n} that avoid divisibility by {d}.",
                "Using the complement, how many integers at most {n} are not multiples of {d}?",
            ),
            n=_fmt(n),
            d=_fmt(divisor),
        )
        t = Trace(q)
        t.given(f"1 to {_fmt(n)}, exclude ÷{_fmt(divisor)}")
        t.goal("count survivors")
        t.route("complement")
        t.eval(f"⌊{_fmt(n)}/{_fmt(divisor)}⌋ = {_fmt(bad)}")
        t.eval(f"{_fmt(n)} − {_fmt(bad)} = {_fmt(ans)}")
        t.check(f"{_fmt(ans)} + {_fmt(bad)} = {_fmt(n)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="not_divisible_count", numeric_answer=float(ans))

    def _at_least_one_fixed_point(self, rng: random.Random) -> Problem:
        n = rng.randint(0, AT_LEAST_ONE_FIXED_MAX_N)
        total = math.factorial(n)
        deranged = _derangements(n)
        ans = total - deranged
        q = _question(
            rng,
            (
                "Among the permutations of {n} objects, how many fix at least one object?",
                "How many arrangements of {n} labelled hats return at least one hat to its owner?",
                "By complementing the derangements, how many permutations of {n} objects have a fixed point?",
            ),
            n=_fmt(n),
        )
        t = Trace(q)
        t.given(f"perm of {_fmt(n)}, ≥1 fixed point")
        t.goal("count perms")
        t.route("complement")
        t.eval(f"total = {_fmt(n)}! = {_fmt(total)}")
        t.eval(f"D_{_fmt(n)} = Σₖ(−1)ᵏ·{_fmt(n)}!/k! = {_fmt(deranged)}")
        t.eval(f"{_fmt(total)} − {_fmt(deranged)} = {_fmt(ans)}")
        t.check(f"{_fmt(ans)} + {_fmt(deranged)} = {_fmt(total)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="at_least_one_fixed_point", numeric_answer=float(ans))

    def _named_people_not_adjacent(self, rng: random.Random) -> Problem:
        n = _lean_capped(rng, 2, PERM_DECIDE_MAX_N, NOT_ADJACENT_MAX_N)
        total = math.factorial(n)
        adjacent = 2 * math.factorial(n - 1)
        ans = total - adjacent
        q = _question(
            rng,
            (
                "{n} people stand in a line. In how many orders are Alice and Bob not adjacent?",
                "Count the lineups of {n} people in which Alice and Bob are separated.",
                "Using a complement, how many arrangements of {n} people keep two named people non-adjacent?",
            ),
            n=_fmt(n),
        )
        t = Trace(q)
        t.given(f"{_fmt(n)} in line, A,B not adjacent")
        t.goal("count lineups")
        t.route("complement")
        t.eval(f"total = {_fmt(n)}! = {_fmt(total)}")
        t.eval(f"bad = 2·{_fmt(n - 1)}! = 2·{_fmt(math.factorial(n - 1))} = {_fmt(adjacent)}")
        t.eval(f"{_fmt(total)} − {_fmt(adjacent)} = {_fmt(ans)}")
        t.check(f"{_fmt(ans)} + {_fmt(adjacent)} = {_fmt(total)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="named_people_not_adjacent", numeric_answer=float(ans))


# --------------------------------------------------------------------------
# 15.2 double counting
# --------------------------------------------------------------------------
@GeneratorRegistry.register("double_counting_15_2")
class DoubleCountingStrategyGenerator(_Stage15Base):
    @property
    def stage(self) -> str:
        return "15.2"

    @property
    def problem_types(self) -> list[str]:
        return ["regular_graph_edges", "tree_degree_sum", "committee_incidence"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = _choose_type(rng, problem_type, tuple(self.problem_types))
        return {
            "regular_graph_edges": self._regular_graph_edges,
            "tree_degree_sum": self._tree_degree_sum,
            "committee_incidence": self._committee_incidence,
        }[selected](rng)

    def _regular_graph_edges(self, rng: random.Random) -> Problem:
        vertices = rng.choice((2, 3, 4, 5, 6, 8, 10, 12))
        max_degree = max(0, vertices - 1)
        degree_pool = sorted({d for d in (0, 1, 2, 3, max_degree) if 0 <= d <= max_degree and (vertices * d) % 2 == 0})
        degree = rng.choice(degree_pool)
        vd = vertices * degree
        ans = vd // 2
        q = _question(
            rng,
            (
                "A simple graph has {v} vertices, each of degree {d}. How many edges are there?",
                "By double counting incidences, find the edge count of a {d}-regular simple graph on {v} vertices.",
                "Count the edges of a simple graph with {v} vertices in which every vertex has degree {d}.",
            ),
            v=_fmt(vertices),
            d=_fmt(degree),
        )
        t = Trace(q)
        t.given(f"simple graph, {_fmt(vertices)} vertices, degree {_fmt(degree)}")
        t.goal("count edges")
        t.gate(f"{_fmt(degree)} ≤ {_fmt(vertices)}−1 ✓; {_fmt(vertices)}·{_fmt(degree)} = {_fmt(vd)} even ✓")
        t.use("handshake", f"Σdeg = 2E → {_fmt(vd)} = 2E")
        t.eval(f"E = {_fmt(vd)}/2 = {_fmt(ans)}")
        t.check(f"2·{_fmt(ans)} = {_fmt(vd)} = {_fmt(vertices)}·{_fmt(degree)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="regular_graph_edges", numeric_answer=float(ans))

    def _tree_degree_sum(self, rng: random.Random) -> Problem:
        vertices = rng.choice((1, 2, 3, 9, 10, 11, 99, 100, 1_000, rng.randint(1, 40)))
        edges = vertices - 1
        ans = 2 * edges
        q = _question(
            rng,
            (
                "What is the sum of the vertex degrees in a tree with {v} vertices?",
                "By double counting endpoints, find the total degree of a tree on {v} vertices.",
                "A connected acyclic graph has {v} vertices. What is its degree sum?",
            ),
            v=_fmt(vertices),
        )
        t = Trace(q)
        t.given(f"tree, {_fmt(vertices)} vertices")
        t.goal("Σ degrees")
        t.use("tree", f"edges = {_fmt(vertices)}−1 = {_fmt(edges)}")
        t.eval(f"Σdeg = 2·{_fmt(edges)} = {_fmt(ans)}")
        t.check(f"2·edges = 2·{_fmt(edges)} = {_fmt(ans)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="tree_degree_sum", numeric_answer=float(ans))

    def _committee_incidence(self, rng: random.Random) -> Problem:
        committees = rng.randint(2, 8)
        members = rng.randint(2, 6)
        product = committees * members
        rate_pool = sorted({r for r in range(1, committees + 1) if product % r == 0})
        rate = rng.choice(rate_pool)
        people = product // rate
        q = _question(
            rng,
            (
                "{c} committees each have {m} members; every person serves on exactly {r} committees. How many people are there?",
                "There are {c} committees of {m} members each, and each person sits on {r} committees. Find the number of people.",
                "By counting memberships two ways: {c} committees of size {m}, each person in {r} of them. How many people?",
            ),
            c=_fmt(committees),
            m=_fmt(members),
            r=_fmt(rate),
        )
        t = Trace(q)
        t.given(f"{_fmt(committees)} committees ×{_fmt(members)} members, each person in {_fmt(rate)}")
        t.goal("# people")
        t.use("double_count(memberships)", f"{_fmt(committees)}·{_fmt(members)} = p·{_fmt(rate)}")
        t.eval(f"{_fmt(product)} = {_fmt(rate)}·p → p = {_fmt(product)}/{_fmt(rate)} = {_fmt(people)}")
        t.check(f"{_fmt(people)}·{_fmt(rate)} = {_fmt(product)} = {_fmt(committees)}·{_fmt(members)} ✓")
        t.answer(_fmt(people))
        return self._problem(question=q, steps=t.build(), answer=_fmt(people), stage=self.stage, problem_type="committee_incidence", numeric_answer=float(people))


# --------------------------------------------------------------------------
# 15.3 bijections
# --------------------------------------------------------------------------
@GeneratorRegistry.register("bijection_strategy_15_3")
class BijectionStrategyGenerator(_Stage15Base):
    @property
    def stage(self) -> str:
        return "15.3"

    @property
    def problem_types(self) -> list[str]:
        return ["subsets_containing_marked_element", "lattice_paths", "partition_conjugation"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = _choose_type(rng, problem_type, tuple(self.problem_types))
        return {
            "subsets_containing_marked_element": self._subsets_containing_marked_element,
            "lattice_paths": self._lattice_paths,
            "partition_conjugation": self._partition_conjugation,
        }[selected](rng)

    def _subsets_containing_marked_element(self, rng: random.Random) -> Problem:
        n = _lean_capped(rng, 1, SUBSET_DECIDE_MAX_N, MARKED_SUBSET_MAX_N)
        free = n - 1
        ans = 2 ** free
        total = 2 ** n
        q = _question(
            rng,
            (
                "A set has {n} elements. How many of its subsets contain element 1?",
                "Count the subsets of an {n}-element set that include a fixed marked element.",
                "Using a bijection, how many subsets of {n} elements are forced to contain element 1?",
            ),
            n=_fmt(n),
        )
        t = Trace(q)
        t.given(f"set size {_fmt(n)}, subset ∋ element 1")
        t.goal("count subsets")
        t.use("bij", "S → S∖{1}, inverse T → T∪{1}")
        t.eval(f"free = {_fmt(n)}−1 = {_fmt(free)} → 2^{_fmt(free)} = {_fmt(ans)}")
        t.check(f"2^{_fmt(n)}/2 = {_fmt(total)}/2 = {_fmt(ans)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="subsets_containing_marked_element", numeric_answer=float(ans))

    def _lattice_paths(self, rng: random.Random) -> Problem:
        while True:
            right = rng.choice((0, 1, 2, 3, 4, 5, 6, 7))
            up = rng.choice((0, 1, 2, 3, 4, 5, 6, 7))
            if right + up <= 10:
                break
        total_steps = right + up
        rdisp, ans = _binom_show(total_steps, right)
        udisp, uval = _binom_show(total_steps, up)
        q = _question(
            rng,
            (
                "How many monotone lattice paths go from (0,0) to ({r},{u}) using unit right and up steps?",
                "Count the paths from (0,0) to ({r},{u}) that move only right or up.",
                "Using a bijection with step positions, count the R/U paths with {r} right and {u} up steps.",
            ),
            r=_fmt(right),
            u=_fmt(up),
        )
        t = Trace(q)
        t.given(f"paths (0,0)→({_fmt(right)},{_fmt(up)}), steps R,U")
        t.goal("count paths")
        t.use("bij", f"path → R-slots among {_fmt(total_steps)} steps")
        t.eval(rdisp)
        t.check(f"choose U instead: {udisp.split('=', 1)[1].strip()} = {_fmt(ans)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="lattice_paths", numeric_answer=float(ans))

    def _partition_conjugation(self, rng: random.Random) -> Problem:
        n = rng.choice((1, 2, 3, 4, 5, 6))
        max_parts = rng.choice((1, 2, 3))
        parts = _partitions_with_max_parts(n, max_parts)
        ans = len(parts)
        enum = ", ".join("+".join(_fmt(p) for p in partition) or "0" for partition in parts)
        q = _question(
            rng,
            (
                "How many partitions of {n} have at most {m} parts?",
                "Count the partitions of {n} into at most {m} parts using Ferrers conjugation.",
                "Using conjugation, how many partitions of {n} use no more than {m} parts?",
            ),
            n=_fmt(n),
            m=_fmt(max_parts),
        )
        t = Trace(q)
        t.given(f"partitions of {_fmt(n)}, ≤{_fmt(max_parts)} parts")
        t.goal("count partitions")
        t.use("conj", f"rows ≤ {_fmt(max_parts)} ↔ largest part ≤ {_fmt(max_parts)}")
        t.wit(f"{enum} → {_fmt(ans)}")
        t.check(f"count = {_fmt(ans)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="partition_conjugation", numeric_answer=float(ans))


# --------------------------------------------------------------------------
# 15.4 recurrence state selection
# --------------------------------------------------------------------------
@GeneratorRegistry.register("recurrence_state_15_4")
class RecurrenceStateSelectionGenerator(_Stage15Base):
    @property
    def stage(self) -> str:
        return "15.4"

    @property
    def problem_types(self) -> list[str]:
        return ["monomer_domino_tilings", "compositions_1_2_3", "generating_function_two_coin_partitions"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = _choose_type(rng, problem_type, tuple(self.problem_types))
        return {
            "monomer_domino_tilings": self._monomer_domino_tilings,
            "compositions_1_2_3": self._compositions_1_2_3,
            "generating_function_two_coin_partitions": self._two_coin_partitions,
        }[selected](rng)

    def _monomer_domino_tilings(self, rng: random.Random) -> Problem:
        n = _lean_capped(rng, 0, CUT_SET_DECIDE_MAX_N, TILING_MAX_N)
        vals = [_tilings(k) for k in range(n + 1)]
        ans = vals[n]
        q = _question(
            rng,
            (
                "How many ways can a 1×{n} board be tiled by 1×1 squares and 1×2 dominoes?",
                "Count the tilings of a 1×{n} strip using unit squares and dominoes.",
                "Choosing the right state, how many monomer-domino tilings does a length-{n} board have?",
            ),
            n=_fmt(n),
        )
        t = Trace(q)
        t.given(f"1×{_fmt(n)} board, tiles 1×1, 1×2")
        t.goal(f"T({_fmt(n)})")
        t.route("recurrence")
        t.rw("T(k) = T(k−1)+T(k−2), T(0)=1, T(1)=1")
        chunk = "; ".join(f"T({_fmt(k)})={_fmt(vals[k])}" for k in range(2, n + 1)) if n >= 2 else "base only"
        t.eval(chunk if n >= 2 else "T(0)=1, T(1)=1")
        if n >= 2:
            t.check(f"T({_fmt(n)}) = T({_fmt(n - 1)})+T({_fmt(n - 2)}) = {_fmt(vals[n - 1])}+{_fmt(vals[n - 2])} = {_fmt(ans)} ✓")
        else:
            t.check(f"base case → T({_fmt(n)}) = {_fmt(ans)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="monomer_domino_tilings", numeric_answer=float(ans))

    def _compositions_1_2_3(self, rng: random.Random) -> Problem:
        n = rng.randint(0, CUT_SET_DECIDE_MAX_N)
        vals = [_tribonacci_compositions(k) for k in range(n + 1)]
        ans = vals[n]
        q = _question(
            rng,
            (
                "How many compositions of {n} use only the parts 1, 2, and 3?",
                "Count the ordered ways to write {n} using ordered parts equal to 1, 2, or 3.",
                "Choosing a recurrence state, how many compositions of {n} have all parts in {{1,2,3}}?",
            ),
            n=_fmt(n),
        )
        t = Trace(q)
        t.given(f"compositions of {_fmt(n)}, parts 1,2,3")
        t.goal(f"C({_fmt(n)})")
        t.route("recurrence")
        t.rw("C(k) = C(k−1)+C(k−2)+C(k−3), C(0)=1, C(1)=1, C(2)=2")
        chunk = "; ".join(f"C({_fmt(k)})={_fmt(vals[k])}" for k in range(3, n + 1)) if n >= 3 else "base only"
        t.eval(chunk if n >= 3 else "C(0)=1, C(1)=1, C(2)=2")
        if n >= 3:
            t.check(f"C({_fmt(n)}) = {_fmt(vals[n - 1])}+{_fmt(vals[n - 2])}+{_fmt(vals[n - 3])} = {_fmt(ans)} ✓")
        else:
            t.check(f"base case → C({_fmt(n)}) = {_fmt(ans)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="compositions_1_2_3", numeric_answer=float(ans))

    def _two_coin_partitions(self, rng: random.Random) -> Problem:
        n = _choose_border(rng)
        half = n // 2
        ans = half + 1
        q = _question(
            rng,
            (
                "How many nonnegative integer solutions does a+2b={n} have?",
                "Count the pairs of nonnegative integers (a,b) with a+2b={n}.",
                "As the coefficient of x^{n} in 1/((1−x)(1−x²)), how many solutions are there to a+2b={n}?",
            ),
            n=_fmt(n),
        )
        t = Trace(q)
        t.given(f"a+2b={_fmt(n)}, a,b≥0")
        t.goal("# solutions")
        t.route("generating_function")
        t.rw(f"b ∈ [0, ⌊{_fmt(n)}/2⌋]")
        t.eval(f"⌊{_fmt(n)}/2⌋ = {_fmt(half)}")
        t.check(f"b∈[0,{_fmt(half)}] → {_fmt(half)}+1 = {_fmt(ans)} values ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="generating_function_two_coin_partitions", numeric_answer=float(ans))


# --------------------------------------------------------------------------
# 15.5 invariants (decision lanes; op-sequence fixed per problem_type)
# --------------------------------------------------------------------------
@GeneratorRegistry.register("invariant_strategy_15_5")
class InvariantStrategyGenerator(_Stage15Base):
    @property
    def stage(self) -> str:
        return "15.5"

    @property
    def problem_types(self) -> list[str]:
        return ["parity_reachability", "domino_coloring_obstruction", "checker_jump_color"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = _choose_type(rng, problem_type, tuple(self.problem_types))
        return {
            "parity_reachability": self._parity_reachability,
            "domino_coloring_obstruction": self._domino_coloring_obstruction,
            "checker_jump_color": self._checker_jump_color,
        }[selected](rng)

    def _parity_reachability(self, rng: random.Random) -> Problem:
        start = rng.choice((0, 1, 9, 10, 99, 100))
        target = _choose_border(rng)
        reachable = (start - target) % 2 == 0
        ans = "reachable" if reachable else "not reachable"
        q = _question(
            rng,
            (
                "Starting at {s}, each move adds +2 or −2. Is {t} reachable?",
                "A token starts at {s} and changes by ±2 each move. Can it land on {t}?",
                "Using a parity invariant, decide whether moves of ±2 reach {t} from {s}.",
            ),
            s=_fmt(start),
            t=_fmt(target),
        )
        tr = Trace(q)
        tr.given(f"start {_fmt(start)}, moves ±2, target {_fmt(target)}")
        tr.goal("reachable?")
        tr.route("parity_invariant")
        tr.inv(f"x \\bmod 2 preserved; Δ ∈ {{+2,−2}} → Δ even")
        tr.eval(f"{_fmt(start)} \\bmod 2 = {start % 2}; {_fmt(target)} \\bmod 2 = {target % 2}")
        rel = "=" if reachable else "≠"
        tr.check(f"{start % 2} {rel} {target % 2} → {ans} ✓")
        tr.answer(ans)
        return self._problem(question=q, steps=tr.build(), answer=ans, stage=self.stage, problem_type="parity_reachability")

    def _domino_coloring_obstruction(self, rng: random.Random) -> Problem:
        black = rng.choice((0, 1, 2, 3, 9, 10, 30, 32))
        white = rng.choice((0, 1, 2, 3, 9, 10, 30, 32))
        possible = black == white
        ans = "possible" if possible else "not possible"
        diff = black - white
        q = _question(
            rng,
            (
                "A checkerboard region has {b} black and {w} white squares. Can dominoes tile it?",
                "Every domino covers one black and one white square. Is a region with {b} black and {w} white tileable?",
                "Using a coloring invariant, decide whether {b} black and {w} white squares admit a domino tiling.",
            ),
            b=_fmt(black),
            w=_fmt(white),
        )
        tr = Trace(q)
        tr.given(f"{_fmt(black)} black, {_fmt(white)} white, domino = 1B+1W")
        tr.goal("tileable?")
        tr.route("coloring_invariant")
        tr.inv("each domino: 1 black − 1 white → balance = 0")
        tr.eval(f"{_fmt(black)} − {_fmt(white)} = {_fmt(diff)}")
        rel = "=" if possible else "≠"
        tr.check(f"{_fmt(diff)} {rel} 0 → {ans} ✓")
        tr.answer(ans)
        return self._problem(question=q, steps=tr.build(), answer=ans, stage=self.stage, problem_type="domino_coloring_obstruction")

    def _checker_jump_color(self, rng: random.Random) -> Problem:
        start_x = rng.choice((0, 1, 2, 3, 9, 10))
        start_y = rng.choice((0, 1, 2, 3, 9, 10))
        delta = rng.choice((0, 1, 2, 3, 4, 5))
        target_x = start_x + delta
        target_y = start_y + rng.choice((delta, delta + 1))
        start_sum = start_x + start_y
        target_sum = target_x + target_y
        same_color = (start_sum - target_sum) % 2 == 0
        ans = "same color" if same_color else "opposite color"
        q = _question(
            rng,
            (
                "A checker at ({sx},{sy}) moves to ({tx},{ty}). Is the destination the same color or the opposite color?",
                "On a checkerboard, compare the colors of ({sx},{sy}) and ({tx},{ty}).",
                "Using the coordinate-sum parity invariant, relate the colors of ({sx},{sy}) and ({tx},{ty}).",
            ),
            sx=_fmt(start_x),
            sy=_fmt(start_y),
            tx=_fmt(target_x),
            ty=_fmt(target_y),
        )
        tr = Trace(q)
        tr.given(f"({_fmt(start_x)},{_fmt(start_y)})→({_fmt(target_x)},{_fmt(target_y)})")
        tr.goal("color relation?")
        tr.route("color_parity")
        tr.inv("color = (x+y) \\bmod 2")
        tr.eval(f"{_fmt(start_x)}+{_fmt(start_y)} = {_fmt(start_sum)}; {_fmt(target_x)}+{_fmt(target_y)} = {_fmt(target_sum)}")
        rel = "=" if same_color else "≠"
        tr.check(f"{start_sum % 2} {rel} {target_sum % 2} → {ans} ✓")
        tr.answer(ans)
        return self._problem(question=q, steps=tr.build(), answer=ans, stage=self.stage, problem_type="checker_jump_color")


# --------------------------------------------------------------------------
# 15.6 extremal principle (bound + attaining witness)
# --------------------------------------------------------------------------
@GeneratorRegistry.register("extremal_principle_15_6")
class ExtremalPrincipleGenerator(_Stage15Base):
    @property
    def stage(self) -> str:
        return "15.6"

    @property
    def problem_types(self) -> list[str]:
        return ["minimize_max_box_load", "turan_triangle_free_edges", "max_edges_bounded_degree"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = _choose_type(rng, problem_type, tuple(self.problem_types))
        return {
            "minimize_max_box_load": self._minimize_max_box_load,
            "turan_triangle_free_edges": self._turan_triangle_free_edges,
            "max_edges_bounded_degree": self._max_edges_bounded_degree,
        }[selected](rng)

    def _minimize_max_box_load(self, rng: random.Random) -> Problem:
        items = _choose_border(rng)
        boxes = rng.choice((1, 2, 3, 9, 10, 11, 99, 100))
        ans = math.ceil(items / boxes)
        q = _question(
            rng,
            (
                "Distribute {i} identical objects into {b} boxes. What is the smallest possible value of the largest box load?",
                "Placing {i} objects into {b} boxes, what is the minimum achievable maximum occupancy?",
                "Using an extremal balanced fill, minimize the largest load when {i} objects go into {b} boxes.",
            ),
            i=_fmt(items),
            b=_fmt(boxes),
        )
        t = Trace(q)
        t.given(f"{_fmt(items)} objects, {_fmt(boxes)} boxes")
        t.goal("min max load")
        t.route("extremal")
        t.rw(f"max load ≥ ⌈{_fmt(items)}/{_fmt(boxes)}⌉")
        t.eval(f"⌈{_fmt(items)}/{_fmt(boxes)}⌉ = {_fmt(ans)}")
        t.wit(f"balanced fill → max = {_fmt(ans)}")
        t.check(f"{_fmt(boxes)}·{_fmt(ans)} = {_fmt(boxes * ans)} ≥ {_fmt(items)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="minimize_max_box_load", numeric_answer=float(ans))

    def _turan_triangle_free_edges(self, rng: random.Random) -> Problem:
        n = rng.randint(0, TURAN_MAX_N)
        left = n // 2
        right = n - left
        ans = left * right
        q = _question(
            rng,
            (
                "What is the maximum number of edges in a triangle-free simple graph on {n} vertices?",
                "Using the balanced bipartite construction, bound the edges of a triangle-free graph on {n} vertices.",
                "Find the largest edge count avoiding triangles in a simple graph with {n} vertices.",
            ),
            n=_fmt(n),
        )
        t = Trace(q)
        t.given(f"{_fmt(n)} vertices, triangle-free simple")
        t.goal("max edges")
        t.use("mantel", f"E ≤ ⌊{_fmt(n)}²/4⌋")
        t.eval(f"{_fmt(n)}² = {_fmt(n * n)}; ⌊{_fmt(n * n)}/4⌋ = {_fmt(ans)}")
        t.wit(f"K({_fmt(left)},{_fmt(right)}): {_fmt(left)}·{_fmt(right)} = {_fmt(ans)}")
        t.check(f"{_fmt(left)}+{_fmt(right)} = {_fmt(n)} ✓; {_fmt(ans)} attained ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="turan_triangle_free_edges", numeric_answer=float(ans))

    def _max_edges_bounded_degree(self, rng: random.Random) -> Problem:
        vertices = rng.choice((1, 2, 3, 4, 5, 9, 10, 24))
        cap_pool = sorted({d for d in (0, 1, 2, 3, vertices - 1) if 0 <= d <= vertices - 1})
        degree_cap = rng.choice(cap_pool)
        vd = vertices * degree_cap
        ans = vd // 2
        q = _question(
            rng,
            (
                "What is the greatest number of edges a simple graph on {v} vertices can have if every degree is at most {d}?",
                "Maximize the edges of a simple graph on {v} vertices subject to maximum degree {d}.",
                "Using handshaking, bound the edges of a simple graph with {v} vertices and all degrees ≤ {d}.",
            ),
            v=_fmt(vertices),
            d=_fmt(degree_cap),
        )
        t = Trace(q)
        t.given(f"{_fmt(vertices)} vertices, degree ≤ {_fmt(degree_cap)}, simple")
        t.goal("max edges")
        t.use("handshake", f"2E = Σdeg ≤ {_fmt(vertices)}·{_fmt(degree_cap)} = {_fmt(vd)}")
        t.eval(f"⌊{_fmt(vd)}/2⌋ = {_fmt(ans)}")
        t.wit(f"near-regular fill → {_fmt(ans)} edges")
        t.check(f"2·{_fmt(ans)} ≤ {_fmt(vd)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="max_edges_bounded_degree", numeric_answer=float(ans))


# --------------------------------------------------------------------------
# 15.7 pigeonhole
# --------------------------------------------------------------------------
@GeneratorRegistry.register("pigeonhole_15_7")
class PigeonholeGenerator(_Stage15Base):
    @property
    def stage(self) -> str:
        return "15.7"

    @property
    def problem_types(self) -> list[str]:
        return ["some_box_at_least", "duplicate_residue", "force_box_at_least_k"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = _choose_type(rng, problem_type, tuple(self.problem_types))
        return {
            "some_box_at_least": self._some_box_at_least,
            "duplicate_residue": self._duplicate_residue,
            "force_box_at_least_k": self._force_box_at_least_k,
        }[selected](rng)

    def _some_box_at_least(self, rng: random.Random) -> Problem:
        items = _choose_border(rng)
        boxes = rng.choice((1, 2, 3, 9, 10, 11, 99, 100))
        ans = math.ceil(items / boxes)
        q = _question(
            rng,
            (
                "{i} objects are placed into {b} boxes. What load is guaranteed in some box?",
                "By the pigeonhole principle, what is the guaranteed fullest-box load for {i} objects in {b} boxes?",
                "Distributing {i} objects among {b} boxes, what number must some box reach?",
            ),
            i=_fmt(items),
            b=_fmt(boxes),
        )
        t = Trace(q)
        t.given(f"{_fmt(items)} objects, {_fmt(boxes)} boxes")
        t.goal("guaranteed load")
        t.route("pigeonhole")
        t.rw(f"some box ≥ ⌈{_fmt(items)}/{_fmt(boxes)}⌉")
        t.eval(f"⌈{_fmt(items)}/{_fmt(boxes)}⌉ = {_fmt(ans)}")
        t.wit(f"loads → max = {_fmt(ans)}")
        t.check(f"{_fmt(boxes)}·{_fmt(ans)} = {_fmt(boxes * ans)} ≥ {_fmt(items)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="some_box_at_least", numeric_answer=float(ans))

    def _duplicate_residue(self, rng: random.Random) -> Problem:
        modulus = rng.randint(1, DUPLICATE_RESIDUE_MAX_M)
        ans = modulus + 1
        upper = modulus - 1
        q = _question(
            rng,
            (
                "How many integers must you pick to guarantee two of them share a remainder modulo {m}?",
                "What is the fewest integers forcing a repeated residue modulo {m}?",
                "Using pigeonhole on residue classes, how many integers force a duplicate remainder mod {m}?",
            ),
            m=_fmt(modulus),
        )
        t = Trace(q)
        t.given(f"mod {_fmt(modulus)}, force duplicate residue")
        t.goal("min # integers")
        t.route("pigeonhole")
        t.rw(f"{_fmt(modulus)} residue classes → {_fmt(modulus)} boxes")
        t.eval(f"{_fmt(modulus)} + 1 = {_fmt(ans)}")
        t.wit(f"0..{_fmt(upper)} → {_fmt(modulus)} residues, no duplicate")
        t.check(f"{_fmt(ans)} objects, {_fmt(modulus)} boxes → ⌈{_fmt(ans)}/{_fmt(modulus)}⌉ = 2 ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="duplicate_residue", numeric_answer=float(ans))

    def _force_box_at_least_k(self, rng: random.Random) -> Problem:
        boxes = rng.choice((1, 2, 3, 9, 10))
        target = rng.choice((2, 3, 4, 5, 6))
        capacity = boxes * (target - 1)
        ans = capacity + 1
        q = _question(
            rng,
            (
                "With {b} boxes, how many objects force some box to hold at least {k}?",
                "How many objects guarantee that one of {b} boxes contains at least {k}?",
                "Using generalized pigeonhole, how many objects force a box among {b} to reach {k}?",
            ),
            b=_fmt(boxes),
            k=_fmt(target),
        )
        t = Trace(q)
        t.given(f"{_fmt(boxes)} boxes, force ≥ {_fmt(target)} in one")
        t.goal("min # objects")
        t.route("pigeonhole")
        t.rw(f"each box ≤ {_fmt(target)}−1 → total ≤ {_fmt(boxes)}·({_fmt(target)}−1) = {_fmt(capacity)}")
        t.eval(f"{_fmt(capacity)} + 1 = {_fmt(ans)}")
        t.wit(f"{_fmt(boxes)}×({_fmt(target)}−1) = {_fmt(capacity)} filled, all < {_fmt(target)}")
        t.check(f"{_fmt(ans)} = {_fmt(capacity)}+1 → some box ≥ {_fmt(target)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="force_box_at_least_k", numeric_answer=float(ans))


# --------------------------------------------------------------------------
# 15.8 graph interpretation
# --------------------------------------------------------------------------
@GeneratorRegistry.register("graph_interpretation_15_8")
class GraphInterpretationGenerator(_Stage15Base):
    @property
    def stage(self) -> str:
        return "15.8"

    @property
    def problem_types(self) -> list[str]:
        return ["complete_graph_edges", "tree_edges", "tree_colorings", "perfect_matchings"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = _choose_type(rng, problem_type, tuple(self.problem_types))
        return {
            "complete_graph_edges": self._complete_graph_edges,
            "tree_edges": self._tree_edges,
            "tree_colorings": self._tree_colorings,
            "perfect_matchings": self._perfect_matchings,
        }[selected](rng)

    def _complete_graph_edges(self, rng: random.Random) -> Problem:
        # the edge cases 0, 1, 2 (no game, a lone player, one game) stay at one draw in ten
        n = rng.randint(0, 2) if rng.random() < 0.1 else rng.randint(3, COMPLETE_GRAPH_MAX_N)
        prod = n * (n - 1)
        ans = prod // 2
        q = _question(
            rng,
            (
                "In a round-robin tournament with {n} players, how many games are played?",
                "How many unordered pairs can be formed from {n} people?",
                "Interpreting pairwise meetings as edges, how many edges does the complete graph on {n} vertices have?",
            ),
            n=_fmt(n),
        )
        t = Trace(q)
        t.given(f"{_fmt(n)} players, 1 game per pair")
        t.goal("# games")
        t.use("model", f"games = C({_fmt(n)},2)")
        t.eval(f"{_fmt(n)}·{_fmt(n - 1)}/2 = {_fmt(prod)}/2 = {_fmt(ans)}")
        t.check(f"Σdeg = {_fmt(n)}·{_fmt(n - 1)} = {_fmt(prod)} = 2·{_fmt(ans)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="complete_graph_edges", numeric_answer=float(ans))

    def _tree_edges(self, rng: random.Random) -> Problem:
        n = rng.choice((1, 2, 3, 9, 10, 11, 99, 100, 1_000, rng.randint(1, 40)))
        ans = n - 1
        q = _question(
            rng,
            (
                "How many edges does a tree with {n} vertices have?",
                "A connected acyclic graph has {n} vertices. How many edges does it have?",
                "Interpreting the parent relation, how many edges are forced by tree structure on {n} vertices?",
            ),
            n=_fmt(n),
        )
        t = Trace(q)
        t.given(f"tree, {_fmt(n)} vertices")
        t.goal("# edges")
        t.use("rooted", f"nonroot vertices = {_fmt(n)}−1")
        t.eval(f"{_fmt(n)} − 1 = {_fmt(ans)}")
        t.check(f"edges = vertices − 1 = {_fmt(ans)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="tree_edges", numeric_answer=float(ans))

    def _tree_colorings(self, rng: random.Random) -> Problem:
        vertices = rng.choice((1, 2, 3, 4, 5, 6))
        colors = rng.choice((1, 2, 3, 4, 5, 6))
        ans = colors * ((colors - 1) ** (vertices - 1))
        q = _question(
            rng,
            (
                "How many proper colorings does a tree with {v} vertices have using {c} colors?",
                "Count the proper {c}-colorings of a tree on {v} vertices.",
                "Rooting the tree, how many proper colorings of {v} vertices use {c} colors?",
            ),
            v=_fmt(vertices),
            c=_fmt(colors),
        )
        t = Trace(q)
        t.given(f"tree, {_fmt(vertices)} vertices, {_fmt(colors)} colors")
        t.goal("# proper colorings")
        t.route("root_count")
        t.rw(f"root {_fmt(colors)}; per edge {_fmt(colors - 1)} → {_fmt(colors)}·{_fmt(colors - 1)}^{_fmt(vertices - 1)}")
        t.eval(f"{_fmt(colors)}·{_fmt(colors - 1)}^{_fmt(vertices - 1)} = {_fmt(ans)}")
        t.check(f"2-vertex: {_fmt(colors)}·{_fmt(colors - 1)} = {_fmt(colors * (colors - 1))}; total = {_fmt(ans)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="tree_colorings", numeric_answer=float(ans))

    def _perfect_matchings(self, rng: random.Random) -> Problem:
        pairs = rng.randint(0, MATCHING_MAX_PAIRS)
        vertices = 2 * pairs
        denom = (2 ** pairs) * math.factorial(pairs)
        ans = math.factorial(vertices) // denom
        double_fact = 1
        for odd in range(1, vertices, 2):
            double_fact *= odd
        q = _question(
            rng,
            (
                "How many perfect matchings are there on {v} labelled vertices?",
                "Count the ways to split {v} labelled points into unordered pairs.",
                "Interpreting pairings as perfect matchings, how many are there on {v} labelled vertices?",
            ),
            v=_fmt(vertices),
        )
        t = Trace(q)
        t.given(f"{_fmt(vertices)} vertices, split into pairs")
        t.goal("# perfect matchings")
        t.use("quotient", f"M = {_fmt(vertices)}!/(2^{_fmt(pairs)}·{_fmt(pairs)}!)")
        t.eval(f"{_fmt(math.factorial(vertices))}/{_fmt(denom)} = {_fmt(ans)}")
        t.check(f"({_fmt(vertices)}−1)!! = {_fmt(double_fact)} = {_fmt(ans)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="perfect_matchings", numeric_answer=float(ans))


# --------------------------------------------------------------------------
# 15.9 inclusion-exclusion audit
# --------------------------------------------------------------------------
_COPRIME_TRIPLES = (
    (2, 3, 5),
    (2, 3, 7),
    (3, 4, 5),
    (2, 5, 7),
    (3, 5, 7),
    (4, 5, 7),
    (2, 3, 11),
    (2, 5, 9),
)


@GeneratorRegistry.register("inclusion_exclusion_audit_15_9")
class InclusionExclusionAuditGenerator(_Stage15Base):
    @property
    def stage(self) -> str:
        return "15.9"

    @property
    def problem_types(self) -> list[str]:
        return ["three_divisibility_sets", "derangements_inclusion_exclusion", "rook_forbidden_diagonal"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = _choose_type(rng, problem_type, tuple(self.problem_types))
        return {
            "three_divisibility_sets": self._three_divisibility_sets,
            "derangements_inclusion_exclusion": self._derangements_inclusion_exclusion,
            "rook_forbidden_diagonal": self._rook_forbidden_diagonal,
        }[selected](rng)

    def _three_divisibility_sets(self, rng: random.Random) -> Problem:
        a, b, c = rng.choice(_COPRIME_TRIPLES)
        product = a * b * c
        multiplier = rng.randint(0, max(1, 1000 // product))
        n = product * multiplier
        singles = n // a + n // b + n // c
        pairs = n // (a * b) + n // (a * c) + n // (b * c)
        triple = n // product
        ans = singles - pairs + triple
        coprime = n * (a - 1) * (b - 1) * (c - 1) // product
        q = _question(
            rng,
            (
                "How many integers from 1 to {n} are divisible by {a}, {b}, or {c}?",
                "By inclusion-exclusion, count the integers from 1 to {n} divisible by at least one of {a}, {b}, {c}.",
                "Count the union of the multiples of {a}, {b}, and {c} among the integers 1 to {n}.",
            ),
            n=_fmt(n),
            a=_fmt(a),
            b=_fmt(b),
            c=_fmt(c),
        )
        t = Trace(q)
        t.given(f"1 to {_fmt(n)}, divisors {_fmt(a)},{_fmt(b)},{_fmt(c)}")
        t.goal("|A∪B∪C|")
        t.route("inclusion_exclusion")
        t.eval(f"singles: {_fmt(n // a)}+{_fmt(n // b)}+{_fmt(n // c)} = {_fmt(singles)}")
        t.eval(f"pairs: {_fmt(n // (a * b))}+{_fmt(n // (a * c))}+{_fmt(n // (b * c))} = {_fmt(pairs)}")
        t.eval(f"triple: ⌊{_fmt(n)}/{_fmt(product)}⌋ = {_fmt(triple)}")
        t.eval(f"{_fmt(singles)} − {_fmt(pairs)} + {_fmt(triple)} = {_fmt(ans)}")
        t.check(f"coprime = {_fmt(n)}·{_fmt(a - 1)}·{_fmt(b - 1)}·{_fmt(c - 1)}/{_fmt(product)} = {_fmt(coprime)}; {_fmt(n)}−{_fmt(coprime)} = {_fmt(ans)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="three_divisibility_sets", numeric_answer=float(ans))

    def _derangements_inclusion_exclusion(self, rng: random.Random) -> Problem:
        n = rng.randint(0, DERANGEMENT_IE_MAX_N)
        ans = _derangements(n)
        terms = "".join(
            f"{'−' if k % 2 else ('+' if k else '')}{_fmt(math.comb(n, k) * math.factorial(n - k))}"
            for k in range(n + 1)
        )
        recur = n * _derangements(n - 1) + (-1) ** n if n >= 1 else 1
        q = _question(
            rng,
            (
                "How many derangements are there of {n} labelled objects?",
                "By inclusion-exclusion, count the permutations of {n} objects with no fixed point.",
                "How many ways can {n} people each receive a hat so that nobody gets their own?",
            ),
            n=_fmt(n),
        )
        t = Trace(q)
        t.given(f"{_fmt(n)} objects, no fixed point")
        t.goal(f"D_{_fmt(n)}")
        t.use("IE", f"Dₙ = Σₖ(−1)ᵏ·C({_fmt(n)},k)·({_fmt(n)}−k)!")
        t.eval(f"{terms.lstrip('+')} = {_fmt(ans)}")
        t.check(f"Dₙ = {_fmt(n)}·D_{_fmt(n - 1)}+(−1)^{_fmt(n)} = {_fmt(recur)} = {_fmt(ans)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="derangements_inclusion_exclusion", numeric_answer=float(ans))

    def _rook_forbidden_diagonal(self, rng: random.Random) -> Problem:
        n = rng.choice((1, 2, 3, 4, 5, 6, 7))
        forbidden = rng.randint(0, n)
        ans = sum(((-1) ** k) * math.comb(forbidden, k) * math.factorial(n - k) for k in range(forbidden + 1))
        terms = "".join(
            f"{'−' if k % 2 else ('+' if k else '')}{_fmt(math.comb(forbidden, k) * math.factorial(n - k))}"
            for k in range(forbidden + 1)
        )
        q = _question(
            rng,
            (
                "How many permutations of {n} positions avoid all {f} forbidden diagonal cells?",
                "Place {n} non-attacking rooks on an {n}×{n} board avoiding {f} forbidden diagonal cells. How many placements?",
                "By rook inclusion-exclusion, count the bijections on {n} elements avoiding {f} prescribed diagonal positions.",
            ),
            n=_fmt(n),
            f=_fmt(forbidden),
        )
        t = Trace(q)
        t.given(f"{_fmt(n)} positions, {_fmt(forbidden)} forbidden diagonal")
        t.goal("# placements")
        t.use("rook_IE", f"placements = Σₖ(−1)ᵏ·C({_fmt(forbidden)},k)·({_fmt(n)}−k)!")
        t.eval(f"{terms.lstrip('+')} = {_fmt(ans)}")
        t.check(f"rook_sum = {_fmt(ans)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="rook_forbidden_diagonal", numeric_answer=float(ans))
