"""verified_goal ops for stages 74 (discrete math/algorithms) and 75
(automata, languages, boolean structure).

Recompute specs: PLAN §3.4/§3.5. Every ledger is replayed in full — a wrong
intermediate BFS frontier, DP cell, or DFA step refutes even when the final
answer happens to be right. Integer/Fraction arithmetic only; size caps keep
the exhaustive checks exhaustive.
"""

from __future__ import annotations

import heapq
from fractions import Fraction
from itertools import product as iter_product
from typing import Any

from olympiad_data.certification.oracles._ops_util import (
    OpFn,
    as_bool,
    as_int,
    as_str,
    poly,
    poly_degree,
    poly_eval,
    rat,
    require,
)

_MAX_REPLAY = 12
_MAX_GRAPH_EDGES = 64
_MAX_DP_TARGET = 500
_MAX_DP_STRING = 12
_MAX_WORD = 64
_MAX_GATES = 8
_MAX_CNF_VARS = 4
_MAX_BIGO_WINDOW = 50


def _vertex(value: Any, label: str) -> Any:
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        raise ValueError(f"{label} must be an int or string vertex id, got {value!r}")
    return value


def _edge_list(value: Any, label: str, *, arity: int) -> list[list[Any]]:
    if not isinstance(value, list) or len(value) > _MAX_GRAPH_EDGES:
        raise ValueError(f"{label} must be a list of at most {_MAX_GRAPH_EDGES} edges")
    edges = []
    for index, edge in enumerate(value):
        if not isinstance(edge, list) or len(edge) != arity:
            raise ValueError(f"{label}[{index}] must have {arity} entries, got {edge!r}")
        edges.append(edge)
    return edges


# ---------------------------------------------------------------------------
# Stage 74 — discrete math and algorithms
# ---------------------------------------------------------------------------


def _induction_affine_recurrence(check: dict[str, Any]) -> None:
    """x_(n+1) = a*x_n + b vs closed form A*a^n + B (A + B*n when a = 1).

    Constants are recomputed (B = b/(1-a), A = x0 - B) and the recurrence is
    replayed against the closed form for n = 0..replay."""

    a = rat(check.get("a"), "a")
    b = rat(check.get("b"), "b")
    x0 = rat(check.get("x0"), "x0")
    closed_a = rat(check.get("closed_A"), "closed_A")
    closed_b = rat(check.get("closed_B"), "closed_B")
    base_n = as_int(check.get("base_n"), "base_n")
    replay = as_int(check.get("replay"), "replay")
    require(base_n == 0, "affine recurrence base case is n=0")
    require(1 <= replay <= _MAX_REPLAY, f"replay must be in 1..{_MAX_REPLAY}")
    if a == 1:
        expected_a, expected_b = x0, b
        closed = lambda n: expected_a + expected_b * n  # noqa: E731
    else:
        expected_b = b / (1 - a)
        expected_a = x0 - expected_b
        closed = lambda n: expected_a * a**n + expected_b  # noqa: E731
    require(closed_a == expected_a, f"closed_A = {closed_a} != recomputed {expected_a}")
    require(closed_b == expected_b, f"closed_B = {closed_b} != recomputed {expected_b}")
    state = x0
    for n in range(replay + 1):
        require(closed(n) == state, f"closed form disagrees with the recurrence at n={n}")
        state = a * state + b


def _bfs_adjacency(edges: list[list[Any]], directed: bool) -> dict[Any, set[Any]]:
    adjacency: dict[Any, set[Any]] = {}
    for edge in edges:
        u = _vertex(edge[0], "edge endpoint")
        v = _vertex(edge[1], "edge endpoint")
        adjacency.setdefault(u, set()).add(v)
        adjacency.setdefault(v, set())
        if not directed:
            adjacency[v].add(u)
    return adjacency


