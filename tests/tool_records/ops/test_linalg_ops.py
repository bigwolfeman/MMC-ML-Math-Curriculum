"""W-LA33: the band-37 Python ops of `ops/linalg.py` (37.1, 37.6, 37.10, 37.11, 37.12).

- Parity: every emitter of every op prints the same text as the op's reference, on `OPS_PARITY_N` seeded questions
  (default 60; the gate runs 1,000); every emitter applies to some input; the generator varies its inputs.
- Shapes: each op writes at least one program shape per emitter (`api_surface.program_shape`; a count of 0 folds
  out of a 37.11 sum, N-45, which adds shapes).
- Real draws: the lane block of each Python lane compiles the real draws (seeds 1-400, the first 30 its predicates
  keep) into programs that admission's own judge accepts, every variant.
- Each reference agrees with a value worked by hand (N-54).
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
from olympiad_data.tool_records.ops import linalg  # noqa: F401  (the module under test)
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import judge_every_variant, op_lane
from test_parity import diversity_bar, parity_failures, parity_run

N_INPUTS = int(os.environ.get("OPS_PARITY_N", "60"))
TRACES = Path(__file__).resolve().parents[3] / "docs/specs/02-track-b-curriculum-and-rl/traces"
FILE = TRACES / "band-37-ml-math/ml-math.md"
MINE = sorted(op.name for op in R.all_ops() if op.module == "linalg")
LANES = [("37.1", "stage37_softmax"), ("37.1", "stage37_softmax_edge"), ("37.6", "stage37_standardization"),
         ("37.10", "stage37_regularization"), ("37.10", "stage37_regularization_edge"),
         ("37.11", "stage37_confusion_metrics"), ("37.12", "stage37_ml_assembly"),
         ("37.12", "stage37_ml_assembly_edge")]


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
    assert MINE == ["center_values", "confusion_metrics", "l2_penalty_gradient", "normalize_cross_entropy",
                    "normalize_weights"]
    assert [len(R.lookup(n).python_emitters) for n in MINE] == [2, 2, 2, 2, 3]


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


@pytest.mark.parametrize("stage,lane", LANES)
def test_the_lane_block_admits_its_real_draws(ex, drawer, fam, stage, lane):
    block = fam.blocks[(stage, lane)]["python"]
    seeds = []
    for seed in range(1, 401):
        d = drawer.draw_lane(stage, lane, seed)
        if d is None or A.predicate_hit(block, d) is not None:
            continue
        seeds.append(seed)
        if len(seeds) == 30:
            break
    assert len(seeds) == 30, seeds
    judged = judge_every_variant(drawer, ex, block, stage, lane, seeds)
    bad = [(j.seed, j.question, [v[1:] for v in j.variants if v[1] is not None]) for j in judged if not j.admitted]
    assert bad == [], bad[:3]


@pytest.mark.parametrize("op_name,question,op_line,want", [
    # 3+6+8+2 = 19
    ("normalize_weights", "Normalize the weights to a probability vector p. Data: w=(3,6,8,2).", "normalize_weights(d1)",
     "[3/19, 6/19, 8/19, 2/19]"),
    # mean (−4 − 4 + 5) / 3 = −1
    ("center_values", "Center the values (subtract the mean). Data: values=[−4,−4,5].", "center_values(d1)",
     "[-3, -3, 6]"),
    # mean 7/4: 1 − 7/4 = −3/4, ...
    ("center_values", "Center the values (subtract the mean). Here values=[1,2,0,4].", "center_values(d1)",
     "[-3/4, 1/4, -7/4, 9/4]"),
    # λ = 1/4: (9 + 1) / 4 = 5/2, gradient 2λw = w/2
    ("l2_penalty_gradient", "Compute the L2 penalty λ|w|² and its gradient. Data: w=[3,−1], λ=1/4.",
     "l2_penalty_gradient(d1, n3, n4)", "(5/2, [3/2, -1/2])"),
    # accuracy 9/15 = 3/5, precision 3/5, recall 3/7, f1 = 2·3/(2·3 + 2 + 4) = 1/2
    ("confusion_metrics", "Compute accuracy, precision, recall, and F1. Data: tp=3, fp=2, tn=6, fn=4.",
     "confusion_metrics(n1, n2, n3, n4)", "(3/5, 3/5, 3/7, 1/2)"),
    # fp = 0: precision 1
    ("confusion_metrics", "Compute accuracy, precision, recall, and F1. Data: tp=5, fp=0, tn=1, fn=5.",
     "confusion_metrics(n1, n2, n3, n4)", "(6/11, 1, 1/2, 2/3)"),
    # Σw = 8, p = (1/2, 1/4, 1/8, 1/8), label 2: −log₂ 1/8 = 3
    ("normalize_cross_entropy", "Assemble the normalized distribution p and the label cross-entropy. Data: "
     "w=(4,2,1,1), label=2.", "normalize_cross_entropy(d1, n5)", "([1/2, 1/4, 1/8, 1/8], 3)"),
])
def test_references_agree_with_hand_values(ex, op_name, question, op_line, want):
    assert reference(op_name, question, op_line) == want
    bodies = [c.filled.body for c in OC.fill_variants(op_lane("x.1", "t", f"op: {op_line}"), question)]
    assert [r.out for r in ex.run_many(bodies)] == [want + "\n"] * len(bodies)


@pytest.mark.parametrize("question,op_line,code", [
    # a weight of 0 or less is not a weight
    ("Normalize the weights to a probability vector p. Data: w=(3,0,2).", "normalize_weights(d1)", "no_emitter"),
    # λ must be a positive fraction a/b, b > 1
    ("Compute the L2 penalty λ|w|² and its gradient. Data: w=[3,−1], λ=1/1.", "l2_penalty_gradient(d1, n3, n4)",
     "no_emitter"),
    # tp = 0: F1 is 0/0 when fp = fn = 0
    ("Compute accuracy, precision, recall, and F1. Data: tp=0, fp=0, tn=6, fn=0.", "confusion_metrics(n1, n2, n3, n4)",
     "no_emitter"),
    # Σw / w_label = 7/2 is not a power of 2
    ("Assemble the normalized distribution p and the label cross-entropy. Data: w=(2,3,2), label=0.",
     "normalize_cross_entropy(d1, n4)", "no_emitter"),
    # the label is not an index of w
    ("Assemble the normalized distribution p and the label cross-entropy. Data: w=(2,1,1), label=3.",
     "normalize_cross_entropy(d1, n4)", "no_emitter"),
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
                ref or good.reference, module="linalg_test")


def test_parity_catches_a_mean_over_the_wrong_count(ex):
    """Falsification: centering by sum/(n − 1) reads every value and is wrong whenever the sum is not 0."""
    def wrong(values):
        v, line = linalg._bound(values, "values")
        return R.Prog((line,), f"[x - sympy.Rational(sum({v}), len({v}) - 1) for x in {v}]")
    try:
        R.register(lambda: _variant("center_values", "center_values_broken",
                                    R.lookup("center_values").python_emitters + (R.Emitter("n − 1", wrong),)))
        failures, _, _ = parity_failures(R.lookup("center_values_broken"), ex, n=40)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("center_values_broken")


def test_parity_catches_a_wrong_reference(ex):
    """Falsification of the oracle: F1 as the arithmetic mean of precision and recall."""
    def wrong(tp, fp, tn, fn):
        a, b, c, d = (linalg._int(x) for x in (tp, fp, tn, fn))
        p, r = (a, a + b), (a, a + d)
        return linalg._tuple_text([linalg._ratio(a + c, a + b + c + d), linalg._ratio(*p), linalg._ratio(*r),
                                   linalg._ratio(p[0] * r[1] + r[0] * p[1], 2 * p[1] * r[1])])
    try:
        R.register(lambda: _variant("confusion_metrics", "confusion_metrics_wrong_ref",
                                    R.lookup("confusion_metrics").python_emitters, ref=wrong))
        failures, _, _ = parity_failures(R.lookup("confusion_metrics_wrong_ref"), ex, n=40)
        assert any("reference" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("confusion_metrics_wrong_ref")
