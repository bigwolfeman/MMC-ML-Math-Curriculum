"""W-VB76: the Lean op lanes of bands 76-78 and the ops of `ops/lean_breadth_b.py`.

`fixtures/lean_breadth_b_pins.json` pins one real draw per (op line, outcome) of the Lean lane blocks of
`band-76-79-breadth/verified-goal-breadth.md`: the first draw of seeds 1-400 that the lane admits. Each pin holds the
question, the guess, the record body, the theorems checked beside `t` and the answer marks
(`ignored/spec03/w-vb76/tools/mkpins.py` writes the file). The AFTER admission kernel-checks every admitted body on
the 3070.

The other tests pin what the ops compute:

- a new op refuses a guess that is not its value (`value_disagrees`), and a verdict op refuses another outcome
  (`verdict_disagrees`); 78.10's entropy line reuses `entropy_bits` (lean_linalg), which refuses a wrong guess too;
- an op refuses an instance its statement does not describe (`op_arg_type`) before it writes a statement;
- the oracle: on real draws, each lane's answer is the one sympy computes by another route (`sympy.diff`, `solve`,
  `Matrix.__pow__`, `sympy.log(…, 2)`), and the record of that answer is the record of the DSL guess.
"""
from __future__ import annotations

import re
from fractions import Fraction
import json
from pathlib import Path

import pytest
import sympy

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_breadth_b_pins.json").read_text())
FILE = "band-76-79-breadth/verified-goal-breadth.md"
MINE = sorted(n for n, o in LL.LEAN_OPS.items() if o.build.__module__.endswith("lean_breadth_b"))
REUSED = {"entropy_bits"}  # 78.10's entropy line: the band-33 statement of H(p) for a dyadic p (STYLE §5.6)


@pytest.fixture(scope="module")
def fam():
    return F.load_family([F.TRACES / FILE])


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


def _lane(fam, stage, lane):
    block = fam.blocks[(stage, lane)]["lean"]
    assert block.is_op_lane, f"{stage} {lane} is not an op lane"
    return block


def _emit(fam, pin, guess=None):
    lane = _lane(fam, pin["stage"], pin["lane"])
    return lane, E.emit(lane, pin["question"], pin["guess"] if guess is None else guess,
                        LS.DrawKey(pin["stage"], pin["lane"], pin["seed"]))


def _id(p):
    return f"{p['stage']}-{p['outcome']}-s{p['seed']}"


def _op_of(pin) -> str:
    return re.match(r"(?:.* => )?(\w+)\(", pin["op_line"]).group(1)


# ---------------------------------------------------------------- pins

@pytest.mark.parametrize("pin", PINS, ids=_id)
def test_every_op_line_writes_its_pinned_record(fam, pin):
    lane, em = _emit(fam, pin)
    assert lane.op_lines[em.filled.bind_index].text == pin["op_line"]
    assert (em.kind, em.outcome) == (pin["kind"], pin["outcome"])
    assert em.body == pin["body"]
    extra, names = E.check_theorems(lane, em)
    assert (extra, list(names)) == (pin["checks"], pin["names"])
    marks = LL.answer_marks(lane, em, pin["question"])
    assert (marks.rule, [em.body[a:b] for a, b in marks.spans]) == (pin["rule"], pin["spans"])


def test_the_pins_cover_every_op_line_and_every_outcome(fam):
    """Every op line of every Lean lane block has a pin, and every label and pattern outcome of a lane has one."""
    lines = {(b.header["stage"], b.header["lane"], o.text) for by in fam.blocks.values() for b in by.values()
             if b.get("tool") == "lean" for o in b.op_lines}
    pinned = {(p["stage"], p["lane"], p["op_line"]) for p in PINS}
    assert pinned == lines
    for (stage, lane), by in fam.blocks.items():
        block = by.get("lean")
        if block is None:
            continue
        outcomes = set(LS.pattern_outcomes(block)) | set(block.label_outcomes())
        if outcomes:
            assert outcomes <= {p["outcome"] for p in PINS if (p["stage"], p["lane"]) == (stage, lane)}, (stage, lane)


def test_the_module_registers_every_op_a_pin_uses():
    used = {_op_of(p) for p in PINS}
    assert used == set(MINE) | REUSED
    assert not REUSED & set(MINE)


