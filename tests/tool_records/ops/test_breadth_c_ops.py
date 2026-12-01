"""W-VB80: the Python ops of `ops/breadth_c.py` and the Python lanes of bands 80-84 (80.9, 80.11, 80.15, 80.16, 82.9,
82.10, 82.11, 82.14, 82.15, 83.15, 84.11, 84.20).

- Parity: every emitter of every op prints the same text as the op's reference, on `OPS_PARITY_N` seeded questions
  (default 60; the gate runs 1,000); every emitter applies to some input; the generator varies its inputs.
- Shapes: each op writes at least one program shape per emitter (`api_surface.program_shape`).
- Real draws: the lane block of each Python lane compiles every real draw of seeds 1-400 into programs that
  admission's own judge accepts, every variant.
- Each reference agrees with a value worked by hand (N-54), and each refusal is named.
- Falsification: an emitter with a real mistake and a wrong reference each fail parity.
"""
from __future__ import annotations

import os
import random
import re
from fractions import Fraction

import pytest
from op_draws import judge_every_variant, op_lane
from test_parity import diversity_bar, parity_failures, parity_run

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import api_surface as API
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import breadth_c  # noqa: F401  (the module under test)
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

N_INPUTS = int(os.environ.get("OPS_PARITY_N", "60"))
FILE = F.TRACES / "band-80-84-breadth/verified-goal-80-84.md"
MINE = sorted(op.name for op in R.all_ops() if op.module == "breadth_c")
STAGES = ("80.9", "80.11", "80.15", "80.16", "82.9", "82.10", "82.11", "82.14", "82.15", "83.15", "84.11", "84.20")
LANES = [(s, f"verified_goal_sibling_{s.replace('.', '_')}") for s in STAGES]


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
    assert MINE == ["b80_expectation_2", "b80_expectation_3", "b80_expectation_4", "b80_partition_expectation",
                    "b80_total_expectation", "b80_union_measure_3", "b80_union_measure_4", "b80_union_measure_5",
                    "b82_composite", "b82_factor_through", "b82_identity_law", "b82_naturality", "b82_square",
                    "b83_least_squares_grid", "b84_bfs_layers_2", "b84_bfs_layers_3", "b84_bfs_layers_4",
                    "b84_bfs_layers_5", "b84_bfs_layers_6", "b84_bfs_layers_7"]
    assert {n: len(R.lookup(n).python_emitters) for n in MINE if len(R.lookup(n).python_emitters) != 2} == {
        "b80_union_measure_3": 3, "b80_union_measure_4": 3, "b80_union_measure_5": 3}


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
    for _ in range(20):
        c = R.case(op.parity(rng))
        for comp in OC.fill_variants(op_lane("x.1", "parity", f"op: {c.op_line}"), c.question):
            shapes.add(API.program_shape(comp.filled.body))
    assert len(shapes) >= len(op.python_emitters), shapes


KEPT = {"80.11": 382, "80.15": 393, "80.16": 278}  # the `degenerate:` lines drop the copies (family file §8 B-15)


@pytest.mark.parametrize("stage,lane", LANES)
def test_the_lane_block_admits_every_real_draw(ex, drawer, fam, stage, lane):
    block = fam.blocks[(stage, lane)]["python"]
    seeds = [s for s in range(1, 401) if A.predicate_hit(block, drawer.draw_lane(stage, lane, s)) is None]
    assert len(seeds) == KEPT.get(stage, 400), len(seeds)
    judged = judge_every_variant(drawer, ex, block, stage, lane, seeds)
    bad = [(j.seed, j.question, [v[1:] for v in j.variants if v[1] is not None]) for j in judged if not j.admitted]
    assert bad == [], bad[:3]


