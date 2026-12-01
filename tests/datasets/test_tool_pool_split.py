"""W-ADM in the pool reader: the held-out split by split key and the weight of a weight rule.

The Lean fixture pool (``fixtures/tool_pool_lean``, see ``test_tool_pool_lean``) is copied to a temp directory and
edited: rows get ``split_key``/``weight_spans`` as admission writes them.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from olympiad_data.datasets.tool_variants import ToolRecordPool, admitted_stage_split, is_heldout_row
from olympiad_data.tool_records import pool_rules as PR

from test_tool_pool_lean import POOL, think_tokenizer


def _copy(tmp_path: Path, edit) -> Path:
    dst = tmp_path / "pool"
    shutil.copytree(POOL, dst)
    for path in sorted((dst / "admitted").glob("*.jsonl")):
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        for r in rows:
            edit(r)
        path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    return dst


def _pool(path: Path, modulus=None) -> ToolRecordPool:
    tokenizer, formatter = think_tokenizer()
    return ToolRecordPool(path, tokenizer, eos_token_id=tokenizer.eos_token_id,
                          record_format=formatter.record_format, holdout_modulus=modulus)


def test_the_split_follows_the_split_key_not_the_seed(tmp_path):
    held_key, kept_key = "0" * 16, "0" * 15 + "1"  # a multiple of 2, and not

    def edit(r):
        r["split_key"] = held_key if r["stage"] == "25.6" else kept_key

    pool = _pool(_copy(tmp_path, edit), modulus=2)
    assert not pool.has_stage("25.6") and len(pool.heldout_rows("25.6")) == 6
    assert all(not pool.has_heldout(st) for st in ("14.3", "24.17", "25.19", "27.16"))
    assert {r.split_key for st in pool.stages() for r in pool.rows(st)} == {kept_key}
    train, heldout = admitted_stage_split(tmp_path / "pool", 2)
    assert train["25.6"] == [] and heldout["25.6"] == [1, 2, 3, 4, 5, 6] and heldout["14.3"] == []


def test_a_pool_without_split_keys_splits_by_the_bare_question():
    pool = _pool(POOL, modulus=3)
    stages = ("14.3", "24.17", "25.19", "25.6", "27.16")
    assert all(not PR.heldout_key(r.split_key, 3) for st in pool.stages() for r in pool.rows(st))
    assert all(PR.heldout_key(r.split_key, 3) for st in stages if pool.has_heldout(st) for r in pool.heldout_rows(st))
    rows = [json.loads(line) for p in sorted((POOL / "admitted").glob("*.jsonl"))
            for line in p.read_text(encoding="utf-8").splitlines()]
    assert all(PR.row_split_key(r) == PR.question_split_key(r["question"]) for r in rows)
    held = {r["question"] for r in rows if is_heldout_row(r, 3)}
    assert held and not held & {r["question"] for r in rows if not is_heldout_row(r, 3)}


def test_weight_spans_set_the_mask_and_answer_spans_stay_for_the_scorer(tmp_path):
    def edit(r):
        if r["stage"] == "25.6" and r["answer_spans"]:
            r["weight_spans"], r["weight_rule"] = r["answer_spans"][1:], PR.W_RESTATED

    path = _copy(tmp_path, edit)
    pool, base = _pool(path), _pool(POOL)
    tokenizer, _ = think_tokenizer()
    for new, old in zip(pool.rows("25.6"), base.rows("25.6"), strict=True):
        assert new.answer_spans == old.answer_spans and new.input_ids.tolist() == old.input_ids.tolist()
        if old.answer_spans:
            weighed = tokenizer.decode(new.input_ids[new.answer_mask].tolist()).strip()
            assert weighed == new.body[slice(*new.answer_spans[1])]  # the second hole only
            assert int(new.answer_mask.sum()) < int(old.answer_mask.sum())


@pytest.mark.parametrize("bad, match", [
    ({"weight_spans": [[0, 3]], "weight_rule": PR.W_RESTATED}, "not inside the answer spans"),
    ({"weight_spans": [], "weight_rule": "made_up"}, "unknown weight_rule"),
    ({"weight_spans": []}, "without the other"),
])
def test_a_weight_rule_can_only_remove_weight(tmp_path, bad, match):
    def edit(r):
        if r["stage"] == "25.6" and r["answer_spans"]:
            r.update(bad)

    with pytest.raises(ValueError, match=match):
        _pool(_copy(tmp_path, edit))
