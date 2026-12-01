"""Breadth verified-goal cluster c4: stages 81 (topology lite), 82 (category
lite), 83 (cross-domain synthesis II) and 84 (broad proof capstone).

Every substage emits one ``check: verified_goal data=b64:<payload>`` leaf whose
finite data the certification oracle RECOMPUTES exactly (real C2). Payloads are
TRUE by construction: verdict fields (``is_metric``, ``continuous``,
``factors``, ``psd``, ``target_hit``, ...) are always computed from the drawn
parameters, never asserted, so accept AND reject branches both certify.

Level policy (honest, verified against certifier.py + proof_graph.py):

* 81.x / 82.x -> C2; 81.8 "Topology Assembly" and 82.8 "Structure-Preserving
  Assembly" -> C3 via the base's title-triggered assembly block.
* 83.x -> C2 for 83.1-83.7, C3 for 83.8 "Three-Domain Assembly". PLAN wants C3
  for ALL of 83, but the shared base only emits the lemma/depends_on/assemble
  block when the substage title contains "Assembly", and root 83 is not in the
  certifier's ``_requires_proof_assembly_level`` escalation set (which would
  only raise the *required* level anyway, not the achieved one). C3-for-83.1-7
  therefore needs a base/titles change -- flagged, not faked.
* 84.x -> C2 for 84.1-84.8 and 84.10, C3 for 84.9 "Mixed Proof Graph
  Assembly". 84.8 targets C4 eventually, but no ``stage84_*`` formal-bridge
  fixture exists (only ``stage29_*``), so 84.8 ships as an honest C2
  manifest-consistency gate -- flagged, not faked. 84.10 is spec'd C3 in PLAN
  but its title ("Broad Capstone") does not trigger the assembly block ->
  honest C2, flagged.

Honest epistemic scope (PLAN 84 note): ``induction_certificate``,
``hypothesis_ledger_bind`` and the 84.9 orbit-stabilizer payloads certify
FINITE INSTANCES and ledger/skeleton structure, not universally quantified
theorems. ``exhaustive_residue_cases`` (84.5) IS a complete proof of its
modular statement. Answer strings keep to instance-level claims.
"""

from __future__ import annotations

import itertools
import math
from fractions import Fraction
import random

from olympiad_data.generators.verified_goal_breadth import register_root

_CHECK_IDS = {
    81: "verified_topology_exact",
    82: "verified_category_exact",
    83: "verified_synthesis2_exact",
    84: "verified_broad_proof_exact",
}


def _frac(x: Fraction | int) -> list[int]:
    """Encode an exact rational as the oracle's [num, den] pair (den > 0)."""

    f = Fraction(x)
    return [f.numerator, f.denominator]


def _fstr(x: Fraction | int) -> str:
    f = Fraction(x)
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"


def _bfs(edges: list[list[int]], start: int) -> tuple[list[list[int]], list[int]]:
    """Exact replica of the oracle's undirected BFS frontier replay."""

    adjacency: dict[int, set[int]] = {}
    for u, v in edges:
        adjacency.setdefault(u, set()).add(v)
        adjacency.setdefault(v, set()).add(u)
    adjacency.setdefault(start, set())
    frontiers: list[set[int]] = [{start}]
    visited = {start}
    while True:
        nxt = {w for u in frontiers[-1] for w in adjacency.get(u, ())} - visited
        if not nxt:
            break
        visited |= nxt
        frontiers.append(nxt)
    return [sorted(f) for f in frontiers], sorted(visited)


def _fn(table: dict) -> list[list]:
    """Finite function as the oracle's [[x, y], ...] row list (sorted, stable)."""

    return [[k, table[k]] for k in sorted(table, key=str)]


def _map_surface(table: dict) -> str:
    """``0↦a1,1↦a0`` -- a finite function for the question surface.

    Same sort order as :func:`_fn` so the question and the rendered trace list
    the rows identically; a diagram whose question and derivation disagreed on
    row order would teach two notations for one map.
    """
    return ",".join(f"{k}↦{table[k]}" for k in sorted(table, key=str))


# ---------------------------------------------------------------------------
# Stage 81 -- topology of spaces lite
# ---------------------------------------------------------------------------


def _chain_topology(n: int) -> list[list[int]]:
    """{{}, {0}, {0,1}, ..., {0..n-1}}: a genuine topology (nested family)."""

    return [[]] + [list(range(k + 1)) for k in range(n)]


def _family_surface_81_5(sets: list[list[int]]) -> str:
    """``⟨∅,{0},{0,1}⟩`` -- a finite topology for the 81.5 question surface.

    Same glyphs as ``verified_goal_steps_c4._family``/``_set`` render into the
    trace, so the question and the derivation name the open sets identically.
    Braces are single (never ``{{``, which is a spin-slot marker).
    """
    return "⟨" + ",".join(
        ("{" + ",".join(str(x) for x in sub) + "}") if sub else "∅" for sub in sets
    ) + "⟩"


def _all_topologies(n: int) -> list[list[list[int]]]:
    """Every topology on ``{0..n-1}``, each as a canonically ordered set list.

    Brute force over the 2**(2**n) families is only tractable for n <= 3 (256
    candidates at n=3), which is all 81.7 needs: the whole family renders into
    the trace, so a 4-point space's up-to-16 open sets would not fit the token
    ceiling anyway. Closure under pairwise union and intersection is equivalent
    to the topology axioms on a finite set.
    """

    ground = frozenset(range(n))
    subsets = [frozenset(c) for size in range(n + 1)
               for c in itertools.combinations(range(n), size)]
    families = []
    for mask in range(1 << len(subsets)):
        family = {subsets[i] for i in range(len(subsets)) if mask >> i & 1}
        if frozenset() not in family or ground not in family:
            continue
        if any(a | b not in family or a & b not in family
               for a in family for b in family):
            continue
        families.append(sorted((sorted(s) for s in family), key=lambda s: (len(s), s)))
    return families


def _topologies_81_5(n: int) -> list[list[list[int]]]:
    """Nested (hence genuinely closed) topologies on ``{0..n-1}``, plus the
    discrete one at n=2. Every family here contains ∅ and the whole space and
    is a chain under inclusion, so ``_open_family``'s axiom checks pass."""

    whole = list(range(n))
    families = [[[], whole], _chain_topology(n)]
    if n == 2:
        families += [[[], [1], whole], [[], [0], [1], whole]]
    else:
        families += [[[], [0], whole], [[], [0, 1], whole], [[], [n - 1], whole]]
    return families


# 81.7's instance space: every topology on 2 points (4) and on 3 points (29).
# A 1-point space is excluded -- its only topology has 2 open sets and would
# collide with the indiscrete 2-point one on |T|, adding a second surface for
# an instance the pool already contains.
_TOPOLOGY_POOL_81_7 = _all_topologies(2) + _all_topologies(3)


