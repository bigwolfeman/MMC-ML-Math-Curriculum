"""The hash-seed scan and the display-order reader (`scripts/trace_design/hash_scan.py`,
Spec 03 T-103; the reader is lint L98's display half).

Contract under test:
- the sandbox honours its hash seed: the N-1 body (35.1 `set_operations`,
  seed 166) prints the DESIGN-GUIDE text at seed 0 and another text at 1, and
  `scan` counts it as differing; a sorted body does not differ;
- `set_displays` judges order on real printed outputs: the N-1 `str` set
  and the N-3 `int` sets (8.5 seed 287, 16.10 seed 389) are unsorted; the
  16.8 tuple set is unsorted; a sorted list, a sorted `int` set and a
  `sympy.FiniteSet` (which prints in `default_sort_key` order, `{2, sqrt(2)}`)
  are sorted; the N-2 dict (35.11 seed 188) is unsorted on its keys, and
  dicts are skipped unless asked for;
- a display it cannot read is unreadable (never passed unjudged), and an
  element that is not plain arithmetic is refused before sympy reads it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/trace_design"))

import hash_scan as H  # noqa: E402

N1_BODY = "L = {'a', 'b', 'd', 'e'}\nR = {'c', 'd'}\nprint((L | R, L & R, L - R))"
N1_FIXED = "L = {'a', 'b', 'd', 'e'}\nR = {'c', 'd'}\nprint((sorted(L | R), sorted(L & R), sorted(L - R)))"


def orders(text, dicts=False):
    return [(d.kind, d.cls, d.ordered) for d in H.set_displays(text, dicts)]


def test_real_unsorted_displays():
    assert orders("({'d', 'c', 'a', 'e', 'b'}, {'d'}, {'e', 'a', 'b'})") == [
        ("set", "str", False), ("set", "str", True), ("set", "str", False)]
    assert orders("{0, 9, 3, 6}") == [("set", "int", False)]
    assert orders("{33, 3, 9, 15, 21, 27}") == [("set", "int", False)]
    assert orders("{(6, 12), (3, 24), (2, 36), (1, 72), (8, 9), (4, 18)}") == [("set", "tuple", False)]


def test_sorted_displays_pass():
    assert orders("{0, 3, 6, 9}") == [("set", "int", True)]
    assert orders("{-29/7, 103/7}") == [("set", "number", True)]
    assert orders("{2, sqrt(2)}") == [("set", "number", True)]  # sympy order, not numeric order
    assert orders("{-sqrt(2), sqrt(2)}") == [("set", "number", True)]
    assert orders("{(1, 72), (2, 36), (3, 24)}") == [("set", "tuple", True)]
    assert orders("(['a', 'b', 'c', 'd', 'e'], ['d'], ['a', 'b', 'e'])") == []  # lists carry their own order
    assert orders("{x, y}") == [("set", "symbolic", True)]
    assert orders("{y, x}") == [("set", "symbolic", False)]


def test_dict_keys_are_judged_only_when_asked():
    out = "({'d': 1, 'c': 1, 'a': 0}, 'false')"
    assert orders(out) == []
    assert orders(out, dicts=True) == [("dict", "str", False)]
    assert orders("({'a': 0, 'c': 1, 'd': 1}, 'false')", dicts=True) == [("dict", "str", True)]
    assert H.display_problems(out, dicts=True) and not H.display_problems(out)


def test_unreadable_displays_fail_closed():
    assert orders("{__import__('os').system('true')}") == [("set", "unreadable", None)]
    assert orders("{a.b, c}") == [("set", "unreadable", None)]
    assert orders("x ∈ {1, 2}") == [("set", "int", True)]  # a line that is not Python: each brace span alone
    assert orders("x ∈ {1, 2, }}{") == [("set", "int", True)]
    probs = H.display_problems("{{1}, {2}}")
    assert len(probs) == 1 and "cannot be judged" in probs[0]


@pytest.fixture(scope="module")
def scanned():
    rows = [("35.1", "set_operations", 166, N1_BODY), ("35.1", "set_operations", 1, N1_FIXED)]
    return H.scan(rows, (0, 1), workers=1)


def test_sandbox_hash_seed_changes_the_n1_print(scanned):
    runs = [H.run_bodies([N1_BODY], hs, 1)[N1_BODY].out for hs in (0, 1)]
    assert runs[0] == "({'d', 'c', 'a', 'e', 'b'}, {'d'}, {'e', 'a', 'b'})\n"  # DESIGN-GUIDE N-1, byte for byte
    assert runs[1] != runs[0]
    p = scanned[("35.1", "set_operations")]
    assert p["rows"] == 2 and p["differ"] == 1 and p["failed"] == 0
    assert p["unsorted"] == {"str": 2} and p["displays"] == 3


def test_main_exit_status(tmp_path):
    adm = tmp_path / "adm" / "admitted"
    adm.mkdir(parents=True)
    rows = [{"stage": "35.1", "lane": "set_operations", "seed": 1, "tool": "python", "body": N1_FIXED},
            {"stage": "35.1", "lane": "set_operations", "seed": 2, "tool": "lean", "body": "theorem t : True := trivial"}]
    (adm / "35.1.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    assert H.main([str(tmp_path / "adm"), "--workers", "1", "--out", str(tmp_path / "r.md")]) == 0
    assert "stdout differs between the hash seeds: **0**" in (tmp_path / "r.md").read_text()
    rows[0]["body"] = N1_BODY
    (adm / "35.1.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    assert H.main([str(tmp_path / "adm"), "--workers", "1"]) == 1


def test_an_admission_that_admitted_nothing_reads_as_zero_rows(tmp_path):
    """Baseline band 7 admits 0 rows: its manifest says so, and the scan reads no rows from it."""
    (tmp_path / "band-7" / "admitted").mkdir(parents=True)
    (tmp_path / "band-7" / "manifest.json").write_text(json.dumps({"draws": 0, "admitted": 0, "by_code": {}}))
    assert H.read_rows([tmp_path / "band-7"]) == []
    (tmp_path / "band-x" / "admitted").mkdir(parents=True)
    with pytest.raises(SystemExit):
        H.read_rows([tmp_path / "band-x"])
