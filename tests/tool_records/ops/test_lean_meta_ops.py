"""Spec 03 W-M17: the Lean ops of bands 17 and 18 (`ops/lean_meta.py`).

`fixtures/lean_meta_pins.json` holds one draw per (op, outcome, stage, op line) of the band-17/18 Lean op lanes: an
admitted draw of seeds 1-400 (`--tools lean`, kernel on the 3070), or, for an op that serves only a `beside` lane
(`ptolemy_diagonal`), the family file's beside record, which `lint_records.py` kernel-checks. The tests call each
op's `build` directly.

Each op computes its value from the question's numbers and refuses a guess that names another value; the refusal
tests below give every pinned draw a wrong guess. The oracle tests compare each op's value with a computation that
takes another route (a search over the integers, `sympy.solve`, a numeric placement of the figure).
"""
from __future__ import annotations

import itertools
import json
import math
import random
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest
import sympy

from olympiad_data.core.record_format import lean_answer_marks
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import lean_meta as M
from olympiad_data.tool_records.ops import lean_proof as P
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_meta_pins.json").read_text())
META_OPS = sorted(n for n, o in LL.LEAN_OPS.items() if o.build.__module__ == M.__name__)


def _build(op, question, refs, outcome=LS.VALUE_OUTCOME, value=(), declare=None):
    atoms = T.transcribe(question, **(declare or {}))
    args = [atoms.ref(r) for r in refs]
    lits = [LL.Lit(v) for v in value]
    if op in P.VERDICTS:
        return P.VERDICTS[op].build(args, outcome, lits)
    return LL.LEAN_OPS[op].build(args, lits)


def _pin_build(pin, value=None, outcome=None):
    return _build(pin["op"], pin["question"], pin["refs"], outcome or pin["outcome"],
                  pin["holes"] if value is None else value, pin["declare"])


def _marks(built):
    st = built.statement
    body = st.body(list(built.proof))
    alts = [replace(o, holes=tuple(f"v{k}" for k in range(1, len(o.holes) + 1))).signature for _, o in built.others]
    holes = [(int(h[0]), int(h[1]), int(h[2])) for h in st.match.holes]
    return lean_answer_marks(body, st.kind, st.signature, holes=holes, alternatives=alts)


def _id(p):
    return f"{p['stage']}-{p['lane']}-{p['op']}-{p['outcome']}-{p['seed']}"


# ---------------------------------------------------------------- pins

@pytest.mark.parametrize("pin", PINS, ids=_id)
def test_every_op_writes_its_pinned_record(pin):
    built = _pin_build(pin)
    st = built.statement
    assert st.kind == LS.outcome_kind(pin["outcome"])
    body = st.body(list(built.proof))
    assert body == pin["body"]
    op = E.LeanOp(st, dict(built.others), {k: tuple(v) for k, v in built.refutes}, built.witness,
                  built.uniqueness_proof)
    extra, names = E.lean_op_theorems(op)
    assert (extra, list(names)) == (pin["extra"], pin["names"])
    marks = _marks(built)
    assert marks.rule == pin["rule"]
    assert [body[a:b] for a, b in marks.spans] == pin["spans"]


@pytest.mark.parametrize("pin", [p for p in PINS if p["outcome"] == LS.VALUE_OUTCOME], ids=_id)
def test_every_value_statement_types_its_hole_as_its_op_declares(pin):
    assert list(_pin_build(pin).statement.hole_types) == LL._hole_types(LL.LEAN_OPS[pin["op"]].hole_type)


def test_the_pins_cover_every_op_and_every_outcome():
    assert {p["op"] for p in PINS} == set(META_OPS)
    assert {p["outcome"] for p in PINS if p["op"] == "degenerate_linear"} == set(P.VERDICTS["degenerate_linear"].outcomes)


def test_every_record_pin_is_a_bare_tactic_proof_with_no_sorry():
    for p in PINS:
        assert "sorry" not in p["body"] and "sorry" not in p["extra"], _id(p)
        assert p["body"].startswith("import Mathlib\n"), _id(p)


# ---------------------------------------------------------------- refusals

