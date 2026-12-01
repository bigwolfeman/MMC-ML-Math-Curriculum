"""W-RC53: the Python ops of `ops/closure_d.py` and the Python lanes of bands 53-56 (53.1, 53.6, 54.2.2, 54.2.4, 55.4,
55.5).

- Parity: every emitter of every op prints the same text as the op's reference, on `OPS_PARITY_N` seeded questions
  (default 60; the gate runs 1,000); every emitter applies to some input; the generator varies its inputs.
- Shapes: each op writes at least one program shape per emitter (`api_surface.program_shape`).
- Real draws: the lane block of each Python lane compiles its real draws (seeds 1-400, the first 40) into programs
  that admission's own judge accepts, every variant.
- Each reference agrees with a value worked by hand (N-54), and each refusal is named.
- Falsification: an emitter with a real mistake and a wrong reference each fail parity.
- The print is the answer target (R-7): each lane prints the DSL answer's value in one canonical form.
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
from olympiad_data.tool_records.ops import closure_d  # noqa: F401  (the module under test)
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import judge_every_variant, op_lane
from test_parity import diversity_bar, parity_failures, parity_run

N_INPUTS = int(os.environ.get("OPS_PARITY_N", "60"))
TRACES = Path(__file__).resolve().parents[3] / "docs/specs/02-track-b-curriculum-and-rl/traces"
FILE = TRACES / "band-53-56-rounded-closure/rounded-closure-d.md"
MINE = sorted(op.name for op in R.all_ops() if op.module == "closure_d")
LANES = [("53.1", "rounded_closure_53_1"), ("53.6", "rounded_closure_53_6"), ("54.2.2", "rounded_closure_54_2_2"),
         ("54.2.4", "rounded_closure_54_2_4"), ("55.4", "rounded_closure_55_4"), ("55.5", "rounded_closure_55_5")]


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


def reference(op_name: str, question: str, op_line: str, declare: str = "") -> str:
    """The op's reference oracle on a question, through the transcriber (the path parity takes)."""
    lane = op_lane("x.1", "t", *([f"declare: {declare}"] if declare else []), f"op: {op_line}")
    atoms = TR.transcribe(question, **lane.declarations())
    args = [R.Arg(OC.atom_type(atoms.ref(r)), None, atoms.ref(r), None) for r in LS.parse_op_line(op_line).refs()]
    return R.lookup(op_name).reference(*args)


def test_the_module_registers_its_ops():
    assert MINE == ["clt_standardize", "diagonalizable_or_defective", "eigenbasis_size", "posterior_odds",
                    "shortest_path_5", "step_compositions"]
    assert [len(R.lookup(n).python_emitters) for n in MINE] == [3, 2, 2, 3, 2, 3]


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
        lines = ([f"declare: {c.declare}"] if c.declare else []) + [f"op: {c.op_line}"]
        for comp in OC.fill_variants(op_lane("x.1", "parity", *lines), c.question):
            shapes.add(API.program_shape(comp.filled.body))
    assert len(shapes) >= len(op.python_emitters), shapes


def _repeated_numeral_expressions(body: str) -> list:
    """The arithmetic expressions over numerals only (`5 * 6`, `2 * 2`) that a program writes more than once."""
    import ast

    numeral = (ast.Constant, ast.BinOp, ast.UnaryOp, ast.operator, ast.unaryop)
    seen: dict = {}
    for node in ast.walk(ast.parse(body)):
        if isinstance(node, ast.BinOp) and all(isinstance(x, numeral) for x in ast.walk(node)):
            text = ast.unparse(node)
            seen[text] = seen.get(text, 0) + 1
    return sorted(t for t, k in seen.items() if k > 1)


@pytest.mark.parametrize("name", MINE)
def test_a_numeral_expression_read_twice_is_bound(name):
    """STYLE §4.3: a product or a fraction of numerals is an expression, bound when it is used twice (53.1's gcd
    program first wrote `5 * 6` and `2 * 2` twice each). `compile.statement_problems` checks names only. Equal text
    is one object only when the question's numbers are pairwise distinct (53.6 with μ = σ² writes `18 * 2` for nμ
    and for nσ², two objects), so a repeat in a question with equal numbers decides nothing and is not read."""
    op = R.lookup(name)
    rng = random.Random(f"{name}|bound")
    read = 0
    for _ in range(200):
        c = R.case(op.parity(rng))
        values = [x.value for x in TR.transcribe(c.question).numbers]
        lines = ([f"declare: {c.declare}"] if c.declare else []) + [f"op: {c.op_line}"]
        for comp in OC.fill_variants(op_lane("x.1", "parity", *lines), c.question):
            repeats = _repeated_numeral_expressions(comp.filled.body)
            if repeats and len(set(values)) != len(values):
                continue
            read += 1
            assert repeats == [], comp.filled.body
    assert read >= 100, read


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


