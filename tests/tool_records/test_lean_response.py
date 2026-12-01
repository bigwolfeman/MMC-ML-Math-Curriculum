"""Spec 03 R-1: a Lean record's response is the kernel's output for its body
checked alone as `Main.lean` (lean_batch.lean_response), and admission
refuses a row whose response is not that output (admission.judge_lean_response).

The batch tests use Lean output in the shape the 3070 prints it (the warning
text is the real one, `ignored/spec03/s3-ln/verify_response.json`, where the
batch response equals the alone run on 23 of 23 bodies).
`test_alone_equals_batch_on_the_3070` runs the real kernel and needs
TOOLREC_LEAN=1.
"""
from __future__ import annotations

import os

import pytest

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import lean_batch as LB

BIJ = ("import Mathlib\n"
       "theorem t (f : ℕ → ℕ) (h1 : Set.BijOn f {0, 1, 2} {0, 1, 2}) (h2 : f 0 = 0) (h3 : f 1 = 1) (h4 : f 2 = 2) : "
       "{v ∈ ({0, 1, 2} : Set ℕ) | f v = 0} = {0} := by\n"
       "  ext n\n  constructor\n  · rintro ⟨rfl | rfl | rfl, h5⟩ <;> simp_all\n  · rintro rfl\n    simp_all")
GOOD = "import Mathlib\ntheorem t : 2 + 2 = 4 := by\n  norm_num"
UNUSED = ("Variable name `h1` is not explicitly referenced.\n\n"
          "The binding can be removed (if unused) or named `_` (if used implicitly).\n\n"
          "Note: This linter can be disabled with `set_option linter.unusedVariables false`")
ALONE = f"Main.lean:2:23: warning: {UNUSED}"
U = "theorem u (z : ℕ) (h9 : z = z) : True := by\n  trivial"


def _batch(items, messages):
    """Canned batch output: `(item, body line, col, head, text)` per message, at batch lines."""
    _, ranges = LB.build_file(items)
    out = [f"/tmp/olympiad-lean-check/adm-1.lean:{ranges[i][0] + line - 1}:{col}: {head}: {text}"
           for i, line, col, head, text in messages]
    out += [f"'R{i}.{n}' depends on axioms: [propext]" for i, it in enumerate(items) for n in it.names]
    return LB._verdicts(items, ranges, {"rc": 0, "out": "\n".join(out)})


def test_a_body_message_is_rebased_to_main_lean_and_extras_stay_out():
    items = [LB.Item(GOOD), LB.Item(BIJ, U, ("t", "u"))]
    u_line = len(BIJ.split("\n")) + 1  # `theorem u` follows the body inside the namespace
    v = _batch(items, [(1, 2, 23, "warning", UNUSED), (1, u_line, 12, "warning", UNUSED.replace("h1", "h9"))])
    assert [x.ok for x in v] == [True, True]
    assert LB.lean_response(v[0].messages) == ""
    assert LB.lean_response(v[1].messages) == ALONE  # u's own warning is not the record's output


def test_two_messages_and_an_error_keep_their_order_and_heads():
    items = [LB.Item(BIJ)]
    v = _batch(items, [(0, 2, 23, "warning", UNUSED), (0, 4, 2, "error", "unsolved goals\n⊢ False")])
    assert not v[0].ok
    assert LB.lean_response(v[0].messages) == f"{ALONE}\nMain.lean:4:2: error: unsolved goals\n⊢ False"


def _row(response):
    return {"question": "For the table f(0)=0, f(1)=1, f(2)=2, find the input mapped to 0.", "tool": "lean",
            "body": BIJ, "response": response, "answer_spans": [[BIJ.rindex("{0}") + 1, BIJ.rindex("{0}") + 2]]}


def test_admission_refuses_a_response_the_kernel_did_not_print():
    v = _batch([LB.Item(BIJ)], [(0, 2, 23, "warning", UNUSED)])[0]
    code, detail = A.judge_lean_response(_row(""), v)  # silence where the kernel printed a warning
    assert code == "response_mismatch" and "is not the kernel output" in detail
    clean = _batch([LB.Item(BIJ)], [])[0]
    assert A.judge_lean_response(_row(""), clean) == (None, "")
    assert A.judge_lean_response(_row(ALONE), clean)[0] == "response_mismatch"  # a warning it did not print


def test_admission_refuses_a_kernel_warning_as_the_response():
    """maintainer 2026-10-05: no record trains a kernel warning. A body the kernel
    accepts (the verdict is ok) but answers with a message, here the unused
    `h1` of 14.3 and of 9.7/9.13 before W-WARN, is refused even though the
    row's response is that message byte for byte."""
    v = _batch([LB.Item(BIJ)], [(0, 2, 23, "warning", UNUSED)])[0]
    assert v.ok and LB.lean_response(v.messages) == ALONE
    code, detail = A.judge_lean_response(_row(ALONE), v)
    assert code == "lean_response_not_empty" and "is not explicitly referenced" in detail
    info = _batch([LB.Item(GOOD)], [(0, 2, 0, "info", "Try this: norm_num")])[0]
    row = {**_row("Main.lean:2:0: info: Try this: norm_num"), "body": GOOD, "answer_spans": [[GOOD.index("4"), GOOD.index("4") + 1]]}
    assert A.judge_lean_response(row, info)[0] == "lean_response_not_empty"  # any message, not only a warning


def test_admission_refuses_spans_the_render_refuses():
    v = _batch([LB.Item(BIJ)], [])[0]
    row = _row("")
    row["answer_spans"] = [[5, 2]]
    assert A.judge_lean_response(row, v)[0] == "response_malformed"


@pytest.mark.skipif(os.environ.get("TOOLREC_LEAN") != "1", reason="needs the 3070 (set TOOLREC_LEAN=1)")
def test_alone_equals_batch_on_the_3070():
    items = [LB.Item(BIJ, U, ("t", "u")), LB.Item(GOOD)]
    batch = LB.run_batch(items)
    assert [x.ok for x in batch.verdicts] == [True, True]
    assert LB.lean_response(batch.verdicts[0].messages) == LB.check_alone(BIJ).response == ALONE
    assert LB.lean_response(batch.verdicts[1].messages) == LB.check_alone(GOOD).response == ""


def test_admission_counts_trained_tokens_and_keeps_spans_that_cut_a_token():
    """`theorem` is `the` `ore` `m` for SmolLM2: a span `eor` takes part of two
    tokens. Since S3-LQ the mask weighs every token a span touches
    (`token_answer_mask_spans`), so the row keeps its span and its rule; before,
    admission dropped the spans (rule `straddle`, weight 1)."""
    good, cut = _row(""), _row("")
    at = BIJ.index("eorem")
    cut["answer_spans"], cut["answer_rule"] = [[at, at + 3]], "value_hole"
    A.add_lean_answer([good, cut])
    assert good["answer_spans"] == _row("")["answer_spans"] and "answer_straddle" not in good
    assert good["trained_tokens"] > 50 and good["trained_over_512"] is False
    assert (cut["answer_spans"], cut["answer_rule"]) == ([[at, at + 3]], "value_hole") and "answer_straddle" not in cut
