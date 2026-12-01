"""Spec 03 T-606 (S3-LQ): the Lean ops of bands 24-27 (`ops/lean.py`).

The bodies, checks and answer marks pinned below are the template lanes'
output for the same draws (`ignored/spec03/s3-lq/head/`, the tree before
T-606). The full comparison is `ignored/spec03/s3-lq/dumps.sh` (every draw of
bands 24-27, seeds 1-400, through the emitter with and without the
migration). The tests here pin the machinery the migration added: lane-typed
ops (the lane's `type:`/`read:` read the guess), claim ops whose computed
values sit in the statement (F-1, W-F1 2026-10-05), a last param that takes one or more
references, and the checks that refuse a reference that does not name the
question's instance (the 25.12 slot defect, lean-recipes.md §6).
"""
from __future__ import annotations

import pytest

from olympiad_data.core.record_format import lean_answer_marks
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL


def lane(text: str):
    return LS.parse_lane(None, 1, text + "\n---")


def compile_(block: str, question: str, guess: str):
    ln = lane(block)
    filled, typing, op = LL.compile_lean_lane(ln, question, guess)
    em = E.Emitted(filled.body, "lean", filled.outcome, op.statement.kind, typing, filled, op)
    return ln, filled, op, LL.answer_marks(ln, em, question)


SQUARE = """stage: 24.17
lane: core
tool: lean
kind: claim
type: record
read: $0 ∣ n^2 => $0
hole-type: ℤ
op: square_divides(n1)"""
Q_SQUARE = ("Let n be an integer divisible by 147. Squaring the hypothesis gives the target 147^2 ∣ n^2. "
            "Evaluate 147^2 and state the target.")


LEMMA = (SQUARE.replace("24.17", "24.18").replace("read: $0 ∣ n^2 => $0", "read: n^2 = $0·m^2 => $0")
         .replace("square_divides(n1)", "square_divides_lemma(n1)"))
Q_LEMMA = ("Let n be an integer with 147 ∣ n, and write n = 147m with m an integer. Give the lemma L1 that writes n^2 "
           "as a number times m^2; the target 147^2 ∣ n^2 depends on it.")
BOUNDS = (SQUARE.replace("24.17", "24.20").replace("read: $0 ∣ n^2 => $0", "read: n^2 ≥ $0, n^3 ≥ $1 => ($0, $1)")
          .replace("hole-type: ℤ", "hole-type: ℤ ; ℤ").replace("square_divides(n1)", "power_bounds_evaluated(n1)"))
Q_BOUNDS = ("An integer n satisfies n ≥ 147. Split the goal n^2 ≥ 147^2 ∧ n^3 ≥ 147^3 into two subgoals, close each, "
            "and state both bounds with the powers evaluated.")


@pytest.mark.parametrize("block, question, guess, body, weighed, witness", [
    (SQUARE, Q_SQUARE, "21,609 ∣ n^2",
     "theorem t (n : ℤ) (h1 : 147 ∣ n) : 21609 ∣ n ^ 2 := by\n  rw [show (21609 : ℤ) = 147 ^ 2 by norm_num]\n"
     "  exact pow_dvd_pow_of_dvd h1 2", ["21609"], "exact ⟨0, dvd_zero 147⟩"),
    (LEMMA, Q_LEMMA, "n^2 = 21,609·m^2",
     "theorem t (n : ℤ) (h1 : 147 ∣ n) : ∃ m : ℤ, n = 147 * m ∧ n ^ 2 = 21609 * m ^ 2 := by\n"
     "  obtain ⟨m, h2⟩ := h1\n  exact ⟨m, h2, by rw [h2]; ring⟩", ["21609"], "exact ⟨0, dvd_zero 147⟩"),
    (BOUNDS, Q_BOUNDS, "n^2 ≥ 21,609, n^3 ≥ 3,176,523",
     "theorem t (n : ℤ) (h1 : n ≥ 147) : n ^ 2 ≥ 21609 ∧ n ^ 3 ≥ 3176523 := by\n  constructor\n  · nlinarith\n"
     "  · nlinarith [sq_nonneg (n - 147)]", ["21609", "3176523"], "exact ⟨147, le_refl 147⟩"),
])
def test_an_f1_claim_states_its_evaluated_target_and_weighs_the_value_there(block, question, guess, body, weighed,
                                                                             witness):
    """F-1 (maintainer 2026-10-05): 24.17, 24.18 and 24.20 state the evaluated target;
    the answer weight sits on the computed value in the statement, and no
    `have` parks it (lean-recipes.md §4)."""
    _, filled, op, marks = compile_(block, question, guess)
    assert filled.body == "import Mathlib\n" + body
    assert filled.outcome == LS.CLAIM_OUTCOME and filled.holes == weighed
    assert marks.rule == "claim_statement_hole" and [filled.body[a:b] for a, b in marks.spans] == weighed
    sig_end = filled.body.index(" := by\n")
    assert all(b <= sig_end for _, b in marks.spans)  # every span in the theorem line
    hyp = "147 ∣ n" if "∣ n)" in filled.signature else "n ≥ 147"
    assert E.lean_op_theorems(op) == (f"theorem w : ∃ (n : ℤ), ({hyp}) := by\n  {witness}", ("t", "w"))


