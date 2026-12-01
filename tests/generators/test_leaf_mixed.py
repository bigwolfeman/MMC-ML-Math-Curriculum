"""Correctness tests for the band-62 (mixed assembly) leaf renderers.

Covers ``square``, ``crt2``, ``add``, ``divide``, ``isqrt`` -- the ops owned by
``verified_goal_leaf_steps_mixed``. Every assertion checks a computed *value*,
not merely that a line was produced or that it has some type/shape: a test
that only checks the renderer didn't throw would pass even if the arithmetic
were wrong, which is exactly the failure mode this module exists to catch
(see ``scratchpad/leaf_renderer_brief.md`` -- the previous pass on bands 71-84
shipped a renderer that contradicted its own answer and only a value-level
test caught it).
"""
from __future__ import annotations

import random

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators import verified_goal as vg
from olympiad_data.generators.verified_goal_leaf_steps import render_leaves
from olympiad_data.generators.verified_goal_leaf_steps_mixed import (
    _add,
    _crt2,
    _divide,
    _isqrt,
    _square,
)

_SEEDS = range(20)
_MIXED_STAGES = (
    "62.1", "62.2", "62.2.1", "62.2.2", "62.2.3", "62.2.4",
    "62.3", "62.4", "62.5", "62.6", "62.7",
)


# ---------------------------------------------------------------------------
# Direct unit tests on the renderer functions (crafted leaves, exact values)
# ---------------------------------------------------------------------------


def test_square_renders_correct_product():
    leaf = {"id": "L2", "op": "square", "args": {"x": 7}, "value": 49}
    lines = _square(leaf)
    assert lines[-1].endswith("=49")
    assert "7·7" in lines[-1] or "(7)·(7)" in lines[-1]


def test_square_handles_negative_base_without_ascii_hyphen():
    # x=-3 must render with the canonical minus glyph and parenthesise so the
    # sign doesn't fuse with the multiplication dot.
    leaf = {"id": "L2", "op": "square", "args": {"x": -3}, "value": 9}
    lines = _square(leaf)
    joined = "\n".join(lines)
    assert "-" not in joined
    assert "9" in lines[-1]


def test_add_renders_correct_sum_both_signs():
    leaf = {"id": "L1", "op": "add", "args": {"x": 9, "y": 6}, "value": 15}
    lines = _add(leaf)
    assert lines[-1].endswith("=15")
    leaf_neg = {"id": "L1", "op": "add", "args": {"x": 4, "y": -7}, "value": -3}
    lines_neg = _add(leaf_neg)
    # value must render with the canonical minus glyph, never ASCII '-'
    assert lines_neg[-1].endswith("−3")
    assert "-" not in "\n".join(lines_neg)


def test_divide_exact_case_shows_the_multiplication_identity_not_just_the_answer():
    # 62.1 always builds c = k * root, so this is the only case reachable
    # today, but the assertion is on the *quotient value*, not on the presence
    # of a line -- a renderer that emitted x=k·2 (wrong) would still "have a
    # line" but must fail this.
    leaf = {"id": "L1", "op": "divide", "args": {"c": 30, "k": 6}, "value": 5}
    lines = _divide(leaf)
    assert any("30" in ln and "6" in ln for ln in lines)
    assert lines[-1].endswith("=5")


def test_divide_matches_builder_for_every_sampled_k_root():
    """Cross-check against the actual _mixed(62.1) construction, not a re-derivation."""
    for k in range(2, 7):
        for root in range(1, 7):
            c = k * root
            leaf = {"id": "L1", "op": "divide", "args": {"c": c, "k": k}, "value": root}
            lines = _divide(leaf)
            assert lines[-1].endswith(f"={root}"), (k, root, lines)


def test_divide_floor_fallback_is_mathematically_honest():
    """Not reachable via today's generator, but the renderer must not lie if
    it ever were: floor division with an explicit nonzero remainder line."""
    leaf = {"id": "L1", "op": "divide", "args": {"c": 17, "k": 5}, "value": 3}
    lines = _divide(leaf)
    joined = "\n".join(lines)
    assert "⌊" in joined and "⌋" in joined
    assert "17" in joined and "5" in joined and "2" in joined  # remainder=2
    assert lines[-1].endswith("=3")


def test_isqrt_shows_bracketing_property_matching_math_isqrt():
    import math
    for v in (0, 1, 2, 3, 4, 24, 25, 26, 400, 625, 9694845):
        r = math.isqrt(v)
        leaf = {"id": "L1", "op": "isqrt", "args": {"v": v}, "value": r}
        lines = _isqrt(leaf)
        joined = "\n".join(lines)
        assert f"{r}²={r * r}" in joined
        assert f"{(r + 1)}²={(r + 1) * (r + 1)}" in joined
        assert lines[-1].endswith(f"={r}")


def test_crt2_enumerates_true_candidates_and_stops_at_first_match():
    # x≡3 (mod 5), x≡1 (mod 4): candidates 3, 8, 13 -- 13 is the first that is
    # ≡1 mod 4 (3%4=3, 8%4=0, 13%4=1). This is the exact scenario the brief
    # warns against collapsing to a magic jump.
    leaf = {"id": "L1", "op": "crt2", "args": {"r1": 3, "m1": 5, "r2": 1, "m2": 4}, "value": 13}
    lines = _crt2(leaf)
    body = "\n".join(lines)
    assert "x=3" in body and "x=8" in body and "x=13" in body
    # candidates before the match must be marked as non-matches, the winner as a match
    assert "3\\bmod4=3≠1" in body
    assert "8\\bmod4=0≠1" in body
    assert "13\\bmod4=1≡1" in body
    assert "✓" in lines[-1]