def _bfs_frontiers(check: dict[str, Any]) -> None:
    """Full BFS frontier-list replay; reachable set is the frontier union."""

    edges = _edge_list(check.get("edges"), "edges", arity=2)
    start = _vertex(check.get("start"), "start")
    directed = as_bool(check.get("directed", False), "directed")
    adjacency = _bfs_adjacency(edges, directed)
    adjacency.setdefault(start, set())
    declared = check.get("frontiers")
    if not isinstance(declared, list) or not declared:
        raise ValueError("frontiers must be a nonempty list of vertex lists")
    computed: list[set[Any]] = [{start}]
    visited = {start}
    while True:
        nxt = {w for u in computed[-1] for w in adjacency.get(u, ())} - visited
        if not nxt:
            break
        visited |= nxt
        computed.append(nxt)
    require(
        len(declared) == len(computed),
        f"declared {len(declared)} frontiers, BFS produces {len(computed)}",
    )
    for index, frontier in enumerate(declared):
        if not isinstance(frontier, list) or len(set(map(str, frontier))) != len(frontier):
            raise ValueError(f"frontiers[{index}] must be a duplicate-free list")
        require(
            set(frontier) == computed[index],
            f"frontiers[{index}] = {frontier} != recomputed {sorted(computed[index], key=str)}",
        )
    reachable = check.get("reachable")
    if not isinstance(reachable, list):
        raise ValueError("reachable must be a list")
    require(set(reachable) == visited, f"reachable set mismatch: recomputed {sorted(visited, key=str)}")


def _topo_order(check: dict[str, Any]) -> None:
    """Accept form: order is a permutation respecting every edge. Reject form:
    a concrete directed cycle (which proves no topological order exists)."""

    edges = _edge_list(check.get("edges"), "edges", arity=2)
    has_order = "order" in check
    has_cycle = "cycle" in check
    require(has_order != has_cycle, "exactly one of order/cycle must be declared")
    vertices = {_vertex(e[0], "edge") for e in edges} | {_vertex(e[1], "edge") for e in edges}
    if has_order:
        order = check.get("order")
        if not isinstance(order, list):
            raise ValueError("order must be a list")
        require(len(set(map(str, order))) == len(order), "order contains duplicates")
        require(set(order) == vertices, "order is not a permutation of the graph's vertices")
        position = {vertex: index for index, vertex in enumerate(order)}
        for u, v in edges:
            require(position[u] < position[v], f"edge ({u},{v}) violates the declared order")
        return
    cycle = check.get("cycle")
    if not isinstance(cycle, list) or not cycle:
        raise ValueError("cycle must be a nonempty vertex list")
    require(len(set(map(str, cycle))) == len(cycle), "cycle vertices must be distinct")
    edge_set = {(u, v) for u, v in edges}
    for index, u in enumerate(cycle):
        v = cycle[(index + 1) % len(cycle)]
        require((u, v) in edge_set, f"cycle step ({u},{v}) is not an edge")


def _dijkstra_table(check: dict[str, Any]) -> None:
    """Full shortest-path distance replay; unreachable vertices are "inf"."""

    edges = _edge_list(check.get("edges_w"), "edges_w", arity=3)
    source = _vertex(check.get("source"), "source")
    directed = as_bool(check.get("directed", False), "directed")
    adjacency: dict[Any, list[tuple[Any, int]]] = {}
    for u, v, w in edges:
        weight = as_int(w, "edge weight")
        require(weight >= 0, f"negative weight {weight} breaks the Dijkstra contract")
        adjacency.setdefault(_vertex(u, "edge"), []).append((_vertex(v, "edge"), weight))
        adjacency.setdefault(v, [])
        if not directed:
            adjacency[v].append((u, weight))
    adjacency.setdefault(source, [])
    dist: dict[Any, int] = {source: 0}
    heap: list[tuple[int, str, Any]] = [(0, str(source), source)]
    while heap:
        d, _, u = heapq.heappop(heap)
        if d > dist.get(u, d + 1):
            continue
        for v, w in adjacency.get(u, ()):
            candidate = d + w
            if candidate < dist.get(v, candidate + 1):
                dist[v] = candidate
                heapq.heappush(heap, (candidate, str(v), v))
    declared = _edge_list(check.get("dists"), "dists", arity=2)
    require(
        {_vertex(v, "dists vertex") for v, _ in declared} == set(adjacency),
        "dists must cover exactly the graph's vertices",
    )
    for v, d in declared:
        if d == "inf":
            require(v not in dist, f"vertex {v} declared unreachable but dist={dist.get(v)}")
        else:
            require(
                dist.get(v) == as_int(d, "dist"),
                f"dist({v}) = {dist.get(v, 'inf')}, payload claims {d}",
            )


class _UnionFind:
    def __init__(self) -> None:
        self.parent: dict[Any, Any] = {}

    def find(self, x: Any) -> Any:
        self.parent.setdefault(x, x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, x: Any, y: Any) -> bool:
        rx, ry = self.find(x), self.find(y)
        if rx == ry:
            return False
        self.parent[rx] = ry
        return True


