"""Coverage tests for the band-58 geometry leaf renderers (dot_diff, power, dist2).

Each test recomputes the expected value independently (using the SAME builder
arithmetic the renderer is supposed to mirror, ``verified_goal._g_*``) and
asserts the rendered trace's final derived value equals it -- not merely that
the renderer ran without raising. A renderer that silently drifts from its
builder produces a trace that contradicts its own answer, which is the exact
defect this module exists to catch.
"""
from __future__ import annotations

import random

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators import verified_goal as vg
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_notation import MINUS
from olympiad_data.generators.verified_goal_leaf_steps_geo import _dist2, _dot_diff, _power


def _last_value(line: str) -> int:
    """Parse the trailing ``=<value>`` off a rendered line back to an int."""
    tail = line.rpartition("=")[2]
    return int(tail.replace(MINUS, "-"))


# ---------------------------------------------------------------------------
# dot_diff -- direct unit tests against _g_dot_diff
# ---------------------------------------------------------------------------

_DOT_DIFF_CASES = [
    ([10, -4], [6, 4], [2, -4]),
    ([1, -3], [0, 4], [-3, 0]),
    ([0, 0], [0, 0], [0, 0]),
    ([-5, -5], [5, 5], [0, 0]),
    ([3, 7], [-2, -8], [1, 1]),
]


@pytest.mark.parametrize("p,q,r", _DOT_DIFF_CASES)
def test_dot_diff_matches_builder(p, q, r):
    expected = vg._g_dot_diff(p, q, r)
    leaf = {"id": "L1", "op": "dot_diff", "args": {"p": p, "q": q, "r": r}, "value": expected}
    lines = _dot_diff(leaf)
    assert lines, "renderer produced no lines"
    assert _last_value(lines[-1]) == expected
    # The two independent-product line must literally state the two products
    # that sum (with sign) to the expected value -- catches a renderer that
    # gets the right final number by a different (wrong) route.
    dpx, dpy = p[0] - r[0], p[1] - r[1]
    dqx, dqy = q[0] - r[0], q[1] - r[1]
    left, right = dpx * dqx, dpy * dqy
    assert left + right == expected
    product_line = next(l for l in lines if l.startswith("eval:") and "·" in l and "=" in l.split(";")[0])
    assert str(left).replace("-", MINUS) in product_line or str(left) in product_line
    assert str(right).replace("-", MINUS) in product_line or str(right) in product_line


def test_dot_diff_is_pure_notation():
    leaf = {"id": "L1", "op": "dot_diff", "args": {"p": [1, -3], "q": [0, 4], "r": [-3, 0]}, "value": -12}
    for line in _dot_diff(leaf):
        assert "-" not in line, f"ASCII hyphen leaked into: {line!r}"
        assert all(word not in line.lower() for word in (" the ", " and ", "dot", "diff"))


# ---------------------------------------------------------------------------
# power -- direct unit tests against _g_power (defined via _g_dist2)
# ---------------------------------------------------------------------------

_POWER_CASES = [
    ([3, 0], [13, 0], 9),
    ([1, 3], [7, 3], 5),
    ([0, 0], [0, 0], 4),   # P == O: power = -r^2
    ([-2, -2], [2, 2], 3),
]


@pytest.mark.parametrize("o,p,r", _POWER_CASES)
def test_power_matches_builder(o, p, r):
    expected = vg._g_power(o, p, r)
    # Cross-check against the definitional identity power = dist2(O,P) - r^2,
    # independent of however the renderer internally organizes its lines.
    assert expected == vg._g_dist2(o, p) - r * r
    leaf = {"id": "L1", "op": "power", "args": {"o": o, "p": p, "r": r}, "value": expected}
    lines = _power(leaf)
    assert lines
    assert _last_value(lines[-1]) == expected
    # r^2 must appear as a derived, correct intermediate -- not asserted.
    r2_line = next(l for l in lines if l.startswith("eval: r²="))
    assert _last_value(r2_line) == r * r


def test_power_handles_negative_result():
    """Power is negative when P is inside the circle -- must not crash or mis-sign."""
    o, p, r = [0, 0], [1, 0], 5
    expected = vg._g_power(o, p, r)
    assert expected < 0
    leaf = {"id": "L1", "op": "power", "args": {"o": o, "p": p, "r": r}, "value": expected}
    lines = _power(leaf)
    assert _last_value(lines[-1]) == expected


# ---------------------------------------------------------------------------
# dist2 -- direct unit tests against _g_dist2
# ---------------------------------------------------------------------------

_DIST2_CASES = [
    ([0, 0], [12, 16]),
    ([0, 0], [15, 20]),
    ([-6, 0], [0, 0]),
    ([2, -5], [-3, 7]),
]


@pytest.mark.parametrize("a,b", _DIST2_CASES)
def test_dist2_matches_builder(a, b):
    expected = vg._g_dist2(a, b)
    leaf = {"id": "L1", "op": "dist2", "args": {"a": a, "b": b}, "value": expected}
    lines = _dist2(leaf)
    assert lines
    assert _last_value(lines[-1]) == expected
    dx, dy = a[0] - b[0], a[1] - b[1]
    sq_line = next(l for l in lines if l.startswith("eval:") and "²=" in l and "|AB|" not in l)
    assert str(dx * dx) in sq_line.replace(MINUS, "-")
    assert str(dy * dy) in sq_line.replace(MINUS, "-")


# ---------------------------------------------------------------------------
# End-to-end: real generators across seeds, mirroring the audit brief's own
# verification command. Confirms _build()'s emitted leaves for every stage
# that uses these ops render to a value matching the certified answer.
# ---------------------------------------------------------------------------

_STAGES_WITH_MY_OPS = ["58.2", "58.2.2", "58.2.3", "58.2.4", "58.3", "58.5", "58.7", "62.3"]


@pytest.mark.parametrize("stage", _STAGES_WITH_MY_OPS)
def test_stage_leaf_traces_match_answer_across_seeds(stage):
    gens = GeneratorRegistry.for_stage(stage, instantiate=False)
    assert gens, f"no generator registered for stage {stage}"
    g = GeneratorRegistry.get(gens[0])
    for seed in range(6):
        problem = g.generate(_rng=random.Random(seed))
        # Use the actual emitted steps (post render_leaf_groups + use: handoffs)
        # so the assembly ref-substitution path (58.5) is exercised for real.
        content = [s.content for s in problem.steps]
        eval_lines = [c for c in content if c.startswith("eval:") and "=" in c.rpartition(";")[-1]]
        assert eval_lines, f"stage {stage} emitted no derivation lines (magic jump regression)"
        final_value = int(problem.answer.split(",")[0]) if "," in problem.answer else int(problem.answer)
        last_eval = eval_lines[-1]
        assert _last_value(last_eval) == final_value, (
            f"stage {stage} seed {seed}: last derivation line {last_eval!r} "
            f"disagrees with answer {problem.answer!r}"
        )


def test_stage_traces_vary_across_seeds():
    """The whole point of rendering: trace body must NOT be constant across seeds."""
    for stage in ["58.2", "58.2.2", "58.3"]:
        gens = GeneratorRegistry.for_stage(stage, instantiate=False)
        g = GeneratorRegistry.get(gens[0])
        bodies = set()
        for seed in range(6):
            problem = g.generate(_rng=random.Random(seed))
            body = tuple(s.content for s in problem.steps if s.content.startswith("eval:"))
            bodies.add(body)
        assert len(bodies) > 1, f"stage {stage}: derivation body constant across seeds"