def _topology81_data(stage: str, title: str, case_name: str, rng: random.Random):
    family = "verified_topology_" + stage.replace(".", "_")
    leaf = "L_top"

    if stage == "81.1":  # Finite Metric Spaces (metric_axioms_table)
        # D-16 (2026-08-01). The accepting lane used to be a 4-point equilateral
        # space phrased "4 points, all pairwise d=m" while the deciding lane
        # printed a distance table -- so `all`/`pairwise`/`points` appeared ONLY
        # on draws answering `metric` (measured: 75 distinct questions, 100%).
        # There is now ONE lane: k points, every unordered pair listed in the
        # same `d(i,j)=v` schema, and the verdict recomputed from the numbers.
        #
        # Both branches draw every distance from [m, 2m] (which forces the
        # triangle inequality: the longest side is <= 2m <= the sum of the other
        # two), and the violated branch then SHRINKS two sides of one triple
        # rather than inflating the third. Shrinking is what keeps the value
        # RANGES identical: an inflated side reached 15+, a magnitude the metric
        # lane could never produce, so the numeral itself became the new tell.
        k = rng.choice([3, 3, 4])
        points = list(range(k))
        pairs = [(a, b) for a in range(k) for b in range(a + 1, k)]
        m_val = rng.randint(1, 4)
        d_val = {pair: rng.randint(m_val, 2 * m_val) for pair in pairs}
        if rng.random() < 0.5:  # break exactly one triple: d(i,l) > d(i,j)+d(j,l)
            i, j, l = sorted(rng.sample(points, 3))
            longest = max(d_val[(i, l)], 3)  # >= 3 leaves room for two sides >= 1
            d_val[(i, l)] = longest
            side_a = rng.randint(1, longest - 2)
            d_val[(i, j)] = side_a
            d_val[(j, l)] = rng.randint(1, longest - 1 - side_a)

        def _d81_1(x: int, y: int) -> Fraction:
            return Fraction(0) if x == y else Fraction(d_val[(min(x, y), max(x, y))])

        is_metric = all(value > 0 for value in d_val.values()) and all(
            _d81_1(x, z) <= _d81_1(x, y) + _d81_1(y, z)
            for x in points
            for y in points
            for z in points
        )
        check = {
            "op": "metric_axioms_table",
            "points": points,
            "d": [[a, b, [d_val[(a, b)], 1]] for a, b in pairs],
            "is_metric": is_metric,
        }
        if is_metric:  # optional exact-equality certificate when one exists
            tight = next(
                (
                    [x, y, z]
                    for x in points
                    for y in points
                    for z in points
                    if x != y and y != z and x != z
                    and _d81_1(x, z) == _d81_1(x, y) + _d81_1(y, z)
                ),
                None,
            )
            if tight is not None:
                check["tight_triple"] = tight
        checks = [check]
        answer = "metric" if is_metric else "not_metric"
        surface = ", ".join(f"d({a},{b})={d_val[(a, b)]}" for a, b in pairs)

    elif stage == "81.2":  # Open/Closed Balls (ball_membership)
        open_ball = rng.random() < 0.5
        if rng.random() < 0.5:  # rational line
            center = Fraction(rng.randint(-3, 3))
            radius = Fraction(rng.randint(1, 3), rng.choice([1, 2]))
            xs = [center, center + radius, center - radius, center + radius + 1, center + radius / 2]
            members = [
                (abs(x - center) < radius) if open_ball else (abs(x - center) <= radius)
                for x in xs
            ]
            checks = [{
                "op": "ball_membership", "kind": "real_line", "center": _frac(center),
                "radius": _frac(radius), "open": open_ball,
                "points": [[_frac(x), inside] for x, inside in zip(xs, members)],
            }]
            count = sum(members)
            answer = f"inside={count}/{len(xs)}"
            surface = (f"{'open' if open_ball else 'closed'} ball, center={_fstr(center)}, "
                       f"radius={_fstr(radius)}, 5 sample points")
        else:  # finite metric space ball
            points = ["a", "b", "c"]
            dists = {("a", "b"): rng.randint(1, 4), ("a", "c"): rng.randint(1, 4),
                     ("b", "c"): rng.randint(1, 4)}
            center = rng.choice(points)
            radius = Fraction(rng.randint(1, 4), rng.choice([1, 2]))

            def gap(p: str) -> Fraction:
                if p == center:
                    return Fraction(0)
                key = tuple(sorted((center, p)))
                return Fraction(dists[key])

            members = [p for p in points
                       if (gap(p) < radius if open_ball else gap(p) <= radius)]
            checks = [{
                "op": "ball_membership", "kind": "finite", "points": points,
                "d": [[i, j, [v, 1]] for (i, j), v in sorted(dists.items())],
                "center": center, "radius": _frac(radius), "open": open_ball,
                "members": members,
            }]
            answer = f"|B|={len(members)}"
            surface = (f"finite space abc, d(a,b)={dists[('a','b')]}, d(a,c)={dists[('a','c')]}, "
                       f"d(b,c)={dists[('b','c')]}, center={center}, radius={_fstr(radius)}, "
                       f"{'open' if open_ball else 'closed'}")

    elif stage == "81.3":  # Connectedness Toys (subspace_separation)
        # D-16 (2026-08-01). The lanes were two different NOUNS: `interval
        # [-1,3]` always answered `connected`, `X of 3 points split by (a,b)
        # and (c,d)` always answered `disconnected`, so `interval` (208 distinct
        # questions) and `points`/`split` decided the verdict on sight.
        #
        # One schema now: X is ALWAYS a union of closed blocks [a,b] (a point is
        # the degenerate block [p,p]), and the verdict is whether consecutive
        # blocks meet -- i.e. whether the union is a single interval. That is a
        # comparison of two stated numbers in both lanes, and no word is
        # exclusive to either.
        #
        # The separating pair for the disconnected lane is NOT stated, because
        # stating it in one lane only would restore the asymmetry. It is derived
        # canonically from X instead (split at the midpoint of the first gap),
        # so the trace shape stays a function of the question.
        #
        # RESIDUAL, not fixed here: `subspace_separation`'s witness form takes a
        # FINITE point list, so a disconnected instance can only ever be
        # degenerate blocks -- "some block has a<b" therefore also implies
        # `connected`. That is a second one-comparison route to the same answer,
        # not a vocabulary tell; removing it needs a new oracle kind (a
        # disconnected union of proper intervals), which is out of scope here.
        blocks: list[tuple[Fraction, Fraction]] = []
        if rng.random() < 0.5:  # blocks meet -> the union is the interval [lo,hi]
            count = rng.choice([1, 2, 2, 3])
            lo = Fraction(rng.randint(-8, 4), 2)
            end = lo
            cursor = lo
            for index in range(count):
                width = Fraction(rng.randint(0, 4), 2)
                if count > 1 and index == 0 and width == 0:
                    width = Fraction(1)  # >=2 coincident degenerate blocks is a non-instance
                blocks.append((cursor, cursor + width))
                end = max(end, cursor + width)
                if index + 1 < count:
                    # Start the next block at or before the running right end, so
                    # the union stays contiguous however the widths fall.
                    cursor = lo + Fraction(rng.randint(0, int(2 * (end - lo))), 2)
            blocks.sort()
            checks = [{"op": "subspace_separation", "kind": "interval",
                       "lo": _frac(lo), "hi": _frac(end), "connected": True}]
            answer = "connected"
        else:  # separated degenerate blocks -> a finite subspace of the line
            count = rng.choice([2, 2, 3])
            pts: list[Fraction] = []
            cursor = Fraction(rng.randint(-8, 4), 2)
            for _ in range(count):
                pts.append(cursor)
                cursor = cursor + Fraction(rng.randint(1, 5), 2)
            blocks = [(p, p) for p in pts]
            # Canonical separation: peel off the smallest point at the midpoint
            # of the first gap. U=(x0-1, mid) meets X in {x0}; V=(mid, xk+1) in
            # the rest; u_hi = v_lo, so they are disjoint and cover X.
            mid = (pts[0] + pts[1]) / 2
            checks = [{
                "op": "subspace_separation", "kind": "witness",
                "X": [_frac(x) for x in pts],
                "U": [_frac(pts[0])], "V": [_frac(x) for x in pts[1:]],
                "U_interval": [_frac(pts[0] - 1), _frac(mid)],
                "V_interval": [_frac(mid), _frac(pts[-1] + 1)],
                "connected": False,
            }]
            answer = "disconnected"
        surface = "X=" + "∪".join(f"[{_fstr(a)},{_fstr(b)}]" for a, b in blocks)

    elif stage == "81.4":  # Compactness Examples (finite_subcover_gate)
        # D-16 (2026-08-01). `finite space of {n} points` vs `(0,1) with cover
        # (1/n,1), finite subcover N={n} misses {m}` shared not one word: `cover`,
        # `subcover`, `misses`, `space`, `points` each appeared in 185 distinct
        # questions and each meant exactly one verdict. `misses` was the worst of
        # them -- it is the conclusion, stated as if it were a given.
        #
        # The two spaces really are different objects (a finite set vs the open
        # unit interval), so they are stated in ONE schema instead: `space=...;
        # F=...`, with the SAME candidate finite subfamily F={(1/k,1): k<=N} in
        # both lanes. The verdict is then "does F cover space" -- which is a real
        # check, and the finite lane's points are written as 1/m so that every
        # numeral and every fraction occurs in both lanes.
        #
        # D-12 (2026-08-01). 4 cover sizes x (25 finite subsets + 4 intervals)
        # = 29 instances, saturated at 400 draws. Neither lane's rendered line
        # count depends on either knob -- `finite_space` emits |X| and one gate,
        # `unit_open_interval` emits the union and two gates (see
        # `verified_goal_steps_c4._finite_subcover_gate`) -- so the cost of a
        # bigger cover is the surface text alone, and the cost of more points is
        # the point list alone. The oracle caps a finite space at 8 points
        # (`_ops_structure._MAX_POINTS`), which is what bounds the subset size.
        n_cover = rng.randint(3, 11)
        cover_txt = ",".join(f"(1/{k},1)" for k in range(1, n_cover + 1))
        if rng.random() < 0.5:  # finite subspace of (0,1); F covers it
            span = list(range(2, n_cover))  # 1/m lies in (1/N,1) exactly when 1<m<N
            picks = sorted(rng.sample(span, rng.randint(1, min(8, len(span)))))
            points = [f"1/{m}" for m in picks]
            checks = [{"op": "finite_subcover_gate", "kind": "finite_space",
                       "points": points, "compact": True}]
            answer = "compact"
            space_txt = "space={" + ",".join(points) + "}⊂(0,1)"
        else:  # the whole interval; F unions to (1/N,1) and leaks 1/(N+1)
            missing = Fraction(1, n_cover + 1)  # 0 < 1/(N+1) <= 1/N and < 1
            checks = [{"op": "finite_subcover_gate", "kind": "unit_open_interval",
                       "compact": False, "N": n_cover, "missing_point": _frac(missing)}]
            answer = "not_compact"
            space_txt = "space=(0,1)"
        surface = f"{space_txt}; F={cover_txt}"

    elif stage == "81.5":  # Preimage Gates (preimage_open_gate)
        # D-16 (2026-08-01). The lanes NAMED themselves: `const f={t}:
        # chain_top({n})` always answered `continuous`, `id:
        # indiscrete→Sierpinski@{w}` always answered `discontinuous`, so
        # `const`/`id`/`indiscrete`/`Sierpinski`/`chain_top` each decided the
        # verdict outright (178 distinct questions apiece). Worse, the two lanes
        # were the only two instances in the stage: neither the map nor either
        # topology was ever drawn against the other.
        #
        # Now all three are drawn independently and the verdict is RECOMPUTED
        # (every preimage of a T_Y open set tested against T_X, exactly as the
        # oracle does), and the surface states all three in one schema. The
        # target verdict is drawn 50/50 and matched by resampling, so neither
        # answer is a by-product of which family got picked.
        n = rng.randint(2, 3)
        x_points = list(range(n))
        y_points = [0, 1]
        opens_y_pool = [[[], y_points], [[], [0], y_points],
                        [[], [1], y_points], [[], [0], [1], y_points]]
        target_continuous = rng.random() < 0.5
        opens_x = _topologies_81_5(n)[0]
        opens_y = opens_y_pool[0]
        f_table = {x: 0 for x in x_points}
        failing: list[list[int]] = []
        for _ in range(80):
            opens_x = rng.choice(_topologies_81_5(n))
            opens_y = rng.choice(opens_y_pool)
            f_table = {x: rng.choice(y_points) for x in x_points}
            open_x_sets = {frozenset(sub) for sub in opens_x}
            failing = [
                sub for sub in opens_y
                if frozenset(x for x in x_points if f_table[x] in set(sub)) not in open_x_sets
            ]
            if (not failing) is target_continuous:
                break
        else:  # never observed in 80 draws; kept so the loop cannot fall through
            opens_x = [[], x_points]
            if target_continuous:
                opens_y = [[], y_points]
                failing = []
            else:
                opens_y = [[], [0], [1], y_points]
                f_table = {x: x % 2 for x in x_points}
                failing = [[0], [1]]
        check = {
            "op": "preimage_open_gate", "X": x_points, "Y": y_points,
            "opens_X": opens_x, "opens_Y": opens_y,
            "f_table": [[x, f_table[x]] for x in x_points],
            "continuous": not failing,
        }
        if failing:
            check["witness"] = failing[0]
        checks = [check]
        answer = "continuous" if not failing else "discontinuous"
        surface = (f"T_X={_family_surface_81_5(opens_x)}; "
                   f"T_Y={_family_surface_81_5(opens_y)}; "
                   f"f={_map_surface(f_table)}")

    elif stage == "81.6":  # Graph Path-Connectedness (bfs_frontiers reuse)
        # Shallow-shortcut fix (2026-07-26): a connected graph on n vertices
        # NEEDS >= n-1 edges (graph theory, not an artifact), and the old
        # disconnected branch always landed at EXACTLY n-2 -- so "edges>=n-1
        # => connected" alone hit 85% (measured), because disconnected never
        # even entered the connected side's edge-count range. Building each
        # component the SAME way as the connected branch (a random spanning
        # permutation + an optional extra cycle edge) lets a disconnected
        # instance ALSO reach n-1 or n edges whenever a component has >=3
        # vertices, closing most of the gap. n starts at 5 (not 4): at n=4
        # the only 2-component split is 2+2, and a 2-vertex component has
        # zero chord capacity (its one possible edge is already the tree),
        # so that case is UNAVOIDABLY stuck at n-2 edges and stayed a clean
        # (if small-share) tell even after every other n value closed.
        n = rng.randint(5, 8)
        connected = rng.random() < 0.5
        if connected:
            order = rng.sample(range(n), n)
            edges = [[order[i], order[i + 1]] for i in range(n - 1)]
            if rng.random() < 0.5:
                edges.append([order[0], order[-1]])
            start = rng.choice(range(n))
        else:
            split = rng.randint(2, n - 2)
            comp_a, comp_b = list(range(split)), list(range(n - split))
            comp_b = [x + split for x in comp_b]
            edges = []
            chord_pool: list[list[int]] = []
            for comp in (comp_a, comp_b):
                order = rng.sample(comp, len(comp))
                edges += [[order[i], order[i + 1]] for i in range(len(comp) - 1)]
                # Every non-tree pair within this component is a valid extra
                # (cycle) edge -- collect them all, not just one slot, so a
                # component with room can take 2 extra edges when the target
                # below asks for it.
                chord_pool += [
                    [order[i], order[j]]
                    for i in range(len(comp))
                    for j in range(i + 2, len(comp))
                ]
            rng.shuffle(chord_pool)
            # Target 0/1/2 extra edges at 20/50/30%, capped by what is
            # actually available -- pushes disconnected instances into the
            # SAME n-1/n edge-count range connected instances occupy, so
            # "edges >= n-1 => connected" stops being a near-perfect
            # shortcut (measured 85% before this, at floor ~55% coinflip
            # baseline after).
            # A connected instance ALWAYS has >= n-1 edges (graph theory, not
            # tunable), so "edges>=n-1 => connected" gets at least the
            # always-guess-connected floor for free; the only way to approach
            # that floor rather than beat it is to make disconnected
            # instances reach n-1/n edges too, whenever a component has the
            # slack for it (>=3 vertices gives >=1 spare chord). Mandatory
            # (not merely likely) whenever the pool allows it -- a
            # probabilistic target left too many instances at the
            # structurally-guaranteed-detectable n-2 floor (measured 66-73%
            # with softer weights; only a hard split of BOTH components at
            # size 2, i.e. n=4, has zero slack and stays detectable).
            target = min(len(chord_pool), 1 + rng.choice([0, 0, 1, 2]))
            edges += chord_pool[:target]
            start = rng.choice(comp_a)
        frontiers, reachable = _bfs(edges, start)
        checks = [{"op": "bfs_frontiers", "edges": edges, "start": start,
                   "frontiers": frontiers, "reachable": reachable}]
        is_connected = set(reachable) == set(range(n))
        answer = "path_connected" if is_connected else "disconnected"
        # Disclose the EDGE SET, not just the count (84.1 recipe): BFS
        # reachability is a function of the actual graph structure, which the
        # edge count alone does not determine, so an identical "N edges"
        # surface collided across different topologies (Tier-1 violation).
        edge_txt = ";".join(f"{u}-{v}" for u, v in edges)
        surface = f"graph 0..{n - 1}, edges={edge_txt}, BFS_from@{start}"

    elif stage == "81.7":  # Homeomorphism-lite Invariants (open_set_count_invariant)
        # D-12 (2026-08-01). Both families were CHAINS and the only draws were
        # their two lengths in 1..3, so the stage replayed 9 instances -- and
        # the question stated the two open-set COUNTS, which is the entire
        # input to the invariant, so nothing but a comparison of two given
        # numbers was ever available to learn from either.
        #
        # The families are now drawn from every topology on 2 or 3 points (33 of
        # them, `_all_topologies`) and the question states the families
        # themselves, exactly as sibling 81.5 states its two topologies. The
        # count is then something the trace COMPUTES from the stated family
        # rather than something the question hands over, and the pool is the
        # 33x33 grid of pairs. Both families already rendered in full as `fact:`
        # lines before this change, so the added token cost is the surface, not
        # the derivation.
        #
        # The target verdict is drawn 50/50 and matched by resampling: with
        # uniform pairs, |T_X| = |T_Y| lands at ~14%, which would make
        # "impossible" an 86% modal answer.
        target_equal = rng.random() < 0.5
        opens_x = rng.choice(_TOPOLOGY_POOL_81_7)
        opens_y = rng.choice(_TOPOLOGY_POOL_81_7)
        for _ in range(60):
            if (len(opens_x) == len(opens_y)) is target_equal:
                break
            opens_x = rng.choice(_TOPOLOGY_POOL_81_7)
            opens_y = rng.choice(_TOPOLOGY_POOL_81_7)
        possible = len(opens_x) == len(opens_y)
        checks = [{"op": "open_set_count_invariant", "opens_x": opens_x, "opens_y": opens_y,
                   "count_x": len(opens_x), "count_y": len(opens_y),
                   "homeomorphic_possible": possible}]
        answer = "possible" if possible else "impossible"
        surface = (f"T_X={_family_surface_81_5(opens_x)}; "
                   f"T_Y={_family_surface_81_5(opens_y)}")

    else:  # 81.8 Topology Assembly -- C3: metric axioms + ball computed from it
        a = rng.randint(1, 4)
        b = rng.randint(1, 4)
        c = rng.randint(max(1, abs(a - b)), a + b)  # genuine metric on {0,1,2}
        dists = {(0, 1): a, (1, 2): b, (0, 2): c}
        center = rng.choice([0, 1, 2])
        radius = Fraction(rng.randint(1, a + b), rng.choice([1, 2]))
        open_ball = rng.random() < 0.5

        def gap81(p: int) -> Fraction:
            if p == center:
                return Fraction(0)
            return Fraction(dists[tuple(sorted((center, p)))])

        members = [p for p in (0, 1, 2)
                   if (gap81(p) < radius if open_ball else gap81(p) <= radius)]
        d_rows = [[i, j, [v, 1]] for (i, j), v in sorted(dists.items())]
        checks = [
            {"op": "metric_axioms_table", "points": [0, 1, 2], "d": d_rows, "is_metric": True},
            {"op": "ball_membership", "kind": "finite", "points": [0, 1, 2], "d": d_rows,
             "center": center, "radius": _frac(radius), "open": open_ball, "members": members},
        ]
        answer = f"|B|={len(members)}"
        surface = (f"metric d(0,1)={a}, d(1,2)={b}, d(0,2)={c}; "
                   f"{'open' if open_ball else 'closed'} ball at {center}, radius={_fstr(radius)}")

    data = {
        "family": family, "case": case_name, "substage": stage, "answer": answer,
        "certifies_leaf": leaf, "check_id": _CHECK_IDS[81], "surface": surface, "checks": checks,
    }
    return family, answer, data


# ---------------------------------------------------------------------------
# Stage 82 -- category and structure-preserving maps lite
# ---------------------------------------------------------------------------


def _random_fn(dom: list, labels: list[str], rng: random.Random) -> dict:
    return {x: rng.choice(labels) for x in dom}


