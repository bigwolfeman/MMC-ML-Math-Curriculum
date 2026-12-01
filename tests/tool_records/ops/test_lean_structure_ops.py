"""W-L2 (maintainer ruling dN, 2026-10-05): a Lean op takes a question structure (`dN`) whole.

`lean.structure_terms` reads one flat list or set of integers the question states (`S={5,-30,66,55}`) as Lean
literals in the question's order; `lean.set_literal` writes them as `({…} : Set T)`. The 26.1 and 26.7 op lanes
(`least_of_set`, `greatest_of_set`) take a set of 4 to 7 elements on one op line, which a fixed list of `nN`
references could not. The pinned bodies are the template lanes' bodies for the same draws (seeds 1, 47, 244 of
26.1 and 36 of 26.7, the records of `proof-machinery.md`).
"""
from __future__ import annotations

import pytest

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import transcribe as T


def _d1(question: str):
    return T.transcribe(question).ref("d1")


@pytest.mark.parametrize("question, carrier, want", [
    ("Recompute the least element of S={5,-30,66,55} over the explicit set.", "ℤ", ["5", "-30", "66", "55"]),
    ("S={88,59,-44,30,-35,-21,24}. Anchor the induction/descent at the least element of S.", "ℤ",
     ["88", "59", "-44", "30", "-35", "-21", "24"]),
    ("Show y0=21 is not extremal in S={1,6,21,73} via a strictly closer witness.", "ℕ", ["1", "6", "21", "73"]),
])
def test_a_structure_reads_whole_in_the_question_order(question, carrier, want):
    terms = LL.structure_terms(_d1(question), carrier)
    assert [t.text for t in terms] == want
    assert [t.prec for t in terms] == [LL.NEG if w.startswith("-") else LL.ATOM for w in want]
    assert LL.set_literal(terms, carrier).text == "({" + ", ".join(want) + "} : Set " + carrier + ")"


@pytest.mark.parametrize("question, carrier, why", [
    ("Let S={5,-30,66}. Find the least element of S.", "ℕ", "is not in ℕ"),             # a negative element
    ("Let S={a,b,c}. Find the least element of S.", "ℤ", "is not a number"),            # names
    ("Let S={1/2,3,4}. Find the least element of S.", "ℤ", "is not an integer"),        # a fraction
    ("Let S={{1,2},{3}}. Find the least element of S.", "ℤ", "is not a number"),        # a nested group
    ("Let S={1,2,3}. Find the least element of S.", "ℚ", "integers of ℕ or ℤ"),         # another carrier
    ("Let S={x: 1, y: 2}. Find the least element of S.", "ℤ", "not a flat list or set"),  # a map
    ("Let S={}. Find the least element of S.", "ℤ", "is empty"),                        # no extremum
])
def test_a_structure_that_is_not_a_flat_set_of_carrier_integers_is_refused(question, carrier, why):
    atom = _d1(question)  # the transcriber reads every one of these; the refusal, and its reason, are the op's
    with pytest.raises(LL.LeanOpError) as exc:
        LL.structure_terms(atom, carrier)
    assert exc.value.code == "op_arg_type"
    assert why in exc.value.detail


def test_a_number_reference_is_not_a_structure():
    atoms = T.transcribe("Let S={1,2,3}. Find the least element of S.")
    with pytest.raises(LL.LeanOpError) as exc:
        LL.structure_terms(atoms.ref("n1"), "ℤ")
    assert exc.value.code == "op_arg_type"


def test_an_op_param_kind_outside_the_lean_kinds_is_refused_at_registration():
    with pytest.raises(LL.LeanBuildError) as exc:
        LL._lean_op("w_l2_probe_formula", ("f",), "int", "ℕ", "a formula has no Lean reading")(lambda a, v: None)
    assert exc.value.code == "op_params"
    assert "w_l2_probe_formula" not in LL.LEAN_OPS
    assert LL.LEAN_PARAM_KINDS == ("m", "n", "v", "d", "e")


PINS = [
    ("least_of_set", "Recompute the least element of S={5,-30,66,55} over the explicit set.", -30,
     "import Mathlib\ntheorem t : IsLeast ({5, -30, 66, 55} : Set ℤ) (-30) := by\n  constructor <;> simp [lowerBounds]"),
    ("least_of_set", "S={50,81,56,86}. Anchor the induction/descent at the least element of S.", 50,
     "import Mathlib\ntheorem t : IsLeast ({50, 81, 56, 86} : Set ℤ) 50 := by\n  constructor <;> simp [lowerBounds]"),
    ("least_of_set", "S={88,59,-44,30,-35,-21,24}. Anchor the induction/descent at the least element of S.", -44,
     "import Mathlib\ntheorem t : IsLeast ({88, 59, -44, 30, -35, -21, 24} : Set ℤ) (-44) := by\n"
     "  constructor <;> simp [lowerBounds]"),
    ("greatest_of_set", "Show y0=21 is not extremal in S={1,6,21,73} via a strictly closer witness.", 73,
     "import Mathlib\ntheorem t : IsGreatest ({1, 6, 21, 73} : Set ℕ) 73 := by\n  constructor <;> simp [upperBounds]"),
]


def _value(op: str, v: int):
    return [LL.Lit(str(v))] if LL.LEAN_OPS[op].comparator is LL.LANE_TYPED else v


@pytest.mark.parametrize("op, question, value, body", PINS, ids=[f"{p[0]}-{p[2]}" for p in PINS])
def test_the_set_ops_write_the_template_records(op, question, value, body):
    built = LL.LEAN_OPS[op].build([_d1(question)], _value(op, value))
    assert built.statement.body(list(built.proof)) == body
    assert built.statement.uniqueness_proof == "  intro v1 h\n  exact h.unique t"


@pytest.mark.parametrize("op, question, value, body", PINS, ids=[f"{p[0]}-{p[2]}" for p in PINS])
def test_the_set_ops_refuse_a_value_that_is_not_the_extremum(op, question, value, body):
    with pytest.raises(LL.LeanOpError) as exc:
        LL.LEAN_OPS[op].build([_d1(question)], _value(op, value + 1))
    assert exc.value.code == "value_disagrees"


def test_the_26_1_and_26_7_lanes_are_op_lanes_on_the_structure():
    from olympiad_data.tool_records import family as F

    fam = F.load_family([p for p in F.family_files() if "band-24-27" in str(p)])
    for stage, op in (("26.1", "least_of_set"), ("26.7", "greatest_of_set")):
        lane = fam.blocks[(stage, "core")]["lean"]
        assert lane.is_op_lane, stage
        assert [ln.call[1] for ln in lane.op_lines] == [op]
        assert lane.op_lines[0].call[2] == (("ref", "d1"),), lane.op_lines[0].call


def test_lane_spec_reads_the_structure_the_op_reads():
    """`dN` is `lane_spec.question_structures`, the reader the Python `&k` slot uses; no second reader."""
    q = "S={88,59,-44,30,-35,-21,24}. Anchor the induction/descent at the least element of S."
    assert _d1(q).text == LS.question_structures(q)[0].text
