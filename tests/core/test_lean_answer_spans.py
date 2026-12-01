"""Spec 03 R-1 (maintainer 2026-09-30): the answer weight of a Lean record sits on
the value inside the theorem statement (core/record_format.py).

* ``lean_answer_marks`` places the spans per statement kind from facts the
  builder fixed: a value statement's holes (first occurrence of each), a
  verdict's characters that part it from the lane's other verdict outcomes, a
  claim's computed values in its statement (F-1, 2026-10-05) or in its proof.
  Nothing is found by searching for a
  value's text; a kind with nothing to weigh has a rule with no spans.
* Where two outcomes' lines part (W-PD, 2026-10-06), each weighs ONE
  character: its first non-whitespace character at or after the end of the
  common prefix. The token that holds it is the token where the outcome is
  decided; the rest of the line is forced by it and is never weighed (71.14
  weighed 36-45 characters of copied hypothesis text before).
* ``lean_answer_spans`` is the one reader of a row's spans.
* ``read_marked_values`` reads a generated program at the gold spans.
* ``token_answer_mask_spans`` weighs every token that overlaps a span, also a
  token BPE merged with a bracket beside the value (S3-LQ, 2026-10-01).
* A verdict weighs only where it first parts from each other outcome, the
  value outcome included (S3-LQ: 25.6 `↔ False` against the value form, 27.16
  `¬ (P)` against `P`).

The bodies are real admitted rows of the T-101 baseline (14.3 seed 1, 25.13
seeds of both outcomes, 16.9 CRT, 24.17 claim).
"""
from __future__ import annotations

import functools

import pytest

from olympiad_data.core.record_format import (
    LEAN_ANSWER_RULES,
    AnswerSpanError,
    LeanAnswerMarks,
    RecordFormatConfig,
    lean_answer_marks,
    lean_answer_spans,
    read_marked_values,
    token_answer_mask_spans,
)

INJ = ("import Mathlib\n"
       "theorem t (f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) (h2 : f (9 * x - 7) = f (-x + 9)) : x = 8 / 5 := by\n"
       "  have h3 := h1 h2\n"
       "  linarith")
CRT = ("import Mathlib\n"
       "theorem t : (∀ n : ℕ, n % 27 = 4 ∧ n % 99 = 49 ↔ n % 297 = 247) ∧ 247 < 297 := by\n"
       "  constructor <;> omega")
NEG = "theorem t : ¬ ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ Nat.gcd x y = 1 ∧ x ^ 2 = 97 * y ^ 2 := by"
POS = "theorem t : ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ Nat.gcd x y = 1 ∧ x ^ 2 = 97 * y ^ 2 := by"
CLAIM = ("import Mathlib\n"
         "theorem t (n : ℤ) (h1 : 147 ∣ n) : 147 ^ 2 ∣ n ^ 2 := by\n"
         "  have h2 : (147 : ℤ) ^ 2 = 21609 := by norm_num\n"
         "  rw [h2]\n"
         "  exact h2 ▸ pow_dvd_pow_of_dvd h1 2")
FMT = RecordFormatConfig(mode="think_boxed").bind("<|endoftext|>")


def _line(body: str, index: int) -> str:
    return body.split("\n")[index]


def _texts(body: str, marks: LeanAnswerMarks) -> list:
    return [body[s:e] for s, e in marks.spans]


def test_a_value_weighs_the_hole_the_builder_placed():
    sig = _line(INJ, 1)
    at = sig.index("8 / 5")
    marks = lean_answer_marks(INJ, "value", sig, holes=[(1, at, at + 5)])
    assert marks.rule == "value_hole" and _texts(INJ, marks) == ["8 / 5"]


def test_a_hole_written_twice_weighs_its_first_occurrence_only():
    sig = _line(CRT, 1)
    m_at, r_at = sig.index("297 = 247"), sig.index("247)")
    holes = [(1, r_at, r_at + 3), (2, m_at, m_at + 3), (1, sig.rindex("247"), sig.rindex("247") + 3),
             (2, sig.rindex("297"), sig.rindex("297") + 3)]
    marks = lean_answer_marks(CRT, "value", sig, holes=holes)
    assert _texts(CRT, marks) == ["297", "247"]
    assert marks.spans[0][0] < marks.spans[1][0] < CRT.index("∧ 247 <")