def test_every_answer_mark_lies_in_the_statement():
    """The weighted spans of every pin sit in the theorem's signature line, never in the proof (R-1)."""
    for p in PINS:
        sig = next(ln for ln in p["body"].split("\n") if ln.startswith("theorem t"))
        assert p["spans"] and all(s in sig for s in p["spans"]), (p["stage"], p["spans"])


def test_value_or_verdict_outcomes_share_one_binder_shape_and_part_at_the_math(fam):
    """77.11 and 77.14 write f in place in both outcomes (no binder), so the label statement and the value statement
    part at the relation after the shared prefix `deriv f x₀` / `f x`: the verdict weight is `=` (the label) or `≠`
    (the value branch), never a binder `(` or the signature's `:` (audit q-lean W4; W-VB72 72.18)."""
    seen = set()
    for p in PINS:
        if p["stage"] not in ("77.11", "77.14"):
            continue
        lane, em = _emit(fam, p)
        marks = LL.answer_marks(lane, em, p["question"])
        assert em.body.split("\n")[1].startswith("theorem t : "), em.body
        first = em.body[marks.spans[0][0]:marks.spans[0][1]]
        assert first == ("=" if em.kind == "verdict" else "≠"), (p["stage"], p["outcome"], first)
        seen.add((p["stage"], em.kind))
    assert seen == {(s, k) for s in ("77.11", "77.14") for k in ("verdict", "value")}, seen


# ---------------------------------------------------------------- refusals of a wrong guess

def _bump(num: str) -> str:
    """A number of a guess plus one, in the same notation (U+2212)."""
    v = Fraction(num.replace("−", "-")) + 1
    text = str(abs(v.numerator)) + ("" if v.denominator == 1 else f"/{v.denominator}")
    return ("−" if v < 0 else "") + text


def _wrong(guess: str) -> str | None:
    """The guess with its first value raised by one (`6` → `7`, `[0, 3]` → `[1, 3]`, `x1=−49/20` → `x1=−29/20`), or None
    for a label. The number of a label (`x1`) is skipped."""
    m = next(iter(re.finditer(r"(?<![A-Za-z\d])−?\d+(?:/\d+)?", guess)), None)
    return None if m is None else guess[:m.start()] + _bump(m.group()) + guess[m.end():]


@pytest.mark.parametrize("pin", [p for p in PINS if _wrong(p["guess"]) is not None], ids=_id)
def test_an_op_refuses_a_guess_that_is_not_its_value(fam, pin):
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_wrong(pin["guess"]))
    assert exc.value.code == "value_disagrees", exc.value.detail


def _other_outcome(fam, pin) -> str:
    """Another outcome of the pin's lane: the next label of 76.13, the two classes of 76.16 swapped, the value branch
    of a label draw and the label of a value draw (77.11, 77.14)."""
    g = pin["guess"]
    if pin["stage"] == "76.13":
        labels = sorted(_lane(fam, pin["stage"], pin["lane"]).label_outcomes())
        return labels[(labels.index(g) + 1) % len(labels)]
    if pin["stage"] == "76.16":
        value, first, second = g.split(", ")
        return f"{value}, {second}, {first}"
    if pin["stage"] == "77.11":
        return "regular, x1=1" if g == "zero_derivative" else "zero_derivative"
    return "defined, kappa=1" if g == "undefined" else "undefined"


@pytest.mark.parametrize("pin", [p for p in PINS if p["stage"] in ("76.13", "76.16", "77.11", "77.14")], ids=_id)
def test_a_verdict_op_refuses_another_outcome(fam, pin):
    other = _other_outcome(fam, pin)
    assert other != pin["guess"]
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=other)
    assert exc.value.code == "verdict_disagrees", exc.value.detail


# ---------------------------------------------------------------- refusals of an instance

def _build(op, question, refs, outcome=None, value=()):
    atoms = T.transcribe(question)
    args = [atoms.ref(r) for r in refs]
    o = LL.LEAN_OPS[op]
    lits = [LL.Lit(v) for v in value]
    return o.build(args, outcome, lits) if outcome is not None else o.build(args, lits)


_Q76_13 = ("A 1-D flow x'=g(x) has g with coefficients (ascending powers) {c} and equilibria {e} (g(equilibrium)=0; a "
           "repeated equilibrium is listed once). Classify each, in the order given, as stable, unstable or "
           "inconclusive by the sign of g' there (inconclusive when g'=0, which also means the equilibrium is "
           "repeated).")


