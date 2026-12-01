"""W-RC41: the Python ops of `ops/closure_a.py` and the Python lanes of bands 41-45 (41.4, 41.5, 42.4, 43.4, 43.5).

- Parity: every emitter of every op prints the same text as the op's reference, on `OPS_PARITY_N` seeded questions
  (default 60; the gate runs 1,000); every emitter applies to some input; the generator varies its inputs.
- Shapes: each op writes at least one program shape per emitter (`api_surface.program_shape`).
- Real draws: the lane block of each Python lane compiles its real draws (seeds 1-400, the first 40) into programs
  that admission's own judge accepts, every variant. 42.4 and 43.4 reuse `cycle_colorings` and `necklaces`
  (`counting.py`) on ranges wider than those ops' parity generators (n up to 24 and 20, colors up to 12 and 10), so
  their lanes are also judged on the draws with the largest numbers.
- Each reference agrees with a value worked by hand (N-54), and each refusal is named.
- Falsification: an emitter with a real mistake and a wrong reference each fail parity.
"""
from __future__ import annotations

import os
import random
import re
from pathlib import Path

import pytest

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import api_surface as API
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import closure_a  # noqa: F401  (the module under test)
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import judge_every_variant, op_lane
from test_parity import diversity_bar, parity_failures, parity_run

N_INPUTS = int(os.environ.get("OPS_PARITY_N", "60"))
TRACES = Path(__file__).resolve().parents[3] / "docs/specs/02-track-b-curriculum-and-rl/traces"
FILE = TRACES / "band-41-45-rounded-closure/rounded-closure-a.md"
MINE = sorted(op.name for op in R.all_ops() if op.module == "closure_a")
LANES = [("41.4", "rounded_closure_41_4"), ("41.5", "rounded_closure_41_5"), ("42.4", "rounded_closure_42_4"),
         ("43.4", "rounded_closure_43_4"), ("43.5", "rounded_closure_43_5")]


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def fam():
    return F.load_family([FILE])


def reference(op_name: str, question: str, op_line: str) -> str:
    """The op's reference oracle on a question, through the transcriber (the path parity takes)."""
    atoms = TR.transcribe(question)
    args = [R.Arg(OC.atom_type(atoms.ref(r)), None, atoms.ref(r), None) for r in LS.parse_op_line(op_line).refs()]
    return R.lookup(op_name).reference(*args)


def test_the_module_registers_its_ops():
    assert MINE == ["ballot_paths", "bounded_partitions", "bracket_sequences", "noncrossing_matchings",
                    "polygon_triangulations"]
    assert [len(R.lookup(n).python_emitters) for n in MINE] == [3, 2, 3, 3, 3]


@pytest.mark.parametrize("name", MINE)
def test_every_emitter_prints_the_same_and_the_reference(ex, name):
    op = R.lookup(name)
    failures, seen, _, n_questions = parity_run(op, ex, N_INPUTS)
    assert failures == [], failures[:3]
    assert max(seen) == len(op.python_emitters), seen  # every emitter applied to some input
    assert n_questions >= diversity_bar(op, N_INPUTS), n_questions


# Emitters the program-shape key counts as one skeleton (W-OPFIX 2026-11-07: an arithmetic expression over numbers
# and names is one token `E`, the Q-PY audit's `shape3`). Measured debt, not an exemption: the test fails when the
# op reaches one shape per emitter again, so the entry has to go.
SHARED_SKELETON = {
    "ballot_paths": "comb(u + r, u) - comb(u + r, u - 1) and comb(u + r, r) - comb(u + r, r + 1) are one skeleton, "
                    "`math.comb(E, n) - math.comb(E, E)`; a third skeleton needs another call (Q-PY W2 (b))",
}


@pytest.mark.parametrize("name", MINE)
def test_a_program_shape_per_emitter(name):
    op = R.lookup(name)
    rng = random.Random(f"{name}|shapes")
    shapes = set()
    for _ in range(20):
        c = R.case(op.parity(rng))
        for comp in OC.fill_variants(op_lane("x.1", "parity", f"op: {c.op_line}"), c.question):
            shapes.add(API.program_shape(comp.filled.body))
    if name in SHARED_SKELETON:
        assert len(shapes) == len(op.python_emitters) - 1, (SHARED_SKELETON[name], shapes)
        return
    assert len(shapes) >= len(op.python_emitters), shapes


