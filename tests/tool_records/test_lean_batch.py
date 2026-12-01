"""The batched Lean runner: file layout, per-theorem verdicts, and the rule
that a run which did not run is never a verdict (STYLE.md §11).

The parsing tests use canned Lean output. `test_batch_on_the_3070` runs a real
batch and needs the 3070: it runs only with TOOLREC_LEAN=1."""
from __future__ import annotations

import os

import pytest

from olympiad_data.tool_records import lean_batch as LB

GOOD = "import Mathlib\ntheorem t : 2 + 2 = 4 := by\n  norm_num"
BAD = "import Mathlib\ntheorem t : 2 + 2 = 5 := by\n  norm_num"


def test_file_layout_scopes_each_body():
    text, ranges = LB.build_file([LB.Item(GOOD), LB.Item("import Mathlib\nopen Real\ntheorem t : π = π := by\n  rfl")])
    lines = text.split("\n")
    assert lines[0] == "import Mathlib" and lines.count("import Mathlib") == 1
    assert lines[ranges[1][0] - 1] == "namespace R1" and lines[ranges[1][1] - 1] == "end R1"
    assert "open Real" in lines[ranges[1][0] - 1: ranges[1][1]]
    assert "#print axioms R0.t" in lines and "#print axioms R1.t" in lines


def test_verdict_per_item():
    items = [LB.Item(GOOD), LB.Item(BAD)]
    _, ranges = LB.build_file(items)
    out = "\n".join([
        f"/tmp/x.lean:{ranges[1][0] + 2}:2: error: unsolved goals",
        "'R0.t' depends on axioms: [propext]",
        "'R1.t' depends on axioms: [propext]",
    ])
    v = LB._verdicts(items, ranges, {"rc": 1, "out": out})
    assert v[0].ok and not v[1].ok and v[1].theorem == "t"


def test_sorry_axiom_rejects():
    items = [LB.Item(GOOD)]
    _, ranges = LB.build_file(items)
    v = LB._verdicts(items, ranges, {"rc": 0, "out": "'R0.t' depends on axioms: [sorryAx]"})
    assert not v[0].ok and "sorryAx" in v[0].reason


def test_silent_failure_is_not_a_verdict():
    items = [LB.Item(GOOD)]
    _, ranges = LB.build_file(items)
    with pytest.raises(LB.LeanNotRun):
        LB._verdicts(items, ranges, {"rc": 255, "out": "ssh: connect to host 3070 port 22: No route to host"})
    with pytest.raises(LB.LeanNotRun):
        LB._verdicts(items, ranges, {"rc": 1, "out": "lean_check: lean_ms=5"})


@pytest.mark.skipif(os.environ.get("TOOLREC_LEAN") != "1", reason="needs the 3070 (set TOOLREC_LEAN=1)")
def test_batch_on_the_3070():
    res = LB.run_batch([LB.Item(GOOD), LB.Item(BAD), LB.Item(GOOD.replace("4", "4 ∧ 1 = 1").replace("norm_num", "exact ⟨rfl, rfl⟩"))])
    assert [v.ok for v in res.verdicts] == [True, False, True]
    assert res.reruns == 1  # the failure was confirmed in a run of its own


@pytest.mark.skipif(os.environ.get("TOOLREC_LEAN") != "1", reason="needs the 3070 (set TOOLREC_LEAN=1)")
def test_16_9_wrong_guesses_are_rejected_by_the_kernel():
    """The emitted 16.9 record for the right guess checks (t, u, r1); the
    same question with a wrong residue, a wrong modulus or the wrong label
    fails in Lean. This is what makes a Lean pass imply a right guess."""
    from olympiad_data.tool_records import emit as E
    from olympiad_data.tool_records import lane_spec as LS

    from lane_fixtures import CRT_LANE, Q

    lane = LS.parse_lane("test", 1, CRT_LANE)
    items = []
    for g in ["16 mod 30", "17 mod 30", "16 mod 60", "no solution"]:
        em = E.emit(lane, Q, g)
        extra, names = E.check_theorems(lane, em)
        items.append(LB.Item(em.body, extra, names))
    res = LB.run_batch(items)
    assert [v.ok for v in res.verdicts] == [True, False, False, False]


