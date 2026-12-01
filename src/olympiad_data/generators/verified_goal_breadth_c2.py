"""Breadth verified-goal cluster c2: stages 74 (discrete math/algorithms),
75 (automata/languages/boolean structure), 76 (ODE/dynamics lite).

Each substage emits one ``check: verified_goal data=b64:<payload>`` leaf that
the verified_goal oracle RECOMPUTES exactly (real C2; the .10/.8 Assembly
substages escalate to C3 via the shared proof-graph envelope). Every payload
is TRUE by construction: parameters are rng-drawn and every certified quantity
(BFS frontiers, Dijkstra tables, Kruskal minima, DP tables, DFA paths, subset
constructions, truth-table verdicts, ODE constants, stability signs, matrix
powers) is computed here by the same exact algorithm the oracle replays —
never asserted.

Op field contracts: certification/oracles/_ops_discrete.py (74, 75) and
_ops_dynamics.py (76). Substage→op map: .agents/notes/archived/ai-notes/07-10-2026/
Stage-71-84-Breadth-Plan/PLAN.md §2.
"""

from __future__ import annotations

import heapq
import random
from fractions import Fraction
from itertools import product as iter_product

from olympiad_data.generators.verified_goal_breadth import register_root

_CHECK_IDS = {
    74: "verified_discrete_algorithms_exact",
    75: "verified_automata_logic_exact",
    76: "verified_dynamics_exact",
}
_LEAVES = {74: "L_disc", 75: "L_auto", 76: "L_dyn"}


# ---------------------------------------------------------------------------
# Shared exact helpers (mirror the oracle's arithmetic bit-for-bit)
# ---------------------------------------------------------------------------


def _fr(value) -> list[int]:
    """Fraction -> [num, den] with den > 0 (the oracle's ``rat`` format)."""

    f = Fraction(value)
    return [f.numerator, f.denominator]


def _fs(value) -> str:
    f = Fraction(value)
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"


# Stages whose `given:` line must not restate the surface. The surface renders
# into BOTH the question and `given:`, so a long one is paid for twice against
# the 512 ceiling; 75.2's NFA transition table costs 58 tokens each time and
# pushed the stage to 561 tokens, truncating the answer on 13/1500 draws. The
# data is still fully disclosed in the question, where the contract requires it.
# See `verified_goal_breadth.generate` and D-11/D-13.
_NO_SURFACE_RESTATEMENT = frozenset({"75.2"})


def _pack(stage: str, prefix: str, answer: str, surface: str, checks: list, case_name: str):
    root = int(stage.split(".", 1)[0])
    family = prefix + stage.replace(".", "_")
    data = {
        "family": family,
        "case": case_name,
        "substage": stage,
        "answer": answer,
        "certifies_leaf": _LEAVES[root],
        "check_id": _CHECK_IDS[root],
        "surface": surface,
        "checks": checks,
    }
    if stage in _NO_SURFACE_RESTATEMENT:
        data["restate_surface"] = False
    return family, answer, data


def _peval(coeffs: list[Fraction], x: Fraction) -> Fraction:
    total = Fraction(0)
    for coefficient in reversed(coeffs):
        total = total * x + coefficient
    return total


def _pder(coeffs: list[Fraction]) -> list[Fraction]:
    if len(coeffs) <= 1:
        return [Fraction(0)]
    return [c * p for p, c in enumerate(coeffs)][1:]


def _pmul(a: list[Fraction], b: list[Fraction]) -> list[Fraction]:
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, ca in enumerate(a):
        for j, cb in enumerate(b):
            out[i + j] += ca * cb
    return out


def _bfs_compute(edges: list[list[int]], start: int, directed: bool):
    """Identical to _ops_discrete._bfs_frontiers' recomputation."""

    adjacency: dict[int, set[int]] = {}
    for u, v in edges:
        adjacency.setdefault(u, set()).add(v)
        adjacency.setdefault(v, set())
        if not directed:
            adjacency[v].add(u)
    adjacency.setdefault(start, set())
    frontiers = [{start}]
    visited = {start}
    while True:
        nxt = {w for u in frontiers[-1] for w in adjacency.get(u, ())} - visited
        if not nxt:
            break
        visited |= nxt
        frontiers.append(nxt)
    return [sorted(f) for f in frontiers], sorted(visited)


def _dijkstra_compute(edges_w: list[list[int]], source: int, directed: bool):
    """Identical to _ops_discrete._dijkstra_table's recomputation."""

    adjacency: dict[int, list[tuple[int, int]]] = {}
    for u, v, w in edges_w:
        adjacency.setdefault(u, []).append((v, w))
        adjacency.setdefault(v, [])
        if not directed:
            adjacency[v].append((u, w))
    adjacency.setdefault(source, [])
    dist: dict[int, int] = {source: 0}
    heap: list[tuple[int, str, int]] = [(0, str(source), source)]
    while heap:
        d, _, u = heapq.heappop(heap)
        if d > dist.get(u, d + 1):
            continue
        for v, w in adjacency.get(u, ()):
            candidate = d + w
            if candidate < dist.get(v, candidate + 1):
                dist[v] = candidate
                heapq.heappush(heap, (candidate, str(v), v))
    dists = [[v, dist.get(v, "inf")] for v in sorted(adjacency)]
    return dists, dist


def _weighted_dag(rng: random.Random, n: int) -> list[list[int]]:
    """Random weighted DAG on 0..n-1 (edges i<j), source 0 connected.

    ``74.10`` stacks a topo_order render (one line per vertex) on top of a
    dijkstra_table render (one line per relaxation event, roughly one per
    edge). Total edge count is capped at ``n`` (was up to ``2n``, i.e. up to
    12 edges at n=6) -- the forced source edge is now drawn from the SAME
    budget as the rest, not added on top of it, so the cap is exact rather
    than +1 over what it reads. Same fully worked DAG, fewer edges to relax,
    so the 512-token trace ceiling holds. This is a problem-size cut (fewer
    derivation lines), not a derivation cut (every remaining edge is still
    relaxed and shown).
    """

    forced = (0, rng.randint(1, n - 1))
    rest = [(i, j) for i in range(n) for j in range(i + 1, n) if (i, j) != forced]
    total = rng.randint(n - 1, min(len(rest) + 1, n))
    chosen = set(rng.sample(rest, total - 1)) | {forced}
    return [[u, v, rng.randint(0, 9)] for u, v in sorted(chosen)]


# ---------------------------------------------------------------------------
# Stage 74 — discrete math and algorithms
# ---------------------------------------------------------------------------


def _edit_lcs_table(kind: str, s: str, t: str) -> list[list[int]]:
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
    return dp


def _rand_word(rng: random.Random, alphabet: str, lo: int, hi: int) -> str:
    return "".join(rng.choice(alphabet) for _ in range(rng.randint(lo, hi)))


