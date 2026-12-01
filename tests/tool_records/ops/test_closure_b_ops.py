"""Spec 03 T-703 (W-RC46): the Python op of `ops/closure_b.py`, `orbit_until_repeat` (46.5).

- Parity: the three emitters print the same text as the op's reference on `OPS_PARITY_N` seeded questions
  (default 60; the gate runs 1,000); every emitter applies; the generator varies its inputs.
- Shapes: the op writes three distinct program shapes (`api_surface.program_shape`), each one search loop
  (`Emitter(loop=True)`).
- Real draws: the 46.5 lane compiles the real draws of seeds 1-30 into programs that admission's own judge accepts,
  every variant.
- The reference agrees with values worked by hand, and with a set-based walk over every map of {0..3} to itself
  from every start (another route than its `list.index` cut).
- Each refusal is named: a table that leaves its domain, a start outside it.
- Falsification: an emitter that stops one step early and a reference that keeps the repeat each fail parity.
"""
from __future__ import annotations

import ast
import itertools
import os
from pathlib import Path

import pytest

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import api_surface as API
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records.ops import closure_b
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import judge_every_variant, op_lane
from test_parity import diversity_bar, parity_failures, parity_run

N_INPUTS = int(os.environ.get("OPS_PARITY_N", "60"))
FILE = F.TRACES / "band-46-49-rounded-closure/rounded-closure-b.md"
STAGE, LANE = "46.5", "rounded_closure_46_5"


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def lane():
    return F.load_family([FILE]).blocks[(STAGE, LANE)]["python"]


def _question(f: list, start: int) -> str:
    return (f"Compute exactly. Iterate f from the start and give its orbit. Values: f=[{','.join(map(str, f))}] on "
            f"\\{{0..{len(f) - 1}\\}}, start={start}.")


def _reference(f: list, start: int) -> str:
    atoms = TR.transcribe(_question(f, start))
    args = [R.Arg(OC.atom_type(atoms.ref(r)), None, atoms.ref(r), None) for r in ("d1", f"n{len(f) + 2}")]
    return R.lookup("orbit_until_repeat").reference(*args)


def test_the_module_registers_its_op_with_three_loop_emitters():
    ops = sorted(op.name for op in R.all_ops() if op.module == "closure_b")
    assert ops == ["orbit_until_repeat"]
    op = R.lookup("orbit_until_repeat")
    assert len(op.python_emitters) == 3 and all(e.loop for e in op.python_emitters)
    assert op.comparator == "record"


def test_every_emitter_prints_the_same_and_the_reference(ex):
    op = R.lookup("orbit_until_repeat")
    failures, seen, _, n_questions = parity_run(op, ex, N_INPUTS)
    assert failures == [], failures[:3]
    assert max(seen) == 3, seen  # every emitter applied to some input
    assert n_questions >= diversity_bar(op, N_INPUTS), n_questions


def test_three_shapes_each_one_search_loop():
    shapes = set()
    for f, start in (([4, 0, 2, 0, 3], 3), ([0, 0, 2, 1], 2), ([1, 2, 3, 4, 5, 0], 0)):
        lane = op_lane("x.1", "parity", "wording: 0", f"op: orbit_until_repeat(d1, n{len(f) + 2})")
        for comp in OC.fill_variants(lane, _question(f, start)):
            body = comp.filled.body
            assert body.count("while ") == 1 and "for " not in body, body
            shapes.add(API.program_shape(body))
    assert len(shapes) == 3, shapes


@pytest.mark.parametrize("f, start, want", [
    ([4, 0, 2, 0, 3], 3, "([3, 0, 4], 3)"),   # 3 -> 0 -> 4 -> 3 repeats
    ([0, 0, 2, 1], 2, "([2], 1)"),             # 2 is a fixed point
    ([1, 2, 3, 4, 5, 0], 0, "([0, 1, 2, 3, 4, 5], 6)"),  # one 6-cycle through every point
    ([1, 2, 2, 0], 0, "([0, 1, 2], 3)"),       # a tail into the fixed point 2
])
def test_the_reference_agrees_with_hand_values(ex, f, start, want):
    assert _reference(f, start) == want
    lane = op_lane("x.1", "t", "wording: 0", f"op: orbit_until_repeat(d1, n{len(f) + 2})")
    bodies = [c.filled.body for c in OC.fill_variants(lane, _question(f, start))]
    assert [r.out for r in ex.run_many(bodies)] == [want + "\n"] * 3


