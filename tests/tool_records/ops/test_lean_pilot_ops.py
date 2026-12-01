"""Spec 03 T-403: the pilot Lean ops (`ops/lean.py`, `LEAN_OPS`).

Each op compiles a real draw of 14.3 or 25.16 to the body, `u` and `ht` the
template lane wrote for that draw (pinned below from the template lanes at
HEAD a25720c). The full comparison, seeds 1-400 plus the 11 rare
`injective_collapse` surfaces, is `ignored/spec03/s3-ln/t403.py` and
`t403_rare.py` (768 + 11 draws, every body and check equal, every one
accepted by the kernel on the 3070). S3-LQ (2026-10-01) then dropped the two
hypotheses the proofs never used, `Set.MapsTo` of the surjective lane and
`Set.BijOn` of the bijective lane (DESIGN-GUIDE N-15, N-15b: the kernel
printed an unused-variable warning as the response); the pinned bodies below
are those forms, admitted on the 3070 with an empty response
(`ignored/spec03/s3-lq/after_lq/b14/`).
"""
from __future__ import annotations

import pytest

from olympiad_data.core.record_format import lean_answer_marks
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL

INJ = r"""stage: 14.3
lane: injective_collapse
tool: lean
kind: value
type: rational
hole-type: ℝ
declare: functions=f
op: search('is one-to-one and', q) => injective_collapse(m2)
op: injective_collapse(m1)"""
SURJ = r"""stage: 14.3
lane: surjective_missing_preimage
tool: lean
kind: value
type: int
hole-type: ℕ
op: search(' on \\$', q) => onto_missing_value(n1, n2, n3, n1, n2, n3, n4, n5, n6, n7, n8)
op: onto_missing_value(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11)"""
BIJ = r"""stage: 14.3
lane: bijective_inverse_lookup
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('preimage of', q) => bijection_preimage(n1, n2, n3, n7, n8, n9, n10, n11, n12, n13)
op: search('to solve', q) => table_bijection_solve(v2, n1, n2, n3, n4, n5, n6, n7)
op: search('f\\^\\{-1\\}', q) => table_bijection_preimage(n1, n2, n3, n4, n5, n6, n8)
op: search('unique input', q) => table_bijection_preimage(n2, n3, n4, n5, n6, n7, n1)
wording: 1"""
LEAST = r"""stage: 25.16
lane: least_composite_witness
tool: lean
kind: value
type: int
hole-type: ℕ
op: least_not_prime(m1)"""

