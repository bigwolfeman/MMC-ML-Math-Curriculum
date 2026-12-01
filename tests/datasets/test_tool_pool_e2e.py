"""End to end (Spec 03 gate S3-G6, task T-209): admission -> pool -> sampler -> batch.

A 2-stage Python slice is admitted with the real admission job, loaded as a
``ToolRecordPool`` in the SmolLM2 record format, and drawn through the real
training data path (a think_boxed ``ShardManager`` for the DSL rows and
``CurriculumSampler.next_training_batch``, the call the trainer makes). Every
tool row of every batch must carry an ``answer_mask`` whose tokens decode to
exactly the admitted row's ``response``, the stdout of its program.

``check_pool_through_sampler`` is also the check run on the full 2-stage
admission in ``ignored/spec03/2a_pool`` (seeds 1-400) for the T-209 evidence.
"""
from __future__ import annotations

import functools
import json
from pathlib import Path

import pytest
import torch

from olympiad_data.core.record_format import RecordFormatConfig
from olympiad_data.datasets.curriculum_sampler import CurriculumSampler, SamplerConfig
from olympiad_data.datasets.tool_variants import ToolRecordPool

SMOLLM2 = "HuggingFaceTB/SmolLM2-135M"
STAGES = ("6.12.2", "8.1")


@functools.lru_cache(maxsize=None)
def think_tokenizer():
    from olympiad_data.vocab import build_augmented_tokenizer

    return build_augmented_tokenizer(
        tokenizer_name=SMOLLM2, record_format=RecordFormatConfig(mode="think_boxed"), local_files_only=True
    )


def admit_slice(out: Path, seeds: str) -> Path:
    from olympiad_data.tool_records import admission as A

    rc = A.main(["admit", "--bands", "6-8", "--seeds", seeds, "--tools", "python",
                 "--stages", ",".join(STAGES), "--out", str(out)])
    assert rc == 0
    return out


def check_pool_through_sampler(pool_dir: Path, *, batches: int = 12, batch_size: int = 16, seed: int = 3) -> dict:
    """Draw ``batches`` training batches per stage with half the current slice
    from the pool; assert every tool row's answer tokens decode to its
    admitted response. Returns counts for the evidence line."""
    from olympiad_data.datasets import shard_manager as sm
    from olympiad_data.language import create_spinner

    tokenizer, formatter = think_tokenizer()
    pool = ToolRecordPool(pool_dir, tokenizer, eos_token_id=tokenizer.eos_token_id,
                          record_format=formatter.record_format)
    admitted = {}
    for path in sorted((Path(pool_dir) / "admitted").glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            admitted[(row["stage"], row["lane"], row["seed"])] = row
    by_ids = {}
    for stage in pool.stages():
        for row in pool.rows(stage):
            by_ids[tuple(row.input_ids.tolist())] = admitted[(row.stage, row.lane, row.seed)]
    config = sm.ShardConfig(shard_size=32, require_certification=False, certification_manifest=False,
                            num_workers=1, generation_workers=1)
    manager = sm.ShardManager(tokenizer=tokenizer, word_spinner=create_spinner(seed=seed), formatter=formatter,
                              config=config, seed=seed)
    counts = {"tool_rows": 0, "dsl_rows": 0, "distinct_tool_rows": set()}
    try:
        for stage in pool.stages():
            sampler = CurriculumSampler(
                manager, current_stage=stage, seed=seed,
                config=SamplerConfig(adaptive_weights=False, current_weight=1.0, review_weight=0.0,
                                     preview_weight=0.0, disable_preview=True,
                                     tool_variant_fraction=0.5, tool_pool=pool),
            )
            for _ in range(batches):
                batch = sampler.next_training_batch(batch_size)
                assert batch.answer_mask is not None and batch.tool_rows is not None
                for i in range(batch.input_ids.shape[0]):
                    n = int(batch.attention_mask[i].sum())
                    ids = batch.input_ids[i, :n].tolist()
                    mask = batch.answer_mask[i, :n]
                    if not bool(batch.tool_rows[i]):
                        counts["dsl_rows"] += 1
                        continue
                    row = by_ids[tuple(ids)]
                    inside = mask.nonzero().flatten().tolist()
                    assert inside == list(range(inside[0], inside[-1] + 1)), "answer tokens are not contiguous"
                    answer = tokenizer.decode([ids[j] for j in inside])
                    assert answer == row["response"], (row["stage"], row["seed"], answer, row["response"])
                    assert ids[-1] == tokenizer.eos_token_id
                    labels = batch.labels[i, :n]
                    assert (labels[: ids.index(49154)] == -100).all() and (labels[inside] != -100).all()
                    counts["tool_rows"] += 1
                    counts["distinct_tool_rows"].add(tuple(ids))
    finally:
        manager.shutdown()
    counts["distinct_tool_rows"] = len(counts["distinct_tool_rows"])
    counts["pool_rows"] = pool.total_rows
    return counts


@pytest.fixture(scope="module")
def pool_dir(tmp_path_factory) -> Path:
    return admit_slice(tmp_path_factory.mktemp("e2e") / "pool", "1-40")


def test_admitted_rows_render_and_mask_exactly_their_response(pool_dir):
    tokenizer, formatter = think_tokenizer()
    pool = ToolRecordPool(pool_dir, tokenizer, eos_token_id=tokenizer.eos_token_id,
                          record_format=formatter.record_format)
    assert pool.stages() == sorted(STAGES)
    for path in sorted((pool_dir / "admitted").glob("*.jsonl")):
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        for raw, row in zip(rows, pool.rows(path.stem)):
            text = tokenizer.decode(row.input_ids.tolist())
            assert text == formatter.record_format.render_tool(raw["question"], "python", raw["body"], raw["response"]).text
            answer = tokenizer.decode(row.input_ids[row.answer_mask].tolist())
            assert answer == raw["response"]
            assert "\\boxed" not in text


def test_every_tool_row_of_a_training_batch_masks_its_response(pool_dir):
    counts = check_pool_through_sampler(pool_dir)
    assert counts["tool_rows"] >= 100 and counts["dsl_rows"] >= 100
    assert counts["distinct_tool_rows"] >= 20