@pytest.mark.parametrize("block, question, guess", [
    (SQUARE, Q_SQUARE, "21,608 ∣ n^2"),
    (LEMMA, Q_LEMMA, "n^2 = 21,610·m^2"),
    (BOUNDS, Q_BOUNDS, "n^2 ≥ 21,608, n^3 ≥ 3,176,523"),  # true, and `nlinarith` proves it: the op must refuse
    (BOUNDS, Q_BOUNDS, "n^2 ≥ 21,609, n^3 ≥ 3,176,522"),
])
def test_an_f1_claim_refuses_a_value_the_question_does_not_give(block, question, guess):
    """No uniqueness theorem pins a claim's hole, so the op computes k² and k³
    from the question and refuses any other guess (`value_disagrees`)."""
    with pytest.raises(LL.LeanOpError) as exc:
        compile_(block, question, guess)
    assert exc.value.code == "value_disagrees"


def test_a_claim_with_no_computed_value_weighs_nothing():
    block = """stage: 24.21
lane: core
tool: lean
kind: claim
type: label
op: search('n[*^]', q) => even_power_nonneg_n(n1, n2)
op: search('k[*^]', q) => even_power_nonneg_k(n1, n2)"""
    q = "For all integers k, show k^6 ≥ 0: introduce a fresh k and discharge the goal."
    _, filled, op, marks = compile_(block, q, "k^6 ≥ 0")
    assert filled.body == ("import Mathlib\ntheorem t : ∀ k : ℤ, k ^ 6 ≥ 0 := by\n  intro k\n"
                           "  have h1 : (6 : ℕ) = 3 + 3 := by decide +kernel\n  exact Even.pow_nonneg ⟨3, h1⟩ k")
    assert (marks.rule, marks.spans) == ("claim_restated", ())
    assert E.lean_op_theorems(op) == ("", ("t",))
    with pytest.raises(LL.LeanOpError) as exc:
        compile_(block, "For all integers k, show k^7 ≥ 0: introduce a fresh k and discharge the goal.", "k^7 ≥ 0")
    assert exc.value.code == "op_arg_type" and "odd" in exc.value.detail