def test_a_value_statement_without_a_hole_is_refused():
    with pytest.raises(AnswerSpanError, match="no hole"):
        lean_answer_marks(INJ, "value", _line(INJ, 1))
    with pytest.raises(AnswerSpanError, match="occurs 0 times"):
        lean_answer_marks(INJ, "value", "theorem t : 1 = 1 := by", holes=[(1, 12, 13)])


def test_a_verdict_and_its_negation_both_weigh_where_they_part():
    neg_body, pos_body = f"import Mathlib\n{NEG}\n  omega", f"import Mathlib\n{POS}\n  exact ⟨1, 1, by decide⟩"
    neg = lean_answer_marks(neg_body, "verdict", NEG, alternatives=[POS])
    pos = lean_answer_marks(pos_body, "verdict", POS, alternatives=[NEG])
    assert (neg.rule, _texts(neg_body, neg)) == ("verdict_diff", ["¬"])
    # `∃` is where the positive line parts from `¬ ∃`: the token both outcomes decide at.
    assert (pos.rule, _texts(pos_body, pos)) == ("verdict_diff", ["∃"])
    assert neg.spans[0][0] == pos.spans[0][0]


def test_a_verdict_with_three_others_weighs_every_parting_place():
    own = "theorem t : Concyclic ({A, B, C, D} : Set P) ∧ ¬ Tangent A := by"
    others = ["theorem t : ¬ Concyclic ({A, B, C, D} : Set P) ∧ ¬ Tangent A := by",
              "theorem t : Concyclic ({A, B, C, D} : Set P) ∧ Tangent A := by",
              "theorem t : ¬ Concyclic ({A, B, C, D} : Set P) ∧ Tangent A := by"]
    body = f"import Mathlib\n{own}\n  sorry"
    # against `¬ Concyclic` the line parts at the `C` of `Concyclic`; against `Tangent A` at the `¬`
    assert _texts(body, lean_answer_marks(body, "verdict", own, alternatives=others)) == ["C", "¬"]


def test_a_relation_verdict_weighs_the_relation():
    own, other = "theorem t : a % 2 ≠ b % 2 := by", "theorem t : a % 2 = b % 2 := by"
    body = f"import Mathlib\n{own}\n  omega"
    assert _texts(body, lean_answer_marks(body, "verdict", own, alternatives=[other])) == ["≠"]


def test_a_verdict_without_another_verdict_outcome_is_unweighted():
    body = f"import Mathlib\n{NEG}\n  omega"
    marks = lean_answer_marks(body, "verdict", NEG, alternatives=[NEG])
    assert marks == LeanAnswerMarks((), "verdict_unpaired")


def test_claims_weigh_their_computed_value_in_the_proof_or_nothing():
    at = CLAIM.index("21609")
    marks = lean_answer_marks(CLAIM, "claim", _line(CLAIM, 1), proof_holes=[(1, at, at + 5)])
    assert (marks.rule, _texts(CLAIM, marks)) == ("claim_proof_hole", ["21609"])
    assert lean_answer_marks(CLAIM, "claim", _line(CLAIM, 1)) == LeanAnswerMarks((), "claim_restated")


F1_CLAIM = ("import Mathlib\n"
            "theorem t (n : ℤ) (h1 : 147 ∣ n) : n ^ 2 ≥ 21609 ∧ n ^ 3 ≥ 21609 * 147 := by\n"
            "  sorry")


def test_a_claim_that_states_its_values_weighs_the_holes_in_the_statement():
    """F-1 (maintainer 2026-10-05): 24.17/24.18/24.20 state the evaluated target. The
    spans are the builder's holes in the theorem line, the first occurrence of
    each, never a later copy of the same text (`21609` again in `21609 * 147`)."""
    sig = _line(F1_CLAIM, 1)
    first, second = sig.index("21609"), sig.index("21609 * 147")
    marks = lean_answer_marks(F1_CLAIM, "claim", sig, holes=[(1, first, first + 5), (1, second, second + 5)])
    assert marks.rule == "claim_statement_hole" and marks.spans == ((len("import Mathlib\n") + first,
                                                                     len("import Mathlib\n") + first + 5),)
    with pytest.raises(AnswerSpanError, match="both its statement and its proof"):
        lean_answer_marks(F1_CLAIM, "claim", sig, holes=[(1, first, first + 5)], proof_holes=[(1, 50, 55)])
    with pytest.raises(AnswerSpanError, match="outside the theorem line"):
        lean_answer_marks(F1_CLAIM, "claim", sig, holes=[(1, len(sig) - 2, len(sig) + 3)])


