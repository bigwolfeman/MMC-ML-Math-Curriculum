"""End to end on real draws: the admission pass over a few band 2-8 stages.

Guards the acceptance criteria of the Agent Note
`2026-09-26-tool-record-emitter-and-admission.md` (archived 2026-10-06):

* every sampler exemplar of the family files in the run is reproduced byte
  for byte (the emitter and the hand-checked records agree);
* every draw ends admitted or rejected with a code, and admitted Python
  bodies were run and matched the guess;
* two runs give identical bytes (determinism);
* a wrong `bind:` line is caught by execution (`answer_mismatch`), and a
  lane-block edit changes every row's `compiler_version`.

The lane blocks are the contract (STYLE v2.2: `bind:`, `type:`, `proof:`).
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import lane_spec as LS

STAGES = "2.3/multiplication_1_2_digit,3.3/fraction_diff_denom_add_sub,4.4.3/decimal_mul_dec_by_int_1dp,8.3/controlled_gap_gcd,8.3/target_gcd_check"
SEEDS = "1-60"


def admit(tmp: Path, name: str) -> Path:
    out = tmp / name
    rc = A.main(["admit", "--bands", "2-8", "--seeds", SEEDS, "--lanes", STAGES, "--out", str(out)])
    assert rc == 0
    return out


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("adm")
    return tmp, admit(tmp, "a")


def test_every_draw_has_an_outcome(run):
    _, out = run
    m = json.loads((out / "manifest.json").read_text())
    assert m["draws"] == sum(m["by_code"].values())
    assert m["admitted"] > 150
    assert "unbound_template" not in m["by_code"], "a draw no `bind:` line selects"


def test_exemplars_byte_identical(run):
    _, out = run
    rep = json.loads((out / "exemplars.json").read_text())
    assert rep["match"] >= 5
    assert rep["mismatch"] == [], rep["mismatch"][:2]


def test_admitted_rows_are_executed_and_well_formed(run):
    _, out = run
    rows = [json.loads(ln) for f in (out / "admitted").glob("*.jsonl") for ln in f.read_text().splitlines()]
    for r in rows:
        assert r["record"] == f"{r['question']}\n<|tool|>python\n{r['body']}\n<|/tool|>\n<|A|>{r['guess']}<|/A|><|endoftext|>"
        assert r["channel"] == "tool" and r["tokens"] > 0
        assert "-" not in r["guess"] or "->" in r["guess"]  # U+2212 minus in the guess (STYLE §3)


def test_deterministic(run):
    tmp, out = run
    out2 = admit(tmp, "b")
    for f in sorted((out / "admitted").glob("*.jsonl")):
        assert f.read_bytes() == (out2 / "admitted" / f.name).read_bytes()


def test_wrong_binding_is_caught_by_execution():
    """Swap the prime and the base of 16.2 `lte_minus_one` in its `bind:` lines
    (`multiplicity(#1, #2 ** #3 - 1)`): a question-grounded but wrong program,
    which only execution can catch. (8.3 `target_gcd_check`, the old subject,
    is an op lane since T-603; 16.2 stays raw, `why-raw:` subscript residue.)"""
    from olympiad_data.tool_records.pyexec import PyExecutor

    ctx = A.build_context((16, 16), {"python"}, 1.0)
    block = ctx.fam.lanes[("16.2", "lte_minus_one")]
    assert block.bind_lines, "16.2 lte_minus_one has no `bind:` line"
    wrong = []
    for bl in block.bind_lines:
        slots = dict(bl.slots)
        if "#1" in slots and "#2" in slots:
            slots["#1"], slots["#2"] = slots["#2"], slots["#1"]
        wrong.append(LS.BindLine(bl.text + " (swapped)", bl.predicate, slots, bl.alt, bl.surface, bl._run))
    block.bind_lines = wrong
    codes = []
    with PyExecutor(2) as ex:
        for seed in range(1, 61):
            d = ctx.drawer.draw("16.2", seed)
            o, _, em = A.emit_or_reject(ctx, d)
            if em is None or d.lane != "lte_minus_one":
                continue
            r = ex.run_many([em.body])[0]
            codes.append(A.judge_python({"rc": r.rc, "out": r.out, "err": r.err, "exc": r.exc}, d, em.typing)[0])
    assert codes and codes.count("answer_mismatch") > 0, codes


def test_lane_edit_changes_compiler_version():
    ctx = A.build_context((2, 2), {"python"}, 1.0)
    block = ctx.fam.lanes[("2.3", "multiplication_1_2_digit")]
    d = ctx.drawer.draw("2.3", 1)
    _, _, em = A.emit_or_reject(ctx, d)
    before = A.compiler_version(block, em)
    block.body = block.body + "\n"
    assert A.compiler_version(block, em) != before