def _copy(stage: str, question: str) -> bool:
    """The instance prints its E[X]: one nonzero mass or one f value at every atom (80.11, 80.16; masses then f
    values, as `Fraction`s through the transcriber), or one conditional mean in every part (80.15)."""
    if stage == "80.15":
        means = {Fraction(e.replace("−", "-")) for _, e in re.findall(r"\(([^,()]+),([^()]+)\)", question)}
        return len(means) == 1
    prose = TR.transcribe(question).prose
    masses, fs = [p.value for p in prose[:len(prose) // 2]], [p.value for p in prose[len(prose) // 2:]]
    return sum(m != 0 for m in masses) == 1 or len(set(fs)) == 1


@pytest.mark.parametrize("stage", ("80.11", "80.15", "80.16"))
def test_the_degenerate_lines_drop_exactly_the_copies(drawer, fam, stage):
    """80.11, 80.16: with one nonzero mass or one f value at every atom, E[X] is a printed f value
    (`mu: a=0, b=2. f: a=3, b=5` → 5); 80.15: with one conditional mean in every part, E[X] is that mean. The
    `degenerate:` lines drop those draws and nothing else."""
    lane = f"verified_goal_sibling_{stage.replace('.', '_')}"
    block = fam.blocks[(stage, lane)]["python"]
    dropped = 0
    for seed in range(1, 401):
        d = drawer.draw_lane(stage, lane, seed)
        copy = _copy(stage, d.question)
        dropped += copy
        assert (A.predicate_hit(block, d) == "degenerate_instance") == copy, (seed, d.question)
    assert dropped == 400 - KEPT[stage], dropped


@pytest.mark.parametrize("op_name,question,op_line,want", [
    # a, b, c = 1, 6, 4; A ∪ B = {a, b, c}: 11
    ("b80_union_measure_3", "mu: a=1, b=6, c=4. Let A={a}, B={b,c}. Find μ(A∪B).",
     "b80_union_measure_3(e1, e2, e3, d1, d2)", "11"),
    # A ∪ B = {a, b, c} of four atoms, d = 5 left out: 1 + 3/2 + 2 = 9/2
    ("b80_union_measure_4", "mu: a=1, b=3/2, c=2, d=5. Let A={a,b}, B={b,c}. Find μ(A∪B).",
     "b80_union_measure_4(e1, e2, e3, e4, d1, d2)", "9/2"),
    # (1·2 + 6·3)/7 = 20/7
    ("b80_expectation_2", "mu: a=1, b=6. f: a=2, b=3. Treating μ/μ(Ω) as a probability, find E[X]=∫X dμ/μ(Ω).",
     "b80_expectation_2(e1, e2, e3, e4)", "20/7"),
    # (2·(−1/2) + 6·0)/8 = −1/8
    ("b80_expectation_2", "mu: a=2, b=6. f: a=−1/2, b=0. Treating μ/μ(Ω) as a probability, find E[X]=∫X dμ/μ(Ω).",
     "b80_expectation_2(e1, e2, e3, e4)", "-1/8"),
    # 5/6·4 + 1/6·11 = 31/6
    ("b80_total_expectation", "A random variable X is split into parts with (P(B_i),E[X|B_i])=[(5/6,4), (1/6,11)]. "
     "Find E[X]=Σp_i·e_i.", "b80_total_expectation(d1)", "31/6"),
    # μ(a) = 0: E = 5
    ("b80_partition_expectation", "mu: a=0, b=2. f: a=3, b=5. Let A={a}, B={b} partition the atoms. Treating "
     "μ/μ(A∪B) as a probability, find E[X].", "b80_partition_expectation(e1, e2, e3, e4, d1, d2)", "5"),
    # g∘f = {0↦z1, 1↦z1} ≠ c
    ("b82_composite", "f={0↦m0,1↦n0}; g={m0↦z1,n0↦z1}; declared c={0↦z1,1↦z0}. Decide whether c=g∘f. Answer composed "
     "or composite_neq.", "b82_composite(d1, d2, d3)", "composite_neq"),
    # q(0) = q(2) = b but k(0) = z1 ≠ k(2) = z0
    ("b82_factor_through", "q={0↦b,1↦a,2↦b}; k={0↦z1,1↦z0,2↦z0}. Decide whether k factors through q (∃k̄ with k=k̄∘q). "
     "Answer factors or no_factor.", "b82_factor_through(d1, d2)", "no_factor"),
    # ρ∘τ(1) = p1, β∘λ(1) = p0
    ("b82_square", "top={0↦a0,1↦a1}; right={a0↦p0,a1↦p1}; left={0↦b0,1↦b1}; bottom={b0↦p0,b1↦p0}. Decide whether the "
     "square commutes (ρ∘τ=β∘λ). Answer commutes or broken.", "b82_square(d1, d2, d3, d4)", "broken"),
    # t = 0..3, y = −2, 5, 8, 8: b1 = (4·45 − 6·19)/(4·14 − 36) = 66/20 = 33/10, b0 = (19 − 6·33/10)/4 = −1/5
    ("b83_least_squares_grid", "Grid t=0,1,2,3 with y=[−2, 5, 8, 8], T=Σy=19. Find (b0,b1), the least-squares line "
     "y=b0+b1·t.", "b83_least_squares_grid(n1, n2, n3, n4, d1, n9)", "(-1/5, 33/10)"),
    # layers {0}, {1, 3}, {2, 4}: 3
    ("b84_bfs_layers_4", "Graph 0..4, edges=0-1;1-2;0-3;3-4. Find the number of BFS layers from root 0.",
     "b84_bfs_layers_4(" + ", ".join(f"n{k}" for k in range(1, 11)) + ")", "3"),
    # a path 0-1-2-3-4: 5
    ("b84_bfs_layers_4", "Graph 0..4, edges=3-4;2-3;1-2;0-1. Find the number of BFS layers from root 0.",
     "b84_bfs_layers_4(" + ", ".join(f"n{k}" for k in range(1, 11)) + ")", "5"),
])
def test_references_agree_with_hand_values(ex, op_name, question, op_line, want):
    assert reference(op_name, question, op_line) == want
    bodies = [c.filled.body for c in OC.fill_variants(op_lane("x.1", "t", f"op: {op_line}"), question)]
    assert [r.out for r in ex.run_many(bodies)] == [want + "\n"] * len(bodies)


@pytest.mark.parametrize("question,op_line", [
    # a negative mass is no measure, though the total 3 is positive
    ("mu: a=1, b=−2, c=4. Let A={a}, B={b,c}. Find μ(A∪B).", "b80_union_measure_3(e1, e2, e3, d1, d2)"),
    # B names an atom with no mass
    ("mu: a=1, b=6, c=4. Let A={a}, B={b,e}. Find μ(A∪B).", "b80_union_measure_3(e1, e2, e3, d1, d2)"),
    # f's atoms are not the masses' atoms
    ("mu: a=1, b=6. f: a=2, c=3. Treating μ/μ(Ω) as a probability, find E[X]=∫X dμ/μ(Ω).",
     "b80_expectation_2(e1, e2, e3, e4)"),
    # a total mass 0
    ("mu: a=0, b=0. f: a=2, b=3. Treating μ/μ(Ω) as a probability, find E[X]=∫X dμ/μ(Ω).",
     "b80_expectation_2(e1, e2, e3, e4)"),
    # the probabilities sum to 5/6
    ("A random variable X is split into parts with (P(B_i),E[X|B_i])=[(1/2,4), (1/3,11)]. Find E[X]=Σp_i·e_i.",
     "b80_total_expectation(d1)"),
    # A and B overlap: no partition
    ("mu: a=1, b=2. f: a=3, b=5. Let A={a,b}, B={b} partition the atoms. Treating μ/μ(A∪B) as a probability, find "
     "E[X].", "b80_partition_expectation(e1, e2, e3, e4, d1, d2)"),
    # f's value m2 is not in g's domain
    ("f={0↦m0,1↦m2}; g={m0↦z1,n0↦z1}; declared c={0↦z1,1↦z0}. Decide whether c=g∘f.", "b82_composite(d1, d2, d3)"),
    # c's domain is not f's
    ("f={0↦y1,1↦y0}; g=id; declared c={0↦y1,2↦y0}. Decide whether c=id∘f.", "b82_identity_law(d1, d2)"),
    # T is not Σy
    ("Grid t=0,1,2,3 with y=[−2, 5, 8, 8], T=Σy=20. Find (b0,b1), the least-squares line y=b0+b1·t.",
     "b83_least_squares_grid(n1, n2, n3, n4, d1, n9)"),
    # the root is on no edge
    ("Graph 0..3, edges=0-1;1-2. Find the number of BFS layers from root 3.",
     "b84_bfs_layers_2(" + ", ".join(f"n{k}" for k in range(1, 7)) + ")"),
    # a loop 1-1
    ("Graph 0..3, edges=0-1;1-1. Find the number of BFS layers from root 0.",
     "b84_bfs_layers_2(" + ", ".join(f"n{k}" for k in range(1, 7)) + ")"),
])
def test_refusals_are_named(question, op_line):
    with pytest.raises((OC.CompileError, R.OpError)) as exc:
        OC.fill_variants(op_lane("x.1", "t", f"op: {op_line}"), question)
    assert getattr(exc.value, "code", "") in ("no_emitter", "op_arg_type"), exc.value


def _variant(base: str, name: str, emitters: tuple, ref=None) -> R.Op:
    good = R.lookup(base)

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, name + c.op_line[len(base):], c.declare, c.wording)
    return R.Op(name, good.params, good.result_type, emitters, good.comparator, good.why, good.words, parity,
                ref or good.reference, module="breadth_c_test", fresh=good.fresh)


def test_parity_catches_a_bfs_that_counts_the_empty_level(ex):
    """Falsification: `len(levels)` counts the final empty level as a layer, one too many on every graph."""
    def wrong(*args):
        prog = R.lookup("b84_bfs_layers_4").python_emitters[0].build(*args)
        return R.Prog(prog.lines, "len(levels)")
    try:
        R.register(lambda: _variant("b84_bfs_layers_4", "b84_bfs_layers_4_broken",
                                    R.lookup("b84_bfs_layers_4").python_emitters + (R.Emitter("len(levels)", wrong,
                                                                                               loop=True),)))
        failures, _, _ = parity_failures(R.lookup("b84_bfs_layers_4_broken"), ex, n=40)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("b84_bfs_layers_4_broken")


def test_parity_catches_a_composite_in_the_wrong_order(ex):
    """Falsification: f∘g in place of g∘f (`f[g[i]]` reads g's names as f's keys and fails, or compares wrongly)."""
    def wrong(f, g, c):
        fn = "f"
        return R.Prog((f"{fn} = {f.py}",), R.expr(f"'composed' if {c.py} == {{i: {fn}[i] for i in {fn}}} else 'composite_neq'"))
    try:
        R.register(lambda: _variant("b82_composite", "b82_composite_broken",
                                    R.lookup("b82_composite").python_emitters + (R.Emitter("c == f", wrong),)))
        failures, _, _ = parity_failures(R.lookup("b82_composite_broken"), ex, n=40)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("b82_composite_broken")


def test_parity_catches_a_wrong_reference(ex):
    """Falsification of the oracle: the union measure that counts an atom of A ∩ B twice."""
    def wrong(*args):
        *ms, a, b = args
        mass = {m.atom.name: m.atom.value for m in ms}
        names = [x[2] for x in a.atom.node[3]] + [x[2] for x in b.atom.node[3]]
        v = sum(mass[n] for n in names)
        return str(v)
    try:
        R.register(lambda: _variant("b80_union_measure_3", "b80_union_measure_3_wrong_ref",
                                    R.lookup("b80_union_measure_3").python_emitters, ref=wrong))
        failures, _, _ = parity_failures(R.lookup("b80_union_measure_3_wrong_ref"), ex, n=60)
        assert any("reference" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("b80_union_measure_3_wrong_ref")
