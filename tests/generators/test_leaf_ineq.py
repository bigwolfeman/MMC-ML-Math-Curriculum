"""Coverage tests for the band-59 inequality leaf renderers.

Ops: ``sign_legal``, ``amgm_gap``, ``cauchy_gap``, ``disc``, ``sum_list``,
``bounded_min``, ``mul`` (owned across bands 59/61/62).

Each test recomputes the expected value independently (using the SAME builder
arithmetic the renderer is supposed to mirror, ``verified_goal._g_*`` or the
inline arithmetic in ``verified_goal._inequality``/``_combinatorics``/``_mixed``)
and asserts the rendered trace's final derived value equals it -- not merely
that the renderer ran without raising. Assertions are on values, not on types
or truthiness: a renderer that silently drifts from its builder produces a
trace that contradicts its own answer, which is the exact defect this module
exists to catch.
"""
from __future__ import annotations

import random

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators import verified_goal as vg
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_notation import MINUS
from olympiad_data.generators.verified_goal_leaf_steps_ineq import (
    _amgm_gap,
    _bounded_min,
    _cauchy_gap,
    _disc,
    _mul,
    _sign_legal,
    _sum_list,
)


def _last_value(line: str) -> int:
    """Parse the trailing ``=<value>`` off a rendered line back to an int."""
    tail = line.rpartition("=")[2]
    return int(tail.replace(MINUS, "-"))


# ---------------------------------------------------------------------------
# sign_legal -- prod = m * (b - a)
# ---------------------------------------------------------------------------

_SIGN_LEGAL_CASES = [
    (3, 1, 6), (-2, 4, 10), (1, 1, 6), (-10, 5, 10), (7, 2, 3),
]


@pytest.mark.parametrize("m,a,b", _SIGN_LEGAL_CASES)
def test_sign_legal_matches_builder(m, a, b):
    expected = m * (b - a)
    leaf = {"id": "L1", "op": "sign_legal", "args": {"m": m, "a": a, "b": b}, "value": expected}
    lines = _sign_legal(leaf)
    assert lines
    assert _last_value(lines[-1]) == expected
    # The b-a intermediate must be a real, correct derivation, not asserted.
    diff_line = next(l for l in lines if l.startswith(f"eval: b{MINUS}a="))
    assert _last_value(diff_line) == b - a


def test_sign_legal_flips_sign_on_negative_m():
    leaf = {"id": "L1", "op": "sign_legal", "args": {"m": -8, "a": 4, "b": 5}, "value": -8}
    lines = _sign_legal(leaf)
    assert _last_value(lines[-1]) == -8


# ---------------------------------------------------------------------------
# amgm_gap -- (x+y)^2 - 4xy  ==  (x-y)^2
# ---------------------------------------------------------------------------

_AMGM_CASES = [(1, 1), (3, 9), (2, 8), (5, 5), (1, 12)]


@pytest.mark.parametrize("x,y", _AMGM_CASES)
def test_amgm_gap_matches_builder(x, y):
    expected = vg._g_amgm_gap(x, y)
    assert expected == (x - y) ** 2  # independent cross-check of the identity
    leaf = {"id": "L1", "op": "amgm_gap", "args": {"x": x, "y": y}, "value": expected}
    lines = _amgm_gap(leaf)
    assert lines
    assert _last_value(lines[-1]) == expected
    sum_line = next(l for l in lines if l.startswith("eval: x+y="))
    assert _last_value(sum_line) == x + y
    sq_line = next(l for l in lines if l.startswith("eval: (x+y)²="))
    assert _last_value(sq_line) == (x + y) ** 2
    prod_line = next(l for l in lines if l.startswith("eval: 4xy="))
    assert _last_value(prod_line) == 4 * x * y


# ---------------------------------------------------------------------------
# cauchy_gap -- (ad - bc)^2
# ---------------------------------------------------------------------------

_CAUCHY_CASES = [(1, 2, 3, 4), (6, 1, 1, 6), (2, 2, 2, 2), (5, 3, 1, 4)]


@pytest.mark.parametrize("a,b,c,d", _CAUCHY_CASES)
def test_cauchy_gap_matches_builder(a, b, c, d):
    expected = vg._g_cauchy_gap(a, b, c, d)
    assert expected == (a * d - b * c) ** 2
    leaf = {"id": "L1", "op": "cauchy_gap", "args": {"a": a, "b": b, "c": c, "d": d}, "value": expected}
    lines = _cauchy_gap(leaf)
    assert lines
    assert _last_value(lines[-1]) == expected
    # The two independent products (ad, bc) must appear as their real values,
    # not just whatever makes the final square come out right.
    prod_line = next(l for l in lines if "ad=" in l and "bc=" in l)
    assert str(a * d) in prod_line.replace(MINUS, "-")
    assert str(b * c) in prod_line.replace(MINUS, "-")


# ---------------------------------------------------------------------------
# disc -- b^2 - 4ac
# ---------------------------------------------------------------------------

_DISC_CASES = [(1, -6, 5), (1, 0, -4), (2, 5, -3), (3, -1, -2), (1, 4, 4)]