@pytest.mark.parametrize("op,question,refs,outcome,value,match", [
    # 76.9: p(x0) is not 0, so y' = C·p'(x0)·e^{p(x0)} is not C·p'(x0)
    ("b76_exp_poly_derivative", "y=C·e^p(x) solves y'=p'(x)y. p has coefficients (ascending powers) 1,-3,-3, with "
     "p(-1)=0. Given C=1, x0=-1. Find y'(x0).", ("e2", "e3", "n1", "n2", "n3", "n4", "n5"), None, ("3",), "p\\("),
    # 76.11: a = 1 has no fixed point
    ("b76_affine_fixed_point", "A recurrence is x_(n+1)=(1)x_n+(5), with x_0=-3. It has a fixed point x* satisfying "
     "x*=(1)x*+(5) (independent of x0). Find x*.", ("n1", "n2", "n3", "n4", "n5", "n6", "n7"), None, ("0",), "a = 1"),
    # 76.13: -2 is not a root of g
    ("b76_flow_classes", _Q76_13.format(c="4,8,5,1", e="-2,-3"),
     ("n1", "n2", "n3", "n4", "n5", "n6", "n7", "n8", "n9"), "inconclusive, stable", (), "not an equilibrium"),
    # 76.15: P(0) = 0 leaves no C
    ("b76_logistic_coefficient", "A population follows P(t)=K/(1+C·e^(-rt)) with r=1, K=26, P(0)=0. Find C.",
     ("n1", "n2", "n3", "n4", "n5"), None, ("0",), "P"),
    # 78.10: q has an entry that is not a power of 2
    ("b78_cross_entropy_bits", "Let p=(1/2,1/4,1/4) and q=(1/3,1/3,1/3) be probability distributions, q dyadic. Find "
     "the cross-entropy H(p,q)=Σp_i·(−log₂q_i).", ("d1", "d2"), None, ("2",), "power of 2|dyadic|2\\^"),
])
def test_an_op_refuses_an_instance_its_statement_does_not_describe(op, question, refs, outcome, value, match):
    with pytest.raises(LL.LeanOpError, match=match) as exc:
        _build(op, question, refs, outcome, value)
    assert exc.value.code == "op_arg_type", exc.value


def test_the_flow_op_leaves_an_unlisted_class_pattern_undecided():
    """Two simple roots (their classes `unstable, stable`): the lane's template states a double root, so its four
    outcomes each hold one `inconclusive`; asked for one of them, the op decides none and writes no statement."""
    q = _Q76_13.format(c="2,1,-1,0", e="-1,2")  # g = −(x + 1)(x − 2), g′ = 1 − 2x: 3 at −1, −3 at 2
    with pytest.raises(LL.LeanOpError) as exc:
        _build("b76_flow_classes", q, ("n1", "n2", "n3", "n4", "n5", "n6", "n7", "n8", "n9"),
               "inconclusive, stable")
    assert exc.value.code == "verdict_undecided", exc.value


# ---------------------------------------------------------------- the oracle: sympy by another route

def _r(text: str) -> sympy.Rational:
    return sympy.Rational(text.replace("−", "-"))


def _ints(text: str) -> list:
    return [_r(t) for t in re.findall(r"−?-?\d+(?:/\d+)?", text)]


def _fmt(v) -> str:
    return str(v).replace("-", "−")


def _classes(g, x, eqs) -> list:
    out = []
    for e in eqs:
        s = sympy.sign(sympy.diff(g, x).subs(x, e))
        out.append("stable" if s < 0 else "unstable" if s > 0 else "inconclusive")
    return out


def _fixed_point(q: str):
    a, b = (_r(t) for t in re.search(r"x\*=\((−?-?[\d/]+)\)x\*\+\((−?-?[\d/]+)\)", q).groups())
    s = sympy.Symbol("s")
    return sympy.solve(sympy.Eq(s, a * s + b), s)[0]