def _category82_data(stage: str, title: str, case_name: str, rng: random.Random):
    family = "verified_category_" + stage.replace(".", "_")
    leaf = "L_cat"

    if stage == "82.1":  # Objects and Morphisms (finite_compose_eq, identity degenerate)
        # D-16 (2026-08-01). The holding lane said `post-composed with id`, the
        # violated lane said `cand(id∘f)≠f@{x0}` -- `post` meant `id_law_holds`
        # and `cand` meant `id_law_violated` in every draw that carried them, so
        # the answer was one word away and neither f nor the candidate was ever
        # shown. (`≠` also stated the verdict outright.)
        #
        # Both lanes now state f and the DECLARED composite c under the names the
        # trace uses (`fact: c=...`, `gate: c=g∘f`), so the verdict is the
        # pointwise comparison the derivation performs. In the holding lane the
        # two tables are identical -- that IS the observation, not a giveaway.
        n = rng.randint(2, 4)
        labels = [f"y{j}" for j in range(rng.randint(2, 3))]
        f_map = _random_fn(list(range(n)), labels, rng)
        identity = {lab: lab for lab in labels}
        cand = dict(f_map)
        holds = rng.random() < 0.5
        if not holds:  # declared composite differs from id∘f (op verifies ≠)
            x0 = rng.choice(list(cand))
            cand[x0] = rng.choice([lab for lab in labels if lab != cand[x0]])
        check = {"op": "finite_compose_eq", "f": _fn(f_map), "g": _fn(identity),
                 "composite": _fn(cand), "composable": True}
        if not holds:
            check["expected"] = False
        checks = [check]
        answer = "id_law_holds" if holds else "id_law_violated"
        surface = "f " + _map_surface(f_map) + "; g=id; c " + _map_surface(cand)

    elif stage == "82.2":  # Identity/Composition Laws (finite_compose_eq)
        # D-16 (2026-08-01). Three lanes, three vocabularies: `g after f on {n}
        # elements` (always `composed`), `f({x0})={decoy} on {n} elements` where
        # the decoy came from a pool DISJOINT from the real mid-labels (so `m2`,
        # `m3`, `n0`, `n1` each meant `not_composable`), and `cand(g∘f)@{x0}
        # declared` (always `composite_neq`). `after`, `cand` and `declared`
        # decided the answer without a single lookup.
        #
        # One schema now -- `f ...; g ...; c ...` in all three lanes -- plus two
        # things that schema alone does not fix:
        #   * the mid-labels are DRAWN from the same 6-label pool the decoy comes
        #     from, so a label that is a stray in one instance is an honest
        #     middle object in the next and no label is lane-exclusive;
        #   * the non-composable lane also carries a declared c. Without one, the
        #     ABSENCE of the candidate would be the new tell. It is moot there --
        #     composability fails first and the trace stops -- which is exactly
        #     what the derivation shows.
        n = rng.randint(2, 4)
        pool = ["m0", "m1", "m2", "m3", "n0", "n1"]
        mids = rng.sample(pool, 2)
        outs = ["z0", "z1"]
        f_map = _random_fn(list(range(n)), mids, rng)
        g_map = {m: rng.choice(outs) for m in mids}
        composite = {x: g_map[f_map[x]] for x in f_map}
        # Thirds, not 45/25/30: the "always guess the modal answer" floor on a
        # k-way verdict is minimised at an exact split (82.5's ruling).
        roll = rng.randrange(3)
        if roll == 0:  # true composition replay
            cand = dict(composite)
            checks = [{"op": "finite_compose_eq", "f": _fn(f_map), "g": _fn(g_map),
                       "composite": _fn(cand), "composable": True}]
            answer = "composed"
        elif roll == 1:  # declared-unequal composite (expected=false form)
            cand = dict(composite)
            x0 = rng.choice(list(cand))
            cand[x0] = outs[0] if cand[x0] != outs[0] else outs[1]
            checks = [{"op": "finite_compose_eq", "f": _fn(f_map), "g": _fn(g_map),
                       "composite": _fn(cand), "composable": True, "expected": False}]
            answer = "composite_neq"
        else:  # middle-object mismatch: ran(f) escapes dom(g)
            x0 = rng.choice(list(f_map))
            f_map = dict(f_map)
            f_map[x0] = rng.choice([lab for lab in pool if lab not in mids])
            cand = {x: rng.choice(outs) for x in f_map}
            checks = [{"op": "finite_compose_eq", "f": _fn(f_map), "g": _fn(g_map),
                       "composable": False}]
            answer = "not_composable"
        surface = ("f " + _map_surface(f_map) + "; g " + _map_surface(g_map)
                   + "; c " + _map_surface(cand))

    elif stage == "82.3":  # Commutative Diagrams (diagram_commute_table)
        # D-15. The two lanes used to read "square/{n}: bottom↦inj(left)" and
        # "square/{n}: broken@witness={x0}" -- each announcing its own verdict,
        # which is the entire question. Dropping the announcement is not enough
        # on its own: "square/{n}" alone does not say WHICH square, and the
        # verdict is a property of the four maps. So the surface states them.
        n = rng.randint(2, 3)
        dom = list(range(n))
        top = {x: f"a{rng.choice([0, 1])}" for x in dom}
        right = {"a0": f"p{rng.choice([0, 1])}", "a1": f"p{rng.choice([0, 1])}"}
        path = {x: right[top[x]] for x in dom}
        left = {x: f"b{x}" for x in dom}  # injective leg
        bottom = {left[x]: path[x] for x in dom}
        # 0.5, not 0.55: a binary verdict's "always guess the modal answer"
        # floor is minimised at an exact split -- 82.5's ruling, applied here.
        commutes = rng.random() < 0.5
        witness = None
        if not commutes:  # break one square leg, leaving a genuine witness
            witness = rng.choice(dom)
            # The decoy must be a REAL p-label, not a distinctive one. This read
            # `"p_bad"` until 2026-08-01, which was invisible while the surface
            # announced `broken@witness=` and became a 100% shortcut the moment
            # the surface started stating `bottom`: the answer was `broken`
            # exactly when the token `p_bad` appeared in the question, so no
            # composition was ever required. Same defect 82.5 was fixed for
            # (its corrupted image was the constant label `x_bad`). Swapping in
            # the other p-label keeps the square genuinely broken -- the op
            # recomputes ρ∘τ vs β∘λ pointwise and only compares labels -- while
            # forcing both composites to actually be evaluated.
            bottom[left[witness]] = "p0" if path[witness] == "p1" else "p1"
        check = {"op": "diagram_commute_table", "top": _fn(top), "right": _fn(right),
                 "left": _fn(left), "bottom": _fn(bottom), "commutes": commutes}
        if witness is not None:
            check["witness"] = witness
        checks = [check]
        answer = "commutes" if commutes else "broken"
        surface = ("top " + _map_surface(top) + "; right " + _map_surface(right)
                   + "; left " + _map_surface(left) + "; bottom " + _map_surface(bottom))

    elif stage == "82.4":  # Products/Coproducts (product_pairing)
        # D-16 here was not a wording problem, and the diagnosis matters:
        # `product`/`coproduct` predicted the answer 100% of the time because
        # they WERE the answer. `_answer_bind_c81_84._b_82_4` returned `kind`
        # itself, so each lane had exactly one possible answer -- the
        # guaranteed-100%-accuracy class from the known-defects table -- and the
        # lane cannot be withheld, because it fixes the trace shape (a pairing
        # replay vs an injection replay). Deleting the word would have traded a
        # copyable answer for an unlearnable target.
        #
        # So the ANSWER moved instead of the question, the same repair 76.1
        # needed: report ⟨f,g⟩ (or [f,g]) AT a disclosed element. Four
        # coordinated sites -- here, `_ops_structure._product_pairing` (which
        # now verifies `query` is in the domain), `_b_82_4` (which recomputes
        # the value from f and g), and the surface, which states the element.
        # The construction words stay, because naming the technique is correct
        # under the contract; they no longer name the result.
        #
        # What IS fixed: the maps are now stated. `product pairing on {n}
        # elements` disclosed only the domain SIZE, so one question carried many
        # different derivations -- measured 925 trace-shape collisions over
        # 8,000 draws, a non-unique pretraining target at every `eval:` line.
        # That is a separate defect (the contract's trace-shape rule) and it
        # needed no answer change.
        # Both lanes draw their domains from 0..k-1 and their values from the
        # SAME two alphabets (a* for f, x* for g). The coproduct lane used to
        # index g by 10,11,12 and name its values z0,z1,z2, so once the maps
        # were stated every one of those tokens became a second, redundant
        # way to read `copair_ok` off the question. `_product_pairing` puts the
        # coproduct's elements behind the tags ("inl",x)/("inr",y), so g's
        # domain does NOT have to be disjoint from f's -- reusing 0..k-1 costs
        # nothing and leaves `product`/`coproduct` as the only tells.
        # The values are drawn from 3 labels each, not 2. With 2 the product
        # lane has only 4 possible answers and the modal-guess floor is 25%
        # before any work -- swapping a constant answer for a 4-way one would
        # have replaced the leak with the guessability defect it usually hides.
        if rng.random() < 0.5:
            n = rng.randint(2, 4)
            dom = list(range(n))
            f_map = {x: f"a{rng.choice([0, 1, 2])}" for x in dom}
            g_map = {x: f"x{rng.choice([0, 1, 2])}" for x in dom}
            pairing = {x: [f_map[x], g_map[x]] for x in dom}
            query = rng.choice(dom)
            checks = [{"op": "product_pairing", "kind": "product", "f": _fn(f_map),
                       "g": _fn(g_map), "pairing": _fn(pairing), "query": query}]
            answer = f"pair@{query}=({f_map[query]},{g_map[query]})"
            kind_txt = f"product ⟨f,g⟩@{query}"
        else:
            n1 = rng.randint(2, 4)
            n2 = rng.randint(2, 4)
            f_map = {x: f"a{rng.choice([0, 1, 2])}" for x in range(n1)}
            g_map = {y: f"x{rng.choice([0, 1, 2])}" for y in range(n2)}
            copair = [[["inl", x], f_map[x]] for x in sorted(f_map)]
            copair += [[["inr", y], g_map[y]] for y in sorted(g_map)]
            side = rng.choice(["inl", "inr"])
            element = rng.choice(sorted(f_map if side == "inl" else g_map))
            source = f_map if side == "inl" else g_map
            checks = [{"op": "product_pairing", "kind": "coproduct", "f": _fn(f_map),
                       "g": _fn(g_map), "copair": copair, "query": [side, element]}]
            answer = f"copair@{side}{element}={source[element]}"
            kind_txt = f"coproduct [f,g]@{side}{element}"
        # The declared pairing/copairing is not stated: the op requires it to
        # equal the recomputed one, so it is a function of f and g.
        surface = ("f " + _map_surface(f_map) + "; g " + _map_surface(g_map)
                   + "; " + kind_txt)

    elif stage == "82.5":  # Functor-lite Preservation (functor_preserves_composite)
        n = rng.randint(2, 3)
        f_map = {i: 10 + rng.randrange(n) for i in range(n)}
        g_map = {10 + j: 20 + rng.randrange(n) for j in range(n)}
        ff = {f"x{i}": f"x{f_map[i]}" for i in f_map}
        fg = {f"x{k}": f"x{g_map[k]}" for k in g_map}
        fgf = {f"x{i}": f"x{g_map[f_map[i]]}" for i in f_map}
        # 0.5, not 0.55 (2026-07-26): a binary verdict's "always guess the
        # modal answer" floor is minimised at an exact 50/50 split; the old
        # 0.55 was a real (not sampling-noise) skew toward "functorial" that
        # kept the modal-guess baseline itself over the 50% shortcut bar.
        # D-16 (2026-08-01). `relabeling functor on a {n}-object composable pair`
        # vs `F(gf) declared ={decoy} at x{i0} on {n} objects`: `composable`,
        # `pair` and `relabeling` meant `functorial`, `at`/`gf`/`objects` meant
        # `violated`, and the decoy `x9{i0}` was a label the honest alphabet
        # (x20..x2{n-1}) can never produce -- the same `p_bad` defect 82.3 was
        # gated for. Both are fixed here: ONE surface template stating f, g and
        # the declared F(g∘f), and a decoy drawn from the real image alphabet so
        # the mismatch can only be found by composing Fg after Ff.
        preserved = rng.random() < 0.5
        cand = dict(fgf)
        if not preserved:
            i0 = rng.choice(list(f_map))
            current = g_map[f_map[i0]]
            cand[f"x{i0}"] = f"x{rng.choice([20 + j for j in range(n) if 20 + j != current])}"
        checks = [{"op": "functor_preserves_composite", "f": _fn(f_map), "g": _fn(g_map),
                   "Ff": _fn(ff), "Fg": _fn(fg), "Fgf": _fn(cand), "preserved": preserved}]
        answer = "functorial" if preserved else "violated"
        # F is the relabeling i↦xi, so Ff and Fg (which the trace replays) are
        # determined by f and g and need no separate lines in the question.
        surface = ("f " + _map_surface(f_map) + "; g " + _map_surface(g_map)
                   + "; F i↦xi; c=F(g∘f) " + _map_surface(cand))

    elif stage == "82.6":  # Naturality Squares (naturality_table)
        # Trace-shape + shallow-shortcut fix (2026-07-26): the renderer marks
        # position i 'wit' iff sigma[i] in {j0,j1}, independently per
        # position -- not just at the forced p0 -- so an identical
        # "witness=p0" surface collided across draws whose OTHER positions
        # differed (Tier-1 violation). The natural fix (disclose the full
        # witness set) turned out to hand the verdict to a keyword sniff
        # instead ("wit@" only ever appears in the broken branch -- measured
        # 100%). Disclosing sigma and the literal eta table (same wording in
        # BOTH branches, differing only in the drawn values) fixes both: shape
        # is forced because the table is forced, and there is no shortcut
        # cheaper than the naturality check itself (compare eta[P_sigma(i)]
        # against Q_sigma(i) for each i) because nothing pre-announces which
        # positions disagree.
        n = rng.randint(2, 3)
        sigma = [rng.randrange(n) for _ in range(n)]
        eta_src = {f"p{i}": f"q{i}" for i in range(n)}
        eta_dst = {f"P{j}": f"Q{j}" for j in range(n)}
        # 0.5, not 0.55 (2026-07-26): see 82.5's identical note -- the old
        # skew kept the modal-guess baseline itself over the shortcut bar.
        if rng.random() < 0.5:  # natural by construction
            ff = {f"p{i}": f"P{sigma[i]}" for i in range(n)}
            gf = {f"q{i}": f"Q{sigma[i]}" for i in range(n)}
            checks = [{"op": "naturality_table", "Ff": _fn(ff), "Gf": _fn(gf),
                       "eta_src": _fn(eta_src), "eta_dst": _fn(eta_dst), "natural": True}]
            # Renamed from "natural" (2026-07-26): "natural" is a literal
            # prefix of this stage's own title "Naturality Squares", which the
            # {subject} slot puts in EVERY phrasing -- a spurious ~50% verbatim
            # "leak" that is really a naming collision, not a copyable answer.
            # "commutes"/"broken" mirrors 82.3's near-identical commuting-square
            # verdict and shares no substring with the title.
            answer = "commutes"
            eta_txt = ",".join(f"P{j}->Q{j}" for j in range(n))
        else:  # swap two eta_dst targets
            j0, j1 = rng.sample(range(n), 2)
            sigma[0] = j0  # p0 routes through the swapped component
            ff = {f"p{i}": f"P{sigma[i]}" for i in range(n)}
            gf = {f"q{i}": f"Q{sigma[i]}" for i in range(n)}
            eta_bad = dict(eta_dst)
            eta_bad[f"P{j0}"], eta_bad[f"P{j1}"] = eta_bad[f"P{j1}"], eta_bad[f"P{j0}"]
            witnesses = sorted(i for i in range(n) if sigma[i] in (j0, j1))
            checks = [{"op": "naturality_table", "Ff": _fn(ff), "Gf": _fn(gf),
                       "eta_src": _fn(eta_src), "eta_dst": _fn(eta_bad), "natural": False,
                       "witness": f"p{witnesses[0]}"}]
            answer = "broken"
            eta_txt = ",".join(f"P{j}->{eta_bad[f'P{j}']}" for j in range(n))
        sigma_txt = ",".join(str(s) for s in sigma)
        surface = f"sigma=[{sigma_txt}]; eta:{eta_txt} on {n} elements"

    elif stage == "82.7":  # Universal Properties (quotient_factor_gate)
        # D-16 (2026-08-01). `k constant on the {n}-element fibers of q` vs `k
        # disagrees inside fiber a of q on {n} elements` -- `constant`/`fibers`/
        # `element` meant `factors`, `disagrees`/`inside`/`fiber` meant
        # `no_factor`. Both surfaces stated the VERDICT ("constant on the
        # fibers" IS "k factors through q") and neither ever showed q or k.
        #
        # Now both lanes state the two maps and nothing else, so the answer is
        # the fiber-constancy scan the trace performs. The fiber shape and the
        # induced values are drawn too: the old builder always put x=0,1 in fiber
        # a and always split it at x=1 with z0/z1, so even a stated table would
        # have had a fixed corruption site.
        n = rng.randint(3, 4)
        dom = list(range(n))
        # Both fibers nonempty by construction, so some fiber has >= 2 members
        # (n >= 3) and the splitting branch always has somewhere to split.
        size_a = rng.randint(1, n - 1)
        in_a = set(rng.sample(dom, size_a))
        q_map = {x: ("a" if x in in_a else "b") for x in dom}
        fiber_of = {"a": sorted(in_a), "b": [x for x in dom if x not in in_a]}
        vals = {"a": rng.choice(["z0", "z1"]), "b": rng.choice(["z0", "z1"])}
        k_map = {x: vals[q_map[x]] for x in dom}
        if rng.random() < 0.5:  # k constant on fibers -> factors, induced recomputed
            checks = [{"op": "quotient_factor_gate", "q": _fn(q_map), "k": _fn(k_map),
                       "factors": True, "induced": _fn(vals)}]
            answer = "factors"
        else:  # split one fiber -> no induced map can exist
            label = rng.choice([lab for lab in ("a", "b") if len(fiber_of[lab]) >= 2])
            x0 = rng.choice(fiber_of[label])
            k_map[x0] = "z1" if k_map[x0] == "z0" else "z0"
            checks = [{"op": "quotient_factor_gate", "q": _fn(q_map), "k": _fn(k_map),
                       "factors": False}]
            answer = "no_factor"
        surface = "q " + _map_surface(q_map) + "; k " + _map_surface(k_map)

    else:  # 82.8 Structure-Preserving Assembly -- C3: compose + functor + handoff
        n = rng.randint(2, 3)
        f_map = {i: 10 + rng.randrange(n) for i in range(n)}
        g_map = {10 + j: 20 + rng.randrange(n) for j in range(n)}
        h_map = {i: g_map[f_map[i]] for i in f_map}
        ff = {f"x{i}": f"x{f_map[i]}" for i in f_map}
        fg = {f"x{k}": f"x{g_map[k]}" for k in g_map}
        fgf = {f"x{i}": f"x{h_map[i]}" for i in f_map}
        # D-16 (2026-08-01). The violated lane appended `; F(gf) disagrees with
        # F(g)∘F(f) at x{i0}` -- `disagrees` IS the verdict, and `at`/`gf`/`x0`
        # appeared nowhere else, so the answer was readable from the wording.
        # The corrupted image was also the constant label `x_bad`, the same
        # never-otherwise-producible token 82.3/82.5 were fixed for; it was
        # invisible only because the surface did not state F(g∘f) at all.
        #
        # Both lanes now state f, g and the declared F(g∘f) in one template, with
        # the decoy drawn from the honest image alphabet x20..x2{n-1}.
        preserved = rng.random() < 0.5
        cand = dict(fgf)
        if not preserved:  # broken functor image: F(gf) != F(g) after F(f)
            i0 = rng.choice(list(f_map))
            cand[f"x{i0}"] = f"x{rng.choice([20 + j for j in range(n) if 20 + j != h_map[i0]])}"
        checks = [
            {"op": "finite_compose_eq", "f": _fn(f_map), "g": _fn(g_map),
             "composite": _fn(h_map), "composable": True},
            {"op": "functor_preserves_composite", "f": _fn(f_map), "g": _fn(g_map),
             "Ff": _fn(ff), "Fg": _fn(fg), "Fgf": _fn(cand), "preserved": preserved},
            {"op": "handoff_eq", "source": _fn(h_map), "target": _fn(h_map)},
        ]
        answer = "structure_preserved" if preserved else "structure_violated"
        surface = ("f " + _map_surface(f_map) + "; g " + _map_surface(g_map)
                   + "; F i↦xi; c=F(g∘f) " + _map_surface(cand))

    data = {
        "family": family, "case": case_name, "substage": stage, "answer": answer,
        "certifies_leaf": leaf, "check_id": _CHECK_IDS[82], "surface": surface, "checks": checks,
    }
    if stage == "82.8":
        # 82.8 renders THREE checks and measured 480/512 with a surface that
        # named no map at all. The D-16 repair above has to state f, g and the
        # declared F(g∘f), and `surface` is paid for twice -- once in the visible
        # question, once in the `given:` echo -- so the echo is dropped (the
        # 78.2/80.8 trade). The instance stays fully disclosed in the question,
        # which is where the contract requires it.
        data["restate_surface"] = False
    return family, answer, data


