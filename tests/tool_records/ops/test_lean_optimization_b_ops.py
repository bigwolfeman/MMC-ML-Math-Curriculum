"""W-OPT67: the Lean op lanes of bands 67-69 and the ops of `ops/lean_optimization_b.py`.

`fixtures/lean_optimization_b_pins.json` pins one real draw per (op line, lane) of the Lean lane blocks of
`band-67-70-optimization/constrained-discrete.md` and `numerical-sequential.md`: the first draw of seeds 1-400 that
the lane admits. Each pin holds the question, the guess, the record body, the theorems checked beside `t` and the
answer marks (`ignored/spec03/w-opt67/tools/mkpins.py` writes the file). The AFTER admission kernel-checks every
admitted body on the 3070.

The other tests pin what the ops compute:

- a value op refuses a guess that is not its value (`value_disagrees`);
- an op refuses an instance its statement does not describe (`op_arg_type`) before it writes a statement;
- the oracle: on real draws, the op accepts the DSL guess and sympy computes the same numbers by its own route
  (`sympy.solvers.simplex.lpmax`, `sympy.calculus.util.minimum`, `sympy.solve` of the stationarity equations,
  `sympy.diff`, `Matrix.eigenvals`, `Matrix.solve`, a brute-force coin count), so the op's arithmetic and sympy's
  agree.
"""
from __future__ import annotations

import itertools
import json
import re
from fractions import Fraction
from pathlib import Path

import pytest
import sympy
from sympy.calculus.util import minimum
from sympy.solvers.simplex import lpmax

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import lean_optimization_b  # noqa: F401  (the module under test)
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_optimization_b_pins.json").read_text())
FILES = ["band-67-70-optimization/constrained-discrete.md", "band-67-70-optimization/numerical-sequential.md"]
MINE = sorted(n for n, o in LL.LEAN_OPS.items() if o.build.__module__.endswith("lean_optimization_b"))
REUSED = {"normal_equation_solution"}  # 69.4 (`ops/lean_linalg.py`, W-LA33)


@pytest.fixture(scope="module")
def fam():
    return F.load_family([F.TRACES / f for f in FILES])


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
    return f"{p['stage']}-{p['lane']}-s{p['seed']}"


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


def test_the_pins_cover_every_op_line(fam):
    lines = {(b.header["stage"], b.header["lane"], o.text) for by in fam.blocks.values() for b in by.values()
             if b.get("tool") == "lean" for o in b.op_lines}
    pinned = {(p["stage"], _lane(fam, p["stage"], p["lane"]).header["lane"], p["op_line"]) for p in PINS}
    assert pinned == lines


def test_the_module_registers_every_op_a_pin_uses():
    used = {re.match(r"(?:.* => )?(\w+)\(", p["op_line"]).group(1) for p in PINS}
    assert used == set(MINE) | REUSED


def test_no_statement_writes_a_double_sign():
    """N-38 in Lean: a negative question number substituted after `-` or `+` is parenthesized (`x - (-4)`)."""
    for p in PINS:
        stmt = p["body"].split(":= by", 1)[0]
        assert not re.search(r"[-+] -\d", stmt), (p["stage"], p["seed"], stmt)


def test_no_proof_line_subtracts_a_negative_value():
    """N-38 in a proof: a value the op computes is written `x - y + 4`, never `x - y - (-4)` (`_minus`). The
    statement keeps the question's own substitution `(w - (-1))` (y = −1), and a proof line that restates the
    statement's function keeps it too (69.2 `+ (-1) * x`), so only a subtraction of a negative is refused."""
    for p in PINS:
        proof = p["body"].split(":= by", 1)[1]
        assert not re.search(r"- \(-", proof), (p["stage"], p["seed"], proof)


# ---------------------------------------------------------------- refusals of a wrong guess

def _bump(num: str) -> str:
    v = Fraction(num.replace("−", "-")) + 1
    text = str(abs(v.numerator)) + ("" if v.denominator == 1 else f"/{v.denominator}")
    return ("−" if v < 0 else "") + text