def _oracle(stage: str, q: str) -> str:
    """The DSL answer of a draw, computed by sympy by another route than the op's."""
    x = sympy.Symbol("x")
    if stage == "76.9":
        cs = _ints(re.search(r"powers\) ([^ ]+), with", q).group(1))
        C, x0 = _r(re.search(r"C=([^,]+),", q).group(1)), _r(re.search(r"x0=([^.]+)\.", q).group(1))
        p = sum(c * x ** k for k, c in enumerate(cs))
        return _fmt(sympy.diff(C * sympy.exp(p), x).subs(x, x0))
    if stage == "76.11":
        return _fmt(_fixed_point(q))
    if stage == "76.13":
        cs = _ints(re.search(r"powers\) ([^ ]+) and", q).group(1))
        eqs = _ints(re.search(r"equilibria ([^ ]+) \(", q).group(1))
        return ", ".join(_classes(sum(c * x ** k for k, c in enumerate(cs)), x, eqs))
    if stage == "76.14":
        m = _ints(re.search(r"M=([^ ]+) \(rows\)", q).group(1))
        v = _ints(re.search(r"x_0=\(([^)]+)\)", q).group(1))
        t = int(re.search(r"Find x_(\d+)", q).group(1))
        out = sympy.Matrix(2, 2, m) ** t * sympy.Matrix(v)
        return "[" + ", ".join(_fmt(c) for c in out) + "]"
    if stage == "76.15":
        K, P0 = (_r(re.search(rf"{k}=([^,.]+)", q).group(1)) for k in ("K", r"P\(0\)"))
        C = sympy.Symbol("C")
        return _fmt(sympy.solve(sympy.Eq(K / (1 + C), P0), C)[0])
    if stage == "76.16":
        cs = _ints(re.search(r"powers\) ([^ ]+) and", q).group(1))
        eqs = _ints(re.search(r"equilibria ([^ ]+) \(", q).group(1))
        return ", ".join([_fmt(_fixed_point(q))] + _classes(sum(c * x ** k for k, c in enumerate(cs)), x, eqs))
    if stage == "77.11":
        n = _r(re.search(r"x²−(\d+)", q).group(1))
        x0 = _r(re.search(r"x₀=([^.]+)\.", q).group(1))
        f = x ** 2 - n
        d = sympy.diff(f, x).subs(x, x0)
        return "zero_derivative" if d == 0 else f"regular, x1={_fmt(x0 - f.subs(x, x0) / d)}"
    if stage == "77.14":
        cs = [_r(c) for c in re.findall(r"c.=(−?\d+)", q)]
        x0 = _r(re.search(r", x=(−?\d+)\.", q).group(1))
        f = sum(c * x ** k for k, c in enumerate(cs))
        fx = f.subs(x, x0)
        return "undefined" if fx == 0 else f"defined, kappa={_fmt(abs(x0 * sympy.diff(f, x).subs(x, x0) / fx))}"
    if stage == "78.10":
        p = _ints(re.search(r"p=\(([^)]+)\)", q).group(1))
        m = re.search(r"q=\(([^)]+)\)", q)
        qq = _ints(m.group(1)) if m else p
        return _fmt(sympy.nsimplify(sum(-a * sympy.log(b, 2) for a, b in zip(p, qq))))
    raise KeyError(stage)


ORACLE = ["76.9", "76.11", "76.13", "76.14", "76.15", "76.16", "77.11", "77.14", "78.10"]


def test_the_oracle_covers_every_record_lane(fam):
    assert sorted(ORACLE) == sorted(stage for stage, by in fam.blocks if "lean" in fam.blocks[(stage, by)])


@pytest.mark.parametrize("stage", ORACLE)
def test_each_lane_accepts_the_answer_the_other_route_computes(drawer, fam, stage):
    """On the first 40 kept draws of seeds 1-400, plus every draw of an outcome the first 40 miss, sympy's answer is
    the DSL answer, and the lane builds the same record for both."""
    from olympiad_data.tool_records import admission as AD

    (lane,) = [name for st, name in fam.blocks if st == stage]
    block = _lane(fam, stage, lane)
    checked, outcomes = 0, set()
    for seed in range(1, 401):
        dr = drawer.draw_lane(stage, lane, seed)
        if AD.predicate_hit(block, dr) is not None:
            continue
        guess = E.guess_of(dr.answer)
        outcome = LS.outcome_of(block, guess)
        if checked >= 40 and outcome in outcomes:
            continue
        theirs = _oracle(stage, dr.question)
        assert theirs == dr.answer, (stage, seed, dr.question, dr.answer, theirs)
        mine = E.emit(block, dr.question, E.guess_of(theirs), LS.DrawKey(stage, lane, seed))
        dsl = E.emit(block, dr.question, guess, LS.DrawKey(stage, lane, seed))
        assert mine.body == dsl.body, (stage, seed, dr.question)
        checked += 1
        outcomes.add(outcome)
    assert checked >= 40
