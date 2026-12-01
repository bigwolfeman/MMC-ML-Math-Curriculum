"""W-ADM pool rules (`tool_records.pool_rules`): each rule on rows built to hit it and rows built to miss it.

Every rule only reads admitted rows, so the tests build rows by hand: the fields a rule reads, nothing else.
Real-row cases (9.13 `short_leg_sides`, 9.7 `scale_ratio_table`, 18.14 CRT) quote the theorem lines of the
admitted pool at 3f2124b.
"""
from __future__ import annotations

import random

import pytest

from olympiad_data.tool_records import pool_rules as PR


def row(stage="2.1", lane="a", seed=1, tool="python", question="Q", body="print(1)", **extra):
    r = {"stage": stage, "lane": lane, "seed": seed, "tool": tool, "question": question, "body": body,
         "response": "1", "trained_tokens": 100}
    r.update(extra)
    return r


def lean(stage, lane, seed, body, spans, rule="value_hole", outcome="(value)", question=None, **extra):
    return row(stage, lane, seed, "lean", question or f"{stage} {lane} {seed}", body, answer_spans=spans,
               answer_rule=rule, outcome=outcome, response="", **extra)


# ---------------------------------------------------------------- duplicate_row

def test_a_duplicate_pair_keeps_the_copy_of_the_lowest_stage_in_curriculum_order():
    rows = [row("10.2", seed=1), row("9.13", seed=5), row("9.13", seed=3), row("9.13", seed=7, body="print(2)")]
    out = PR.duplicates(rows)
    # 9.13 < 10.2 numerically (a string sort would put 10.2 first); in 9.13 seed 3 owns
    assert set(out) == {0, 1}
    assert out[0] == "same question and program as 9.13/a/3"


def test_a_dual_lane_tool_line_makes_another_question():
    rows = [row(question="Q"), row("2.2", question="Q\nUse Python.", dual=True)]
    assert PR.duplicates(rows) == {}


def test_the_same_question_with_another_program_variant_is_kept():
    assert PR.duplicates([row(body="print(1)"), row(seed=2, body="print(sympy.Integer(1))")]) == {}


# ---------------------------------------------------------------- over_model_context

def test_over_context_refuses_only_rows_longer_than_the_limit():
    rows = [row(trained_tokens=8192), row(seed=2, trained_tokens=8193)]
    assert set(PR.over_context(rows, 8192)) == {1}
    assert PR.over_context(rows, 0) == {}
    with pytest.raises(KeyError):
        PR.over_context([{"stage": "2.1", "lane": "a", "seed": 1, "tool": "python"}], 10)


def test_the_context_limit_is_the_model_configs():
    from olympiad_data.tool_records import trained_form as TF

    assert TF.model_context_limit() == 8192  # SmolLM2-135M config.json max_position_embeddings


# ---------------------------------------------------------------- one_step_response

def test_one_step_reads_the_longest_digit_run_of_the_weighted_answer():
    rows = [row(response="12345"), row(seed=2, response="123456"), row(seed=3, response="3.141592"),
            row(seed=4, response="True"),
            lean("9.1", "x", 1, "theorem t : x = 1234567 := by", [[16, 23]])]
    assert set(PR.one_step(rows, 5)) == {1, 2, 4}
    assert PR.one_step(rows, 0) == {}


def test_one_step_reads_a_lean_rows_weight_spans_when_a_weight_rule_wrote_them():
    body = "theorem t : x = 1234567 ∧ y = 2 := by"
    two = body.index("2 :=")
    r = lean("9.1", "x", 1, body, [[16, 23], [two, two + 1]], weight_spans=[[two, two + 1]], weight_rule=PR.W_RESTATED)
    assert PR.one_step([r], 5) == {}


# ---------------------------------------------------------------- body_cap / distinct_share_floor (D5)

def test_body_cap_keeps_the_k_lowest_seeds_of_each_program_per_lane():
    rows = [row(seed=s, question=f"Q{s}") for s in (5, 1, 3)] + [row(lane="b", seed=9, question="Q9")]
    assert set(PR.body_cap(rows, 2)) == {0}
    assert PR.body_cap(rows, 0) == {}