def _wrong(text: str) -> str:
    """A guess of the same type that is not the pinned value: every integer inside it moved by one."""
    out, num = [], ""
    for ch in text + " ":
        if ch.isdigit():
            num += ch
            continue
        if num:
            out.append(str(int(num) + 1))
            num = ""
        out.append(ch)
    return "".join(out).rstrip(" ")


@pytest.mark.parametrize("pin", [p for p in PINS if p["outcome"] == LS.VALUE_OUTCOME], ids=_id)
def test_a_value_op_refuses_a_guess_the_numbers_do_not_give(pin):
    wrong = [_wrong(h) for h in pin["holes"]]
    assert wrong != pin["holes"]
    with pytest.raises(LL.LeanOpError) as exc:
        _pin_build(pin, value=wrong)
    assert exc.value.code == "value_disagrees", exc.value


def test_a_one_hole_op_refuses_a_second_hole():
    pin = next(p for p in PINS if p["op"] == "subset_count")
    with pytest.raises(LL.LeanOpError) as exc:
        _pin_build(pin, value=pin["holes"] * 2)
    assert exc.value.code == "op_typing", exc.value


@pytest.mark.parametrize("pin", [p for p in PINS if p["op"] == "degenerate_linear"], ids=_id)
def test_degenerate_linear_refuses_the_outcome_its_numbers_do_not_decide(pin):
    other = next(o for o in P.VERDICTS["degenerate_linear"].outcomes if o != pin["outcome"])
    with pytest.raises(LL.LeanOpError) as exc:
        _pin_build(pin, value=["7"] if other == LS.VALUE_OUTCOME else [], outcome=other)
    assert exc.value.code == "verdict_disagrees", exc.value


def _refused(code, op, question, refs, value=(), outcome=LS.VALUE_OUTCOME, declare=None):
    with pytest.raises(LL.LeanOpError) as exc:
        _build(op, question, refs, outcome, value, declare)
    assert exc.value.code == code, exc.value


