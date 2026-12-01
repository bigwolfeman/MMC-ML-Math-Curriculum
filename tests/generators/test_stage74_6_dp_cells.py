"""74.6 (edit distance) and the 74.7 lcs lane render their DP tables per cell.

2026-09-02. Each row used to be a bare vector (``eval: D1=[1,0,1,2]``). Every
cell of that vector hid the whole recurrence step: pull the i-th character out
of a BPE token like ``cba``, pull the j-th out of ``cbb``, compare, branch, look
up three neighbours, take the min, add one -- inside a single output token. On
the live d512 run every failure on this stage landed on the first computed cell
with P('1')≈0.57 / P('0')≈0.43 whatever the strings were: the class prior for
that cell, not a computation. These tests pin the per-cell shape:

* the strings are spelled out one character per token before any cell;
* the trace SHAPE (row count, terms per row) is a function of |s| and |t|,
  which the question states;
* every term names the two characters it compares, taken from the right
  positions, and the verdict is true;
* a mismatch term shows the min (edit) / the max operands (lcs) the recurrence
  reads and the value it produces; a match term shows the diagonal copy;
* the last term of the last row is the answer, and an independent recursive
  edit distance / lcs agrees with it;
* the instance stays inside the cell cap that keeps the trace under 512
  tokens, and the trace body varies across seeds.
"""
from __future__ import annotations

import base64
import functools
import json
import random
import re

import olympiad_data.generators  # noqa: F401  registers every generator
import olympiad_data.generators.verified_goal_breadth_c2 as c2
from olympiad_data.generators.registry import GeneratorRegistry

_CHARS = re.compile(r"^eval: s=\[([a-z](?:,[a-z])*)\], t=\[([a-z](?:,[a-z])*)\]$")
_ROW = re.compile(r"^eval: D(\d+)=\[(\d+); (.*)\]$")
_ROW0 = re.compile(r"^eval: D0=\[(\d+(?:,\d+)*)\]$")
_EDIT_MATCH = re.compile(r"^([a-z])=([a-z])→(\d+)$")
_EDIT_MISS = re.compile(r"^([a-z])≠([a-z])→(\d+)\+1=(\d+)$")
_LCS_MATCH = re.compile(r"^([a-z])=([a-z])→(\d+)\+1=(\d+)$")
_LCS_MISS = re.compile(r"^([a-z])≠([a-z])→max\((\d+),(\d+)\)=(\d+)$")


def _gen(stage: str):
    return GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])


def _draws(stage: str, kind: str, seeds):
    for seed in seeds:
        problem = _gen(stage).generate(_rng=random.Random(seed))
        data = json.loads(base64.urlsafe_b64decode(problem.cert_payload[4:]))
        check = data["checks"][0]
        if check["op"] != "dp_table_2d" or check["kind"] != kind:
            continue
        yield problem, check, tuple(step.content for step in problem.steps)


def _edit_recursive(s: str, t: str) -> int:
    @functools.lru_cache(maxsize=None)
    def go(i: int, j: int) -> int:
        if i == 0 or j == 0:
            return i + j
        if s[i - 1] == t[j - 1]:
            return go(i - 1, j - 1)
        return 1 + min(go(i - 1, j - 1), go(i - 1, j), go(i, j - 1))

    return go(len(s), len(t))


def _lcs_recursive(s: str, t: str) -> int:
    @functools.lru_cache(maxsize=None)
    def go(i: int, j: int) -> int:
        if i == 0 or j == 0:
            return 0
        if s[i - 1] == t[j - 1]:
            return go(i - 1, j - 1) + 1
        return max(go(i - 1, j), go(i, j - 1))

    return go(len(s), len(t))


def _table_block(lines, s: str, t: str):
    """The chars line, row 0, and the |s| row lines, parsed; asserts the shape."""
    start = next(i for i, line in enumerate(lines) if line.startswith("rw: "))
    chars = _CHARS.fullmatch(lines[start + 1])
    assert chars, lines[start + 1]
    assert chars.group(1).split(",") == list(s) and chars.group(2).split(",") == list(t)
    row0 = _ROW0.fullmatch(lines[start + 2])
    assert row0, lines[start + 2]
    boundary = [int(v) for v in row0.group(1).split(",")]
    assert len(boundary) == len(t) + 1
    rows = []
    for i in range(1, len(s) + 1):
        row = _ROW.fullmatch(lines[start + 2 + i])
        assert row and int(row.group(1)) == i, lines[start + 2 + i]
        terms = row.group(3).split(", ")
        assert len(terms) == len(t), (s, t, terms)
        rows.append((int(row.group(2)), terms))
    assert lines[start + 3 + len(s)].startswith("check:"), "extra line after the table"
    return boundary, rows