# ---------------------------------------------------------------------------
# Stage 83 -- cross-domain synthesis II
# ---------------------------------------------------------------------------


def _digits(value: Fraction | int) -> int:
    """Characters the trace renderers spend printing one exact rational.

    83.1, 83.5 and 83.8 are all bounded by DIGITS rather than by line count --
    their derivations have a fixed shape and only the numerals inside it grow --
    so each enumerates its instance space under a budget built from this.
    """

    value = Fraction(value)
    if value.denominator == 1:
        return len(str(value.numerator))
    return len(str(value.numerator)) + 1 + len(str(value.denominator))


# 83.8's instance space (D-12, 2026-08-01). `_pm_one_cov` drew ONE parameter
# from a six-value grid, so the stage had six instances at any number of draws.
# The support scale is a second parameter the maths never fixed at 1, and the
# probability grid was only coarse because a finer one costs digits -- so both
# are enumerated here under a budget calibrated on the widest instance the
# stage ALREADY shipped (s=1, p=1/12, cost 51, measured 499 tokens of a 512
# ceiling; the budget sits two below that at 49, which measured 504 over 1,000
# draws against the 506 the twelfths grid was already recorded at).
#
# This is the one stage in c1/c3/c4 that the budget genuinely bounds below what
# `scripts/audit_canned_instances.py` calls generating. The lanes that would
# break the bound are all schema changes rather than parameter widenings -- an
# asymmetric support (+-u, +-v) needs ((u^2-v^2)/2)^2 + (uv*t)^2 to be a
# rational square, which over this grid holds only at t in {0, +-1}, and it
# needs a different question schema (P(x=y) is meaningless when u != v), which
# is how D-16 tells get reintroduced. Reported as a bound, not fixed by
# inventing variety.
#
# RE-CALIBRATED 2026-08-01 after `restate_surface=False`. The budget was 49,
# buying 61 instances / 37 distinct answers at 504 measured tokens, and it was
# tight for a reason that had nothing to do with the mathematics: the surface
# was rendered TWICE (question and `given:` echo), so `_pm_one_cost` charged
# two digits for every digit spent disclosing the distribution. Dropping the
# echo both frees 25 tokens outright AND halves the marginal cost of a finer
# probability grid, which is where the instance space lives. The budget now
# buys 119 instances / 66 distinct answers -- 2.0x the instances and 1.8x the
# answers, with no derivation line touched and no instance shrunk.
#
# Calibrated by MEASUREMENT, not by the proxy: every candidate instance was
# forced in turn and tokenized through the training formatter at difficulty
# 1.0 (12 spins each). Worst-of-admitted by budget: 59 -> 500, 62 -> 505,
# 1.0 (60 spins each, every admitted instance forced in turn -- not 400 random
# draws, which at 149 instances would leave the worst one to luck).
# Worst-of-admitted by budget: 52 -> 500, 54 -> 503, 55 -> 506, 57 -> 512,
# 59 -> 512 (149 instances, but ZERO margin), 60 -> 518 (over).
#
# 54 is chosen over the 59 that still technically fits. 59 sits exactly on the
# ceiling, and 80.8 is already carried in `test_token_budget_repair.AT_THE_FLOOR`
# as the cautionary case of a stage parked there: it clips ~1/3000 draws and the
# file's own comment regrets it. 54 measures 503 -- MORE margin than the 504 the
# stage shipped with before this change -- while still doubling the instance
# space. The last 30 instances are not worth trading the guard for.
# 2026-09-05: re-calibrated for the one-operation-per-link renderer (every
# admitted integer-c instance forced in turn, 16 spins each): 28 -> 488,
# 29 -> 496, 30 -> 496, 32 -> 510, 33 -> 513 (over). 30 buys 22 instances /
# 17 distinct answers; the honest trace costs about 60 tokens more than the
# fused one and that is where the old 68 instances went.
_PM_ONE_PRINT_BUDGET = 30


def _pm_one_cost(scale: int, p: Fraction) -> int:
    """Characters this instance prints, counted where they are actually spent.

    The first three terms are the question surface (`pm-{s}, P(x=y)=...,
    P(x!=y)=...`) plus the support rows the `cov_matrix_psd` renderer lists;
    the rest are the derivation. The surface used to be weighted 2x throughout
    because `given:` echoed it -- that echo is gone (see `restate_surface`
    below the band-83 data dict), so the probabilities are charged once and the
    scale three times (surface, plus the two signed support coordinates).
    Getting this weighting wrong does not break the stage, it just admits the
    wrong instances first: the hard bound is the measured token ceiling.
    """
    agree = 2 * p
    second = Fraction(scale * scale)
    cov = second * (4 * p - 1)
    det = second * second - cov * cov
    return (3 * _digits(scale) + _digits(agree) + _digits(1 - agree)
            + 3 * _digits(second) + 3 * _digits(cov) + 2 * _digits(det)
            + _digits(2 * second) + _digits(4 * cov * cov)
            + _digits(2 * abs(cov)) + _digits(second + cov) + _digits(second - cov))


# 2026-09-05: the covariance c = s²(4p−1) must be an INTEGER. The renderers
# now write every ``=`` as one operation (see `_cov_matrix_psd` /
# `_eig_2x2_rational`), and a fractional c puts a common-denominator chain on
# each of \detΣ, D and λ -- measured 763 tokens worst case against the 512
# ceiling with the old grid. Integer c keeps the fraction arithmetic where the
# probabilities live (the marginal facts, E[x], σ₁₂) and lets the eigen lines
# be integer chains. Shrink the instance, not the derivation.
_PM_ONE_INSTANCES = tuple(
    (scale, p)
    for scale in range(1, 7)
    for p in sorted({Fraction(k, d) for d in range(2, 25) for k in range(1, d + 1)})
    if 0 < p <= Fraction(1, 2)
    if (Fraction(scale * scale) * (4 * p - 1)).denominator == 1
    if _pm_one_cost(scale, p) <= _PM_ONE_PRINT_BUDGET
)


def _pm_one_cov(rng: random.Random) -> tuple[Fraction, Fraction, list[dict]]:
    """Distribution on {(+-1,+-1)} with exact rational covariance c = 4p-1 and
    rational spectrum {1+c, 1-c}; returns (eig1, eig2, [cov check, eig check]).

    Kept at 4 atoms (unlike a 3-atom design): 2 atoms would force covariance
    rank <=1 (both points plus their mean collinear -> one eigenvalue always
    0), and a 3-atom family only admits a parametrised (multi-instance) zero
    mean by making the mean-correction quadratic in the free parameter,
    which blows up denominators (7/16, 15/16, ...) and is a NET LOSS on
    tokens versus the clean unit-variance form here. The actual length win
    for cov_matrix_psd is at the renderer (single-axis moments E[x]/E[y]/
    sigma_11/sigma_22 read off the AXIS MARGINAL, which p+q=1/2 keeps fixed
    at 2 terms regardless of p/q) -- see `_cov_matrix_psd` in
    verified_goal_steps_c4.py. sigma_12 is the one genuinely joint quantity
    and still needs all 4 atoms.
    """

    # Twelfths, and deliberately non-uniform. The answer downstream is
    # 1+|c| = 1+|4p−1|, which folds p and 1/2−p onto the SAME value, so a
    # uniform grid is automatically lopsided: the interior answers are hit
    # twice and the two endpoints (c=0 and c=1) once each. The old eighths grid
    # gave 3 answers with 51% on one of them.
    #
    # Doubling the two endpoint draws makes all four answers equally likely
    # (25% each) at no token cost. Sixteenths would give 5 answers at 26%, but
    # measured 515 tokens worst-case against the 512 ceiling -- the finer grid
    # pushes denominators through detΣ=1−c² and √D into 15/16-sized terms on
    # every line. Twelfths measure 506.
    #
    # psd holds throughout: |c|=|4p−1|<=1 for p in (0,1/2], so det=1−c²>=0.
    #
    # D-12 (2026-08-01): the grid is now `_PM_ONE_INSTANCES`, which carries the
    # support scale as well as p and is filtered by printed digits rather than
    # hand-chosen. The lopsidedness the comment above fixes is gone with the
    # hand-written grid -- with the scale in play, max_var = s**2*(1+|4p-1|)
    # takes 30 distinct values over 68 instances rather than 4 over 6, so
    # weighting the endpoints is no longer the lever it was.
    scale, p = rng.choice(_PM_ONE_INSTANCES)
    q = Fraction(1, 2) - p
    second = Fraction(scale * scale)  # E[x^2] = E[y^2] = s^2
    c = second * (4 * p - 1)  # E[xy] with E[x]=E[y]=0
    sigma = [[_frac(second), _frac(c)], [_frac(c), _frac(second)]]
    cov = {
        "op": "cov_matrix_psd",
        "support": [[scale, scale], [-scale, -scale], [scale, -scale], [-scale, scale]],
        "probs": [_frac(p), _frac(p), _frac(q), _frac(q)],
        "mean": [_frac(0), _frac(0)],
        "sigma": sigma,
        "psd": True,  # det = s^4 - c^2 >= 0 since |4p-1| <= 1
        # 83.8's question states P(x=y)=2p and P(x≠y)=2q, not the four atom
        # probabilities; the renderer cites those two instead of re-deriving
        # them from p and q, which the question never printed (2026-09-05).
        "agreement_given": True,
    }
    eig1, eig2 = second + c, second - c
    eig = {
        "op": "eig_2x2_rational", "m": sigma,
        "eigs": [_frac(eig1), _frac(eig2)],
        "vecs": [[1, 1], [1, -1]],
    }
    return eig1, eig2, [cov, eig]


