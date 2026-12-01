"""The bands 3-6 one-step response cap (STYLE §0 W2, maintainer 2026-10-06; W-CAP).

A tool record's weighted response must be learnable in one step, so no kept
draw of bands 3-6 may answer with a numeral (a maximal run of digits) of
more than 5 digits. The cap is a `degenerate:` line per lane block, read from
the question's numbers only (§6.4), and it is exact: it drops every draw
whose answer is over 5 digits and no draw whose answer is within them.

The DSL answer stands in for the response here: with its thousands
separators removed it has the same largest numeral as the program's stdout
on all 84,846 admitted rows of bands 3-6 (W-CAP BEFORE pool, 2026-10-06).
A cap predicate is a `degenerate:` line that compares with the literal
100000; no other predicate of bands 3-6 has that word.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from olympiad_data.tool_records import lane_spec as LS

ROOT = Path(__file__).resolve().parents[2]
FAM = ROOT / "docs/specs/02-track-b-curriculum-and-rl/traces"
SEEDS = range(1, 401)
CAP_WORD = re.compile(r"(?<![\d.])100000(?![\d.])")

# (stage, lanes of the block) of every capped block. 3.13 `fraction_multistep`
# is not here: its question has some hundred operator and parenthesis
# structures, so no question-only predicate states its value (W-CAP report).
CAPPED = {
    "3.11.2", "3.11.3", "3.11.4", "3.14",
    "4.6.3", "4.7.3", "4.8.2", "4.10.2",
    "5.1.4", "5.2.4", "5.6.2", "5.6.4", "5.9.1", "5.9.2",
    "6.1.4", "6.2.5", "6.9.1", "6.9.4", "6.10.3", "6.15.3", "6.15.4", "6.17.1", "6.17.2", "6.17.3",
    "6.19.2", "6.20.1", "6.22.3", "6.22.4",
}


def over_cap(answer: str) -> bool:
    plain = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", answer)
    return max((len(x) for x in re.findall(r"\d+", plain)), default=0) > 5


def python_blocks():
    for path in sorted(FAM.glob("band-0[3-6]*/*.md")):
        text = path.read_text()
        for m in re.finditer(r"^```lane\n(.*?)^```", text, re.S | re.M):
            line = text[: m.start()].count("\n") + 1
            block = LS.parse_lane(path, line, m.group(1))
            if block.get("tool") == "python":
                yield block


def capped_blocks():
    out = []
    for block in python_blocks():
        preds = block.list("degenerate")
        cap = [p for p in preds if CAP_WORD.search(p)]
        if cap:
            out.append((block, [LS.compile_predicate(p) for p in cap],
                        [LS.compile_predicate(p) for p in preds + block.list("exclude") if p not in cap]))
    return out


BLOCKS = capped_blocks()


def test_the_capped_stages_are_the_ruled_ones():
    """Deleting a cap line, or capping a new stage without updating W2, fails here."""
    assert {b.get("stage") for b, _, _ in BLOCKS} == CAPPED


def test_the_over_cap_answer_test_reads_numerals_not_digits():
    assert over_cap("2/123,101") and over_cap("(0, −1,000,000)") and over_cap("0.765625")
    assert not over_cap("(10, 99,999)") and not over_cap("3581.445") and not over_cap("x² − 99,856")


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.mark.parametrize("block", [b for b, _, _ in BLOCKS], ids=lambda b: f"{b.get('stage')}:{b.line}")
def test_the_cap_drops_exactly_the_over_cap_draws(block, drawer):
    """Seeds 1-400 of every lane of the block: a draw the other predicates keep
    is dropped by the cap if and only if its answer has a numeral over 5
    digits, and the cap fires on some draw (L66 asks the same)."""
    _, cap, other = next(x for x in BLOCKS if x[0] is block)
    lanes = set(block.lanes)
    fired = 0
    errors = []
    for seed in SEEDS:
        for d in drawer.draws_at(block.get("stage"), seed):
            if d.lane not in lanes or any(p(d.question) for p in other):
                continue
            dropped = any(p(d.question) for p in cap)
            fired += dropped
            if dropped != over_cap(d.answer):
                errors.append((d.lane, seed, "dropped" if dropped else "kept", d.question, d.answer))
    assert not errors, errors[:5]
    assert fired, "the cap fires on no draw of seeds 1-400"


def test_gcd_is_the_one_new_predicate_call():
    """W-CAP: `gcd` of whole numbers, so a predicate can size a reduced fraction."""
    reduced_big = LS.compile_predicate("max(n[0] * n[2], n[1] * n[3]) >= 100000 * gcd(n[0] * n[2], n[1] * n[3])")
    assert reduced_big("What is $558/706 * 379/233$?")  # 211482/164498 = 105741/82249: over
    assert reduced_big("Find $\\frac{781}{596} * \\frac{38}{367}$?")  # 29678/218732 = 14839/109366: over
    assert not reduced_big("Find $500/600 * 300/400$?")  # 150000/240000 = 5/8: within
    assert LS.compile_predicate("gcd(n[0], n[1]) == 6")("$12$ and $18$")
    with pytest.raises(LS.PredicateError):
        LS.compile_predicate("gcd(n[0], n[1]) == 1")("$1.5$ and $3$")
