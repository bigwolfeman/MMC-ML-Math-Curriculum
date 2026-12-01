"""Admission writes `response` into every Python row (Spec 03 §3.1, tasks T-201, T-205).

* On a real draw: the admitted row's `response` equals the stdout of its
  `body`, run again here under the sandbox, with the final newline removed.
* `judge_response` refuses a row whose `response` is not its body's stdout,
  a stdout without a final newline, a response with edge whitespace, and a
  response that cannot render in the tool-record shape. The pool never runs
  a program, so this is the only place the check can live.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import emit as E

LANE = "2.3/multiplication_1_2_digit"


@pytest.fixture(scope="module")
def admitted(tmp_path_factory) -> list:
    out = tmp_path_factory.mktemp("adm-response") / "pool"
    assert A.main(["admit", "--bands", "2-2", "--seeds", "1-12", "--lanes", LANE, "--out", str(out)]) == 0
    manifest = json.loads((out / "manifest.json").read_text())
    assert manifest["emitter_version"] == E.EMITTER_VERSION
    # no draw of this lane is refused for its response: every executed body printed an admissible one
    assert not [code for code in manifest["by_code"] if code.startswith("response_")], manifest["by_code"]
    return [json.loads(line) for line in (out / "admitted" / "2.3.jsonl").read_text().splitlines()]


def test_every_admitted_row_carries_its_bodys_stdout(admitted):
    from olympiad_data.tool_records.pyexec import PyExecutor

    assert len(admitted) >= 5
    with PyExecutor(1) as ex:
        runs = ex.run_many([row["body"] for row in admitted])
    for row, run in zip(admitted, runs):
        assert run.ok and run.out.endswith("\n")
        assert row["response"] == run.out[:-1]
        assert row["response"] and "\n" not in row["response"]
    # the response is the print, not the DSL answer: 18 * 82 prints 1476 where the guess is 1,476
    assert any(row["response"] != row["guess"] for row in admitted)


def test_emitter_version_names_the_response():
    assert E.EMITTER_VERSION.startswith("tool-records-emitter-6") and "response" in E.EMITTER_VERSION


def _row(response: str = "1,476") -> dict:
    return {"question": "Solve this in Python. Calculate $18 × 82$?", "tool": "python",
            "body": "print(18 * 82)", "response": response}


def test_judge_response_admits_the_stdout():
    assert A.judge_response(_row("1476"), {"out": "1476\n"}) == (None, "")


def test_a_response_that_is_not_the_stdout_is_refused():
    code, detail = A.judge_response(_row("1,476"), {"out": "1476\n"})
    assert code == "response_mismatch" and "'1476'" in detail
    code, _ = A.judge_response({k: v for k, v in _row().items() if k != "response"}, {"out": "1476\n"})
    assert code == "response_mismatch"


@pytest.mark.parametrize(
    "out, response, fragment",
    [
        ("1476", "1476", "newline"),
        (" 1476\n", " 1476", "whitespace"),
        ("1476 \n", "1476 ", "whitespace"),
        ("1476\n\n", "1476\n", "whitespace"),
        ("</tool_response>\n", "</tool_response>", "reserved"),
        ("<|endoftext|>\n", "<|endoftext|>", "reserved"),
    ],
)
def test_malformed_responses_are_refused(out, response, fragment):
    code, detail = A.judge_response(_row(response), {"out": out})
    assert code == "response_malformed" and fragment in detail