def test_the_square_form_op_writes_every_number_of_the_247_answer():
    """24.7 answers the square form `v^e=(v^(e/2))^2>=0` (W-DSLB, 2026-11-06), so its body states that
    square: `Even.pow_nonneg` holds no `2` and fails L58. e = 2 writes the base bare, as the answer does."""
    block = """stage: 24.7
lane: core
tool: lean
kind: claim
type: label
op: search('(?<![a-z])n\\\\^', q) => even_power_square_n(n1, n2)
op: even_power_square_t(n1, n2)"""
    q = ("Introduce the binder of forall n:Int, n^6>=0 with a fresh eigenvariable and close the goal as a "
         "square. State n^6 as that square.")
    _, filled, _, _ = compile_(block, q, "n^6=(n^3)^2>=0")
    assert filled.body == ("import Mathlib\ntheorem t : ∀ n : ℤ, n ^ 6 ≥ 0 := by\n  intro n\n"
                           "  have h1 : n ^ 6 = (n ^ 3) ^ 2 := by ring\n  rw [h1]\n  exact sq_nonneg (n ^ 3)")
    q2 = q.replace("n:Int, n^6", "t:Int, t^2").replace("State n^6", "State t^2")
    _, filled, _, _ = compile_(block, q2, "t^2=(t)^2>=0")
    assert "have h1 : t ^ 2 = (t) ^ 2 := by ring" in filled.body and filled.body.endswith("exact sq_nonneg (t)")
    with pytest.raises(LL.LeanOpError) as exc:
        compile_(block, q.replace("n^6", "n^7"), "n^7>=0")
    assert exc.value.code == "op_arg_type"


def test_a_lane_typed_op_reads_a_two_value_guess_with_the_lanes_read_line():
    block = """stage: 24.11
lane: core
tool: lean
kind: value
type: record
read: $0>=$1 => ($0, $1)
hole-type: ℝ ; ℝ
op: search('with a', q) => amgm_square_pair(n2, n3)
op: amgm_square_pair(n1, n2)"""
    q = "Apply AM-GM to a=121, b=225 after checking nonnegativity of both operands."
    _, filled, op, marks = compile_(block, q, "346>=330")
    assert filled.body == ("import Mathlib\ntheorem t : (121 : ℝ) + 225 = 346 ∧ 2 * √(121 * 225) = 330 ∧ "
                           "2 * √(121 * 225) ≤ 121 + 225 := by\n"
                           "  rw [show (121 : ℝ) * 225 = 165 ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]\n  norm_num")
    assert [filled.body[a:b] for a, b in marks.spans] == ["346", "330"] and marks.rule == "value_hole"
    assert E.lean_op_theorems(op)[0].startswith(
        "theorem u : ∀ (v1 : ℝ) (v2 : ℝ), ((121 : ℝ) + 225 = v1 ∧ 2 * √(121 * 225) = v2 ∧ 2 * √(121 * 225) ≤ "
        "121 + 225) → v1 = 346 ∧ v2 = 330 := by\n  intro v1 v2 h\n  exact ⟨h.1.symm.trans t.1, h.2.1.symm.trans t.2.1⟩")
    with pytest.raises(LL.LeanOpError) as exc:  # 121 * 226 is not a square: `Real.sqrt_sq` would not apply
        compile_(block, "Apply AM-GM to a=121, b=226 after checking nonnegativity of both operands.", "347>=330")
    assert exc.value.code == "op_arg_type"


EUCLID = """stage: 25.22
lane: euclid_witness
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('\\\\[\\\\d+, \\\\d+\\\\]', q) => euclid_witness(n1, n2)
op: search('\\\\[\\\\d+, \\\\d+, \\\\d+\\\\]', q) => euclid_witness(n1, n2, n3)
op: euclid_witness(n1, n2, n3, n4)"""


@pytest.mark.parametrize("question, guess, statement", [
    ("Euclid's argument for the prime list [3, 13]: compute N = (their product) + 1 and show that N mod p = 1 "
     "for every p in the list.", "40", "3 * 13 + 1 = 40 ∧ ∀ p ∈ ({3, 13} : Finset ℕ), 40 % p = 1"),
    ("For the primes [43, 41, 47, 3], give the Euclid witness N = product + 1, and certify that N leaves "
     "remainder 1 modulo each listed prime.", "248,584",
     "43 * 41 * 47 * 3 + 1 = 248584 ∧ ∀ p ∈ ({43, 41, 47, 3} : Finset ℕ), 248584 % p = 1"),
])
def test_a_last_param_takes_the_rest_of_the_line(question, guess, statement):
    _, filled, _, _ = compile_(EUCLID, question, guess)
    assert filled.signature == f"theorem t : {statement} := by"