# Instance knobs for the 74.6 edit-distance and 74.7 lcs tables. The renderer
# (`verified_goal_steps_c1._string_dp_cells`) spends ~10 tokens on an edit
# mismatch cell and ~13 on an lcs mismatch cell, on top of a ~250-token fixed
# envelope (question, certificate scaffold, and the 94-token `rw:` recurrence),
# so the number of computed cells |s|·|t| is the knob that decides whether the
# trace keeps its answer under the 512 ceiling. Lengths were (2,6)/(3,6) when
# each row was a bare vector; the per-cell rendering costs ~5x per cell, so the
# cell count is capped instead of the derivation being thinned.
#
# Alphabet size sets the answer spread: over 300 draws at (2,5)/16 cells the
# edit modal share was 0.42 on "ab", 0.38 on "abc", 0.32 on "abcd" (the old
# (2,6)/"abc" instance sat at 0.34). lcs stays on "ab" because a larger
# alphabet collapses it onto lcs∈{1,2}. Measured through the real spin+format
# path; see .agents/notes/implemented/bug-fix/2026-09-02-stage-74-6-dp-cells.md.
EDIT_ALPHABET = "abcd"
EDIT_WORD_LEN = (2, 5)
EDIT_MAX_CELLS = 16
LCS_ALPHABET = "ab"
LCS_WORD_LEN = (2, 5)
LCS_MAX_CELLS = 12


def _rand_word_pair(
    rng: random.Random, alphabet: str, lo: int, hi: int, max_cells: int
) -> tuple[str, str]:
    """Two words whose DP table has at most `max_cells` computed cells."""
    while True:
        s = _rand_word(rng, alphabet, lo, hi)
        t = _rand_word(rng, alphabet, lo, hi)
        if len(s) * len(t) <= max_cells:
            return s, t