@pytest.mark.parametrize("op,question,refs,value,declare", [
    # PA = PB: a tangent from P, so `A ≠ B` is false; PA·PB = PC²: D = C, PD copies PC
    ("secant_power", "Power of a point at external $P$: $PA=4$, $PB=4$, $PC=2$. Compute $PD$.", ["n1", "n2", "n3"],
     ["8"], None),
    ("secant_power", "Power of a point at external $P$: $PA=2$, $PB=8$, $PC=4$. Compute $PD$.", ["n1", "n2", "n3"],
     ["4"], None),
    # ∠A = 90° answers ∠C = 90°, a copy of the given
    ("cyclic_opposite_angle", "In cyclic $ABCD$, $\\angle A=90°$. Pick the opening and compute $\\angle C$.", ["n1"],
     ["90"], None),
    # 36/x + x has the least value 12; 35/x + x has 2√35, no integer
    ("reciprocal_sum_min", "Open $\\min\\,(35/x+x)$ for $x>0$ and give the value.", ["n1"], ["12"], None),
    # a + b = 5, ab = 11: no real a, b
    ("sum_product_square_sum", "Formalize the sum-product statement $a+b=5$, $ab=11$ and give $a^2+b^2$.",
     ["n1", "n2"], ["3"], None),
    # 4 is a square mod 9
    ("square_residue_obstruction", ("Build the contradiction skeleton for $x^2\\equiv 4\\pmod 9$; report the "
                                    "square-residue set."), ["n2", "n3"], ["{0, 1, 4, 7}"], None),
    # 3x + 16 ≥ 0 has no integer bound −16/3
    ("linear_lower_bound", "Emit the normalized proof state for $ 3x+16\\ge 0$; give the bound on $x$.", ["m1"],
     ["-5"], None),
    # x² − 3x + 1 = 0 has no integer root
    ("quadratic_roots", "Solve $x^2 - 3x + 1 = 0$.", ["m1"], ["{1, 2}"], None),
    # the rectangle 8 × 15 has no lattice circle x² + y² = R², so no `u`
    ("ptolemy_diagonal", ("Recognize the theorem for cyclic $ABCD$ ($AB=8$, $CD=8$, $BC=15$, $DA=15$, $AC=17$) and "
                          "compute $BD$."), ["m2", "m3", "m4", "m5", "m6"], ["17"], None),
    # the range is not {0, …, m − 1}
    ("square_root_count", "For $x\\in\\{0,…,9\\}$, how many solve $x^2\\equiv 4\\pmod{11}$?", ["n1", "n2", "n4", "n5"],
     ["2"], None),
    # B at the origin
    ("origin_distance", "Report $|AB|$ for $A=(0,0)$, $B=(0, 0)$ after choosing coordinates.", ["n3", "n4"], ["0"],
     None),
    # x ≡ 1 (mod 4) and x ≡ 2 (mod 6) disagree mod 2: no least x
    ("crt_least", "Which opening fits $x\\equiv 1\\pmod 4$, $x\\equiv 2\\pmod 6$? Carry it out for the least $x\\ge 0$.",
     ["n1", "n2", "n3", "n4"], ["5"], None),
    # N past the `decide` budget of the divisor filter
    ("divisor_pair_count", ("How many pairs of positive integers $x\\le y$ have $xy=20000$? Pick the opening and "
                            "carry it out."), ["n1"], ["15"], None),
    # +4 is not 0 mod 3: the residue is not invariant
    ("move_residue", "What residue mod 3 does a counter starting at 20 keep under moves +4 or −6?",
     ["n2", "n3", "n4", "n1"], ["2"], None),
    # x + 1/x = 1 has no real x
    ("reciprocal_square_sum", "For $x+1/x=1$, open with the right substitution and give $x^2+1/x^2$.", ["n2"], ["-1"],
     None),
    # f(−3) is not reached from f(0) by f(x + 1) = f(x) + d
    ("step_recurrence_value", "Report $f(−3)$ when $f(x+1)=f(x)+10$ and $f(0)=2$.", ["n3", "n5", "n1"], ["-28"], None),
    # x² + y² = 0 is a point, not a circle
    ("line_circle_count", "How many points meet circle $x^2+y^2=0$ and line $y=2$? Pick the opening and execute it.",
     ["n3", "n4"], ["0"], None),
    # f(x) = x² + 1 is not affine
    ("affine_value", "For $f(x)=x^2+1$, name the claims and instantiate the value $f(3)$.", ["m1", "m2"], ["10"],
     {"functions": "f"}),
    # the residue 12 is not below the modulus 11; the range {0, …, 9} is not {0, …, 10}
    ("linear_congruence_range", "Compute $x\\in\\{0,…,10\\}$ with $7x\\equiv 12\\pmod 11$.",
     ["n1", "n2", "n3", "n4", "n5"], ["{5}"], None),
    ("linear_congruence_range", "Compute $x\\in\\{0,…,9\\}$ with $7x\\equiv 10\\pmod 11$.",
     ["n1", "n2", "n3", "n4", "n5"], ["{3}"], None),
    # AD is not the side DA the statement names
    ("ptolemy_diagonal", ("Recognize the theorem for cyclic $ABCD$ ($AB=30$, $CD=14$, $BC=30$, $AD=50$, $AC=48$) "
                          "and compute $BD$."), ["m2", "m3", "m4", "m5", "m6"], ["40"], None),
    # 2x² + 4x + 3 is not monic
    ("quadratic_function_min", "Solve or bound? Carry out the legal opening for $q(x)=2x^2 + 4x + 3$ and give $\\min q$.",
     ["m1"], ["1"], {"functions": "q"}),
    # the value is not q(x) = a polynomial: no function equation; the function stands on the right
    ("quadratic_function_min", "Solve or bound? Carry out the legal opening for $x^2 + 4x + 3$ and give the minimum.",
     ["m1"], ["-1"], {"functions": "q"}),
    ("quadratic_function_min", "Solve or bound? Carry out the legal opening for $x^2 + 4x + 3=q(x)$ and give $\\min q$.",
     ["m1"], ["-1"], {"functions": "q"}),
    # a negative residue: the statement's `x % 4 = r` needs 0 ≤ r
    ("crt_least", "Which opening fits $x\\equiv −1\\pmod 4$, $x\\equiv 2\\pmod 5$? Carry it out for the least $x\\ge 0$.",
     ["n1", "n2", "n3", "n4"], ["7"], None),
    # an expression, not an equation
    ("quadratic_roots", "Solve $x^2 - 3x + 2$ for every $x$.", ["m1"], ["{1, 2}"], None),
    # a zero diagonal: no quadrilateral (and Ptolemy would divide by it)
    ("ptolemy_diagonal", ("Recognize the theorem for cyclic $ABCD$ ($AB=30$, $CD=14$, $BC=30$, $DA=50$, $AC=0$) and "
                          "compute $BD$."), ["m2", "m3", "m4", "m5", "m6"], ["40"], None),
    # no function equation; the function on the right; a point that is not an integer
    ("affine_value", "Formalize the affine evaluation $10x+99$, $x=0$ into claims; give $f(0)$.", ["m1", "m2"], ["99"],
     {"functions": "f"}),
    ("affine_value", "Formalize the affine evaluation $10x+99=f(x)$, $x=0$ into claims; give $f(0)$.", ["m1", "m2"],
     ["99"], {"functions": "f"}),
    ("affine_value", "Formalize the affine evaluation $f(x)=2x+1$, $x=1/2$ into claims; give the value.", ["m1", "m2"],
     ["2"], {"functions": "f"}),
    # an upper bound, not `ax + b ≥ c`
    ("linear_lower_bound", "Emit the normalized proof state for $3x+15\\le 0$; give the bound on $x$.", ["m1"], ["-5"],
     None),
])
def test_an_instance_the_statement_does_not_describe_is_refused(op, question, refs, value, declare):
    _refused("op_arg_type", op, question, refs, value, declare=declare)


