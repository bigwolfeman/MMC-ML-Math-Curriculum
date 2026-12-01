"""Spec 03 W-P19: the Lean ops of band 19 (`ops/lean_competition.py`).

`fixtures/lean_competition_pins.json` holds one draw per (op, outcome, stage, op line) of the band-19 Lean op lanes
that use these ops: an admitted draw of seeds 1-400 (`--tools lean`, kernel on the 3070), or, for an op or outcome
that only a `beside` lane reaches (`distance_crt_sum`, `even_step_reachability`), the family file's beside record,
which `lint_records.py` kernel-checks. The tests call each op's `build` directly.

Each value op computes its value from the question's numbers and refuses a guess that names another value; each
verdict op decides its outcome from the question's numbers and refuses the other label. The oracle tests compare
each op with a computation that takes another route (a brute-force count, `sympy`, a breadth-first search).
"""
from __future__ import annotations

import itertools
import json
import random
from dataclasses import replace
from pathlib import Path

import pytest
import sympy
from sympy.ntheory.modular import solve_congruence
from sympy.ntheory.residue_ntheory import is_quad_residue

from olympiad_data.core.record_format import lean_answer_marks
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import lean_competition as C
from olympiad_data.tool_records.ops import lean_proof as P
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_competition_pins.json").read_text())
COMPETITION_OPS = sorted({n for n, o in LL.LEAN_OPS.items() if o.build.__module__ == C.__name__}
                         | {n for n, v in P.VERDICTS.items() if v.build.__module__ == C.__name__})
VERDICT_OPS = sorted(n for n in COMPETITION_OPS if n in P.VERDICTS)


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


def test_the_pins_cover_every_op_and_every_verdict_outcome():
    assert {p["op"] for p in PINS} == set(COMPETITION_OPS)
    for op in VERDICT_OPS:
        assert {p["outcome"] for p in PINS if p["op"] == op} == set(P.VERDICTS[op].outcomes), op


def test_every_record_pin_is_a_bare_tactic_proof_with_no_sorry():
    for p in PINS:
        assert "sorry" not in p["body"] and "sorry" not in p["extra"], _id(p)
        assert p["body"].startswith("import Mathlib\n"), _id(p)


def test_a_value_pin_has_its_uniqueness_theorem_and_a_verdict_pin_has_none():
    for p in PINS:
        if p["outcome"] == LS.VALUE_OUTCOME:
            assert p["names"] == ["t", "u", "ht"], _id(p)
        else:
            assert p["names"] == ["t"], _id(p)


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


@pytest.mark.parametrize("pin", [p for p in PINS if p["op"] in VERDICT_OPS], ids=_id)
def test_a_verdict_op_refuses_the_label_its_numbers_do_not_decide(pin):
    other = next(o for o in P.VERDICTS[pin["op"]].outcomes if o != pin["outcome"])
    with pytest.raises(LL.LeanOpError) as exc:
        _pin_build(pin, value=[], outcome=other)
    assert exc.value.code == "verdict_disagrees", exc.value


@pytest.mark.parametrize("pin", [p for p in PINS if p["op"] in VERDICT_OPS], ids=_id)
def test_a_verdict_op_refuses_a_hole(pin):
    with pytest.raises(LL.LeanOpError) as exc:
        _pin_build(pin, value=["1"])
    assert exc.value.code == "op_typing", exc.value


def _refused(code, op, question, refs, value=(), outcome=LS.VALUE_OUTCOME, declare=None):
    with pytest.raises(LL.LeanOpError) as exc:
        _build(op, question, refs, outcome, value, declare)
    assert exc.value.code == code, exc.value


_SQ = "Is $x^2\\equiv {t}\\ (\\mathrm{{mod}}\\ {m})$ solvable? Give a witness $x$, or prove impossibility."
_DC = ("$A=({a1}, {a2})$, $B=({b1}, {b2})$; and $x\\equiv {r1}$ (mod {m1}), $x\\equiv {r2}$ (mod {m2}). "
       "Report $AB^2+(x\\bmod {mm})$.")
