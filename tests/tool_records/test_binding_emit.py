"""Slot binding and the generic filler, on synthetic lane blocks.

Each test states the contract it guards: a binding is chosen over every draw
of a key (a wrong binding that is right on one draw must not win), an
exemplar decides among value-equal programs, a filled body passes the static
rules or is rejected with a code, and a Lean body plus its check theorems is
built from the lane block alone.
"""
from __future__ import annotations

from dataclasses import dataclass

import pytest

from olympiad_data.tool_records import binding as B
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.pyexec import PyExecutor

from lane_fixtures import CRT_LANE, Q


@dataclass(frozen=True)
class FakeDraw:
    stage: str
    seed: int
    lane: str
    question: str
    answer: str
    template: str = ""


@dataclass
class FakeExemplar:
    body: str
    question: str
    seed: int = 1


def lane_block(text: str):
    lane = LS.parse_lane("test", 1, text)
    assert not lane.errors, lane.errors
    return lane


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(workers=2, timeout=2.0) as e:
        yield e


# ---------------------------------------------------------------- atoms

def test_atoms_signs_operators_and_comma_groups():
    a = B.Atoms.of("Solve $−3x^2 − 5x + 6 = 0$ for the triple $(119,120,169)$.")
    assert [n.merged for n in a.nums] == ["3", "2", "5", "6", "0", "119120169"]
    assert a.signed[:3] == [True, False, False]  # the leading minus is a sign, the second a binary operator
    assert a.value("s1") == "-3" and a.value("q1") == "3"
    assert a.ops == ["**", "-", "+", "="]
    assert a.value("q6.2") == "120"
    assert a.shape == "i,i,i,i,i,c3"


def test_minus_after_latex_command_is_a_sign():
    a = B.Atoms.of(r"Reduce $n^2$ modulo 13 from the negative residue $n\equiv -3$.")
    assert a.value("s3") == "-3" and a.value("q3") == "3"


def test_escaped_plus_and_times_are_transcribed():
    assert B.Atoms.of(r"Calculate $1/3 \+ 4/6$?").ops == ["/", "+", "/"]
    assert B.Atoms.of(r"Calculate $82.2 \times 5$?").ops == ["*"]


# ---------------------------------------------------------------- inference over the key's draws

RESIDUE_LANE = """stage: 8.1
lane: converse_residue
tool: python
---
print('yes' if any((x ** 2 - #1) % #2 == 0 for x in range(#2)) else 'no')"""


def residue_draws(pairs):
    """Question states the modulus first, then the target."""
    out = []
    for i, (m, t) in enumerate(pairs, 1):
        ans = "yes" if any((x * x - t) % m == 0 for x in range(m)) else "no"
        out.append(FakeDraw("8.1", i, "converse_residue", f"Use the square table modulo {m} to test target {t}.", ans))
    return out


def test_binding_follows_meaning_not_question_order(ex):
    lane = lane_block(RESIDUE_LANE)
    draws = residue_draws([(8, 5), (10, 9), (7, 2), (11, 3), (13, 4), (9, 7), (12, 1), (15, 6), (14, 11), (16, 9)])
    kd = B.KeyDraws(lane, "k", draws)
    status, entry = B.infer_python_key(kd, {"converse_residue": ("label", None)}, ex, [])
    assert status == "bound", entry
    assert entry["slots"] == {"#1": "q2", "#2": "q1"}  # the target is the question's second number


def test_one_draw_cannot_decide_a_label_lane(ex):
    # on (8, 4) both bindings print "yes": one draw leaves two programs
    lane = lane_block(RESIDUE_LANE)
    kd = B.KeyDraws(lane, "k", residue_draws([(8, 4)]))
    status, reason = B.infer_python_key(kd, {"converse_residue": ("label", None)}, ex, [])
    assert status == "unbound" and "different programs" in reason


def test_symmetric_slots_take_question_order(ex):
    lane = lane_block("stage: 2.3\nlane: m\ntool: python\n---\nprint(#1 * #2)")
    draws = [FakeDraw("2.3", i, "m", f"Compute {a} × {b}.", str(a * b)) for i, (a, b) in
             enumerate([(12, 7), (31, 4), (9, 22), (5, 67), (44, 3), (18, 18), (7, 90), (61, 2)], 1)]
    status, entry = B.infer_python_key(B.KeyDraws(lane, "k", draws), {"m": ("int", None)}, ex, [])
    assert status == "bound" and entry["slots"] == {"#1": "q1", "#2": "q2"} and entry["source"] == "question-order tie-break"


