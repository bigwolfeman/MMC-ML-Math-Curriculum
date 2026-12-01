"""The Spec 03 §3.1 tool record shape (core/record_format.py, tasks T-202, T-203, T-206).

* ``RecordFormat.render_tool`` reproduces DESIGN-GUIDE P-1 and P-2 byte for
  byte from their pool rows, with the response computed the way admission
  computes it: the body run under the admission sandbox (pyexec).
* ``last_response_span`` is the one reader of a tool record's answer span.
* A Lean record (ruling R-1) renders the kernel's output as its response and
  carries its answer spans in the program; a Python record takes none.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from olympiad_data.core.record_format import (
    AnswerSpanError,
    RecordFormatConfig,
    ResponseSpanError,
    ToolCall,
    ToolCallParseError,
    last_response_span,
    response_of_stdout,
)

ROOT = Path(__file__).resolve().parents[2]
GUIDE = ROOT / "docs/specs/02-track-b-curriculum-and-rl/traces/DESIGN-GUIDE.md"
ROWS = Path(__file__).resolve().parent / "fixtures" / "design_guide_rows.jsonl"
EOS = "<|endoftext|>"
FMT = RecordFormatConfig(mode="think_boxed").bind(EOS)


def _guide_example(name: str) -> str:
    """The record bytes of DESIGN-GUIDE example ``name`` (``P-1``): the first
    fenced block under its heading, without the fence lines."""
    text = GUIDE.read_text(encoding="utf-8")
    match = re.search(rf"^### {re.escape(name)}\. .*?\n```\n(.*?)\n```\n", text, flags=re.S | re.M)
    assert match, f"{name} not found in {GUIDE}"
    return match.group(1)


def _rows() -> dict:
    """The admitted pool rows of P-1 (8.1 seed 173) and P-2 (6.12.2 seed 397),
    copied from the 2026-09-29 admission pools the guide quotes (no
    ``response`` field: those pools predate it)."""
    rows = [json.loads(line) for line in ROWS.read_text(encoding="utf-8").splitlines() if line.strip()]
    return {(r["stage"], r["seed"]): r for r in rows}


@pytest.fixture(scope="module")
def stdouts():
    from olympiad_data.tool_records.pyexec import PyExecutor

    rows = _rows()
    with PyExecutor(1) as ex:
        results = ex.run_many([r["body"] for r in rows.values()])
    for r in results:
        assert r.ok, r
    return {key: r.out for key, r in zip(rows, results)}


@pytest.mark.parametrize("name, key", [("P-1", ("8.1", 173)), ("P-2", ("6.12.2", 397))])
def test_render_reproduces_the_design_guide_byte_for_byte(name, key, stdouts):
    row = _rows()[key]
    response = response_of_stdout(stdouts[key])
    record = FMT.render_tool(row["question"], row["tool"], row["body"], response)
    assert record.text == _guide_example(name)
    assert record.answer == response
    assert record.text[record.label_start:].startswith("<tool_call>\n<function=python>\n")
    assert "\\boxed" not in record.text and "<think>" not in record.text


def test_the_response_is_the_print_not_the_dsl_answer(stdouts):
    row = _rows()[("6.12.2", 397)]
    assert row["guess"] == "7, 3"
    assert response_of_stdout(stdouts[("6.12.2", 397)]) == "{3, 7}"


def test_response_of_stdout_removes_exactly_one_final_newline():
    assert response_of_stdout("no\n") == "no"
    assert response_of_stdout("a\n\n") == "a\n"
    assert response_of_stdout("x") == "x"
    assert response_of_stdout("") == ""


# ---------------------------------------------------------------------------
# last_response_span
# ---------------------------------------------------------------------------


def test_span_covers_exactly_the_response_text():
    record = FMT.render_tool("Q?", "python", "print({3, 7})", "{3, 7}")
    span = last_response_span(record.text)
    assert span == record.answer_span
    assert record.text[span[0]:span[1]] == "{3, 7}"
    assert record.text[span[0] - 1] == "\n" and record.text[span[1]] == "\n"
    assert FMT.response_span(record.text) == span and FMT.extract_response(record.text) == "{3, 7}"


def test_multiline_and_empty_responses_read_back():
    for response in ("1\n2\n3", "", "[[1, 0], [0, 1]]"):
        record = FMT.render_tool("Q?", "python", "print(1)", response)
        assert record.answer == response
        assert FMT.extract_response(record.text) == response


def test_two_responses_use_the_last():
    text = "q\n<tool_response>\nfirst\n</tool_response>\nthen\n<tool_response>\nsecond\n</tool_response>"
    start, end = last_response_span(text)
    assert text[start:end] == "second"


def test_a_missing_close_tag_raises():
    with pytest.raises(ResponseSpanError, match="no '</tool_response>'"):
        last_response_span("q\n<tool_response>\n5\n")
    # the last opener counts: a closed first block does not rescue an unclosed second
    with pytest.raises(ResponseSpanError):
        last_response_span("<tool_response>\n1\n</tool_response>\n<tool_response>\n2")
    with pytest.raises(ResponseSpanError, match="newline"):
        last_response_span("<tool_response>5</tool_response>")


def test_no_response_is_none():
    assert last_response_span("q\n<tool_call>\n") is None
    assert FMT.extract_response("\\boxed{5}") is None


# ---------------------------------------------------------------------------
# Rendering rules
# ---------------------------------------------------------------------------


def test_lean_renders_its_response_and_answer_spans():
    body = "import Mathlib\ntheorem t : 2 + 2 = 4 := by\n  norm_num"
    at = body.index("4 :=")
    record = FMT.render_tool("What is 2 + 2?", "lean", body, "", answer_spans=[[at, at + 1]])
    assert record.text.endswith("</tool_call>\n<tool_response>\n\n</tool_response>" + EOS)
    assert record.answers == ("4",) and record.answer == "4"
    assert record.text[FMT.body_start("What is 2 + 2?", "lean"):].startswith(body)
    assert FMT.render_tool("What is 2 + 2?", "lean", body, "", answer_spans=[]).answer_spans == ()
    with pytest.raises(ValueError, match="needs its answer_spans"):
        FMT.render_tool("Q?", "lean", body, "")
    with pytest.raises(ValueError, match="takes no answer_spans"):
        FMT.render_tool("Q?", "python", "print(4)", "4", answer_spans=[])
    with pytest.raises(AnswerSpanError, match="whitespace"):
        FMT.render_tool("Q?", "lean", body, "", answer_spans=[[at - 1, at + 1]])
    with pytest.raises(ValueError, match="unknown tool"):
        FMT.render_tool("Q?", "bash", "echo 1", "1")


@pytest.mark.parametrize("where", ["question", "body", "response"])
@pytest.mark.parametrize(
    "reserved", ["</tool_response>", "<tool_response>", "</parameter>", "</function>", "<tool_call>", EOS]
)
def test_reserved_strings_are_refused(where, reserved):
    parts = {"question": "Q?", "body": "print(1)", "response": "1"}
    parts[where] = parts[where] + reserved
    with pytest.raises(ValueError, match="reserved"):
        FMT.render_tool(parts["question"], "python", parts["body"], parts["response"])


def test_strings_come_from_config():
    config = RecordFormatConfig(
        mode="think_boxed", tool_open="<tool>", tool_close="</tool>", function_open="<fn:{tool}>",
        function_close="</fn>", parameter_open="<arg:src>", parameter_close="</arg>",
        response_open="<out>", response_close="</out>",
    )
    fmt = config.bind("</s>")
    record = fmt.render_tool("Q?", "python", "print(1)", "1")
    assert record.text == "Q?\n<tool>\n<fn:python>\n<arg:src>\nprint(1)\n</arg>\n</fn>\n</tool>\n<out>\n1\n</out></s>"
    assert record.answer == "1"
    assert RecordFormatConfig.from_mapping(config.as_dict()) == config


@pytest.mark.parametrize(
    "block, message",
    [
        ({"function_open": "<function=python>"}, "slot"),
        ({"function_open": "<f={tool}{tool}>"}, "slot"),
        ({"response_open": "<tool response>"}, "whitespace"),
        ({"response_close": ""}, "non-empty"),
        ({"response_open": "</function>"}, "distinct"),
        ({"parameter_close": "</tool_call>"}, "distinct"),
    ],
)
def test_call_string_config_rejects_bad_values(block, message):
    with pytest.raises(ValueError, match=message):
        RecordFormatConfig(mode="think_boxed", **block)


def test_the_defaults_are_the_qwen3_coder_text():
    config = RecordFormatConfig()
    assert config.call_strings == (
        "<function={tool}>", "</function>", "<parameter=code>", "</parameter>", "<tool_response>", "</tool_response>",
    )
    # the call strings are text: the added tokens are still exactly the four
    assert config.special_tokens == ("<think>", "</think>", "<tool_call>", "</tool_call>")


# ---------------------------------------------------------------------------
# Parsing a record or a generation back
# ---------------------------------------------------------------------------


def test_parse_round_trips_a_rendered_record():
    body = "import sympy\nx = sympy.symbols('x')\nprint(sympy.Eq(abs(x - 5), 2).as_set())"
    record = FMT.render_tool("Q?", "python", body, "{3, 7}")
    assert FMT.parse_tool_record(record.text) == ToolCall("python", body, "{3, 7}")
    # a generation after the prompt (no question) parses the same
    assert FMT.parse_tool_record(record.text[record.label_start:]) == ToolCall("python", body, "{3, 7}")


@pytest.mark.parametrize(
    "text",
    [
        "Q?\n<tool_call>\nprint(1)\n</tool_call>\n<tool_response>\n1\n</tool_response>",
        "Q?\n<tool_call>\n<function=python>\nprint(1)\n</parameter>\n</function>\n</tool_call>\n<tool_response>\n1\n</tool_response>",
        "Q?\n<tool_call>\n<function=python>\n<parameter=code>\nprint(1)\n</function>\n</tool_call>\n<tool_response>\n1\n</tool_response>",
        "Q?\n<tool_call>\n<function=python>\n<parameter=code>\nprint(1)\n</parameter>\n</function>\n</tool_call>\n\\boxed{1}",
        "Q?\n<tool_call>\n<function=python>\n<parameter=code>\nprint(1)\n</parameter>\n</function>\n</tool_call>\nx\n<tool_response>\n1\n</tool_response>",
        "Q? no call",
    ],
)
def test_parse_refuses_a_malformed_record(text):
    with pytest.raises(ToolCallParseError):
        FMT.parse_tool_record(text)


def test_parse_of_an_unclosed_response_raises_the_span_error():
    with pytest.raises(ResponseSpanError):
        FMT.parse_tool_record(
            "Q?\n<tool_call>\n<function=python>\n<parameter=code>\nprint(1)\n</parameter>\n</function>\n"
            "</tool_call>\n<tool_response>\n1"
        )