def _kruskal_total(edges: list[list[Any]], vertices: set[Any]) -> int | None:
    forest = _UnionFind()
    total = 0
    used = 0
    for u, v, w in sorted(edges, key=lambda e: (e[2], str(e[0]), str(e[1]))):
        if forest.union(u, v):
            total += w
            used += 1
    if used != len(vertices) - 1:
        return None
    return total


def _mst_weight(check: dict[str, Any]) -> None:
    """Declared tree must be spanning + acyclic with the declared total, and
    the total must equal the Kruskal-recomputed minimum. The optional
    cut/cycle rejection witness is replayed edge-by-edge."""

    edges = _edge_list(check.get("edges_w"), "edges_w", arity=3)
    for edge in edges:
        as_int(edge[2], "edge weight")
    vertices = {e[0] for e in edges} | {e[1] for e in edges}
    tree = _edge_list(check.get("tree"), "tree", arity=3)
    pool = [tuple(edge) for edge in edges]
    for index, edge in enumerate(tree):
        key = tuple(edge)
        require(key in pool, f"tree[{index}] = {edge} is not a graph edge")
        pool.remove(key)
    require(len(tree) == len(vertices) - 1, "tree must have |V|-1 edges")
    forest = _UnionFind()
    for u, v, _ in tree:
        require(forest.union(u, v), f"tree edge ({u},{v}) closes a cycle")
    total = as_int(check.get("total"), "total")
    require(total == sum(edge[2] for edge in tree), "total does not match the tree's weight")
    minimum = _kruskal_total(edges, vertices)
    require(minimum is not None, "graph is disconnected; no spanning tree exists")
    require(total == minimum, f"declared total {total} != minimum spanning weight {minimum}")
    if "rejected_edge" in check:
        rejected = check.get("rejected_edge")
        if not isinstance(rejected, list) or len(rejected) != 3:
            raise ValueError("rejected_edge must be a [u, v, w] triple")
        require(tuple(rejected) in {tuple(e) for e in edges}, "rejected_edge is not a graph edge")
        cycle = check.get("cycle")
        if not isinstance(cycle, list) or len(cycle) < 3:
            raise ValueError("cycle must list at least three vertices")
        require(len(set(map(str, cycle))) == len(cycle), "cycle vertices must be distinct")
        undirected = {frozenset((u, v)): w for u, v, w in (tuple(e) for e in tree)}
        undirected[frozenset((rejected[0], rejected[1]))] = rejected[2]
        cycle_weights = []
        saw_rejected = False
        for index, u in enumerate(cycle):
            v = cycle[(index + 1) % len(cycle)]
            key = frozenset((u, v))
            require(key in undirected, f"cycle step ({u},{v}) is not in tree + rejected_edge")
            cycle_weights.append(undirected[key])
            if key == frozenset((rejected[0], rejected[1])):
                saw_rejected = True
        require(saw_rejected, "cycle does not traverse the rejected edge")
        require(
            rejected[2] >= max(cycle_weights),
            "rejected edge is not a maximum-weight edge of its cycle",
        )


def _dp_table_1d(check: dict[str, Any]) -> None:
    """coin_min / knapsack01: replay the recurrence and compare the whole
    table — a wrong intermediate cell refutes even when opt is right."""

    kind = as_str(check.get("kind"), "kind")
    table = check.get("table")
    if not isinstance(table, list):
        raise ValueError("table must be a list")
    if kind == "coin_min":
        coins = [as_int(c, "coin") for c in check.get("coins", [])]
        require(bool(coins) and all(c > 0 for c in coins), "coins must be positive ints")
        target = as_int(check.get("target"), "target")
        require(0 <= target <= _MAX_DP_TARGET, f"target must be in 0..{_MAX_DP_TARGET}")
        dp: list[int | None] = [None] * (target + 1)
        dp[0] = 0
        for amount in range(1, target + 1):
            best = None
            for coin in coins:
                if coin <= amount and dp[amount - coin] is not None:
                    candidate = dp[amount - coin] + 1
                    best = candidate if best is None or candidate < best else best
            dp[amount] = best
        expected = ["inf" if cell is None else cell for cell in dp]
        require(table == expected, f"coin_min table mismatch: recomputed {expected}")
        opt = check.get("opt")
        require(opt == expected[target], f"opt = {opt!r} != dp[target] = {expected[target]!r}")
        return
    if kind == "knapsack01":
        items = _edge_list(check.get("items"), "items", arity=2)
        capacity = as_int(check.get("capacity"), "capacity")
        require(0 <= capacity <= _MAX_DP_TARGET, f"capacity must be in 0..{_MAX_DP_TARGET}")
        dp2 = [0] * (capacity + 1)
        for w, v in items:
            weight = as_int(w, "item weight")
            value = as_int(v, "item value")
            require(weight > 0 and value >= 0, "items need positive weight, nonnegative value")
            for cap in range(capacity, weight - 1, -1):
                dp2[cap] = max(dp2[cap], dp2[cap - weight] + value)
        require(table == dp2, f"knapsack01 table mismatch: recomputed {dp2}")
        require(check.get("opt") == dp2[capacity], f"opt != dp[capacity] = {dp2[capacity]}")
        return
    raise ValueError(f"unsupported dp_table_1d kind {kind!r}")


