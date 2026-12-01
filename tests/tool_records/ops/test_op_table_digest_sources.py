"""`ops.compile.op_table_digest` folds in the source of every module that writes
op-lane program text, so admission's `compiler_version` moves when the text
can move. The canonical printer (`canon_printer`) and the no-op fold
(`noop_steps`) were missing: the N-149 printer change moved 147 34.3 bodies and
left `compiler_version` unchanged on all 147 (W-NB, measured 2026-10-06)."""
from __future__ import annotations

import inspect

import pytest

from olympiad_data.tool_records.ops import compile as OC


@pytest.mark.parametrize("module", ["olympiad_data.tool_records.canon_printer", "olympiad_data.tool_records.noop_steps"])
def test_the_digest_moves_when_a_program_writing_module_changes(monkeypatch, module):
    OC.op_table_digest.cache_clear()
    before = OC.op_table_digest()
    real = inspect.getsource

    def edited(obj):
        src = real(obj)
        return src + "\n# edited\n" if getattr(obj, "__name__", "") == module else src

    monkeypatch.setattr(inspect, "getsource", edited)
    OC.op_table_digest.cache_clear()
    try:
        assert OC.op_table_digest() != before
    finally:
        monkeypatch.undo()
        OC.op_table_digest.cache_clear()
    assert OC.op_table_digest() == before