def test_rules_and_spans_agree():
    assert {r for r, w in LEAN_ANSWER_RULES.items() if not w} == {"claim_restated", "verdict_unpaired"}
    with pytest.raises(AnswerSpanError):
        LeanAnswerMarks(((0, 1),), "claim_restated")
    with pytest.raises(AnswerSpanError):
        LeanAnswerMarks((), "value_hole")
    with pytest.raises(ValueError, match="unknown Lean answer rule"):
        LeanAnswerMarks((), "guessed")


@pytest.mark.parametrize("spans, message", [
    ([(5, 5)], "empty or outside"),
    ([(0, 10_000)], "empty or outside"),
    ([(17, 20), (10, 12)], "overlaps or precedes"),
    ([(12, 16)], "crosses a line"),
    ([(INJ.index(" t (f"), INJ.index(" t (f") + 2)], "whitespace"),
    ([(1.0, 3)], "two integers"),
])
def test_the_reader_refuses_spans_admission_never_writes(spans, message):
    with pytest.raises(AnswerSpanError, match=message):
        lean_answer_spans(INJ, spans)


def test_a_generated_program_is_read_at_the_gold_spans():
    sig = _line(INJ, 1)
    at = INJ.index("8 / 5")
    spans = lean_answer_marks(INJ, "value", sig, holes=[(1, sig.index("8 / 5"), sig.index("8 / 5") + 5)]).spans
    assert spans == ((at, at + 5),)
    assert read_marked_values(INJ, spans, INJ) == ["8 / 5"]
    assert read_marked_values(INJ, spans, INJ.replace("8 / 5", "-4 / 3")) == ["-4 / 3"]
    assert read_marked_values(INJ, spans, INJ.replace("(x : ℝ)", "(y : ℝ)")) is None  # another statement
    assert read_marked_values(INJ, spans, "import Mathlib\nexample : True := trivial") is None
    proof = CLAIM.index("21609")
    assert read_marked_values(CLAIM, [(proof, proof + 5)], CLAIM.replace("21609", "21608")) == ["21608"]


@functools.lru_cache(maxsize=None)
def _tokenizer():
    from olympiad_data.vocab import build_augmented_tokenizer

    tokenizer, _ = build_augmented_tokenizer(
        tokenizer_name="HuggingFaceTB/SmolLM2-135M", record_format=RecordFormatConfig(mode="think_boxed"),
        local_files_only=True,
    )
    return tokenizer


def _mask(text: str, spans) -> tuple:
    enc = _tokenizer()(text, add_special_tokens=True, return_offsets_mapping=True)
    return enc["input_ids"], enc["offset_mapping"], token_answer_mask_spans(enc["offset_mapping"], spans, text)


def test_the_mask_is_the_value_tokens_with_a_merged_space_allowed():
    neg = INJ.replace("8 / 5", "-4 / 3")
    at = neg.index("-4 / 3")
    record = FMT.render_tool("Solve.", "lean", neg, "", answer_spans=[(at, at + 6)])
    ids, offsets, mask = _mask(record.text, record.answer_spans)
    inside = [i for i, flag in enumerate(mask) if flag]
    assert inside == list(range(inside[0], inside[-1] + 1))
    pieces = [record.text[offsets[i][0]:offsets[i][1]] for i in inside]
    # SmolLM2 merges the space before the minus: ` -`, then `4`, ` /`, ` `, `3`.
    assert pieces[0] == " -" and "".join(pieces).strip() == "-4 / 3"
    assert _tokenizer().decode([ids[i] for i in inside]).strip() == "-4 / 3"


def test_a_span_that_cuts_a_token_weighs_every_token_it_touches():
    # `theorem` is `the` `ore` `m`: a span `eor` takes part of two tokens, and both are weighed
    at = INJ.index("eorem")
    record = FMT.render_tool("Solve.", "lean", INJ, "", answer_spans=[(at, at + 3)])
    _, offsets, mask = _mask(record.text, record.answer_spans)
    start = record.text.index("eorem") - 2
    assert [record.text[offsets[i][0]:offsets[i][1]] for i, f in enumerate(mask) if f] == ["the", "ore"]
    assert offsets[mask.index(True)][0] == start