def _discrete74_data(stage: str, title: str, case_name: str, rng: random.Random):
    if stage == "74.1":  # Induction on Recurrences (induction_affine_recurrence)
        a = rng.choice([Fraction(1, 2), Fraction(-1, 2), Fraction(1, 3), Fraction(2, 3),
                        Fraction(2), Fraction(3), Fraction(-2), Fraction(1)])
        b = Fraction(rng.randint(-4, 5))
        x0 = Fraction(rng.randint(-4, 5))
        if a == 1:
            closed_a, closed_b = x0, b
        else:
            closed_b = b / (1 - a)
            closed_a = x0 - closed_b
        replay = rng.randint(3, 8)
        state = x0
        for _ in range(replay):
            state = a * state + b
        checks = [{"op": "induction_affine_recurrence", "a": _fr(a), "b": _fr(b),
                   "x0": _fr(x0), "closed_A": _fr(closed_a), "closed_B": _fr(closed_b),
                   "base_n": 0, "replay": replay}]
        answer = f"x{replay}={_fs(state)}"
        surface = (f"x_(n+1)=({_fs(a)})x_n+({_fs(b)}), x0={_fs(x0)}, "
                   f"A={_fs(closed_a)}, B={_fs(closed_b)}, n={replay}")

    elif stage == "74.2":  # Reachability / BFS / DFS (bfs_frontiers)
        n = rng.randint(4, 6)
        directed = rng.random() < 0.5
        if directed:
            candidates = [(u, v) for u in range(n) for v in range(n) if u != v]
        else:
            candidates = [(u, v) for u in range(n) for v in range(u + 1, n)]
        count = rng.randint(n - 1, min(len(candidates), 2 * n))
        chosen = set(rng.sample(candidates, count))
        chosen.add((0, rng.randint(1, n - 1)))
        edges = [[u, v] for u, v in sorted(chosen)]
        if rng.random() < 0.4:  # disconnected component exercises the reachable gate
            edges.append([n, n + 1])
        frontiers, reachable = _bfs_compute(edges, 0, directed)
        checks = [{"op": "bfs_frontiers", "edges": edges, "start": 0,
                   "directed": directed, "frontiers": frontiers, "reachable": reachable}]
        answer = f"reachable={len(reachable)}"
        edge_txt = ";".join(f"{u}-{v}" for u, v in edges)
        surface = f"edges={edge_txt}, start=0, directed={directed}"

    elif stage == "74.3":  # Topological Order (topo_order)
        if rng.random() < 0.65:
            n = rng.randint(4, 6)
            perm = list(range(n))
            rng.shuffle(perm)
            candidates = [(i, j) for i in range(n) for j in range(i + 1, n)]
            chosen = rng.sample(candidates, rng.randint(n - 1, min(len(candidates), 2 * n)))
            edges = [[perm[i], perm[j]] for i, j in sorted(chosen)]
            vertices = {v for edge in edges for v in edge}
            # Canonical = lexicographically-smallest topological order (Kahn's with a
            # min-heap), a deterministic function of the disclosed edge set. The old
            # `order` was the hidden shuffle `perm`, one of many valid orders, so the
            # same DAG had multiple valid answers (unlearnable). The topo_order oracle
            # accepts ANY edge-respecting permutation, so the canonical order certifies.
            adj: dict[int, list[int]] = {v: [] for v in vertices}
            indeg: dict[int, int] = {v: 0 for v in vertices}
            for u, w in edges:
                adj[u].append(w)
                indeg[w] += 1
            heap = [v for v in vertices if indeg[v] == 0]
            heapq.heapify(heap)
            order = []
            while heap:
                u = heapq.heappop(heap)
                order.append(u)
                for w in sorted(adj[u]):
                    indeg[w] -= 1
                    if indeg[w] == 0:
                        heapq.heappush(heap, w)
            checks = [{"op": "topo_order", "edges": edges, "order": order}]
            answer = "order=" + "-".join(str(v) for v in order)
        else:
            k = rng.randint(3, 5)
            offset = rng.randint(0, 2)
            cyc = [offset + i for i in range(k)]
            edges = [[cyc[i], cyc[(i + 1) % k]] for i in range(k)]
            checks = [{"op": "topo_order", "edges": edges, "cycle": cyc}]
            answer = "cycle"
        edge_txt = ";".join(f"{u}>{v}" for u, v in edges)
        surface = f"dag_edges={edge_txt}"

    elif stage == "74.4":  # Shortest-Path Relaxation (dijkstra_table)
        # n capped at 5 (was 6) and total edges capped at n+1 (was up to 2n,
        # i.e. up to 12): dijkstra_table renders one line per relaxation
        # event, so edge count drives trace length directly. Smaller instance,
        # same fully-worked relaxation sequence -- keeps the 512-token
        # ceiling clear. The forced source edge is drawn first and counted
        # toward the total (not added on top of it), so the cap is exact.
        n = rng.randint(4, 5)
        directed = rng.random() < 0.5
        forced = (0, rng.randint(1, n - 1))
        if directed:
            rest = [(u, v) for u in range(n) for v in range(n) if u != v and (u, v) != forced]
        else:
            rest = [(u, v) for u in range(n) for v in range(u + 1, n) if (u, v) != forced]
        total = rng.randint(n - 1, min(len(rest) + 1, n + 1))
        chosen = set(rng.sample(rest, total - 1)) | {forced}
        edges_w = [[u, v, rng.randint(0, 9)] for u, v in sorted(chosen)]
        if rng.random() < 0.4:  # unreachable island -> "inf" rows
            edges_w.append([n, n + 1, rng.randint(1, 9)])
        dists, dist = _dijkstra_compute(edges_w, 0, directed)
        checks = [{"op": "dijkstra_table", "edges_w": edges_w, "source": 0,
                   "directed": directed, "dists": dists}]
        target = max(v for v, _ in dists)
        answer = f"d({target})={dist.get(target, 'inf')}"
        edge_txt = ";".join(f"{u}-{v}:{w}" for u, v, w in edges_w)
        surface = f"edges={edge_txt}, source=0, directed={directed}"

    elif stage == "74.5":  # MST Cut/Cycle Lite (mst_weight)
        n = rng.randint(4, 6)
        path_w = rng.sample(range(1, 20), n - 1)
        w_max = max(path_w) + rng.randint(1, 5)
        cycle_edges = [[i, i + 1, path_w[i]] for i in range(n - 1)]
        closing = [0, n - 1, w_max]
        tree = [list(edge) for edge in cycle_edges]
        edges_w = [list(edge) for edge in cycle_edges] + [closing]
        used = set(path_w) | {w_max}
        if rng.random() < 0.5:  # pendant vertex (in every spanning tree)
            w_p = rng.choice([w for w in range(1, 30) if w not in used])
            pendant = [rng.randint(0, n - 1), n, w_p]
            edges_w.append(pendant)
            tree.append(list(pendant))
        rng.shuffle(edges_w)
        total = sum(edge[2] for edge in tree)
        checks = [{"op": "mst_weight", "edges_w": edges_w, "tree": tree, "total": total}]
        if rng.random() < 0.6:  # cycle-rejection witness: closing edge is the cycle max
            checks[0]["rejected_edge"] = closing
            checks[0]["cycle"] = list(range(n))
        answer = f"mst={total}"
        edge_txt = ";".join(f"{u}-{v}:{w}" for u, v, w in edges_w)
        surface = f"edges={edge_txt}"

    elif stage == "74.6":  # DP States and Boundaries (dp_table_2d / edit)
        s, t = _rand_word_pair(rng, EDIT_ALPHABET, *EDIT_WORD_LEN, EDIT_MAX_CELLS)
        table = _edit_lcs_table("edit", s, t)
        opt = table[-1][-1]
        checks = [{"op": "dp_table_2d", "kind": "edit", "s": s, "t": t,
                   "table": table, "opt": opt}]
        answer = f"edit={opt}"
        surface = f"edit s={s}, t={t}"

    elif stage == "74.7":  # Coin/Grid/Knapsack/LCS (dp_table_1d + dp_table_2d)
        kind = rng.choice(["coin_min", "knapsack01", "grid_paths", "lcs"])
        if kind == "coin_min":
            coins = sorted(rng.sample([1, 2, 3, 4, 5, 7], rng.randint(2, 3)))
            target = rng.randint(5, 20)
            dp: list[int | None] = [None] * (target + 1)
            dp[0] = 0
            for amount in range(1, target + 1):
                best = None
                for coin in coins:
                    if coin <= amount and dp[amount - coin] is not None:
                        candidate = dp[amount - coin] + 1
                        best = candidate if best is None or candidate < best else best
                dp[amount] = best
            table = ["inf" if cell is None else cell for cell in dp]
            opt = table[target]
            checks = [{"op": "dp_table_1d", "kind": "coin_min", "coins": coins,
                       "target": target, "table": table, "opt": opt}]
            answer = f"coin_min={opt}"
            surface = f"coins={','.join(map(str, coins))}, target={target}"
        elif kind == "knapsack01":
            items = [[rng.randint(1, 5), rng.randint(1, 9)] for _ in range(rng.randint(3, 4))]
            capacity = rng.randint(5, 12)
            dp2 = [0] * (capacity + 1)
            for w, v in items:
                for cap in range(capacity, w - 1, -1):
                    dp2[cap] = max(dp2[cap], dp2[cap - w] + v)
            checks = [{"op": "dp_table_1d", "kind": "knapsack01", "items": items,
                       "capacity": capacity, "table": dp2, "opt": dp2[capacity]}]
            answer = f"knapsack={dp2[capacity]}"
            item_txt = ";".join(f"w{w}v{v}" for w, v in items)
            surface = f"items={item_txt}, capacity={capacity}"
        elif kind == "grid_paths":
            rows = rng.randint(3, 5)
            cols = rng.randint(3, 5)
            cells = [(r, c) for r in range(rows) for c in range(cols)
                     if (r, c) not in {(0, 0), (rows - 1, cols - 1)}]
            blocked = sorted(rng.sample(cells, rng.randint(0, 3)))
            blocked_set = set(blocked)
            dp3 = [[0] * cols for _ in range(rows)]
            for r in range(rows):
                for c in range(cols):
                    if (r, c) in blocked_set:
                        continue
                    if r == 0 and c == 0:
                        dp3[r][c] = 1
                    else:
                        dp3[r][c] = (dp3[r - 1][c] if r else 0) + (dp3[r][c - 1] if c else 0)
            checks = [{"op": "dp_table_2d", "kind": "grid_paths", "rows": rows,
                       "cols": cols, "blocked": [[r, c] for r, c in blocked],
                       "table": dp3, "opt": dp3[-1][-1]}]
            answer = f"paths={dp3[-1][-1]}"
            blk_txt = ";".join(f"{r},{c}" for r, c in blocked) or "none"
            surface = f"grid {rows}x{cols}, blocked={blk_txt}"
        else:  # lcs
            s, t = _rand_word_pair(rng, LCS_ALPHABET, *LCS_WORD_LEN, LCS_MAX_CELLS)
            table = _edit_lcs_table("lcs", s, t)
            checks = [{"op": "dp_table_2d", "kind": "lcs", "s": s, "t": t,
                       "table": table, "opt": table[-1][-1]}]
            answer = f"lcs={table[-1][-1]}"
            surface = f"lcs s={s}, t={t}"

    elif stage == "74.8":  # Characteristic Roots Lite (char_root_recurrence)
        repeated = rng.random() < 0.35
        replay = rng.randint(2, 6)
        coeff_a = Fraction(rng.randint(-3, 3))
        coeff_b = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]))
        if repeated:
            r = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]))
            r1 = r2 = r
            c1, c2 = 2 * r, -r * r
            x0 = coeff_a
            x1 = (coeff_a + coeff_b) * r
        else:
            r1 = Fraction(rng.randint(-3, 3))
            r2 = Fraction(rng.choice([x for x in range(-3, 4) if x != r1]))
            c1, c2 = r1 + r2, -(r1 * r2)
            x0 = coeff_a + coeff_b
            x1 = coeff_a * r1 + coeff_b * r2
        x2 = c1 * x1 + c2 * x0
        checks = [{"op": "char_root_recurrence", "c1": _fr(c1), "c2": _fr(c2),
                   "roots": [_fr(r1), _fr(r2)], "A": _fr(coeff_a), "B": _fr(coeff_b),
                   "x0": _fr(x0), "x1": _fr(x1), "replay": replay}]
        if repeated:
            checks[0]["repeated"] = True
        answer = f"x2={_fs(x2)}"
        surface = (f"x_(n+2)=({_fs(c1)})x_(n+1)+({_fs(c2)})x_n, roots {_fs(r1)},{_fs(r2)}, "
                   f"A={_fs(coeff_a)}, B={_fs(coeff_b)}, x0={_fs(x0)}, x1={_fs(x1)}")

    elif stage == "74.9":  # Big-O Witness Constants (bigO_witness)
        # ONE surface schema for both lanes (D-16, repaired 2026-08-01). The
        # rejecting lane used to state `lhs_deg=4, rhs_deg=3` and NOTHING else
        # while every accepting draw stated `p coeffs=…, replay_to=…`, so the
        # mere presence of the token `lhs_deg` announced `not_O`: the degree
        # comparison 4>3 that the stage exists to teach was never performed, and
        # the rejecting lane's entire instance space was 12 questions wide.
        # Both lanes now state the polynomial AND the bound exponent, so picking
        # the lane IS reading deg(p) off the coefficient list and comparing it.
        degree = rng.randint(1, 3)
        # The leading coefficient is drawn positive so deg(p) is exactly
        # len(coeffs)-1: the oracle's rejection test recomputes the degree from
        # the coefficient list, and a vanishing leading term would make the
        # question state a degree the polynomial does not have.
        coeffs = [rng.randint(-4, 5) for _ in range(degree)] + [rng.randint(1, 5)]
        replay_to = rng.randint(5, 40)
        if rng.random() < 0.7:  # deg(p) <= bound: the canonical witness exists
            # Slack 0/1/2, so the accepting lane is not always `bound == deg(p)`;
            # the gate to learn is `<=`, not `==`.
            bound_deg = degree + rng.choice([0, 0, 0, 1, 2])
            c = sum(abs(coefficient) for coefficient in coeffs)
            checks = [{"op": "bigO_witness", "poly": coeffs, "c": [c, 1], "n0": 1,
                       "replay_to": replay_to, "bound_deg": bound_deg}]
            # `c={c}, n0=1` was the answer verbatim. c=Σ|a_i| is what the witness
            # construction produces from the coefficients; the polynomial, the
            # bound exponent and the replay horizon are the instance.
            answer = f"c={c},n0=1"
        else:  # deg(p) > bound: no constant can witness the bound
            bound_deg = rng.randrange(degree)
            checks = [{"op": "bigO_witness", "poly": coeffs, "bound_deg": bound_deg,
                       "replay_to": replay_to, "is_bigO": False}]
            answer = "not_O"
        surface = (f"p coeffs={','.join(map(str, coeffs))}, bound n^{bound_deg}, "
                   f"replay_to={replay_to}")

    else:  # 74.10 Algorithmic Invariant Assembly (topo_order + dijkstra_table) — C3
        # n capped at 5 (was 6): this stage stacks BOTH renders on the same DAG
        # (topo lines + dijkstra relaxation lines), so it is the most
        # line-dense stage in the cluster. At most n total edges (in
        # _weighted_dag) at n=5 keeps the worst case comfortably under the
        # 512-token ceiling while every vertex/edge is still fully derived.
        n = rng.randint(4, 5)
        edges_w = _weighted_dag(rng, n)
        edges = [[u, v] for u, v, _ in edges_w]
        vertices = sorted({v for edge in edges for v in edge})
        dists, dist = _dijkstra_compute(edges_w, 0, True)
        checks = [
            {"op": "topo_order", "edges": edges, "order": vertices},
            {"op": "dijkstra_table", "edges_w": edges_w, "source": 0,
             "directed": True, "dists": dists},
        ]
        target = max(v for v, _ in dists)
        answer = f"d({target})={dist.get(target, 'inf')}"
        edge_txt = ";".join(f"{u}>{v}:{w}" for u, v, w in edges_w)
        surface = f"dag={edge_txt}, source=0"

    return _pack(stage, "verified_discrete_", answer, surface, checks, case_name)


