"""W-RC41: the Lean op lanes of bands 41-45 and the ops of `ops/lean_closure_a.py`.

`fixtures/lean_closure_a_pins.json` pins one real draw per (op line, outcome) of the Lean lane blocks of
`band-41-45-rounded-closure/rounded-closure-a.md`: the first draw of seeds 1-400 that the lane admits. Each pin holds
the question, the guess, the record body, the theorems checked beside `t` and the answer marks
(`ignored/spec03/w-rc41/tools/mkpins.py` writes the file). The AFTER admission kernel-checks every admitted body on
the 3070.

The other tests pin what the ops compute:

- a value op refuses a guess that is not its value (`value_disagrees`), and a verdict op refuses the other verdict
  (`verdict_disagrees`);
- an op refuses an instance its statement does not describe (`op_arg_type`) before it writes a statement;
- the oracle: on real draws, each op accepts the value `sympy` (or a brute-force count) computes by its own route,
  so the op's arithmetic and the other route agree.
"""
from __future__ import annotations

import collections
import itertools
import json
import re
from fractions import Fraction
from pathlib import Path

import pytest
import sympy
from sympy.combinatorics import Permutation

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_closure_a_pins.json").read_text())
FILE = "band-41-45-rounded-closure/rounded-closure-a.md"
MINE = sorted(n for n, o in LL.LEAN_OPS.items() if o.build.__module__.endswith("lean_closure_a"))
# ops of other modules the lane blocks reuse (STYLE §5.6, one statement form per concept)
REUSED = {"pigeonhole_guaranteed_load", "triangle_free_max_edges", "sum_product_square_sum"}
# lanes of this file that another wave owns, with their own pins and tests (W-READ2: ops/lean_closure_read.py,
# test_lean_closure_read_ops.py)
OTHER_WAVES = {"44.6", "45.4"}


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
    """Every op line of every Lean lane block has a pin, and every pattern outcome of a lane has one."""
    lines = {(b.header["stage"], b.header["lane"], o.text) for by in fam.blocks.values() for b in by.values()
             if b.get("tool") == "lean" and b.header["stage"] not in OTHER_WAVES for o in b.op_lines}
    pinned = {(p["stage"], p["lane"], p["op_line"]) for p in PINS}
    assert pinned == lines
    for (stage, lane), by in fam.blocks.items():
        block = by.get("lean")
        if block is None or stage in OTHER_WAVES:
            continue
        outcomes = set(LS.pattern_outcomes(block)) | set(block.label_outcomes())
        if outcomes:
            assert {p["outcome"] for p in PINS if (p["stage"], p["lane"]) == (stage, lane)} == outcomes, (stage, lane)


def test_the_module_registers_every_op_a_pin_uses():
    used = {re.match(r"(?:.* => )?(\w+)\(", p["op_line"]).group(1) for p in PINS}
    assert used == set(MINE) | REUSED
    assert not REUSED & set(MINE)


def test_every_answer_mark_lies_in_the_statement():
    """The weighted spans of every pin sit in the theorem's signature line, never in the proof (R-1)."""
    for p in PINS:
        sig = next(ln for ln in p["body"].split("\n") if ln.startswith("theorem t"))
        assert p["spans"] and all(s in sig for s in p["spans"]), (p["stage"], p["spans"])


# ---------------------------------------------------------------- refusals of a wrong guess

def _bump(num: str) -> str:
    """A number of a guess plus one, in the same notation (lowest terms, U+2212)."""
    v = Fraction(num.replace("−", "-")) + 1
    text = str(abs(v.numerator)) + ("" if v.denominator == 1 else f"/{v.denominator}")
    return ("−" if v < 0 else "") + text


def _wrong(guess: str) -> str:
    """The guess with its last number raised by one (`not_bijection@0,2` → `not_bijection@0,3`, `5/7` → `12/7`,
    `same=38;rev=22` → `same=38;rev=23`)."""
    m = list(re.finditer(r"−?\d+(?:/\d+)?", guess))[-1]
    return guess[:m.start()] + _bump(m.group()) + guess[m.end():]