def _ols_check(
    ts: list[int], ys: list[int], *, y_sum_given: bool = False
) -> tuple[Fraction, Fraction, dict]:
    """Exact least squares for rows [1, t]; returns (b0, b1, check).

    ``y_sum_given`` marks a question that states ``T=Σy`` (83.7), so the
    renderer cites T for Σy instead of re-adding the response vector."""

    n = len(ts)
    st = sum(ts)
    st2 = sum(t * t for t in ts)
    sy = sum(ys)
    sty = sum(t * y for t, y in zip(ts, ys))
    det = n * st2 - st * st  # > 0 for non-constant ts
    b0 = Fraction(st2 * sy - st * sty, det)
    b1 = Fraction(n * sty - st * sy, det)
    resid2 = sum((Fraction(y) - (b0 + b1 * t)) ** 2 for t, y in zip(ts, ys))
    check = {
        "op": "normal_equations_2x2",
        "A": [[1, t] for t in ts], "y": list(ys),
        "AtA": [[n, st], [st, st2]], "Aty": [sy, sty],
        "solution": [_frac(b0), _frac(b1)], "resid2": _frac(resid2), "unique": True,
    }
    if y_sum_given:
        check["y_sum_given"] = True
    return b0, b1, check


# 83.5's instance space. Colourings of an n-bead cycle under one of
#   * C_n, the full rotation group (rotation by j fixes k**gcd(j,n) colourings);
#   * C_d for a proper divisor d | n, generated by rotation by n/d (element j
#     is rotation by j*n/d, fixing k**gcd(j*n/d, n));
#   * D_n, rotations plus n reflections -- for odd n every reflection has
#     (n+1)/2 cycles; for even n, n/2 axes run through two beads ((n/2)+1
#     cycles) and n/2 through two edge midpoints (n/2 cycles).
# `_NECKLACE_MAX_FIXED` bounds the largest printed number (the identity's
# k**n) and `_NECKLACE_MAX_ORDER` bounds the length of the two rendered lists.
# Neither alone holds the trace inside the token ceiling, and measurement said
# so: 7 colours on 8 beads under D_8 passes both and measured 551 tokens,
# because the fixed-count list is written out FOUR times (the question, the
# `given:` echo, the Burnside average line and the sum line). The bound that
# matters is therefore the total DIGITS in that list --
# `_NECKLACE_PRINT_BUDGET`, calibrated at 40 against the pre-repair worst
# instance's 7 and the 275 tokens it measured.
_NECKLACE_MAX_FIXED = 10**7
_NECKLACE_MAX_ORDER = 16
_NECKLACE_MAX_COLOURS = 60
_NECKLACE_MAX_BEADS = 16
_NECKLACE_PRINT_BUDGET = 40


def _cyclic_fixed(colours: int, beads: int, order: int) -> list[int]:
    step = beads // order
    return [colours ** math.gcd(j * step, beads) for j in range(order)]