_DC_REFS = ["n1", "n2", "n3", "n4", "n5", "n6", "n7", "n8", "n10"]
_EV = "Moves change a counter by even amounts. From {s}, is {t} reachable? Decide from parity."


@pytest.mark.parametrize("op,question,refs,value,outcome", [
    # a negative slope, intercept or target: the op states the question's numbers as written, nonnegative only
    ("affine_value_data", "Assemble the checked affine leaf. Data: f(x)=−3x+10; target=4.", ["n1", "n2", "n3"],
     ["-2"], LS.VALUE_OUTCOME),
    # a set of 0 elements has no element 1; a set past 1000 elements is outside the drawn range
    ("subsets_with_element_one", "How many subsets of an 0-element set contain element 1?", ["n1", "n2"], ["1"],
     LS.VALUE_OUTCOME),
    ("subsets_with_marked_element", "Count the subsets of a size-1001 set that include a fixed marked element.",
     ["n1"], [str(2 ** 1000)], LS.VALUE_OUTCOME),
    # the marked element is 2, not 1: the statement's `1 ∈ S` would not be the question's
    ("subsets_with_element_one", "How many subsets of an 11-element set contain element 2?", ["n1", "n2"], ["1024"],
     LS.VALUE_OUTCOME),
    # a modulus 1, and a residue not below the modulus
    ("square_residue_assembled", _SQ.format(t=0, m=1), ["v1", "n2", "n3"], [], "solvable assembled"),
    ("square_residue_assembled", _SQ.format(t=5, m=4), ["v1", "n2", "n3"], [], "solvable assembled"),
    # A = B; a residue not below its modulus; a modulus 1; a stated M that is not the merged modulus; no solution
    ("distance_crt_sum", _DC.format(a1=3, a2=4, b1=3, b2=4, r1=1, m1=4, r2=2, m2=5, mm=20), _DC_REFS, ["17"],
     LS.VALUE_OUTCOME),
    ("distance_crt_sum", _DC.format(a1=0, a2=0, b1=3, b2=4, r1=5, m1=4, r2=2, m2=5, mm=20), _DC_REFS, ["42"],
     LS.VALUE_OUTCOME),
    ("distance_crt_sum", _DC.format(a1=0, a2=0, b1=3, b2=4, r1=0, m1=1, r2=2, m2=5, mm=5), _DC_REFS, ["27"],
     LS.VALUE_OUTCOME),
    ("distance_crt_sum", _DC.format(a1=0, a2=0, b1=3, b2=4, r1=1, m1=4, r2=2, m2=5, mm=40), _DC_REFS, ["42"],
     LS.VALUE_OUTCOME),
    ("distance_crt_sum", _DC.format(a1=0, a2=0, b1=3, b2=4, r1=1, m1=4, r2=2, m2=6, mm=12), _DC_REFS, ["30"],
     LS.VALUE_OUTCOME),
    # a target at or below the start: "adds an even amount" and "changes by an even amount" part there
    ("even_step_reachability", _EV.format(s=9, t=3), ["n1", "n2"], [], "reachable"),
    ("even_step_reachability", _EV.format(s=4, t=4), ["n1", "n2"], [], "reachable"),
])
def test_an_instance_the_statement_does_not_describe_is_refused(op, question, refs, value, outcome):
    _refused("op_arg_type", op, question, refs, value, outcome)


def test_the_data_affine_op_states_the_question_terms_it_writes():
    """N-45 amendment, N-58: `1x` and `+0` are steps the question writes; the statement keeps them."""
    q = "Long High-SNR Numeric Trace: assemble the checked large arithmetic leaf. Data: f(x)=1x+0; target=99."
    body = _build("affine_value_data", q, ["n1", "n2", "n3"], value=["99"]).statement.body(["norm_num [h1]"])
    assert "∀ x : ℤ, f x = 1 * x + 0" in body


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


