"""Tests for band 60 (functional equation) leaf renderers.

Each test asserts on the actual derived arithmetic (values, not shape), per
the project's no-theater rule: a test that only checks a line "exists" or
that the renderer "doesn't crash" would still pass if the arithmetic were
wrong. ``vg._g_*`` is the builder's own independent arithmetic, so comparing
the renderer's output against it (with a random-case sweep, not just one
hand-picked example) is what actually pins the contract: the renderer must
reproduce the builder, not merely produce plausible-looking lines.
"""
from __future__ import annotations

import random

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators import verified_goal as vg
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.verified_goal_leaf_steps import _LEAF_RENDERERS
from olympiad_data.traces.strategy import verify_strategy_trace

_FE_STAGES = (
    "60.1",
    "60.2",
    "60.2.1",
    "60.2.2",
    "60.2.3",
    "60.2.4",
    "60.3",
    "60.4",
    "60.5",
    "60.6",
    "60.7",
)


def _leaf(op, value, **args) -> dict:
    return {"id": "L1", "op": op, "args": args, "value": value}


def _num(n) -> str:
    """Match the renderer's own minus glyph so string comparisons line up."""
    return str(n).replace("-", "−")


# ---------------------------------------------------------------------------
# affine_mod
# ---------------------------------------------------------------------------


def test_affine_mod_renders_the_reduction_arithmetic():
    # f(t)=7t+3 mod 10, x=4 -> lin=31, 31 = 10*3 + 1
    leaf = _leaf("affine_mod", 1, x=4, a=7, b=3, n=10)
    body = "\n".join(_LEAF_RENDERERS["affine_mod"](leaf))
    assert "7·4=28" in body
    assert "28+3=31" in body
    assert "31=10·q+r" in body
    assert "q=3; 10·3=30" in body
    assert "r=31−30=1" in body


def test_affine_mod_matches_builder_across_random_cases():
    rng = random.Random(0)
    for _ in range(200):
        a = rng.randint(1, 12)
        b = rng.randint(-12, 12)
        n = rng.randint(1, 15)
        x = rng.randint(-12, 12)
        value = vg._g_affine_mod(x, a, b, n)
        lines = _LEAF_RENDERERS["affine_mod"](_leaf("affine_mod", value, x=x, a=a, b=b, n=n))
        assert lines[-1].split("=")[-1] == _num(value)


# ---------------------------------------------------------------------------
# affine_compose2
# ---------------------------------------------------------------------------


def test_affine_compose2_chains_two_applications_with_a_handoff():
    a, b, n, x = 3, 1, 7, 2
    inner = vg._g_affine_mod(x, a, b, n)
    value = vg._g_affine_mod(inner, a, b, n)
    lines = _LEAF_RENDERERS["affine_compose2"](_leaf("affine_compose2", value, x=x, a=a, b=b, n=n))
    body = "\n".join(lines)
    assert f"use: x=f(x0)={inner}" in body
    assert lines[-1].split("=")[-1] == _num(value)
    # Both applications' mod-reduction identities must appear (two separate
    # reductions, not one fused/skipped step).
    assert body.count("0≤r<") == 2


def test_affine_compose2_matches_builder_across_random_cases():
    rng = random.Random(1)
    for _ in range(200):
        a = rng.randint(1, 9)
        b = rng.randint(-9, 9)
        n = rng.randint(2, 13)
        x = rng.randint(0, n - 1)
        inner = vg._g_affine_mod(x, a, b, n)
        value = vg._g_affine_mod(inner, a, b, n)
        lines = _LEAF_RENDERERS["affine_compose2"](
            _leaf("affine_compose2", value, x=x, a=a, b=b, n=n)
        )
        assert lines[-1].split("=")[-1] == _num(value)
        assert f"use: x=f(x0)={inner}" in "\n".join(lines)


# ---------------------------------------------------------------------------
# odd_transport
# ---------------------------------------------------------------------------


def test_odd_transport_derives_f0_from_the_shift():
    # g(x)=f(x)-c odd, c=3, f(5)=-5: f(0)=3, g(5)=-8, g(-5)=8, f(-5)=11, answer 14 = 3c - v.
    leaf = _leaf("odd_transport", 14, c=3, k=5, v=-5)
    lines = _LEAF_RENDERERS["odd_transport"](leaf)
    body = "\n".join(lines)
    assert "f(0)=c=3" in body
    assert "g(5)=f(5)−c=−5−3=−8" in body
    assert "g(−5)=−g(5)=−(−8)=8" in body
    assert "f(−5)=g(−5)+c=8+3=11" in body
    assert lines[-1].endswith("=11+3=14")


def test_odd_transport_positive_g_has_no_restated_negation():
    leaf = _leaf("odd_transport", -13, c=-2, k=2, v=7)
    lines = _LEAF_RENDERERS["odd_transport"](leaf)
    body = "\n".join(lines)
    assert "−−" not in body  # no fused double-minus (e.g. "5−−5")
    assert "g(−2)=−g(2)=−9" in body and "=−9=−9" not in body
    assert lines[-1].endswith("=−11−2=−13")