def _dihedral_fixed(colours: int, beads: int) -> list[int]:
    rotations = _cyclic_fixed(colours, beads, beads)
    if beads % 2:
        reflections = [colours ** ((beads + 1) // 2)] * beads
    else:
        reflections = ([colours ** (beads // 2 + 1)] * (beads // 2)
                       + [colours ** (beads // 2)] * (beads // 2))
    return rotations + reflections


def _necklace_print_cost(fixed: list[int]) -> int:
    return sum(len(str(value)) for value in fixed)


# 83.1's two lanes, both enumerated under a printed-digit budget calibrated on
# the widest instance the stage already shipped (D-12, 2026-08-01). Before this
# the comonotone lane drew 2 of 5 integers (20 instances) and the zero-mean lane
# 2 scales x 6 twelfths (12), so the whole stage replayed 32 problems. Both
# lanes render a FIXED twelve-line moment/eigen derivation, so what decides
# whether an instance fits the 512-token ceiling is the digits inside those
# lines, not which lane or how many atoms -- and 83.1 measured 504 tokens
# worst-of-400 before the widening, i.e. eight tokens of headroom.
#
# Comonotone lane: atoms (a,a) and (b,b) at 1/2 each. mu = (a+b)/2 and
# V = (a-b)^2/4, and the mean correction mu^2 is what the trace prints three
# times, so a pair is admitted on its digits rather than on a coordinate bound:
# (-12,12) costs less than (-2,-1) did, because its mean is 0.
# 2026-09-05 (one-operation-per-link renderer, even a−b only, every instance
# forced, 40 spins): 12 -> 476, 14 -> 491, 15 -> 504, 16 -> 511. 14 buys 134
# pairs / 7 distinct answers.
_COMONOTONE_PRINT_BUDGET = 14
# Zero-mean lane: atoms (+-s, +-s) with P(agree) = 2p. Same calibration --
# (s=2, p=1/12) is the pre-repair worst and its cost is the budget.
# 2026-09-05 (one-operation-per-link renderer, integer c only, every instance
# forced, 40 spins): 25 -> 488, 26 -> 497, 27 -> 500, 28 -> 507. 26 buys 26
# instances / 18 distinct answers.
_ZERO_MEAN_PRINT_BUDGET = 26


def _comonotone_cost(a: int, b: int) -> int:
    mean = Fraction(a + b, 2)
    var = Fraction((a - b) ** 2, 4)
    return (_digits(a) + _digits(b) + 2 * _digits(mean) + _digits(mean * mean)
            + 3 * _digits(var) + _digits(2 * var))


def _zero_mean_cost(scale: int, p: Fraction) -> int:
    q = Fraction(1, 2) - p
    second = Fraction(scale * scale)
    cov = second * (4 * p - 1)
    return (4 * _digits(scale) + 2 * _digits(p) + 2 * _digits(q)
            + _digits(second) + _digits(cov) + _digits(second * second - cov * cov)
            + _digits(second + cov) + _digits(second - cov))


# 2026-09-05: a−b even, so the mean and the variance V=(a−b)²/4 are integers
# and the mean correction −μ·μ is an integer product rather than a quarter
# (same reason as `_PM_ONE_INSTANCES`: the one-operation-per-link renderer).
_COMONOTONE_INSTANCES = tuple(
    (a, b)
    for a in range(-12, 13)
    for b in range(-12, 13)
    if a != b and (a - b) % 2 == 0 and _comonotone_cost(a, b) <= _COMONOTONE_PRINT_BUDGET
)

_ZERO_MEAN_INSTANCES = tuple(
    (scale, p)
    for scale in range(1, 7)
    for p in sorted({Fraction(k, d) for d in range(2, 25) for k in range(1, d + 1)})
    if 0 < p <= Fraction(1, 2)
    if (Fraction(scale * scale) * (4 * p - 1)).denominator == 1  # see _PM_ONE_INSTANCES
    if _zero_mean_cost(scale, p) <= _ZERO_MEAN_PRINT_BUDGET
)


def _enumerate_necklace_instances() -> tuple:
    out = []
    for beads in range(3, _NECKLACE_MAX_BEADS + 1):
        for colours in range(2, _NECKLACE_MAX_COLOURS + 1):
            if colours**beads > _NECKLACE_MAX_FIXED:
                break
            candidates = []
            for order in range(2, beads + 1):
                if beads % order:
                    continue
                fixed = _cyclic_fixed(colours, beads, order)
                label = ("rotation" if order == beads
                         else f"rotation by {beads // order} (order {order})")
                candidates.append((colours, beads, label, tuple(fixed), order))
            if 2 * beads <= _NECKLACE_MAX_ORDER:
                candidates.append((colours, beads, "rotation+reflection",
                                   tuple(_dihedral_fixed(colours, beads)), 2 * beads))
            out += [row for row in candidates
                    if _necklace_print_cost(list(row[3])) <= _NECKLACE_PRINT_BUDGET]
    for colours, beads, label, fixed, order in out:
        # Burnside's lemma makes the average an integer; the oracle rejects a
        # payload where it is not, so an arithmetic slip here would surface as a
        # certification failure rather than a wrong answer. Asserted anyway --
        # this table is built once at import and a silent `continue` would hide
        # exactly the bug worth catching.
        assert sum(fixed) % order == 0, (colours, beads, label)
        assert len(fixed) == order, (colours, beads, label)
    return tuple(out)


_NECKLACE_INSTANCES = _enumerate_necklace_instances()


def _law_surface_83_1(support: list, probs: list) -> str:
    """``(1,1)@1/12,(-1,-1)@1/12,...`` -- the joint law, one atom per row.

    Band-local (83.1 only) on purpose: 83.8 reuses ``_pm_one_cov`` but answers a
    different question (max spectrum), so its surface is not this one and the
    two must be free to move apart. ``probs`` arrives in the oracle's [num, den]
    encoding, the same form :func:`_frac` produces, so the question and the
    ``cov_matrix_psd`` payload cannot disagree about the distribution.
    """

    atoms = [((int(point[0]), int(point[1])), Fraction(p[0], p[1])) for point, p in zip(support, probs)]
    # 2026-09-05: an atom and its negation with the same probability print
    # once as `±(6,6)@3/16`. The zero-mean lane's four atoms come in two such
    # pairs, which halves the surface (about 22 tokens on the question) --
    # room the one-operation-per-link renderer needed. The comonotone lane's
    # atoms have no such partner and print as before.
    out: list[str] = []
    done: set[int] = set()
    for index, (point, prob) in enumerate(atoms):
        if index in done:
            continue
        mirror = next(
            (j for j, (q, pr) in enumerate(atoms)
             if j not in done and j != index and q == (-point[0], -point[1]) and pr == prob),
            None,
        )
        if mirror is not None and point != (0, 0):
            done.add(mirror)
            head = point if (point[0], point[1]) > (-point[0], -point[1]) else (-point[0], -point[1])
            out.append(f"±({head[0]},{head[1]})@{_fstr(prob)}")
        else:
            out.append(f"({point[0]},{point[1]})@{_fstr(prob)}")
        done.add(index)
    return ",".join(out)


def _synthesis83_data(stage: str, title: str, case_name: str, rng: random.Random):
    family = "verified_synth_" + stage.replace(".", "_")
    leaf = "L_syn"

    if stage == "83.1":  # Probability + LinAlg (cov_matrix_psd + eig_2x2_rational)
        # D-16 (2026-08-01). The two lanes were DESCRIBED in different words --
        # "point mass at (s,s), zero covariance" against "pm-one, E[xy]=c" --
        # so each of `point`, `mass`, `zero`, `covariance` and `at` appeared in
        # 91 of 384 distinct questions and meant `eigs=0,0` every single time.
        # One word answered the stage; no moment was ever computed.
        #
        # Two further defects were riding on the same branch and are fixed with
        # it, because removing only the vocabulary would have left both:
        #   * the degenerate lane's answer was the CONSTANT `eigs=0,0`, so even
        #     its point coordinates were tells (`2` -> 28 questions, `3` -> 21,
        #     both always `eigs=0,0`); and
        #   * the other lane's surface stated E[xy]=c while its answer is
        #     1±c -- the answer one addition away from the question.
        #
        # Both lanes now state the LAW itself through one template, so Σ has to
        # be built from the moments before any eigenvalue exists, and the
        # degenerate lane became a comonotone two-point law whose answer moves.
        if rng.random() < 0.3:
            # x=y on the support => Σ=V·[[1,1],[1,1]] is rank 1 and detΣ=0.
            # That is the PSD BOUNDARY -- the same lesson the point mass
            # carried -- except 2V=2r(1-r)(a-b)² moves with the instance
            # instead of being 0 forever.
            #
            # The two atoms are equiprobable, and that is a TOKEN-BUDGET
            # ruling, not an arbitrary one. An uneven split (1/4, 3/4) puts
            # sixteenths through the mean correction on every one of the five
            # moment lines -- `σ₁₁=(−1)²·1/4+(−2)²·3/4−49/16=3/16` -- and
            # measured 520/512, i.e. it truncated the answer block on 48 of
            # 2,000 draws. At 1/2 the same line is `…−9/4=1/4`. This is the
            # standard "shrink the instance, not the derivation" trade.
            #
            # `1/2` is safe to fix here only because the pm-one lane below can
            # also print it (its grid includes p=1/2, at which q=0): a
            # probability appearing in exactly ONE lane would be the same
            # one-token shortcut this repair exists to remove. That coupling is
            # load-bearing -- do not narrow the pm-one grid away from 1/2
            # without giving this lane its own overlap back.
            # D-12 (2026-08-01): 2 of 5 integers was 20 instances. The pair now
            # comes from `_COMONOTONE_INSTANCES`, which admits every a != b in
            # [-12,12] whose mean correction and variance print no wider than
            # the pre-repair worst pair did. a != b still keeps V > 0.
            a, b = rng.choice(_COMONOTONE_INSTANCES)
            r = Fraction(1, 2)
            support = [[a, a], [b, b]]
            probs = [_frac(r), _frac(1 - r)]
            mu = r * a + (1 - r) * b
            var = r * a * a + (1 - r) * b * b - mu * mu  # = r(1-r)(a-b)²
            sigma = [[_frac(var), _frac(var)], [_frac(var), _frac(var)]]
            checks = [
                {"op": "cov_matrix_psd", "support": support, "probs": probs,
                 "mean": [_frac(mu), _frac(mu)], "sigma": sigma, "psd": True},
                # Σ(1,1)=2V(1,1) and Σ(1,-1)=0·(1,-1): the rank-1 spectrum,
                # exact for every V the draw can produce.
                {"op": "eig_2x2_rational", "m": sigma,
                 "eigs": [_frac(2 * var), _frac(0)], "vecs": [[1, 1], [1, -1]]},
            ]
            answer = f"eigs={_fstr(2 * var)},0"
        else:
            # Zero-mean lane, built here rather than through the shared
            # `_pm_one_cov`, which stays exactly as 83.8 needs it. 83.1 needs a
            # SECOND parameter and 83.8 does not, for a reason specific to this
            # stage's answer: with the law itself now in the question (above),
            # a single printed probability would determine λ(Σ) outright.
            # Measured: at scale 1 the token `1/4` appeared in 69 distinct
            # questions and meant `eigs=1,1` every time, because p=1/4 is the
            # one grid value with p=q, so the printed fraction IS the answer.
            # 83.8 answers max|λ|=1+|c|, a different function with a different
            # collision set, so the two grids are not the same problem and the
            # helper must not be bent to serve both.
            #
            # Scaling the support to ±s decouples them without deleting any
            # case: p=1/4 (Σ=s²I, the independent draw) and p=1/2 (detΣ=0, the
            # PSD boundary) both survive and now carry two answers each.
            # E[x]=E[y]=0 by symmetry, so σ=E[xy] with NO mean correction --
            # which is exactly the coverage the comonotone lane above supplies
            # and this one cannot.
            # D-12 (2026-08-01): 2 scales x 6 twelfths was 12 instances, and the
            # twelfths grid was hand-chosen to balance a 4-value answer set that
            # a wider (s, p) space no longer has. `_ZERO_MEAN_INSTANCES` admits
            # every scale/probability pair printing no wider than the old worst.
            s, p = rng.choice(_ZERO_MEAN_INSTANCES)
            q = Fraction(1, 2) - p
            c = s * s * (4 * p - 1)  # = E[xy]; |4p−1| <= 1 so detΣ >= 0
            m2 = Fraction(s * s)
            support = [[s, s], [-s, -s], [s, -s], [-s, s]]
            probs = [_frac(p), _frac(p), _frac(q), _frac(q)]
            sigma = [[_frac(m2), _frac(c)], [_frac(c), _frac(m2)]]
            checks = [
                {"op": "cov_matrix_psd", "support": support, "probs": probs,
                 "mean": [_frac(0), _frac(0)], "sigma": sigma, "psd": True},
                {"op": "eig_2x2_rational", "m": sigma,
                 "eigs": [_frac(m2 + c), _frac(m2 - c)], "vecs": [[1, 1], [1, -1]]},
            ]
            answer = f"eigs={_fstr(m2 + c)},{_fstr(m2 - c)}"
        surface = "P: " + _law_surface_83_1(support, probs)

    elif stage == "83.2":  # Optimization + LinAlg (normal_equations_2x2)
        # D-16 (2026-08-01). The rejecting lane described ITSELF rather than
        # its instance -- `prop_cols(factor=2), singular NᵀN` -- so `singular`,
        # `prop_cols`, `factor` and even the `N` of `NᵀN` each appeared in 108
        # distinct questions and meant `no_unique_solution` every time. The
        # word `singular` IS the verdict the determinant is supposed to
        # establish.
        #
        # It was also UNGROUNDED, which the tell was hiding: the design was
        # rows [a, k·a] over a hardcoded base [1,2,−1] with a RANDOM y, and
        # neither the base nor y was ever stated. Every AᵀA / Aᵀy number in the
        # derivation was unguessable from the question. Deleting the tell alone
        # would have left that, which is strictly worse than a copyable answer
        # (D-11) -- so both lanes now state the design and the response.
        #
        # The rejecting lane moves INTO the accepting lane's [1, t] family
        # rather than keeping a separate shape: for that design
        # det(AᵀA)=3Σt²−(Σt)², which is 0 exactly when the three t agree, so a
        # constant regressor column is the rank-deficient case and the two
        # lanes are now one template that differs only in its numbers.
        ts = rng.sample(range(-3, 6), 3)
        ys = [rng.randint(-4, 6) for _ in ts]
        # 0.3, deliberately NOT the 0.5 the binary-verdict stages use: the
        # accepting lane's answer is a value (278 distinct betas were measured
        # over 400 draws) while the rejecting lane's is the single constant
        # `no_unique_solution`, so the rejecting share IS the stage's
        # modal-answer floor. Pushing it to 0.5 would halve the answer entropy
        # to buy a balance this stage does not need -- an even split minimises
        # the guess floor only when BOTH lanes are single answers.
        if rng.random() < 0.3:  # rank-deficient: constant regressor column
            ts = [ts[0]] * 3
        if len(set(ts)) == 1:
            total = sum(ys)
            checks = [{
                "op": "normal_equations_2x2", "A": [[1, ts[0]] for _ in ts], "y": ys,
                "AtA": [[3, 3 * ts[0]], [3 * ts[0], 3 * ts[0] * ts[0]]],
                "Aty": [total, ts[0] * total],
                "unique": False,
            }]
            answer = "no_unique_solution"
        else:
            b0, b1, check = _ols_check(ts, ys)
            checks = [check]
            answer = f"beta=({_fstr(b0)},{_fstr(b1)})"
        # Square brackets, not parentheses: the answer is `beta=(b0,b1)`, and a
        # parenthesised pair in the surface is how a coincidental `(3,0)` would
        # read as a D-15 leak to the gate that scans for it.
        surface = f"3-row design t={ts}, y={ys}"

    elif stage == "83.3":  # Algebra + NT (mod reuse: CRT residue system)
        m1, m2 = rng.choice([(3, 5), (5, 7), (4, 9), (3, 8), (5, 8)])
        v = rng.randint(10, 200)
        r = v % (m1 * m2)
        checks = [
            {"op": "mod", "value": v, "modulus": m1, "equals": v % m1},
            {"op": "mod", "value": v, "modulus": m2, "equals": v % m2},
            {"op": "mod", "value": v, "modulus": m1 * m2, "equals": r},
        ]
        answer = f"x={r} mod {m1 * m2}"
        surface = f"v={v} reduced mod {m1} and {m2}, combined mod {m1 * m2}"

    elif stage == "83.4":  # Analysis + Optimization (bounded_square_min reuse)
        # D-12 (2026-08-01). 10 left endpoints x 5 widths = 50 instances,
        # saturated at 400 draws. `bounded_square_min` renders ONE line for the
        # whole range (the minimiser and its square, not a scan -- see
        # `verified_goal_steps_c4`), and the two `compare_ge` gates render one
        # line each, so a wider range costs digits and nothing else: the stage
        # measured 263 tokens worst-of-400 against a 512 ceiling.
        lo = rng.randint(-20, 14)
        hi = lo + rng.randint(2, 14)
        minimum = min(x * x for x in range(lo, hi + 1))
        checks = [
            {"op": "bounded_square_min", "lo": lo, "hi": hi, "minimum": minimum},
            {"op": "compare_ge", "left": lo * lo, "right": minimum},
            {"op": "compare_ge", "left": hi * hi, "right": minimum},
        ]
        answer = f"min={minimum}"
        surface = f"x^2 over integer range [{lo},{hi}]"

    elif stage == "83.5":  # Discrete + Algebra (burnside reuse: k-color necklaces)
        # D-12 (2026-08-01). The WORST generator in the corpus: `n` was drawn
        # from four values and everything else was fixed, so 83.5 produced
        # exactly FOUR distinct problems at any number of draws.
        #
        # Three parameters were being held constant for no reason the
        # mathematics requires -- the colour count, the bead count, and the
        # group -- and `_NECKLACE_INSTANCES` enumerates all three. The binding
        # constraint is the 512-token ceiling, not the maths: `burnside` and
        # `sum` each render ONE line listing every group element's fixed count
        # (see `verified_goal_steps_c4._burnside`), and the same list is printed
        # in the surface, so the cost is linear in |G| and in the digits of
        # k**n. 83.5 measured 275 tokens worst-of-400 before this, which is why
        # a 16-token band headroom figure does not apply to it.
        colours, beads, group_label, fixed, order = rng.choice(_NECKLACE_INSTANCES)
        orbits = sum(fixed) // order  # exact by Burnside (integrality asserted below)
        checks = [
            {"op": "burnside", "fixed_counts": list(fixed), "group_order": order,
             "equals": orbits},
            {"op": "sum", "values": list(fixed), "equals": sum(fixed)},
        ]
        answer = f"orbits={orbits}"
        surface = (f"{colours}-color necklaces on {beads} beads under "
                   f"{group_label}, fixed={list(fixed)}")

    elif stage == "83.6":  # Complex + Geometry (circle/dot reuse: rotation by i)
        # D-12 (2026-08-01), two defects.
        #
        # (1) TRACE SHAPE. The probe below was appended on 40% of draws and the
        #     question said nothing about it, so the SAME question rendered
        #     three eval lines on some draws and four on others -- measured 65
        #     of the stage's 80 surfaces carrying two different trace bodies.
        #     That is a Tier-1 contract violation: the question must fix the
        #     shape. The probe is now always present AND stated, so the shape is
        #     constant and the extra membership test is grounded.
        # (2) INSTANCE SPACE. z ran over a 9x9 lattice = 80 instances (the two
        #     (0,0) draws fold onto (1,0)), saturated at 400. Every check
        #     renders one line whatever the coordinates are, so the lattice
        #     widens for the price of digits alone.
        a = rng.randint(-9, 9)
        b = rng.randint(-9, 9)
        if (a, b) == (0, 0):
            a = 1
        r2 = a * a + b * b
        # The probe is drawn ON the circle half the time so its verdict is a
        # real computation both ways: an always-off probe would render a
        # constant `!=` line. The on-circle candidates are the lattice points
        # the symmetry group of z generates, minus the two the checks above
        # already test, so the probe never duplicates an existing line.
        ring = sorted(
            {(a, b), (-a, -b), (b, a), (-b, -a), (b, -a), (-b, a), (a, -b), (-a, b)}
            - {(a, b), (-b, a)}
        )
        if ring and rng.random() < 0.5:
            probe = rng.choice(ring)
        else:
            probe = (a, b)
            while probe[0] * probe[0] + probe[1] * probe[1] == r2:
                probe = (rng.randint(-9, 9), rng.randint(-9, 9))
        px, py = probe
        checks = [
            {"op": "circle_membership", "center": [0, 0], "point": [a, b],
             "radius2": r2, "expected": True},
            {"op": "circle_membership", "center": [0, 0], "point": [-b, a],
             "radius2": r2, "expected": True},
            {"op": "dot_zero", "u": [a, b], "v": [-b, a], "expected": True},
            {"op": "circle_membership", "center": [0, 0], "point": [px, py],
             "radius2": r2, "expected": px * px + py * py == r2},
        ]
        answer = f"|iz|^2={r2}"
        # `radius2={r2}` IS the answer. The rotation image is kept -- it is the
        # premise the membership and orthogonality checks are about -- but the
        # squared radius is what the trace computes from z.
        surface = f"z=({a},{b}) rotated by i to ({-b},{a}), probe=({px},{py})"

    elif stage == "83.7":  # Statistics + Optimization (OLS argmin + sufficient statistic)
        ts = list(range(4))
        ys = [rng.randint(-4, 8) for _ in ts]
        b0, b1, check = _ols_check(ts, ys, y_sum_given=True)
        checks = [
            check,
            {"op": "sum", "values": ys, "equals": sum(ys)},  # sufficient statistic T
        ]
        answer = f"beta=({_fstr(b0)},{_fstr(b1)})"
        surface = f"grid t=0..3, y={ys}, T={sum(ys)}"

    else:  # 83.8 Three-Domain Assembly -- moments -> eigen -> Rayleigh chain
        # NOTE token-budget pass (2026-07-25): this used to also carry a
        # `handoff_eq(source=sigma, target=sigma)` step between the eigen and
        # Rayleigh links. Measured against build_certification_report with
        # policy="olympiad_certified": achieved level is C2_proof_leaf with OR
        # without that check (verified empirically, both accept, both C2 --
        # the docstring's "C3 via title-triggered assembly" is NOT actually
        # reached by this single-leaf builder, so the check wasn't load-
        # bearing for level either way). It compared sigma to itself -- the
        # same matrix the eig step just consumed and already renamed Σ -- so
        # it certified an identity, not a new fact, and was a genuinely
        # duplicated line per the token-budget standard. Dropped to clear the
        # 512-token ceiling; the moments->eigen link is still visible via the
        # eig_2x2_rational renderer referencing σ₁₁/σ₂₂/\\detΣ directly.
        eig1, eig2, base_checks = _pm_one_cov(rng)
        eigs = [eig1, eig2]
        top = max(eigs)
        checks = base_checks + [
            {"op": "rayleigh_max", "eigs": [_frac(e) for e in eigs], "max": _frac(top)},
        ]
        answer = f"max_var={_fstr(top)}"
        # The question used to print `spectrum {eig1},{eig2}` and then ask for
        # max_var -- taking the larger of two numbers it had just been handed.
        # Measured over 400 draws that scored 365/400 (91%), so the entire
        # covariance -> determinant -> characteristic polynomial -> eigenvalue
        # derivation below it was decorative: the answer never depended on it.
        # The question now states the distribution and nothing downstream of it,
        # which is what the trace already derives step by step.
        # Stated as the agreement probability rather than per-atom: the support
        # is symmetric, so P(x=y) and P(x≠y) pin the distribution exactly, in
        # half the characters of four P(±1,±1) terms -- and the surface is
        # rendered twice (question and `given:`), so its length counts double.
        # These are also literally the two numbers the σ₁₂ line already uses
        # (`σ₁₂=1·7/8+(−1)·1/8−0`), so nothing on the trace is now ungrounded.
        # The scale joins the two probabilities in the same slot it always
        # occupied implicitly ("pm-one" WAS a statement of it, fixed at 1). Both
        # are read back off the payload rather than recomputed, so the question
        # and the `cov_matrix_psd` check cannot disagree about the law.
        pr = base_checks[0]["probs"]
        agree = 2 * Fraction(*pr[0])
        pm_scale = base_checks[0]["support"][0][0]
        surface = (f"pm-{pm_scale}, P(x=y)={_fstr(agree)}, "
                   f"P(x≠y)={_fstr(1 - agree)}")

    data = {
        "family": family, "case": case_name, "substage": stage, "answer": answer,
        "certifies_leaf": leaf, "check_id": _CHECK_IDS[83], "surface": surface, "checks": checks,
    }
    if stage == "83.1":
        # Stating the LAW (rather than the word "point mass" or the single
        # number E[xy]) is what removed the D-16 vocabulary tell, and it costs
        # ~49 tokens -- which took the stage from 444 to 542 against a 512
        # ceiling that truncates from the RIGHT, i.e. it was eating the <|A|>
        # block on 46 of 1,000 draws. The instance cannot shrink further: the
        # four atoms ARE the distribution the moments are taken over, and the
        # comonotone lane is already down to two. So the redundant copy goes
        # instead -- the question discloses the law, `given:` no longer repeats
        # it verbatim. Same trade 78.2/78.9 made under D-11.
        data["restate_surface"] = False
    if stage == "83.8":
        # 2026-08-01. Same trade, applied a second time to the stage the
        # `_PM_ONE_PRINT_BUDGET` comment below describes as bounded. It was
        # bounded by a budget that PAID FOR THE ECHO: `_pm_one_cost` charges the
        # surface twice because the surface was rendered twice, so every digit
        # spent disclosing the distribution cost two digits of instance space.
        # Measured redundant, not merely repetitive: over 300 draws the `given:`
        # tail is a substring of the question 300/300 times, so the echo carries
        # no character the model has not already read. Nothing parses it -- no
        # oracle in `certification/` reads `given:` for bands 71-84, which
        # recompute from `cert_payload` (the calculus/ml_math `given: family=`
        # fallbacks read the family, which stays).
        data["restate_surface"] = False
    return family, answer, data


# ---------------------------------------------------------------------------
# Stage 84 -- broad proof and verification capstone
# ---------------------------------------------------------------------------



# 84.2's theorem bank. Each row is a real single-variable theorem over f on
# [a,b], keyed by its hypothesis set; the stage's exercise is deciding whether
# the evidence discharges that set, so a row earns its place by having
# hypotheses that can genuinely fail independently -- not by being a longer
# name for a theorem already here.
#
# THE PRECONDITION SET MUST BE UNIQUE PER ROW. The renderer recovers the
# conclusion from the set alone (`verified_goal_steps_c4._CONCLUSION`) and the
# oracle recovers the theorem NAME from it (`_answer_bind_c81_84._LEDGER_NAMES`),
# so two theorems sharing a hypothesis set would make one of them render the
# other's conclusion and certify against the other's answer. That is why EVT
# sits on {continuous_on_ab} alone rather than gaining a `compact_domain`
# co-hypothesis: C⁰[a,b] already names the compact interval, so the extra row
# would have been ceremony, and it would have collided with nothing only by
# accident.
#
# WIDENED 2026-08-01 (D-12). Three ledgers x their subset lattices was 16
# instances and 6 answers -- saturated inside 400 draws. The previous comment
# recorded the blocker as "the renderer, which this file does not own"; that is
# no longer true of this change, so all three tables move together and
# `tests/certification/test_hypothesis_ledger_tables.py` pins them to each
# other. 9 ledgers -> 2**3 x 3 + 2**2 x 4 + 2 x 2 = 44 instances, 18 answers.
_LEDGERS = {
    "rolle": ("continuous_on_ab", "differentiable_on_ab", "equal_endpoints"),
    "mvt": ("continuous_on_ab", "differentiable_on_ab"),
    "ivt": ("continuous_on_ab", "sign_change"),
    # f′≡0 on (a,b) => f constant on [a,b]; f′>0 => f strictly increasing.
    # Both are MVT corollaries and both genuinely need the continuity on the
    # CLOSED interval to reach the endpoints, so all three hypotheses can fail.
    "constant_test": ("continuous_on_ab", "differentiable_on_ab", "zero_derivative"),
    "increasing_test": ("continuous_on_ab", "differentiable_on_ab", "positive_derivative"),
    # Brouwer in one dimension: a continuous self-map of [a,b] has a fixed
    # point. The self-map hypothesis is independent of continuity in both
    # directions, which is what makes it a ledger row rather than a restatement.
    "brouwer": ("continuous_on_ab", "self_map"),
    # Continuous + strictly monotone => a continuous inverse on the image.
    # Monotonicity is what `increasing_test` concludes, so the bank chains.
    "inverse_1d": ("continuous_on_ab", "strictly_monotone"),
    # Single-hypothesis rows. EVT needs only continuity on [a,b]; Darboux needs
    # only differentiability (NOT continuity of f′ -- that is the whole point of
    # the theorem, and stating it with a continuity hypothesis would be wrong).
    "evt": ("continuous_on_ab",),
    "darboux": ("differentiable_on_ab",),
}

_LEDGER_EVIDENCE = {
    "continuous_on_ab": "polynomial on [a,b]",
    "differentiable_on_ab": "polynomial on (a,b)",
    "equal_endpoints": "f(a)=f(b)",
    "sign_change": "f(a)<0<f(b)",
    "zero_derivative": "f'=0 on (a,b)",
    "positive_derivative": "f'>0 on (a,b)",
    # Strict monotonicity is evidenced by the derivative sign rather than by
    # restating itself: `increasing_test` is the theorem that licenses this
    # step, so the bank's own rows justify the evidence it cites.
    "strictly_monotone": "f'>0 on (a,b)",
    "self_map": "f([a,b]) subset [a,b]",
}


# 84.6's instance space: every (a, m) with 2 <= a < m, gcd(a, m) = 1 and
# a**2 != 1 mod m. The last clause is the leak filter documented at the call
# site -- a self-inverse unit answers with the number the question states.
_INVERSE_INSTANCES = tuple(
    (a, m)
    for m in range(7, 61)
    for a in range(2, m)
    if math.gcd(a, m) == 1 and (a * a) % m != 1
)


def _induction_closed(family: str, n: int, r: Fraction | None) -> Fraction:
    """Closed forms matching the oracle's replay identities exactly."""

    if family == "sum_odd_square":
        return Fraction(n * n)
    if family == "sum_first_n":
        return Fraction(n * (n + 1), 2)
    if family == "sum_squares":
        return Fraction(n * (n + 1) * (2 * n + 1), 6)
    assert family == "geometric_sum" and r is not None
    return (r ** (n + 1) - 1) / (r - 1)


def _broad84_data(stage: str, title: str, case_name: str, rng: random.Random):
    family = "verified_broad_" + stage.replace(".", "_")
    leaf = "L_brd"

    if stage == "84.1":  # Typed Decomposition (BFS layer ledger, fully replayed)
        n = rng.randint(4, 7)
        edges = [[rng.randrange(i), i] for i in range(1, n)]  # random tree
        if rng.random() < 0.5:
            u, v = rng.sample(range(n), 2)
            if [u, v] not in edges and [v, u] not in edges:
                edges.append([u, v])
        frontiers, reachable = _bfs(edges, 0)
        checks = [
            {"op": "bfs_frontiers", "edges": edges, "start": 0,
             "frontiers": frontiers, "reachable": reachable},
            {"op": "sum", "values": [len(f) for f in frontiers], "equals": len(reachable)},
        ]
        answer = f"layers={len(frontiers)}"
        # Disclose the EDGE SET, not just the count: BFS-layer depth is a function of
        # the tree structure, which the edge count alone does not determine (sibling
        # 74.2 inlines edges the same way). Without this the answer is unguessable.
        edge_txt = ";".join(f"{u}-{v}" for u, v in edges)
        surface = f"graph 0..{n - 1}, edges={edge_txt}, BFS_layers@0"

    elif stage == "84.2":  # Hypothesis Ledger (hypothesis_ledger_bind)
        # D-16 (2026-08-01). The lanes read `{name} ledger, 3 preconditions all
        # bound` and `{name} ledger, unbound precondition equal_endpoints` --
        # two different sentences for two verdicts, so the verdict was the
        # sentence. Measured: `sign_change` in 32 distinct questions always
        # meant `ivt_blocked`, `equal_endpoints` in 16 always `rolle_blocked`,
        # and `3` in 70 always `rolle_applies` (only Rolle has three
        # preconditions, so the COUNT named the theorem and the count only ever
        # appeared on the accepting side).
        #
        # A precondition name is a given, not a verdict; the defect was that it
        # appeared only when it was MISSING. Both lanes now list the required
        # set and the evidence set in the same two slots, so every precondition
        # name appears on both sides of the verdict and deciding it is a set
        # comparison -- which is what a hypothesis ledger IS.
        name = rng.choice(sorted(_LEDGERS))
        pre = list(_LEDGERS[name])
        # 0.5, not 0.55: applies/blocked is a binary verdict within each
        # theorem, and a binary verdict's always-guess-the-modal-answer floor
        # is minimised at an exact split (82.5's ruling). The blocked branch
        # then draws a uniform NONEMPTY subset of the preconditions to leave
        # unbound -- drawing per-precondition instead would drop none at all
        # some of the time (measured 68/32 against the 50/50 this line asks
        # for, and worse for Rolle's three preconditions than for IVT/MVT's
        # two, so it skewed per theorem as well).
        #
        # D-12 (2026-08-01). 3 theorems x (all bound, or exactly ONE
        # precondition dropped) was a 10-instance space, seen out inside 400
        # draws. Dropping any subset is the same exercise -- the op already
        # accepts and demands an exact `unbound` citation of whatever is
        # missing, and the renderer emits one `gap:` line per unbound
        # hypothesis -- so the whole subset lattice is admitted, taking the
        # space to 2**3 + 2**2 + 2**2 = 16.
        #
        # 16 is this stage's CEILING, not a target reached, and it is still
        # below what `scripts/audit_canned_instances.py` calls generating.
        # `verified_goal_steps_c4._CONCLUSION` is keyed by the exact
        # precondition set, so a fourth ledger -- EVT on {continuous_on_ab} or
        # Darboux on {differentiable_on_ab}, both honest theorems over
        # precondition names the renderer already maps -- would render
        # `gate: ⋀ᵢHᵢ=1` in place of its conclusion. Those two entries belong
        # in the renderer, which this file does not own: reported, not faked.
        if rng.random() < 0.5:
            dropped: set[str] = set()
        else:
            dropped = set(rng.choice([
                subset
                for size in range(1, len(pre) + 1)
                for subset in itertools.combinations(pre, size)
            ]))
        bound = [p for p in pre if p not in dropped]
        all_bound = not dropped
        check = {
            "op": "hypothesis_ledger_bind", "preconditions": pre,
            "bindings": [[p, _LEDGER_EVIDENCE[p]] for p in bound],
            "all_bound": all_bound, "conclusion_enabled": all_bound,
        }
        if not all_bound:  # the op requires the gap cited exactly
            check["unbound"] = sorted(set(pre) - set(bound))
        checks = [check]
        answer = f"{name}_{'applies' if all_bound else 'blocked'}"
        # `∅` rather than an empty tail: the all-unbound instance the subset
        # lattice now admits would otherwise end the question on "evidence for
        # " and read as a truncation.
        surface = (f"{name} ledger: needs {','.join(pre)}"
                   f"; evidence for {','.join(bound) or '∅'}")

    elif stage == "84.3":  # Equality Chain: (gf)^-1 = f^-1 g^-1, table-replayed instance
        # n fixed at 3: each of the 3 finite_compose_eq checks below emits one
        # eval line per domain element, so n=4 pushes the trace over the
        # 512-token ceiling. The answer is binary (holds/violated) regardless of
        # n, so this is a pure INSTANCE shrink -- no derivation step is removed,
        # every remaining line is still derived.
        #
        # 2026-08-01: n=4 was attempted again after `restate_surface=False` (set
        # below the data dict) reclaimed 51 tokens, and MEASURED NOT TO FIT. S_4
        # costs +82 tokens against the +51 reclaimed: worst 527, median 519,
        # 246/437 of the n=4 draws over the ceiling (1,200 draws, difficulty
        # 1.0, StarCoder2 + the training formatter). Every remaining lever is
        # off this stage -- the `fact:` table `_finite_compose_eq` prints is
        # shared with 82.1/82.2/82.8/84.9, and the `prove_leaf:`/`check:`/
        # `verified_by:` scaffold is shared by all 121 stages of 71-84 -- so
        # widening S_3 -> S_3 u S_4 (36 -> 612 pairs) is a band-wide token
        # project, not a knob on this builder. The 51 tokens stay as headroom:
        # 451 worst of 512, up from 10 tokens of margin.
        n = 3
        # D-16 (2026-08-01). The two lanes were `perms/3: gf∘inv(gf) replayed`
        # and `perms/3: wrong order g⁻¹∘f⁻¹ ≠ (gf)⁻¹`. The second states the
        # verdict outright (`≠`), and measured over 400 draws `wrong` and
        # `order` appeared in 181 distinct questions meaning `violated` every
        # time while `replayed` and `inv` appeared in 180 meaning `holds` every
        # time. Between them they decided 100% of the stage on one word.
        #
        # Worse, and hidden underneath: NEITHER lane stated f or g. The
        # permutations the whole derivation replays were unguessable from the
        # question (D-11), so removing only the words would have left a stage
        # whose trace nothing determined. The surface now states both tables.
        #
        # The lane split is gone with the words. Both lanes used to test a
        # DIFFERENT candidate -- the correct reversal f⁻¹∘g⁻¹ on one side, the
        # naive g⁻¹∘f⁻¹ on the other -- which is a trace-SHAPE difference the
        # question has to disclose (the contract's Tier-1 rule), and disclosing
        # it re-leaks the answer, because the correct order holds for every
        # instance. So the candidate is now FIXED at the naive g⁻¹∘f⁻¹ for
        # every draw: one shape, one question template, and the verdict is
        # whether this instance happens to commute.
        #
        # That gives an exactly 50/50 split with no resampling: in S₃ the
        # commuting pairs number |C(id)|+3|C(τ)|+2|C(ρ)| = 6+6+6 = 18 of 36. It
        # also retires a retry loop that had already shipped one silent bug
        # (a frozen f_perm could make the escape condition unreachable).
        f_perm = rng.sample(range(n), n)
        g_perm = rng.sample(range(n), n)
        h = [g_perm[f_perm[x]] for x in range(n)]
        f_inv = {f_perm[x]: x for x in range(n)}
        g_inv = {g_perm[x]: x for x in range(n)}
        h_inv = {h[x]: x for x in range(n)}
        identity = {x: x for x in range(n)}
        # `_compose(f, g)` is "g after f", so this table is x ↦ g⁻¹(f⁻¹(x)),
        # i.e. the un-reversed product g⁻¹∘f⁻¹. It equals (g∘f)⁻¹=f⁻¹∘g⁻¹ iff
        # f and g commute.
        naive = {x: g_inv[f_inv[x]] for x in range(n)}
        holds = naive == h_inv
        candidate = {"op": "finite_compose_eq", "f": _fn(f_inv), "g": _fn(g_inv),
                     "composite": _fn(h_inv)}
        if not holds:  # the op verifies the INEQUALITY on this branch
            candidate["expected"] = False
        checks = [
            {"op": "finite_compose_eq", "f": _fn(dict(enumerate(f_perm))),
             "g": _fn(dict(enumerate(g_perm))), "composite": _fn(dict(enumerate(h)))},
            candidate,
            {"op": "finite_compose_eq", "f": _fn(dict(enumerate(h))),
             "g": _fn(h_inv), "composite": _fn(identity)},
        ]
        answer = "inverse_reversal_holds" if holds else "inverse_reversal_violated"
        # `_map_surface` is the same row order `_fn` uses, so the question and
        # the replayed tables cannot disagree about which permutation is which.
        surface = (f"f: {_map_surface(dict(enumerate(f_perm)))}"
                   f"; g: {_map_surface(dict(enumerate(g_perm)))}"
                   f"; cand g⁻¹∘f⁻¹")

    elif stage == "84.4":  # Induction Skeletons (induction_certificate)
        fam = rng.choice(["sum_odd_square", "sum_first_n", "sum_squares", "geometric_sum"])
        base_n = rng.choice([0, 1])
        replay_to = base_n + rng.randint(5, 12)
        check: dict = {"op": "induction_certificate", "statement_family": fam,
                       "base_n": base_n, "replay_to": replay_to}
        ratio: Fraction | None = None
        if fam == "geometric_sum":
            ratio = Fraction(*rng.choice([(2, 1), (3, 1), (1, 2), (-2, 1)]))
            check["r"] = _frac(ratio)
        picks = sorted(rng.sample(range(base_n, replay_to + 1), 2))
        instances = []
        for n_pick in picks:
            value = _induction_closed(fam, n_pick, ratio)
            instances.append(
                [n_pick, value.numerator if value.denominator == 1 else _frac(value)]
            )
        check["instances"] = instances
        checks = [check]
        answer = f"replayed_n={base_n}..{replay_to}"
        surface = f"{fam} base n={base_n}, window to {replay_to}, instances at {picks}"

    elif stage == "84.5":  # Contradiction/Counterexample (exhaustive_residue_cases)
        # D-12 (2026-08-01). 6 moduli x 3 exponents x m targets = 108 instances,
        # effectively saturated at 400 draws. The modulus is the token knob --
        # the renderer emits ONE eval line per residue class, which is what
        # makes the case analysis exhaustive -- so it widens only as far as
        # measurement allows: at m=20 the stage measures well inside the
        # ceiling, at m=24 (the oracle's `_MAX_MODULUS`) it does not.
        # `_RESIDUE_EXPRS` in `_ops_synthesis` holds exactly three exponents, so
        # the modulus and the target are the whole widening.
        # 50/50 between an attained and an unattained target rather than a
        # uniform residue: `attained`/`no_solution` is a binary verdict and its
        # always-guess-the-modal-answer floor is minimised at an exact split
        # (82.5's ruling). A uniform target measured 58% `attained` over the
        # widened modulus range. Some (modulus, expr) pairs have NO unattained
        # residue -- x |-> x**3 is a bijection mod p whenever 3 does not divide
        # p-1 -- so the pair is redrawn rather than the verdict forced, which is
        # what keeps the split exact.
        want_hit = rng.random() < 0.5
        for _ in range(30):
            modulus = rng.randint(3, 14)
            expr = rng.choice(["square", "cube", "fourth_power"])
            power = {"square": 2, "cube": 3, "fourth_power": 4}[expr]
            values = [pow(r, power, modulus) for r in range(modulus)]
            misses = [r for r in range(modulus) if r not in values]
            if want_hit or misses:
                break
        target = (rng.choice(sorted(set(values))) if want_hit or not misses
                  else rng.choice(misses))
        hit = target in values
        checks = [{"op": "exhaustive_residue_cases", "modulus": modulus, "expr": expr,
                   "residues": list(range(modulus)), "values": values,
                   "target": target, "target_hit": hit}]
        answer = "attained" if hit else "no_solution"
        surface = f"{expr} residues mod {modulus} exhausted, target {target}"

    elif stage == "84.6":  # Construction/Witness (ext_euclid_witness)
        # D-12 (2026-08-01). 8 moduli x the units below each = 114 instances,
        # effectively saturated at 400 draws. The extended-Euclid trace is
        # O(log m) lines, so the modulus range costs digits rather than lines
        # and widens to 60 (measured 281 tokens worst-of-400 at 26).
        #
        # Self-inverse units are EXCLUDED, and that is a leak repair the
        # widening forced rather than a filter for its own sake: a**2 = 1 mod m
        # makes the answer the `a` the question already states, and the wider
        # modulus range is full of moduli where that is the common case (every
        # unit mod 24 is self-inverse, and mod 8, 12 and 16 too). Measured
        # 7.8% of draws before, 21.9% after widening, 0% with the filter.
        a, modulus = rng.choice(_INVERSE_INSTANCES)
        inverse = pow(a, -1, modulus)
        bezout_s = inverse
        bezout_t = (1 - bezout_s * a) // modulus  # exact: s*a = 1 mod m
        checks = [{"op": "ext_euclid_witness", "a": a, "m": modulus, "inverse": inverse,
                   "bezout_s": bezout_s, "bezout_t": bezout_t}]
        answer = f"inv={inverse}"
        # The Bezout coefficient s IS the inverse -- stating the identity
        # handed over the answer with an arithmetic sentence wrapped round it.
        # a and m are the instance; extended Euclid is the work.
        surface = f"a={a} mod {modulus}"

    elif stage == "84.7":  # Proof Repair (parity-square lemma, fully replayed)
        # D-12 (2026-08-01). 15 even n + 15 odd n = 30 instances, saturated at
        # 400 draws. The three checks render one line each whatever n is (the
        # squaring line prints n*n in full), so the range widens for the price
        # of digits: n <= 301 keeps n**2 under six figures and the stage
        # measured 252 tokens worst-of-400 at n <= 31.
        if rng.random() < 0.5:  # even lemma: n even -> n^2 = 0 mod 4
            n = 2 * rng.randint(1, 150)
            checks = [
                {"op": "mod", "value": n, "modulus": 2, "equals": 0},
                {"op": "square", "value": n, "equals": n * n},
                {"op": "mod", "value": n * n, "modulus": 4, "equals": 0},
            ]
            answer = "n2=0 mod 4"
            surface = f"repair inserts even-square lemma at n={n}"
        else:  # odd lemma: n odd -> n^2 = 1 mod 8
            n = 2 * rng.randint(1, 150) + 1
            checks = [
                {"op": "mod", "value": n, "modulus": 2, "equals": 1},
                {"op": "square", "value": n, "equals": n * n},
                {"op": "mod", "value": n * n, "modulus": 8, "equals": 1},
            ]
            answer = "n2=1 mod 8"
            surface = f"repair inserts odd-square lemma at n={n}"

    elif stage == "84.8":  # Artifact Consumption (manifest consistency; C4 needs fixture)
        import hashlib

        # D-16 (2026-08-01). The accepting lane ended `, consumer digest
        # matches` and the rejecting one read `digest X vs stale consumer Y`:
        # `matches` appeared in 266 distinct questions and always meant
        # accepted, `stale` and `vs` in 134 and always meant stale. The word
        # `matches` IS the comparison the handoff is supposed to perform, and
        # `stale` IS the answer.
        #
        # Both lanes now print the manifest digest and the consumer digest in
        # the same two slots and say nothing about their relationship, so the
        # verdict costs a 16-nibble comparison. The `eq` check moves to BOTH
        # lanes for the same reason: emitting [handoff_eq, eq] on accept and
        # [handoff_eq] on reject made the trace LENGTH the verdict, which the
        # renderer could only paper over by forcing the two ops to share a goal
        # string (see verified_goal_steps_c4._eq). The artifact NAME agrees on
        # both lanes -- only the digest is stale -- so the check is true either
        # way and the shape is now constant.
        # `stage84_artifact_NNN` until 2026-09-04: the stage index inside the
        # instance's own name, on every draw. The label is arbitrary; only the
        # digests matter to the check.
        artifact = f"artifact_{rng.randint(0, 999):03d}"
        digest = hashlib.sha256(artifact.encode("ascii")).hexdigest()[:16]
        # 0.5, not 0.6: a binary verdict's always-guess-the-modal-answer floor
        # is minimised at an exact split (82.5's ruling). 0.6 measured 66%.
        if rng.random() < 0.5:  # consumer replayed the manifest digest
            consumer = digest
            answer = "artifact_accepted"
        else:  # consumer kept a digest from an earlier build of the artifact
            consumer = hashlib.sha256((artifact + ":stale").encode("ascii")).hexdigest()[:16]
            answer = "artifact_stale"
        handoff = {"op": "handoff_eq", "source": digest, "target": consumer}
        if consumer != digest:
            handoff["expected"] = False
        checks = [
            handoff,
            {"op": "eq", "left": ["recorded", artifact], "right": ["recorded", artifact]},
        ]
        surface = (f"manifest {artifact}, manifest digest {digest}"
                   f", consumer digest {consumer}")

    elif stage == "84.9":  # Mixed Proof Graph Assembly -- C3 (orbit-stabilizer instance)
        # D-12 (2026-08-01). 3 orbit sizes x 3 stabilizer orders = 9 instances,
        # saturated at 400 draws. The two knobs are NOT symmetric in cost: the
        # composition checks render one eval line per element of Z_m, so `m` is
        # the token knob and stays small (measured 480 tokens worst-of-400 at
        # m=4, of a 512 ceiling), while `k` appears only as a repeated summand
        # in the orbit-stabilizer sum line and in |G|, so it widens freely.
        m = rng.randint(2, 4)   # orbit size (Z_n acts on Z_m by translation)
        k = rng.randint(1, 120)  # stabilizer size
        n = m * k
        rot = {x: (x + 1) % m for x in range(m)}
        rot2 = {x: (x + 2) % m for x in range(m)}
        rot_last = {x: (x + m - 1) % m for x in range(m)}
        identity = {x: x for x in range(m)}
        checks = [
            {"op": "finite_compose_eq", "f": _fn(rot), "g": _fn(rot),
             "composite": _fn(rot2)},  # r after r = r^2
            {"op": "finite_compose_eq", "f": _fn(rot_last), "g": _fn(rot),
             "composite": _fn(identity)},  # r after r^{m-1} = id (order m)
            {"op": "sum", "values": [k] * m, "equals": n},  # |Gx| * |Stab| = |G|
            {"op": "hypothesis_ledger_bind",
             "preconditions": ["finite_group", "action_total"],
             "bindings": [["finite_group", f"Z_{n}"],
                          ["action_total", f"translation mod {m}"]],
             "all_bound": True, "conclusion_enabled": True},
        ]
        answer = f"orbit_stab={n}"
        # D-16 (2026-08-01), and this one is a genuine D-15 answer leak rather
        # than a false positive of the 26.1 kind. The surface opened `Z_{n} on
        # Z_{m} ...` while the answer is `orbit_stab={n}`: `Z_6` appeared in 91
        # distinct questions and always meant `orbit_stab=6`, `Z_9` in 42,
        # `Z_12` in 35. That is not "the answer is an element of a set the
        # question must enumerate" (26.1, where evaluating min over the set is
        # the work) -- it is the answer as a subscript, and the question stated
        # it a second time as the pair (orbit m, stabilizer k) whose product it
        # is. Nothing had to be computed either way.
        #
        # |G| is the CONCLUSION of orbit-stabilizer, so it cannot be a given.
        # What remains stated is the action -- the set X=Z_m being translated
        # and the stabilizer order -- and the trace still derives everything:
        # the two finite_compose_eq checks replay r²  and r^(m−1)∘r=id, fixing
        # the order of the translation and hence the orbit, and the sum check
        # then adds |Stab| once per orbit element. The answer is grounded (it
        # is m·k, both stated) and no longer copyable.
        surface = f"translation on Z_{m}, stabilizer order {k}"

    else:  # 84.10 Broad Capstone (tree skeleton, finite instance; C2 -- see module doc)
        n = rng.randint(3, 8)
        # Shallow-shortcut fix (2026-07-26): a pure random-recursive-tree
        # (every node attaches to a uniformly random earlier node) has a
        # depth that concentrates tightly around a smooth function of n
        # (its well-known ~ln(n) typical height), so "layers~=round(sqrt(n)+1)"
        # alone hit 53.8% across 400 draws despite never touching an edge.
        # Mixing in path (maximal depth, layers=n) and star (minimal depth,
        # layers=2) shapes decorrelates layers from n without touching the
        # certified quantities -- BFS/degree-sum/tree_edges all still recompute
        # from whatever `edges` is drawn.
        shape_roll = rng.random()
        if shape_roll < 0.2:  # path: chain 0-1-2-...-(n-1)
            edges = [[i - 1, i] for i in range(1, n)]
        elif shape_roll < 0.4:  # star: everyone attaches directly to 0
            edges = [[0, i] for i in range(1, n)]
        else:  # random recursive tree (original construction)
            edges = [[rng.randrange(i), i] for i in range(1, n)]
        degrees = [0] * n
        for u, v in edges:
            degrees[u] += 1
            degrees[v] += 1
        frontiers, reachable = _bfs(edges, 0)
        checks = [
            {"op": "tree_edges", "vertices": n, "edges": n - 1},
            {"op": "sum", "values": degrees, "equals": 2 * (n - 1)},
            {"op": "bfs_frontiers", "edges": edges, "start": 0,
             "frontiers": frontiers, "reachable": reachable},  # connectivity replayed
        ]
        # Answer changed from f"tree_n={n}_e={n-1}" (2026-07-26): both n and
        # n-1 were ALREADY stated verbatim in the surface ("0..{n-1}: {n-1}
        # edges"), so the old answer was a shallow readout of given counts,
        # not a consequence of the derivation -- 0 real signal on the BFS
        # work the trace actually does. `layers` is the genuine output of the
        # traversal (mirrors sibling 84.1's identical fix) and cannot be read
        # off the edge list without doing it.
        answer = f"layers={len(frontiers)}"
        # Disclose the EDGE SET, not just the count (84.1 recipe): BFS depth
        # is a function of the actual tree structure, which the edge count
        # alone does not determine, so an identical "N edges" surface
        # collided across different tree shapes (Tier-1 violation).
        edge_txt = ";".join(f"{u}-{v}" for u, v in edges)
        surface = f"random tree 0..{n - 1}, edges={edge_txt}, degree_sum={2 * (n - 1)}"

    data = {
        "family": family, "case": case_name, "substage": stage, "answer": answer,
        "certifies_leaf": leaf, "check_id": _CHECK_IDS[84], "surface": surface, "checks": checks,
    }
    if stage == "84.3":
        # 2026-08-01. 84.3's surface is two full permutation tables plus the
        # candidate word -- the longest surface in band 84 -- and `given:` was
        # printing it a second time. That echo is what pinned n at 3: the
        # builder comment above records n=4 as blowing the 512 ceiling, and n
        # costs |S_n| tokens per table in the surface, so the echo doubled the
        # marginal cost of every extra domain element. Verified redundant over
        # 300 draws (the `given:` tail is a substring of the question 300/300)
        # and unparsed (no oracle in `certification/` reads `given:` here).
        data["restate_surface"] = False
    return family, answer, data


register_root(81, _topology81_data)
register_root(82, _category82_data)
register_root(83, _synthesis83_data)
register_root(84, _broad84_data)