TABLE = ("ext n\n  constructor\n  · rintro ⟨rfl | rfl | rfl, h4⟩ <;> simp_all\n  · rintro rfl\n    simp_all")
CASES = [
    (INJ, "An injective function satisfies $f(9x-7)=f(-x+9)$. Solve for $x$.", "8/5",
     "theorem t (f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) (h2 : f (9 * x - 7) = f (-x + 9)) : x = 8 / 5 := by\n"
     "  have h3 := h1 h2\n  linarith", "8 / 5"),
    (INJ, "If $f$ is one-to-one and $f(9x+8)=f(-5x+9)$, find $x$.", "1/14",
     "theorem t (f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) (h2 : f (9 * x + 8) = f (-5 * x + 9)) : x = 1 / 14 := by\n"
     "  have h3 := h1 h2\n  linarith", "1 / 14"),
    (SURJ, r"Use onto-ness for $f:\{0,1,2\}\to\{0,1,2\}$ with f(0)=2, f(2)=1 to find $f(1)$.", "0",
     "theorem t (f : ℕ → ℕ) (h1 : Set.SurjOn f {0, 1, 2} {0, 1, 2}) (h2 : f 0 = 2) "
     "(h3 : f 2 = 1) : f 1 = 0 := by\n"
     "  obtain ⟨n, h4, h5⟩ := h1 (show (0 : ℕ) ∈ ({0, 1, 2} : Set ℕ) by simp)\n"
     "  rcases h4 with rfl | rfl | rfl <;> simp_all", "0"),
    (SURJ, r"Given surjective $f$ on $\{0,1,2\}$ with f(0)=1, f(1)=0, determine $f(2)$.", "2",
     "theorem t (f : ℕ → ℕ) (h1 : Set.SurjOn f {0, 1, 2} {0, 1, 2}) (h2 : f 0 = 1) "
     "(h3 : f 1 = 0) : f 2 = 2 := by\n"
     "  obtain ⟨n, h4, h5⟩ := h1 (show (2 : ℕ) ∈ ({0, 1, 2} : Set ℕ) by simp)\n"
     "  rcases h4 with rfl | rfl | rfl <;> simp_all", "2"),
    (BIJ, "For the one-to-one, onto table f(0)=1, f(1)=0, f(2)=2, determine $f^{-1}(2)$.", "2",
     "theorem t (f : ℕ → ℕ) (h1 : f 0 = 1) (h2 : f 1 = 0) (h3 : f 2 = 2) : "
     "{v ∈ ({0, 1, 2} : Set ℕ) | f v = 2} = {2} := by\n  " + TABLE, "2"),
    (BIJ, "Find the unique input mapped to 1 by the bijection f(0)=0, f(1)=1, f(2)=2.", "1",
     "theorem t (f : ℕ → ℕ) (h1 : f 0 = 0) (h2 : f 1 = 1) (h3 : f 2 = 2) : "
     "{v ∈ ({0, 1, 2} : Set ℕ) | f v = 1} = {1} := by\n  " + TABLE, "1"),
    (BIJ, r"A bijection $f:\{0,1,2\}\to\{0,1,2\}$ has f(0)=0, f(1)=1, f(2)=2. Find the preimage of 2.", "2",
     "theorem t (f : ℕ → ℕ) (h1 : f 0 = 0) (h2 : f 1 = 1) (h3 : f 2 = 2) : "
     "{v ∈ ({0, 1, 2} : Set ℕ) | f v = 2} = {2} := by\n  " + TABLE, "2"),
    (BIJ, "Use the finite bijection f(0)=1, f(1)=2, f(2)=0 to solve $f(x)=2$.", "1",
     "theorem t (f : ℕ → ℕ) (h1 : f 0 = 1) (h2 : f 1 = 2) (h3 : f 2 = 0) : "
     "{x ∈ ({0, 1, 2} : Set ℕ) | f x = 2} = {1} := by\n  " + TABLE, "1"),
    (LEAST, "What is the smallest natural n such that $n^2+7n+149$ is not prime?", "5",
     "theorem t : IsLeast {n : ℕ | ¬ Nat.Prime (n ^ 2 + 7 * n + 149)} 5 := by\n  constructor\n  · norm_num\n"
     "  · intro n h1\n    by_contra h2\n    rw [not_le] at h2\n    interval_cases n\n    all_goals exact absurd h1 (by norm_num)", "5"),
]


def lane(text: str):
    return LS.parse_lane(None, 1, text + "\n---")


@pytest.mark.parametrize("block, question, guess, theorem, value", CASES)
def test_the_op_writes_the_template_lane_body_and_weighs_its_value(block, question, guess, theorem, value):
    ln = lane(block)
    filled, typing, op = LL.compile_lean_lane(ln, question, guess)
    assert filled.body == "import Mathlib\n" + theorem
    assert filled.holes == [value] and typing == (ln.value_type(), None)
    em = E.Emitted(filled.body, "lean", filled.outcome, "value", typing, filled, op)
    marks = LL.answer_marks(ln, em, question)
    assert marks.rule == "value_hole" and [filled.body[a:b] for a, b in marks.spans] == [value]
    assert marks == lean_answer_marks(filled.body, "value", op.statement.signature,
                                      holes=LL._hole_triples(op.statement.match))


