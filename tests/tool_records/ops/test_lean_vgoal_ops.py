"""W-VG58: the Lean op lanes of bands 58-62 and the ops of `ops/lean_vgoal.py`.

`fixtures/lean_vgoal_pins.json` pins one real draw per (op line, outcome) of the Lean lane blocks of
`band-58-62-verified-goal/verified-goal.md`: the first draw of seeds 1-400 that the lane admits. Each pin holds the
question, the guess, the record body, the theorems checked beside `t` and the answer marks
(`ignored/spec03/w-vg58/tools/mkpins.py` writes the file). The AFTER admission kernel-checks every admitted body on
the 3070.

The other tests pin what the ops compute:

- a new op refuses a guess that is not its value (`value_disagrees`), and the verdict op refuses the other outcome
  (`verdict_disagrees`); the reused `derangement_count` and `tree_edge_count` write the guess into the statement
  and leave the refusal to the kernel, which this file checks by the statement text;
- an op refuses an instance its statement does not describe (`op_arg_type`) before it writes a statement;
- the oracle: on real draws, each lane accepts the answer `sympy` computes by another route, and the record is the
  record of the DSL guess.

W-GFIX58 (2026-11-06) adds the seven lanes its generator fixes made honest (59.4, 60.2.2, 60.4, 61.2.4, 61.3, 62.2.1,
62.2.4): their pins, refusals and oracle routes are in the same tables.
"""
from __future__ import annotations

import itertools
import json
import re
from fractions import Fraction
from pathlib import Path

import pytest
import sympy

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_vgoal_pins.json").read_text())
FILE = "band-58-62-verified-goal/verified-goal.md"
MINE = sorted(n for n, o in LL.LEAN_OPS.items() if o.build.__module__.endswith("lean_vgoal"))
# ops of other modules the lane blocks reuse (STYLE §5.6, one statement form per concept)
REUSED = {"pt_midpoint", "pt_distance", "sum_square_amgm_gap", "derangement_count", "tree_edge_count"}
# reused ops that make no value check: the guess goes into the statement and the kernel refuses a wrong one
KERNEL_REFUSES = {"61.1", "61.2.3"}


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


# ---------------------------------------------------------------- refusals of a wrong guess

def _bump(num: str) -> str:
    """A number of a guess plus one, in the same notation (U+2212)."""
    v = Fraction(num.replace("−", "-")) + 1
    text = str(abs(v.numerator)) + ("" if v.denominator == 1 else f"/{v.denominator}")
    return ("−" if v < 0 else "") + text


def _wrong(guess: str) -> str | None:
    """The guess with its first number raised by one (`6` → `7`, `−6,3` → `−5,3`), or None for a label."""
    m = next(iter(re.finditer(r"−?\d+(?:/\d+)?", guess)), None)
    return None if m is None else guess[:m.start()] + _bump(m.group()) + guess[m.end():]


@pytest.mark.parametrize("pin", [p for p in PINS if _wrong(p["guess"]) is not None and p["stage"] not in KERNEL_REFUSES],
                         ids=_id)
def test_an_op_refuses_a_guess_that_is_not_its_value(fam, pin):
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_wrong(pin["guess"]))
    assert exc.value.code == "value_disagrees", exc.value.detail


@pytest.mark.parametrize("pin", [p for p in PINS if p["stage"] in KERNEL_REFUSES], ids=_id)
def test_a_reused_op_without_a_value_check_states_the_wrong_guess(fam, pin):
    """`derangement_count` and `tree_edge_count` emit a wrong guess: the statement then claims the wrong count, the
    kernel fails `t`, and admission rejects the row. The statement must hold the guess, or nothing refuses it."""
    wrong = _wrong(pin["guess"])
    _, em = _emit(fam, pin, guess=wrong)
    sig = next(ln for ln in em.body.split("\n") if ln.startswith("theorem t"))
    assert f"= {wrong} :=" in sig and f"= {pin['guess']} :=" not in sig


@pytest.mark.parametrize("question,guess", [
    ("Give the edge count from the degree sequence for deg=[1,3,1,1].", "none"),  # even sum, graphical
    ("Give the edge count from the degree sequence for deg=[2,2,2,1].", "3"),  # odd sum
])
def test_the_degree_sequence_op_refuses_the_other_outcome(fam, question, guess):
    lane = _lane(fam, "61.2.4", "verified_goal_61_2_4")
    with pytest.raises(E.EmitError) as exc:
        E.emit(lane, question, guess, LS.DrawKey("61.2.4", "verified_goal_61_2_4", 1))
    assert exc.value.code == "verdict_disagrees", exc.value.detail