def test_a_variadic_op_refuses_too_few_references_before_any_draw():
    ln = lane(EUCLID.replace("op: euclid_witness(n1, n2, n3, n4)", "op: euclid_witness()"))
    assert any("takes 1 or more references, the line gives 0" in p for p in LL.lean_static_problems(ln))
    assert LL.lean_static_problems(lane(EUCLID)) == []


def test_the_lane_and_the_op_must_agree_on_kind_and_hole_types():
    wrong_kind = lane(SQUARE.replace("kind: claim", "kind: value"))
    assert any("writes a claim record" in p for p in LL.lean_static_problems(wrong_kind))
    wrong_type = lane(SQUARE.replace("hole-type: ℤ", "hole-type: ℕ"))
    assert any("hole-type: ℤ" in p for p in LL.lean_static_problems(wrong_type))
    no_type = lane(SQUARE.replace("hole-type: ℤ\n", ""))
    assert any("hole-type" in p for p in LL.lean_static_problems(no_type))


def test_proof_slots_and_values_must_agree():
    assert LL._fill_proof_slots(["have h : x = ?1 := by", "exact f ?(2)"], [LL.Lit("3"), LL.Lit("-2")]) == (
        ["have h : x = 3 := by", "exact f (-2)"], [(1, 0, 13, 14), (2, 1, 8, 12)])
    with pytest.raises(LL.LeanOpError, match="has slot \\?2 but the op gives 1"):
        LL._fill_proof_slots(["?2"], [LL.Lit("3")])
    with pytest.raises(LL.LeanOpError, match="the proof fills \\[1\\]"):
        LL._fill_proof_slots(["?1"], [LL.Lit("3"), LL.Lit("4")])
    assert LL._fill_proof_slots(["refine ⟨?_, ?_⟩"], []) == (["refine ⟨?_, ?_⟩"], [])  # Lean's own placeholder


FLIP = """stage: 25.12
lane: second_root_descent
tool: lean
kind: value
type: int
hole-type: ℤ
op: search('^Given the extremal pair|^Derive a pair|^Contradict', q) => vieta_flip_a(n1, n2, n3)
op: search('^Assuming|^Why can', q) => vieta_flip_a(n1, n2, n6)
op: search('^For \\\\(a\\\\^2', q) => vieta_flip_a(n4, n5, n6)"""


@pytest.mark.parametrize("question, guess, set_", [
    ("Why can't (1560,418) be the least-sum solution to (a^2+b^2)/(ab+1)=4? Flip its root and check.", "112",
     "{a : ℤ | a ≠ 1560 ∧ a ^ 2 + 418 ^ 2 = 4 * (a * 418 + 1)} = {112}"),
    ("For (a^2+b^2)/(ab+1)=k with (a,b)=(18957,2133), k=9: flip the root in a and land on a smaller pair.", "240",
     "{a : ℤ | a ≠ 18957 ∧ a ^ 2 + 2133 ^ 2 = 9 * (a * 2133 + 1)} = {240}"),
    ("Contradict the assumed minimality of (16256,1020) (k=16) via the Vieta-jump flip in a.", "64",
     "{a : ℤ | a ≠ 16256 ∧ a ^ 2 + 1020 ^ 2 = 16 * (a * 1020 + 1)} = {64}"),
])
def test_25_12_flips_the_pair_the_question_states(question, guess, set_):
    _, filled, _, marks = compile_(FLIP, question, guess)
    assert filled.signature == f"theorem t : {set_} := by"
    assert [filled.body[a:b] for a, b in marks.spans] == [guess]


