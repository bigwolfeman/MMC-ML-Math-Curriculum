"""Arithmetic-correctness tests for band 61 (combinatorics) leaf renderers.

Each test cross-checks the renderer against an independent reference for the
same quantity (brute force where feasible, or the builder's own ``_g_*``
function where a closed form is the only sane reference), never merely against
the renderer's own output. See ``verified_goal_leaf_steps_comb.py`` docstring
and ``scratchpad/leaf_renderer_brief.md`` for why: a renderer that "looks
plausible" but reproduces the wrong formula is worse than the magic jump it
replaces, because it now actively contradicts its own answer.
"""
from __future__ import annotations

import itertools
import math
import random

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators import verified_goal as vg
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.verified_goal_leaf_steps import MINUS, num, render_leaf_groups
from olympiad_data.generators.verified_goal_leaf_steps_comb import (
    _burnside,
    _catalan,
    _dec,
    _derangement,
    _handshake,
    _parity_partition,
    _regular_edges,
)
from olympiad_data.traces.strategy import verify_strategy_trace


def _leaf(op: str, value, **args) -> dict:
    return {"id": "L1", "op": op, "args": args, "value": value}


# ---------------------------------------------------------------------------
# catalan
# ---------------------------------------------------------------------------


def test_catalan_matches_closed_form_and_builder():
    for n in range(0, 15):
        # independent closed form (not the builder's code path)
        ref = math.comb(2 * n, n) // (n + 1)
        assert ref == vg._g_catalan(n), f"builder disagrees with closed form at n={n}"
        lines = _catalan(_leaf("catalan", ref, n=n))
        assert lines[-1].endswith(f"={num(ref)}")
        assert f"\\binom{{{num(2 * n)}}}{{{num(n)}}}={num(math.comb(2 * n, n))}" in lines[1]


# ---------------------------------------------------------------------------
# derangement
# ---------------------------------------------------------------------------


def _brute_force_derangements(n: int) -> int:
    """Count permutations of range(n) with zero fixed points -- ground truth."""
    if n == 0:
        return 1
    return sum(
        1 for perm in itertools.permutations(range(n)) if all(p != i for i, p in enumerate(perm))
    )


def test_derangement_matches_brute_force_permutation_count():
    for n in range(0, 7):
        brute = _brute_force_derangements(n)
        assert brute == vg._g_derange(n), f"builder disagrees with brute force at n={n}"
        lines = _derangement(_leaf("derangement", brute, n=n))
        assert lines[-1].endswith(f"={num(brute)}")


def test_derangement_terms_sum_to_the_rendered_total():
    """Independently recompute each alternating term and sum -- not string parsing."""
    for n in range(2, 7):
        value = vg._g_derange(n)
        recomputed_total = sum(
            ((-1) ** k) * math.comb(n, k) * math.factorial(n - k) for k in range(n + 1)
        )
        assert recomputed_total == value
        lines = _derangement(_leaf("derangement", value, n=n))
        assert lines[-1] == f"eval: D_n={_expected_total_expr(n, value)}={num(value)}"


def _expected_total_expr(n: int, value: int) -> str:
    terms = [((-1) ** k) * math.comb(n, k) * math.factorial(n - k) for k in range(n + 1)]
    assert sum(terms) == value
    parts = [num(terms[0])]
    for t in terms[1:]:
        parts.append(num(t) if num(t).startswith(MINUS) else f"+{num(t)}")
    return "".join(parts)


def test_derangement_shows_the_factorial_argument_not_its_value():
    """Regression: an earlier draft printed (n-k)!'s *value* with a trailing
    '!' (e.g. '720!' for 6!) instead of the argument ('6!'). That is nonsense
    notation even though the final total happened to still be right.
    """
    lines = _derangement(_leaf("derangement", vg._g_derange(6), n=6))
    body = "\n".join(lines)
    assert "\\binom{6}{0}·6!" in body
    assert "720!" not in body


# ---------------------------------------------------------------------------
# regular_edges
# ---------------------------------------------------------------------------


def test_regular_edges_accept_case_matches_builder():
    cases = [(v, k) for v in range(3, 9) for k in range(0, v) if (v * k) % 2 == 0]
    assert cases
    for v, k in cases:
        value = vg._g_regular_edges(v, k)
        assert value != "none"
        assert value == v * k // 2
        lines = _regular_edges(_leaf("regular_edges", value, v=v, k=k))
        assert lines[-1].endswith(f"={num(value)}")
        assert "∄" not in lines[-1]


def test_regular_edges_reject_case_shows_the_failing_gate_not_a_number():
    # k out of range
    v, k = 6, 6
    assert vg._g_regular_edges(v, k) == "none"
    lines = _regular_edges(_leaf("regular_edges", "none", v=v, k=k))
    assert lines[-1].endswith("∄")
    assert "✗" in lines[1]  # range gate fails

    # v*k odd
    v, k = 7, 7
    assert vg._g_regular_edges(v, k) == "none"
    lines = _regular_edges(_leaf("regular_edges", "none", v=v, k=k))
    assert lines[-1].endswith("∄")
    assert "✗" in lines[2]  # parity gate fails

    for group_lines in (lines,):
        for line in group_lines:
            body = line.partition(":")[2]
            assert "-" not in body
            assert " none " not in f" {line.lower()} "