def _wrong(guess: str, which: int = -1) -> str:
    """The guess with one number raised by one (the last by default; `which=0` the first, the value)."""
    m = list(re.finditer(r"(?<![\w_])−?\d+(?:/\d+)?", guess))[which]  # not the 1 of a label `x_1=`
    return guess[:m.start()] + _bump(m.group()) + guess[m.end():]


@pytest.mark.parametrize("pin", PINS, ids=_id)
@pytest.mark.parametrize("which", [0, -1])
def test_an_op_refuses_a_guess_that_is_not_its_value(fam, pin, which):
    """Both the value (the first number) and the last number of the point are checked."""
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_wrong(pin["guess"], which))
    assert exc.value.code == "value_disagrees", exc.value.detail


@pytest.mark.parametrize("pin", [p for p in PINS if " at " in p["guess"]], ids=_id)
def test_an_argset_op_refuses_a_second_point(fam, pin):
    """The optimal set is a hole: a guess that adds a point is refused, so the set cannot be padded."""
    guess = pin["guess"]
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=guess + ",(0,0)" if "(" in guess else guess + ",0")
    assert exc.value.code in {"value_disagrees", "guess_unreadable", "unbound_template", "read_error"}, exc.value


# ---------------------------------------------------------------- refusals of an instance

def _build(op, question, refs, value=()):
    atoms = T.transcribe(question)
    args = [atoms.ref(r) for r in refs]
    return LL.LEAN_OPS[op].build(args, [LL.Lit(v) for v in value])


@pytest.mark.parametrize("op,question,refs,value,match", [
    # 67.2: an inactive bound (t ≥ b) is the other lane; lo = 0 is not the op's shape
    ("shifted_square_min_ray", "Data: min (x-7)^2, x>=3.", ("n1", "n2", "n3"), ("0", "{7}"), "active"),
    ("square_min_box", "Data: min x^2, 0<=x<=4.", ("n1", "n2", "n3"), ("0", "{0}"), "right of 0"),
    # 67.3: a tie of the coefficients leaves a segment
    ("lp_polygon_max", "max 3x+3y, x>=0,y>=0,x+y<=4,x<=2.", ("n1", "n2", "n3", "n4", "n5", "n6"),
     ("12", "{(2, 2)}"), "c₁ = c₂|tie|segment"),
    # 67.4: a dual point that is not dual feasible bounds nothing
    ("lp_dual_bound", "max 3x+2y, x+y<=2, x<=1, x,y>=0; dual u=1,v=0.", ("n1", "n2", "n3", "n4", "n5", "n6", "n7"),
     ("2",), "feasible"),
    # 69.1: a concave square or a negative step
    ("gd_step_ii", "f=a(x−h)²; a=0; h=4; x_0=6; eta=1.", ("n1", "n2", "n3", "n4", "n5"), ("6",), "convex"),
    # 69.2: f″(x₀) = 0 leaves the Newton step undefined
    ("newton_step_i", "f=ax³+px²+qx; a=1; p=−3; q=−4; x_0=1.", ("n1", "n2", "n3", "n4", "n5"), ("0",), "not defined"),
    # 69.3: a matrix that is not symmetric; κ of a singular H; a repeated eigenvalue (κ = 1 is the none lane)
    ("condition_number", "data H=[[4,1],[0,8]].", ("d1",), ("2",), "not symmetric"),
    ("condition_number", "data H=[[4,4],[4,4]].", ("d1",), ("2",), "not both positive"),
    ("condition_number", "data H=[[2,0],[0,2]].", ("d1",), ("1",), "two distinct rational"),
    # 69.6: λ = 0 leaves w* = y, a copy
    ("ridge_argmin", "L=(w−y)²+lambda·w²; y=4; lambda=0.", ("n1", "n2"), ("4",), "not positive"),
    ("soft_threshold_argmin", "L=1/2(w−z)²+lambda·|w|; z=4; lambda=0.", ("n1", "n2", "n3", "n4"), ("4",),
     "not positive"),
])
def test_an_op_refuses_an_instance_its_statement_does_not_describe(op, question, refs, value, match):
    with pytest.raises(LL.LeanOpError, match=match) as exc:
        _build(op, question, refs, value)
    assert exc.value.code == "op_arg_type", exc.value


