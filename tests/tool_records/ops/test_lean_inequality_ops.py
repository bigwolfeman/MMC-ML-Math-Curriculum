"""W-I13 (2026-10-08): the Lean ops of 13.9-13.13, 13.15 and 14.9-14.15 (`ops/lean_inequality.py`).

`fixtures/lean_inequality_pins.json` holds one admitted-path draw per (stage, op line, outcome) of the two family
files (`band-13-inequalities/inequality-expansion.md`, `band-14-functional-equations/functional-equation-expansion.md`),
seeds 1-400 at a5a25a8: the body and the theorems checked beside `t`, each kernel-checked on the 3070 with no
warning inside `t` (`ignored/spec03/w-i13/samples/`). The pin test holds the op path to those bytes.

The oracle tests draw instances of every question template with seeded random numbers and compare the op with
a route that is not the op's: sympy's `minimum` for 13.9, sympy substitution for the evaluations, a search over
the table for 14.10, unit steps from 0 for 14.12/14.14, sympy's `log` for 14.13, and a plain loop for 14.15.
Each instance also checks that the op refuses the oracle's value plus one, so a false statement never reaches the
kernel. The refusal tests feed each span check an instance it must refuse.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

import pytest
import sympy

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.family import TRACES, load_family
from olympiad_data.tool_records.ops import lean as LL

PIN_FILE = Path(__file__).parent / "fixtures" / "lean_inequality_pins.json"
PINS = json.loads(PIN_FILE.read_text())
FILES = [TRACES / "band-13-inequalities/inequality-expansion.md",
         TRACES / "band-14-functional-equations/functional-equation-expansion.md"]
FAM = load_family(FILES)
STAGES = ["13.9", "13.10", "13.11", "13.12", "13.13", "13.15", "14.9", "14.10", "14.11", "14.12", "14.13", "14.14",
          "14.15"]
N = 60  # instances per template


def _lane(stage: str):
    lane = "edge" if stage.startswith("13.") else "domain"
    return FAM.blocks[(stage, lane)]["lean"]


def _compile(stage: str, question: str, guess: str):
    return LL.compile_lean_lane(_lane(stage), question, guess)


def _code(stage: str, question: str, guess: str) -> str:
    with pytest.raises(LL.LeanOpError) as exc:
        _compile(stage, question, guess)
    return exc.value.code


def _num(v) -> str:
    """A DSL answer: an integer, or a fraction `p/q`."""
    v = sympy.Rational(v)
    return str(v.p) if v.q == 1 else f"{v.p}/{v.q}"


# ---------------------------------------------------------------- the pinned records

@pytest.mark.parametrize("pin", PINS, ids=[f"{p['stage']}-l{p['op_line']}-{p['outcome']}-s{p['seed']}" for p in PINS])
def test_every_op_line_writes_its_kernel_checked_record(pin):
    block = FAM.blocks[(pin["stage"], pin["lane"])]["lean"]
    em = E.emit(block, pin["question"], pin["answer"], LS.DrawKey(pin["stage"], pin["lane"], pin["seed"], False))
    extra, names = E.lean_op_theorems(em.lean_op)
    assert (em.body, extra, list(names), em.outcome) == (pin["body"], pin["theorems"], pin["names"], pin["outcome"])


def test_the_pins_cover_every_op_line_and_outcome_of_both_families():
    have = {(p["stage"], p["op_line"], p["outcome"]) for p in PINS}
    want = set()
    for stage in STAGES:
        lane = _lane(stage)
        outcomes = [LS.VALUE_OUTCOME] + sorted(lane.label_outcomes())
        want |= {(stage, i, o) for i in range(len(lane.op_lines)) for o in outcomes}
    assert have == want


def test_every_op_of_the_module_has_a_pin():
    from olympiad_data.tool_records.ops import lean_inequality as M

    ops = {name for name, op in LL.LEAN_OPS.items() if op.build.__module__ == M.__name__}
    pinned = set()
    for p in PINS:
        line = _lane(p["stage"]).op_lines[p["op_line"]]
        pinned.add(line.call[1])
    assert ops == pinned


# ---------------------------------------------------------------- oracles by another route, per template

def _amgm_reciprocal(rng):
    a, m = rng.randint(2, 9), rng.randint(1, 12)
    k = a * m * m
    t = rng.choice(["Use weighted AM-GM to minimize ${a}x + {k}/x$ for positive $x$.",
                    "For $x>0$, find the minimum of ${a}x + {k}/x$.",
                    "Minimize the weighted sum ${a}x + {k}/x$ ($x>0$).",
                    "Find the sharp lower bound of ${a}x + {k}/x$ over $x>0$."])
    x = sympy.Symbol("x", positive=True)
    want = sympy.calculus.util.minimum(a * x + sympy.Integer(k) / x, x, sympy.Interval.open(0, sympy.oo))
    return t.format(a=a, k=k), want


def _amgm_product(rng):
    a, m = rng.randint(2, 9), rng.randint(1, 12)
    p = a * m * m
    t = rng.choice(["For positive $x,y$ with product ${p}$, minimize ${a}x+y$.",
                    "Minimize ${a}x+y$ subject to $x,y>0$ and $xy={p}$.",
                    "For $x,y>0$ with $xy={p}$, find the minimum of ${a}x+y$.",
                    "Find the sharp lower bound of ${a}x+y$ under the constraint $xy={p}$ ($x,y>0$)."])
    x = sympy.Symbol("x", positive=True)
    want = sympy.calculus.util.minimum(a * x + sympy.Integer(p) / x, x, sympy.Interval.open(0, sympy.oo))
    return t.format(a=a, p=p), want


def _cauchy(rng):
    a, b, x, y = (rng.randint(1, 9) for _ in range(4))
    vals = f"$a={a}$, $b={b}$, $x={x}$, $y={y}$"
    e = "$(a^2/x+b^2/y)(x+y)-(a+b)^2$"
    t = rng.choice([f"Compute the Cauchy-Schwarz slack {e} at {vals}.", f"For $x,y>0$ with {vals}, find {e}.",
                    f"For {vals} ($x,y>0$), compute the Cauchy gap {e}.", f"With {vals}, evaluate {e}."])
    A, B, X, Y = sympy.symbols("a b x y")
    want = ((A ** 2 / X + B ** 2 / Y) * (X + Y) - (A + B) ** 2).subs({A: a, B: b, X: x, Y: y})
    return t, want


def _jensen(rng):
    p, q = rng.randint(-9, 19), rng.randint(-9, 19)
    t = rng.choice(["For the convex $f(x)=x^2$ with $p={p}$, $q={q}$, compute the Jensen gap $(f(p)+f(q))/2-f((p+q)/2)$.",
                    "For $f(x)=x^2$, $p={p}$, $q={q}$, find $(f(p)+f(q))/2-f((p+q)/2)$.",
                    "With $f(x)=x^2$, $p={p}$, $q={q}$, evaluate $(f(p)+f(q))/2-f((p+q)/2)$.",
                    "Compute the midpoint-convexity gap of $f(x)=x^2$ at $p={p}$, $q={q}$."])
    f = sympy.Lambda(sympy.Symbol("x"), sympy.Symbol("x") ** 2)
    want = (f(p) + f(q)) / sympy.Integer(2) - f(sympy.Rational(p + q, 2))
    return t.format(p=p, q=q), want


def _schur(rng):
    x, y, z = (rng.randint(0, 9) for _ in range(3))
    e = "x(x-y)(x-z)+y(y-x)(y-z)+z(z-x)(z-y)"
    t = rng.choice([f"Find $S = {e}$ when $(x,y,z)=({x},{y},{z})$.", f"For $(x,y,z)=({x},{y},{z})$, compute $S = {e}$.",
                    f"Let $S = {e}$. Compute $S$ at $(x,y,z)=({x},{y},{z})$.",
                    f"Evaluate the Schur expression ${e}$ at $({x},{y},{z})$."])
    X, Y, Z = sympy.symbols("x y z")
    want = sympy.sympify("x*(x-y)*(x-z)+y*(y-x)*(y-z)+z*(z-x)*(z-y)").subs({X: x, Y: y, Z: z})
    return t, want


def _sos(rng):
    a, b, c = (rng.randint(0, 9) for _ in range(3))
    e = "q = a^2+b^2+c^2-ab-bc-ca"
    t = rng.choice([f"Find ${e}$ when $(a,b,c)=({a},{b},{c})$.", f"For $(a,b,c)=({a},{b},{c})$, evaluate ${e}$.",
                    f"Let ${e}$. Using its sum-of-squares form, compute $q$ at $(a,b,c)=({a},{b},{c})$.",
                    f"Compute ${e}$ at $(a,b,c)=({a},{b},{c})$ via its SOS form."])
    want = sympy.Rational((a - b) ** 2 + (b - c) ** 2 + (c - a) ** 2, 2)
    return t, want


def _slack(rng):
    x = rng.randint(1, 20)
    y = x + 2 * rng.randint(0, 8)
    b = "$xy \\le (x+y)^2/4$"
    t = rng.choice([f"Audit the bound {b} at $(x,y)=({x},{y})$: compute the slack.",
                    f"How far is $(x,y)=({x},{y})$ from equality in {b}? Give the slack.",
                    f"For $(x,y)=({x},{y})$, find the slack in {b}.", f"Compute the slack of {b} at $(x,y)=({x},{y})$."])
    X, Y = sympy.symbols("x y")
    want = ((X + Y) ** 2 / 4 - X * Y).subs({X: x, Y: y})
    return t, want


def _shift(rng):
    c, b, q = rng.randint(2, 9), rng.choice([i for i in range(-9, 10) if i]), rng.choice([i for i in range(-12, 13) if i])
    t = rng.choice(["Use the substitution law $f(x+y)=f(x)+{c}y$ with $f(0)={b}$ to evaluate $f({q})$.",
                    "Given $f(x+y)=f(x)+{c}y$ and $f(0)={b}$, find $f({q})$.",
                    "$f(x+y)=f(x)+{c}y$ for all reals, and $f(0)={b}$. Find $f({q})$.",
                    "A function satisfies $f(x+y)=f(x)+{c}y$ with $f(0)={b}$. Compute $f({q})$."])
    # another route: an affine f = α x + β that meets the law for all x, y and the base, solved by sympy
    al, be, x, y = sympy.symbols("alpha beta x y")
    sol = sympy.solve([sympy.expand(al * (x + y) + be - (al * x + be) - c * y).coeff(y), be - b], [al, be], dict=True)[0]
    return t.format(c=c, b=b, q=q), sol[al] * q + sol[be]


def _survivor(rng):
    s, c, q = (rng.choice([i for i in range(-9, 10) if i]) for _ in range(3))
    t = rng.choice(["Only one of $f(x)={s}x$, $f(x)={c}$ is additive. Evaluate that survivor at ${q}$.",
                    "Test $f(x)={s}x$ and $f(x)={c}$ against $f(x+y)=f(x)+f(y)$; evaluate the one that passes at ${q}$.",
                    "Which of $f(x)={s}x$, $f(x)={c}$ satisfies $f(x+y)=f(x)+f(y)$? Evaluate the survivor at ${q}$."])
    x, y = sympy.symbols("x y")
    cands = [sympy.Lambda(x, s * x), sympy.Lambda(x, sympy.Integer(c))]
    additive = [g for g in cands if sympy.expand(g(x + y) - g(x) - g(y)) == 0]
    assert len(additive) == 1
    return t.format(s=s, c=c, q=q), additive[0](q)


def _unit_value(n: int, b: int) -> int:
    """f(n) from f(0) = b and f(x+1) = f(x) + 1, one unit step at a time."""
    v, k = b, 0
    while k < n:
        v, k = v + 1, k + 1
    while k > n:
        v, k = v - 1, k - 1
    return v


def _iterate(rng):
    b, q = rng.choice([i for i in range(-9, 10) if i]), rng.randint(-9, 9)
    t = rng.choice(["$f(x+1)=f(x)+1$ and $f(0)={b}$. Evaluate $f(f(f({q})))$.",
                    "Iterate $f$ three times on ${q}$ where $f(x+1)=f(x)+1$ and $f(0)={b}$.",
                    "Given $f(x+1)=f(x)+1$ with $f(0)={b}$, compute $f(f(f({q})))$."])
    return t.format(b=b, q=q), _unit_value(_unit_value(_unit_value(q, b), b), b)


def _force(rng):
    b, q = rng.choice([i for i in range(-9, 10) if i]), rng.randint(1, 9)
    t = rng.choice(["$f(x+1)=f(x)+1$ and $f(0)={b}$. Show each value is forced and find $f({q})$.",
                    "Use the base $f(0)={b}$ and $f(x+1)=f(x)+1$ to force $f({q})$.",
                    "Given $f(x+1)=f(x)+1$ with $f(0)={b}$, force each value and find $f({q})$."])
    return t.format(b=b, q=q), _unit_value(q, b)


def _log_rule(rng):
    a, q = rng.choice([i for i in range(-9, 10) if i]), rng.choice([4, 8, 16, 0, -2, -4, -8])
    t = rng.choice(["$f:(0,\\infty)\\to R$ satisfies $f(xy)=f(x)+f(y)$ and $f(2)={a}$. Find $f({q})$.",
                    "For $f:(0,\\infty)\\to R$ with $f(xy)=f(x)+f(y)$ and $f(2)={a}$, evaluate $f({q})$.",
                    "Given $f(xy)=f(x)+f(y)$ on the positive reals and $f(2)={a}$, find $f({q})$."])
    want = "undefined" if q <= 0 else sympy.simplify(a * sympy.log(q, 2))
    return t.format(a=a, q=q), want


def _parity(rng):
    q = rng.randint(2, 999)
    t = rng.choice(["$f:Z\\to Z$ has $f(n)=n/2$ for even $n$ and $f(n)=3n+1$ for odd $n$. Evaluate $f(f({q}))$.",
                    "With $f(n)=n/2$ (even $n$) and $f(n)=3n+1$ (odd $n$), compute $f(f({q}))$.",
                    "For the piecewise $f(n)=n/2$ or $3n+1$ by parity, evaluate $f(f({q}))$."])
    v = q
    for _ in range(2):
        v = v // 2 if v % 2 == 0 else 3 * v + 1
    return t.format(q=q), v


def _table(rng):
    vals = [rng.randint(0, 2) for _ in range(3)]
    c = rng.randint(0, 2)
    tab = ", ".join(f"f({i})={v}" for i, v in enumerate(vals))
    t = rng.choice([f"$f:\\{{0,1,2\\}}\\to\\{{0,1,2\\}}$ is given by {tab}. Find $t$ with $f(t)={c}$.",
                    f"For $f:\\{{0,1,2\\}}\\to\\{{0,1,2\\}}$ with {tab}, find $t$ such that $f(t)={c}$.",
                    f"Given {tab}, determine $t$ with $f(t)={c}$ (or state none exists).",
                    f"Solve $f(t)={c}$ for the finite map {tab}."])
    hits = [i for i in range(3) if vals[i] == c]
    return t, (hits[0] if len(hits) == 1 else "no preimage" if not hits else None)


ORACLES = {"13.9": [_amgm_reciprocal, _amgm_product], "13.10": [_cauchy], "13.11": [_jensen], "13.12": [_schur],
           "13.13": [_sos], "13.15": [_slack], "14.9": [_shift], "14.10": [_table], "14.11": [_survivor],
           "14.12": [_iterate], "14.13": [_log_rule], "14.14": [_force], "14.15": [_parity]}


@pytest.mark.parametrize("stage", STAGES)
def test_every_op_takes_the_oracles_value_and_refuses_another(stage):
    rng = random.Random(f"w-i13-{stage}")
    seen = undecided = 0
    for make in ORACLES[stage]:
        for _ in range(N):
            question, want = make(rng)
            if want is None:  # 14.10: two inputs reach the value, so the question has two answers
                assert _code(stage, question, "0") == "verdict_undecided"
                undecided += 1
                continue
            if isinstance(want, str):  # a label outcome
                filled, _typing, lean = _compile(stage, question, want)
                assert filled.outcome == want and not filled.holes
                other = "0" if stage == "14.10" else "1"
                assert _code(stage, question, other) == "verdict_disagrees", question
                seen += 1
                continue
            filled, _typing, lean = _compile(stage, question, _num(want))
            assert filled.outcome == LS.VALUE_OUTCOME, question
            assert _code(stage, question, _num(want + 1)) in ("value_disagrees", "verdict_disagrees"), question
            seen += 1
    assert seen + undecided == N * len(ORACLES[stage]) and seen > undecided


# ---------------------------------------------------------------- each span check refuses what it must

@pytest.mark.parametrize("stage, question, guess, code", [
    # 13.9: an irrational equality point (k/a = 2), a non-AM-GM objective, a product of other letters
    ("13.9", "For $x>0$, find the minimum of $2x + 4/x$.", "6", "op_arg_type"),
    ("13.9", "For $x>0$, find the minimum of $2x^2 + 8/x$.", "6", "op_arg_type"),
    ("13.9", "For $x,y>0$ with $xz=18$, find the minimum of $2x+y$.", "12", "op_arg_type"),
    ("13.9", "Minimize $2x+y$ subject to $x,y>0$ and $xz=18$.", "12", "op_arg_type"),
    # 13.10: a stated value for a letter the expression does not use
    ("13.10", "With $a=2$, $b=2$, $x=4$, $z=2$, evaluate $(a^2/x+b^2/y)(x+y)-(a+b)^2$.", "2", "op_arg_type"),
    # 13.10: a stated value the expression does not use (y), its value otherwise right
    ("13.10", "Compute the Cauchy-Schwarz slack $(a^2/x+b^2/x)(x+x)-(a+b)^2$ at $a=2$, $b=6$, $x=4$, $y=6$.", "16",
     "op_arg_type"),
    # 13.10: one stated value too many (the op line reads the fifth span as the expression, a number)
    ("13.10", "With $a=2$, $b=2$, $x=4$, $y=2$, $z=5$, evaluate $(a^2/x+b^2/y)(x+y)-(a+b)^2$.", "5", "op_arg_type"),
    # 13.11: a stated gap that is not the definition
    ("13.11", "For $f(x)=x^2$, $p=-5$, $q=7$, find $(f(p)+f(q))/2-f((p+q)/3)$.", "36", "op_arg_type"),
    # 13.12: a bare tuple whose letters are not in alphabetical order of first use
    ("13.12", "Evaluate the Schur expression $z(z-x)(z-y)+x(x-y)(x-z)+y(y-x)(y-z)$ at $(7,3,4)$.", "84", "op_arg_type"),
    # 13.12: an integer polynomial evaluated by the rational op is refused (and the reverse)
    ("13.10", "With $a=2$, $b=2$, $x=4$, $y=2$, evaluate $(a^2+b^2)(x+y)-(a+b)^2$.", "32", "op_arg_type"),
    # 14.9: the base is not at 0; the law is Cauchy's
    ("14.9", "Given $f(x+y)=f(x)+7y$ and $f(1)=-4$, find $f(12)$.", "73", "op_arg_type"),
    ("14.9", "Given $f(x+y)=f(x)+f(y)$ and $f(0)=-4$, find $f(12)$.", "80", "op_arg_type"),
    ("14.9", "Given $f(x+y)=f(y)+7y$ and $f(0)=-4$, find $f(12)$.", "80", "op_arg_type"),
    # 14.10: a stated codomain that misses a table value
    ("14.10", "For $f:\\{0,1,2\\}\\to\\{0,1,5\\}$ with f(0)=0, f(1)=2, f(2)=2, find $t$ such that $f(t)=1$.",
     "no preimage", "op_arg_type"),
    # 14.11: the zero candidate is additive too; a stated law that is not Cauchy's
    ("14.11", "Only one of $f(x)=0x$, $f(x)=-5$ is additive. Evaluate that survivor at $-6$.", "0", "op_arg_type"),
    ("14.11", "Which of $f(x)=6x$, $f(x)=3$ satisfies $f(x+y)=f(x)+2f(y)$? Evaluate the survivor at $-5$.", "-30",
     "op_arg_type"),
    # 14.12: a shift by 2
    ("14.12", "$f(x+1)=f(x)+2$ and $f(0)=-7$. Evaluate $f(f(f(-1)))$.", "-22", "op_arg_type"),
    # 14.13: a base point 1; a positive query that is no power of 2
    ("14.13", "Given $f(xy)=f(x)+f(y)$ on the positive reals and $f(1)=5$, find $f(4)$.", "10", "op_arg_type"),
    ("14.13", "Given $f(xy)=f(x)+f(y)$ on the positive reals and $f(2)=5$, find $f(6)$.", "15", "verdict_undecided"),
    # 14.15: the branches swapped
    ("14.15", "With $f(n)=3n+1$ (even $n$) and $f(n)=n/2$ (odd $n$), compute $f(f(68))$.", "17", "op_arg_type"),
])
def test_a_question_the_op_does_not_describe_is_refused(stage, question, guess, code):
    assert _code(stage, question, guess) == code


def test_the_13_9_where_is_templates_are_excluded_before_any_op():
    block = _lane("13.9")
    q = "For positive $x$, where is $2x + 72/x$ smallest and what is its value?"
    assert any(LS.compile_predicate(src)(q, "24") for src in block.list("exclude"))


def test_the_parity_map_uses_its_one_hypothesis_on_every_instance():
    """Two hypotheses, one per branch, leave the odd one unused when the start is a multiple of 4 (a kernel
    warning in the response). The op states one defining equation, which `subst` uses on every draw."""
    filled, _typing, _lean = _compile("14.15", "With $f(n)=n/2$ (even $n$) and $f(n)=3n+1$ (odd $n$), compute $f(f(68))$.", "17")
    assert "(h1 : f = fun n : ℤ => if Even n then n / 2 else 3 * n + 1)" in filled.body
    assert filled.body.endswith("  subst h1\n  decide +kernel")