def test_distinct_share_holds_out_a_whole_lane_under_the_floor():
    rows = [row(seed=s, question=f"Q{s}") for s in range(4)] + [row(lane="b", seed=s, question=f"P{s}",
                                                                     body=f"print({s})") for s in range(2)]
    assert set(PR.distinct_share(rows, 0.5)) == {0, 1, 2, 3}
    assert PR.distinct_share(rows, 0.25) == {}  # 1 of 4 is not fewer than 0.25
    assert PR.distinct_share(rows, 0.0) == {}


def test_removals_run_in_order_and_give_each_row_one_code():
    rows = [row("2.1", trained_tokens=9000), row("2.2"), row("2.3"), row("2.4", question="other", body="print(5)")]
    out = PR.apply_removals(rows, PR.PoolRuleConfig(context_limit=8192))
    # 2.1 leaves for length first, so 2.2 owns the pair and only 2.3 is the duplicate
    assert out == {0: (PR.OVER_CONTEXT, "9000 trained tokens > model context 8192"),
                   2: (PR.DUPLICATE, "same question and program as 2.2/a/1")}


def test_the_d5_and_one_step_rules_are_off_by_default():
    cfg = PR.PoolRuleConfig(context_limit=8192)
    assert (cfg.one_step_digits, cfg.body_cap, cfg.distinct_share) == (0, 0, 0.0)


# ---------------------------------------------------------------- hypothesis_restated

H913 = ("import Mathlib\nopen EuclideanGeometry Real\ntheorem t (A B C : EuclideanSpace ℝ (Fin 2)) "
        "(h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = 760) : "
        "dist B C = 760 ∧ dist A C = 760 * √3 ∧ dist A B = 1520 := by\n  linarith")
H97 = ("import Mathlib\nopen EuclideanGeometry Real\ntheorem t (A B C : EuclideanSpace ℝ (Fin 2)) "
       "(h1 : ∠ A B C = 45 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist A C = 1) : "
       "dist A C = 1 ∧ dist B C = 1 ∧ dist A B = √2 := by\n  linarith")


def spans_of(body, *texts, start=0):
    out = []
    for t in texts:
        i = body.index(t, start)
        out.append([i, i + len(t)])
        start = i + len(t)
    return out


def test_a_hole_that_restates_a_hypothesis_is_found():
    concl = H913.index(" : dist B C = 760 ∧") + 3
    spans = spans_of(H913, "760", "760 * √3", "1520", start=concl)
    assert PR.restated_spans(H913, spans) == [tuple(spans[0])]


def test_an_equal_value_under_another_left_side_is_not_a_restatement():
    concl = H97.index(" : dist A C = 1 ∧") + 3
    spans = spans_of(H97, "1", "1", "√2", start=concl)
    assert PR.restated_spans(H97, spans) == [tuple(spans[0])]  # dist B C = 1 is computed, kept


def test_a_different_value_or_a_partial_span_is_not_a_restatement():
    body = H913.replace("dist B C = 760 ∧", "dist B C = 761 ∧")
    concl = body.index(" : dist B C = 761") + 3
    assert PR.restated_spans(body, spans_of(body, "761", start=concl)) == []
    concl = H913.index(" : dist B C = 760 ∧") + 3
    assert PR.restated_spans(H913, spans_of(H913, "76", start=concl)) == []


# ---------------------------------------------------------------- one_outcome and reweigh

CRT = "import Mathlib\ntheorem t : (∀ x : ℕ, x % 9 = 7 ∧ x % 5 = 1 ↔ x % 45 = 16) ∧ 16 < 45 := by\n  decide"


def test_one_outcome_drops_the_parting_point_and_keeps_the_holes():
    paren = CRT.index("(")
    holes = spans_of(CRT, "45", "16", start=CRT.index("↔"))
    rows = [lean("18.14", "core", 1, CRT, [[paren, paren + 1]] + holes, rule="value_diff"),
            lean("18.14", "edge", 2, CRT, [[paren, paren + 1]] + holes, rule="value_diff")]
    out = PR.reweigh(rows, lambda i: holes)
    assert {i: (list(map(list, rw.spans)), rw.rule) for i, rw in out.items()} == {
        0: (holes, PR.W_ONE_OUTCOME), 1: (holes, PR.W_ONE_OUTCOME)}