def test_the_degree_sequence_witness_has_the_stated_degrees():
    """Havel-Hakimi's edge list realizes the sequence; a non-graphical sequence gets no list."""
    from olympiad_data.tool_records.ops.lean_vgoal import _havel_hakimi

    for deg in ([1, 3, 1, 1], [3, 1, 1, 3, 4, 4, 2], [0, 0, 0, 0], [6, 6, 6, 6, 6, 6, 6], [2, 2, 2, 2]):
        edges = _havel_hakimi(deg)
        got = [sum(v in e for e in edges) for v in range(len(deg))]
        assert got == deg and len(set(edges)) == len(edges) and all(i < j for i, j in edges), (deg, edges)
    for deg in ([0, 2, 0, 3, 3], [3, 3, 1, 1], [4, 1, 2, 4, 3, 0]):  # even sums, no simple graph
        assert _havel_hakimi(deg) is None, deg


@pytest.mark.parametrize("question,guess", [
    ("Work out the edge count of a k-regular graph on V vertices for V=39, k=4.", "none"),  # V·k even
    ("Work out the edge count of a k-regular graph on V vertices for V=21, k=5.", "52"),  # V·k odd
])
def test_the_regular_graph_op_refuses_the_other_outcome(fam, question, guess):
    lane = _lane(fam, "61.2.1", "verified_goal_61_2_1")
    with pytest.raises(E.EmitError) as exc:
        E.emit(lane, question, guess, LS.DrawKey("61.2.1", "verified_goal_61_2_1", 1))
    assert exc.value.code == "verdict_disagrees", exc.value.detail
    # the op decides before 15.16's builder runs (that builder refuses too, under its own name)
    assert exc.value.detail.startswith("regular_graph_edges_or_none:"), exc.value.detail


def test_the_regular_graph_op_names_the_stage_label(fam):
    """The 15.16 statements are written under the stage's label `none`, never 15.16's `infeasible`."""
    pin = next(p for p in PINS if p["stage"] == "61.2.1" and p["outcome"] == "none")
    lane, em = _emit(fam, pin)
    extra, names = E.check_theorems(lane, em)
    assert "infeasible" not in em.body + "".join(extra if isinstance(extra, list) else [extra])
    assert "infeasible" not in " ".join(map(str, names))


# ---------------------------------------------------------------- refusals of an instance

def _build(op, question, refs, outcome=None, value=()):
    atoms = T.transcribe(question)
    args = [atoms.ref(r) for r in refs]
    o = LL.LEAN_OPS[op]
    lits = [LL.Lit(v) for v in value]
    return o.build(args, outcome, lits) if outcome is not None else o.build(args, lits)