def test_the_odds_lane_drops_exactly_the_draws_with_a_one_to_one_factor(drawer, fam):
    """53.1: a prior a:a or a likelihood ratio c:c multiplies by 1, so the answer is the other factor, a copy of the
    question (`prior=1:1, LR=1:3` → `1:3`); the `degenerate:` line drops those draws and nothing else."""
    block = fam.blocks[("53.1", "rounded_closure_53_1")]["python"]
    dropped = 0
    for seed in range(1, 401):
        d = drawer.draw_lane("53.1", "rounded_closure_53_1", seed)
        a, b, c, e = (int(x.value) for x in TR.transcribe(d.question).numbers)
        one = a == b or c == e
        dropped += one
        assert (A.predicate_hit(block, d) is not None) == one, (seed, d.question)
    assert dropped == 123, dropped


@pytest.mark.parametrize("op_name,question,op_line,declare,want", [
    # prior 2:3 × LR 9:4 = 18:12 = 3:2
    ("posterior_odds", "Give the posterior odds in lowest terms. Data: prior=2:3, LR=9:4.",
     "posterior_odds(n1, n2, n3, n4)", "", "(3, 2)"),
    # n=9, μ=2, σ²=4: nσ² = 36, S − nμ = 12 − 18 = −6, z = −6/6 = −1
    ("clt_standardize", "Standardize the observation S via the CLT. Data: n=9, μ=2, σ²=4, S=12.",
     "clt_standardize(n1, n2, n3, n4)", "", "-1"),
    # n=16, μ=1, σ²=1: z = (19 − 16)/4 = 3/4
    ("clt_standardize", "Standardize the observation S via the CLT. Data: n=16, μ=1, σ²=1, S=19.",
     "clt_standardize(n1, n2, n3, n4)", "", "3/4"),
    # [[2,1,0],[0,2,0],[0,0,3]]: λ=2 has one eigenvector, λ=3 one: 2
    ("eigenbasis_size", "Give the total number of independent eigenvectors. Data: A=[[2,1,0],[0,2,0],[0,0,3]].",
     "eigenbasis_size(d1)", "", "2"),
    # [[1,0,0],[0,1,0],[0,0,1]]: 3
    ("eigenbasis_size", "Give the total number of independent eigenvectors. Data: A=[[1,0,0],[0,1,0],[0,0,1]].",
     "eigenbasis_size(d1)", "", "3"),
    # [[2,1,1],[0,3,1],[0,0,2]]: c12 c23 = 1 = c13 (μ − λ) = 1, so λ=2 has two eigenvectors: diagonalizable
    ("diagonalizable_or_defective", "Decide whether the repeated-eigenvalue matrix is diagonalizable. Data: "
     "A=[[2,1,1],[0,3,1],[0,0,2]].", "diagonalizable_or_defective(d1)", "", "diagonalizable"),
    # [[2,1,0],[0,3,1],[0,0,2]]: 1·1 ≠ 0·1: defective
    ("diagonalizable_or_defective", "Decide whether the repeated-eigenvalue matrix is diagonalizable. Data: "
     "A=[[2,1,0],[0,3,1],[0,0,2]].", "diagonalizable_or_defective(d1)", "", "defective"),
    # paths 0-1-3 = 5, 0-2-1-3 = 9, 0-2-3 = 10: 5
    ("shortest_path_5", "Compute the shortest distance from source to target. Data: 0→1 w=3, 0→2 w=2, 2→1 w=5, "
     "1→3 w=2, 2→3 w=8, src=0, tgt=3.", "shortest_path_5(" + ", ".join(f"n{k}" for k in range(1, 18)) + ")", "",
     "5"),
    # steps {1, 2} to 5: F_6 = 8 (11111, 2111 ×4, 221 ×3)
    ("step_compositions", "Count ordered step compositions reaching n. Data: steps∈\\{1,2\\}, n=5, ordered.",
     "step_compositions(d1, n3)", "letters=t", "8"),
])
def test_references_agree_with_hand_values(ex, op_name, question, op_line, declare, want):
    assert reference(op_name, question, op_line, declare) == want
    lines = ([f"declare: {declare}"] if declare else []) + [f"op: {op_line}"]
    bodies = [c.filled.body for c in OC.fill_variants(op_lane("x.1", "t", *lines), question)]
    assert [r.out for r in ex.run_many(bodies)] == [want + "\n"] * len(bodies)