def _kept_seeds(drawer, block, stage, lane, n):
    seeds = []
    for seed in range(1, 401):
        d = drawer.draw_lane(stage, lane, seed)
        if d is None or A.predicate_hit(block, d) is not None:
            continue
        seeds.append(seed)
        if len(seeds) == n:
            break
    return seeds


@pytest.mark.parametrize("stage,lane", LANES)
def test_the_lane_block_admits_its_real_draws(ex, drawer, fam, stage, lane):
    block = fam.blocks[(stage, lane)]["python"]
    seeds = _kept_seeds(drawer, block, stage, lane, 40)
    assert len(seeds) == 40, seeds
    judged = judge_every_variant(drawer, ex, block, stage, lane, seeds)
    bad = [(j.seed, j.question, [v[1:] for v in j.variants if v[1] is not None]) for j in judged if not j.admitted]
    assert bad == [], bad[:3]


def test_the_catalan_lane_admits_every_surface(ex, drawer, fam):
    """41.4 draws five Catalan objects; each op line serves its surface on a real draw, every variant admitted."""
    block = fam.blocks[("41.4", "rounded_closure_41_4")]["python"]
    first = {}
    for seed in range(1, 401):
        d = drawer.draw_lane("41.4", "rounded_closure_41_4", seed)
        line = LS.select_op(block, d.question)
        first.setdefault(line.text, seed)
    assert len(first) == len(block.op_lines) == 5, first
    judged = judge_every_variant(drawer, ex, block, "41.4", "rounded_closure_41_4", sorted(first.values()))
    assert all(j.admitted for j in judged), [(j.seed, j.variants) for j in judged if not j.admitted]


@pytest.mark.parametrize("stage,lane", [("42.4", "rounded_closure_42_4"), ("43.4", "rounded_closure_43_4")])
def test_a_reused_op_admits_the_largest_real_draws(ex, drawer, fam, stage, lane):
    """The 10 draws of seeds 1-400 with the largest product of the two numbers (cycle length or beads, colors): the
    ranges past the reused op's parity generator."""
    block = fam.blocks[(stage, lane)]["python"]
    sized = []
    for seed in range(1, 401):
        d = drawer.draw_lane(stage, lane, seed)
        a = TR.transcribe(d.question)
        n, c = (int(a.ref(f"n{k}").value) for k in (1, 2))
        sized.append((n * c, n, c, seed))
    top = sorted(set(sized), reverse=True)[:10]
    assert top[0][1] > 12 or top[0][2] > 10, top[0]  # past the parity generators' ranges
    judged = judge_every_variant(drawer, ex, block, stage, lane, [s for *_, s in top])
    assert all(j.admitted for j in judged), [(j.seed, j.question, j.variants) for j in judged if not j.admitted]


@pytest.mark.parametrize("op_name,question,op_line,want", [
    # C_4 = 14: (()()), ...; C(8, 4) / 5 = 70 / 5
    ("bracket_sequences", "Count the objects of the stated Catalan family. Data: brackets: n=4 pairs, length 8.",
     "bracket_sequences(n1, n2)", "14"),
    # a hexagon has C_4 = 14 triangulations; a pentagon C_3 = 5
    ("polygon_triangulations", "Count the objects of the stated Catalan family. Data: convex polygon, sides=6, "
     "triangulations.", "polygon_triangulations(n1)", "14"),
    ("polygon_triangulations", "Count the objects of the stated Catalan family. Data: convex polygon, sides=5, "
     "triangulations.", "polygon_triangulations(n1)", "5"),
    # 6 points: C_3 = 5 non-crossing matchings
    ("noncrossing_matchings", "Count the objects of the stated Catalan family. Data: non-crossing matchings, 6 points.",
     "noncrossing_matchings(n1)", "5"),
    # up=2, right=3: C(5, 2) − C(5, 1) = 10 − 5 = 5; listed by hand: RRRUU, RRURU, RURRU, RRUUR, RURUR
    ("ballot_paths", "Count paths that never rise above the diagonal (total minus reflected-bad). Data: up=2, right=3.",
     "ballot_paths(n1, n2)", "5"),
    # 6 into parts ≤ 3: 3+3, 3+2+1, 3+1+1+1, 2+2+2, 2+2+1+1, 2+1+1+1+1, 1×6 = 7
    ("bounded_partitions", "Count partitions of n into parts of bounded size. Data: n=6, parts ≤ 3.",
     "bounded_partitions(n1, n2)", "7"),
    # 5 into parts ≤ 2: 2+2+1, 2+1+1+1, 1×5 = 3
    ("bounded_partitions", "Count partitions of n into parts of bounded size. Data: n=5, parts ≤ 2.",
     "bounded_partitions(n1, n2)", "3"),
])
def test_references_agree_with_hand_values(ex, op_name, question, op_line, want):
    assert reference(op_name, question, op_line) == want
    bodies = [c.filled.body for c in OC.fill_variants(op_lane("x.1", "t", f"op: {op_line}"), question)]
    assert [r.out for r in ex.run_many(bodies)] == [want + "\n"] * len(bodies)