# 42.3 and 42.6 reuse W-VD's band-15 ops, which type the guess with the comparator `int` and leave the check to the
# kernel: a wrong guess builds the same statement with the wrong value, which the 3070 refuses (falsified once,
# `ignored/spec03/w-rc41/lean/wrong_reused.out`). Every other op refuses it before Lean runs.
KERNEL_CHECKED = {"pigeonhole_guaranteed_load", "triangle_free_max_edges"}


def _op_of(pin) -> str:
    return re.match(r"(?:.* => )?(\w+)\(", pin["op_line"]).group(1)


@pytest.mark.parametrize("pin", [p for p in PINS if _op_of(p) in KERNEL_CHECKED], ids=_id)
def test_a_reused_band15_op_writes_the_wrong_guess_into_the_statement(fam, pin):
    lane, em = _emit(fam, pin, guess=_wrong(pin["guess"]))
    wrong = _wrong(pin["guess"])
    sig = next(ln for ln in em.body.split("\n") if ln.startswith("theorem t"))
    assert sig.endswith(f" {wrong} := by"), sig
    assert em.body.replace(f" {wrong} := by", f" {pin['guess']} := by") == pin["body"]


@pytest.mark.parametrize("pin", [p for p in PINS if _op_of(p) not in KERNEL_CHECKED], ids=_id)
def test_an_op_refuses_a_guess_that_is_not_its_value(fam, pin):
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_wrong(pin["guess"]))
    assert exc.value.code == "value_disagrees", exc.value.detail


def _flipped(pin) -> str:
    """The guess with the other verdict: 41.1 an index ↔ a collision pair, 44.5 `<` ↔ `>` (the values kept)."""
    g = pin["guess"]
    if pin["stage"] == "41.1":
        return "0" if g.startswith("not_bijection@") else "not_bijection@0,1"
    return g.replace("<", ">") if "<" in g else g.replace(">", "<")


@pytest.mark.parametrize("pin", [p for p in PINS if p["stage"] in ("41.1", "44.5")], ids=_id)
def test_a_verdict_op_refuses_the_other_verdict(fam, pin):
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_flipped(pin))
    assert exc.value.code == "verdict_disagrees", exc.value.detail


# ---------------------------------------------------------------- refusals of an instance

def _build(op, question, refs, outcome=None, value=()):
    atoms = T.transcribe(question)
    args = [atoms.ref(r) for r in refs]
    o = LL.LEAN_OPS[op]
    # a lane-typed op gets the `Lit`s of its holes; a reused band-15 op (comparator `int`) gets the integer
    lits = [LL.Lit(v) for v in value] if o.comparator is LL.LANE_TYPED else int(value[0])
    return o.build(args, outcome, lits) if outcome is not None else o.build(args, lits)