def test_exemplar_decides_and_a_wrong_exemplar_unbinds(ex):
    lane = lane_block("stage: 2.3\nlane: m\ntool: python\n---\nprint(#1 * #2)")
    draws = [FakeDraw("2.3", i, "m", f"Compute {a} × {b}.", str(a * b)) for i, (a, b) in enumerate([(12, 7), (31, 4)], 1)]
    kd = B.KeyDraws(lane, "k", draws)
    good = FakeExemplar("print(7 * 12)", "Compute 12 × 7.")
    status, entry = B.infer_python_key(kd, {"m": ("int", None)}, ex, [good])
    assert status == "bound" and entry["slots"] == {"#1": "q2", "#2": "q1"} and entry["source"] == "exemplar"
    bad = FakeExemplar("print(12 * 8)", "Compute 12 × 7.")
    status, reason = B.infer_python_key(kd, {"m": ("int", None)}, ex, [bad])
    assert status == "unbound"


def test_operator_binding_and_alternatives(ex):
    lane = lane_block("stage: 3.3\nlane: f\ntool: python\n---\n"
                      "from fractions import Fraction\nprint(Fraction(#q1, #q2) @1 Fraction(#q3, #q4))")
    draws = [FakeDraw("3.3", i, "f", f"Calculate ${a}/{b} − {c}/{d}$?", ans) for i, (a, b, c, d, ans) in
             enumerate([(1, 2, 1, 3, "1/6"), (3, 4, 1, 6, "7/12"), (5, 6, 1, 4, "7/12")], 1)]
    status, entry = B.infer_python_key(B.KeyDraws(lane, "k", draws), {"f": ("rational", None)}, ex, [])
    assert status == "bound" and entry["slots"]["@1"] == "o2"
    # the drafted binding, written as the lane's `bind:` line, fills the same body through the emitter
    v22 = lane_block("stage: 3.3\nlane: f\ntool: python\ntype: rational\nbind: @1=o2\n---\n"
                     "from fractions import Fraction\nprint(Fraction(#q1, #q2) @1 Fraction(#q3, #q4))")
    em = E.emit(v22, "Calculate $2/5 − 1/7$?", "9/35")
    assert em.body == "from fractions import Fraction\nprint(Fraction(2, 5) - Fraction(1, 7))"
    assert em.typing == ("rational", None) and em.kind == "value"


# ---------------------------------------------------------------- the emitter's static rules (v2.2 blocks)

def test_emitter_rejects_ungrounded_and_float():
    lane = lane_block("stage: 4.4.3\nlane: d\ntool: python\ntype: rational\n---\nfrom fractions import Fraction\nprint(Fraction('#q1') * #q2)")
    with pytest.raises(E.EmitError) as e:
        E.emit(lane, "Calculate $3 \\times 82.2$?", "246.6")
    assert e.value.code == "fill_error" and "float literal" in e.value.detail
    lane2 = lane_block("stage: 2.3\nlane: m\ntool: python\ntype: int\nbind: #1=q1\n---\nprint(#1 * #1)")
    with pytest.raises(E.EmitError) as e:
        E.emit(lane2, "Compute 12 × 7.", "84")
    assert e.value.code == "ungrounded"


def test_emitter_needs_a_type():
    lane = lane_block("stage: 2.3\nlane: m\ntool: python\n---\nprint(#q1 * #q2)")
    with pytest.raises(E.EmitError) as e:
        E.emit(lane, "Compute 12 × 7.", "84")
    assert e.value.code == "lane_typing_missing"


def test_record_bytes():
    rec = E.render_record("Q? In Python.", "python", "print(1)", "1")
    assert rec == "Q? In Python.\n<|tool|>python\nprint(1)\n<|/tool|>\n<|A|>1<|/A|><|endoftext|>"


# ---------------------------------------------------------------- Lean: body and check theorems

