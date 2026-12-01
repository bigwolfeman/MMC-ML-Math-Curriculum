"""W-RC50: the Lean op lanes of bands 50-52 and the ops of `ops/lean_closure_c.py`.

`fixtures/lean_closure_c_pins.json` pins one real draw per (op line, outcome) of the Lean lane blocks of
`band-50-52-rounded-closure/rounded-closure-c.md`: the first draw of seeds 1-400 that the lane admits. Each pin holds
the question, the guess, the record body, the theorems checked beside `t` and the answer marks
(`ignored/spec03/w-rc50/tools/mkpins.py` writes the file). The AFTER admission kernel-checks every admitted body on
the 3070.

The other tests pin what the ops compute:

- a value op refuses a guess that is not its value (`value_disagrees`), and a verdict op refuses every other
  outcome (`verdict_disagrees`);
- an op refuses an instance its statement does not describe (`op_arg_type`) before it writes a statement;
- the oracle: on real draws, each lane accepts the answer `sympy` computes by another route, and the record is the
  record of the DSL guess.
"""
from __future__ import annotations

import json
import math
import re
from fractions import Fraction
from pathlib import Path

import pytest
import sympy
from sympy.ntheory.modular import solve_congruence
from sympy.solvers.diophantine.diophantine import diop_DN

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_closure_c_pins.json").read_text())
FILE = "band-50-52-rounded-closure/rounded-closure-c.md"
MINE = sorted(n for n, o in LL.LEAN_OPS.items() if o.build.__module__.endswith("lean_closure_c"))
# ops of other modules the lane blocks reuse (STYLE §5.6, one statement form per concept)
REUSED = {"multiplicity", "fermat_residue", "vieta_second_root", "pell_fundamental_solution", "pell_next"}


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
    """A number of a guess plus one, in the same notation (lowest terms, U+2212)."""
    v = Fraction(num.replace("−", "-")) + 1
    text = str(abs(v.numerator)) + ("" if v.denominator == 1 else f"/{v.denominator}")
    return ("−" if v < 0 else "") + text


def _wrong(guess: str) -> str | None:
    """The guess with its first number raised by one (`6` → `7`, `−4,approached` → `−3,approached`, `55;12` →
    `56;12`), or None for a label."""
    m = next(iter(re.finditer(r"−?\d+(?:/\d+)?", guess)), None)
    return None if m is None else guess[:m.start()] + _bump(m.group()) + guess[m.end():]


@pytest.mark.parametrize("pin", [p for p in PINS if _wrong(p["guess"]) is not None], ids=_id)
def test_an_op_refuses_a_guess_that_is_not_its_value(fam, pin):
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_wrong(pin["guess"]))
    assert exc.value.code == "value_disagrees", exc.value.detail


_OTHER = {  # stage -> guesses of the outcomes a draw of the stage can be (a value stands for the value outcome)
    "50.2.1": ("3", "undefined"), "51.1": ("3", "none"), "51.5.1": ("2;1", "undefined"), "52.3": ("1/2", "any"),
    "52.4": ("continuous", "removable", "jump"), "52.6.1": ("4", "diverges"),
}


def _flips(pin) -> list:
    """The guesses that name another outcome than the pin's."""
    if pin["stage"] == "52.5":
        g = pin["guess"]
        return [g.replace("attained", "approached") if "attained" in g else g.replace("approached", "attained")]
    mine = pin["guess"] if pin["outcome"] != LS.VALUE_OUTCOME else None
    return [g for g in _OTHER[pin["stage"]] if g != mine and not (mine is None and re.match(r"[\d−]", g))]


@pytest.mark.parametrize("pin", [p for p in PINS if p["stage"] in set(_OTHER) | {"52.5"}], ids=_id)
def test_a_verdict_op_refuses_every_other_outcome(fam, pin):
    flips = _flips(pin)
    assert flips
    for guess in flips:
        with pytest.raises(E.EmitError) as exc:
            _emit(fam, pin, guess=guess)
        assert exc.value.code == "verdict_disagrees", (guess, exc.value.detail)