def _dp_table_2d(check: dict[str, Any]) -> None:
    """edit / lcs / grid_paths full-table replays (PLAN §3.4)."""

    kind = as_str(check.get("kind"), "kind")
    table = check.get("table")
    if not isinstance(table, list):
        raise ValueError("table must be a list of rows")
    if kind in {"edit", "lcs"}:
        s = as_str(check.get("s"), "s")
        t = as_str(check.get("t"), "t")
        require(len(s) <= _MAX_DP_STRING and len(t) <= _MAX_DP_STRING, "strings too long")
        rows, cols = len(s) + 1, len(t) + 1
        dp = [[0] * cols for _ in range(rows)]
        for i in range(rows):
            for j in range(cols):
                if kind == "edit":
                    if i == 0 or j == 0:
                        dp[i][j] = i + j
                    elif s[i - 1] == t[j - 1]:
                        dp[i][j] = dp[i - 1][j - 1]
                    else:
                        dp[i][j] = 1 + min(dp[i - 1][j - 1], dp[i - 1][j], dp[i][j - 1])
                elif i and j:
                    if s[i - 1] == t[j - 1]:
                        dp[i][j] = dp[i - 1][j - 1] + 1
                    else:
                        dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
        require(table == dp, f"{kind} table mismatch: recomputed {dp}")
        require(check.get("opt") == dp[-1][-1], f"opt != dp[-1][-1] = {dp[-1][-1]}")
        return
    if kind == "grid_paths":
        rows = as_int(check.get("rows"), "rows")
        cols = as_int(check.get("cols"), "cols")
        require(1 <= rows <= _MAX_DP_STRING and 1 <= cols <= _MAX_DP_STRING, "grid too large")
        blocked = {(r, c) for r, c in _edge_list(check.get("blocked", []), "blocked", arity=2)}
        dp = [[0] * cols for _ in range(rows)]
        for r in range(rows):
            for c in range(cols):
                if (r, c) in blocked:
                    continue
                if r == 0 and c == 0:
                    dp[r][c] = 1
                else:
                    dp[r][c] = (dp[r - 1][c] if r else 0) + (dp[r][c - 1] if c else 0)
        require(table == dp, f"grid_paths table mismatch: recomputed {dp}")
        require(check.get("opt") == dp[-1][-1], f"opt != dp[-1][-1] = {dp[-1][-1]}")
        return
    raise ValueError(f"unsupported dp_table_2d kind {kind!r}")


