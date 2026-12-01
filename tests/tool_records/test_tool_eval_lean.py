"""The tool scorer on Lean rows (Spec 03 R-1, task T-206; training/tool_eval.py).

A Lean generation scores ``exec`` when the kernel accepts its program,
``pred`` when its predicted response equals what the kernel printed for it,
and ``answer`` when its program holds the gold value at the gold answer spans
(``read_marked_values``). The unit tests use a recorded checker (the kernel's
verdicts written out); ``test_scores_on_the_3070`` runs the real kernel and
needs TOOLREC_LEAN=1.
"""
from __future__ import annotations

import os

import pytest

from olympiad_data.core.record_format import RecordFormatConfig
from olympiad_data.training.tool_eval import LeanChecker, LeanGold, score_tool_generations

FMT = RecordFormatConfig(mode="think_boxed").bind("<|endoftext|>")
QUESTION = "An injective function satisfies $f(9x-7)=f(-x+9)$. Solve for $x$."
BODY = ("import Mathlib\n"
        "theorem t (f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) (h2 : f (9 * x - 7) = f (-x + 9)) : x = 8 / 5 := by\n"
        "  have h3 := h1 h2\n"
        "  linarith")
AT = BODY.index("8 / 5")
GOLD = LeanGold("", BODY, ((AT, AT + 5),))
UNUSED = ("Main.lean:2:45: warning: Variable name `h1` is not explicitly referenced.\n\n"
          "The binding can be removed (if unused) or named `_` (if used implicitly).\n\n"
          "Note: This linter can be disabled with `set_option linter.unusedVariables false`")


class Recorded:
    """A checker that answers from a table (body -> (accepted, output))."""

    def __init__(self, table: dict) -> None:
        self.table, self.seen = table, []

    def check_many(self, bodies):
        self.seen += list(bodies)
        return [self.table[b] for b in bodies]


def _gen(body: str, response: str = "", tool: str = "lean") -> str:
    spans = [] if tool == "lean" else None
    record = FMT.render_tool(QUESTION, tool, body, response, answer_spans=spans)
    return record.text[record.label_start:]


def test_the_gold_record_scores_one():
    checker = Recorded({BODY: (True, "")})
    out = score_tool_generations([_gen(BODY)], [GOLD], FMT, executor=None, lean_checker=checker)
    assert (out["exec_acc"], out["pred_acc"], out["answer_acc"], out["num_malformed"]) == (1.0, 1.0, 1.0, 0)
    assert checker.seen == [BODY]


def test_the_three_lean_scores_separate():
    wrong_value = BODY.replace("8 / 5", "7 / 5")  # the kernel refuses it; the statement holds the wrong value
    no_inj = BODY.replace("have h3 := h1 h2", "have h3 : 9 * x - 7 = -x + 9 := by sorry")
    table = {wrong_value: (False, "Main.lean:4:2: error: linarith failed to find a contradiction"),
             no_inj: (False, "Main.lean:3:2: warning: declaration uses 'sorry'"),
             BODY: (True, "")}
    gens = [
        _gen(wrong_value),                 # exec 0, pred 0 (it predicted silence), answer 0
        _gen(no_inj, UNUSED),              # exec 0, pred 0 (another message), answer 1 (the value is right)
        _gen(BODY, ""),                    # exec 1, pred 1, answer 1
        _gen(BODY, UNUSED),                # exec 1, pred 0: it predicted a warning the kernel did not print
    ]
    out = score_tool_generations(gens, [GOLD] * 4, FMT, executor=None, lean_checker=Recorded(table))
    assert [(s.exec, s.pred, s.answer) for s in out["per_sample"]] == [
        (0.0, 0.0, 0.0), (0.0, 0.0, 1.0), (1.0, 1.0, 1.0), (1.0, 0.0, 1.0)]
    assert out["per_sample"][0].stdout.startswith("Main.lean:4:2: error")


def test_a_row_without_spans_answers_by_its_theorem_line():
    gold = LeanGold("", BODY, ())
    other = BODY.replace("(x : ℝ)", "(y : ℝ)")
    out = score_tool_generations([_gen(BODY), _gen(other)], [gold, gold], FMT, executor=None,
                                 lean_checker=Recorded({BODY: (True, ""), other: (False, "x")}))
    assert [s.answer for s in out["per_sample"]] == [1.0, 0.0]


def test_a_program_the_runner_cannot_check_is_not_sent():
    bare = "theorem t : 1 = 1 := rfl"  # no import line: not a record program
    checker = Recorded({})
    out = score_tool_generations([_gen(bare)], [GOLD], FMT, executor=None, lean_checker=checker)
    s = out["per_sample"][0]
    assert (s.exec, s.pred, s.answer, s.stdout, s.malformed) == (0.0, 0.0, 0.0, None, None)
    assert checker.seen == []


def test_the_wrong_tool_on_a_lean_row_is_malformed():
    py = _gen("print(8/5)", "1.6", tool="python")
    out = score_tool_generations([py], [GOLD], FMT, executor=None, lean_checker=Recorded({}))
    assert out["parse_fail"]["wrong_tool"] == 1 and out["exec_acc"] == 0.0


def test_a_lean_gold_needs_a_checker():
    with pytest.raises(ValueError, match="lean_checker"):
        score_tool_generations([_gen(BODY)], [GOLD], FMT, executor=None)
    with pytest.raises(ValueError, match="not a str or a LeanGold"):
        score_tool_generations([_gen(BODY)], [object()], FMT, executor=None)


@pytest.mark.skipif(os.environ.get("TOOLREC_LEAN") != "1", reason="needs the 3070 (set TOOLREC_LEAN=1)")
def test_scores_on_the_3070():
    """The real kernel: the gold program checks silently; a wrong value is
    refused; an unused hypothesis prints the linter warning, which a
    prediction of silence gets wrong."""
    wrong = BODY.replace("8 / 5", "7 / 5")
    unused = BODY.replace("  have h3 := h1 h2\n  linarith", "  have h3 := h1 h2\n  have h4 : (1 : ℝ) = 1 := rfl\n  linarith")
    unused = unused.replace("(h2 : f (9 * x - 7) = f (-x + 9))", "(h2 : f (9 * x - 7) = f (-x + 9)) (h9 : (0 : ℝ) < 1)")
    out = score_tool_generations([_gen(BODY), _gen(wrong), _gen(unused)], [GOLD] * 3, FMT, executor=None,
                                 lean_checker=LeanChecker())
    scores = [(s.exec, s.pred, s.answer) for s in out["per_sample"]]
    assert scores[0] == (1.0, 1.0, 1.0)
    assert scores[1][0] == 0.0 and scores[1][2] == 0.0 and "error" in out["per_sample"][1].stdout
    assert scores[2][0] == 1.0 and scores[2][1] == 0.0
    assert "Variable name `h9` is not explicitly referenced" in out["per_sample"][2].stdout
    assert out["per_sample"][2].stdout.startswith("Main.lean:2:")