# ---------------------------------------------------------------------------
# Stage 75 — automata, languages, boolean structure
# ---------------------------------------------------------------------------

_GATE_FNS = {
    "NAND": lambda a, b: 1 - (a & b),
    "NOR": lambda a, b: 1 - (a | b),
    "XOR": lambda a, b: a ^ b,
    "AND": lambda a, b: a & b,
    "OR": lambda a, b: a | b,
}


def _rand_dfa(rng: random.Random):
    k = rng.randint(2, 3)
    states = [f"q{i}" for i in range(k)]
    delta = [[s, sym, states[rng.randrange(k)]] for s in states for sym in "ab"]
    accept = [s for s in states if rng.random() < 0.5]
    transitions = {(s, sym): t for s, sym, t in delta}
    return states, delta, accept, transitions


def _dfa_surface(delta, accept, word) -> str:
    delta_txt = ";".join(f"{s}.{sym}>{t}" for s, sym, t in delta)
    accept_txt = "|".join(accept) if accept else "none"
    return f"delta={delta_txt}, accept={accept_txt}, word={word}"


def _rand_circuit(rng: random.Random, inputs: dict[str, int], min_gates: int = 2,
                  max_gates: int = 5):
    names = list(inputs)
    gates: list[list] = []
    values: list[int] = []

    def resolve(ref) -> int:
        return inputs[ref] if isinstance(ref, str) else values[ref]

    for _ in range(rng.randint(min_gates, max_gates)):
        refs = names + list(range(len(values)))
        if rng.random() < 0.25:
            ref = rng.choice(refs)
            gates.append(["NOT", ref])
            values.append(1 - resolve(ref))
        else:
            op = rng.choice(list(_GATE_FNS))
            left, right = rng.choice(refs), rng.choice(refs)
            gates.append([op, left, right])
            values.append(_GATE_FNS[op](resolve(left), resolve(right)))
    return gates, values[-1]