@pytest.mark.parametrize("a,b,c", _DISC_CASES)
def test_disc_matches_builder(a, b, c):
    expected = vg._g_disc(a, b, c)
    assert expected == b * b - 4 * a * c
    leaf = {"id": "L1", "op": "disc", "args": {"a": a, "b": b, "c": c}, "value": expected}
    lines = _disc(leaf)
    assert lines
    assert _last_value(lines[-1]) == expected
    b2_line = next(l for l in lines if l.startswith("eval: b²="))
    assert _last_value(b2_line) == b * b
    fourac_line = next(l for l in lines if l.startswith("eval: 4ac="))
    assert _last_value(fourac_line) == 4 * a * c


def test_disc_handles_negative_discriminant():
    a, b, c = 5, 1, 3  # disc = 1 - 60 = -59, non-real roots
    expected = vg._g_disc(a, b, c)
    assert expected < 0
    leaf = {"id": "L1", "op": "disc", "args": {"a": a, "b": b, "c": c}, "value": expected}
    lines = _disc(leaf)
    assert _last_value(lines[-1]) == expected


# ---------------------------------------------------------------------------
# sum_list -- plain sum(vals), rendered as running accumulation
# ---------------------------------------------------------------------------

_SUM_LIST_CASES = [[0, 1, 6], [6, 6, 6], [1, 2, 3], [0, 0, 0], [5, 1, 1]]


@pytest.mark.parametrize("vals", _SUM_LIST_CASES)
def test_sum_list_matches_builder(vals):
    expected = sum(vals)
    leaf = {"id": "L1", "op": "sum_list", "args": {"vals": vals}, "value": expected}
    lines = _sum_list(leaf)
    assert lines
    assert _last_value(lines[-1]) == expected
    # Exactly one eval line per addition beyond the first element -- no fused
    # multi-term jump.
    eval_lines = [l for l in lines if l.startswith("eval:")]
    assert len(eval_lines) == len(vals) - 1
    # Each partial sum must be the true running total up to that point.
    running = vals[0]
    for v, line in zip(vals[1:], eval_lines):
        running += v
        assert _last_value(line) == running


def test_sum_list_single_element_no_crash():
    leaf = {"id": "L1", "op": "sum_list", "args": {"vals": [7]}, "value": 7}
    lines = _sum_list(leaf)
    assert lines
    assert _last_value(lines[-1]) == 7


# ---------------------------------------------------------------------------
# bounded_min -- min(x^2+px+q for x in range(lo,hi+1)), all 3 clamp branches
# ---------------------------------------------------------------------------

_BOUNDED_MIN_CASES = [
    # (p, q, lo, hi) for f(x)=x^2+px+q, vertex c=-p/2 -- c strictly inside [lo, hi]
    (-8, 18, 1, 8),
    # c below lo (reject-style lane)
    (-4, 5, 5, 9),
    # c above hi
    (-18, 81, 0, 3),
    # c exactly at lo boundary
    (-6, 13, 3, 7),
    # c exactly at hi boundary
    (-12, 41, 2, 6),
    # negative vertex, negative minimum
    (10, 4, -7, -1),
]


def _brute_min(p, q, lo, hi):
    return min(x * x + p * x + q for x in range(lo, hi + 1))


@pytest.mark.parametrize("p,q,lo,hi", _BOUNDED_MIN_CASES)
def test_bounded_min_matches_builder(p, q, lo, hi):
    expected = vg._g_bounded_min(p, q, lo, hi)
    assert expected == _brute_min(p, q, lo, hi)
    leaf = {"id": "L1", "op": "bounded_min", "args": {"p": p, "q": q, "lo": lo, "hi": hi}, "value": expected}
    lines = _bounded_min(leaf)
    assert lines
    assert _last_value(lines[-1]) == expected


def test_bounded_min_derives_the_vertex_and_its_value():
    """The question writes x^2+px+q; c=-p/2 and k=q-c^2 are derived lines, not givens (W-GFIX58)."""
    p, q, lo, hi = -8, 18, 1, 8  # c=4, k=2
    lines = _bounded_min({"id": "L1", "op": "bounded_min", "args": {"p": p, "q": q, "lo": lo, "hi": hi},
                          "value": vg._g_bounded_min(p, q, lo, hi)})
    body = "\n".join(lines)
    assert "c=−(−8)/2=4" in body
    assert "c²=4²=16" in body
    assert "k=18−16=2" in body


def test_bounded_min_does_not_assert_the_minimiser():
    """The clamp must be derived via an explicit inequality, not stated bare."""
    p, q, lo, hi = -4, 5, 5, 9  # c=2 < lo, so x* = lo = 5
    c = 2
    expected = vg._g_bounded_min(p, q, lo, hi)
    assert expected == lo * lo + p * lo + q
    leaf = {"id": "L1", "op": "bounded_min", "args": {"p": p, "q": q, "lo": lo, "hi": hi}, "value": expected}
    lines = _bounded_min(leaf)
    case_line = next(l for l in lines if "x*=" in l and l.startswith("eval:") and "⇒" in l)
    assert f"{c}<{lo}" in case_line.replace(MINUS, "-")
    # And the clamped point must actually be used downstream, not just named.
    diff_line = next(l for l in lines if l.startswith(f"eval: x*{MINUS}c="))
    assert _last_value(diff_line) == lo - c


