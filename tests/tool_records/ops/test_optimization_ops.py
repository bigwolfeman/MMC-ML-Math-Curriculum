"""W-API (maintainer ruling 2026-10-06): the band 65-66 Python ops of `ops/optimization.py`, which teach `sympy.Max`
and `sympy.Min` in the dual lanes of 65.5, 66.3 and 66.4.

- Parity: every emitter of every op prints the same text as the op's reference, on `OPS_PARITY_N` seeded questions
  (default 60; the gate runs 1,000); every emitter applies to some input; the generator varies its inputs.
- Shapes: each op writes three distinct program shapes (`api_surface.program_shape`), and the calls the ruling
  is about are in them: `sympy.Max` in every shape of `linear_max_icc`, `quadratic_min_icc` and
  `max_affine_min_range`, `sympy.Min` in every shape of `quadratic_min_icc`.
- Real draws: the Python block of each dual lane compiles the real draws its draw key sends to Python (seeds
  1-400, the first 30 its predicates keep) into programs that admission's own judge accepts, every variant.
- Each reference agrees with a value worked by hand (N-54).
- Each refusal is named: a non-linear or concave objective, an extremum of the other mode, lines of one slope,
  a negative absolute-value coefficient, an interval with a >= b.
- Falsification: an emitter with a real mistake (the clamp with its ends swapped, `Max(Min(s, a), b)`) and a
  wrong reference (the minimum where the maximum is asked) each fail parity.
"""
from __future__ import annotations

import os
import random
from pathlib import Path

import pytest
import sympy

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import api_surface as API
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import optimization  # noqa: F401  (the module under test)
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import judge_every_variant, op_lane
from test_parity import diversity_bar, parity_failures, parity_run

N_INPUTS = int(os.environ.get("OPS_PARITY_N", "60"))
TRACES = Path(__file__).resolve().parents[3] / "docs/specs/02-track-b-curriculum-and-rl/traces"
FILE = TRACES / "band-65-66-optimization/foundations-convex.md"
MINE = sorted(op.name for op in R.all_ops() if op.module == "optimization")
DUAL = [("65.5", "decreasing_endpoint_max"), ("65.5", "increasing_endpoint_max"),
        ("66.3", "boundary_no_stationary_min"), ("66.4", "absolute_shift_subgradient"),
        ("66.4", "max_affine_subgradient")]
TEACHES = {"linear_max_icc": {"sympy.Max"}, "quadratic_min_icc": {"sympy.Max", "sympy.Min"},
           "max_affine_min_range": {"sympy.Max"}, "abs_min_range": set()}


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


def reference(op_name: str, question: str, op_line: str, declare: str = "functions=f") -> str:
    """The op's reference oracle on a question, through the transcriber (the path parity takes)."""
    decl = op_lane("x.1", "t", f"declare: {declare}", f"op: {op_line}").declarations()
    atoms = TR.transcribe(question, **decl)
    args = [R.Arg(OC.atom_type(atoms.ref(r)), None, atoms.ref(r), None) for r in LS.parse_op_line(op_line).refs()]
    return R.lookup(op_name).reference(*args)


def test_the_module_registers_its_ops():
    assert MINE == ["abs_min_range", "linear_max_icc", "max_affine_min_range", "quadratic_min_icc"]
    for name in MINE:
        assert len(R.lookup(name).python_emitters) == 3


@pytest.mark.parametrize("name", MINE)
def test_every_emitter_prints_the_same_and_the_reference(ex, name):
    op = R.lookup(name)
    failures, seen, _, n_questions = parity_run(op, ex, N_INPUTS)
    assert failures == [], failures[:3]
    assert max(seen) == len(op.python_emitters), seen  # every emitter applied to some input
    assert n_questions >= diversity_bar(op, N_INPUTS), n_questions


@pytest.mark.parametrize("name", MINE)
def test_three_shapes_each_and_the_calls_the_ruling_names(name):
    op = R.lookup(name)
    rng = random.Random(f"{name}|shapes")
    shapes, uses = set(), []
    for _ in range(20):
        c = R.case(op.parity(rng))
        lane = op_lane("x.1", "parity", f"declare: {c.declare}", f"op: {c.op_line}")
        for comp in OC.fill_variants(lane, c.question):
            shapes.add(API.program_shape(comp.filled.body))
            uses.append({u.name for u in API.uses(comp.filled.body)})
    assert len(shapes) >= 3, shapes
    for names in uses:
        assert TEACHES[name] <= names, (name, names)


@pytest.mark.parametrize("stage,lane", DUAL)
def test_the_python_block_admits_its_real_draws(ex, drawer, fam, stage, lane):
    assert fam.is_dual(stage, lane)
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
    assert {len(j.variants) for j in judged} == {3}


