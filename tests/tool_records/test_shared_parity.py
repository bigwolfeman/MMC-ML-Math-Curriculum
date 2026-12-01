"""The linter and the emitter run one copy of the shared contract code.

STYLE.md v2.2 (S22): `scripts/trace_design/lanes.py` and `canon_printer.py`
are re-exports of `olympiad_data.tool_records.lane_spec` and `canon_printer`,
and `lint_records.py` reads values with `olympiad_data.tool_records.comparator`.
v2.1 kept copies and compared their ASTs; a copy can drift between runs of
that test, an import cannot. These tests fail if any of the three becomes a
copy again.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/trace_design"))

import canon_printer as S_CP  # noqa: E402
import lanes as S_LN  # noqa: E402
import lint_records as lint  # noqa: E402

from olympiad_data.tool_records import canon_printer as P_CP  # noqa: E402
from olympiad_data.tool_records import comparator as P_C  # noqa: E402
from olympiad_data.tool_records import lane_spec as P_LN  # noqa: E402


def test_lanes_is_lane_spec():
    assert S_LN is P_LN


def test_canon_printer_is_the_src_printer():
    assert S_CP is P_CP
    assert lint.canonical_python is P_CP.canonical_python


def test_linter_reads_values_with_the_src_comparator():
    for name in ("read_guess", "read_stdout", "same", "seval", "to_render_minus", "ambiguous_hyphens", "lean_hole_value"):
        assert getattr(lint, name) is getattr(P_C, name), name


def test_linter_lanes_module_is_the_src_module():
    assert lint.LN is P_LN