@pytest.mark.parametrize("op,question,refs,value,match", [
    # 58.x: a point with three coordinates; a radius that is not positive; |OM|^3
    ("collinearity_det", "Compute the collinearity determinant of (A,B,C) for A=(-3,0,1), B=(1,1), C=(5,3).",
     ("d1", "d2", "d3"), ("4",), "not a point"),
    ("difference_inner_product", "Produce the inner product of (P-R) and (Q-R) from P=(1,-3), Q=(0,4), R=(-3,0,2).",
     ("d1", "d2", "d3"), ("0",), "not a point"),
    ("circle_point_power", "Find the power of P w.r.t. the circle (O,r) given O=(1,3), P=(7,3), r=0.",
     ("d1", "d2", "n5"), ("36",), "not positive"),
    ("midpoint_distance_sq", "Compute the |OM|^3 where M is the midpoint of AB for A=(-6,0), B=(-6,6), O=(0,0).",
     ("n1", "d1", "d2", "d3"), ("45",), "the 2 of"),
    # 59.x: the written formula is another formula
    ("cauchy_schwarz_gap", "Evaluate the Cauchy-Schwarz gap (ad-bc)^3 using u=(5,1), v=(3,1).", ("n1", "d1", "d2"),
     ("4",), "the 2 of"),
    ("discriminant_value", "Compute the discriminant b^2-5ac for a=5, b=6, c=-4.", ("n1", "n2", "n3", "n4", "n5"),
     ("116",), "the 2 and the 4"),
    ("value_list_sum", "State the sum of the value list for values=[4,-1,3].", ("d1",), ("6",), "ℕ"),
    # 60.3: a value outside the table's domain; keys out of order; x0 outside the domain
    ("table_double_apply", "State the f(f(x0)) on the finite table for f={0:4,1:6,2:1,3:3,4:0,5:2}, x0=5.",
     ("d1", "e1"), ("1",), "not a table"),
    ("table_double_apply", "State the f(f(x0)) on the finite table for f={1:4,0:5,2:1,3:3,4:0,5:2}, x0=5.",
     ("d1", "e1"), ("1",), "not a table"),
    ("table_double_apply", "State the f(f(x0)) on the finite table for f={0:4,1:5,2:1,3:3,4:0,5:2}, x0=6.",
     ("d1", "e1"), ("1",), "not a table"),
    # 61.x: an empty part; a Catalan index past the budget; a zero modulus
    ("complete_bipartite_edges", "Find the maximum edges of a complete bipartite graph given left=0, right=6.",
     ("n1", "n2"), ("0",), "must be positive"),
    ("catalan_number", "Find the the n-th Catalan number given n=21.", ("n1",), ("24466267020",), "outside"),
    ("catalan_mod", "Report the the n-th Catalan number reduced mod m for n=11, m=0.", ("n1", "n2"), ("0",),
     "not positive"),
    ("catalan_of_mod", "Report the the (a mod m)-th Catalan number for a=21, m=40.", ("n1", "n2"), ("1",),
     "outside"),
    ("catalan_of_mod", "Report the the (a mod m)-th Catalan number for a=173, m=0.", ("n1", "n2"), ("1",),
     "positive"),
    # 62.x: no single root; zero moduli
    ("linear_root_square", "Find the square of the root of kx=c given 0x=190.", ("n1", "n2"), ("0",), "no single root"),
    ("mod_square", "Return the exact square of a mod m given a=9, m=0.", ("n1", "n2"), ("0",), "positive"),
    ("sum_mod", "Give the (a+b) mod m for a=7, b=9, m=0.", ("n1", "n2", "n3"), ("0",), "positive"),
    # W-GFIX58: an odd linear coefficient, a non-monic quadratic, no domain; c = 0 (f itself odd: the old copy);
    # one abscissa twice; a non-graphical even sequence; a set that is not {0,...,n-1}; a residue past its modulus
    ("integer_interval_min", "Certify the integer minimum for f(x)=x^2-3x+3 on [-2,3].", ("e1",), ("1",),
     "integer vertex"),
    ("integer_interval_min", "Certify the integer minimum for f(x)=2x^2-4x+3 on [-2,3].", ("e1",), ("1",),
     "monic"),
    ("integer_interval_min", "Certify the integer minimum for f(x)=x^2-2x+3.", ("e1",), ("2",), "no domain"),
    ("shifted_odd_sum", "Certify the f(-k)+f(0) where f(x)-c is odd for c=0, k=5, f(k)=-5.",
     ("n1", "n2", "n3", "n4"), ("5",), "nonzero"),
    ("shifted_odd_sum", "Certify the f(-k)+f(1) where f(x)-c is odd for c=3, k=5, f(k)=-5.",
     ("n1", "n2", "n3", "n4"), ("14",), "the 0 of f"),
    ("affine_two_points", "State the a,b for f(x)=ax+b, f(3)=-9, f(3)=-13.", ("n1", "n2", "n3", "n4"),
     ("1", "1"), "fixes no slope"),
    ("degree_sequence_edges_or_none", "Give the edge count from the degree sequence for deg=[0,2,0,3,3].", ("d1",),
     ("4",), "no simple graph"),
    ("parity_class_sizes", "Give the sizes of the even/odd color classes of {1,...,n-1} for n=585.",
     ("n1", "n2", "n3"), ("293", "292"), "the 0 and the 1"),
    ("least_crt_square", "Give the square of the least non-negative CRT solution for x≡31 (mod 31), x≡0 (mod 3).",
     ("n1", "n2", "n3", "n4"), ("0",), "below"),
    ("least_crt_multiple", "Report the k times the least non-negative CRT solution for x≡1 (mod 4), x≡0 (mod 2), "
     "k=10.", ("n1", "n2", "n3", "n4", "n5"), ("0",), "no solution"),
])
def test_an_op_refuses_an_instance_its_statement_does_not_describe(op, question, refs, value, match):
    outcome = LS.VALUE_OUTCOME if LL.LEAN_OPS[op].kind == "verdict" else None
    with pytest.raises(LL.LeanOpError, match=match) as exc:
        _build(op, question, refs, outcome, value)
    assert exc.value.code == "op_arg_type", exc.value