@pytest.mark.parametrize("op,question,refs,outcome,value,match", [
    # 41.1: three inputs share one image (three colliding pairs); an image outside {0..n−1}
    ("inverse_or_collision", "Return f⁻¹ at the query, or a collision witness. Data: f=[1,1,1,0] on \\{0..3\\}, "
     "query k=0.", ("d1", "n6"), "not_bijection@$0,$1", ("0", "1"), "3 colliding pairs"),
    ("inverse_or_collision", "Return f⁻¹ at the query, or a collision witness. Data: f=[5,0,1,2] on \\{0..3\\}, "
     "query k=0.", ("d1", "n6"), "$0", ("1",), "leaves"),
    # 41.3: an empty alphabet; past the kernel's enumeration cap
    ("string_count", "Count the admissible strings. Data: alphabet a=0, length L=3.", ("n1", "n2"), None, ("0",),
     "must be positive"),
    ("adjacent_distinct_strings", "Count the admissible strings. Data: alphabet a=6, length L=5, adjacent≠.",
     ("n1", "n2"), None, ("3750",), "more than the kernel"),
    # 41.6: n = a + b + 2 is not the stage's object
    ("dyck_word_count_sum", "Derive n, then count balanced brackets with n pairs. Data: a=5, b=1; brackets n=a+b+2.",
     ("n1", "n2", "n3"), None, ("1430",), "the 1 of"),
    # 43.2 and 43.6: a recurrence that is not a_n = a_{n−1} + a_{n−2}
    ("recurrence_term", "Compute the recurrence term a_k. Data: a_0=0, a_1=3, a_n=a_{n−1}+a_{n−3}; find a_5.",
     tuple(f"n{k}" for k in range(1, 8)), None, ("15",), "are not"),
    ("dyck_word_count_recurrence", "Unroll the recurrence, then count balanced brackets with a_5 pairs. Data: a_0=1, "
     "a_1=1, a_n=a_{n−1}+a_{n−3}; brackets n=a_5.", tuple(f"n{k}" for k in range(1, 9)), None, ("1430",), "are not"),
    # 42.1: a 0/2 matrix
    ("incidence_ones_count", "Count incidences (ones) in the 0/2 matrix from its row sums. Data: row_degrees=[1,3].",
     ("n1", "n2", "d1"), None, ("4",), "0/1"),
    # 42.5: one value
    ("least_at_least_average", "Give the least value that is at least the average. Data: values=[10].", ("d1",), None,
     ("10",), "fewer than two"),
    # 43.3: C(2n, n) − C(2n, n + 2) is not the ballot identity
    ("catalan_ballot", "Compute C_n by the ballot subtraction identity. Data: n=11 (ballot form "
     "C_n=\\binom{2n}{n}−\\binom{2n}{n+2}).", ("n1", "n2", "n3", "n4"), None, ("58786",), "the 1 of n\\+1"),
    # 44.1: a weight 0
    ("largest_normalized_share", "Normalize by the total and give the largest share. Data: weights=[0,5].", ("d1",),
     None, ("1",), "positive weights"),
    # 44.2: 3ab is not the AM-GM product
    ("sum_square_amgm_gap", "Compare (a+b)² with 3ab and give the gap. Data: a=3, b=2.", ("n1", "n2", "n3"), None,
     ("7",), "the 4 of 4ab"),
    # 44.3: a denominator 0
    ("engel_gap", "Give the Engel-form gap a²/x+b²/y−(a+b)²/(x+y). Data: a=2, b=5, x=0, y=3.", ("n1", "n2", "n3", "n4"),
     None, ("0",), "denominators"),
    # 44.5: a ≥ b; m = 0
    ("scaled_inequality", "Multiply a<b by m and give the resulting inequality. Data: a=2, b=1 (a<b), multiplier m=3.",
     ("n1", "n2", "n3"), "$0<$1", ("6", "3"), "must hold"),
    ("scaled_inequality", "Multiply a<b by m and give the resulting inequality. Data: a=1, b=2 (a<b), multiplier m=0.",
     ("n1", "n2", "n3"), "$0<$1", ("0", "0"), "must hold"),
    # 45.3: the after pair is not equal, or does not keep the sum
    ("smoothing_square_drop", "Sum-fixed smoothing to the equal pair: give the drop in Σ squares. Data: before=(4,6), "
     "after=(4,6).", ("d1", "d2"), None, ("0",), "not a pair smoothed"),
    ("smoothing_square_drop", "Sum-fixed smoothing to the equal pair: give the drop in Σ squares. Data: before=(4,6), "
     "after=(4,4).", ("d1", "d2"), None, ("0",), "not a pair smoothed"),
    # 45.5: an unsorted triple
    ("paired_dot_products", "Compute the sorted-order and reversed-order dot products. Data: a=(3, 1, 5), b=(1, 4, 5).",
     ("d1", "d2"), None, ("0", "0"), "not two sorted"),
    # 45.6: no real a, b; 3ab
    ("sum_product_square_gap", "Assemble the AM-GM gap a²+b²−2ab from p,q. Data: p=a+b=1, q=ab=1.", ("n1", "n2", "n3"),
     None, ("-3",), "no real a, b"),
    ("sum_product_square_gap", "Assemble the AM-GM gap a²+b²−3ab from p,q. Data: p=a+b=−4, q=ab=1.",
     ("n1", "n2", "n3"), None, ("12",), "the 2 of 2ab"),
])
def test_an_op_refuses_an_instance_its_statement_does_not_describe(op, question, refs, outcome, value, match):
    with pytest.raises(LL.LeanOpError, match=match) as exc:
        _build(op, question, refs, outcome, value)
    assert exc.value.code == "op_arg_type", exc.value


# ---------------------------------------------------------------- the oracle: sympy (or a count) by another route

def _q(x) -> str:
    """A rational as the Lean literal the lane reads (`-7 / 2`)."""
    x = sympy.Rational(x)
    return str(x.p) if x.q == 1 else f"{x.p} / {x.q}"