@pytest.mark.parametrize("question,guess", [
    ("Give the integer roots, or none. Given x²−5x+6=0.", "2,4"),  # one root off
    ("Give the integer roots, or none. Given x²−5x+6=0.", "none"),  # roots exist
    ("Give the integer roots, or none. Given x²−5x+2=0.", "1,4"),  # no integer root
    ("Give the integer roots, or none. Given x²−4x+4=0.", "2,3"),  # the double root is one element
])
def test_the_root_set_op_refuses_a_set_that_is_not_the_roots(fam, question, guess):
    """51.3.2's pins start at a `none` draw, which the bump test cannot change; this checks the set comparison."""
    lane = _lane(fam, "51.3.2", "rounded_closure_51_3_2")
    with pytest.raises(E.EmitError) as exc:
        E.emit(lane, question, guess, LS.DrawKey("51.3.2", "rounded_closure_51_3_2", 1))
    assert exc.value.code == "value_disagrees", exc.value.detail


# ---------------------------------------------------------------- refusals of an instance

def _build(op, question, refs, outcome=None, value=()):
    atoms = T.transcribe(question)
    args = [atoms.ref(r) for r in refs]
    o = LL.LEAN_OPS[op]
    lits = [LL.Lit(v) for v in value]
    return o.build(args, outcome, lits) if outcome is not None else o.build(args, lits)


N9 = tuple(f"n{k}" for k in range(1, 10))


