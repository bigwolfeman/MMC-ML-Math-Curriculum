"""Lane keys of Spec 03 (T-243, STYLE §8.5): `op:`, `declare:`, `why-raw:`.

An op line holds references and nested op calls only; a literal is refused
at parse (grounding by construction). Several `op:` lines are keyed on the
question by the bind-line predicate language, first match wins.
"""
from __future__ import annotations

import pytest

from olympiad_data.tool_records import lane_spec as LS


def lane(*lines: str, body: str = "") -> LS.Lane:
    return LS.parse_lane(None, 1, "\n".join(lines) + "\n---" + (f"\n{body}" if body else ""))


HEAD = ("stage: 6.2.1", "lane: foil_basic", "tool: python", "type: expr")


def test_an_op_line_parses_to_a_call_tree():
    ln = LS.parse_op_line("expand(m1)")
    assert ln.call == ("call", "expand", (("ref", "m1"),)) and ln.predicate is None
    nested = LS.parse_op_line("least_n(not_prime(poly(m1)), n2)")
    assert nested.call == ("call", "least_n", (("call", "not_prime", (("call", "poly", (("ref", "m1"),)),)), ("ref", "n2")))
    assert nested.refs() == ["m1", "n2"] and nested.op_names() == ["least_n", "not_prime", "poly"]


@pytest.mark.parametrize("text,why", [
    ("expand(3)", "literal 3 is refused"),
    ("expand('x')", "literal 'x' is refused"),
    ("expand(m1 + 1)", "neither a reference nor an op call"),
    ("expand(m0)", "is not a reference"),
    ("expand(x)", "is not a reference"),
    ("expand(q1)", "is not a reference"),
    ("expand(m1", "does not parse"),
    ("m1", "is not an op call"),
    ("sympy.expand(m1)", "is not an op name"),
    ("Expand(m1)", "is not an op name"),
    ("expand(e=m1)", "positional references only"),
    ("", "no op call"),
    ("len(q) > 3 => ", "no op call"),
    ("len(a) > 3 => expand(m1)", "predicate"),
])
def test_a_malformed_op_line_is_refused(text, why):
    with pytest.raises(LS.OpLineError, match=why):
        LS.parse_op_line(text)


def test_an_op_lane_block_parses():
    ln = lane(*HEAD, "op: search(r'\\^', q) => expand(m2)", "op: expand(m1)")
    assert ln.errors == [] and ln.is_op_lane
    assert [o.text for o in ln.op_lines] == ["search(r'\\^', q) => expand(m2)", "expand(m1)"]
    assert LS.select_op(ln, "Expand $(x + 1)^2$ and $x$").call[2] == (("ref", "m2"),)
    assert LS.select_op(ln, "Expand $(x + 1)(x + 2)$").call[2] == (("ref", "m1"),)


def test_select_op_returns_none_when_no_line_selects():
    ln = lane(*HEAD, "op: search('cube', q) => expand(m1)")
    assert LS.select_op(ln, "Expand $(x + 1)(x + 2)$") is None


def test_a_malformed_op_line_is_a_lane_error():
    ln = lane(*HEAD, "op: expand(7)")
    assert ln.op_errors and any("literal 7 is refused" in e for e in ln.errors)


@pytest.mark.parametrize("lines,body,why", [
    (("op: expand(m1)", "bind: #1=q1"), "", "no `bind:` line"),
    (("op: expand(m1)",), "import sympy\nprint(1)", "no program template"),
    (("op: expand(m1)", "why-raw: no op for this"), "", "this lane is an op lane"),
    (("op: expand(m1)", "op: search('x', q) => expand(m2)"), "", "it is the last"),
    (("op: expand(m1)", "op: expand(m2)"), "", "it is the last"),
])
def test_op_lane_form_rules(lines, body, why):
    ln = lane(*HEAD, *lines, body=body)
    assert any(why in e for e in ln.op_errors), ln.op_errors


def test_an_op_line_needs_a_python_or_lean_block():
    """A Lean block takes `op:` lines since T-403 (`ops.lean.LEAN_OPS`); a
    block of any other tool does not."""
    ln = lane("stage: 14.3", "lane: x", "tool: lean", "kind: value", "op: injective_collapse(m1)")
    assert ln.is_op_lane and ln.op_errors == []
    ln = lane("stage: 14.3", "lane: x", "tool: coq", "kind: value", "op: injective_collapse(m1)")
    assert any("Python programs" in e and "Lean statements" in e for e in ln.op_errors)


def test_declare_parses_to_transcriber_keywords():
    ln = lane(*HEAD, "declare: functions=f,g euler=no divisor_product=yes", "op: expand(m1)")
    assert ln.errors == []
    assert ln.declarations() == {"functions": frozenset({"f", "g"}), "euler": False, "divisor_product": True}
    assert LS.parse_declare("functions=all") == {"functions": "all"}
    assert LS.parse_declare("functions=none") == {"functions": frozenset()}


@pytest.mark.parametrize("text", ["functions=fg", "euler=maybe", "colour=red", "functions=f functions=g", "euler", "functions="])
def test_a_malformed_declare_line_is_refused(text):
    with pytest.raises(LS.OpLineError):
        LS.parse_declare(text)
    ln = lane(*HEAD, f"declare: {text}", "op: expand(m1)")
    assert ln.op_errors


def test_declare_belongs_to_an_op_lane():
    ln = lane(*HEAD, "declare: euler=no", body="import sympy\nx = sympy.symbols('x')\nprint(x)")
    assert any("`declare:` states transcriber readings" in e for e in ln.op_errors)


def test_why_raw_marks_a_raw_python_lane():
    ok = lane(*HEAD, "why-raw: no op for the hand closed form yet", body="print(1 + 2)")
    assert ok.errors == [] and not ok.is_op_lane and ok.get("why-raw") == "no op for the hand closed form yet"
    empty = lane(*HEAD, "why-raw: ", body="print(1 + 2)")
    assert any("it is empty" in e for e in empty.op_errors)


def test_a_template_lane_parses_as_before():
    """The v2.7 keys are untouched: a raw lane with bind lines has no op state."""
    ln = lane(*HEAD, "bind: #1=s1 #2=s2 @1=o1 @2=o2", body="import sympy\nx = sympy.symbols('x')\nprint(sympy.expand((x @1 #1) * (x @2 #2)))")
    assert ln.errors == [] and not ln.is_op_lane and ln.op_lines == [] and ln.declarations() == {}
    assert LS.select_bind(ln, "$(x + 1)(x + 2)$") is ln.bind_lines[0]


LEAN_HEAD = ("stage: 25.6", "lane: core", "tool: lean")


def test_why_raw_marks_a_raw_lean_lane():
    """A Lean template lane may state why it stays raw, now that Lean has op lanes (S3-LQ, T-606)."""
    ln = lane(*LEAN_HEAD, "why-raw: the verdict ops are not written yet", body="theorem t : 1 = 1 := by rfl")
    assert not ln.is_op_lane and not any("why-raw" in e for e in ln.op_errors)


def test_a_lean_op_lane_declares_its_verdict_labels():
    """A Lean op lane has no `verdict:` table: its label outcomes are the declared `type: <label> => label` lines."""
    ln = lane(*LEAN_HEAD, "type: compatible => label", "type: no_solution => label", "op: crt_merge(m1)")
    assert ln.is_op_lane and ln.label_outcomes() == {"compatible": "label", "no_solution": "label"}
