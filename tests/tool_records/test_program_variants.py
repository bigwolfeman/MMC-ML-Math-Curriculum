"""Program variants (STYLE.md v2.4 §8.4.3, K1): a Python bind line may list
several program templates, `alt=1|2|3`, and the draw key picks one.

Contract under test:
* the pick is `int(sha256("stage|lane|seed").hexdigest(), 16) % k` over the
  listed alternatives, in listed order: a pure function of the draw key;
* the linter fills every variant on every admitted draw (L84) and runs every
  one (L85): a wrong variant fails even on draws where the key picks the other;
* a record equals the fill of some variant of its bind line (L83);
* a bind line with no variant list fills byte for byte as before;
* the L92 largest record counts the variant admission emits.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.pyexec import PyExecutor

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/trace_design"))

import lint_records as lint  # noqa: E402

VARIANT_LANE = """stage: 2.3
lane: multiplication_1_2_digit
tool: python
type: int
bind: alt=1|2
---
print(#q1 * #q2)
====
import math
print(math.prod([#q1, #q2]))"""

WRONG_VARIANT_LANE = VARIANT_LANE.replace("math.prod([#q1, #q2])", "math.prod([#q1, #q2]) + 1")

PLAIN_LANE = """stage: 2.3
lane: multiplication_1_2_digit
tool: python
type: int
---
print(#q1 * #q2)"""

Q = "Compute $12 \\times 7$."


def block(text: str):
    lane = LS.parse_lane(Path("test.md"), 1, text)
    assert not lane.errors, lane.errors
    return lane


def expected_index(stage: str, lane: str, seed: int, k: int) -> int:
    return int(hashlib.sha256(f"{stage}|{lane}|{seed}".encode()).hexdigest(), 16) % k


def test_bind_line_parses_a_variant_list():
    b = LS.parse_bind("#1=q1 alt=1|3|2")
    assert b.variants == (0, 2, 1) and b.alt == 0
    assert LS.parse_bind("alt=2").variants == (1,) and LS.parse_bind("alt=2").alts == ()
    for bad in ("alt=1|1", "alt=0|2", "alt=1|x", "alt=1|"):
        with pytest.raises(LS.TemplateError):
            LS.parse_bind(bad)


def test_fill_variants_fills_every_listed_alternative_in_order():
    fs = LS.fill_variants(block(VARIANT_LANE), Q, "84")
    assert [f.body for f in fs] == ["print(12 * 7)", "import math\nprint(math.prod([12, 7]))"]
    assert [(f.alt, f.variant) for f in fs] == [(0, 0), (1, 1)]


def test_the_draw_key_picks_the_variant_by_the_sha256_rule_and_nothing_else():
    lane = block(VARIANT_LANE)
    bodies = [f.body for f in LS.fill_variants(lane, Q, "84")]
    seen = set()
    for seed in list(range(1, 41)) + list(range(40, 0, -1)):  # any call order gives the same pick
        key = LS.DrawKey("2.3", "multiplication_1_2_digit", seed)
        want = bodies[expected_index("2.3", "multiplication_1_2_digit", seed, 2)]
        assert LS.fill_record_body(lane, Q, "84", key).body == want
        assert E.emit(lane, Q, "84", key).body == want
        seen.add(want)
    assert seen == set(bodies)  # 40 seeds reach both variants
    # the lane is part of the key: the same seed under another lane name can pick differently
    picks = {expected_index("2.3", name, 7, 2) for name in ("a", "b", "c", "d", "e", "f", "g", "h")}
    assert picks == {0, 1}


def test_a_variant_list_without_a_draw_key_is_a_fill_error():
    with pytest.raises(LS.FillError) as exc:
        LS.fill_record_body(block(VARIANT_LANE), Q, "84")
    assert exc.value.code == "no_draw_key"
    with pytest.raises(E.EmitError) as exc:
        E.emit(block(VARIANT_LANE), Q, "84")
    assert exc.value.code == "no_draw_key"


def test_a_lane_without_a_variant_list_ignores_the_key():
    lane = block(PLAIN_LANE)
    plain = LS.fill_record_body(lane, Q, "84")
    for seed in range(1, 9):
        f = LS.fill_record_body(lane, Q, "84", LS.DrawKey("2.3", "multiplication_1_2_digit", seed))
        assert f.body == plain.body == "print(12 * 7)" and f.variant == -1


def test_every_variant_runs_and_prints_the_answer():
    fs = LS.fill_variants(block(VARIANT_LANE), Q, "84")
    with PyExecutor(workers=1, timeout=10.0) as ex:
        outs = ex.run_many([f.body for f in fs])
    assert [(r.ok, r.out.strip()) for r in outs] == [(True, "84"), (True, "84")]


def _record(body: str, seed: int, lane) -> lint.Record:
    rec = lint.Record(Path("t.md"), 1, {"stage": "2.3", "lane": "multiplication_1_2_digit", "seed": str(seed),
                                        "source": "sampler", "tool": "python"}, "")
    rec.body, rec.guess, rec.qtext, rec.lane = body, "84", Q, lane
    return rec


def test_l83_accepts_a_record_equal_to_any_variant_and_fails_one_equal_to_none():
    lane = block(VARIANT_LANE)
    for body in ("print(12 * 7)", "import math\nprint(math.prod([12, 7]))"):
        for seed in (1, 2, 3, 4):
            rep = lint.Report()
            lint.lint_record_fill(_record(body, seed, lane), rep)
            assert not rep.items, rep.items
    rep = lint.Report()
    lint.lint_record_fill(_record("print(7 * 12)", 1, lane), rep)
    assert [r for _, r, _ in rep.items] == ["L83"] and "variants" in rep.items[0][2]


class _Rows:
    def __init__(self, rows):
        self.rows = rows

    def draws(self, st, n):
        return self.rows


ROWS = [{"lane": "multiplication_1_2_digit", "question": f"Compute ${a} \\times {b}$.", "answer": str(a * b), "seed": s,
         "template": "Compute $# \\times #$."} for s, (a, b) in enumerate([(12, 7), (3, 9), (41, 5), (8, 8), (13, 6), (2, 77)], 1)]


def _l84_l85(text: str) -> tuple:
    lane = block(text)
    rep, fills = lint.Report(), {}
    lint.lint_block_fills("2.3", lane, {"multiplication_1_2_digit"}, _Rows(ROWS), 6, rep, {}, fills, [])
    lint.fill_phase(fills, SimpleNamespace(no_lean=True, jobs=1, no_cache=True), rep)
    return rep, fills


def test_l84_fills_and_l85_runs_every_variant_on_every_draw():
    rep, fills = _l84_l85(VARIANT_LANE)
    assert not rep.items, rep.items
    assert len(fills["python"]) == 2 * len(ROWS)  # both variants of each of the 6 draws
    assert sorted({x[-1] for x in fills["python"]}) == [1, 2]


def test_a_wrong_variant_fails_l85_on_every_draw_even_where_the_key_picks_the_other():
    rep, _ = _l84_l85(WRONG_VARIANT_LANE)
    l85 = [m for _, r, m in rep.items if r == "L85"]
    assert len(l85) == 1 and "alt=2" in l85[0] and f"{len(ROWS)} filled draw program(s) fail" in l85[0], l85


def test_l84_names_a_variant_that_uses_a_dropped_api_name():
    rep, _ = _l84_l85(VARIANT_LANE.replace("math.prod([#q1, #q2])", "math.floor(math.sqrt(#q1 * #q2) ** 2)"))
    l84 = [m for _, r, m in rep.items if r == "L84"]
    assert l84 and "(alt=2)" in l84[0] and "L94" in l84[0], rep.items


def test_l92_largest_counts_the_variant_the_key_picks():
    rs = _Rows(ROWS)
    rs.count = lambda text: text.count("math.prod(")  # 0 for alt=1 records, 1 for alt=2 records
    rep, fills = lint.Report(), {}
    lint.lint_block_fills("2.3", block(VARIANT_LANE), {"multiplication_1_2_digit"}, rs, 6, rep, {}, fills, [])
    tokens, keys = next(iter(fills["largest"].values()))
    picked2 = [d["seed"] for d in ROWS if expected_index("2.3", d["lane"], d["seed"], 2) == 1]
    assert picked2, "the fixture seeds must reach variant 2"
    assert tokens == 1 and {s for s, _ in keys} == set(picked2)