@pytest.mark.parametrize("op,question,refs,outcome,value,match", [
    # 50.1: the LTE premise fails (3 ∤ 5 − 3); the data line is another instance
    ("power_difference_multiplicity", "Compute v_3 of 5^2−3^2 by LTE. Use the stated data: p=3, a=5, b=3, n=2.", N9,
     None, ("1",), "LTE premise fails"),
    ("power_difference_multiplicity", "Compute v_3 of 5^2−2^2 by LTE. Use the stated data: p=3, a=5, b=2, n=3.", N9,
     None, ("1",), "not one instance"),
    # 50.2-50.2.4: a base that is not a unit; the data line restates another base
    ("multiplicative_order", "Multiplicative order of 4 modulo 6. Given a=4, n=6.", ("n1", "n2", "n3", "n4"), None,
     ("2",), "no order"),
    ("multiplicative_order", "Multiplicative order of 5 modulo 18. Given a=7, n=18.", ("n1", "n2", "n3", "n4"), None,
     ("6",), "not one instance"),
    ("multiplicative_order_or_undefined", "Order of 9 modulo 7 (guard coprimality). Given a=9, n=7.",
     ("n1", "n2", "n3", "n4"), LS.VALUE_OUTCOME, ("3",), "must have 0 ≤ a < n"),
    ("order_against_claim", "Give the true order of 6 modulo 7 (claim 3). Given a=6, n=7, claimed order=3.",
     ("n1", "n2", "n3", "n4", "n5", "n6"), None, ("2",), "not a period"),
    ("order_against_claim", "Give the true order of 9 modulo 7 (claim 6). Given a=9, n=7, claimed order=6.",
     ("n1", "n2", "n3", "n4", "n5", "n6"), None, ("3",), "must have 1 ≤ a < n"),
    ("zpowers_index", "Index of the subgroup generated by 4 modulo 6. Given a=4, n=6.", ("n1", "n2", "n3", "n4"), None,
     ("1",), "not a unit"),
    ("power_cycle_length", "Length of the power cycle of 2 modulo 4. Given a=2, n=4.", ("n1", "n2", "n3", "n4"), None,
     ("2",), "never return"),
    # 50.3: the gate the statement asserts fails
    ("coprime_power_residue", "Reduce 6^40 mod 9 by Euler. Given a=6, E=40, n=9.", ("n1", "n2", "n3", "n4", "n5", "n6"),
     None, ("0",), "must be 1"),
    # 50.6, 51.4: n = 0; a product of factors that are not coprime
    ("totient_value", "Compute φ of 0 from its factorization. Given n=0.", ("n1", "n2"), None, ("0",), "outside"),
    ("coprime_divisor_count", "Compute τ of the coprime product m·n. Given m=4, n=6 (coprime).", ("n1", "n2"), None,
     ("6",), "must be coprime"),
    # 51.1: a residue at least its modulus
    ("least_crt_or_none", "Smallest nonnegative simultaneous solution, or none. With x≡7 \\pmod{6}, x≡0 \\pmod{15}.",
     ("n1", "n2", "n3", "n4"), LS.VALUE_OUTCOME, ("15",), "residues"),
    # 51.2.x: a start pair that is not a < b descent; a map that is not ⌊x/2⌋; p not prime
    ("euclid_terminal_entry", "Run the Euclidean descent to termination; report the terminal first entry. Given "
     "start=(12,74), map=(a,b)→(b, a \\bmod b).", ("d1",), None, ("2",), "1 ≤ b < a"),
    ("euclid_step_count", "Count the division steps of the Euclidean descent. Given start=(74,12,3), "
     "map=(a,b)→(b, a \\bmod b).", ("d1",), None, ("2",), "not a pair"),
    ("halving_steps", "How many ⌊x/3⌋ steps reduce the start to 1? Given start=42, map=x→⌊x/3⌋.",
     ("n1", "n2", "n3", "n4"), None, ("3",), "⌊x/2⌋"),
    ("division_descent_depth", "How many times does x→x/4 apply before 4∤x? Given p=4, n=32, map=x→x/4 while 4∣x.",
     ("n1", "n2", "n3", "n4", "n5", "n6"), None, ("2",), "must be prime"),
    ("division_descent_depth", "How many times does x→x/2 apply before 3∤x? Given p=2, n=32, map=x→x/2 while 2∣x.",
     ("n1", "n2", "n3", "n4", "n5", "n6"), None, ("5",), "not one value"),
    # 51.3.x: r1 is not a root; P = 0 (the empty-set proof needs P ≥ 1)
    ("vieta_cofactor_root", "Find the other root by Vieta's product relation. Given x²−6x+8=0, one root r1=3.",
     ("n1", "n2", "n3", "n4"), None, ("2",), "not a nonzero root"),
    ("monic_integer_roots", "Give the integer roots, or none. Given x²−5x+0=0.", ("n1", "n2", "n3"), None, ("{0, 5}",),
     "must be ≥ 1"),
    ("monic_integer_roots", "Give the integer roots, or none. Given x²−5x+6=1.", ("n1", "n2", "n3"), None, ("∅",),
     "must write"),
    # 51.5.x: a pair that is not a Pell solution; the equation and the data line name two D
    ("pell_square_step", "Apply one Pell composition step to the fundamental solution. Given D=60, "
     "fundamental=(31,5).", ("n1", "d1"), None, ("1921", "248"), "not a positive solution"),
    ("pell_compose", "Advance the current Pell solution one recurrence step. Given D=60, seed=(31,4), "
     "current=(1921,249).", ("n1", "d1", "d2"), None, ("0", "0"), "not a positive solution"),
    ("pell_first_or_undefined", "Fundamental solution of x²−21y²=1, or undefined. Given D=24.", ("n1", "n2", "n3"),
     LS.VALUE_OUTCOME, ("55", "12"), "not one Pell"),
    # 52.1: ε is not 1/e
    ("least_epsilon_index", "Give the least N with |a_n−L| below ε for all n≥N. With a_n=2+3/(n+3), ε=2/4.",
     ("n1", "n2", "n3", "n4", "n5"), None, ("4",), "ε = 1/e"),
    ("least_epsilon_index", "Give the least N with |a_n−L| below ε for all n≥N. With a_n=2+1/(n+5), ε=1/2.",
     ("n1", "n2", "n3", "n4", "n5"), None, ("0",), "no threshold"),
    # 52.3: ε = 0
    ("linear_delta_or_any", "Give the largest δ forcing |f(x)−f(a)|<ε, or any. With f(x)=−5x, ε=0.", ("n1", "n2"),
     LS.VALUE_OUTCOME, ("0",), "must be positive"),
    # 52.5: an empty interval
    ("interval_inf_oo", "Give the infimum of S and whether it is attained. Given S=(4,2).", ("n1", "n2"),
     "$0,approached", ("4",), "lo < hi"),
    # 52.6.x: a = 0; r is not 1/d
    ("geometric_sum_or_diverges", "Sum the infinite geometric series, or state diverges. Given a=0, r=7/8.",
     ("n1", "n2", "n3"), LS.VALUE_OUTCOME, ("0",), "need a, p, q ≥ 1"),
    ("finite_geometric_sum", "Sum the first k terms of the geometric series. Given a=2, r=2/4, k=3.",
     ("n1", "n2", "n3", "n4"), None, ("7/2",), "r = 1/d"),
    # 51.6 (W-GFIX39): an inconsistent system (x even and x odd), and a residue not below its modulus
    ("crt_least_positive_divisor_count", "Solve the system for the least positive x, then count the divisors of x. "
     "Given x≡0 \\pmod{4}, x≡1 \\pmod{6}.", ("n1", "n2", "n3", "n4"), None, ("2",), "has no solution"),
    ("crt_least_positive_divisor_count", "Solve the system for the least positive x, then count the divisors of x. "
     "Given x≡5 \\pmod{4}, x≡1 \\pmod{6}.", ("n1", "n2", "n3", "n4"), None, ("2",), "residues 0 ≤ r < m"),
])
def test_an_op_refuses_an_instance_its_statement_does_not_describe(op, question, refs, outcome, value, match):
    with pytest.raises(LL.LeanOpError, match=match) as exc:
        _build(op, question, refs, outcome, value)
    assert exc.value.code == "op_arg_type", exc.value