@pytest.mark.parametrize("op_name,question,op_line,declare,want", [
    ("linear_max_icc", "Use monotonicity to find the maximum of $−5x−7$ on $[−2,0]$.", "linear_max_icc(m1, n3, n4)",
     "functions=f pairs=interval", "(3, {-2})"),  # -5(-2) - 7 = 3 > -7 = f(0)
    ("linear_max_icc", "For $[−1,2]$, compute $\\max(x−7)$.", "linear_max_icc(m2, n1, n2)",
     "functions=f pairs=interval", "(-5, {2})"),  # 2 - 7 = -5 > -8
    ("quadratic_min_icc", "Minimize $f(x)=(x−3)^2$ on $[−1,2]$ using first−order gates.", "quadratic_min_icc(m1, n3, n4)",
     "functions=f", "(1, {2})"),  # the stationary point 3 lies right of [-1, 2]: the end 2, (2 - 3)^2 = 1
    ("quadratic_min_icc", "For convex $(x+6)^2$ on $[−15,−10]$, find the global minimum.", "quadratic_min_icc(m1, n3, n4)",
     "functions=f", "(16, {-10})"),  # -6 lies right of [-15, -10]: the end -10, (-10 + 6)^2 = 16
    ("max_affine_min_range", "Use the max−affine subgradient gate for $\\max(x−5,−x−6)$.", "max_affine_min_range(m1)",
     "functions=f", "(-11/2, {-1/2})"),  # x - 5 = -x - 6 at x = -1/2, value -11/2
    ("abs_min_range", "Minimize $f(x)=5|x−6|+6$ using subgradients.", "abs_min_range(m1)",
     "functions=f", "(6, {6})"),  # the kink x = 6, value 6
    ("abs_min_range", "Minimize $f(x)=3|x|−4$ using subgradients.", "abs_min_range(m1)",
     "functions=f", "(-4, {0})"),
])
def test_references_agree_with_hand_values(ex, op_name, question, op_line, declare, want):
    assert reference(op_name, question, op_line, declare) == want
    lane = op_lane("x.1", "t", f"declare: {declare}", f"op: {op_line}")
    bodies = [c.filled.body for c in OC.fill_variants(lane, question)]
    assert [r.out for r in ex.run_many(bodies)] == [want + "\n"] * 3


@pytest.mark.parametrize("question,op_line,declare,code", [
    ("Maximize $f(x)=x^2+1$ on $[0,2]$.", "linear_max_icc(m1, n3, n4)", "functions=f pairs=interval", "no_emitter"),
    ("For $[0,2]$, compute $\\min(3x+1)$.", "linear_max_icc(m2, n1, n2)", "functions=f pairs=interval", "op_arg_type"),
    ("Maximize $f(x)=3x+1$ on $[4,2]$.", "linear_max_icc(m1, n3, n4)", "functions=f pairs=interval", "op_arg_type"),
    ("Minimize $f(x)=−(x−3)^2$ on $[4,6]$ using first−order gates.", "quadratic_min_icc(m1, n3, n4)", "functions=f",
     "no_emitter"),
    ("Find the global minimum of $\\max(x+3,2x−1)$ exactly.", "max_affine_min_range(m1)", "functions=f", "no_emitter"),
    ("Find the global minimum of $−3|x−1|+2$ exactly.", "abs_min_range(m1)", "functions=f", "no_emitter"),
])
def test_refusals_are_named(question, op_line, declare, code):
    lane = op_lane("x.1", "t", f"declare: {declare}", f"op: {op_line}")
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(lane, question)
    assert exc.value.code == code, exc.value


def _variant(base: str, name: str, emitters: tuple, reference=None) -> R.Op:
    good = R.lookup(base)

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, name + c.op_line[len(base):], c.declare, c.wording)
    return R.Op(name, good.params, good.result_type, emitters, good.comparator, good.why, good.words, parity,
                reference or good.reference, module="optimization_test")


def test_parity_catches_a_clamp_with_its_ends_swapped(ex):
    """Falsification: `Max(Min(s, a), b)` reads both ends and is wrong whenever s lies right of a."""
    def swapped(f, a, b):
        x, body, _ = optimization._convex_quadratic("quadratic_min_icc", f)
        return R.Prog((f"f = {body}", f"p = sympy.Max(sympy.Min(sympy.solve(sympy.diff(f, {x}), {x})[0], {a.py}), {b.py})"),
                      f"(f.subs({x}, p), sympy.FiniteSet(p))")
    try:
        R.register(lambda: _variant("quadratic_min_icc", "quadratic_min_icc_broken",
                                    R.lookup("quadratic_min_icc").python_emitters + (R.Emitter("ends swapped", swapped),)))
        failures, _, _ = parity_failures(R.lookup("quadratic_min_icc_broken"), ex, n=40)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
        assert not any("static check" in f[2] for f in failures), failures[:2]  # wrong by its value, not its text
    finally:
        R.unregister("quadratic_min_icc_broken")


def test_parity_catches_a_wrong_reference(ex):
    """Falsification of the oracle: the reference computes the minimum where the op asks the maximum."""
    def wrong(f, a, b):
        x, node = optimization._objective("linear_max_icc", f, "max")
        p = optimization._poly(node, x)
        ends = [a.atom.value, b.atom.value]
        vals = {e: p.as_expr().subs(sympy.Symbol(x), e) for e in ends}
        best = min(vals.values())
        return optimization._argset(best, [e for e in ends if vals[e] == best])
    try:
        R.register(lambda: _variant("linear_max_icc", "linear_max_icc_broken", R.lookup("linear_max_icc").python_emitters,
                                    wrong))
        failures, _, _ = parity_failures(R.lookup("linear_max_icc_broken"), ex, n=20)
        assert any("reference" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("linear_max_icc_broken")