def test_edit_rows_derive_every_cell_from_the_named_characters():
    seen = 0
    for problem, check, lines in _draws("74.6", "edit", range(300)):
        s, t = check["s"], check["t"]
        boundary, rows = _table_block(lines, s, t)
        assert boundary == list(range(len(t) + 1))
        dp = [boundary]
        for i, (left, terms) in enumerate(rows, start=1):
            assert left == i
            row = [left]
            for j, term in enumerate(terms, start=1):
                a, b = s[i - 1], t[j - 1]
                if a == b:
                    m = _EDIT_MATCH.fullmatch(term)
                    assert m and m.group(1) == a and m.group(2) == b, (s, t, term)
                    assert int(m.group(3)) == dp[i - 1][j - 1], term
                    row.append(int(m.group(3)))
                else:
                    m = _EDIT_MISS.fullmatch(term)
                    assert m and m.group(1) == a and m.group(2) == b, (s, t, term)
                    low = min(dp[i - 1][j - 1], dp[i - 1][j], row[j - 1])
                    assert int(m.group(3)) == low and int(m.group(4)) == low + 1, term
                    row.append(low + 1)
            dp.append(row)
        assert dp == check["table"]
        assert dp[-1][-1] == _edit_recursive(s, t)
        assert problem.answer == f"edit={dp[-1][-1]}"
        seen += 1
    assert seen == 300


def test_lcs_rows_derive_every_cell_from_the_named_characters():
    seen = 0
    for problem, check, lines in _draws("74.7", "lcs", range(1200)):
        s, t = check["s"], check["t"]
        boundary, rows = _table_block(lines, s, t)
        assert boundary == [0] * (len(t) + 1)
        dp = [boundary]
        for i, (left, terms) in enumerate(rows, start=1):
            assert left == 0
            row = [0]
            for j, term in enumerate(terms, start=1):
                a, b = s[i - 1], t[j - 1]
                if a == b:
                    m = _LCS_MATCH.fullmatch(term)
                    assert m and m.group(1) == a and m.group(2) == b, (s, t, term)
                    diag = dp[i - 1][j - 1]
                    assert int(m.group(3)) == diag and int(m.group(4)) == diag + 1, term
                    row.append(diag + 1)
                else:
                    m = _LCS_MISS.fullmatch(term)
                    assert m and m.group(1) == a and m.group(2) == b, (s, t, term)
                    up, left_v = dp[i - 1][j], row[j - 1]
                    assert (int(m.group(3)), int(m.group(4))) == (up, left_v), term
                    assert int(m.group(5)) == max(up, left_v), term
                    row.append(max(up, left_v))
            dp.append(row)
        assert dp == check["table"]
        assert dp[-1][-1] == _lcs_recursive(s, t)
        assert problem.answer == f"lcs={dp[-1][-1]}"
        seen += 1
    assert seen > 200, seen


def test_instances_stay_inside_the_cell_cap_that_fits_the_token_ceiling():
    """The per-cell rendering costs ~10-13 tokens a cell; the cap is the fit."""
    edit_shapes, lcs_shapes = set(), set()
    for _, check, _ in _draws("74.6", "edit", range(2000)):
        s, t = check["s"], check["t"]
        assert set(s + t) <= set(c2.EDIT_ALPHABET)
        assert all(c2.EDIT_WORD_LEN[0] <= len(w) <= c2.EDIT_WORD_LEN[1] for w in (s, t))
        assert len(s) * len(t) <= c2.EDIT_MAX_CELLS, (s, t)
        edit_shapes.add((len(s), len(t)))
    for _, check, _ in _draws("74.7", "lcs", range(2000)):
        s, t = check["s"], check["t"]
        assert set(s + t) <= set(c2.LCS_ALPHABET)
        assert all(c2.LCS_WORD_LEN[0] <= len(w) <= c2.LCS_WORD_LEN[1] for w in (s, t))
        assert len(s) * len(t) <= c2.LCS_MAX_CELLS, (s, t)
        lcs_shapes.add((len(s), len(t)))
    # The cap trims the corner of the length grid, not the grid: the largest
    # square and both tall/wide extremes must still be drawn.
    assert {(4, 4), (2, 5), (5, 2), (3, 5), (5, 3)} <= edit_shapes, sorted(edit_shapes)
    assert {(3, 4), (4, 3), (2, 5), (5, 2)} <= lcs_shapes, sorted(lcs_shapes)


def test_edit_answers_are_not_dominated_by_one_value():
    """Shrinking the instance to fit the ceiling must not collapse the answer."""
    counts: dict[str, int] = {}
    for problem, _, _ in _draws("74.6", "edit", range(1500)):
        counts[problem.answer] = counts.get(problem.answer, 0) + 1
    modal = max(counts.values()) / sum(counts.values())
    assert len(counts) >= 6 and modal < 0.40, counts


def test_trace_bodies_vary_across_seeds():
    bodies = {lines for _, _, lines in _draws("74.6", "edit", range(40))}
    assert len(bodies) >= 35