def test_bounded_min_wrong_minimiser_would_fail():
    """Sanity: a fabricated (wrong) minimiser must NOT match a correct value.

    This guards against the test itself being a tautology -- if this assertion
    ever passed, the value-matching checks above would be vacuous.
    """
    p, q, lo, hi = -4, 5, 5, 9
    correct = vg._g_bounded_min(p, q, lo, hi)
    c = -p // 2
    wrong = q - c * c  # the bug this module's brief warns against: the vertex value, unclamped
    assert wrong != correct


# ---------------------------------------------------------------------------
# mul -- owned across bands 59 (59.5 assembly), 61 (61.2.2), 62 (62.2.4)
# ---------------------------------------------------------------------------

_MUL_CASES = [(3, 4), (0, 9), (12, 5), (1, 1), (7, 8)]


@pytest.mark.parametrize("x,y", _MUL_CASES)
def test_mul_matches_builder(x, y):
    expected = x * y
    leaf = {"id": "L2", "op": "mul", "args": {"x": x, "y": y}, "value": expected}
    lines = _mul(leaf)
    assert lines
    assert _last_value(lines[-1]) == expected


# ---------------------------------------------------------------------------
# Pure-notation guard (own smaller check; the shared test module already
# sweeps every stage, this pins the specific renderers owned here)
# ---------------------------------------------------------------------------


def test_ineq_renderers_are_pure_notation():
    samples = [
        _sign_legal({"id": "L1", "op": "sign_legal", "args": {"m": -3, "a": 2, "b": 9}, "value": -21}),
        _amgm_gap({"id": "L1", "op": "amgm_gap", "args": {"x": 3, "y": 9}, "value": 36}),
        _cauchy_gap({"id": "L1", "op": "cauchy_gap", "args": {"a": 5, "b": 3, "c": 1, "d": 4}, "value": 289}),
        _disc({"id": "L1", "op": "disc", "args": {"a": 2, "b": 5, "c": -3}, "value": 49}),
        _sum_list({"id": "L1", "op": "sum_list", "args": {"vals": [0, 1, 6]}, "value": 7}),
        _bounded_min({"id": "L1", "op": "bounded_min", "args": {"p": -8, "q": 18, "lo": 1, "hi": 8}, "value": 2}),
        _mul({"id": "L2", "op": "mul", "args": {"x": 3, "y": 4}, "value": 12}),
    ]
    banned = (
        " the ", " and ", " with ", " from ", " then ", " where ", " for all ",
        "because", "therefore", "we ", "note that", "since ", " mod ", " gcd ",
        " lcm ", " sum ", " min ", " max ", " none ",
    )
    for lines in samples:
        for line in lines:
            body = line.partition(":")[2]
            assert "-" not in body, f"ASCII hyphen leaked into: {line!r}"
            low = f" {line.lower()} "
            for word in banned:
                assert word not in low, f"prose leaked into: {line!r}"


# ---------------------------------------------------------------------------
# End-to-end: real generators across seeds, mirroring the audit brief's own
# verification command. Confirms _build()'s emitted leaves for every stage
# that uses these ops render to a value matching the certified answer.
# ---------------------------------------------------------------------------

_STAGES_WITH_MY_OPS = [
    "59.1", "59.2", "59.2.1", "59.2.2", "59.2.3", "59.2.4",
    "59.3", "59.4", "59.5", "59.6", "59.7",
    "61.2.2", "62.2.4",
]


@pytest.mark.parametrize("stage", _STAGES_WITH_MY_OPS)
def test_stage_leaf_traces_match_answer_across_seeds(stage):
    gens = GeneratorRegistry.for_stage(stage, instantiate=False)
    assert gens, f"no generator registered for stage {stage}"
    g = GeneratorRegistry.get(gens[0])
    for seed in range(6):
        problem = g.generate(_rng=random.Random(seed))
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
    for stage in ["59.2", "59.3", "59.4", "59.5"]:
        gens = GeneratorRegistry.for_stage(stage, instantiate=False)
        g = GeneratorRegistry.get(gens[0])
        bodies = set()
        for seed in range(6):
            problem = g.generate(_rng=random.Random(seed))
            body = tuple(s.content for s in problem.steps if s.content.startswith("eval:"))
            bodies.add(body)
        assert len(bodies) > 1, f"stage {stage}: derivation body constant across seeds"


def test_assembly_stage_59_5_exposes_handoff():
    """59.5 (amgm_gap -> mul via $ref) must expose the L1->L2 handoff in-trace."""
    gens = GeneratorRegistry.for_stage("59.5", instantiate=False)
    g = GeneratorRegistry.get(gens[0])
    problem = g.generate(_rng=random.Random(0))
    content = [s.content for s in problem.steps]
    assert any(c.startswith("use: ") for c in content), "59.5 leaf L2 consumes L1 with no handoff line"