def test_crt2_first_candidate_already_matches_needs_no_extra_lines():
    leaf = {"id": "L1", "op": "crt2", "args": {"r1": 4, "m1": 5, "r2": 1, "m2": 3}, "value": 4}
    lines = _crt2(leaf)
    # header + exactly one eval line (the immediate match)
    assert len(lines) == 2
    assert "✓" in lines[1]


def test_crt2_matches_builder_search_loop_across_many_moduli_pairs():
    """Cross-check against verified_goal._g_crt2 itself, the real oracle here."""
    rng = random.Random(42)
    for _ in range(200):
        m1 = rng.choice([5, 7])
        m2 = rng.choice([3, 4])
        r1 = rng.randint(0, m1 - 1)
        r2 = rng.randint(0, m2 - 1)
        expected = vg._g_crt2(r1, m1, r2, m2)
        leaf = {"id": "L1", "op": "crt2", "args": {"r1": r1, "m1": m1, "r2": r2, "m2": m2}, "value": expected}
        lines = _crt2(leaf)
        assert lines[-1].endswith(f"={r2} ✓") or lines[-1].endswith(f"≡{r2} ✓")
        # last enumerated candidate x=<expected> must appear
        assert f"x={expected}" in lines[-1]


# ---------------------------------------------------------------------------
# End-to-end: build real stage-62 problems and check the derived value chains
# ---------------------------------------------------------------------------


def _last_numeric_token(line: str) -> str:
    return line.rsplit("=", 1)[-1]


def test_stage_62_1_divide_then_square_chain_matches_builder_values():
    for seed in _SEEDS:
        built = vg._build("62.1", "kx=c", "standard", random.Random(seed))
        l1, l2 = built.leaves
        lines = render_leaves(built.leaves)
        assert f"={l1['value']}" in lines[2]  # divide's final eval line
        assert lines[-1].endswith(f"={l2['value']}")
        assert any(line == f"use: x=L1={l1['value']}" for line in lines)


def test_stage_62_5_add_then_mod_chain_matches_builder_values():
    for seed in _SEEDS:
        built = vg._build("62.5", "(a+b) mod m", "standard", random.Random(seed))
        l1, l2 = built.leaves
        lines = render_leaves(built.leaves)
        assert lines[1].endswith(f"={l1['value']}")  # add's eval line
        assert any(line == f"use: v=L1={l1['value']}" for line in lines)
        assert lines[-1].endswith(f"={l2['value']}")


def test_stage_62_7_three_leaf_chain_ends_in_square_matching_builder():
    """62.7 chains catalan -> mod -> square. Catalan is owned by another
    cluster so its group may render empty until that renderer lands; this
    test only asserts on the two leaves this module owns (L2 mod, L3 square)."""
    for seed in _SEEDS:
        built = vg._build("62.7", "x^2 where x=C_n mod 4", "standard", random.Random(seed))
        l1, l2, l3 = built.leaves
        assert l1["op"] == "catalan" and l2["op"] == "mod" and l3["op"] == "square"
        lines = render_leaves(built.leaves)
        assert any(line == f"use: x=L2={l2['value']}" for line in lines)
        assert lines[-1].endswith(f"={l3['value']}")


def test_stage_62_3_dist2_then_isqrt_chain_matches_builder_values():
    for seed in _SEEDS:
        built = vg._build("62.3", "positive x with x^2=|AB|^2", "standard", random.Random(seed))
        l1, l2 = built.leaves
        assert l1["op"] == "dist2" and l2["op"] == "isqrt"
        lines = render_leaves(built.leaves)
        assert any(line == f"use: v=L1={l1['value']}" for line in lines)
        assert lines[-1].endswith(f"={l2['value']}")


def test_owned_ops_produce_varying_trace_bodies_across_seeds():
    """The regression this whole rewrite exists to prevent, scoped to stages
    whose leaves are entirely ops this module owns (no dependency on another
    cluster's renderer landing first)."""
    fully_owned = {"62.1", "62.5", "62.6"}
    for stage in fully_owned:
        bodies = set()
        for seed in _SEEDS:
            built = vg._build(stage, "t", "standard", random.Random(seed))
            bodies.add(render_leaves(built.leaves))
        assert len(bodies) > 1, f"{stage}: constant derivation body across seeds"


# ---------------------------------------------------------------------------
# Observation-only: 62.1's kx=c sampling and 62.7's answer-leak are tracked
# defects (per the task brief) that must NOT be fixed here. These tests only
# document current sampled behaviour so a future change is visible in review.
# ---------------------------------------------------------------------------


def test_stage_62_1_answer_distribution_is_not_collapsed_today():
    """The brief flagged a hypothesis that 62.1 draws c=k (root always 1).
    Empirically (2000 draws) the six possible squares {1,4,9,16,25,36} each
    appear with roughly 1/6 frequency -- root and k are independent draws.
    This test pins today's observed behaviour; it is not a correctness gate
    and must not be read as license to change the generator's sampling.
    """
    import collections
    counts = collections.Counter()
    for seed in range(2000):
        built = vg._build("62.1", "kx=c", "standard", random.Random(seed))
        counts[built.answer] += 1
    modal_share = max(counts.values()) / sum(counts.values())
    assert modal_share < 0.35, (
        f"62.1 answer distribution looks collapsed today ({counts}); "
        "if this trips, the known-defect note in the task brief may be stale "
        "and should be re-reported, not silently fixed here."
    )
