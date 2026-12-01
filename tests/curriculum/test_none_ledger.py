"""scripts/trace_design/none_ledger.py: the none ledger, the duplicate and conflict measures behind the DSL holdout,
and the staleness gate.

The staleness gate is two tests, both cheap (no draw):
- the family-file part: the ledger, its TSV and the holdout fragment are recomputed from the current family files,
  the queue notes, the schedule and the committed census measurements (`none-ledger.census.json`), and must equal
  the committed files byte for byte; no flag may be unresolved;
- the draw-measured part: the committed census records a digest of its inputs (the generators, the spinner and its
  banks, the formatter, the sampler, the stage registry, the seeds); the digest of the current tree must equal it.
A wave that adds or revives a none row, changes a coverage row or a generator, cannot land without regenerating.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/trace_design"))

import none_ledger as NL  # noqa: E402


@pytest.fixture(scope="module")
def census() -> dict:
    return NL.load_census_json()


# ---------------------------------------------------------------------------
# The staleness gate
# ---------------------------------------------------------------------------

def test_the_committed_census_matches_its_inputs(census):
    assert census["inputs"] == NL.census_inputs_digest(), (
        "the census inputs moved (a generator, the spinner, the formatter or the stage registry); run: "
        f"{NL.REGEN_CENSUS}")
    assert census["version"] == NL.CENSUS_VERSION, f"run: {NL.REGEN_CENSUS}"
    assert census["stages"] == NL.census_stages(), f"the census stage list moved; run: {NL.REGEN_CENSUS}"


def test_the_committed_ledger_tsv_and_holdout_are_what_the_tool_writes(census):
    stale = NL.stale_outputs(census)
    assert not stale, f"stale: {stale}; run: {NL.REGEN_LEDGER}"


def test_the_failure_messages_name_the_regeneration_commands():
    assert NL.REGEN_LEDGER in NL.__doc__ and "census --workers 2" in NL.__doc__
    assert NL.REGEN_CENSUS.endswith(NL.REGEN_LEDGER) and "flock" in NL.REGEN_CENSUS


def test_a_changed_coverage_row_makes_the_gate_fail(census, monkeypatch):
    """Falsification in-process: the gate sees a none row that disappeared (a wave gave the lane a record). The
    edit of a real family file is in the round 2 gate evidence (`ignored/spec03/w-none/logs2/falsify_staleness.txt`)."""
    rows = NL.none_rows()
    victim = next(r for r in rows if r.stage == "6.10.1")
    monkeypatch.setattr(NL, "none_rows", lambda: [r for r in rows if r is not victim])
    assert NL.stale_outputs(census), "removing a none row left every written file unchanged"


def test_a_moved_census_input_changes_the_digest(tmp_path, monkeypatch):
    before = NL.census_inputs_digest()
    fake = tmp_path / "src/olympiad_data/generators"
    fake.mkdir(parents=True)
    (fake / "x.py").write_text("A = 1\n")
    helper = tmp_path / "src/olympiad_data/symbolic/h.py"  # outside CENSUS_INPUTS, but imported by the census
    helper.parent.mkdir(parents=True)
    helper.write_text("B = 1\n")
    monkeypatch.setattr(NL, "ROOT", tmp_path)
    one = NL.census_inputs_digest(loaded=["src/olympiad_data/symbolic/h.py"])
    (fake / "x.py").write_text("A = 2\n")
    two = NL.census_inputs_digest(loaded=["src/olympiad_data/symbolic/h.py"])
    helper.write_text("B = 2\n")
    three = NL.census_inputs_digest(loaded=["src/olympiad_data/symbolic/h.py"])
    assert len({before, one, two, three}) == 4
    assert NL.census_inputs_digest(loaded=[]) != three  # the recorded import closure is part of the digest


def test_the_census_records_its_executed_import_closure(census):
    files = census["input_files"]
    assert "src/olympiad_data/generators/registry.py" in files
    assert "src/olympiad_data/certification/__init__.py" in files
    assert all(f.startswith("src/") and f.endswith(".py") for f in files)


# ---------------------------------------------------------------------------
# Classes and rules
# ---------------------------------------------------------------------------

def test_every_none_row_has_exactly_one_rule_class_and_every_rule_is_used():
    rows = NL.none_rows()
    assert len(rows) > 600  # 669 at 06e6f2e + W-D83
    used = set()
    for row in rows:
        cls, why, index = NL.classify(row)
        assert cls in NL.CLASSES and why
        used.add(index)
    assert used == set(range(len(NL.RULES))), f"rules no row uses: {sorted(set(range(len(NL.RULES))) - used)}"


def test_every_accepted_hand_check_is_used(census):
    ledger = NL.build_ledger(census)
    flagged = [(r["stage"], r["lane"]) for r in ledger["rows"] if r["flags"]]
    unused = [entry[:2] for entry in NL.ACCEPTED
              if not any(NL.re.fullmatch(entry[0], s) and NL.re.fullmatch(entry[1], lane) for s, lane in flagged)]
    assert not unused, f"ACCEPTED entries no flagged row uses: {unused}"


def test_the_class_set_is_closed_and_splits_into_breaking_and_lane_local():
    breaks = {c for c, (b, _) in NL.CLASSES.items() if b}
    assert breaks == {"copy", "constant", "unstated", "unasked", "mismatch", "meta"}
    assert {"reader", "lean_cannot", "duplicate_row", "other"} <= set(NL.CLASSES) - breaks
    assert all(rule.cls in NL.CLASSES for rule in NL.RULES)


@pytest.mark.parametrize("question, answer, printed", [
    ("Find the domain of $H(t) = 7/(t + 100)$?", "t ≠ −100", True),         # a negated number
    ("A value 10,000 changes by 0%. Find F.", "10,000", True),              # thousands commas
    ("Solve $|x| = 530$", "x = 530 \\text{ or } x = -530", True),
    ("Compute $\\log_{4}(1,024)$.", "5", False),                            # computed
    ("Classify as tautology, contradiction, or satisfiable.", "tautology", True),
    ("Is H normal in G?", "normal;|H|=3,|G|=6", False),
])
def test_the_copy_measure(question, answer, printed):
    assert NL.answer_printed(question, answer) is printed


def test_form_and_words_fold_numerals_and_math():
    assert NL.skeleton("Evaluate log-one $\\log_{95}1$") == "Evaluate log-one $\\log_{#}#$"
    assert NL.words("For $D={1,2}$, optimize $1/(x−2)$ if feasible.") == "For $, optimize $ if feasible."


def test_queue_ranges_expand_within_a_substage_only():
    assert NL._expand_range("20.1", "20.4") == ["20.1", "20.2", "20.3", "20.4"]
    assert NL._expand_range("2.16.2", "2.17.4") == ["2.16.2", "2.17.4"]
    entries = {e["id"]: e for e in NL.queue_entries()}
    assert {"20.1", "20.6", "20.15"} <= entries["D-37"]["stages"] and "20.7" not in entries["D-37"]["stages"]


# ---------------------------------------------------------------------------
# Measures on fixtures
# ---------------------------------------------------------------------------

def _write_census(root: Path, stages: dict) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    for stage, draws in stages.items():
        (root / f"{stage}.jsonl").write_text("".join(json.dumps(d) + "\n" for d in draws))
    return root


def _draw(seed, q, a, b="t", lane="L", t=None):
    return {"seed": seed, "gi": 0, "gen": "g", "lane": lane, "q": q, "a": a, "t": t or q, "b": b}


def test_duplicate_pairs_and_groups(tmp_path):
    census = _write_census(tmp_path / "c", {
        "9.1": [_draw(s, f"Find {s}+1.", str(s + 1)) for s in (1, 2)],
        "9.2": [_draw(s, f"Find {s}+1.", str(s + 1)) for s in (1, 2)],                 # byte-identical
        "9.3": [_draw(s, f"Compute {s} plus 1.", str(s + 1)) for s in (1, 2)],         # other words, same trace
        "9.4": [_draw(1, "Find 1+1.", "2")],                                             # subset of 9.1
        "9.5": [_draw(s, f"Find {s}+1.", str(s + 1), b="other") for s in (1, 2)],      # same q, another trace
    })
    stages = ["9.1", "9.2", "9.3", "9.4", "9.5"]
    pairs, conflicts, _ = NL.census_pairs(stages, census)
    by = {(p["a"], p["b"]): p for p in pairs}
    assert by[("9.2", "9.1")]["same_ab"] == 2 and by[("9.3", "9.1")]["other_words"] == 2
    assert by[("9.5", "9.1")]["same_q"] == 2 and by[("9.5", "9.1")]["same_ab"] == 0  # a conflict, not a duplicate
    groups, held = NL.duplicate_groups(pairs, order=stages)
    assert held == {"9.2": "9.1", "9.3": "9.1", "9.4": "9.1"}
    assert [g["members"] for g in groups if g["kind"] != "subset"] == [["9.1", "9.2", "9.3"]]
    _, held = NL.duplicate_groups(pairs, order=["9.1", "9.3"])  # a stage outside the order is never held
    assert held == {"9.3": "9.1"}


def test_conflicts_count_any_seed_and_spin_only_and_hold_the_odd_stage(tmp_path):
    census = _write_census(tmp_path / "c", {
        "9.1": [_draw(1, "Factor x^2+3x+2.", "(x+1)(x+2)")],
        "9.2": [_draw(5, "Factor x^2+3x+2.", "(x+1)(x+2)")],                            # agrees, another seed
        "9.3": [_draw(7, "Factor x^2+3x+2.", "(x+1)(x+2)", b="split")],                 # another trace
        "9.4": [_draw(2, "Solve x+1=2 now.", "1", t="{{Q}} x+1=2"),
                _draw(3, "Q x+1=2", "1", b="t")],
        "9.5": [_draw(2, "Work out x+1=2.", "x=1", t="{{Q}} x+1=2")],                   # spin only, another answer
        "9.6": [_draw(4, "Factor x^2+3x+2.", "(x+1)(x+2)", b="other")],                 # another trace again
    })
    stages = ["9.1", "9.2", "9.3", "9.4", "9.5", "9.6"]
    _, conflicts, within = NL.census_pairs(stages, census)
    by = {(c["a"], c["b"]): c for c in conflicts}
    assert ("9.1", "9.2") not in by and by[("9.3", "9.1")]["differ"] == 1 and by[("9.3", "9.1")]["answer"] == 0
    assert by[("9.5", "9.4")]["answer"] == 1 and by[("9.5", "9.4")]["example"]["kind"] == "t"
    parts, edges = NL.conflict_parts(conflicts, stages)
    assert parts == [("9.1", "9.2", "9.3", "9.6"), ("9.4", "9.5")]
    # The degree heuristic (offered for a part nobody has read): 9.3 and 9.6 each disagree with 3 stages, 9.1 and
    # 9.2 with 2, so the two top members are proposed and the proposal is unclear; without 9.6, 9.3 stands alone.
    assert NL.conflict_proposal(parts[0], edges) == (["9.3", "9.6"], True)
    no6 = NL.conflict_parts([c for c in conflicts if "9.6" not in (c["a"], c["b"])], stages)
    assert NL.conflict_proposal(no6[0][0], no6[1]) == (["9.3"], False)
    assert NL.conflict_proposal(parts[1], edges) == (["9.4", "9.5"], True)
    # An unread part is unresolved; a reading holds exactly what it names; a reading whose stage set is not the
    # part (a new edge joined it) does not apply.
    held, unresolved = NL.conflict_holds(conflicts, stages, readings=[])
    assert held == {} and len(unresolved) == 2 and "proposes 9.3, 9.6, unclear" in unresolved[0]
    readings = [(("9.1", "9.2", "9.3", "9.6"), ("9.3", "9.6"), False, "r1"), (("9.4", "9.5"), ("9.5",), False, "r2")]
    held, unresolved = NL.conflict_holds(conflicts, stages, readings=readings)
    assert unresolved == [] and set(held) == {"9.3", "9.6", "9.5"}
    assert held["9.3"] == {"with": ["9.1", "9.2", "9.6"], "unclear": False, "why": "r1"}
    held, unresolved = NL.conflict_holds(conflicts, stages, readings=[(("9.4", "9.5", "9.6"), ("9.5",), True, "x")])
    assert held == {} and len(unresolved) == 2
    assert within == {}


def test_every_conflict_reading_is_used_and_holds_members_of_its_part(census):
    ledger = NL.build_ledger(census)
    parts, _ = NL.conflict_parts(ledger["conflicts"], [*ledger["old"], *ledger["siblings"]])
    assert ledger["conflict_unresolved"] == []
    assert sorted(frozenset(p) for p in parts) == sorted(frozenset(r[0]) for r in NL.CONFLICT_READINGS)
    for part, hold, unclear, why in NL.CONFLICT_READINGS:
        assert hold and set(hold) <= set(part) and why
        assert not unclear or set(hold) == set(part), "an unclear part holds every member"


def test_stage_measures_and_flags(tmp_path):
    raw = [
        *[_draw(s, f"Evaluate log-one $\\log_{{{s}}}1$", "0", lane="one") for s in (2, 3, 4)],
        *[_draw(s, f"Evaluate $\\log_{{{s}}}{s * s}$", "2", lane="sq") for s in (2, 3)],
        *[_draw(s, f"Evaluate $\\log_{{{s}}}{s}$", "1", lane="sq") for s in (5,)],
    ]
    m = NL.stage_measures("9.1", {"lanes": {"9.1": NL.lane_counts(raw)}})
    assert (m["one"]["k"], m["one"]["wording"]) == (1, 1.0)
    assert NL.flags("not_built", m["one"]) and not NL.flags("constant", m["one"])
    assert NL.flags("constant", m["sq"])  # two answers, and the form does not decide them all


def test_the_holdout_fragment_the_tool_writes_loads_in_the_composer():
    from olympiad_data.curriculum.phase_compose import load_dsl_holdout

    old, siblings = NL.trained_stages()
    ledger = {"inputs": "x", "held": {
        old[0]: {"class": {"copy", f"duplicate of {old[1]}"}, "lanes": ["x (lean)"], "d_ids": {"D-37"}},
        siblings[0]: {"class": {f"conflict with {old[2]} (unclear which is wrong)"}, "lanes": [], "d_ids": set()},
    }}
    path = ROOT / "ignored" / "none-ledger" / "_test_holdout.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(NL.holdout_yaml(ledger))
    try:
        held = load_dsl_holdout(str(path), ROOT / "configs", [*old, *siblings])
    finally:
        path.unlink()
    assert held[old[0]] == {"class": ["copy", f"duplicate of {old[1]}"], "d_ids": ["D-37"], "lanes": "x (lean)"}
    assert held[siblings[0]]["class"] == [f"conflict with {old[2]} (unclear which is wrong)"]


def test_the_committed_holdout_lists_the_ledgers_held_stages(census):
    ledger = NL.build_ledger(census)
    assert yaml.safe_load(NL.HOLDOUT.read_text())["stages"].keys() == ledger["held"].keys()


# ---------------------------------------------------------------------------
# The measured DSL triggers (Q-DSL audit, 2026-11-06)
# ---------------------------------------------------------------------------

def test_false_equalities_recompute_each_equality_exactly():
    checked, bad = NL.false_equalities([
        "eval: x₁=2−(−11)/4=−11/4=19/4",                 # 77.x Newton: the middle piece is false
        "lemma: L_pac |Aᶜ|=6−2=4/6 → P(Aᶜ)=2/3",          # 31.15: count and probability glued
        "$4 + 5 = 9$, $9 × 2 = 18$",                      # true
        "check: 20 mod 10=0",                             # a congruence is skipped
        "$\\frac{3}{4} = 0.75 = 3/4$",                   # true across notations
        "$1,203 = 1203$",                                 # thousands comma
    ])
    assert [b["line"][:8] for b in bad] == ["eval: x₁", "eval: x₁", "lemma: L"]
    assert checked >= 8


def test_computed_lines_and_dsl_instances():
    assert NL.computed_line("construct: x==8 mod 18") and NL.computed_line("eval: \\det=4·14−6·6=56−36=20")
    assert not NL.computed_line("$D = b^2 − 4ac$")                                  # a formula
    assert not NL.computed_line("branch_exhaustive: modulus=2; residues={0,1}")    # a convention
    assert not NL.computed_line("rw: 0≤k≤V−1 ∧ V·k≡0(\\bmod 2) ⇒ E=V·k/2")        # a rule, not a solved congruence
    one = {"s": ["$H = πe²$"], "a": "100π"}
    two = {"s": ["$K = πl²$"], "a": "100π"}
    assert NL.dsl_instance(one) == NL.dsl_instance(two)  # W-D83: one-letter names are not data (5.9.3)
    assert NL.dsl_instance(one) != NL.dsl_instance({"s": ["$H = πe²$"], "a": "64π"})


def test_verbatim_copy_is_the_audit_harness_leak_measure():
    assert NL.verbatim_copy("Use forall-intro on t^4>=0.", "t^4>=0")             # 24.7
    assert NL.verbatim_copy("For z=1/2+0i -> 3-2i, find w.", "w=3−2i")           # labelled value, minus folded
    assert not NL.verbatim_copy("Find 2+3.", "5")
    assert not NL.verbatim_copy("Is 1 a unit?", "x=1")                           # a one-character value is not
    assert not NL.verbatim_copy("Work out $29.417$ $10^{-2}$?", "1")             # a whole token only (4.1)
    assert not NL.verbatim_copy("Work out $27.28 ÷ 6.82$?", "4")
    menu = frozenset({"possible", "not possible"})
    assert not NL.verbatim_copy("Can dominoes tile it: possible or not possible?", "possible", menu)   # 15.19
    assert NL.verbatim_copy("Alternate interior $∠1=31°$. What is $∠2$.", "31°", frozenset({"31°", "91°"}))  # 9.2
    assert NL.LEAK_HI == 0.50


def test_the_piecewise_oracle_finds_the_dropped_solution_of_d56():
    q = "Solve $f(y) = {5y − 5, y < −1; -4y + 2, y ≥ −1}$, $f(y) = −40$?"
    from fractions import Fraction

    assert NL.piecewise_solutions(q) == [Fraction(-7), Fraction(21, 2)]
    assert NL._answer_values("y = −7") == [Fraction(-7)]
    assert NL.piecewise_solutions("Find the root of $f(x) = {x − 6, x < 4; 4x + 6, x ≥ 4}$, $f(x) = −9$?") == [-3]


_LANE = {"n": 75, "wording": 0.4, "copy": 0.0}


@pytest.mark.parametrize("m, confirmed", [
    ({"k": 1, "template": 0.0, "instances": 75}, False),   # 32.4 edge: a verdict the matrix shapes decide
    ({"k": 1, "template": 0.97, "instances": 61}, True),   # 69.3 singular: "rejection certificate" says it
    ({"k": 1, "template": 0.0, "instances": 1}, True),     # 9.8 near-boundary: one triangle on every draw
    ({"k": 3, "template": 0.0, "instances": 40}, False),   # not one answer: not a constant at all
    ({"k": 3, "template": 0.13, "instances": 40}, True),   # 13.14: a template fixes 13% of the draws
    ({"k": 1, "template": 0.0, "instances": 40, "wording": 1.0}, True),  # the form decides stage-wide (20.7)
    ({"k": 2, "template": 0.0, "instances": 40, "copy": 1.0}, True),     # printed on every draw (27.7)
])
def test_a_constant_row_holds_only_when_the_dsl_lane_confirms_it(m, confirmed):
    assert NL.dsl_confirms_constant({**_LANE, **m}) is confirmed


def _stage_block(**kw):
    base = {"draws": 400, "errors": 0, "dsl_inst": 100, "const_calc": [], "vcopy_n": 0, "fe_n": 0, "fe_lines": 0,
            "cert_n": 40, "cert_fail_n": 0}
    return {"_stage": {**base, **kw}}


def test_triggers_fire_need_a_reading_and_release_when_they_stop():
    data = {"within": {"9.3": {"draws": 7, "example": {"question": "q", "answers": ["1", "2"]}}}, "lanes": {
        "9.1": _stage_block(fe_n=12, fe_lines=1, fe_ex={"seed": 3, "line": "x=2=3", "a": "2", "b": "3"}),
        "9.2": _stage_block(dsl_inst=6),  # below the instance floor (7)
        "9.3": _stage_block(),
        "9.4": _stage_block(vcopy_n=200),
        "9.5": _stage_block(cert_fail_n=40, cert_ex="ValueError: unsupported strategy key"),
        "9.6": _stage_block(or_n=400, or_bad_n=90, or_ex={"seed": 1, "q": "q", "a": "x=1", "truth": "1, 2"}),
        "9.7": _stage_block(cert_fail_n=3),  # a partial certification failure does not fire
        "9.8": _stage_block(const_calc=["construct: x==8 mod 18"]),  # 28.7: a constant CRT leaf
    }}
    stages = sorted(data["lanes"])
    fired, held, unresolved = NL.trigger_holds(data, stages, readings=[])
    assert {s: [t for t, _ in v] for s, v in fired.items()} == {
        "9.1": ["false_equality"], "9.2": ["constant_data"], "9.3": ["internal_conflict"], "9.4": ["dsl_copy"],
        "9.5": ["cert_fail"], "9.6": ["wrong_answer"], "9.8": ["constant_data"]}
    assert held == {} and len(unresolved) == 7
    readings = [(t, s, s != "9.4", "read") for s, v in fired.items() for t, _ in v]
    fired, held, unresolved = NL.trigger_holds(data, stages, readings=readings)
    assert unresolved == [] and set(held) == {"9.1", "9.2", "9.3", "9.5", "9.6", "9.8"}  # 9.4 read sound: not held
    data["lanes"]["9.1"]["_stage"]["fe_n"] = 0  # the renderer fix lands: the trigger stops, the stage is released
    fired, held, _ = NL.trigger_holds(data, stages, readings=readings)
    assert "9.1" not in held and "9.1" not in fired


def test_every_trigger_reading_is_used_and_no_trigger_is_unread(census):
    ledger = NL.build_ledger(census)
    assert not [u for u in ledger["conflict_unresolved"] if u.startswith("trigger")]
    used = {(t, s) for s, v in ledger["fired"].items() for t, _ in v}
    unused = [r[:2] for r in NL.TRIGGER_READINGS if not any(t == r[0] and re.fullmatch(r[1], s) for t, s in used)]
    assert not unused, f"readings whose trigger no longer fires (the fix landed: delete them): {unused}"


def test_every_dsl_constant_reading_keeps_a_constant_row(census):
    """A DSL_CONSTANT_READINGS entry is used: some row of its stage and lane has rule class `constant` and stays
    `constant` (the reading is why); else the row changed: delete or rewrite the reading."""
    rows = NL.build_ledger(census)["rows"]
    for stage_re, lane_re, _why in NL.DSL_CONSTANT_READINGS:
        hit = [r for r in rows if re.fullmatch(stage_re, r["stage"]) and re.fullmatch(lane_re, r["lane"])
               and r["rule_class"] == "constant"]
        assert hit and all(r["class"] == "constant" for r in hit), (stage_re, lane_re)


def test_a_label_constant_on_sound_dsl_is_released(census):
    """Q-DSL W8: 32.4's tool label `rejected:incompatible_dimensions` is a verdict the matrix shapes decide; the
    row is `tool_label` and the stage trains."""
    ledger = NL.build_ledger(census)
    row = next(r for r in ledger["rows"] if r["stage"] == "32.4")
    assert (row["rule_class"], row["class"], row["breaks"]) == ("constant", "tool_label", "no")
    assert "32.4" not in ledger["held"]
