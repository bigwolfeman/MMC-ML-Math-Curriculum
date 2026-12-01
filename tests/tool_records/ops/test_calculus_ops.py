"""W-READ: the band-36 Python ops of `ops/calculus.py`, which read the prose reference `eN`.

- Parity: every emitter of every op prints the same text as the op's reference, on `OPS_PARITY_N` seeded questions
  (default 60; the gate runs 1,000); every emitter applies to some input; the generator varies its inputs.
- Shapes: each op writes at least as many distinct program shapes (`api_surface.program_shape`) as it has emitters, and the
  calls it teaches are in them.
- Real draws: each lane block of the family file compiles every admitted real draw (seeds 1-400) into programs that
  admission's own judge accepts, every variant.
- Each reference agrees with a value worked by hand (N-54).
- The compiler declares the prose letter (`x = sympy.symbols('x')`) as a lane-fixed template line, so L93 reads it.
- Each refusal is named: a `$...$` span, a prose value, two heads of one name, two variables, a list with a name.
- Falsification: an emitter with a real mistake (f′g′ for the product rule) and a wrong reference (the derivative
  where the antiderivative is asked) each fail parity.
"""
from __future__ import annotations

import os
import random
import re
from pathlib import Path

import pytest
import sympy

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import api_surface as API
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import calculus  # noqa: F401  (the module under test)
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import judge_every_variant, op_lane
from test_parity import diversity_bar, parity_failures, parity_run

N_INPUTS = int(os.environ.get("OPS_PARITY_N", "60"))
TRACES = Path(__file__).resolve().parents[3] / "docs/specs/02-track-b-curriculum-and-rl/traces"
FILE = TRACES / "band-36-calculus/calculus-foundations.md"
MINE = sorted(op.name for op in R.all_ops() if op.module == "calculus")
TEACHES = {"derivative": {"sympy.diff", "sympy.Derivative"}, "product_derivative": {"sympy.diff", "sympy.Derivative"},
           "antiderivative": {"sympy.integrate", "sympy.Integral"},
           "derivative_and_max": {"sympy.diff", "sympy.Derivative", "sympy.Max", "builtins.max"}}
OP_OF = {"36.3": "derivative", "36.4": "product_derivative", "36.8": "antiderivative", "36.13": "derivative_and_max"}
PYTHON_LANES = [("36.3", "stage36_derivative_power"), ("36.3", "stage36_derivative_power_edge"),
                ("36.4", "stage36_product_chain"), ("36.4", "stage36_product_chain_edge"),
                ("36.8", "stage36_antiderivative"), ("36.8", "stage36_antiderivative_edge"),
                ("36.13", "stage36_calculus_assembly"), ("36.13", "stage36_calculus_assembly_edge")]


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
    assert MINE == ["antiderivative", "derivative", "derivative_and_max", "product_derivative"]
    assert [len(R.lookup(n).python_emitters) for n in MINE] == [2, 2, 3, 3]


@pytest.mark.parametrize("name", MINE)
def test_every_emitter_prints_the_same_and_the_reference(ex, name):
    op = R.lookup(name)
    failures, seen, _, n_questions = parity_run(op, ex, N_INPUTS)
    assert failures == [], failures[:3]
    assert max(seen) == len(op.python_emitters), seen  # every emitter applied to some input
    assert n_questions >= diversity_bar(op, N_INPUTS), n_questions


@pytest.mark.parametrize("name", MINE)
def test_the_parity_inputs_vary_the_expression_not_only_the_frame(name):
    """`diversity_bar` counts distinct questions against the generator's own distribution, so a generator that
    varies only the frame around one expression passes it. Here the prose expressions themselves must vary: at
    least half of 60 seeded inputs write an expression set no earlier input wrote."""
    op, rng = R.lookup(name), random.Random(f"vary {name}")
    exprs = {tuple(a.text for a in TR.transcribe(R.case(op.parity(rng)).question).prose) for _ in range(60)}
    assert len(exprs) >= 30, len(exprs)


