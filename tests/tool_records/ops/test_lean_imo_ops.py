"""Spec 03 W-P30: the Lean ops of band 30 (`ops/lean_imo.py`).

`fixtures/lean_imo_pins.json` holds one admitted draw per (op, stage, op line) of the band-30 Lean op lanes, from the
AFTER admission of seeds 1-400 (`--tools lean`, kernel on the 3070), and, for 30.6, one draw per witness shape of `u`
(the cycle graph for degree 2, a circulant graph for degrees 1 and 3). The tests call each op's `build` directly.

Each op computes its value from the question's numbers and refuses a guess that names another value; the refusal
tests give every pinned draw a wrong guess. Each op also refuses references that are not an instance of the object
its proof assumes. The oracle tests compare each op's value with a computation that takes another route (sympy
substitution and expansion, a set image, sympy points, an explicit graph and its complement).
"""
from __future__ import annotations

import json
import random
from dataclasses import replace
from itertools import combinations
from math import comb
from pathlib import Path

import pytest
import sympy

from olympiad_data.core.record_format import lean_answer_marks
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import lean_imo as I
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_imo_pins.json").read_text())
IMO_OPS = sorted(n for n, o in LL.LEAN_OPS.items() if o.build.__module__ == I.__name__)


def _build(op, question, refs, value=()):
    atoms = T.transcribe(question)
    return LL.LEAN_OPS[op].build([atoms.ref(r) for r in refs], [LL.Lit(v) for v in value])


def _pin_build(pin, value=None):
    return _build(pin["op"], pin["question"], pin["refs"], pin["holes"] if value is None else value)


def _marks(built):
    st = built.statement
    body = st.body(list(built.proof))
    alts = [replace(o, holes=tuple(f"v{k}" for k in range(1, len(o.holes) + 1))).signature for _, o in built.others]
    holes = [(int(h[0]), int(h[1]), int(h[2])) for h in st.match.holes]
    return lean_answer_marks(body, st.kind, st.signature, holes=holes, alternatives=alts)


def _id(p):
    return f"{p['stage']}-{p['op']}-{p['seed']}"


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


@pytest.mark.parametrize("pin", PINS, ids=_id)
def test_every_statement_types_its_hole_as_its_op_declares(pin):
    assert list(_pin_build(pin).statement.hole_types) == LL._hole_types(LL.LEAN_OPS[pin["op"]].hole_type)


def test_the_pins_cover_every_op_and_every_witness_shape():
    assert {p["op"] for p in PINS} == set(IMO_OPS)
    assert len(IMO_OPS) == 5
    witnesses = {("cycleGraph" in p["extra"], "decide +revert" in p["extra"])
                 for p in PINS if p["op"] == "regular_complement_choose"}
    assert witnesses == {(True, False), (False, True)}


def test_every_pin_is_a_bare_tactic_proof_with_no_sorry():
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


@pytest.mark.parametrize("pin", PINS, ids=_id)
def test_an_op_refuses_a_guess_the_numbers_do_not_give(pin):
    wrong = [_wrong(h) for h in pin["holes"]]
    assert wrong != pin["holes"]
    with pytest.raises(LL.LeanOpError) as exc:
        _pin_build(pin, value=wrong)
    assert exc.value.code == "value_disagrees", exc.value


@pytest.mark.parametrize("op", IMO_OPS)
def test_a_one_hole_op_refuses_a_second_hole(op):
    pin = next(p for p in PINS if p["op"] == op)
    with pytest.raises(LL.LeanOpError) as exc:
        _pin_build(pin, value=pin["holes"] * 2)
    assert exc.value.code in ("op_typing", "op_value"), exc.value


@pytest.mark.parametrize("op,question,refs,value", [
    # a negative slope or point: the statement `a * x + b` holds only nonnegative numbers as the question writes them
    ("affine_pair_sum", "Assemble f(3)+f(4) when f(x)=-2x+5.", ["n3", "n4", "n1", "n2"], ["-4"]),
    # the references do not read the identity's 2s (a misplaced op line)
    ("square_sum_identity", "Assemble a^3+b^2 = (a-b)^2 + 2ab with a=4, b=1.", ["n1", "n2", "n3", "n4", "n5", "n6"],
     ["17"]),
    ("square_sum_identity", "Assemble a^2+b^2 = (a-b)^2 + 3ab with a=4, b=1.", ["n1", "n2", "n3", "n4", "n5", "n6"],
     ["17"]),
    # a domain that lists an element twice is no set the question means
    ("affine_finite_image", "Recompute the finite-domain image of f(x)=2x+3 over domain=(0,1,1).", ["n1", "n2", "d1"],
     ["{3, 5}"]),
    # a negative domain element is outside ℕ
    ("affine_finite_image", "Recompute the finite-domain image of f(x)=2x+3 over domain=(-1,0).", ["n1", "n2", "d1"],
     ["{1, 3}"]),
    # the exponents are not 2: the references are not the question's sum of squares
    ("squared_distance_sum", "Assemble AB^3+AC^2 for A=(0,0), B=(1,2), C=(3,4).",
     ["n1", "n2", "n3", "n4", "n5", "n6", "n7", "n8"], ["30"]),
    # C(V, 3) is not the pair count; V·d odd has no regular graph; d = V − 1 leaves an empty complement
    ("regular_complement_choose", "Assemble C(V,3) from the regular graph and its complement for vertices=6, degree=2.",
     ["n1", "n2", "n3"], ["15"]),
    ("regular_complement_choose", "Assemble C(V,2) from the regular graph and its complement for vertices=7, degree=3.",
     ["n1", "n2", "n3"], ["21"]),
    ("regular_complement_choose", "Assemble C(V,2) from the regular graph and its complement for vertices=6, degree=5.",
     ["n1", "n2", "n3"], ["15"]),
    # a degree-3 witness on 1000 vertices is past what the kernel decides
    ("regular_complement_choose",
     "Assemble C(V,2) from the regular graph and its complement for vertices=1000, degree=3.", ["n1", "n2", "n3"],
     ["499500"]),
])
def test_an_op_refuses_an_instance_its_proof_does_not_cover(op, question, refs, value):
    with pytest.raises(LL.LeanOpError) as exc:
        _build(op, question, refs, value)
    assert exc.value.code == "op_arg_type", exc.value