# ---------------------------------------------------------------- the oracle: sympy by another route

def _r(x) -> str:
    """A rational in the DSL notation (`3/5`, `-4`)."""
    x = sympy.Rational(x)
    return str(x.p) if x.q == 1 else f"{x.p}/{x.q}"


_W = sympy.Symbol("w")  # w = √D, reduced by w² = D (sympy.sqrt(60) would print 2√15)


def _in_zsqrtd(d: int, expr) -> str:
    """`x;y` of x + y√D for a polynomial in w = √D, reduced modulo w² − D."""
    r = sympy.Poly(sympy.expand(expr), _W).rem(sympy.Poly(_W ** 2 - d, _W))
    return f"{r.coeff_monomial(1)};{r.coeff_monomial(_W)}"


def _oracle(stage: str, q: str, nums: list) -> str:
    """The DSL answer of a draw, computed by sympy by another route than the op's."""
    x = sympy.Symbol("x")
    if stage == "50.1":
        if "by LTE" in q:
            p, a, e, b = nums[0], nums[1], nums[2], nums[3]
            return str(sympy.multiplicity(p, a ** e - b ** e))
        return str(sympy.multiplicity(nums[0], nums[1]))
    if stage in ("50.2", "50.2.2"):
        return str(sympy.n_order(nums[0], nums[1]))
    if stage == "50.2.1":
        a, n = nums[0], nums[1]
        return "undefined" if math.gcd(a, n) > 1 else str(sympy.n_order(a, n))
    if stage == "50.2.3":
        return str(sympy.totient(nums[1]) // sympy.n_order(nums[0], nums[1]))
    if stage == "50.2.4":  # the cycle of a unit's powers is as long as its order
        return str(sympy.n_order(nums[0], nums[1]))
    if stage in ("50.3", "50.3.2"):  # Euler: reduce the exponent modulo φ(n) first
        a, e, n = nums[0], nums[1], nums[2]
        return str(pow(a, int(e % sympy.totient(n)), n))
    if stage == "50.3.1":  # Fermat: reduce the exponent modulo p − 1
        a, e, p = nums[0], nums[1], nums[2]
        return str(pow(a, e % (p - 1), p))
    if stage == "50.6":
        n = nums[0]
        f = sympy.totient if "φ" in q else sympy.divisor_count if "τ" in q else sympy.divisor_sigma
        return str(f(n))
    if stage == "51.1":
        sol = solve_congruence((nums[0], nums[1]), (nums[2], nums[3]))
        return "none" if sol is None else str(sol[0])
    if stage == "51.2":
        return str(sympy.gcd(nums[0], nums[1]))
    if stage == "51.2.4":
        return f"{sympy.gcd(nums[0], nums[1])},0"
    if stage == "51.2.1":
        return str(sympy.integer_log(nums[2], 2)[0])
    if stage == "51.2.2":  # Euclid's division steps are the partial quotients of a/b
        return str(len(sympy.continued_fraction(sympy.Rational(nums[0], nums[1]))))
    if stage == "51.2.3":
        return str(sympy.multiplicity(nums[2], nums[3]))
    if stage in ("51.3", "51.3.1", "51.3.3", "51.3.4"):
        s, p, r1 = nums[0], nums[1], nums[3]
        roots = sympy.roots(x ** 2 - s * x + p, x)
        roots[r1] -= 1
        (other,) = [r for r, k in roots.items() if k > 0]
        return str(other)
    if stage == "51.3.2":
        roots = sorted(r for r in sympy.solve(x ** 2 - nums[0] * x + nums[1], x) if r.is_integer)
        if len(roots) == 1:
            roots = roots * 2
        return ",".join(map(str, roots)) if roots else "none"
    if stage == "51.4":
        m, n = nums[0], nums[1]
        return str((sympy.divisor_count if "τ" in q else sympy.divisor_sigma)(m * n))
    if stage == "51.6":  # W-GFIX39: τ of the least positive solution, by sympy's CRT (least nonnegative) and divisors
        sol = solve_congruence((nums[0], nums[1]), (nums[2], nums[3]))
        x0, m = int(sol[0]), int(sol[1])
        return str(sympy.divisor_count(x0 if x0 > 0 else m))
    if stage in ("51.5", "51.5.4"):
        d, x0, y0 = nums[0], nums[1], nums[2]
        return _in_zsqrtd(d, (x0 + _W * y0) ** 2)
    if stage == "51.5.1":
        d = nums[0]
        if sympy.sqrt(d).is_integer:
            return "undefined"
        ((x1, y1),) = diop_DN(d, 1)
        return f"{x1};{y1}"
    if stage == "51.5.2":
        ((x1, y1),) = diop_DN(nums[0], 1)
        return f"{x1};{y1}"
    if stage == "51.5.3":
        d, x0, y0, x1, y1 = nums[:5]
        return _in_zsqrtd(d, (x0 + _W * y0) * (x1 + _W * y1))
    if stage == "52.1":
        c, s, e = nums[1], nums[2], nums[4]
        n = sympy.Symbol("n")
        sol = sympy.solve_univariate_inequality(sympy.Rational(c) / (n + s) < sympy.Rational(1, e), n, relational=False,
                                                domain=sympy.Interval(0, sympy.oo))
        return str(sympy.floor(sol.inf) + 1)
    if stage == "52.3":
        m, eps = nums[0], nums[1]
        return "any" if m == 0 else _r(sympy.Rational(eps) / sympy.Abs(m))
    if stage == "52.4":
        left, right, at = nums[:3]
        f = sympy.Piecewise((left, x < 0), (right, x > 0), (at, True))
        t = sympy.Symbol("t", positive=True)  # sympy's limit of a Piecewise at its break returns the value there
        lm, rp = sympy.limit(f.subs(x, -t), t, 0, "+"), sympy.limit(f.subs(x, t), t, 0, "+")
        return "jump" if lm != rp else "continuous" if lm == f.subs(x, 0) else "removable"
    if stage == "52.5":
        lo, hi = nums[0], nums[1]
        iv = sympy.Interval(lo, hi, left_open=not re.search(r"S=\[", q), right_open="]" not in q)
        end = iv.sup if "supremum" in q.split("of S")[0].split("Give the")[-1] else iv.inf
        return f"{_r(end)},{'attained' if iv.contains(end) else 'approached'}"
    if stage == "52.6.1":
        a, p, qq = nums[0], nums[1], nums[2]
        k = sympy.Symbol("k", integer=True, nonnegative=True)
        term = a * sympy.Rational(p, qq) ** k
        if not sympy.Sum(term, (k, 0, sympy.oo)).is_convergent():
            return "diverges"
        return _r(sympy.summation(term, (k, 0, sympy.oo)))
    if stage == "52.6.2":
        a, d, kk = nums[0], nums[2], nums[3]
        i = sympy.Symbol("i", integer=True, nonnegative=True)
        return _r(sympy.summation(a * sympy.Rational(1, d) ** i, (i, 0, kk - 1)))
    raise KeyError(stage)


def _numbers(question: str) -> list:
    """The question's integers in order; a comma run the transcriber does not read (`(721,114)`) gives both."""
    out = []
    for n in T.transcribe(question).numbers:
        try:
            out.append(int(n.value))
        except T.Unreadable:
            out += [int(x) for x in n.text.replace("−", "-").split(",")]
    return out


ORACLE = ["50.1", "50.2", "50.2.1", "50.2.2", "50.2.3", "50.2.4", "50.3", "50.3.1", "50.3.2", "50.6", "51.1", "51.2",
          "51.2.1", "51.2.2", "51.2.3", "51.2.4", "51.3", "51.3.1", "51.3.2", "51.3.3", "51.3.4", "51.4", "51.5",
          "51.5.1", "51.5.2", "51.5.3", "51.5.4", "51.6", "52.1", "52.3", "52.4", "52.5", "52.6.1", "52.6.2"]


@pytest.mark.parametrize("stage", ORACLE)
def test_each_lane_accepts_the_answer_the_other_route_computes(drawer, fam, stage):
    """On the first 40 admitted draws of seeds 1-400, plus every draw of an outcome the first 40 miss, the lane
    builds the record of sympy's answer, and it is the record of the DSL guess."""
    lane = f"rounded_closure_{stage.replace('.', '_')}"
    block = _lane(fam, stage, lane)
    checked, outcomes = 0, set()
    for seed in range(1, 401):
        dr = drawer.draw_lane(stage, lane, seed)
        if dr is None or A.predicate_hit(block, dr) is not None:
            continue
        guess = E.guess_of(dr.answer)
        outcome = LS.outcome_of(block, guess)
        if checked >= 40 and outcome in outcomes:
            continue
        nums = _numbers(dr.question)
        mine = E.emit(block, dr.question, E.guess_of(_oracle(stage, dr.question, nums)), LS.DrawKey(stage, lane, seed))
        theirs = E.emit(block, dr.question, guess, LS.DrawKey(stage, lane, seed))
        assert mine.body == theirs.body, (stage, seed, dr.question)
        checked += 1
        outcomes.add(outcome)
    assert checked >= 40


_DROPPED = {
    # 50.3: base and modulus share a factor; the generator answers a status label there although the residue
    # exists (§8 B-1)
    "50.3": lambda n, answer: (math.gcd(n[0], n[2]) > 1, answer.startswith("no_theorem")),
    # 51.1: equal residues; the least solution is the residue itself, a copy (§5)
    "51.1": lambda n, answer: (n[0] == n[2], answer == str(n[0])),
    # 52.3: slope ±1; the largest δ is ε itself, a copy (§5)
    "52.3": lambda n, answer: (abs(n[0]) == 1, answer == str(n[1])),
}


@pytest.mark.parametrize("stage", sorted(_DROPPED))
def test_a_degenerate_line_drops_exactly_the_draws_it_names(drawer, fam, stage):
    """The `degenerate:` line of the lane fires on exactly the draws its condition names, and on each of them the
    DSL answer is the label or copy the condition predicts."""
    lane = f"rounded_closure_{stage.replace('.', '_')}"
    block = _lane(fam, stage, lane)
    dropped = 0
    for seed in range(1, 401):
        dr = drawer.draw_lane(stage, lane, seed)
        hit, copy = _DROPPED[stage](_numbers(dr.question), dr.answer)
        assert (A.predicate_hit(block, dr) is not None) == hit, (seed, dr.question)
        if hit:
            assert copy, (seed, dr.question, dr.answer)
            dropped += 1
    assert 0 < dropped < 200
