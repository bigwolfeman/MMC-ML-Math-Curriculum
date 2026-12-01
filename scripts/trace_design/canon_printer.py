"""Re-export of `olympiad_data.tool_records.canon_printer` (STYLE.md §4.1).

The vendored CPython 3.11.14 printer has one source in `src/`; the emitter and
this linter print bodies with the same code (STYLE.md v2.2, S22).
`import canon_printer` returns that module object itself.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from olympiad_data.tool_records import canon_printer as _canon_printer  # noqa: E402

sys.modules[__name__] = _canon_printer