def _char_root_recurrence(check: dict[str, Any]) -> None:
    """x_(n+2) = c1*x_(n+1) + c2*x_n: roots solve r^2 = c1*r + c2, constants
    come from the initial conditions, and the recurrence replays n <= 6."""

    c1 = rat(check.get("c1"), "c1")
    c2 = rat(check.get("c2"), "c2")
    roots_raw = check.get("roots")
    if not isinstance(roots_raw, list) or len(roots_raw) != 2:
        raise ValueError("roots must be [r1, r2]")
    r1 = rat(roots_raw[0], "roots[0]")
    r2 = rat(roots_raw[1], "roots[1]")
    for root in (r1, r2):
        require(root * root == c1 * root + c2, f"{root} does not solve r^2 = c1*r + c2")
    coeff_a = rat(check.get("A"), "A")
    coeff_b = rat(check.get("B"), "B")
    x0 = rat(check.get("x0"), "x0")
    x1 = rat(check.get("x1"), "x1")
    replay = as_int(check.get("replay"), "replay")
    require(1 <= replay <= 6, "replay must be in 1..6")
    repeated = as_bool(check.get("repeated", False), "repeated")
    if repeated:
        require(r1 == r2, "repeated=true needs equal roots")
        require(c1 * c1 + 4 * c2 == 0, "repeated root needs zero discriminant")
        closed = lambda n: (coeff_a + coeff_b * n) * r1**n  # noqa: E731
    else:
        require(r1 != r2, "distinct-root form needs r1 != r2")
        closed = lambda n: coeff_a * r1**n + coeff_b * r2**n  # noqa: E731
    require(closed(0) == x0, f"closed(0) = {closed(0)} != x0 = {x0}")
    require(closed(1) == x1, f"closed(1) = {closed(1)} != x1 = {x1}")
    prev, curr = x0, x1
    for n in range(2, replay + 2):
        prev, curr = curr, c1 * curr + c2 * prev
        require(closed(n) == curr, f"closed form disagrees with the recurrence at n={n}")


def _big_o_witness(check: dict[str, Any]) -> None:
    """Accept: p(n) <= c*n^bound_deg on [n0, replay_to], c >= sum|coeffs| and
    bound_deg >= deg(p) (which together prove the bound for all n >= 1).
    Reject: deg(p) > bound_deg.

    `bound_deg` is the exponent the QUESTION states, and it is verified rather
    than assumed because 74.9 states it in both lanes (D-16): the rejecting lane
    used to carry a bare `lhs_deg`/`rhs_deg` pair with no polynomial, which made
    the two lanes distinguishable on sight. That older payload shape is still
    accepted -- `tests/certification/test_stage74_75_discrete_verified_goal.py`
    exercises it directly -- but a payload carrying `poly` has its degree
    RECOMPUTED from the coefficients rather than read off a declared field.
    """

    if check.get("is_bigO") is False:
        if check.get("poly") is not None:
            lhs_deg = poly_degree(poly(check.get("poly"), "poly"))
            rhs_deg = as_int(check.get("bound_deg"), "bound_deg")
        else:
            lhs_deg = as_int(check.get("lhs_deg"), "lhs_deg")
            rhs_deg = as_int(check.get("rhs_deg"), "rhs_deg")
        require(lhs_deg > rhs_deg, "is_bigO=false needs lhs_deg > rhs_deg")
        return
    coeffs = poly(check.get("poly"), "poly")
    c = rat(check.get("c"), "c")
    n0 = as_int(check.get("n0"), "n0")
    replay_to = as_int(check.get("replay_to"), "replay_to")
    require(n0 >= 1, "n0 must be at least 1")
    require(n0 <= replay_to <= n0 + _MAX_BIGO_WINDOW, "replay window out of range")
    degree = poly_degree(coeffs)
    bound_deg = degree if check.get("bound_deg") is None else as_int(
        check.get("bound_deg"), "bound_deg"
    )
    require(
        bound_deg >= degree,
        f"bound_deg {bound_deg} < deg(p) {degree}: no constant witnesses this bound",
    )
    require(
        c >= sum(abs(coefficient) for coefficient in coeffs),
        "c < sum|coeffs|: witness does not prove the bound for all n >= 1",
    )
    for n in range(n0, replay_to + 1):
        require(
            poly_eval(coeffs, Fraction(n)) <= c * Fraction(n) ** bound_deg,
            f"p({n}) exceeds c*n^{bound_deg}",
        )


# ---------------------------------------------------------------------------
# Stage 75 — automata, languages, boolean structure
# ---------------------------------------------------------------------------


def _dfa_delta(value: Any, states: set[Any]) -> dict[tuple[Any, str], Any]:
    transitions: dict[tuple[Any, str], Any] = {}
    for index, row in enumerate(_edge_list(value, "delta", arity=3)):
        state, symbol, target = row
        require(state in states and target in states, f"delta[{index}] references unknown states")
        key = (state, as_str(symbol, "delta symbol"))
        if key in transitions and transitions[key] != target:
            raise ValueError(f"delta is nondeterministic at {key}")
        transitions[key] = target
    return transitions