def test_the_regular_graph_op_refuses_a_negative_count():
    with pytest.raises(LL.LeanOpError, match="natural numbers") as exc:
        _build("regular_graph_edges_or_none", "Work out the edge count of a k-regular graph on V vertices for V=-6, k=4.",
               ("n1", "n2"), LS.VALUE_OUTCOME, ("0",))
    assert exc.value.code == "op_arg_type", exc.value


def test_the_regular_graph_op_refuses_a_degree_of_at_least_v():
    """k ≥ V: no outcome of the lane holds (a k-regular simple graph needs k < V), so the op writes nothing."""
    with pytest.raises(LL.LeanOpError) as exc:
        _build("regular_graph_edges_or_none", "Work out the edge count of a k-regular graph on V vertices for V=5, k=5.",
               ("n1", "n2"), LS.VALUE_OUTCOME, ("0",))
    assert exc.value.code == "verdict_undecided", exc.value


# ---------------------------------------------------------------- the oracle: sympy by another route

def _pts(q: str) -> dict:
    """Named points `A=(-3,0)` of a question, as sympy Points."""
    return {k: sympy.Point(int(x), int(y)) for k, x, y in re.findall(r"\b(\w+)=\((-?\d+),(-?\d+)\)", q)}


def _vals(q: str) -> dict:
    """Named integers `x=37` of a question."""
    return {k: int(v) for k, v in re.findall(r"\b(\w+)=(-?\d+)\b", q)}