def _ints(atom) -> list:
    return [int(v) for v in re.findall(r"-?\d+", atom.text.replace("−", "-"))]


def _oracle(stage: str, atoms, question: str):
    """(op, refs, outcome, hole texts) of the other route for a draw."""
    n = lambda k: int(atoms.ref(f"n{k}").value)  # noqa: E731
    d = lambda k: _ints(atoms.ref(f"d{k}"))  # noqa: E731
    if stage == "41.1":
        f = d(1)
        k = int(atoms.numbers[-1].value)
        refs = ("d1", f"n{len(atoms.numbers)}")
        if len(set(f)) == len(f):
            return "inverse_or_collision", refs, "$0", (str((~Permutation(f))(k)),)
        twice = [v for v, c in collections.Counter(f).items() if c == 2]
        i, j = [x for x, v in enumerate(f) if v == twice[0]]
        return "inverse_or_collision", refs, "not_bijection@$0,$1", (str(i), str(j))
    if stage == "41.3":
        a, length = n(1), n(2)
        words = itertools.product(range(a), repeat=length)
        if "adjacent≠" in question:
            count = sum(1 for w in words if all(x != y for x, y in zip(w, w[1:])))
            return "adjacent_distinct_strings", ("n1", "n2"), None, (str(count),)
        return "string_count", ("n1", "n2"), None, (str(sum(1 for _ in words)),)
    if stage == "41.6":
        return "dyck_word_count_sum", ("n1", "n2", "n3"), None, (str(sympy.catalan(n(1) + n(2) + 1)),)
    if stage == "42.1":
        degs = d(1)
        width = max(degs)
        m = sympy.Matrix(len(degs), width, lambda i, j: 1 if j < degs[i] else 0)
        return "incidence_ones_count", ("n1", "n2", "d1"), None, (str(sum(m)),)
    if stage == "42.3":
        return "pigeonhole_guaranteed_load", ("n1", "n2"), None, (str(sympy.ceiling(sympy.Rational(n(1), n(2)))),)
    if stage == "42.5":
        vals = d(1)
        mean = sympy.Rational(sum(vals), len(vals))
        return "least_at_least_average", ("d1",), None, (_q(sympy.Min(*[v for v in vals if v >= mean])),)
    if stage == "42.6":
        return "triangle_free_max_edges", ("n1",), None, (str(sympy.floor(sympy.Rational(n(1) ** 2, 4))),)
    if stage == "43.2":
        a0, a1, k = n(2), n(4), n(7)
        return "recurrence_term", tuple(f"n{i}" for i in range(1, 8)), None, \
            (str(a0 * sympy.fibonacci(k - 1) + a1 * sympy.fibonacci(k)),)
    if stage == "43.3":
        return "catalan_ballot", ("n1", "n2", "n3", "n4"), None, (str(sympy.catalan(n(1))),)
    if stage == "43.6":
        a5 = n(3) * sympy.fibonacci(4) + n(5) * sympy.fibonacci(5)
        return "dyck_word_count_recurrence", tuple(f"n{i}" for i in range(1, 9)), None, (str(sympy.catalan(a5)),)
    if stage == "44.1":
        w = d(1)
        return "largest_normalized_share", ("d1",), None, (_q(sympy.Max(*[sympy.Rational(x, sum(w)) for x in w])),)
    x, y = sympy.symbols("x y")
    if stage == "44.2":
        return "sum_square_amgm_gap", ("n1", "n2", "n3"), None, (_q(sympy.expand((x - y) ** 2).subs({x: n(2), y: n(3)})),)
    if stage == "44.3":
        a, b, u, v = (sympy.Integer(n(k)) for k in range(1, 5))
        return "engel_gap", ("n1", "n2", "n3", "n4"), None, (_q(sympy.together(a ** 2 / u + b ** 2 / v - (a + b) ** 2 / (u + v))),)
    if stage == "44.4":
        sq = sympy.Lambda(x, x ** 2)
        a, b = sympy.Integer(n(1)), sympy.Integer(n(2))
        return "jensen_square_gap", ("n1", "n2"), None, (_q((sq(a) + sq(b)) / 2 - sq((a + b) / 2)),)
    if stage == "44.5":
        a, b, m = n(1), n(2), n(3)
        flips = bool(sympy.Gt(a * m, b * m))
        return "scaled_inequality", ("n1", "n2", "n3"), "$0>$1" if flips else "$0<$1", (str(a * m), str(b * m))
    if stage == "45.1":
        s = n(1)
        f = x ** 2 + (s - x) ** 2
        (crit,) = sympy.solve(sympy.diff(f, x), x)
        return "fixed_sum_square_min", ("n1",), None, (_q(f.subs(x, crit)),)
    if stage == "45.2":
        value = sympy.simplify((x ** 2 + y ** 2).subs({x: _root(n(1), n(2), 0), y: _root(n(1), n(2), 1)}))
        return "sum_product_square_sum", ("n1", "n2"), None, (_q(value),)
    if stage == "45.3":
        (p, q), (m, _) = d(1), d(2)
        return "smoothing_square_drop", ("d1", "d2"), None, (str(p * p + q * q - 2 * m * m),)
    if stage == "45.5":
        a, b = sympy.Matrix(d(1)), sympy.Matrix(d(2))
        return "paired_dot_products", ("d1", "d2"), None, (str(a.dot(b)), str(a.dot(b[::-1, :])))
    if stage == "45.6":
        s, p = n(2), n(3)
        gap = sympy.simplify((_root(s, p, 0) - _root(s, p, 1)) ** 2)
        return "sum_product_square_gap", ("n1", "n2", "n3"), None, (_q(gap),)
    raise KeyError(stage)