def _outcome(op, question, refs):
    """The labels the verdict op accepts for this question."""
    ok = []
    for outcome in P.VERDICTS[op].outcomes:
        try:
            _build(op, question, refs, outcome, [])
        except LL.LeanOpError as exc:
            assert exc.code == "verdict_disagrees", exc
            continue
        ok.append(outcome)
    return ok


def test_affine_value_data_agrees_with_sympy_substitution():
    x = sympy.Symbol("x")
    rng = random.Random(1910)
    for _ in range(120):
        a, b, k = rng.randint(0, 100_000), rng.randint(0, 10_000), rng.randint(0, 100_000)
        want = sympy.sympify(f"{a}*x + {b}").subs(x, k)
        q = f"Assemble the checked affine leaf. Data: f(x)={a:,}x+{b:,}; target={k:,}."
        assert _value("affine_value_data", q, ["n1", "n2", "n3"], [str(want), str(want + 1)]) == str(want)


def test_the_subset_ops_agree_with_a_brute_force_count():
    for n in range(1, 13):
        want = sum(1 for k in range(n + 1) for s in itertools.combinations(range(1, n + 1), k) if 1 in s)
        guesses = [str(want - 1), str(want), str(want + 1)]
        q1 = f"How many subsets of an {n}-element set contain element 1?"
        assert _value("subsets_with_element_one", q1, ["n1", "n2"], guesses) == str(want)
        q2 = f"Count the subsets of a size-{n} set that include a fixed marked element."
        assert _value("subsets_with_marked_element", q2, ["n1"], guesses) == str(want)


def test_square_residue_assembled_decides_like_sympy_is_quad_residue():
    seen = set()
    for m in (3, 4, 5, 7, 8, 9, 12, 16):
        for t in range(m):
            want = "solvable assembled" if is_quad_residue(t, m) else "contradiction assembled"
            assert _outcome("square_residue_assembled", _SQ.format(t=t, m=m), ["v1", "n2", "n3"]) == [want], (t, m)
            seen.add(want)
    assert seen == {"solvable assembled", "contradiction assembled"}


def test_distance_crt_sum_agrees_with_sympy_solve_congruence_and_point_distance():
    rng = random.Random(195)
    checked = 0
    for _ in range(200):
        m1, m2 = rng.choice([(3, 4), (4, 7), (5, 3), (5, 4), (9, 4), (6, 9), (4, 10)])
        r1, r2 = rng.randrange(m1), rng.randrange(m2)
        solved = solve_congruence((r1, m1), (r2, m2))
        if solved is None:
            continue
        r, mm = (int(v) for v in solved)
        a1, a2, b1, b2 = (rng.randint(0, 40) for _ in range(4))
        if (a1, a2) == (b1, b2):
            continue
        want = sympy.Point(a1, a2).distance(sympy.Point(b1, b2)) ** 2 + r
        q = _DC.format(a1=a1, a2=a2, b1=b1, b2=b2, r1=r1, m1=m1, r2=r2, m2=m2, mm=mm)
        assert _value("distance_crt_sum", q, _DC_REFS, [str(want), str(want + 1)]) == str(want)
        checked += 1
    assert checked > 100


def test_even_step_reachability_decides_like_a_search():
    seen = set()
    for s in range(0, 12):
        for t in range(s + 1, 30):
            reach, frontier = {s}, [s]
            while frontier:  # every value in a window that moves by ±2, ±4, …, ±10 reach from s
                v = frontier.pop()
                for d in range(2, 12, 2):
                    for w in (v + d, v - d):
                        if -40 <= w <= 80 and w not in reach:
                            reach.add(w)
                            frontier.append(w)
            want = "reachable" if t in reach else "unreachable"
            assert _outcome("even_step_reachability", _EV.format(s=s, t=t), ["n1", "n2"]) == [want], (s, t)
            seen.add(want)
    assert seen == {"reachable", "unreachable"}
