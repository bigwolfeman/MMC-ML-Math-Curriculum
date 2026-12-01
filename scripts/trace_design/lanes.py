"""Re-export of `olympiad_data.tool_records.lane_spec` (STYLE.md §8.4).

The lane-block contract (template language, predicates, bind lines, the fill
that emits a record body) has one source, `src/olympiad_data/tool_records/
lane_spec.py`, which the record emitter and this linter both run (STYLE.md
v2.2, S22). `import lanes` returns that module object itself, so
`lanes is lane_spec` holds and the two can never drift.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from olympiad_data.tool_records import lane_spec as _lane_spec  # noqa: E402

sys.modules[__name__] = _lane_spec