def _oracle(stage: str, q: str) -> str:
    """The DSL answer of a draw, computed by sympy by another route than the op's."""
    p, v = _pts(q), _vals(q)
    x = sympy.Symbol("x")
    if stage == "58.1":
        return str(sympy.Matrix([[p[k].x, p[k].y, 1] for k in "ABC"]).det())
    if stage == "58.2.4":  # the law of cosines form: (|PR|² + |QR|² − |PQ|²)/2
        return str((p["P"].distance(p["R"]) ** 2 + p["Q"].distance(p["R"]) ** 2 - p["P"].distance(p["Q"]) ** 2) / 2)
    if stage == "58.3":
        return str(p["O"].distance(p["P"]) ** 2 - v["r"] ** 2)
    if stage == "58.4":
        m = p["A"].midpoint(p["B"])
        return f"{m.x},{m.y}"
    if stage == "58.5":
        return str(p["O"].distance(p["A"].midpoint(p["B"])) ** 2)
    if stage == "59.1":
        return str(sympy.expand(v["m"] * v["b"] - v["m"] * v["a"]))
    if stage in ("59.2.1", "59.2.3"):  # (x+y)² − 4xy factors as (x − y)²
        return str(sympy.factor(sympy.sympify("(x+y)**2-4*x*y")).subs({"x": v["x"], "y": v["y"]}))
    if stage == "59.2.2":  # Lagrange's identity: the gap of Cauchy-Schwarz
        (a, b), (c, d) = p["u"].args, p["v"].args
        return str((a * a + b * b) * (c * c + d * d) - (a * c + b * d) ** 2)
    if stage == "59.2.4":
        return str(sympy.discriminant(v["a"] * x ** 2 + v["b"] * x + v["c"], x))
    if stage in ("59.3", "59.7"):
        return str(sympy.Add(*sympy.sympify(re.search(r"values=(\[.*?\])", q).group(1))))
    if stage == "59.5":
        return str(v["k"] * (v["x"] - v["y"]) ** 2)
    if stage == "60.3":
        f = sympy.sympify(re.search(r"f=(\{.*?\})", q).group(1))
        return str(f[f[v["x0"]]])
    if stage == "61.1":
        return str(sympy.subfactorial(v["n"]))
    if stage == "61.2.1":  # the circulant graph on V vertices, its edges counted one by one
        n, k = v["V"], v["k"]
        if n * k % 2:
            return "none"
        edges = {frozenset((i, j)) for i in range(n) for j in range(n)
                 if i != j and (min((j - i) % n, (i - j) % n) <= k // 2 or (k % 2 and (j - i) % n == n // 2))}
        return str(len(edges))
    if stage == "61.2.2":
        return str(len(list(itertools.product(range(v["left"]), range(v["right"])))))
    if stage == "61.2.3":  # the path on n vertices is a tree
        return str(len(list(itertools.pairwise(range(v["vertices"])))))
    if stage == "61.5":
        return str(sympy.catalan(v["n"]))
    if stage == "61.6":
        return str(sympy.Mod(sympy.catalan(v["n"]), v["m"]))
    if stage == "62.1":
        k, c = map(int, re.search(r"(-?\d+)x=(-?\d+)", q).groups())
        return str(sympy.solve(sympy.Eq(k * x, c), x)[0] ** 2)
    if stage == "62.2.2":
        return str(sympy.Mod(v["a"], v["m"]) ** 2)
    if stage == "62.2.3":
        return str(sympy.catalan(sympy.Mod(v["a"], v["m"])))
    if stage == "62.3":
        return str(p["A"].distance(p["B"]))
    if stage == "62.5":
        return str(sympy.Mod(v["a"] + v["b"], v["m"]))
    if stage == "59.4":  # every integer of the interval, the least value
        expr, lo, hi = re.search(r"f\(x\)=(.*?) on \[(-?\d+),(-?\d+)\]", q).groups()
        f = sympy.sympify(re.sub(r"(\d)x", r"\1*x", expr.replace("^", "**")))
        return str(min(f.subs(x, t) for t in range(int(lo), int(hi) + 1)))
    if stage == "60.2.2":  # the three values as unknowns of the odd symmetry of f − c at 0 and at k
        f0, fk, fmk = sympy.symbols("f0 fk fmk")
        c, val = v["c"], int(re.search(r"f\(k\)=(-?\d+)", q).group(1))
        sol = sympy.solve([f0 - c + (f0 - c), fmk - c + (fk - c), fk - val], [f0, fk, fmk])
        return str(sol[fmk] + sol[f0])
    if stage == "60.4":
        a, b = sympy.symbols("a b")
        pts = [(int(s), int(t)) for s, t in re.findall(r"f\((-?\d+)\)=(-?\d+)", q)]
        sol = sympy.solve([a * s + b - t for s, t in pts], [a, b])
        return f"{sol[a]},{sol[b]}"
    if stage == "61.2.4":  # the handshake parity, then Erdos-Gallai (not Havel-Hakimi) for a graph to count
        deg = sorted(sympy.sympify(re.search(r"deg=(\[.*?\])", q).group(1)), reverse=True)
        if sum(deg) % 2:
            return "none"
        assert all(sum(deg[:k]) <= k * (k - 1) + sum(min(d, k) for d in deg[k:]) for k in range(1, len(deg) + 1))
        return str(sum(deg) // 2)
    if stage == "61.3":
        n = v["n"]
        return f"{sympy.ceiling(sympy.Rational(n, 2))},{sympy.floor(sympy.Rational(n, 2))}"
    if stage in ("62.2.1", "62.2.4"):
        from sympy.ntheory.modular import crt

        (r1, m1), (r2, m2) = [(int(r), int(m)) for r, m in re.findall(r"x≡(\d+) \(mod (\d+)\)", q)]
        least = crt([m1, m2], [r1, r2])[0]
        return str(least ** 2 if stage == "62.2.1" else least * v["k"])
    raise KeyError(stage)


ORACLE = ["58.1", "58.2.4", "58.3", "58.4", "58.5", "59.1", "59.2.1", "59.2.2", "59.2.3", "59.2.4", "59.3", "59.4",
          "59.5", "59.7", "60.2.2", "60.3", "60.4", "61.1", "61.2.1", "61.2.2", "61.2.3", "61.2.4", "61.3", "61.5",
          "61.6", "62.1", "62.2.1", "62.2.2", "62.2.3", "62.2.4", "62.3", "62.5"]


def test_the_oracle_covers_every_record_lane(fam):
    assert sorted(ORACLE) == sorted(stage for stage, _ in fam.blocks)


@pytest.mark.parametrize("stage", ORACLE)
def test_each_lane_accepts_the_answer_the_other_route_computes(drawer, fam, stage):
    """On the first 40 draws of seeds 1-400, plus every draw of an outcome the first 40 miss, sympy's answer is the
    DSL answer, and the lane builds the same record for both."""
    (lane,) = [name for st, name in fam.blocks if st == stage]
    block = _lane(fam, stage, lane)
    checked, outcomes = 0, set()
    for seed in range(1, 401):
        dr = drawer.draw_lane(stage, lane, seed)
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