# ---------------------------------------------------------------- oracles

def _value(op, question, refs, guess, declare=None):
    """The op accepts exactly one of the candidate guesses; returns it."""
    ok = []
    for g in guess:
        try:
            _build(op, question, refs, LS.VALUE_OUTCOME, [g], declare)
        except LL.LeanOpError as exc:
            assert exc.code == "value_disagrees", exc
            continue
        ok.append(g)
    assert len(ok) == 1, (question, ok)
    return ok[0]


def test_crt_least_agrees_with_a_search():
    rng = random.Random(17)
    for _ in range(150):
        m1, m2 = rng.choice([(3, 5), (4, 9), (5, 7), (7, 11), (8, 9), (9, 11), (5, 12)])
        r1, r2 = rng.randrange(m1), rng.randrange(m2)
        want = next(x for x in range(m1 * m2) if x % m1 == r1 and x % m2 == r2)
        q = f"Which opening fits $x\\equiv {r1}\\pmod {m1}$, $x\\equiv {r2}\\pmod {m2}$? Carry it out for the least $x\\ge 0$."
        assert _value("crt_least", q, ["n1", "n2", "n3", "n4"], [str(v) for v in range(m1 * m2)]) == str(want)


def test_divisor_pair_count_agrees_with_a_search():
    for n in range(1, 200):
        want = sum(1 for x in range(1, n + 1) if n % x == 0 and x * x <= n)
        q = f"How many pairs of positive integers $x\\le y$ have $xy={n}$? Pick the opening and carry it out."
        assert _value("divisor_pair_count", q, ["n1"], [str(v) for v in range(20)]) == str(want)


def test_square_root_count_agrees_with_a_search():
    for m in (3, 5, 7, 8, 9, 11, 12, 13, 15, 16):
        for t in range(m):
            want = sum(1 for x in range(m) if x * x % m == t)
            q = (f"Report the number of $x\\in\\{{0,…,{m - 1}\\}}$ with $x^2\\equiv {t}\\pmod {m}$ after picking the "
                 "opening.")
            assert _value("square_root_count", q, ["n1", "n2", "n4", "n5"], [str(v) for v in range(m + 1)]) == str(want)


def test_move_residue_agrees_with_a_reachability_search():
    rng = random.Random(175)
    checked = 0
    for _ in range(400):
        m = rng.choice([3, 4, 5, 6, 7, 9])
        a, b, s = m * rng.randint(1, 4), m * rng.randint(1, 4), rng.randint(0, 60)
        reach, frontier = {s}, [s]
        while frontier:  # every value within a window the moves reach from s
            v = frontier.pop()
            for w in (v + a, v - b):
                if -200 <= w <= 260 and w not in reach:
                    reach.add(w)
                    frontier.append(w)
        residues = {v % m for v in reach}
        assert len(residues) == 1
        q = f"What residue mod {m} does a counter starting at {s} keep under moves +{a} or −{b}?"
        assert _value("move_residue", q, ["n2", "n3", "n4", "n1"], [str(r) for r in range(m)]) == str(residues.pop())
        checked += 1
    assert checked == 400