# Real admitted rows of seeds 1-400 (S3-LN LN-5 pool) whose value or verdict
# span shares a SmolLM2 token with the code beside it. Before S3-LQ the mask
# refused them and admission dropped their spans (678 rows, weight 1).
STRADDLES = [
    ("26.18 vieta_root_flip seed 1",
     "import Mathlib\ntheorem t : {p : ℤ × ℤ | p.1 = 10 ∧ p.2 ≠ 29 ∧ p.2 ^ 2 + 10 ^ 2 - 3 * p.2 * 10 = 71} = {(10, 1)} := by\n"
     "  decide +kernel", "(10, 1)", ["(", "1", "0", ",", " ", "1", ")}"]),
    ("24.24 linear_normal_form seed 4",
     "import Mathlib\ntheorem t : (∀ x : ℚ, 3 * x - 3 = 9 * x - 1 ↔ (3 : ℤ) * x = (-1 : ℤ)) ∧ (-1 : ℤ).gcd 3 = 1 ∧ "
     "(0 : ℤ) < 3 := by\n  decide +kernel", "-1", [" (-", "1"]),
    ("27.16 incidence_foot seed 11",
     "import Mathlib\ntheorem t (A B Q F : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[6, 6]) : ¬ ((F 0 - A 0) * (B 1 - A 1) = 0) "
     ":= by\n  norm_num", "¬ (", [" ¬", "¬", " (("]),  # `¬` is two byte tokens, both offset over it
]


@pytest.mark.parametrize("name, body, value, pieces", STRADDLES, ids=[s[0] for s in STRADDLES])
def test_a_token_merged_with_a_bracket_is_weighed_with_the_value(name, body, value, pieces):
    at = body.index(value)
    record = FMT.render_tool("Solve.", "lean", body, "", answer_spans=[(at, at + len(value))])
    _, offsets, mask = _mask(record.text, record.answer_spans)
    got = [record.text[offsets[i][0]:offsets[i][1]] for i, f in enumerate(mask) if f]
    assert got == pieces
    assert value in "".join(got)


def test_a_verdict_pairs_with_the_value_outcome_where_it_starts():
    """25.6 seed 1: the lane's other outcome is the value form; the verdict
    parts from it at the first token of the statement (the value form opens
    `(`), and `False` is then forced, so it is not weighed again."""
    own = "theorem t : ∀ x : ℕ, x % 8 = 2 ∧ x % 12 = 3 ↔ False := by"
    value = "theorem t : (∀ x : ℕ, x % 8 = 2 ∧ x % 12 = 3 ↔ x % v2 = v1) ∧ v1 < v2 := by"
    body = f"import Mathlib\n{own}\n  intro x\n  exact iff_false_intro (by omega)"
    marks = lean_answer_marks(body, "verdict", own, alternatives=[value])
    assert (marks.rule, _texts(body, marks)) == ("verdict_diff", ["∀"])
    assert lean_answer_marks(body, "verdict", own, alternatives=[]) == LeanAnswerMarks((), "verdict_unpaired")


def test_a_difference_the_first_choice_forces_is_not_weighed():
    """27.16 `incidence_foot`: `P` against `¬ (P)`. The `(` that opens the
    negated clause and the closing `)` (` :=` in the positive line) follow
    from the choice at `¬`."""
    pos = "theorem t (h1 : A = !₂[6, 6]) : (F 0 - A 0) * (B 1 - A 1) = 0 ∧ (Q 0 - F 0) = 0 := by"
    neg = "theorem t (h1 : A = !₂[6, 6]) : ¬ ((F 0 - A 0) * (B 1 - A 1) = 0 ∧ (Q 0 - F 0) = 0) := by"
    pos_body, neg_body = f"import Mathlib\n{pos}\n  norm_num", f"import Mathlib\n{neg}\n  norm_num"
    assert _texts(pos_body, lean_answer_marks(pos_body, "verdict", pos, alternatives=[neg])) == ["("]
    assert _texts(neg_body, lean_answer_marks(neg_body, "verdict", neg, alternatives=[pos])) == ["¬"]


# T-013 (maintainer 2026-10-05): a pattern outcome is a value record that also decides a verdict.
BOX_OUT = ("theorem t (z : ℝ × ℝ) (h1 : z = (0, -1)) : min (min (min (z.1 - 4) (5 - z.1)) (z.2 + 1)) (0 - z.2) = -4 "
           "∧ z ∉ {(x, y) : ℝ × ℝ | 4 ≤ x ∧ x ≤ 5 ∧ -1 ≤ y ∧ y ≤ 0} := by")