def test_the_checks_beside_t_are_the_template_lanes():
    _, _, op = LL.compile_lean_lane(lane(INJ), CASES[0][1], "8/5")
    assert E.lean_op_theorems(op) == (
        "theorem u : ∀ (v1 : ℝ), (∀ (f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) (h2 : f (9 * x - 7) = f (-x + 9)), "
        "x = v1) → v1 = 8 / 5 := by\n  intro v1 h\n  have h3 := h id Function.injective_id (8 / 5) (by norm_num)\n  linarith\n"
        "theorem ht : type_of% (fun v1 => ∀ (f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) "
        "(h2 : f (9 * x - 7) = f (-x + 9)), x = v1) = (ℝ → Prop) := rfl", ("t", "u", "ht"))
    _, _, op = LL.compile_lean_lane(lane(SURJ), CASES[2][1], "0")
    text, names = E.lean_op_theorems(op)
    assert names == ("t", "u", "ht")
    assert ("  have h4 := h (fun n : ℕ => [2, 0, 1].getD n 0) "
            "(by simp [Set.SurjOn, Set.subset_def]) rfl rfl\n  simp at h4\n  omega") in text
    _, _, op = LL.compile_lean_lane(lane(BIJ), CASES[7][1], "1")
    text, _ = E.lean_op_theorems(op)
    assert ("  have h4 := h (fun n : ℕ => [1, 2, 0].getD n 0) rfl rfl rfl\n"
            "  have h5 : 1 ∈ {v ∈ ({0, 1, 2} : Set ℕ) | [1, 2, 0].getD v 0 = 2} := by simp\n"
            "  rw [h4] at h5\n  exact h5.symm") in text
    _, _, op = LL.compile_lean_lane(lane(LEAST), CASES[8][1], "5")
    assert E.lean_op_theorems(op)[0].startswith(
        "theorem u : ∀ (v1 : ℕ), (IsLeast {n : ℕ | ¬ Nat.Prime (n ^ 2 + 7 * n + 149)} v1) → v1 = 5 := by\n"
        "  intro v1 h\n  exact h.unique t")


@pytest.mark.parametrize("edit, code", [
    (("op: injective_collapse(m1)", "op: injective_collapse(n1)"), "op_arg_type"),
    (("op: injective_collapse(m1)", "op: injective_collapse(m1, m1)"), "op_arity"),
    (("op: injective_collapse(m1)", "op: injective_glue(m1)"), "unknown_op"),
    (("hole-type: ℝ", "hole-type: ℚ"), "op_typing_mismatch"),
    (("type: rational", "type: int"), "op_typing_mismatch"),
])
def test_a_lane_the_op_does_not_fit_is_refused_by_name(edit, code):
    ln = lane(INJ.replace(*edit))
    with pytest.raises(LL.LeanOpError) as exc:
        LL.compile_lean_lane(ln, CASES[0][1], "8/5")
    assert exc.value.code == code
    assert LL.lean_static_problems(ln) and not LL.lean_static_problems(lane(INJ))


def test_an_injective_span_that_is_not_f_of_both_sides_is_refused():
    with pytest.raises(LL.LeanOpError, match="is not a call of one argument"):
        LL.compile_lean_lane(lane(INJ), "Use injectivity to solve $9x-7=-x+9$.", "8/5")
    with pytest.raises(LL.LeanOpError, match="is not an equation f"):
        LL.compile_lean_lane(lane(INJ), "Use injectivity to solve $f(9x-7)<f(-x+9)$.", "8/5")
    with pytest.raises(LL.LeanOpError, match="one function"):
        LL.compile_lean_lane(lane(INJ.replace("functions=f", "functions=f,g")),
                             "Use injectivity to solve $f(9x-7)=g(-x+9)$.", "8/5")


def test_a_table_whose_inputs_are_not_0_to_2_is_refused():
    """The `u` witness builds `f` as a list indexed by the input, which reads the table only on 0, 1, 2."""
    with pytest.raises(LL.LeanOpError, match="are not 0..2"):
        LL.compile_lean_lane(lane(BIJ), "Find the unique input mapped to 1 by the bijection f(1)=0, f(2)=1, f(3)=2.", "2")
    with pytest.raises(LL.LeanOpError, match="is not 0..2"):
        LL.compile_lean_lane(lane(SURJ), r"Given surjective $f$ on $\{1,2,3\}$ with f(1)=1, f(2)=3, determine $f(3)$.", "2")


def test_a_stated_domain_that_is_not_the_table_inputs_is_refused():
    """The preimage set ranges over the stated domain; the lookup decides it
    only when the table states `f` on every element of that domain."""
    q = r"A bijection $f:\{0,1,3\}\to\{0,1,2\}$ has f(0)=0, f(1)=1, f(2)=2. Find the preimage of 2."
    with pytest.raises(LL.LeanOpError, match="is not the table's inputs"):
        LL.compile_lean_lane(lane(BIJ), q, "2")


def test_an_unreadable_guess_is_refused():
    with pytest.raises(LL.LeanOpError) as exc:
        LL.compile_lean_lane(lane(SURJ), CASES[2][1], "zero")
    assert exc.value.code == "guess_unreadable"