@pytest.mark.skipif(os.environ.get("TOOLREC_LEAN") != "1", reason="needs the 3070 (set TOOLREC_LEAN=1)")
def test_vacuous_hypotheses_fail_the_witness():
    """STYLE §5.3 non-vacuity: a verdict record whose other label is its
    negation, over unsatisfiable hypotheses, proves itself; its witness `w`
    is what fails."""
    from olympiad_data.tool_records import emit as E
    from olympiad_data.tool_records import lane_spec as LS

    block = "\n".join([
        "stage: 9.9", "lane: a b", "tool: lean", "kind: verdict",
        "verdict: yes => theorem t (x : ℕ) (h1 : x < #1) (h2 : #2 < x) : x ≠ #3 := by",
        "verdict: no => theorem t (x : ℕ) (h1 : x < #1) (h2 : #2 < x) : ¬ (x ≠ #3) := by",
        "bind: #1=q1 #2=q2 #3=q3",
        "proof: yes => omega",
        "proof: no => omega",
        "witness: exact ⟨#2 + 1, by omega, by omega⟩",
    ])
    lane = LS.parse_lane("test", 1, block)
    assert not lane.errors, lane.errors
    good = E.emit(lane, "Is x below 9 and above 2 never equal to 50?", "yes")
    vac = E.emit(lane, "Is x below 2 and above 9 never equal to 50?", "yes")
    items = [LB.Item(e.body, *E.check_theorems(lane, e)) for e in (good, vac)]
    assert items[1].names == ("t", "w")
    res = LB.run_batch(items)
    assert res.verdicts[0].ok
    assert not res.verdicts[1].ok and res.verdicts[1].theorem == "w"


def test_item_lean_never_reached_is_not_a_verdict():
    """No error in its range and no axioms line: Lean stopped before the item
    (the 2026-09-26 trial lost 21 band-66 records to `maxErrors`)."""
    items = [LB.Item(BAD), LB.Item(GOOD)]
    _, ranges = LB.build_file(items)
    a = ranges[0][0]
    out = f"/tmp/x.lean:{a + 1}:0: error: unsolved goals\n/tmp/x.lean:{a + 2}:0: error: maximum number of errors (100; from option `maxErrors`) reached, exiting"
    v = LB._verdicts(items, ranges, {"rc": 1, "out": out})
    assert not v[0].ok and v[0].ran and v[0].theorem == "t"
    assert not v[1].ok and not v[1].ran


def test_error_on_a_theorem_header_names_that_theorem():
    item = LB.Item(GOOD, "theorem u : 1 = 1 := by\n  rfl", ("t", "u"))
    _, ranges = LB.build_file([item])
    a = ranges[0][0]
    assert LB._theorem_at(item, 1) == "t"  # line a + 1 is `theorem t ...`
    assert LB._theorem_at(item, 4) == "u"  # the header of u, after t's two lines


@pytest.mark.skipif(os.environ.get("TOOLREC_LEAN") != "1", reason="needs the 3070 (set TOOLREC_LEAN=1)")
def test_more_than_100_errors_still_judge_every_item():
    """Lean's default `maxErrors` is 100: past it Lean exits and the later
    items get no verdict. The runner lifts the limit, so one batch of 105 bad
    bodies and one good body judges all 106 with only the one reverse rerun
    of the failures."""
    items = [LB.Item(BAD) for _ in range(105)] + [LB.Item(GOOD)]
    res = LB.run_batch(items)
    assert all(not v.ok and v.ran and v.theorem == "t" for v in res.verdicts[:105])
    assert res.verdicts[105].ok
    assert res.reruns == 105


# ---------------------------------------------------------------- VerdictCache (W-15)

class _Runner:
    """A stand-in for `run_batch`: records each call's bodies, judges BAD-like bodies (`= 5`) as rejected with an
    error message and every other body as accepted with the given messages."""

    def __init__(self, messages=()):
        self.calls = []
        self.messages = tuple(messages)

    def __call__(self, items, **kwargs):
        self.calls.append([it.body for it in items])
        verdicts = [LB.Verdict(False, "line 2: unsolved goals", "t", messages=(LB.Message(2, 2, "error", "unsolved goals"),))
                    if "= 5" in it.body else LB.Verdict(True, "ok", messages=self.messages) for it in items]
        return LB.BatchResult(verdicts, 0, 0, len(items), 0)


WARN = (LB.Message(2, 10, "warning", "unused variable `h1`"),)


@pytest.mark.parametrize("on_disk", [False, True])
def test_a_cache_hit_returns_the_stored_verdict_and_output(tmp_path, on_disk):
    run = _Runner(WARN)
    cache = LB.VerdictCache(tmp_path / "lean" if on_disk else None, "env-A")
    first = cache.check_many([LB.Item(GOOD)], 4, runner=run)
    if on_disk:  # a new cache object (a later run) reads the verdict from disk
        cache = LB.VerdictCache(tmp_path / "lean", "env-A")
    again = cache.check_many([LB.Item(GOOD)], 4, runner=run)
    assert len(run.calls) == 1, run.calls  # the second call never reached the kernel
    assert again[0].ok and again[0].messages == WARN == first[0].messages
    assert LB.lean_response(again[0].messages) == "Main.lean:2:10: warning: unused variable `h1`"


