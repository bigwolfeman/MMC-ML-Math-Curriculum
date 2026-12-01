"""Parse-failure codes of the tool scorer (Spec 02 §3.4 and §8.1
``tool/parse_fail/<code>``, read in the Spec 03 §3.1 record shape; Spec 03 T-212).

``score_tool_generations`` gives every generation it cannot score one code of
``tool_eval.PARSE_FAIL_CODES``: the first whose condition holds, in the order
the tuple lists them. The texts here are the gold generation of a real
DESIGN-GUIDE row (the ``tool_records`` fixture) with one thing broken.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from olympiad_data.core.record_format import RecordFormatConfig, response_of_stdout
from olympiad_data.training.tool_eval import PARSE_FAIL_CODES, ToolScore, score_tool_generations

ROWS = Path(__file__).resolve().parents[1] / "core" / "fixtures" / "design_guide_rows.jsonl"
FMT = RecordFormatConfig(mode="think_boxed").bind("<|endoftext|>")
EOS = "<|endoftext|>"


@pytest.fixture(scope="module")
def executor():
    from olympiad_data.tool_records.pyexec import PyExecutor

    with PyExecutor(1) as ex:
        yield ex


@pytest.fixture(scope="module")
def row(executor) -> dict:
    row = json.loads(ROWS.read_text(encoding="utf-8").splitlines()[1])
    (run,) = executor.run_many([row["body"]])
    assert run.ok
    row["response"] = response_of_stdout(run.out)
    assert row["response"] == "{3, 7}"
    return row


def _gold(row: dict) -> str:
    record = FMT.render_tool(row["question"], row["tool"], row["body"], row["response"])
    return record.text[record.label_start:]


def _cases(row: dict) -> dict:
    """code -> generations that must get it."""
    gold = _gold(row)
    line = FMT.function_line("python")
    before_response = gold[: gold.index("<tool_response>")]
    return {
        "channel_mismatch": [
            f"<think>\n{row['response']}\n</think>\n\\boxed{{{row['response']}}}{EOS}",
            f"{row['response']}{EOS}",
            "",
            # A response block without any call is still no tool call.
            f"<tool_response>\n{row['response']}\n</tool_response>{EOS}",
        ],
        "no_answer": [
            before_response + EOS,                                # EOS right after the call
            gold[: gold.index("</tool_response>")],               # response never closed (token cap)
            gold[: gold.index("</parameter>")],                   # cut inside the program
            before_response + "<tool_response>" + row["response"],  # opener without its newline
        ],
        "malformed_call": [
            gold.replace(line, line.replace("=", " "), 1),
            gold.replace("<parameter=code>\n", "", 1),
            gold.replace("</tool_call>\n<tool_response>", "</tool_call>\nnote\n<tool_response>", 1),
        ],
        "wrong_tool": [gold.replace(line, FMT.function_line("bash"), 1)],
        "special_in_body": [
            gold.replace(row["body"], row["body"] + "  # " + token, 1)
            for token in ("<think>", "</think>", "</parameter>", "<tool_response>")
        ],
    }


def test_every_code_is_assigned_to_its_condition(row, executor):
    cases = _cases(row)
    assert set(cases) == set(PARSE_FAIL_CODES)
    texts = [text for code in PARSE_FAIL_CODES for text in cases[code]]
    want = [code for code in PARSE_FAIL_CODES for _ in cases[code]]
    result = score_tool_generations(texts, [row["response"]] * len(texts), FMT, executor)
    got = [s.parse_fail for s in result["per_sample"]]
    assert got == want, [(w, g, t[:80]) for w, g, t in zip(want, got, texts) if w != g]
    assert all(s.malformed and s.exec == s.pred == s.answer == 0.0 for s in result["per_sample"])
    assert result["parse_fail"] == {code: len(cases[code]) for code in PARSE_FAIL_CODES}
    assert sum(result["parse_fail"].values()) == result["num_malformed"] == len(texts)


def test_a_scored_generation_has_no_code(row, executor):
    gold = _gold(row)
    result = score_tool_generations([gold, gold.replace("print(", "print(1 + ", 1)], [row["response"]] * 2,
                                    FMT, executor)
    assert [s.parse_fail for s in result["per_sample"]] == [None, None]
    assert result["parse_fail"] == {code: 0 for code in PARSE_FAIL_CODES}
    assert result["per_sample"][0].exec == 1.0


def test_a_think_preamble_before_a_whole_call_is_scored_not_counted(row, executor):
    # parse_tool_record reads the LAST call; text before it is not a parse failure.
    text = f"<think>\nset ops\n</think>\n{_gold(row)}"
    (score,) = score_tool_generations([text], [row["response"]], FMT, executor)["per_sample"]
    assert score.parse_fail is None and score.exec == 1.0


def test_a_generated_lean_call_on_a_python_row_is_wrong_tool(row, executor):
    text = _gold(row).replace(FMT.function_line("python"), FMT.function_line("lean"), 1)
    (score,) = score_tool_generations([text], [row["response"]], FMT, executor)["per_sample"]
    assert score.parse_fail == "wrong_tool" and score.exec == 0.0


def test_a_score_carries_a_code_exactly_when_it_is_malformed():
    base = dict(exec=0.0, pred=0.0, answer=0.0, predicted=None, stdout=None)
    ToolScore(**base, malformed=None, parse_fail=None)
    ToolScore(**base, malformed="why", parse_fail="no_answer")
    with pytest.raises(ValueError, match="set together"):
        ToolScore(**base, malformed="why", parse_fail=None)
    with pytest.raises(ValueError, match="set together"):
        ToolScore(**base, malformed=None, parse_fail="no_answer")
    with pytest.raises(ValueError, match="not one of"):
        ToolScore(**base, malformed="why", parse_fail="broken")
