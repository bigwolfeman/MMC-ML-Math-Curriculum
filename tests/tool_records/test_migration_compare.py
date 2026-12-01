"""scripts/trace_design/migration_compare.py: the Spec 03 §3.8 contract check."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "trace_design"))
import migration_compare as MC  # noqa: E402


def _row(stage, lane, seed, answer, response, body="print(1)", question="Find $x$."):
    return {"stage": stage, "lane": lane, "seed": seed, "tool": "python", "dsl_answer": answer,
            "guess": answer, "response": response, "body": body, "question": question}


def _pool(root: Path, rows: list, rejects: list = ()) -> Path:
    (root / "admitted").mkdir(parents=True)
    by_stage: dict = {}
    for r in rows:
        by_stage.setdefault(r["stage"], []).append(json.dumps(r))
    for stage, lines in by_stage.items():
        (root / "admitted" / f"{stage}.jsonl").write_text("\n".join(lines) + "\n")
    (root / "rejects.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rejects))
    return root


def test_a_clean_migration_passes_and_counts_question_changes(tmp_path):
    before = _pool(tmp_path / "b", [_row("6.2.1", "l", 1, "x", "x"), _row("6.2.1", "l", 2, "y", "y")])
    after = _pool(tmp_path / "a", [_row("6.2.1", "l", 1, "x", "x", question="Expand $x$."),
                                   _row("6.2.1", "l", 2, "y", "y")])
    b, _ = MC.load(before, None)
    a, rej = MC.load(after, None)
    res = MC.compare(b, a, rej)
    assert res["question"] == [("6.2.1", "l", 1, "python")]
    assert not (res["lost"] or res["lost_uncoded"] or res["answer"] or res["stdout"])
    assert MC.main([str(before), str(after)]) == 0


def test_lost_keys_answers_and_stdout_are_reported(tmp_path):
    before = _pool(tmp_path / "b", [_row("6.9.1", "l", s, str(s), str(s)) for s in (1, 2, 3, 4)])
    after = _pool(tmp_path / "a", [_row("6.9.1", "l", 3, "30", "3"), _row("6.9.1", "l", 4, "4", "4.0")],
                  rejects=[{"stage": "6.9.1", "lane": "l", "seed": 1, "tool": "python", "code": "no_emitter"}])
    b, _ = MC.load(before, None)
    a, rej = MC.load(after, None)
    res = MC.compare(b, a, rej)
    assert res["lost"] == [(("6.9.1", "l", 1, "python"), ("no_emitter", ""))]
    assert res["lost_uncoded"] == [(("6.9.1", "l", 2, "python"), None)]
    assert res["answer"] == [(("6.9.1", "l", 3, "python"), "3", "30")]
    assert res["stdout"] == [(("6.9.1", "l", 4, "python"), "4", "4.0")]
    assert MC.main([str(before), str(after)]) == 1


def test_stage_prefix_keeps_substages_only(tmp_path):
    before = _pool(tmp_path / "b", [_row("6.9", "l", 1, "1", "1"), _row("6.9.4", "l", 1, "1", "1"),
                                    _row("6.90", "l", 1, "1", "1")])
    rows, _ = MC.load(before, ["6.9"])
    assert sorted(k[0] for k in rows) == ["6.9", "6.9.4"]


def test_a_baseline_of_band_directories_loads(tmp_path):
    _pool(tmp_path / "base" / "band-2", [_row("2.1", "l", 1, "1", "1")])
    _pool(tmp_path / "base" / "band-3", [_row("3.1", "l", 1, "1", "1")])
    rows, _ = MC.load(tmp_path / "base", None)
    assert sorted(k[0] for k in rows) == ["2.1", "3.1"]