@pytest.mark.parametrize("question,op_line,declare", [
    # a prior weight 0
    ("Give the posterior odds in lowest terms. Data: prior=0:3, LR=9:4.", "posterior_odds(n1, n2, n3, n4)", ""),
    # nσ² = 8 is not a perfect square: z is irrational
    ("Standardize the observation S via the CLT. Data: n=8, μ=2, σ²=1, S=12.", "clt_standardize(n1, n2, n3, n4)", ""),
    # an eigenvalue that is not rational
    ("Give the total number of independent eigenvectors. Data: A=[[0,2],[1,0]].", "eigenbasis_size(d1)", ""),
    # a cycle 1→2→1
    ("Compute the shortest distance from source to target. Data: 0→1 w=3, 1→2 w=2, 2→1 w=5, 1→3 w=2, 2→3 w=8, "
     "src=0, tgt=3.", "shortest_path_5(" + ", ".join(f"n{k}" for k in range(1, 18)) + ")", ""),
    # a step 0
    ("Count ordered step compositions reaching n. Data: steps∈\\{0,2\\}, n=5, ordered.", "step_compositions(d1, n3)",
     "letters=t"),
])
def test_refusals_are_named(question, op_line, declare):
    lines = ([f"declare: {declare}"] if declare else []) + [f"op: {op_line}"]
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(op_lane("x.1", "t", *lines), question)
    assert exc.value.code == "no_emitter", exc.value


def _variant(base: str, name: str, emitters: tuple, ref=None) -> R.Op:
    good = R.lookup(base)

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, name + c.op_line[len(base):], c.declare, c.wording)
    return R.Op(name, good.params, good.result_type, emitters, good.comparator, good.why, good.words, parity,
                ref or good.reference, module="closure_d_test", fresh=good.fresh)


def test_parity_catches_odds_that_flip_the_likelihood_ratio(ex):
    """Falsification: prior × d/c in place of prior × c/d reads every number and is wrong whenever c ≠ d."""
    def wrong(a, b, c, d):
        return R.Prog((), f"(Fraction({a.py}, {b.py}) * Fraction({d.py}, {c.py})).as_integer_ratio()")
    try:
        R.register(lambda: _variant("posterior_odds", "posterior_odds_broken",
                                    R.lookup("posterior_odds").python_emitters + (R.Emitter("d/c", wrong),)))
        failures, _, _ = parity_failures(R.lookup("posterior_odds_broken"), ex, n=40)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("posterior_odds_broken")


def test_parity_catches_a_wrong_reference(ex):
    """Falsification of the oracle: Dijkstra that stops at the first edge into the target."""
    def wrong(*args):
        vals = [int(t.atom.value) for t in args]
        edges = [tuple(vals[i:i + 3]) for i in range(0, 15, 3)]
        return str(min(w for u, v, w in edges if v == vals[16]))
    try:
        R.register(lambda: _variant("shortest_path_5", "shortest_path_5_wrong_ref",
                                    R.lookup("shortest_path_5").python_emitters, ref=wrong))
        failures, _, _ = parity_failures(R.lookup("shortest_path_5_wrong_ref"), ex, n=40)
        assert any("reference" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("shortest_path_5_wrong_ref")


def _prints(ex, block, question, answer) -> list:
    bodies = [c.filled.body for c in OC.fill_variants(block, question, answer)]
    return [r.out for r in ex.run_many(bodies)]


# the canonical print of each lane's answer form (R-7): the DSL answer is read by `fn`, the print must be `want`
_PRINT = {
    "53.1": (r"(\d+):(\d+)", lambda m: f"({m[1]}, {m[2]})"),
    "53.6": (r"(−?)(\d+(?:/\d+)?)", lambda m: ("-" if m[1] else "") + m[2]),
    "54.2.2": (r"(\d+)", lambda m: m[1]),
    "54.2.4": (r"(diagonalizable|defective)", lambda m: m[1]),
    "55.4": (r"(\d+)", lambda m: m[1]),
    "55.5": (r"(\d+)", lambda m: m[1]),
}


@pytest.mark.parametrize("stage,lane", LANES)
def test_every_python_lane_prints_the_answer_in_one_canonical_form(ex, drawer, fam, stage, lane):
    """On its first 10 kept draws, every variant of the lane prints the DSL answer's value in the one form `_PRINT`
    names (a tuple for a pair, the label, a lowest-terms rational with an ASCII minus), and the form does not
    depend on the variant."""
    block = fam.blocks[(stage, lane)]["python"]
    pattern, form = _PRINT[stage]
    for seed in _kept_seeds(drawer, block, stage, lane, 10):
        d = drawer.draw_lane(stage, lane, seed)
        m = re.fullmatch(pattern, d.answer)
        assert m, (stage, d.answer)
        outs = _prints(ex, block, d.question, d.answer)
        assert outs and outs == [form(m) + "\n"] * len(outs), (stage, seed, d.answer, outs)