# ---------------------------------------------------------------- the oracle: sympy by another route

x, y, w = sympy.symbols("x y w", real=True)


def _nums(text: str) -> list:
    return [Fraction(t.replace("−", "-")) for t in re.findall(r"(?<![\w_])[−-]?\d+(?:/\d+)?", text)]


def _point_min(f, cons, mode="min"):
    """(value, point) of a smooth f of (x, y) on cons by KKT: the stationary points of f on each active set."""
    best = None
    for k in range(len(cons) + 1):
        for active in itertools.combinations(cons, k):
            mus = sympy.symbols(f"m0:{k}")
            lag = f - sum(m * (c.lhs - c.rhs) for m, c in zip(mus, active))
            eqs = [sympy.diff(lag, v) for v in (x, y)] + [c.lhs - c.rhs for c in active]
            for sol in sympy.solve(eqs, [x, y, *mus], dict=True):
                pt = (sol.get(x), sol.get(y))
                if None in pt or not all(c.subs({x: pt[0], y: pt[1]}) for c in cons):
                    continue
                val = f.subs({x: pt[0], y: pt[1]})
                if best is None or (val < best[0] if mode == "min" else val > best[0]):
                    best = (val, pt)
    return [best[0], *best[1]]


def _r(t: str) -> sympy.Rational:
    return sympy.Rational(t.replace("−", "-"))


def _grab(rx: str, q: str) -> list:
    """The captures of rx in the question, as sympy rationals."""
    return [_r(t) for t in re.search(rx, q).groups()]