@pytest.mark.parametrize("name", MINE)
def test_one_shape_per_emitter_and_the_calls_it_teaches(name):
    op = R.lookup(name)
    rng = random.Random(f"{name}|shapes")
    shapes, used = set(), set()
    for _ in range(20):
        c = R.case(op.parity(rng))
        lane = op_lane("x.1", "parity", f"op: {c.op_line}")
        for comp in OC.fill_variants(lane, c.question):
            shapes.add(API.program_shape(comp.filled.body))
            used |= {u.name for u in API.uses(comp.filled.body)}
            assert comp.filled.template == "x = sympy.symbols('x')", comp.filled.template
            assert LS.symbol_name_problems(comp.filled.body, c.question, comp.filled.template) == []
    assert len(shapes) >= len(op.python_emitters), shapes  # program_shape keeps the polynomial skeleton too
    assert TEACHES[name] <= used, used


@pytest.mark.parametrize("stage,lane", PYTHON_LANES)
def test_the_lane_block_admits_every_real_draw(ex, drawer, fam, stage, lane):
    block = fam.lanes[(stage, lane)]
    seeds = [s for s in range(1, 401)
             if (d := drawer.draw_lane(stage, lane, s)) is not None and A.predicate_hit(block, d) is None]
    assert len(seeds) >= 60, len(seeds)
    judged = judge_every_variant(drawer, ex, block, stage, lane, seeds)
    bad = [(j.seed, j.question, [v[1:] for v in j.variants if v[1] is not None]) for j in judged if not j.admitted]
    assert bad == [], bad[:3]
    assert {len(j.variants) for j in judged} == {len(R.lookup(OP_OF[stage]).python_emitters)}  # every emitter, every draw


@pytest.mark.parametrize("op_name,question,op_line,want", [
    ("derivative", "Compute p′(x) by the power rule. Data: p(x)=-8x^2 - 6x - 1.", "derivative(e1)", "-16*x - 6"),
    ("derivative", "Compute p′(x) by the power rule. Data: p(x)=x^3 - x.", "derivative(e1)", "3*x**2 - 1"),
    ("product_derivative", "Compute (f·g)′ by the product rule. Data: f(x)=5x - 7, g(x)=4x^2 + 3x + 6.",
     "product_derivative(e1, e2)", "60*x**2 - 26*x + 9"),  # 5(4x²+3x+6) + (5x−7)(8x+3) = 60x² − 26x + 9
    ("antiderivative", "Find the antiderivative ∫p dx (+C). Data: p(x)=2x - 1.", "antiderivative(e1)", "x**2 - x"),
    ("antiderivative", "Find the antiderivative ∫p dx (+C). Data: p(x)=x + 3.", "antiderivative(e1)", "x**2/2 + 3*x"),
    ("derivative_and_max", "Assemble p′ and the max of p over the candidates. Data: p(x)=2x^2 - x - 7, "
     "candidates=[-3,-2,0,3].", "derivative_and_max(e1, d1)", "(4*x - 1, 14)"),  # p(-3) = 18 + 3 - 7 = 14
])
def test_references_agree_with_hand_values(ex, op_name, question, op_line, want):
    assert reference(op_name, question, op_line) == want
    lane = op_lane("x.1", "t", f"op: {op_line}")
    bodies = [c.filled.body for c in OC.fill_variants(lane, question)]
    assert [r.out for r in ex.run_many(bodies)] == [want + "\n"] * len(R.lookup(op_name).python_emitters)


@pytest.mark.parametrize("question,op_line,code", [
    ("Compute the derivative of $x^2 + 1$.", "derivative(m1)", "op_arg_type"),           # a math span
    ("Compute p′(x). Data: p(x)=x^2, x0=3.", "derivative(e2)", "op_arg_type"),          # a prose value
    ("Compute (f·g)′. Data: f(x)=x + 1, f(x)=x - 1.", "product_derivative(e1, e2)", "op_arg_type"),  # one name twice
    ("Compute (f·g)′. Data: f(x)=x + 1, g(t)=t - 1.", "product_derivative(e1, e2)", "op_arg_type"),  # two variables
    ("Assemble p′ and the max. Data: p(x)=x^2, candidates=[a,b].", "derivative_and_max(e1, d1)", "op_arg_type"),
    ("Compute p′(x). Data: p(x)=2x - 7 dollars.", "derivative(e1)", "unreadable_span"),  # residue prose-word
])
def test_refusals_are_named(question, op_line, code):
    lane = op_lane("x.1", "t", f"op: {op_line}")
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(lane, question)
    assert exc.value.code == code, exc.value