def _dfa_run(check: dict[str, Any]) -> None:
    """Transition-ledger replay; the missing-symbol form verifies that the
    run genuinely gets stuck at the declared index."""

    states_raw = check.get("states")
    if not isinstance(states_raw, list) or not states_raw:
        raise ValueError("states must be a nonempty list")
    states = set(states_raw)
    start = check.get("start")
    require(start in states, "start state unknown")
    accept_raw = check.get("accept")
    if not isinstance(accept_raw, list):
        raise ValueError("accept must be a list")
    accept = set(accept_raw)
    require(accept <= states, "accept states unknown")
    transitions = _dfa_delta(check.get("delta"), states)
    word = as_str(check.get("word"), "word")
    require(len(word) <= _MAX_WORD, "word too long")
    path = check.get("path")
    if not isinstance(path, list) or not path:
        raise ValueError("path must be a nonempty state list")
    require(path[0] == start, "path must start at the start state")
    if "invalid_symbol" in check:
        witness = check.get("invalid_symbol")
        if not isinstance(witness, dict):
            raise ValueError("invalid_symbol must be an object")
        index = as_int(witness.get("index"), "invalid_symbol.index")
        require(0 <= index < len(word), "invalid_symbol.index out of range")
        require(len(path) == index + 1, "path must stop exactly at the stuck step")
        for step in range(index):
            require(path[step + 1] == transitions.get((path[step], word[step])), f"path breaks at step {step}")
        require(
            (path[index], word[index]) not in transitions,
            "declared stuck step actually has a transition",
        )
        if "symbol" in witness:
            require(witness.get("symbol") == word[index], "invalid_symbol.symbol mismatch")
        return
    require(len(path) == len(word) + 1, "path length must be len(word) + 1")
    for step, symbol in enumerate(word):
        expected = transitions.get((path[step], symbol))
        require(expected is not None, f"missing transition at step {step}; use the invalid_symbol form")
        require(path[step + 1] == expected, f"path breaks at step {step}")
    accepted = as_bool(check.get("accepted"), "accepted")
    require(
        (path[-1] in accept) is accepted,
        f"final state {path[-1]!r} acceptance is {path[-1] in accept}",
    )


def _nfa_subset_step(check: dict[str, Any]) -> None:
    """Subset-construction transitions: next = union of delta over the subset."""

    delta_rows = _edge_list(check.get("delta"), "delta", arity=3)
    moves: dict[tuple[Any, str], set[Any]] = {}
    for state, symbol, target in delta_rows:
        moves.setdefault((state, as_str(symbol, "delta symbol")), set()).add(target)
    subsets_raw = check.get("subsets")
    if not isinstance(subsets_raw, list):
        raise ValueError("subsets must be a list of state lists")
    table = [frozenset(subset) for subset in subsets_raw if isinstance(subset, list)]
    require(len(table) == len(subsets_raw), "each subset must be a list")
    transitions = _edge_list(check.get("transitions"), "transitions", arity=3)
    require(bool(transitions), "transitions must be nonempty")
    for index, (subset, symbol, target) in enumerate(transitions):
        if not isinstance(subset, list) or not isinstance(target, list):
            raise ValueError(f"transitions[{index}] subset/target must be lists")
        source = frozenset(subset)
        require(source in table and frozenset(target) in table, f"transitions[{index}] uses an undeclared subset")
        computed = set()
        for state in source:
            computed |= moves.get((state, as_str(symbol, "transition symbol")), set())
        require(
            frozenset(target) == frozenset(computed),
            f"transitions[{index}]: recomputed subset {sorted(computed, key=str)}",
        )