BOX_IN = ("theorem t (z : ℝ × ℝ) (h1 : z = (0, -1)) : min (min (min (z.1 - 4) (5 - z.1)) (z.2 + 1)) (0 - z.2) = v1 "
          "∧ z ∈ {(x, y) : ℝ × ℝ | 4 ≤ x ∧ x ≤ 5 ∧ -1 ≤ y ∧ y ≤ 0} := by")
CONVEX = "theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 4 * x ^ 2) : (∀ x : ℝ, iteratedDeriv 2 f x = 8) ∧ ConvexOn ℝ Set.univ f := by"
CONCAVE_OPEN = ("theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 4 * x ^ 2) : (∀ x : ℝ, iteratedDeriv 2 f x = v1) ∧ "
                "¬ConvexOn ℝ Set.univ f := by")
ICI = "theorem t : {x : ℝ | 0 ≤ iteratedDeriv 2 (fun x : ℝ => x ^ 3) x} = Set.Ici (-2 / 9) := by"
IIC_OPEN = "theorem t : {x : ℝ | 0 ≤ iteratedDeriv 2 (fun x : ℝ => x ^ 3) x} = Set.Iic v1 := by"


def _hole(sig: str, value: str, k: int = 1, start: int = 0) -> tuple:
    at = sig.index(value, start)
    return (k, at, at + len(value))


@pytest.mark.parametrize("own, value, other, decide", [
    (BOX_OUT, "-4", BOX_IN, "∉"),            # 66.1: membership decided by the relation
    (CONVEX, "8", CONCAVE_OPEN, "C"),        # 66.2: the other outcome only adds `¬`; the head word's first character
    (ICI, "(-2 / 9)", IIC_OPEN, "c"),         # 66.2 region: `Set.Ici` against `Set.Iic`, the first character that differs
], ids=["relation", "negation-added", "interval-direction"])
def test_a_pattern_outcome_weighs_its_value_and_the_token_that_decides_it(own, value, other, decide):
    body = f"import Mathlib\n{own}\n  norm_num"
    marks = lean_answer_marks(body, "pattern", own, holes=[_hole(own, value)], alternatives=[other])
    assert marks.rule == "pattern_diff"
    assert sorted(_texts(body, marks)) == sorted([value, decide])
    # the rule off (the outcome read as a plain value): the deciding token is not weighed
    plain = lean_answer_marks(body, "value", own, holes=[_hole(own, value)])
    assert decide not in _texts(body, plain)


def test_a_pattern_outcome_never_parts_at_its_own_value():
    """With the holes open, the value against the other line's `v1` is no
    parting: an outcome that differs only in its value has no deciding token
    and is refused, never weighed at the value twice."""
    same_open = CONVEX.replace("= 8)", "= v1)")
    body = f"import Mathlib\n{CONVEX}\n  norm_num"
    with pytest.raises(AnswerSpanError, match="no character apart"):
        lean_answer_marks(body, "pattern", CONVEX, holes=[_hole(CONVEX, "8")], alternatives=[same_open + " x"])
    marks = lean_answer_marks(body, "pattern", CONVEX, holes=[_hole(CONVEX, "8")], alternatives=[same_open])
    assert (marks.rule, _texts(body, marks)) == ("value_hole", ["8"])


def test_a_pattern_hole_written_twice_opens_every_occurrence():
    """71.17 `diverges, |r|-1=$0`: a capture written twice is open at both
    places, and the parting found in the open line maps back to the line with
    the values (the offsets after a value shift by its length)."""
    own = "theorem t : ¬ Summable (fun n : ℕ => (3 / 2 : ℝ) ^ n) ∧ |(3 / 2 : ℝ)| - 1 = 1 / 2 ∧ 1 / 2 > 0 := by"
    other = "theorem t : HasSum (fun n : ℕ => (3 / 2 : ℝ) ^ n) v1 := by"
    first = _hole(own, "1 / 2")
    second = _hole(own, "1 / 2", start=first[2])
    body = f"import Mathlib\n{own}\n  norm_num"
    marks = lean_answer_marks(body, "pattern", own, holes=[first, second], alternatives=[other])
    assert _texts(body, marks) == ["¬", "1 / 2"]