# ---------------------------------------------------------------------------
# dec
# ---------------------------------------------------------------------------


def test_dec_is_v_minus_one():
    for v in range(1, 20):
        lines = _dec(_leaf("dec", v - 1, v=v))
        assert lines[-1].endswith(f"={num(v - 1)}")


# ---------------------------------------------------------------------------
# handshake
# ---------------------------------------------------------------------------


def test_handshake_accept_case_matches_builder():
    rng = random.Random(11)
    seen_accept = 0
    for _ in range(200):
        deg = [rng.randint(0, 5) for _ in range(rng.randint(2, 6))]
        value = vg._g_handshake(deg)
        if value == "none":
            continue
        seen_accept += 1
        assert value == sum(deg) // 2
        lines = _handshake(_leaf("handshake", value, deg=deg))
        assert lines[-1].endswith(f"={num(value)}")
    assert seen_accept > 20, "too few accept-case draws to trust the check"


def test_handshake_reject_case_shows_the_failing_gate_not_a_number():
    deg = [1, 2, 0, 3, 3]  # sum = 9, odd
    assert vg._g_handshake(deg) == "none"
    lines = _handshake(_leaf("handshake", "none", deg=deg))
    assert lines[-1].endswith("∄")
    assert "✗" in lines[2]
    for line in lines:
        body = line.partition(":")[2]
        assert "-" not in body
        assert " none " not in f" {line.lower()} "


# ---------------------------------------------------------------------------
# parity_partition
# ---------------------------------------------------------------------------


def test_parity_partition_matches_brute_force_over_range_n():
    for n in range(0, 40):
        evens_bf = len([x for x in range(n) if x % 2 == 0])
        odds_bf = n - evens_bf
        assert [evens_bf, odds_bf] == vg._g_parity_partition(n), n
        lines = _parity_partition(_leaf("parity_partition", [evens_bf, odds_bf], n=n))
        assert lines[-2].endswith(f"={num(evens_bf)}")
        assert lines[-1].endswith(f"={num(odds_bf)}")


# ---------------------------------------------------------------------------
# burnside
# ---------------------------------------------------------------------------


def test_burnside_matches_builder():
    cases = [
        ([6, 4], 2),
        ([10, 2], 2),
        ([20, 20], 2),
        ([9, 3, 3], 3),
        ([12, 0, 0], 3),
    ]
    for fixed, order in cases:
        assert sum(fixed) % order == 0, "test case itself must be a valid orbit average"
        value = vg._g_burnside(fixed, order)
        assert value == sum(fixed) // order
        lines = _burnside(_leaf("burnside", value, fixed=fixed, order=order))
        assert lines[-1].endswith(f"={num(value)}")


# ---------------------------------------------------------------------------
# End-to-end: actual generators produce valid, non-constant, correct traces
# ---------------------------------------------------------------------------

_COMB_STAGES = (
    "61.1",
    "61.2",
    "61.2.1",
    "61.2.2",
    "61.2.3",
    "61.2.4",
    "61.3",
    "61.4",
    "61.5",
    "61.6",
    "61.7",
)


def test_comb_stages_produce_valid_nonconstant_traces():
    checked = 0
    for stage in _COMB_STAGES:
        gens = GeneratorRegistry.for_stage(stage, instantiate=False)
        assert gens, f"no generator registered for {stage}"
        gen = GeneratorRegistry.get(gens[0])
        bodies = set()
        for seed in range(8):
            problem = gen.generate(_rng=random.Random(seed))
            report = verify_strategy_trace(problem.steps)
            assert report.valid, (stage, seed, report.errors)
            bodies.add(tuple(s.content for s in problem.steps))
            checked += 1
        assert len(bodies) > 1, f"{stage}: constant trace body across seeds"
    assert checked == len(_COMB_STAGES) * 8


def test_all_comb_ops_are_registered_in_this_cluster_only():
    """Every op this cluster claims in its module docstring actually renders,
    and every leaf emitted by the 61.x builders is one of them (no op silently
    fell through to another cluster's file).
    """
    owned = {"catalan", "derangement", "regular_edges", "dec", "handshake", "parity_partition", "burnside"}
    seen_ops: set[str] = set()
    for spec in vg._specs():
        if not spec.stage.startswith("61"):
            continue
        for case in vg._CASE_TYPES:
            for seed in range(4):
                try:
                    built = vg._build(spec.stage, spec.title, case, random.Random(seed))
                except Exception:
                    continue
                for leaf in built.leaves:
                    seen_ops.add(str(leaf.get("op")))
    # mul (61.2.2) is an ineq-cluster op; mod (61.6 assembly) is a shared
    # exemplar op in verified_goal_leaf_steps.py. Everything else in band 61
    # belongs to this cluster.
    foreign = {"mul", "mod"}
    assert seen_ops - foreign <= owned, seen_ops - foreign - owned
    assert owned & seen_ops, "no owned op was actually observed - census broken"
    groups_ok = 0
    for spec in vg._specs():
        if not spec.stage.startswith("61"):
            continue
        built = vg._build(spec.stage, spec.title, "standard", random.Random(0))
        groups = render_leaf_groups(built.leaves)
        for leaf, group in zip(built.leaves, groups):
            if str(leaf.get("op")) in owned:
                assert group, f"{spec.stage}: {leaf.get('op')} produced no lines"
                groups_ok += 1
    assert groups_ok > 0
