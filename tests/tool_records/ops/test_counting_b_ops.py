"""W-API2: the counting Python op of `ops/counting_b.py` and the 17.3 dual lanes (maintainer ruling 6, 2026-11-06).

- Parity: every emitter of every op prints the same text as the op's reference, on `OPS_PARITY_N` seeded questions
  (default 60; the gate runs 1,000); every emitter applies to some input; the generator varies its inputs.
- Shapes: each op writes at least one program shape per emitter (`api_surface.program_shape`).
- Real draws: the Python block of each dual lane compiles real draws (seeds 1-400, the first 30 its key picks for
  Python and its predicates keep) into programs that admission's own judge accepts, every variant.
- Each reference agrees with a value worked by hand (N-54), and every emitter prints it.
- Each refusal is named.
- Falsification: an emitter with a real mistake and a wrong reference each fail parity.
"""
from __future__ import annotations

import os
import random
from pathlib import Path

import pytest

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import api_surface as API
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import counting_b  # noqa: F401  (the module under test)
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import judge_every_variant, op_lane
from test_parity import diversity_bar, parity_failures, parity_run

N_INPUTS = int(os.environ.get("OPS_PARITY_N", "60"))
TRACES = Path(__file__).resolve().parents[3] / "docs/specs/02-track-b-curriculum-and-rl/traces"
FILES = [TRACES / "band-17-strategy-recognition/strategy-recognition.md"]
MINE = sorted(op.name for op in R.all_ops() if op.module == "counting_b")
# recurrence_tiling reuses band 15's `arith.tilings_1_2`; its real draws are checked here
LANES = [("17.3", "direct_count_subsets"), ("17.3", "recurrence_tiling")]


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
    return F.load_family(FILES)


def reference(op_name: str, question: str, op_line: str) -> str:
    """The op's reference oracle on a question, through the transcriber (the path parity takes)."""
    atoms = TR.transcribe(question)
    args = [R.Arg(OC.atom_type(atoms.ref(r)), None, atoms.ref(r), None) for r in LS.parse_op_line(op_line).refs()]
    return R.lookup(op_name).reference(*args)


def test_the_module_registers_its_ops():
    assert MINE == ["subset_count"]
    assert [len(R.lookup(n).python_emitters) for n in MINE] == [3]  # W-LIBFIRST: the itertools.product enumeration is gone


def test_the_stage_is_dual():
    """Ruling 6: 17.3 may hold a Python block beside the Lean block (STYLE §6.1); its band neighbours may not."""
    assert LS.dual_allowed("17.3")
    for stage in ("17.2", "17.4", "17.10"):
        assert not LS.dual_allowed(stage), stage


@pytest.mark.parametrize("name", MINE)
def test_every_emitter_prints_the_same_and_the_reference(ex, name):
    op = R.lookup(name)
    failures, seen, _, n_questions = parity_run(op, ex, N_INPUTS)
    assert failures == [], failures[:3]
    assert max(seen) == len(op.python_emitters), seen  # every emitter applied to some input
    assert n_questions >= diversity_bar(op, N_INPUTS), n_questions


@pytest.mark.parametrize("name", MINE)
def test_a_program_shape_per_emitter(name):
    op = R.lookup(name)
    rng = random.Random(f"{name}|shapes")
    shapes = set()
    for _ in range(30):
        c = R.case(op.parity(rng))
        for comp in OC.fill_variants(op_lane("x.1", "parity", f"op: {c.op_line}"), c.question):
            shapes.add(API.program_shape(comp.filled.body))
    assert len(shapes) >= len(op.python_emitters), shapes


@pytest.mark.parametrize("stage,lane", LANES)
def test_the_lane_block_admits_its_real_draws(ex, drawer, fam, stage, lane):
    block = fam.blocks[(stage, lane)]["python"]
    seeds = []
    for seed in range(1, 401):
        if LS.DrawKey(stage, lane, seed, True).tool() != "python":
            continue
        d = drawer.draw_lane(stage, lane, seed)
        if d is None or A.predicate_hit(block, d) is not None:
            continue
        seeds.append(seed)
        if len(seeds) == 30:
            break
    assert len(seeds) >= 20, seeds
    judged = judge_every_variant(drawer, ex, block, stage, lane, seeds)
    bad = [(j.seed, j.question, [v[1:] for v in j.variants if v[1] is not None]) for j in judged if not j.admitted]
    assert bad == [], bad[:3]


@pytest.mark.parametrize("op_name,question,op_line,want", [
    # 2^6
    ("subset_count", "How many subsets does a 6-element set have? Choose direct counting or a recurrence and carry it "
     "out.", "subset_count(n1)", "64"),
    # 2^13 (the DSL writes 8,192)
    ("subset_count", "A set has 13 elements. Choose the opening and report its number of subsets.", "subset_count(n1)",
     "8192"),
    # the empty set has one subset
    ("subset_count", "Open with the right route and give the subset count of a 0-element set.", "subset_count(n1)", "1"),
])
def test_references_agree_with_hand_values(ex, op_name, question, op_line, want):
    assert reference(op_name, question, op_line) == want
    bodies = [c.filled.body for c in OC.fill_variants(op_lane("x.1", "t", f"op: {op_line}"), question)]
    assert [r.out for r in ex.run_many(bodies)] == [want + "\n"] * len(bodies)


@pytest.mark.parametrize("question,op_line,code", [
    # a negative count is no set size
    ("A set has −3 elements. Choose the opening and report its number of subsets.", "subset_count(n1)", "no_emitter"),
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
                ref or good.reference, module="counting_b_test")


def test_parity_catches_the_proper_subsets(ex):
    """Falsification: `range(n)` as the sum's bound drops k = n, the full set (2^n − 1)."""
    def wrong(n):
        m = counting_b._sc_n(n)
        return R.Prog((), f"sum(math.comb({m}, k) for k in range({m}))")
    try:
        R.register(lambda: _variant("subset_count", "subset_count_broken",
                                    R.lookup("subset_count").python_emitters + (R.Emitter("proper", wrong),)))
        failures, _, _ = parity_failures(R.lookup("subset_count_broken"), ex, n=40)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("subset_count_broken")


def test_parity_catches_a_wrong_reference(ex):
    """Falsification of the oracle: n² instead of 2ⁿ."""
    def wrong(n):
        return str(counting_b._size(n, 0) ** 2)
    try:
        R.register(lambda: _variant("subset_count", "subset_count_wrong_ref",
                                    R.lookup("subset_count").python_emitters, ref=wrong))
        failures, _, _ = parity_failures(R.lookup("subset_count_wrong_ref"), ex, n=40)
        assert any("reference" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("subset_count_wrong_ref")