def test_a_later_occurrence_of_the_hole_is_open_too():
    """The outcomes part AFTER the second occurrence of the capture: were that occurrence left as its value, the
    lines would part at the value (`1 / 2` against `v1`) and the deciding `>` would not be weighed."""
    own = "theorem t : |(3 / 2 : ℝ)| - 1 = 1 / 2 ∧ 1 / 2 > 0 := by"
    other = "theorem t : |(3 / 2 : ℝ)| - 1 = v1 ∧ v1 < 0 := by"
    first = _hole(own, "1 / 2")
    second = _hole(own, "1 / 2", start=first[2])
    body = f"import Mathlib\n{own}\n  norm_num"
    marks = lean_answer_marks(body, "pattern", own, holes=[first, second], alternatives=[other])
    assert _texts(body, marks) == ["1 / 2", ">"]


def test_a_pattern_with_no_other_outcome_is_a_value():
    body = f"import Mathlib\n{CONVEX}\n  norm_num"
    marks = lean_answer_marks(body, "pattern", CONVEX, holes=[_hole(CONVEX, "8")], alternatives=[])
    assert (marks.rule, _texts(body, marks)) == ("value_hole", ["8"])
    with pytest.raises(AnswerSpanError, match="no hole"):
        lean_answer_marks(body, "pattern", CONVEX, holes=[], alternatives=[CONCAVE_OPEN])


# ---------------------------------------------------------------- T-013 through the lane routing (ops.lean.answer_marks)

_PATTERN_DRAWS = [
    # (stage, lane, seed, question, guess, the deciding token the record gains): admitted draws of HEAD 4e7a01c,
    # one template pattern lane (66.1 halfspace) and two op pattern lanes (66.1 box, 66.2 concave)
    ("66.1", "halfspace_membership_out", 9,
     "For the halfspace $2x+y\\le−12$, give the margin at $z=(−2,−2)$ and decide membership.",
     "margin=−6, not in D", "∉"),
    ("66.1", "box_membership_out", 1,
     "For the box $4\\le x\\le5$, $−1\\le y\\le0$, give the constraint margin of $z=(0,−1)$ and decide membership.",
     "margin=−4, not in D", "∉"),
    ("66.2", "concave_quadratic_not_convex", 2,
     "Give $f''$ for $f(x)=−x^2−5x+1$ and classify it as convex or not.", "f''=−2, not convex", "¬"),
]


@pytest.mark.parametrize("stage, lane_name, seed, question, guess, token", _PATTERN_DRAWS,
                         ids=[d[1] for d in _PATTERN_DRAWS])
def test_a_pattern_lane_routes_its_record_to_the_pattern_rule(stage, lane_name, seed, question, guess, token):
    """`ops.lean.answer_marks` sends a pattern outcome, template or op lane, to `pattern_diff`: the value AND the
    token that parts the outcome from the lane's other outcome. Before T-013 the same draws were `value_hole`
    (the value only); the census in ignored/spec03/w-l2/census/ lists every row that moved."""
    from olympiad_data.tool_records import emit as E
    from olympiad_data.tool_records import family as F
    from olympiad_data.tool_records import lane_spec as LS
    from olympiad_data.tool_records.ops import lean as LL

    fam = F.load_family([p for p in F.family_files() if "band-65-66" in str(p)])
    lane = fam.blocks[(stage, lane_name)]["lean"]
    em = E.emit(lane, question, guess, LS.DrawKey(stage, lane_name, seed, False))
    marks = LL.answer_marks(lane, em, question)
    texts = [em.body[a:b] for a, b in marks.spans]
    assert marks.rule == "pattern_diff"
    assert any(token in t for t in texts), texts
    value = guess.split("=")[1].split(",")[0].replace("−", "-")
    assert value in texts, texts


# ---------------------------------------------------------------- W-PD: the parting point is one character

# 71.14 seeds 1 and 2 of the admitted pool (ignored/spec03/w-l2/after-71-71, HEAD 026f737): the two outcomes of one
# lane. Before W-PD the diverges row weighed `(8 / 2 : ℝ) - 0 / 1 = 4 ∧ ¬ ∃ x : ℝ,` (31 tokens), a run copied from
# h1 and h2, and the converges row weighed `Filter.Tendsto`, copied from h1.
_H = ("theorem t (a : ℕ → ℝ) (h1 : Filter.Tendsto (fun k : ℕ => a (2 * k)) Filter.atTop (nhds ({p}))) "
      "(h2 : Filter.Tendsto (fun k : ℕ => a (2 * k + 1)) Filter.atTop (nhds ({q}))) : ")