@pytest.mark.parametrize("question,op_line,code", [
    # the length is not twice the pairs
    ("Count the objects of the stated Catalan family. Data: brackets: n=4 pairs, length 9.", "bracket_sequences(n1, n2)",
     "no_emitter"),
    # an odd number of points has no perfect matching
    ("Count the objects of the stated Catalan family. Data: non-crossing matchings, 7 points.",
     "noncrossing_matchings(n1)", "no_emitter"),
    # a 2-gon is no polygon
    ("Count the objects of the stated Catalan family. Data: convex polygon, sides=2, triangulations.",
     "polygon_triangulations(n1)", "no_emitter"),
    # more up-steps than right-steps end above the diagonal
    ("Count paths that never rise above the diagonal (total minus reflected-bad). Data: up=5, right=3.",
     "ballot_paths(n1, n2)", "no_emitter"),
    # a part bound above n
    ("Count partitions of n into parts of bounded size. Data: n=4, parts ≤ 6.", "bounded_partitions(n1, n2)",
     "no_emitter"),
])
def test_refusals_are_named(question, op_line, code):
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(op_lane("x.1", "t", f"op: {op_line}"), question)
    assert exc.value.code == code, exc.value


def _variant(base: str, name: str, emitters: tuple, ref=None) -> R.Op:
    good = R.lookup(base)

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, name + c.op_line[len(base):], c.declare, c.wording)
    return R.Op(name, good.params, good.result_type, emitters, good.comparator, good.why, good.words, parity,
                ref or good.reference, module="closure_a_test")


def test_parity_catches_a_reflection_off_by_one(ex):
    """Falsification: reflecting to C(u + r, u − 2) reads both numbers and is wrong on every input."""
    def wrong(u, r):
        return R.Prog((), f"math.comb({u.py} + {r.py}, {u.py}) - math.comb({u.py} + {r.py}, {u.py} - 2)")
    try:
        R.register(lambda: _variant("ballot_paths", "ballot_paths_broken",
                                    R.lookup("ballot_paths").python_emitters + (R.Emitter("u − 2", wrong),)))
        failures, _, _ = parity_failures(R.lookup("ballot_paths_broken"), ex, n=40)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("ballot_paths_broken")


def test_parity_catches_a_wrong_reference(ex):
    """Falsification of the oracle: partitions into parts < m in place of ≤ m."""
    def wrong(n, m):
        total, cap = int(n.atom.value), int(m.atom.value)
        ways = [1] + [0] * total
        for part in range(1, cap):
            for s in range(part, total + 1):
                ways[s] += ways[s - part]
        return str(ways[total])
    try:
        R.register(lambda: _variant("bounded_partitions", "bounded_partitions_wrong_ref",
                                    R.lookup("bounded_partitions").python_emitters, ref=wrong))
        failures, _, _ = parity_failures(R.lookup("bounded_partitions_wrong_ref"), ex, n=40)
        assert any("reference" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("bounded_partitions_wrong_ref")


def test_every_python_lane_prints_one_integer(ex, drawer, fam):
    """The response is the answer target (Spec 03 R-7): each Python lane prints a bare integer, the DSL answer's
    digits, on its first real draw (no sympy wrapper text, no float)."""
    for stage, lane in LANES:
        block = fam.blocks[(stage, lane)]["python"]
        (seed,) = _kept_seeds(drawer, block, stage, lane, 1)
        d = drawer.draw_lane(stage, lane, seed)
        bodies = [c.filled.body for c in OC.fill_variants(block, d.question, d.answer)]
        for r in ex.run_many(bodies):
            assert re.fullmatch(r"\d+\n", r.out) and r.out.strip() == d.answer.replace(",", ""), (stage, r.out, d.answer)
