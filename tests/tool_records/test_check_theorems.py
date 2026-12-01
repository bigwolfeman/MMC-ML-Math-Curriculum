"""The theorems admission and the linter kernel-check beside a Lean record's
`t` (`lane_spec.check_theorems`, the one source, STYLE §5.3-§5.4), through
the emitter's reject-code mapping.

Each test names the rule it guards: a holed outcome gets `u`; every other
plain label gets a refutation `rK`; every other holed outcome ((value) or a
pattern label) gets `rv`, `rv2`, ...; a P / ¬ P pair and a claim need the
non-vacuity witness `w` when the signature carries hypotheses."""
from __future__ import annotations

import pytest

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS

from lane_fixtures import CRT_LANE, Q


def lane_of(text: str):
    lane = LS.parse_lane("test", 1, text)
    assert not lane.errors, lane.errors
    return lane


def test_value_record_gets_u_and_refutes_every_label():
    lane = lane_of(CRT_LANE)
    _, names = E.check_theorems(lane, E.emit(lane, Q, "16 mod 30"))
    assert names == ("t", "u", "ht", "r1")


def test_label_record_refutes_the_value_outcome():
    lane = lane_of(CRT_LANE)
    q = r"Analyze the non-coprime CRT system $x\equiv 3\pmod{6}$, $x\equiv 0\pmod{8}$."
    text, names = E.check_theorems(lane, E.emit(lane, q, "no solution"))
    assert names == ("t", "rv", "htrv") and text.startswith("theorem rv : ¬ (∃ (v1 : ℕ) (v2 : ℕ), ")


NEG_PAIR = "\n".join([
    "stage: 9.9", "lane: a b", "tool: lean", "kind: verdict",
    "verdict: yes => theorem t (x : ℝ) (h1 : #1 < x) : x ≠ #2 := by",
    "verdict: no => theorem t (x : ℝ) (h1 : #1 < x) : ¬ (x ≠ #2) := by",
])


def test_negation_pair_with_hypotheses_needs_the_witness():
    lane = lane_of(NEG_PAIR + "\nwitness: exact ⟨#1 + 1, by norm_num⟩")
    sig = "theorem t (x : ℝ) (h1 : 3 < x) : x ≠ 7 := by"
    m = LS.match_template(lane.verdicts()["yes"][0], sig, [], LS.question_numbers("3 and 7"))
    text, names = LS.check_theorems(lane, "yes", 0, sig, m, [])
    assert names == ("t", "w")
    assert text == "theorem w : ∃ (x : ℝ), (3 < x) := by\n  exact ⟨3 + 1, by norm_num⟩"


def test_missing_witness_is_a_reject():
    lane = lane_of(NEG_PAIR)
    sig = "theorem t (x : ℝ) (h1 : 3 < x) : x ≠ 7 := by"
    m = LS.match_template(lane.verdicts()["yes"][0], sig, [], LS.question_numbers("3 and 7"))
    with pytest.raises(LS.FillError) as ei:
        LS.check_theorems(lane, "yes", 0, sig, m, [])
    assert ei.value.code == "no_witness"


SERIES = "\n".join([
    "stage: 71.9", "lane: s", "tool: lean", "kind: value verdict", "type: rational", "hole-type: ℝ",
    "verdict: converges, S=$0 => theorem t : HasSum (fun n : ℕ => (1 / #1 : ℝ) ^ n) ?(1) := by",
    "verdict: diverges, |r|-1=$0 => theorem t : ¬ Summable (fun n : ℕ => (#1 : ℝ) ^ n) ∧ |(#1 : ℝ)| - 1 = ?1 := by",
    "verdict: undefined => theorem t : (#1 : ℝ) = 0 := by",
    "refute: converges, S=$0 => rintro ⟨v1, h1⟩",
    "refute: diverges, |r|-1=$0 => rintro ⟨v1, h1, h2⟩",
    "refute: undefined => norm_num",
    "---",
    "  intro v1 h",
    "  exact h.unique t",
])


def test_pattern_outcome_gets_u_and_refutes_the_other_pattern_and_the_label():
    lane = lane_of(SERIES)
    sig = "theorem t : HasSum (fun n : ℕ => (1 / 3 : ℝ) ^ n) (3 / 2) := by"
    tmpl = lane.verdicts()["converges, S=$0"][0]
    m = LS.match_template(tmpl, sig, ["3 / 2"], LS.question_numbers("ratio 3"))
    assert m is not None
    text, names = LS.check_theorems(lane, "converges, S=$0", 0, sig, m, ["3 / 2"])
    assert names == ("t", "u", "ht", "rv", "htrv", "r1")  # table order: diverges (valued), then undefined
    assert "theorem r1 : ¬ ((3 : ℝ) = 0) := by" in text
    assert "theorem rv : ¬ (∃ (v1 : ℝ), ¬ Summable (fun n : ℕ => (3 : ℝ) ^ n) ∧ |(3 : ℝ)| - 1 = v1) := by" in text
    assert "theorem u : ∀ (v1 : ℝ), (HasSum (fun n : ℕ => (1 / 3 : ℝ) ^ n) v1) → v1 = 3 / 2 := by" in text


def test_plain_label_record_refutes_both_patterns():
    lane = lane_of(SERIES)
    sig = "theorem t : (0 : ℝ) = 0 := by"
    m = LS.match_template(lane.verdicts()["undefined"][0], sig, [], LS.question_numbers("ratio 0"))
    _, names = LS.check_theorems(lane, "undefined", 0, sig, m, [])
    assert names == ("t", "rv", "htrv", "rv2", "htrv2")