def test_two_square_min_agrees_with_sympy():
    x, y = sympy.symbols("x y", real=True)
    rng = random.Random(1715)
    for _ in range(60):
        b1, b2 = 2 * rng.randint(1, 50), 2 * rng.randint(1, 50)
        s1, s2 = rng.choice("+−"), rng.choice("+−")
        c1, c2 = (b1 // 2) ** 2 + rng.randint(0, 40), (b2 // 2) ** 2 + rng.randint(0, 40)
        f = x ** 2 + (b1 if s1 == "+" else -b1) * x + c1 + y ** 2 + (b2 if s2 == "+" else -b2) * y + c2
        crit = sympy.solve([sympy.diff(f, x), sympy.diff(f, y)], [x, y], dict=True)[0]
        want = f.subs(crit)
        op = "two_square_min_" + ("p" if s1 == "+" else "m") + ("p" if s2 == "+" else "m")
        q = f"Two-move plan: minimize $(x^2 {s1} {b1}x + {c1})+(y^2 {s2} {b2}y + {c2})$ and report the value."
        assert _value(op, q, ["n2", "n3", "n5", "n6"], [str(want), str(want + 1)]) == str(want)


def test_line_circle_count_agrees_with_sympy_solve():
    x, y = sympy.symbols("x y", real=True)
    for r2 in (1, 4, 9, 16, 25, 50, 169):
        for c in range(15):
            want = len(sympy.solve([x ** 2 + y ** 2 - r2, y - c], [x, y], dict=True))
            q = f"How many points meet circle $x^2+y^2={r2}$ and line $y={c}$? Pick the opening and execute it."
            assert _value("line_circle_count", q, ["n3", "n4"], ["0", "1", "2"]) == str(want), (r2, c)


def test_step_recurrence_value_agrees_with_iterating_the_recurrence():
    rng = random.Random(1712)
    for _ in range(80):
        d, c, k = rng.randint(1, 20), rng.randint(0, 30), rng.randint(1, 40)
        want = c
        for _ in range(k):
            want += d
        q = f"Report $f({k})$ when $f(x+1)=f(x)+{d}$ and $f(0)={c}$."
        assert _value("step_recurrence_value", q, ["n3", "n5", "n1"], [str(want), str(want + 1)]) == str(want)


def test_secant_power_agrees_with_a_numeric_figure():
    """A on the positive x-axis at PA, B at PB, C on the positive y-axis at PC (P the origin): the circle through
    A, B, C meets the y-axis again at D; the measured PD is the op's value."""
    rng = random.Random(1713)
    seen = 0
    for _ in range(200):
        pa, pb, pc = rng.randint(1, 9), rng.randint(10, 40), rng.randint(2, 12)
        if pa * pb == pc * pc or pa * pb % pc:
            continue
        h = (pa + pb) / 2
        k = (h * h + pc * pc - (pa - h) ** 2) / (2 * pc)  # |O − C| = |O − A| for the centre O = (h, k)
        r2 = (pa - h) ** 2 + k * k
        disc = k * k - (h * h + k * k - r2)  # x = 0: y² − 2ky + (h² + k² − r²) = 0
        roots = (k - math.sqrt(disc), k + math.sqrt(disc))
        pd = roots[1] if abs(roots[0] - pc) < 1e-9 else roots[0]
        q = f"From $P$ outside, $PA·PB=PC·PD$ with $PA={pa}$, $PB={pb}$, $PC={pc}$; give $PD$."
        got = _value("secant_power", q, ["n1", "n2", "n3"], [str(round(pd)), str(round(pd) + 1)])
        assert abs(float(got) - pd) < 1e-9
        seen += 1
    assert seen > 20


def test_ptolemy_configuration_has_the_lengths_and_crossing_diagonals():
    for lengths in ((30, 30, 14, 50, 48), (50, 66, 78, 130, 104)):
        (a, b, c, d), radius = M.ptolemy_configuration(*lengths)
        assert [round(math.dist(*pq), 9) for pq in ((a, b), (b, c), (c, d), (d, a), (a, c))] == list(lengths)
        assert all(p[0] ** 2 + p[1] ** 2 == radius ** 2 for p in (a, b, c, d))
        t, u = M._segment_cut(a, c, b, d)
        assert 0 < t < 1 and 0 < u < 1
        ab, bc, cd, da, ac = lengths
        assert Fraction(ab * cd + bc * da, ac) == Fraction(round(math.dist(b, d)))


def _outcome(op, question, refs, values):
    """The (outcome, value) pairs the verdict op accepts for this question, over the candidate values."""
    ok = []
    for outcome in P.VERDICTS[op].outcomes:
        for v in (values if outcome == LS.VALUE_OUTCOME else [None]):
            try:
                _build(op, question, refs, outcome, [] if v is None else [v])
            except LL.LeanOpError as exc:
                assert exc.code in ("verdict_disagrees", "value_disagrees"), exc
                continue
            ok.append((outcome, v))
    return ok


def test_degenerate_linear_decides_like_sympy_solve():
    x = sympy.Symbol("x")
    seen = set()
    for a in range(-3, 8):
        for k in range(-3, 8):
            for d in (-12, -6, -2, 4, 9):
                sol = sympy.solve(sympy.Eq((a - k) * x, d), x)
                want = [("none", None)] if not sol else [(LS.VALUE_OUTCOME, str(sol[0]))]
                if sol and not sol[0].is_Integer:
                    continue  # the lane draws integer solutions only
                q = f"For $a={a}$, solve $(a-{k})x={d}$ and give $x$ (or `none` when degenerate)."
                if a < 0:
                    q = q.replace(f"$a={a}$", f"$a=−{-a}$")
                if d < 0:
                    q = q.replace(f"x={d}$", f"x=−{-d}$")
                assert _outcome("degenerate_linear", q, ["n2", "n3", "n1"], [str(v) for v in range(-12, 13)]) == want
                seen.add(want[0][0])
    assert seen == {"none", LS.VALUE_OUTCOME}


def test_quadratic_roots_agree_with_sympy_solve():
    x = sympy.Symbol("x")
    for r1, r2 in itertools.combinations_with_replacement(range(-6, 7), 2):
        h = 10
        # (x + h)² − p(x + h) + q = 0 with roots x = r − h, as 17.6 writes it
        p, q0 = (r1 + h) + (r2 + h), (r1 + h) * (r2 + h)
        if q0 <= 0 or p <= 0:
            continue
        q = f"List the solutions $x$ of $(x + {h})^2 − {p}(x + {h}) + {q0}=0$ after choosing the substitution."
        want = sorted(set(sympy.solve((x + h) ** 2 - p * (x + h) + q0, x)))
        lit = ", ".join(str(v) for v in want)
        wrong = ", ".join(str(v + 1) for v in want)
        _build("quadratic_roots", q, ["m2"], LS.VALUE_OUTCOME, ["{" + lit + "}"])
        _refused("value_disagrees", "quadratic_roots", q, ["m2"], ["{" + wrong + "}"])


def test_square_residue_obstruction_agrees_with_a_search():
    for m in range(3, 13):
        squares = sorted({k * k % m for k in range(m)})
        for t in range(m):
            q = f"Build the contradiction skeleton for $x^2\\equiv {t}\\pmod {m}$; report the square-residue set."
            lit = "{" + ", ".join(map(str, squares)) + "}"
            if t in squares:
                _refused("op_arg_type", "square_residue_obstruction", q, ["n2", "n3"], [lit])
            else:
                _build("square_residue_obstruction", q, ["n2", "n3"], LS.VALUE_OUTCOME, [lit])


def test_linear_lower_bound_agrees_with_a_search_over_the_integers():
    for a in range(1, 7):
        for k in range(-10, 11):
            b = -a * k
            want = min(v for v in range(-100, 101) if a * v + b >= 0)
            q = f"Emit the normalized proof state for $ {a}x{'+' if b >= 0 else '-'}{abs(b)}\\ge 0$; give the bound on $x$."
            assert _value("linear_lower_bound", q, ["m1"], [str(want), str(want + 1)]) == str(want)