def test_a_stage_that_draws_two_outcomes_keeps_its_parting_points():
    rows = [lean("27.3", "perpendicular", 1, CRT, [[20, 21]], rule="verdict_diff", outcome="u⟂v"),
            lean("27.3", "parallel", 2, CRT, [[20, 21]], rule="verdict_diff", outcome="u∥v")]
    assert PR.reweigh(rows, lambda i: pytest.fail("not asked")) == {}


def test_a_one_outcome_verdict_weighs_nothing():
    rows = [lean("16.9", "core", s, CRT, [[20, 21]], rule="verdict_diff", outcome="no solution") for s in (1, 2)]
    out = PR.reweigh(rows, lambda i: [])
    assert [(rw.spans, rw.rule) for rw in out.values()] == [((), PR.W_ONE_OUTCOME)] * 2


def test_a_restated_hole_is_unweighed_and_named():
    concl = H913.index(" : dist B C = 760 ∧") + 3
    spans = spans_of(H913, "760", "760 * √3", "1520", start=concl)
    rows = [lean("9.13", "short_leg_sides", 1, H913, spans),
            lean("9.13", "hypotenuse_claim", 2, H913, spans, rule="verdict_diff", outcome="valid")]
    out = PR.reweigh(rows, lambda i: [])  # 9.13 draws two outcomes: only the restatement rule applies
    assert out[0] == PR.Reweight(tuple(map(tuple, spans[1:])), PR.W_RESTATED)


def test_a_python_row_or_a_row_no_rule_hits_is_never_reweighed():
    rows = [row(), lean("9.1", "x", 1, "import Mathlib\ntheorem t : x = 5 := by\n  rfl", [[21, 22]])]
    assert PR.reweigh(rows, lambda i: pytest.fail("not asked")) == {}


def test_a_weight_rule_never_adds_weight():
    rows = [lean("18.14", "core", 1, CRT, [[11, 12]], rule="value_diff")]
    with pytest.raises(ValueError, match="outside the answer spans"):
        PR.reweigh(rows, lambda i: [(40, 42)])


# ---------------------------------------------------------------- split_key

def test_rows_linked_by_a_question_a_program_or_an_instance_share_one_key():
    rows = [row(question="A", body="p1", instance="i1"),
            row(seed=2, question="B", body="p1", instance="i2"),       # program of A
            row(seed=3, question="C", body="p3", instance="i2"),       # instance of B
            row(seed=4, question="A", body="p4", instance="i4"),       # question of A
            row(seed=5, question="D\nUse Lean.", tool="lean", dual=True, body="t5", instance="i5"),
            row(seed=6, question="D\nUse Python.", dual=True, body="p6", instance="i6"),
            row(seed=7, question="E", body="p7", instance="i7")]
    keys = PR.split_keys(rows)
    assert len(set(keys[:4])) == 1 and keys[0] == PR.question_split_key("A")
    assert keys[4] == keys[5] == PR.question_split_key("D")  # the bare question, tool line removed
    assert keys[6] == PR.question_split_key("E") == PR.row_split_key({"question": "E", "tool": "python"})


def test_no_held_out_question_program_or_instance_is_a_training_row():
    rng = random.Random(7)
    rows = [row(seed=i, question=f"Q{rng.randrange(3000)}", body=f"p{rng.randrange(3000)}",
                instance=f"i{rng.randrange(3000)}") for i in range(2000)]
    keys = PR.split_keys(rows)
    held = [PR.heldout_key(k, 10) for k in keys]
    assert 0 < sum(held) < len(rows)
    for field in ("question", "body", "instance"):
        trained = {r[field] for r, h in zip(rows, held) if not h}
        assert not any(r[field] in trained for r, h in zip(rows, held) if h)


def test_heldout_key_needs_a_modulus():
    assert not PR.heldout_key("0" * 16, None)
    assert PR.heldout_key("0" * 16, 10) and not PR.heldout_key("0" * 15 + "1", 10)