def test_odd_transport_matches_builder_across_random_cases():
    rng = random.Random(2)
    for _ in range(100):
        c = rng.choice([w for w in range(-6, 7) if w])
        k = rng.randint(1, 8)
        v = rng.randint(-8, 8)
        expected = 3 * c - v
        lines = _LEAF_RENDERERS["odd_transport"](_leaf("odd_transport", expected, c=c, k=k, v=v))
        assert lines[-1].split("=")[-1] == _num(expected)
        # f(0) and f(-k) are each derived on their own line before the sum.
        assert lines[1].endswith(f"f(0)=c={_num(c)}")
        assert lines[-2].split("=")[-1] == _num(2 * c - v)


# ---------------------------------------------------------------------------
# table_compose2
# ---------------------------------------------------------------------------


def test_table_compose2_shows_both_lookups_separately():
    table = [[0, 2], [1, 0], [2, 1]]  # f(0)=2, f(2)=1
    leaf = _leaf("table_compose2", 1, table=table, x0=0)
    lines = _LEAF_RENDERERS["table_compose2"](leaf)
    body = "\n".join(lines)
    assert "f(0)=2" in body  # first lookup
    assert "f(2)=1" in body  # second lookup, on a separate line
    assert lines[-1].split("=")[-1] == "1"
    assert sum(1 for line in lines if line.startswith("eval:")) == 2


def test_table_compose2_matches_builder_across_random_cases():
    rng = random.Random(3)
    for _ in range(100):
        n = rng.randint(2, 12)
        perm = list(range(n))
        rng.shuffle(perm)
        table = [[i, perm[i]] for i in range(n)]
        x0 = rng.randint(0, n - 1)
        expected = vg._g_table_compose2([(k, v) for k, v in table], x0)
        lines = _LEAF_RENDERERS["table_compose2"](
            _leaf("table_compose2", expected, table=table, x0=x0)
        )
        assert lines[-1].split("=")[-1] == _num(expected)


# ---------------------------------------------------------------------------
# affine_fit
# ---------------------------------------------------------------------------


def test_affine_fit_renders_both_components():
    p0, p1 = [0, 3], [4, 15]
    leaf = _leaf("affine_fit", [3, 3], p0=p0, p1=p1)
    lines = _LEAF_RENDERERS["affine_fit"](leaf)
    body = "\n".join(lines)
    assert "15−3=12" in body
    assert "4−0=4" in body
    assert "a=⌊12/4⌋=3" in body
    assert "b=3−0=3" in body


def test_affine_fit_negative_intercept_no_double_minus():
    p0, p1 = [0, -4], [4, 8]
    leaf = _leaf("affine_fit", [3, -4], p0=p0, p1=p1)
    lines = _LEAF_RENDERERS["affine_fit"](leaf)
    body = "\n".join(lines)
    assert "−−" not in body
    assert "8−(−4)=12" in body
    assert "b=−4−0=−4" in body


def test_affine_fit_matches_builder_across_random_cases():
    rng = random.Random(4)
    for _ in range(200):
        slope = rng.randint(1, 6)
        inter = rng.randint(-8, 8)
        p0 = [0, inter]
        p1 = [rng.randint(1, 5), 0]
        p1[1] = slope * p1[0] + inter
        expected = vg._g_affine_fit(p0, p1)
        lines = _LEAF_RENDERERS["affine_fit"](_leaf("affine_fit", expected, p0=p0, p1=p1))
        # Last two eval lines carry a·x0 then b; b is the final derived value.
        assert lines[-1].split("=")[-1] == _num(expected[1])
        # a appears as the result of the floor-division eval line.
        a_line = next(line for line in lines if line.startswith("eval: a="))
        assert a_line.split("=")[-1] == _num(expected[0])


# ---------------------------------------------------------------------------
# Full-stage integration: valid trace, varies across seeds, no ASCII hyphen.
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("stage", _FE_STAGES)
def test_stage_trace_is_valid_and_varies_across_seeds(stage):
    gen = GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])
    bodies = set()
    for seed in range(8):
        problem = gen.generate(_rng=random.Random(seed))
        report = verify_strategy_trace(problem.steps)
        assert report.valid, (stage, report.errors)
        bodies.add(tuple(s.content for s in problem.steps))
    assert len(bodies) > 1, f"{stage}: trace body constant across seeds (magic jump)"


@pytest.mark.parametrize("stage", _FE_STAGES)
def test_stage_leaves_all_have_registered_renderers(stage):
    checked = 0
    for seed in range(8):
        for case in vg._CASE_TYPES:
            try:
                built = vg._build(stage, "kind", case, random.Random(seed))
            except Exception:
                continue
            missing = [leaf["op"] for leaf in built.leaves if leaf["op"] not in _LEAF_RENDERERS]
            assert not missing, (stage, case, missing)
            checked += 1
    assert checked, f"{stage}: no case was actually exercised"


@pytest.mark.parametrize("stage", _FE_STAGES)
def test_stage_leaf_lines_use_no_ascii_hyphen(stage):
    for seed in range(8):
        problem = GeneratorRegistry.get(
            GeneratorRegistry.for_stage(stage, instantiate=False)[0]
        ).generate(_rng=random.Random(seed))
        for step in problem.steps:
            if step.content.startswith(("rw:", "eval:", "use:")):
                body = step.content.partition(":")[2]
                assert "-" not in body, (stage, step.content)