def _regex_lite_accept(check: dict[str, Any]) -> None:
    """Closed-family regex predicates (the family, not a parser, is the contract)."""

    kind = as_str(check.get("kind"), "kind")
    word = as_str(check.get("word"), "word")
    require(len(word) <= _MAX_WORD, "word too long")
    accepted = as_bool(check.get("accepted"), "accepted")
    if kind == "first_symbol":
        symbol = as_str(check.get("symbol"), "symbol")
        require(len(symbol) == 1, "symbol must be a single character")
        actual = bool(word) and word[0] == symbol
    elif kind == "suffix":
        suffix = as_str(check.get("suffix"), "suffix")
        require(bool(suffix), "suffix must be nonempty")
        actual = word.endswith(suffix)
    elif kind == "star_pair":
        pair = as_str(check.get("pair"), "pair")
        require(bool(pair), "pair must be nonempty")
        actual = len(word) % len(pair) == 0 and word == pair * (len(word) // len(pair))
    else:
        raise ValueError(f"unsupported regex_lite_accept kind {kind!r}")
    require(actual is accepted, f"acceptance is {actual}, payload claims {accepted}")


def _grammar_anbn(check: dict[str, Any]) -> None:
    """S -> aSb | ab: derivable iff word = a^k b^k with k >= 1. Rejections
    carry a machine-checked reason (bad_char / order / count)."""

    word = as_str(check.get("word"), "word")
    require(len(word) <= _MAX_WORD, "word too long")
    derivable = as_bool(check.get("derivable"), "derivable")
    count_a = word.count("a")
    is_pattern = set(word) <= {"a", "b"} and word == "a" * count_a + "b" * (len(word) - count_a)
    actual = is_pattern and count_a >= 1 and 2 * count_a == len(word)
    require(actual is derivable, f"derivability is {actual}, payload claims {derivable}")
    if derivable:
        return
    reason = as_str(check.get("reason"), "reason")
    if reason == "bad_char":
        index = as_int(check.get("witness_index"), "witness_index")
        require(0 <= index < len(word) and word[index] not in {"a", "b"}, "bad_char witness invalid")
    elif reason == "order":
        index = as_int(check.get("witness_index"), "witness_index")
        require(
            0 <= index < len(word) and word[index] == "a" and "b" in word[:index],
            "order witness invalid",
        )
    elif reason == "count":
        require(set(word) <= {"a", "b"} and is_pattern, "count reason needs an a^i b^j word")
        require(word == "" or 2 * count_a != len(word), "count reason but counts are equal")
    else:
        raise ValueError(f"unsupported grammar_anbn reason {reason!r}")


_GATE_OPS = {
    "NAND": lambda a, b: 1 - (a & b),
    "NOR": lambda a, b: 1 - (a | b),
    "XOR": lambda a, b: a ^ b,
    "AND": lambda a, b: a & b,
    "OR": lambda a, b: a | b,
}


def _circuit_eval(check: dict[str, Any]) -> None:
    """Netlist replay (<= 8 gates); output is the last gate's value."""

    inputs = check.get("inputs")
    if not isinstance(inputs, dict) or not inputs:
        raise ValueError("inputs must be a nonempty name -> bit object")
    for name, bit in inputs.items():
        require(bit in (0, 1), f"input {name!r} must be 0 or 1")
    gates = check.get("gates")
    if not isinstance(gates, list) or not 1 <= len(gates) <= _MAX_GATES:
        raise ValueError(f"gates must list 1..{_MAX_GATES} gates")
    values: list[int] = []

    def resolve(ref: Any, label: str) -> int:
        if isinstance(ref, str):
            require(ref in inputs, f"{label} references unknown input {ref!r}")
            return inputs[ref]
        index = as_int(ref, label)
        require(0 <= index < len(values), f"{label} must reference an earlier gate")
        return values[index]

    for index, gate in enumerate(gates):
        if not isinstance(gate, list) or not gate:
            raise ValueError(f"gates[{index}] must be [op, ...refs]")
        op_name = as_str(gate[0], f"gates[{index}].op")
        if op_name == "NOT":
            require(len(gate) == 2, "NOT takes one operand")
            values.append(1 - resolve(gate[1], f"gates[{index}].arg"))
        elif op_name in _GATE_OPS:
            require(len(gate) == 3, f"{op_name} takes two operands")
            values.append(
                _GATE_OPS[op_name](
                    resolve(gate[1], f"gates[{index}].left"),
                    resolve(gate[2], f"gates[{index}].right"),
                )
            )
        else:
            raise ValueError(f"unsupported gate op {op_name!r}")
    output = check.get("output")
    require(output in (0, 1), "output must be 0 or 1")
    require(values[-1] == output, f"circuit evaluates to {values[-1]}, payload claims {output}")


def _cnf_literals(value: Any, label: str, max_var: int) -> list[list[tuple[int, int]]]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{label} must be a nonempty clause list")
    clauses = []
    for index, clause in enumerate(value):
        if not isinstance(clause, list) or not clause:
            raise ValueError(f"{label}[{index}] must be a nonempty literal list")
        literals = []
        for literal in clause:
            if not isinstance(literal, list) or len(literal) != 2:
                raise ValueError(f"{label}[{index}] literal {literal!r} must be [var, polarity]")
            var = as_int(literal[0], "literal var")
            polarity = as_int(literal[1], "literal polarity")
            require(1 <= var <= max_var, f"literal var {var} out of range 1..{max_var}")
            require(polarity in (0, 1), "literal polarity must be 0 or 1")
            literals.append((var, polarity))
        clauses.append(literals)
    return clauses


def _cnf_model(check: dict[str, Any]) -> None:
    assignment_rows = _edge_list(check.get("assignment"), "assignment", arity=2)
    assignment: dict[int, int] = {}
    for var, value in assignment_rows:
        var_index = as_int(var, "assignment var")
        require(value in (0, 1), "assignment values must be 0 or 1")
        require(var_index not in assignment, f"duplicate assignment for var {var_index}")
        assignment[var_index] = value
    clauses = _cnf_literals(check.get("clauses"), "clauses", max(assignment, default=0))
    for clause in clauses:
        for var, _ in clause:
            require(var in assignment, f"clause var {var} has no assigned value")
    actual = all(any(assignment[var] == polarity for var, polarity in clause) for clause in clauses)
    satisfied = as_bool(check.get("satisfied"), "satisfied")
    require(actual is satisfied, f"model satisfies={actual}, payload claims {satisfied}")


def _cnf_unsat_enum(check: dict[str, Any]) -> None:
    """Exhaustive truth-table enumeration over <= 4 variables — a genuine
    machine-checked (UN)SAT certificate at data scale."""

    names = check.get("vars")
    if not isinstance(names, list) or not 1 <= len(names) <= _MAX_CNF_VARS:
        raise ValueError(f"vars must list 1..{_MAX_CNF_VARS} variables")
    n = len(names)
    clauses = _cnf_literals(check.get("clauses"), "clauses", n)
    expected_sat = as_bool(check.get("expected_sat"), "expected_sat")
    found = False
    for bits in iter_product((0, 1), repeat=n):
        if all(any(bits[var - 1] == polarity for var, polarity in clause) for clause in clauses):
            found = True
            break
    require(found is expected_sat, f"exhaustive enumeration gives sat={found}")


def _resolution_step(check: dict[str, Any]) -> None:
    """One resolution step on the pivot; the resolvent must remove exactly the
    complementary pivot pair and must not be a tautology."""

    pivot = as_int(check.get("pivot"), "pivot")
    max_var = 64
    c1, c2 = _cnf_literals([check.get("c1"), check.get("c2")], "clauses", max_var)
    resolvent_raw = check.get("resolvent")
    if not isinstance(resolvent_raw, list):
        raise ValueError("resolvent must be a literal list")
    resolvent = {
        (as_int(lit[0], "var"), as_int(lit[1], "pol"))
        for lit in resolvent_raw
        if isinstance(lit, list) and len(lit) == 2
    }
    require(len(resolvent) == len(resolvent_raw), "resolvent literals malformed or duplicated")
    pols_1 = {polarity for var, polarity in c1 if var == pivot}
    pols_2 = {polarity for var, polarity in c2 if var == pivot}
    require(len(pols_1) == 1 and len(pols_2) == 1, "pivot must appear with one polarity per clause")
    require(pols_1 != pols_2, "pivot polarities must be complementary")
    expected = {(var, polarity) for var, polarity in c1 + c2 if var != pivot}
    for var in {v for v, _ in expected}:
        require(
            not {(var, 0), (var, 1)} <= expected,
            f"resolvent would be tautological on var {var}",
        )
    require(resolvent == expected, f"resolvent mismatch: recomputed {sorted(expected)}")


OPS: dict[str, OpFn] = {
    "induction_affine_recurrence": _induction_affine_recurrence,
    "bfs_frontiers": _bfs_frontiers,
    "topo_order": _topo_order,
    "dijkstra_table": _dijkstra_table,
    "mst_weight": _mst_weight,
    "dp_table_1d": _dp_table_1d,
    "dp_table_2d": _dp_table_2d,
    "char_root_recurrence": _char_root_recurrence,
    "bigO_witness": _big_o_witness,
    "dfa_run": _dfa_run,
    "nfa_subset_step": _nfa_subset_step,
    "regex_lite_accept": _regex_lite_accept,
    "grammar_anbn": _grammar_anbn,
    "circuit_eval": _circuit_eval,
    "cnf_model": _cnf_model,
    "cnf_unsat_enum": _cnf_unsat_enum,
    "resolution_step": _resolution_step,
}