DIVERGES = _H.format(p="8 / 2", q="0 / 1") + "(8 / 2 : ℝ) - 0 / 1 = 4 ∧ ¬ ∃ x : ℝ, Filter.Tendsto a Filter.atTop (nhds x) := by"
DIVERGES_OTHER = _H.format(p="8 / 2", q="0 / 1") + "Filter.Tendsto a Filter.atTop (nhds v1) := by"
CONVERGES = _H.format(p="-2 / 2", q="-1 / 1") + "Filter.Tendsto a Filter.atTop (nhds (-1)) := by"
CONVERGES_OTHER = (_H.format(p="-2 / 2", q="-1 / 1")
                   + "(-2 / 2 : ℝ) + 1 / 1 = v1 ∧ ¬ ∃ x : ℝ, Filter.Tendsto a Filter.atTop (nhds x) := by")


def _weighted_tokens(body: str, spans) -> list:
    record = FMT.render_tool("Q.", "lean", body, "", answer_spans=list(spans))
    _, offsets, mask = _mask(record.text, record.answer_spans)
    return [record.text[s:e] for (s, e), m in zip(offsets, mask) if m]


@pytest.mark.parametrize("own, value, other, want, tokens", [
    (DIVERGES, "4", DIVERGES_OTHER, ["(", "4"], [" (", "4"]),
    (CONVERGES, "(-1)", CONVERGES_OTHER, ["F", "(-1)"], [" Filter", " (-", "1", "))"]),
], ids=["71.14-diverges", "71.14-converges"])
def test_a_long_parting_run_weighs_only_its_first_character(own, value, other, want, tokens):
    """71.14: the first character where the outcomes part, and the value; the copied run after it is not weighed.
    In SmolLM2 tokens the diverges row weighs ` (` and `4`, the converges row ` Filter` and its value."""
    body = f"import Mathlib\n{own}\n  norm_num"
    marks = lean_answer_marks(body, "pattern", own, holes=[_hole(own, value, start=own.index(") : ") + 4)],
                              alternatives=[other])
    assert (marks.rule, _texts(body, marks)) == ("pattern_diff", want)
    assert _weighted_tokens(body, marks.spans) == tokens
    # no weighted character lies in the hypotheses or repeats them: everything outside the value is one character
    hyps = own[: own.index(") : ") + 2]
    assert all(len(t) == 1 for t in _texts(body, marks) if t != value) and "Filter.Tendsto" in hyps


@pytest.mark.parametrize("own, other, want_own, want_other", [
    # substitution: one character replaces another
    ("theorem t : z ∉ S := by", "theorem t : z ∈ S := by", "∉", "∈"),
    # substitution inside a word: `Set.Ici` against `Set.Iic` part at the character after `Set.I`
    ("theorem t : A = Set.Ici 2 := by", "theorem t : A = Set.Iic 2 := by", "c", "i"),
    # negation added: `¬` against the head word's first character
    ("theorem t : ¬ IsUnit M := by", "theorem t : IsUnit M := by", "¬", "I"),
    # clause added: the value form opens `(` where the bare clause starts with `∀`
    ("theorem t : (∀ x : ℕ, P x ↔ x % 6 = 2) ∧ 2 < 6 := by", "theorem t : ∀ x : ℕ, P x ↔ False := by", "(", "∀"),
    # a different conclusion of a long common prefix
    ("theorem t (h1 : f = g) : f 0 = g 0 ∧ f 1 = g 1 := by", "theorem t (h1 : f = g) : Function.Injective f := by",
     "f", "F"),
], ids=["substitution", "substitution-in-word", "negation-added", "clause-added", "other-conclusion"])
def test_both_outcomes_of_a_pair_weigh_one_character_at_the_same_point(own, other, want_own, want_other):
    own_body, other_body = f"import Mathlib\n{own}\n  sorry", f"import Mathlib\n{other}\n  sorry"
    a = lean_answer_marks(own_body, "verdict", own, alternatives=[other])
    b = lean_answer_marks(other_body, "verdict", other, alternatives=[own])
    assert (a.rule, _texts(own_body, a)) == ("verdict_diff", [want_own])
    assert (b.rule, _texts(other_body, b)) == ("verdict_diff", [want_other])
    assert a.spans[0][0] == b.spans[0][0]  # the common prefix ends at the same offset in both lines


