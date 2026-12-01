"""Stage outcome ledger: one JSON line per stage the trainer leaves.

``<checkpoint_dir>/stage_outcomes.jsonl`` records how each run-config stage
ended: ``graduated`` (its completion criterion was met) or ``not_graduated``
(its step cap ended it under ``CompletionCriteria.on_timeout="advance"``). A
not-graduated stage is also marked in its tracker state
(``CompletionTracker.not_graduated_reason``), which checkpoints carry.
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional

__all__ = ["OUTCOMES", "LEDGER_NAME", "read_stage_outcomes", "record_stage_outcome"]

OUTCOMES = ("graduated", "not_graduated")
LEDGER_NAME = "stage_outcomes.jsonl"


def _jsonable(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return repr(value)


def record_stage_outcome(
    checkpoint_dir: str | Path,
    *,
    stage: str,
    outcome: str,
    step: int,
    reason: str,
    metadata: Optional[Mapping[str, Any]] = None,
) -> Path:
    """Append one outcome line; returns the ledger path."""
    if outcome not in OUTCOMES:
        raise ValueError(f"outcome must be one of {OUTCOMES}, got {outcome!r}")
    path = Path(checkpoint_dir) / LEDGER_NAME
    path.parent.mkdir(parents=True, exist_ok=True)
    line = {
        "stage": str(stage),
        "outcome": outcome,
        "step": int(step),
        "reason": str(reason),
        "metadata": _jsonable(dict(metadata or {})),
        "time": time.time(),
    }
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(line, sort_keys=True) + "\n")
    return path


def read_stage_outcomes(checkpoint_dir: str | Path) -> List[Dict[str, Any]]:
    """Every outcome line of the ledger, in order (empty when there is none)."""
    path = Path(checkpoint_dir) / LEDGER_NAME
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