def test_a_flip_whose_references_are_not_a_solution_is_refused():
    """The 25.12 template bound `#1 = q5`, `#3 = q4` on the origin wording and
    wrote `{b | b ≠ 4 ∧ 1 ^ 2 + b ^ 2 = 2 * (1 * b + 1)} = {112}` (seed 3): the
    op checks a² + b² = k(ab + 1) before it writes a statement."""
    q = "Why can't (1560,418) be the least-sum solution to (a^2+b^2)/(ab+1)=4? Flip its root and check."
    wrong = FLIP.replace("vieta_flip_a(n1, n2, n6)", "vieta_flip_b(n5, n6, n4)")
    with pytest.raises(LL.LeanOpError) as exc:
        compile_(wrong, q, "112")
    assert exc.value.code == "op_arg_type" and "does not solve" in exc.value.detail
    with pytest.raises(LL.LeanOpError) as exc:  # `(418,112)` reads as one comma run: refused, never guessed
        compile_(FLIP, "Given the extremal pair (418,112) at k=4, Vieta-jump the root in a to the smaller solution.",
                 "30")
    assert exc.value.code == "unreadable"


def test_the_flipped_pair_must_solve_the_stated_equation():
    block = """stage: 26.18
lane: vieta_root_flip
tool: lean
kind: value
type: tuple
hole-type: ℤ × ℤ
op: vieta_flip_pair(n1, n2, n5, n6)"""
    q = "(a, b)=(29, 10) solves $a^2+b^2-3ab=71$. The quadratic in a has a second root a'. What is the pair (b, a')?"
    _, filled, _, marks = compile_(block, q, "(10, 1)")
    assert filled.signature == ("theorem t : {p : ℤ × ℤ | p.1 = 10 ∧ p.2 ≠ 29 ∧ p.2 ^ 2 + 10 ^ 2 - 3 * p.2 * 10 = 71} "
                                "= {(10, 1)} := by")
    assert [filled.body[a:b] for a, b in marks.spans] == ["(10, 1)"]
    with pytest.raises(LL.LeanOpError, match="does not solve"):
        compile_(block, q.replace("=71", "=72"), "(10, 1)")


def test_the_residue_claims_use_the_recipe_form():
    """lean-recipes.md F-4/F-5: no double negation, no restated residue identity."""
    block = """stage: 25.18
lane: core
tool: lean
kind: claim
type: label
op: square_nonresidue(n2, n3)"""
    q = ("Prove by contradiction that x^2 mod 12 ≠ 11 for every integer x: assume x^2 mod 12 = 11 and exhaust "
         "the residues.")
    _, filled, _, marks = compile_(block, q, "x^2 mod 12 ≠ 11")
    assert filled.body == ("import Mathlib\ntheorem t (x : ℤ) : x ^ 2 % 12 ≠ 11 := by\n  intro h1\n"
                           "  have h2 : 0 ≤ x % 12 := Int.emod_nonneg x (by norm_num)\n"
                           "  have h3 : x % 12 < 12 := Int.emod_lt_of_pos x (by norm_num)\n"
                           "  interval_cases h4 : x % 12 <;> simp [pow_succ, Int.mul_emod, h4] at h1")
    assert marks.rule == "claim_restated"
    assert marks == lean_answer_marks(filled.body, "claim", filled.signature)


def test_a_lean_area_module_registers_its_ops_on_load(tmp_path, monkeypatch):
    """`ops/lean_<area>.py` modules register their ops when `ops.lean` loads them (one loader; no
    edit of lean.py per area). A probe package with one area module and one non-area module."""
    from olympiad_data.tool_records.ops import lean as L
    pkg = tmp_path / "probe_lean_pkg"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("")
    (pkg / "lean_probe.py").write_text(
        "from olympiad_data.tool_records.ops.lean import _lean_op\n"
        "@_lean_op('probe_area_op', ('m',), None, 'ℕ', 'loader probe')\n"
        "def _probe(args, value):\n    raise NotImplementedError\n")
    (pkg / "other.py").write_text("raise RuntimeError('a non-area module must not load')\n")
    monkeypatch.syspath_prepend(str(tmp_path))
    try:
        assert L._load_area_modules(pkg, "probe_lean_pkg") == ("lean_probe",)
        assert "probe_area_op" in L.LEAN_OPS
    finally:
        L.LEAN_OPS.pop("probe_area_op", None)


def test_the_package_area_modules_are_loaded():
    import sys
    from olympiad_data.tool_records.ops import lean as L
    assert all(f"olympiad_data.tool_records.ops.{n}" in sys.modules for n in L.AREA_MODULES)