def test_the_reference_agrees_with_a_set_walk_over_every_map_of_four_points():
    """Every map of {0..3} to itself from every start (1,024 cases): walk with a set of seen points."""
    for f in itertools.product(range(4), repeat=4):
        for start in range(4):
            seen, orbit, x = set(), [], start
            while x not in seen:
                seen.add(x)
                orbit.append(x)
                x = f[x]
            assert _reference(list(f), start) == f"({orbit}, {len(orbit)})", (f, start)


def test_the_lane_admits_its_real_draws(ex, drawer, lane):
    judged = judge_every_variant(drawer, ex, lane, STAGE, LANE, range(1, 31))
    bad = [(j.seed, j.question, [v[1:] for v in j.variants if v[1] is not None]) for j in judged if not j.admitted]
    assert bad == [], bad[:3]
    assert {len(j.variants) for j in judged} == {3}
    for j in judged:
        assert A.predicate_hit(lane, drawer.draw_lane(STAGE, LANE, j.seed)) is None


@pytest.mark.parametrize("table, start, match", [
    ("[4,0,2,0,5]", 3, "leaves its domain"),
    ("[1,0,2]", 5, "is not in 0..2"),
    ("[−1,0,1]", 0, "is not a natural number"),
    ("[[0,1],[1,0]]", 0, "is not a flat list of numbers"),
])
def test_refusals_are_named(table, start, match):
    question = (f"Compute exactly. Iterate f from the start and give its orbit. Values: f={table} on \\{{0..2\\}}, "
                f"start={start}.")
    count = len(TR.transcribe(question).numbers)
    lane = op_lane("x.1", "t", "wording: 0", f"op: orbit_until_repeat(d1, n{count})")
    with pytest.raises(OC.CompileError, match=match) as exc:
        OC.fill_variants(lane, question)
    assert exc.value.code == "no_emitter", exc.value


def _variant(name: str, emitters: tuple, reference=None) -> R.Op:
    good = R.lookup("orbit_until_repeat")

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, name + c.op_line[len(good.name):], c.declare, c.wording)
    return R.Op(name, good.params, good.result_type, emitters, good.comparator, good.why, good.words, parity,
                reference or good.reference, module="closure_b_test")


def test_parity_catches_an_emitter_that_stops_one_step_early(ex):
    """Falsification: a loop that tests the image of the image stops before the last new point."""
    def early(f, start):
        name, line, _ = closure_b._checked(f, start)
        step = f"while {name}[{name}[orbit[-1]]] not in orbit:\n    orbit += [{name}[orbit[-1]]]"
        return R.Prog((line, f"orbit = [{start.py}]", step), "(orbit, len(orbit))")
    try:
        R.register(lambda: _variant("orbit_until_repeat_broken",
                                    R.lookup("orbit_until_repeat").python_emitters + (R.Emitter("early", early, loop=True),)))
        failures, _, _ = parity_failures(R.lookup("orbit_until_repeat_broken"), ex, n=40)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("orbit_until_repeat_broken")


def test_parity_catches_a_reference_that_keeps_the_repeat(ex):
    """Falsification of the oracle: the orbit with its first repeated point left on."""
    def wrong(f, start):
        orbit, _ = ast.literal_eval(closure_b._orbit_reference(f, start))
        vals = closure_b._table(f)
        orbit = orbit + [vals[orbit[-1]]]
        return f"({orbit}, {len(orbit)})"
    try:
        R.register(lambda: _variant("orbit_until_repeat_badref", R.lookup("orbit_until_repeat").python_emitters, wrong))
        failures, _, _ = parity_failures(R.lookup("orbit_until_repeat_badref"), ex, n=40)
        assert failures and all("reference" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("orbit_until_repeat_badref")


def test_the_lane_reads_the_dsl_answer_as_the_printed_tuple(lane):
    """`orbit=[3, 0, 4];length=3` is the record's `([3, 0, 4], 3)` under the typing admission judges with; the
    comparator refuses a wrong length and a reordered orbit."""
    from olympiad_data.tool_records import comparator as C
    from olympiad_data.tool_records import lane_spec as LS

    guess = "orbit=[3, 0, 4];length=3"
    typ, read = OC.compile_lane(lane, _question([4, 0, 2, 0, 3], 3), guess, LS.DrawKey(STAGE, LANE, 1)).typing
    want = C.read_guess(guess, typ, read)
    assert C.same(want, C.read_stdout("([3, 0, 4], 3)", typ), typ)
    assert not C.same(want, C.read_stdout("([3, 0, 4], 4)", typ), typ)
    assert not C.same(want, C.read_stdout("([3, 4, 0], 3)", typ), typ)