def _sympy_numbers(stage: str, lane: str, q: str) -> list:
    if stage == "67.1" and lane == "line_quadratic_min":
        (s,) = _grab(r"x\+y=(\d+)", q)
        return _point_min(x ** 2 + y ** 2, [sympy.Eq(x + y, s)])
    if stage == "67.1":
        (s,) = _grab(r"x\+y=(\d+)", q)
        return _point_min(x * y, [sympy.Eq(x + y, s)], "max")
    if stage == "67.2":
        if lane == "active_lower_bound":
            t, b = _grab(r"min \(x-(\d+)\)\^2, x>=(\d+)", q)
            f, dom = (x - t) ** 2, sympy.Interval(b, sympy.oo)
        else:
            lo, hi = _grab(r"min x\^2, (\d+)<=x<=(\d+)", q)
            f, dom = x ** 2, sympy.Interval(lo, hi)
        m = minimum(f, x, dom)
        (pt,) = sympy.solveset(sympy.Eq(f, m), x, dom)
        return [m, pt]
    if stage == "67.3":
        c1, c2, s, t = _grab(r"max (\d+)x\+(\d+)y, x>=0,y>=0,x\+y<=(\d+),x<=(\d+)", q)
        val, sol = lpmax(c1 * x + c2 * y, [x >= 0, y >= 0, x + y <= s, x <= t])
        return [val, sol[x], sol[y]]
    if stage == "67.4":
        c1, c2, s, t, u, v = _grab(r"max (\d+)x\+(\d+)y, x\+y<=(\d+), x<=(\d+), x,y>=0; dual u=(\d+),v=(\d+)", q)
        primal, _ = lpmax(c1 * x + c2 * y, [x + y <= s, x <= t, x >= 0, y >= 0])
        assert primal <= s * u + t * v  # weak duality: the bound bounds the primal optimum sympy computes
        return [s * u + t * v]
    if stage == "67.5":
        c1, c2, a, b = _grab(r"max (\d+)x\+(\d+)y, x<=(\d+),y<=(\d+)", q)
        val, _ = lpmax(c1 * x + c2 * y, [x <= a, y <= b])
        return [val]
    if stage == "67.6" and lane == "quadratic_kkt_assembly":
        a, b, s = _grab(r"min \(x-(\d+)\)\^2\+\(y-(\d+)\)\^2, x\+y>=(\d+)", q)
        return _point_min((x - a) ** 2 + (y - b) ** 2, [x + y >= s])
    if stage == "67.6":
        (s,) = _grab(r"x\+y=(\d+)", q)
        return _point_min(x ** 2 + y ** 2, [sympy.Eq(x + y, s), x >= 0, y >= 0])
    if stage == "68.1":
        (amount,) = (int(v) for v in _grab(r"amount (\d+)", q))
        return [min(a + b + c for a in range(amount + 1) for b in range(amount // 5 + 1) for c in range(amount // 10 + 1)
                    if a + 5 * b + 10 * c == amount)]
    if stage == "69.1":
        a, h, x0, eta = _grab(r"a=(\d+(?:/\d+)?); h=([−-]?\d+); x_0=([−-]?\d+); eta=(\d+(?:/\d+)?)", q)
        xs = sympy.Symbol("x")
        return [x0 - eta * sympy.diff(a * (xs - h) ** 2, xs).subs(xs, x0)]
    if stage == "69.2":
        m = re.search(r"a=(\d+); p=([−-]?\d+); q=([−-]?\d+); x_0=([−-]?\d+(?:/\d+)?)", q)
        a, p, qq, x0 = (sympy.Rational(t.replace("−", "-")) for t in m.groups())
        xs = sympy.Symbol("x")
        f = a * xs ** 3 + p * xs ** 2 + qq * xs
        return [x0 - sympy.diff(f, xs).subs(xs, x0) / sympy.diff(f, xs, 2).subs(xs, x0)]
    if stage == "69.3":
        h = sympy.Matrix(sympy.sympify(re.search(r"H=(\[\[.*?\]\])", q).group(1).replace("−", "-")))
        ev = sorted(h.eigenvals())
        return [ev[-1] / ev[0]]
    if stage == "69.4":
        aa = re.search(r"A=\(([^)]*)\); b=\(([^)]*)\)", q)
        av = sympy.Matrix([sympy.Rational(t.replace("−", "-")) for t in aa.group(1).split(",")])
        bv = sympy.Matrix([sympy.Rational(t.replace("−", "-")) for t in aa.group(2).split(",")])
        return [(av.T * av).solve(av.T * bv)[0]]
    if stage == "69.6" and lane == "stage69_regularization":
        m = re.search(r"y=([−-]?\d+); lambda=(\d+)", q)
        yy, lam = (sympy.Rational(t.replace("−", "-")) for t in m.groups())
        (ws,) = sympy.solve(sympy.diff((w - yy) ** 2 + lam * w ** 2, w), w)
        return [ws]
    if stage == "69.6":
        m = re.search(r"z=([−-]?\d+); lambda=(\d+)", q)
        z, lam = (sympy.Rational(t.replace("−", "-")) for t in m.groups())
        loss = sympy.Rational(1, 2) * (w - z) ** 2 + lam * sympy.Abs(w)
        cands = [m_ for dom in (sympy.Interval(0, sympy.oo), sympy.Interval(-sympy.oo, 0))
                 for m_ in [minimum(loss, w, dom)]]
        best = min(cands)
        pts = set()
        for dom in (sympy.Interval(0, sympy.oo), sympy.Interval(-sympy.oo, 0)):
            pts |= set(sympy.solveset(sympy.Eq(loss, best), w, dom))
        (pt,) = pts
        return [pt]
    raise KeyError(stage)


ORACLE = sorted({(p["stage"], p["lane"]) for p in PINS})


@pytest.mark.parametrize("stage,lane", ORACLE)
def test_each_op_accepts_the_value_sympy_computes(drawer, fam, stage, lane):
    """On the first 25 admitted draws of seeds 1-400, the op accepts the DSL guess (it raises `value_disagrees`
    otherwise) and the guess's numbers are sympy's."""
    block = _lane(fam, stage, lane)
    checked = 0
    for seed in range(1, 401):
        dr = drawer.draw_lane(stage, lane, seed)
        if dr is None or A.predicate_hit(block, dr) is not None:
            continue
        E.emit(block, dr.question, E.guess_of(dr.answer), LS.DrawKey(stage, lane, seed))
        want = [Fraction(str(sympy.nsimplify(v))) for v in _sympy_numbers(stage, lane, dr.question)]
        assert _nums(dr.answer) == want, (stage, lane, seed, dr.question, dr.answer, want)
        checked += 1
        if checked == 25:
            break
    assert checked >= 10, checked