def test_a_stored_verdict_is_one_whole_file_and_no_temporary_is_left(tmp_path):
    """`put` writes a temporary file and renames it, so a reader sees the whole verdict or none of it."""
    cache = LB.VerdictCache(tmp_path, "env-A")
    cache.check_many([LB.Item(GOOD), LB.Item(BAD)], 4, runner=_Runner(WARN))
    files = sorted(p.name for p in tmp_path.iterdir())
    assert len(files) == 2 and all(n.endswith(".json") for n in files), files
    back = LB.VerdictCache(tmp_path, "env-A")
    assert back.get(LB.Item(GOOD)).ok and not back.get(LB.Item(BAD)).ok


def test_a_body_one_character_away_misses(tmp_path):
    run = _Runner()
    cache = LB.VerdictCache(tmp_path, "env-A")
    cache.check_many([LB.Item(GOOD)], 4, runner=run)
    middle, tail = GOOD.replace("2 + 2 = 4", "2 + 2 = 4 "), GOOD + " "  # one character more, inside and at the end
    assert len(middle) == len(tail) == len(GOOD) + 1
    assert cache.get(LB.Item(middle)) is None and cache.get(LB.Item(tail)) is None
    cache.check_many([LB.Item(middle), LB.Item(tail)], 4, runner=run)
    assert run.calls == [[GOOD], [middle, tail]]
    # the theorems beside `t` and the names judged are part of the key too
    assert cache.get(LB.Item(GOOD, "theorem u : True := trivial", ("t", "u"))) is None
    assert cache.get(LB.Item(GOOD, "", ("t", "u"))) is None


def test_a_stored_failure_is_never_turned_into_a_pass(tmp_path):
    run = _Runner()
    LB.VerdictCache(tmp_path, "env-A").check_many([LB.Item(BAD)], 4, runner=run)
    back = LB.VerdictCache(tmp_path, "env-A").check_many([LB.Item(BAD), LB.Item(GOOD)], 4, runner=run)
    assert not back[0].ok and back[0].reason == "line 2: unsolved goals" and back[0].theorem == "t"
    assert LB.lean_response(back[0].messages) == "Main.lean:2:2: error: unsolved goals"
    assert back[1].ok and run.calls == [[BAD], [GOOD]]


def test_another_environment_or_runner_does_not_hit(tmp_path, monkeypatch):
    run = _Runner()
    LB.VerdictCache(tmp_path, "env-A").check_many([LB.Item(GOOD)], 4, runner=run)
    assert LB.VerdictCache(tmp_path, "env-B").get(LB.Item(GOOD)) is None
    monkeypatch.setattr(LB, "RUNNER_VERSION", LB.RUNNER_VERSION + " (bumped)")
    assert LB.VerdictCache(tmp_path, "env-A").get(LB.Item(GOOD)) is None
    with pytest.raises(ValueError, match="remote environment"):
        LB.VerdictCache(tmp_path, "")


def test_a_run_that_did_not_run_is_never_stored(tmp_path):
    cache = LB.VerdictCache(tmp_path, "env-A")
    with pytest.raises(ValueError, match="never reached"):
        cache.put(LB.Item(GOOD), LB.Verdict(False, "no `#print axioms` output for t", "t", ran=False))

    def down(items, **kwargs):
        raise LB.LeanNotRun("ssh: connect to host 3070 port 22: No route to host")
    with pytest.raises(LB.LeanNotRun):
        cache.check_many([LB.Item(GOOD)], 4, runner=down)
    assert cache.get(LB.Item(GOOD)) is None and not list(tmp_path.iterdir())


def test_duplicates_are_checked_once_and_answered_in_order(tmp_path):
    run = _Runner()
    other = GOOD.replace("norm_num", "decide")
    got = LB.VerdictCache(None, "env-A").check_many([LB.Item(GOOD), LB.Item(BAD), LB.Item(GOOD), LB.Item(other)], 2,
                                                     runner=run)
    assert [v.ok for v in got] == [True, False, True, True]
    assert run.calls == [[GOOD, BAD], [other]]  # three distinct bodies, two per run


def test_the_trainers_lean_checker_goes_through_the_cache(tmp_path, monkeypatch):
    from olympiad_data.training.tool_eval import LeanChecker

    run = _Runner()
    monkeypatch.setattr(LB, "run_batch", run)
    monkeypatch.setattr(LB, "remote_environment", lambda host=LB.HOST: f"env of {host}")
    checker = LeanChecker(batch_size=8, host="user@lean-box", cache_dir=str(tmp_path))
    assert checker.check_many([GOOD, BAD, GOOD]) == [(True, ""), (False, "Main.lean:2:2: error: unsolved goals"), (True, "")]
    assert LeanChecker(batch_size=8, host="user@lean-box", cache_dir=str(tmp_path)).check_many([BAD, GOOD]) == [
        (False, "Main.lean:2:2: error: unsolved goals"), (True, "")]
    assert run.calls == [[GOOD, BAD]]  # the second window read both verdicts from disk
