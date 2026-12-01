"""Spec 03 R-1 end to end for Lean rows: admitted row -> ToolRecordPool ->
CurriculumSampler batch, in the SmolLM2 record format.

The fixture pool (``fixtures/tool_pool_lean``) holds real rows of the LN-5
admission (bands 14 and 24-27, seeds 1-400, 2026-09-30): value records with an
empty and with a warning response, verdict, claim and no-span rows. For each
row the answer mask must be exactly the tokens that overlap the row's answer
spans in the rendered text, and an empty span list must weigh nothing. Since
S3-LQ (2026-10-01) a token that takes in a character outside a span is
weighed too (`token_answer_mask_spans`): the three 27.16 rows of seeds 11-13,
rule `straddle` and no spans before, are the S3-LQ admission's rows
(`ignored/spec03/s3-lq/after_lq/`), the span `¬ (` whose last token is ` ((`.
The batch must carry the pool row's mask unchanged, with every masked
position trained.
"""
from __future__ import annotations

import functools
import json
from pathlib import Path

import pytest

from olympiad_data.core.record_format import RecordFormatConfig
from olympiad_data.datasets.curriculum_sampler import CurriculumSampler, SamplerConfig
from olympiad_data.datasets.tool_variants import ToolRecordPool

POOL = Path(__file__).parent / "fixtures" / "tool_pool_lean"
SMOLLM2 = "HuggingFaceTB/SmolLM2-135M"


@functools.lru_cache(maxsize=None)
def think_tokenizer():
    from olympiad_data.vocab import build_augmented_tokenizer

    return build_augmented_tokenizer(
        tokenizer_name=SMOLLM2, record_format=RecordFormatConfig(mode="think_boxed"), local_files_only=True
    )


def _admitted() -> dict:
    rows = {}
    for path in sorted((POOL / "admitted").glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            rows[(row["stage"], row["lane"], row["seed"])] = row
    return rows


@pytest.fixture(scope="module")
def pool():
    tokenizer, formatter = think_tokenizer()
    return ToolRecordPool(POOL, tokenizer, eos_token_id=tokenizer.eos_token_id, record_format=formatter.record_format)


def test_the_fixture_holds_every_rule_and_both_kinds_of_response():
    rows = list(_admitted().values())
    assert all(r["tool"] == "lean" and isinstance(r["response"], str) for r in rows)
    assert {r["answer_rule"] for r in rows} >= {"value_hole", "verdict_diff", "claim_proof_hole", "claim_restated"}
    straddling = [r for r in rows if r["stage"] == "27.16" and r["seed"] in (11, 12, 13)]
    assert [(r["answer_rule"], [r["body"][a:b] for a, b in r["answer_spans"]]) for r in straddling] == [
        ("verdict_diff", ["¬ ("])] * 3
    assert any(r["response"] == "" for r in rows) and any("is not explicitly referenced" in r["response"] for r in rows)


def test_each_lean_row_masks_exactly_the_tokens_of_its_answer_spans(pool):
    tokenizer, formatter = think_tokenizer()
    admitted = _admitted()
    seen = 0
    for stage in pool.stages():
        for row in pool.rows(stage):
            raw = admitted[(row.stage, row.lane, row.seed)]
            record = formatter.record_format.render_tool(raw["question"], "lean", raw["body"], raw["response"],
                                                         answer_spans=raw["answer_spans"])
            assert tokenizer.decode(row.input_ids.tolist()) == record.text
            enc = tokenizer(record.text, add_special_tokens=True, return_offsets_mapping=True)
            assert enc["input_ids"] == row.input_ids.tolist()
            # the tokens that overlap a span, computed here from the offsets alone
            want = [any(e > s and s < b and e > a for a, b in record.answer_spans) for s, e in enc["offset_mapping"]]
            assert row.answer_mask.tolist() == want
            masked = tokenizer.decode(row.input_ids[row.answer_mask].tolist()).replace(" ", "")
            spans = [raw["body"][a:b] for a, b in raw["answer_spans"]]
            assert all(s.replace(" ", "") in masked for s in spans)  # a straddling token adds characters, never drops
            assert (not spans) == (not row.answer_mask.any())
            seen += 1
    assert seen == len(admitted)


def test_a_training_batch_carries_the_lean_rows_mask(pool):
    from olympiad_data.datasets import shard_manager as sm
    from olympiad_data.language import create_spinner

    tokenizer, formatter = think_tokenizer()
    by_ids = {tuple(r.input_ids.tolist()): r for st in pool.stages() for r in pool.rows(st)}
    config = sm.ShardConfig(shard_size=32, require_certification=False, certification_manifest=False,
                            num_workers=1, generation_workers=1)
    manager = sm.ShardManager(tokenizer=tokenizer, word_spinner=create_spinner(seed=3), formatter=formatter,
                              config=config, seed=3)
    tool_rows = 0
    try:
        for stage in pool.stages():
            sampler = CurriculumSampler(
                manager, current_stage=stage, seed=3,
                config=SamplerConfig(adaptive_weights=False, current_weight=1.0, review_weight=0.0,
                                     preview_weight=0.0, disable_preview=True,
                                     tool_variant_fraction=0.5, tool_pool=pool),
            )
            for _ in range(4):
                batch = sampler.next_training_batch(8)
                for i in range(batch.input_ids.shape[0]):
                    if not bool(batch.tool_rows[i]):
                        continue
                    n = int(batch.attention_mask[i].sum())
                    ids = tuple(batch.input_ids[i, :n].tolist())
                    row = by_ids[ids]
                    assert batch.answer_mask[i, :n].tolist() == row.answer_mask.tolist()
                    labels = batch.labels[i, :n]
                    assert (labels[batch.answer_mask[i, :n]] != -100).all()
                    tool_rows += 1
    finally:
        manager.shutdown()
    assert tool_rows >= 8