def test_a_parting_point_on_whitespace_moves_to_the_next_character():
    """`f x` against `f(x)`: the lines part at the space of `f x`; BPE writes that space with `x`, so the span is the
    `x` and its token ` x` holds the space."""
    own, other = "theorem t : f x = 0 := by", "theorem t : f(x) = 0 := by"
    body = f"import Mathlib\n{own}\n  sorry"
    marks = lean_answer_marks(body, "verdict", own, alternatives=[other])
    assert _texts(body, marks) == ["x"]
    assert _weighted_tokens(body, marks.spans) == [" x"]


def test_a_verdict_against_two_valued_forms_weighs_each_parting_point():
    """32.5 `stage32_linear_system_edge` seed 1 (rejected: nonunique): against `= ∅` the line parts at `{`, against
    `= {v1}` at `(`. Before W-PD it weighed the whole copied set `{(x, y) : ℚ × ℚ | -2 * x + 0 * y = 6}` (28 tokens)."""
    head = "theorem t : {(x, y) : ℚ × ℚ | -2 * x + 0 * y = 6 ∧ -1 * x + 0 * y = 3} = "
    own = head + "{(x, y) : ℚ × ℚ | -2 * x + 0 * y = 6} := by"
    body = f"import Mathlib\n{own}\n  ext ⟨x, y⟩\n  exact and_iff_left_of_imp fun h1 => by linarith"
    marks = lean_answer_marks(body, "verdict", own, alternatives=[head + "∅ := by", head + "{v1} := by"])
    assert (marks.rule, _texts(body, marks)) == ("verdict_diff", ["{("])
    assert _weighted_tokens(body, marks.spans) == [" {", "("]


def test_a_value_outcome_weighs_where_it_parts_from_the_verdict():
    """15.16 `edge` seed 1: the value outcome (the graph exists, its edge count) and the lane's verdict
    (`¬ ∃ G`). The verdict weighed `¬`; before W-PD the value side weighed only `8`, so the token that decides
    "a graph exists" carried no weight. Now it weighs the `∃` where the two part, and keeps its hole."""
    own = ("theorem t : ∃ (G : SimpleGraph (Fin 8)) (_ : DecidableRel G.Adj), (∀ i : Fin 8, G.degree i = 2) ∧ "
           "G.edgeFinset.card = 8 := by")
    other = "theorem t : ¬ ∃ (G : SimpleGraph (Fin 8)) (_ : DecidableRel G.Adj), ∀ i : Fin 8, G.degree i = 2 := by"
    body = f"import Mathlib\n{own}\n  sorry"
    hole = (1, own.rindex("8"), own.rindex("8") + 1)
    marks = lean_answer_marks(body, "value", own, holes=[hole], alternatives=[other])
    assert (marks.rule, _texts(body, marks)) == ("value_diff", ["∃", "8"])
    plain = lean_answer_marks(body, "value", own, holes=[hole])
    assert (plain.rule, _texts(body, plain)) == ("value_hole", ["8"])
    # the hole's span is unchanged by the parting point beside it (W-PD keeps what a value hole weighs)
    assert set(plain.spans) <= set(marks.spans)
    # an alternative equal to the line with its holes open is the value's own form: no parting, a plain value
    open_own = own[: hole[1]] + "v1" + own[hole[2]:]
    assert lean_answer_marks(body, "value", own, holes=[hole], alternatives=[open_own]) == plain


def test_a_value_outcome_that_parts_at_its_hole_weighs_the_hole_only():
    """32.5 value seed 2: against the nonunique form `= {(x, y) : …}` the value line `= {v1}` parts at its own hole;
    the hole is the token there, so nothing beside it is added (`{` comes from the parting with `= ∅`)."""
    head = "theorem t : {(x, y) : ℚ × ℚ | -6 * x - 5 * y = -1} = "
    own = head + "{(-4, 5)} := by"
    body = f"import Mathlib\n{own}\n  sorry"
    hole = (1, own.index("(-4, 5)"), own.index("(-4, 5)") + len("(-4, 5)"))
    marks = lean_answer_marks(body, "value", own, holes=[hole],
                              alternatives=[head + "{(x, y) : ℚ × ℚ | -6 * x - 5 * y = -1} := by"])
    assert (marks.rule, _texts(body, marks)) == ("value_diff", ["(-4, 5)"])
    marks = lean_answer_marks(body, "value", own, holes=[hole], alternatives=[head + "∅ := by"])
    assert (marks.rule, _texts(body, marks)) == ("value_diff", ["{(-4, 5)"])