def _root(s, p, i):
    """The i-th root of z² − s z + p (a and b with a + b = s, a b = p), by sympy."""
    z = sympy.Symbol("z")
    roots = sympy.solve(z ** 2 - s * z + p, z)
    return roots[i] if len(roots) == 2 else roots[0]


ORACLE = ["41.1", "41.3", "41.6", "42.1", "42.3", "42.5", "42.6", "43.2", "43.3", "43.6", "44.1", "44.2", "44.3",
          "44.4", "44.5", "45.1", "45.2", "45.3", "45.5", "45.6"]


@pytest.mark.parametrize("stage", ORACLE)
def test_each_op_accepts_the_value_the_other_route_computes(drawer, fam, stage):
    """On the first 40 admitted draws of seeds 1-400 (every collision draw of 41.1), the op builds its statement for
    the other route's value (it would raise `value_disagrees` or `verdict_disagrees` otherwise), and the statement
    is the record of the DSL guess."""
    lane = f"rounded_closure_{stage.replace('.', '_')}"
    block = _lane(fam, stage, lane)
    checked = collisions = 0
    for seed in range(1, 401):
        dr = drawer.draw_lane(stage, lane, seed)
        if dr is None or A.predicate_hit(block, dr) is not None:
            continue
        atoms = T.transcribe(dr.question)
        op, refs, outcome, holes = _oracle(stage, atoms, dr.question)
        if checked >= 40 and not (outcome or "").startswith("not_bijection"):
            continue
        built = _build(op, dr.question, refs, outcome, holes)
        em = E.emit(block, dr.question, E.guess_of(dr.answer), LS.DrawKey(stage, lane, seed))
        assert built.statement.body(list(built.proof)) == em.body, (stage, seed)
        checked += 1
        collisions += (outcome or "").startswith("not_bijection")
    assert checked >= 40
    if stage == "41.1":
        assert collisions > 0


def test_the_string_cap_drops_exactly_the_draws_past_the_kernel_budget(drawer, fam):
    """41.3: the `degenerate:` line drops the a=6, L=5 adjacent≠ draws (6^5 = 7776 maps, about 20 s of kernel time on
    the 3070, over the 10 s budget of STYLE §5.5) and nothing else; the op refuses the same instances."""
    block = _lane(fam, "41.3", "rounded_closure_41_3")
    for seed in range(1, 401):
        dr = drawer.draw_lane("41.3", "rounded_closure_41_3", seed)
        a, length = (int(T.transcribe(dr.question).ref(f"n{k}").value) for k in (1, 2))
        over = "adjacent≠" in dr.question and a ** length > 3125
        assert (A.predicate_hit(block, dr) is not None) == over, (seed, dr.question)