# ---------------------------------------------------------------- oracles (another route to each value)

def test_affine_pair_sum_agrees_with_sympy_substitution():
    rng = random.Random(30_1)
    x = sympy.Symbol("x")
    for _ in range(300):
        a, b, p, q = rng.randint(0, 999), rng.randint(0, 1000), rng.randint(1, 999), rng.randint(1, 999)
        f = a * x + b
        want = f.subs(x, p) + f.subs(x, q)
        question = f"Assemble f({p})+f({q}) when f(x)={a}x+{b}."
        built = _build("affine_pair_sum", question, ["n3", "n4", "n1", "n2"], [str(want)])
        assert built.statement.signature.endswith(f": f {p} + f {q} = {want} := by")
        assert f"f x = {a} * x + {b}" in built.statement.signature  # the `0x`, `1x` and `+0` the question writes stay
        with pytest.raises(LL.LeanOpError):
            _build("affine_pair_sum", question, ["n3", "n4", "n1", "n2"], [str(want + 1)])


def test_square_sum_identity_agrees_with_sympy_expansion():
    a_, b_ = sympy.symbols("a b")
    assert sympy.expand((a_ - b_) ** 2 + 2 * a_ * b_ - a_ ** 2 - b_ ** 2) == 0
    rng = random.Random(30_2)
    for _ in range(300):
        a, b = rng.randint(1, 1000), rng.randint(1, 1000)
        want = ((a_ - b_) ** 2 + 2 * a_ * b_).subs({a_: a, b_: b})
        question = f"Assemble a^2+b^2 = (a-b)^2 + 2ab with a={a}, b={b}."
        built = _build("square_sum_identity", question, ["n1", "n2", "n3", "n4", "n5", "n6"], [str(want)])
        assert built.statement.signature.count(f"= {want}") == 2


def test_affine_finite_image_agrees_with_a_sympy_image_set():
    x = sympy.Symbol("x")
    for s in range(0, 7):
        for i in range(0, 11):
            for n in range(2, 6):  # the question writes a domain of two or more points (2-4 drawn)
                dom = list(range(n))
                img = sympy.imageset(sympy.Lambda(x, s * x + i), sympy.FiniteSet(*dom))
                want = "{" + ", ".join(str(v) for v in sorted(img)) + "}"
                question = (f"Recompute the finite-domain image of f(x)={s}x+{i} over "
                            f"domain=({','.join(map(str, dom))}).")
                built = _build("affine_finite_image", question, ["n1", "n2", "d1"], [want])
                assert built.statement.signature.endswith(f"= {want} := by")


def test_squared_distance_sum_agrees_with_sympy_points():
    rng = random.Random(30_4)
    for _ in range(300):
        pts = [(rng.randint(0, 99), rng.randint(0, 99)) for _ in range(3)]
        a, b, c = (sympy.Point(*p) for p in pts)
        want = a.distance(b) ** 2 + a.distance(c) ** 2
        question = "Assemble AB^2+AC^2 for " + ", ".join(f"{n}=({x}, {y})" for n, (x, y) in zip("ABC", pts)) + "."
        built = _build("squared_distance_sum", question, ["n1", "n2", "n3", "n4", "n5", "n6", "n7", "n8"], [str(want)])
        assert built.statement.signature.endswith(f"= {want} := by")


def test_regular_complement_choose_and_its_witness_agree_with_an_explicit_graph():
    """For every instance the band draws, and every (V, d) up to 30 the op admits, the circulant graph `u` builds is
    simple and d-regular, and it and its complement have C(V, 2) edges together."""
    instances = {(6, 2), (6, 3), (8, 2), (8, 3), (10, 1), (10, 2), (10, 3), (12, 1), (12, 2), (100, 1), (100, 2),
                 (100, 3), (1000, 2)}
    small = {(v, d) for v in range(4, 31) for d in range(1, v - 1) if (v * d) % 2 == 0}
    for v, d in sorted(instances | small):
        question = f"Assemble C(V,2) from the regular graph and its complement for vertices={v}, degree={d}."
        built = _build("regular_complement_choose", question, ["n1", "n2", "n3"], [str(comb(v, 2))])
        if d == 2:
            assert "SimpleGraph.cycleGraph" in built.uniqueness_proof
            offs = {1}
        else:
            offs = set(I._circulant_offsets(v, d))
            assert f"({{{', '.join(str(o) for o in sorted(offs))}}} : Finset ℕ)" in built.uniqueness_proof
        if v > 100:
            continue  # the cycle graph's degree is Mathlib's lemma; the explicit count below is O(V²)
        adj = {(i, j) for i, j in combinations(range(v), 2) if (j - i) % v in offs or (i - j) % v in offs}
        deg = [sum(1 for e in adj if k in e) for k in range(v)]
        assert deg == [d] * v, (v, d)
        compl = {(i, j) for i, j in combinations(range(v), 2)} - adj
        assert len(adj) + len(compl) == comb(v, 2) and len(adj) == v * d // 2