def test_lean_value_body_and_checks():
    lane = lane_block(CRT_LANE)
    em = E.emit(lane, Q, "16 mod 30")
    assert em.body == ("import Mathlib\n"
                       "theorem t : (∀ x : ℕ, x % 10 = 6 ∧ x % 15 = 1 ↔ x % 30 = 16) ∧ 16 < 30 := by\n"
                       "  constructor <;> omega")
    assert em.kind == "value" and em.typing == ("record", "$0 mod $1 => ($0, $1)")
    extra, names = E.check_theorems(lane, em)
    assert names == ("t", "u", "ht", "r1")
    assert "theorem u : ∀ (v1 : ℕ) (v2 : ℕ), ((∀ x : ℕ, x % 10 = 6 ∧ x % 15 = 1 ↔ x % v2 = v1) ∧ v1 < v2) → v1 = 16 ∧ v2 = 30 := by" in extra
    assert "theorem r1 : ¬ (∀ x : ℕ, x % 10 = 6 ∧ x % 15 = 1 ↔ False) := by\n  exact fun h => (h 16).1 ((t.1 16).2 (by decide +kernel))" in extra


def test_lean_verdict_body_and_checks():
    lane = lane_block(CRT_LANE)
    q = r"Analyze the non-coprime CRT system $x\equiv 3\pmod{6}$, $x\equiv 0\pmod{8}$."
    em = E.emit(lane, q, "no solution")
    assert em.body.split("\n")[1:] == ["theorem t : ∀ x : ℕ, x % 6 = 3 ∧ x % 8 = 0 ↔ False := by",
                                        "  intro x", "  exact iff_false_intro (by omega)"]
    assert em.kind == "verdict" and em.typing == ("label", None)
    extra, names = E.check_theorems(lane, em)
    assert names == ("t", "rv", "htrv")
    assert extra.startswith("theorem rv : ¬ (∃ (v1 : ℕ) (v2 : ℕ), (∀ x : ℕ, x % 6 = 3 ∧ x % 8 = 0 ↔ x % v2 = v1) ∧ v1 < v2) := by")


def test_lean_outcome_without_proof_is_rejected():
    lane = lane_block("\n".join(ln for ln in CRT_LANE.split("\n") if not ln.startswith("proof: (value)")))
    with pytest.raises(E.EmitError) as e:
        E.emit(lane, Q, "16 mod 30")
    assert e.value.code == "no_proof"


def test_lean_statement_must_ground_every_question_number():
    lane = lane_block(CRT_LANE.replace("bind: #1=q2 #2=q1 #3=q4 #4=q3", "bind: #1=q2 #2=q1 #3=q2 #4=q1"))
    with pytest.raises(E.EmitError) as e:
        E.emit(lane, Q, "6 mod 10")
    assert e.value.code == "ungrounded"


def test_lean_exemplar_binding():
    lane = lane_block(CRT_LANE)
    sig = "theorem t : (∀ x : ℕ, x % 10 = 6 ∧ x % 15 = 1 ↔ x % 30 = 16) ∧ 16 < 30 := by"
    ex_ = FakeExemplar("import Mathlib\n" + sig + "\n  constructor <;> omega", Q)
    status, entry = B.infer_lean_key(B.KeyDraws(lane, "k", []), [ex_], lambda e: ["16", "30"])
    assert status == "bound" and entry["slots"] == {"#1": "q2", "#2": "q1", "#3": "q4", "#4": "q3"}


LABEL_PY = "\n".join([
    "stage: 8.6", "lane: no_solution integer_family", "tool: python", "type: record",
    "type: no integer solutions => label", "read: x = $0 + $1t, y = $2 - $3t => ($0 + $1 * t, $2 - $3 * t)",
    "---", "import sympy", "t = sympy.symbols('t')", "x, y, g = sympy.gcdex(#q1, #q2)",
    "print((x * #q3 // g + #q2 // g * t, y * #q3 // g - #q1 // g * t) if #q3 % g == 0 else 'no integer solutions')",
])


def test_python_label_outcome_is_a_value_record_typed_as_a_label():
    """STYLE §8.1: a Python record is always `kind: value`; its label guess is
    read with the label's type, not the value type (S22 fill_python fix)."""
    em = E.emit(lane_block(LABEL_PY), "Solve in integers: $18x+27y=92$.", "no integer solutions")
    assert em.kind == "value" and em.outcome == "no integer solutions" and em.typing == ("label", None)
    em = E.emit(lane_block(LABEL_PY), "Solve in integers: $18x+27y=90$.", "x = −5 + 3t, y = 5 − 2t")
    assert em.kind == "value" and em.typing[0] == "record"