def _gate_txt(gate) -> str:
    def ref(r):
        return r if isinstance(r, str) else f"#{r}"

    if gate[0] == "NOT":
        return f"NOT({ref(gate[1])})"
    return f"{gate[0]}({ref(gate[1])},{ref(gate[2])})"


def _lit_txt(var: int, pol: int) -> str:
    return f"{'' if pol else '~'}x{var}"


def _automata75_data(stage: str, title: str, case_name: str, rng: random.Random):
    if stage == "75.1":  # DFA Simulation (dfa_run)
        states, delta, accept, transitions = _rand_dfa(rng)
        if rng.random() < 0.25:  # stuck run on a symbol with no transition
            prefix = _rand_word(rng, "ab", 1, 4)
            word = prefix + "c" + _rand_word(rng, "ab", 0, 2)
            index = len(prefix)
            path = [states[0]]
            for ch in prefix:
                path.append(transitions[(path[-1], ch)])
            checks = [{"op": "dfa_run", "states": states, "start": states[0],
                       "accept": accept, "delta": delta, "word": word, "path": path,
                       "invalid_symbol": {"index": index, "symbol": "c"}}]
            answer = f"stuck@{index}"
        else:
            word = _rand_word(rng, "ab", 2, 8)
            path = [states[0]]
            for ch in word:
                path.append(transitions[(path[-1], ch)])
            accepted = path[-1] in accept
            checks = [{"op": "dfa_run", "states": states, "start": states[0],
                       "accept": accept, "delta": delta, "word": word, "path": path,
                       "accepted": accepted}]
            answer = "accept" if accepted else "reject"
        surface = _dfa_surface(delta, accept, word)

    elif stage == "75.2":  # NFA Subset Construction (nfa_subset_step)
        nstates = 3
        # D-13 (2026-07-30): the construction emits one `eval:` line per
        # reachable subset, and the lines for multi-element subsets are the
        # expensive ones (up to 64 tokens each). Measured over 4000 draws, the
        # maximal instance -- all 2^3 subsets including ∅ -- is the ONLY one that
        # does not fit: subsets=8 costs 507-516 tokens against a 512 ceiling and
        # truncated the answer, while subsets=7 peaks at 492. It is 0.4% of
        # draws and removing it leaves answers 1..7 spread 2.6/29.5/26.2/24.3/
        # 9.6/5.6/1.8%. Shrink the instance, never the derivation.
        max_subsets = 7
        for _attempt in range(64):
            rows = rng.sample(
                [(s, sym, t) for s in range(nstates) for sym in "ab" for t in range(nstates)],
                rng.randint(3, 6),
            )
            moves: dict[tuple[int, str], set[int]] = {}
            for s, sym, t in rows:
                moves.setdefault((s, sym), set()).add(t)
            table: list[frozenset[int]] = [frozenset([0])]
            transitions: list[list] = []
            index = 0
            while index < len(table):
                source = table[index]
                index += 1
                for sym in "ab":
                    target: set[int] = set()
                    for state in source:
                        target |= moves.get((state, sym), set())
                    if frozenset(target) not in table:
                        table.append(frozenset(target))
                    transitions.append([sorted(source), sym, sorted(target)])
            if len(table) <= max_subsets:
                break
        else:  # pragma: no cover - 64 consecutive maximal draws is ~0.4%^64
            raise RuntimeError(
                "75.2 could not draw an NFA under the subset-count cap; the "
                "draw distribution has changed and the cap needs re-measuring"
            )
        delta = [[s, sym, t] for s, sym, t in sorted(rows)]
        subsets = [sorted(subset) for subset in table]
        checks = [{"op": "nfa_subset_step", "delta": delta, "subsets": subsets,
                   "transitions": transitions}]
        answer = f"subsets={len(table)}"
        delta_txt = ";".join(f"{s}.{sym}>{t}" for s, sym, t in delta)
        surface = f"nfa={delta_txt}, start_subset=0"

    elif stage == "75.3":  # Regex to DFA Lite (regex_lite_accept)
        kind = rng.choice(["first_symbol", "suffix", "star_pair"])
        if kind == "first_symbol":
            symbol = rng.choice("ab")
            word = _rand_word(rng, "ab", 1, 6)
            accepted = word[0] == symbol
            checks = [{"op": "regex_lite_accept", "kind": kind, "symbol": symbol,
                       "word": word, "accepted": accepted}]
            surface = f"pattern={symbol}(a|b)*, word={word}"
        elif kind == "suffix":
            suffix = _rand_word(rng, "ab", 1, 2)
            word = _rand_word(rng, "ab", 1, 4)
            if rng.random() < 0.5:
                word += suffix
            accepted = word.endswith(suffix)
            checks = [{"op": "regex_lite_accept", "kind": kind, "suffix": suffix,
                       "word": word, "accepted": accepted}]
            surface = f"pattern=(a|b)*{suffix}, word={word}"
        else:
            pair = rng.choice(["ab", "ba", "aa"])
            if rng.random() < 0.5:
                word = pair * rng.randint(1, 4)
            else:
                word = _rand_word(rng, "ab", 1, 6)
            accepted = len(word) % len(pair) == 0 and word == pair * (len(word) // len(pair))
            checks = [{"op": "regex_lite_accept", "kind": kind, "pair": pair,
                       "word": word, "accepted": accepted}]
            surface = f"pattern=({pair})*, word={word}"
        answer = "accept" if accepted else "reject"

    elif stage == "75.4":  # Grammar Derivations (grammar_anbn)
        branch = rng.choice(["derive", "count", "order", "bad_char"])
        if branch == "derive":
            k = rng.randint(1, 5)
            word = "a" * k + "b" * k
            checks = [{"op": "grammar_anbn", "word": word, "derivable": True}]
            answer = "derivable"
        elif branch == "count":
            i = rng.randint(0, 4)
            j = rng.choice([x for x in range(0, 5) if x != i and x + i >= 1])
            word = "a" * i + "b" * j
            checks = [{"op": "grammar_anbn", "word": word, "derivable": False,
                       "reason": "count"}]
            answer = "reject:count"
        elif branch == "order":
            i = rng.randint(0, 2)
            j = rng.randint(1, 3)
            word = "a" * i + "b" * j + "a" + _rand_word(rng, "ab", 0, 2)
            checks = [{"op": "grammar_anbn", "word": word, "derivable": False,
                       "reason": "order", "witness_index": i + j}]
            answer = "reject:order"
        else:
            k = rng.randint(1, 4)
            word = "a" * k + "x" + "b" * k
            checks = [{"op": "grammar_anbn", "word": word, "derivable": False,
                       "reason": "bad_char", "witness_index": k}]
            answer = "reject:bad_char"
        surface = f"grammar S->aSb|ab, word={word}"

    elif stage == "75.5":  # Boolean Circuits (circuit_eval)
        names = ["x", "y"] + (["z"] if rng.random() < 0.5 else [])
        inputs = {name: rng.randint(0, 1) for name in names}
        gates, output = _rand_circuit(rng, inputs)
        checks = [{"op": "circuit_eval", "inputs": inputs, "gates": gates,
                   "output": output}]
        answer = f"out={output}"
        in_txt = ",".join(f"{k}={v}" for k, v in inputs.items())
        gate_txt = ";".join(_gate_txt(g) for g in gates)
        surface = f"inputs {in_txt}; gates {gate_txt}"

    elif stage == "75.6":  # CNF/SAT Tseitin-lite (cnf_model / cnf_unsat_enum)
        if rng.random() < 0.5:
            n = rng.randint(2, 3)
            assignment = [[var, rng.randint(0, 1)] for var in range(1, n + 1)]
            assign = {var: val for var, val in assignment}
            clauses = [
                [[rng.randint(1, n), rng.randint(0, 1)] for _ in range(rng.randint(1, 3))]
                for _ in range(rng.randint(2, 4))
            ]
            satisfied = all(
                any(assign[var] == pol for var, pol in clause) for clause in clauses
            )
            checks = [{"op": "cnf_model", "clauses": clauses, "assignment": assignment,
                       "satisfied": satisfied}]
            answer = "satisfied" if satisfied else "falsified"
            tail_txt = ",".join(f"x{var}={val}" for var, val in assignment)
        else:
            n = rng.randint(2, 3)
            names = ["x", "y", "z"][:n]
            if rng.random() < 0.5:  # all polarity combos over vars 1,2 -> UNSAT
                clauses = [[[1, p1], [2, p2]] for p1 in (0, 1) for p2 in (0, 1)]
            else:
                clauses = [
                    [[rng.randint(1, n), rng.randint(0, 1)] for _ in range(rng.randint(1, 2))]
                    for _ in range(rng.randint(2, 5))
                ]
            found = False
            for bits in iter_product((0, 1), repeat=n):
                if all(any(bits[var - 1] == pol for var, pol in clause) for clause in clauses):
                    found = True
                    break
            checks = [{"op": "cnf_unsat_enum", "vars": names, "clauses": clauses,
                       "expected_sat": found}]
            answer = "sat" if found else "unsat"
            tail_txt = f"vars={','.join(names)}"
        cls_txt = ";".join("|".join(_lit_txt(var, pol) for var, pol in cl)
                           for cl in clauses)
        surface = f"cnf {cls_txt}; {tail_txt}"

    elif stage == "75.7":  # Resolution Atoms (resolution_step)
        pivot = 1
        polarity = {var: var % 2 for var in range(2, 6)}
        vars_1 = rng.sample(range(2, 6), rng.randint(0, 2))
        vars_2 = rng.sample(range(2, 6), rng.randint(0, 2))
        c1 = [[pivot, 1]] + [[var, polarity[var]] for var in sorted(vars_1)]
        c2 = [[pivot, 0]] + [[var, polarity[var]] for var in sorted(vars_2)]
        expected = sorted({(var, polarity[var]) for var in vars_1 + vars_2})
        resolvent = [[var, pol] for var, pol in expected]
        checks = [{"op": "resolution_step", "c1": c1, "c2": c2, "pivot": pivot,
                   "resolvent": resolvent}]
        answer = f"width={len(resolvent)}"
        c1_txt = "|".join(_lit_txt(var, pol) for var, pol in c1)
        c2_txt = "|".join(_lit_txt(var, pol) for var, pol in c2)
        surface = f"resolve pivot=x1: {c1_txt} with {c2_txt}"

    else:  # 75.8 Automata/Logic Assembly (dfa_run + circuit on the accept bit) — C3
        states, delta, accept, transitions = _rand_dfa(rng)
        word = _rand_word(rng, "ab", 2, 6)
        path = [states[0]]
        for ch in word:
            path.append(transitions[(path[-1], ch)])
        accepted = path[-1] in accept
        inputs = {"acc": int(accepted), "m": rng.randint(0, 1)}
        gates, output = _rand_circuit(rng, inputs, min_gates=2, max_gates=3)
        checks = [
            {"op": "dfa_run", "states": states, "start": states[0], "accept": accept,
             "delta": delta, "word": word, "path": path, "accepted": accepted},
            {"op": "circuit_eval", "inputs": inputs, "gates": gates, "output": output},
        ]
        answer = f"bit={output}"
        gate_txt = ";".join(_gate_txt(g) for g in gates)
        surface = (_dfa_surface(delta, accept, word)
                   + f"; post acc={int(accepted)},m={inputs['m']}: {gate_txt}")

    return _pack(stage, "verified_automata_", answer, surface, checks, case_name)


# ---------------------------------------------------------------------------
# Stage 76 — ODE / dynamics lite
# ---------------------------------------------------------------------------

_CLASS_BY_SIGN = {-1: "stable", 1: "unstable", 0: "inconclusive"}


def _stability_check(g_coeffs: list[Fraction], points: list[Fraction]):
    """Build a TRUE stability_1d check: signs/classes from exact g' evaluation."""

    g_prime = _pder(g_coeffs)
    signs, classes = [], []
    for point in points:
        slope = _peval(g_prime, point)
        sign = 0 if slope == 0 else (1 if slope > 0 else -1)
        signs.append(sign)
        classes.append(_CLASS_BY_SIGN[sign])
    check = {
        "op": "stability_1d",
        "g_coeffs": [_fr(c) for c in g_coeffs],
        "equilibria": [_fr(p) for p in points],
        "g_prime_signs": signs,
        "classes": classes,
    }
    return check, classes


_AFFINE_ALPHAS = [Fraction(1, 2), Fraction(-1, 2), Fraction(1, 3), Fraction(2, 3),
                  Fraction(-1, 3), Fraction(3, 2), Fraction(2), Fraction(-2),
                  Fraction(3)]
# alpha=-1/3 is the one choice where 1-alpha=4/3 introduces a factor of 3 not
# already present in alpha's own denominator, so fixed=beta/(4/3) can carry a
# /4 that then compounds with the final coef*alpha=(.../4)*(-1/3) into a /12
# -- the single longest number in the 76.8 assembly render. Every other alpha
# here keeps that last denominator <=6.
_AFFINE_ALPHAS_COMPACT = [a for a in _AFFINE_ALPHAS if a != Fraction(-1, 3)]


def _affine_recurrence_check(rng: random.Random, *, compact: bool = False):
    """``compact=True`` narrows the alpha pool to keep rendered fractions
    shorter (used by 76.8, which stacks this on top of a stability_1d block
    and has no token headroom left; 76.3 keeps the full pool since it is not
    over budget)."""

    alpha = rng.choice(_AFFINE_ALPHAS_COMPACT if compact else _AFFINE_ALPHAS)
    # beta/x0 narrowed by 1 on each side in compact mode: still a real integer
    # range (7 values instead of 9), but keeps the "c=x0-L" and "x1=..."
    # lines a digit shorter on the rare high-magnitude draw.
    lo, hi = (-3, 4) if compact else (-4, 5)
    beta = Fraction(rng.randint(lo, hi))
    x0 = Fraction(rng.randint(lo, hi))
    fixed = beta / (1 - alpha)
    coef = x0 - fixed
    replay_terms = rng.randint(3, 8)
    check = {
        "op": "affine_recurrence_solution",
        "alpha_num": alpha.numerator, "alpha_den": alpha.denominator,
        "beta_num": beta.numerator, "beta_den": beta.denominator,
        "x0_num": x0.numerator, "x0_den": x0.denominator,
        "fixed_num": fixed.numerator, "fixed_den": fixed.denominator,
        "coef_num": coef.numerator, "coef_den": coef.denominator,
        "replay_terms": replay_terms,
    }
    # coef is a DERIVED quantity (coef = x0 - fixed) that the trace itself
    # re-derives ("eval: c=x0-L=...") -- stating it in the human-facing
    # surface as well is pure duplication (the checks payload above still
    # carries coef_num/coef_den for the oracle, which is unaffected). Cutting
    # it here shrinks both the question and the given: line for 76.3 and
    # 76.8 alike.
    surface = f"x_(n+1)=({_fs(alpha)})x_n+({_fs(beta)}), x0={_fs(x0)}"
    return check, fixed, surface


def _dynamics76_data(stage: str, title: str, case_name: str, rng: random.Random):
    if stage == "76.1":  # Separable ODEs (ode_exp_poly_check): y = C*e^{p(x)}, p(x0)=0
        # D-15 (2026-07-31). This stage used to answer `y0=C` with `C=` stated
        # in the question -- a pure copy on every draw, and not fixable by
        # rewording: the op contract REQUIRES p(x0)=0 (else C is irrational) and
        # therefore requires y(x0)=C, so C is the only rational value y takes
        # anywhere in this family. The question cannot both ground the initial
        # condition and withhold it.
        #
        # So the ASKED quantity moves one derivative along: y′(x0)=C·p′(x0),
        # which needs p differentiated, evaluated at x0, and multiplied by C.
        # p is now built from integer roots so a NONZERO root is available as
        # x0 -- at x0=0, p′(0) is just the linear coefficient and the whole
        # derivation would collapse back to reading a given off the list.
        # y0=C is still certified; it is no longer the answer.
        roots = [0, rng.choice([-2, -1, 1, 2])]
        if rng.random() < 0.5:  # cubic: p = k*x*(x-r)*(x-s)
            roots.append(rng.choice([x for x in (-2, -1, 1, 2) if x != roots[1]]))
        lead = rng.choice([-3, -2, -1, 1, 2, 3])
        p_coeffs = [1]
        for root in roots:  # expand lead * prod(x - root)
            shifted = [0] + p_coeffs
            p_coeffs = [shifted[i] - root * (p_coeffs[i] if i < len(p_coeffs) else 0)
                        for i in range(len(shifted))]
        p_coeffs = [lead * coefficient for coefficient in p_coeffs]
        p_prime = [power * c for power, c in enumerate(p_coeffs)][1:]
        c = Fraction(rng.choice([-5, -3, -2, -1, 1, 2, 3, 4, 5]), rng.randint(1, 3))
        x0 = rng.choice([r for r in roots if r != 0])
        slope = c * _peval([Fraction(v) for v in p_prime], Fraction(x0))
        checks = [{"op": "ode_exp_poly_check", "p_coeffs": p_coeffs,
                   "p_prime_coeffs": p_prime, "C": _fr(c), "x0": [x0, 1], "y0": _fr(c)}]
        answer = f"dy={_fs(slope)}"
        surface = (f"y'=p'(x)y, p coeffs={','.join(map(str, p_coeffs))}, "
                   f"C={_fs(c)}, x0={x0}")

    elif stage == "76.2":  # Integrating Factor Lite (ode_linear_ic): y'+by=r(x), x0=0
        b = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]), rng.choice([1, 2]))
        q_coeffs = [Fraction(rng.randint(-3, 3)) for _ in range(rng.randint(2, 3))]
        if all(v == 0 for v in q_coeffs):
            q_coeffs[-1] = Fraction(1)
        der = _pder(q_coeffs)
        r_coeffs = list(der) + [Fraction(0)] * (len(q_coeffs) - len(der))
        for power, coefficient in enumerate(q_coeffs):
            r_coeffs[power] += b * coefficient
        c = Fraction(rng.choice([-4, -2, -1, 1, 2, 3]))
        y0 = q_coeffs[0] + c
        checks = [{"op": "ode_linear_ic", "b": _fr(b),
                   "q_coeffs": [_fr(v) for v in q_coeffs],
                   "r_coeffs": [_fr(v) for v in r_coeffs],
                   "C": _fr(c), "x0": [0, 1], "y0": _fr(y0)}]
        answer = f"y0={_fs(y0)}"
        surface = (f"y'+({_fs(b)})y=r(x), q coeffs={','.join(_fs(v) for v in q_coeffs)}, "
                   f"C={_fs(c)}, x0=0")

    elif stage == "76.3":  # Recurrence Fixed Points (affine_recurrence_solution)
        check, fixed, surface = _affine_recurrence_check(rng)
        checks = [check]
        answer = f"L={_fs(fixed)}"

    elif stage == "76.4":  # Stability Signs/Eigenvalues (stability_1d + eigen gate)
        r1 = rng.randint(-3, 2)
        r2 = rng.choice([x for x in range(r1 + 1, 4)])
        scale = Fraction(rng.choice([-2, -1, 1, 2]))
        g_coeffs = [scale * v for v in
                    _pmul([Fraction(-r1), Fraction(1)], [Fraction(-r2), Fraction(1)])]
        stab_check, classes = _stability_check(g_coeffs, [Fraction(r1), Fraction(r2)])
        eigs = []
        all_negative = True
        for _ in range(2):
            re = Fraction(rng.randint(-3, 1), rng.choice([1, 2]))
            if rng.random() < 0.35:
                im = Fraction(rng.choice([-2, -1, 1, 2]), rng.choice([1, 2]))
                eigs.append([re.numerator, re.denominator, im.numerator, im.denominator])
            else:
                eigs.append(_fr(re))
            if re >= 0:
                all_negative = False
        eig_check = {"op": "eigen_stability_gate", "eigs": eigs,
                     "asymptotically_stable": all_negative}
        checks = [stab_check, eig_check]
        answer = f"classes={classes[0]},{classes[1]};sys={'stable' if all_negative else 'unstable'}"
        eig_txt = ";".join(",".join(map(str, e)) for e in eigs)
        surface = (f"g coeffs={','.join(_fs(v) for v in g_coeffs)}, "
                   f"equilibria={r1},{r2}, eigs={eig_txt}")

    elif stage == "76.5":  # Phase Lines (stability_1d incl. semistable edge)
        scale = Fraction(rng.choice([-2, -1, 1, 2]))
        r = rng.randint(-3, 3)
        if rng.random() < 0.5:  # double root: semistable / inconclusive
            g_coeffs = [scale * v for v in
                        _pmul([Fraction(-r), Fraction(1)], [Fraction(-r), Fraction(1)])]
            points = [Fraction(r)]
        else:  # (x-r)(x-s)^2: one hyperbolic point + one degenerate point
            s = rng.choice([x for x in range(-3, 4) if x != r])
            g_coeffs = [scale * v for v in
                        _pmul(_pmul([Fraction(-s), Fraction(1)], [Fraction(-s), Fraction(1)]),
                              [Fraction(-r), Fraction(1)])]
            points = sorted([Fraction(r), Fraction(s)])
        stab_check, classes = _stability_check(g_coeffs, points)
        checks = [stab_check]
        answer = "classes=" + ",".join(classes)
        surface = (f"phase line g coeffs={','.join(_fs(v) for v in g_coeffs)}, "
                   f"equilibria={','.join(_fs(p) for p in points)}")

    elif stage == "76.6":  # Matrix Recurrences (matrix_power_2x2)
        # nz capped at |2| (was |3|) and t capped at 5 (was 6): the renderer
        # replays x_(k+1)=M·x_k one line per step and entries grow
        # multiplicatively each step, so t=6 with |entry|=3 could put a
        # 4-digit component on the last line, and even t=5 with |entry|=3
        # can reach 3 digits (3^5=243) with no headroom left. |entry|<=2 and
        # t<=5 keeps the worst-case growth (2^5=32x) at <=3 digits
        # throughout -- same fully-shown recurrence, smaller instance --
        # and holds the 512-token ceiling with real margin.
        family = rng.choice(["diagonal", "antidiagonal", "triangular"])
        nz = [-2, -1, 1, 2]
        if family == "diagonal":
            m = [[Fraction(rng.choice(nz)), Fraction(0)],
                 [Fraction(0), Fraction(rng.choice(nz))]]
        elif family == "antidiagonal":
            m = [[Fraction(0), Fraction(rng.choice(nz))],
                 [Fraction(rng.choice(nz)), Fraction(0)]]
        else:
            m = [[Fraction(rng.choice(nz)), Fraction(rng.randint(-2, 2))],
                 [Fraction(0), Fraction(rng.choice(nz))]]
        t = rng.randint(2, 5)
        power = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
        for _ in range(t):
            power = [
                [power[0][0] * m[0][0] + power[0][1] * m[1][0],
                 power[0][0] * m[0][1] + power[0][1] * m[1][1]],
                [power[1][0] * m[0][0] + power[1][1] * m[1][0],
                 power[1][0] * m[0][1] + power[1][1] * m[1][1]],
            ]
        x0 = [Fraction(rng.randint(-3, 3)), Fraction(rng.randint(-3, 3))]
        xt = [power[0][0] * x0[0] + power[0][1] * x0[1],
              power[1][0] * x0[0] + power[1][1] * x0[1]]
        checks = [{"op": "matrix_power_2x2",
                   "m": [[_fr(v) for v in row] for row in m], "t": t,
                   "result": [[_fr(v) for v in row] for row in power],
                   "x0": [_fr(v) for v in x0], "xt": [_fr(v) for v in xt]}]
        answer = f"xt={_fs(xt[0])},{_fs(xt[1])}"
        m_txt = ";".join(",".join(_fs(v) for v in row) for row in m)
        surface = f"M={m_txt}, t={t}, x0={_fs(x0[0])},{_fs(x0[1])}"

    elif stage == "76.7":  # Logistic Toy Cases (logistic_closed_form)
        rate = Fraction(rng.randint(1, 4), rng.choice([1, 2, 4]))
        capacity = Fraction(rng.randint(10, 200))
        initial = Fraction(rng.randint(1, int(capacity) + 20))
        c = (capacity - initial) / initial
        checks = [{"op": "logistic_closed_form", "r": _fr(rate), "K": _fr(capacity),
                   "P0": _fr(initial), "C": _fr(c)}]
        answer = f"C={_fs(c)}"
        surface = f"logistic r={_fs(rate)}, K={_fs(capacity)}, P0={_fs(initial)}"

    else:  # 76.8 Dynamical Assembly (stability_1d + affine recurrence) — C3
        # r1/r2 narrowed to [-2,2] (was [-3,3]): g_coeffs=scale*(x-r1)(x-r2)
        # expanded can otherwise carry a 2-digit constant term (e.g. 12), and
        # this stage has no token headroom left after the boilerplate +
        # both sub-derivations. Smaller equilibria, same fully-shown
        # factor/derivative/sign-check sequence.
        r1 = rng.randint(-2, 1)
        r2 = rng.choice([x for x in range(r1 + 1, 3)])
        scale = Fraction(rng.choice([-1, 1, 2]))
        g_coeffs = [scale * v for v in
                    _pmul([Fraction(-r1), Fraction(1)], [Fraction(-r2), Fraction(1)])]
        stab_check, classes = _stability_check(g_coeffs, [Fraction(r1), Fraction(r2)])
        rec_check, fixed, rec_surface = _affine_recurrence_check(rng, compact=True)
        checks = [stab_check, rec_check]
        answer = f"L={_fs(fixed)};classes={classes[0]},{classes[1]}"
        # equilibria=r1,r2 is dropped from the surface (unlike 76.4/76.5,
        # which keep it): it is fully recoverable from g_coeffs by factoring,
        # which is exactly the trace's own first step ("g(x)=...=scale(x-r1)
        # (x-r2)"), so restating it here is pure duplication, not a second
        # piece of given data. The checks payload still carries "equilibria"
        # for the oracle and for the stability_1d renderer -- only the
        # human-facing surface (question + given:) shrinks.
        surface = (f"flow g coeffs={','.join(_fs(v) for v in g_coeffs)}; "
                   f"map {rec_surface}")

    return _pack(stage, "verified_dynamics_", answer, surface, checks, case_name)


register_root(74, _discrete74_data)
register_root(75, _automata75_data)
register_root(76, _dynamics76_data)