def test_a_prose_letter_is_declared_only_when_the_op_references_it():
    """`prose_letters` reads the referenced eN atoms only: `x` of an unreferenced prose head is no program name."""
    atoms = TR.transcribe("Data: p(x)=2x - 1, h=2.")
    assert OC.prose_letters(atoms, {"e1"}) == ["x"] and OC.prose_letters(atoms, {"e2"}) == []
    body = "import sympy\nx = sympy.symbols('x')\nprint(sympy.diff(2 * x - 1, x))"
    assert OC.prose_template(atoms, {"e1"}, body) == "x = sympy.symbols('x')"
    assert OC.prose_template(atoms, {"e2"}, body) == ""  # x is no letter of e2: L93 still refuses it
    assert OC.prose_template(TR.transcribe("Data: $x$ and p(x)=2x - 1."), {"e1"}, body) == ""  # a $x$ letter needs none


def test_a_record_gets_the_template_its_compiled_program_gets(drawer, fam):
    """The linter's record check (L93) reads `record_fixed_template`; on real draws of the eight lanes it is the
    template of the program the compiler writes, and a letter the prose does not write still fails L93."""
    n = 0
    for stage, lane_name in PYTHON_LANES:
        lane = fam.lanes[(stage, lane_name)]
        for seed in range(1, 41):
            d = drawer.draw_lane(stage, lane_name, seed)
            if d is None or A.predicate_hit(lane, d) is not None:
                continue
            for comp in OC.fill_variants(lane, d.question):
                f = comp.filled
                assert OC.record_fixed_template(lane, d.question, f.body) == f.template, (stage, d.question)
                assert LS.symbol_name_problems(f.body, d.question, f.template) == []
                wrong = re.sub(r"\bx\b", "t", f.body)  # the same program over a letter the question does not write
                assert LS.symbol_name_problems(wrong, d.question, OC.record_fixed_template(lane, d.question, wrong))
                n += 1
    assert n >= 8 * 20, n


def _variant(base: str, name: str, emitters: tuple, reference=None) -> R.Op:
    good = R.lookup(base)

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, name + c.op_line[len(base):], c.declare, c.wording)
    return R.Op(name, good.params, good.result_type, emitters, good.comparator, good.why, good.words, parity,
                reference or good.reference, module="calculus_test")


def test_parity_catches_a_product_rule_that_multiplies_the_derivatives(ex):
    """Falsification: (f g)′ = f′ g′ reads both functions and is wrong on almost every input."""
    def wrong(f, g):
        (_, fs), (_, gs), x = calculus._two_functions("product_derivative", f, g)
        return R.Prog((), f"sympy.expand(sympy.diff({fs}, {x}) * sympy.diff({gs}, {x}))")
    try:
        R.register(lambda: _variant("product_derivative", "product_derivative_broken",
                                    R.lookup("product_derivative").python_emitters + (R.Emitter("f′g′", wrong),)))
        failures, _, _ = parity_failures(R.lookup("product_derivative_broken"), ex, n=20)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("product_derivative_broken")


def test_parity_catches_a_wrong_reference(ex):
    """Falsification of the oracle: the reference differentiates where the op integrates."""
    def wrong(p):
        _, x, body = calculus._function("antiderivative", p)
        return str(sympy.diff(R.value(body), sympy.Symbol(x)))
    try:
        R.register(lambda: _variant("antiderivative", "antiderivative_broken", R.lookup("antiderivative").python_emitters,
                                    wrong))
        failures, _, _ = parity_failures(R.lookup("antiderivative_broken"), ex, n=20)
        assert any("reference" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("antiderivative_broken")
