"""The tool-record scorer (training/tool_eval.py, task T-207).

The three scores of Spec 02 §8: `exec` (the program's real stdout equals the
gold response), `pred` (the predicted response equals that stdout) and
`answer` (the predicted response equals the gold). All read the response span of the generation
(`RecordFormat.parse_tool_record` -> `last_response_span`). The generations
here are real pool rows (DESIGN-GUIDE P-1, P-2) rendered in the Spec 03 §3.1
shape, with one field changed at a time.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from olympiad_data.core.record_format import RecordFormatConfig, response_of_stdout
from olympiad_data.training.tool_eval import score_tool_generations

ROWS = Path(__file__).resolve().parents[1] / "core" / "fixtures" / "design_guide_rows.jsonl"
FMT = RecordFormatConfig(mode="think_boxed").bind("<|endoftext|>")


@pytest.fixture(scope="module")
def executor():
    from olympiad_data.tool_records.pyexec import PyExecutor

    with PyExecutor(1) as ex:
        yield ex


@pytest.fixture(scope="module")
def rows(executor) -> list:
    rows = [json.loads(line) for line in ROWS.read_text(encoding="utf-8").splitlines() if line.strip()]
    for row, run in zip(rows, executor.run_many([r["body"] for r in rows])):
        assert run.ok
        row["response"] = response_of_stdout(run.out)
    assert [r["response"] for r in rows] == ["no", "{3, 7}"]
    return rows


def _generation(row: dict, body: str | None = None, response: str | None = None) -> str:
    """What the model writes after the prompt: the record from `<tool_call>` on."""
    record = FMT.render_tool(row["question"], row["tool"], row["body"] if body is None else body,
                             row["response"] if response is None else response)
    return record.text[record.label_start:]


def test_the_right_response_scores_one(rows, executor):
    result = score_tool_generations([_generation(r) for r in rows], [r["response"] for r in rows], FMT, executor)
    assert (result["exec_acc"], result["pred_acc"], result["answer_acc"], result["num_malformed"]) == (1.0, 1.0, 1.0, 0)
    assert [s.stdout for s in result["per_sample"]] == ["no", "{3, 7}"]


def test_an_injected_wrong_response_scores_zero(rows, executor):
    wrong = [_generation(rows[0], response="yes"), _generation(rows[1], response="{7, 3}")]
    result = score_tool_generations(wrong, [r["response"] for r in rows], FMT, executor)
    # The programs are right (exec 1); the guesses match neither their stdout nor the gold.
    assert (result["exec_acc"], result["pred_acc"], result["answer_acc"]) == (1.0, 0.0, 0.0)
    assert [s.predicted for s in result["per_sample"]] == ["yes", "{7, 3}"]


def test_the_three_scores_separate(rows, executor):
    row = rows[1]
    # The right answer under a program that prints something else: exec 0, pred 0, answer 1.
    other = _generation(row, body="print({3, 8})")
    # A program and a response that agree with each other but not with the gold: exec 0, pred 1, answer 0.
    agree = _generation(row, body="print(sorted({8, 3}))", response="[3, 8]")
    # A program that raises: no stdout, so exec 0 and pred 0; the guess is still the gold.
    broken = _generation(row, body="print(1 / 0)")
    # A right program with a wrong guess: exec 1, pred 0, answer 0.
    wrong_guess = _generation(row, response="{3, 8}")
    result = score_tool_generations([other, agree, broken, wrong_guess], [row["response"]] * 4, FMT, executor)
    assert [(s.exec, s.pred, s.answer) for s in result["per_sample"]] == [
        (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0)]
    assert result["per_sample"][2].stdout is None


def test_malformed_generations_score_zero_and_are_counted(rows, executor):
    good = _generation(rows[0])
    cut = good[: good.index("</tool_response>")]
    boxed = good[: good.index("<tool_response>")] + "\\boxed{no}"
    result = score_tool_generations([cut, boxed, "no"], ["no"] * 3, FMT, executor)
    assert (result["exec_acc"], result["pred_acc"], result["answer_acc"], result["num_malformed"]) == (0.0, 0.0, 0.0, 3)
    reasons = [s.malformed for s in result["per_sample"]]
    assert reasons[0].startswith("ResponseSpanError") and reasons[1].startswith("ToolCallParseError")


def test_a_generated_lean_call_on_a_python_row_is_the_wrong_tool(executor):
    """A model that answers a Python row with a Lean call scores 0 as
    ``wrong_tool``; it used to stop the training run (S3-TR)."""
    text = "<tool_call>\n<function=lean>\n<parameter=code>\ntheorem t : 1 = 1 := rfl\n</parameter>\n</function>\n</tool_call>\n<tool_response>\n\n</tool_response>"
    out = score_tool_generations([text], ["8"], FMT, executor)
    assert out["num_malformed"] == 1 and out["parse_fail"]["wrong_tool"] == 1
    assert out["exec_acc"] == 0.0 and out["pred_acc"] == 0.0


def test_counts_must_match(executor):
    with pytest.raises(ValueError, match="gold"):
        score_tool_generations(["a"], [], FMT, executor)
    with pytest.raises(ValueError, match="no generations"):
        score_tool_generations([], [], FMT, executor)
