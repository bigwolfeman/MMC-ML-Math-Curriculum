"""think_boxed answer weights through the sampler, the batcher mass and train_step.

The answer span of a think_boxed record is a per-token ``answer_mask`` built
from character offsets. These tests follow it from shard rows through
``CurriculumSampler`` batches, the token-budget loss mass, and
``TeacherForcingTrainer.train_step``, whose loss must equal a weighted CE
computed by hand with the mask shifted onto next-token targets.
"""
from __future__ import annotations

import functools
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

import pytest
import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "datasets"))
import _record_format_fixtures as rfx  # noqa: E402
import _tool_variant_fixtures as tvfx  # noqa: E402

from olympiad_data.core.record_format import RecordFormatConfig  # noqa: E402
from olympiad_data.core.types import ReasoningStep, SpunProblem  # noqa: E402
from olympiad_data.datasets.batching import collate_records  # noqa: E402
from olympiad_data.datasets.curriculum_sampler import CurriculumSampler  # noqa: E402
from olympiad_data.datasets.shard_manager import ShardManager  # noqa: E402
from olympiad_data.datasets.tool_variants import ToolRecordPool  # noqa: E402
from olympiad_data.training.answer_weighter import AnswerTokenWeighter  # noqa: E402
from olympiad_data.training.teacher_forcing import (  # noqa: E402
    TeacherForcingConfig,
    TeacherForcingTrainer,
    TrainingBatch,
    align_causal_answer_mask,
    align_causal_labels,
)

ANSWER_WEIGHT = 10.0


@functools.lru_cache(maxsize=None)
def _think():
    from olympiad_data.vocab import build_augmented_tokenizer

    return build_augmented_tokenizer(
        tokenizer_name=rfx.SMOLLM2, record_format=RecordFormatConfig(mode="think_boxed"), local_files_only=True
    )


def _dsl_record(question: str, steps, answer: str) -> dict:
    tokenizer, formatter = _think()
    spun = SpunProblem(question=question, steps=tuple(ReasoningStep(content=s) for s in steps),
                       answer=answer, original=rfx._problem(question, answer))
    tokens = ShardManager._tokenize(rfx.shard_self(tokenizer), formatter.format(spun))
    return {**tokens, "stage": "3.2", "problem_type": "dsl", "category": "current",
            "source_name": "olympiad", "source_role": "current", "channel": "dsl"}


_TMP_DIRS: list = []


@functools.lru_cache(maxsize=None)
def _python_pool_dir() -> Path:
    """The real fixture pool's Python rows: its 16.9 Lean rows were admitted
    before Spec 03 R-1 (no response, no answer spans) and raise in the record format."""
    tmp = tempfile.TemporaryDirectory(prefix="rfw-pool-")  # removed by its finalizer at exit
    _TMP_DIRS.append(tmp)
    return tvfx.write_pool(Path(tmp.name) / "pool", {"2.3": tvfx.real_rows("2.3")})


def _records():
    tokenizer, formatter = _think()
    pool = ToolRecordPool(_python_pool_dir(), tokenizer, eos_token_id=0, record_format=formatter.record_format)
    return [
        _dsl_record("Evaluate $\\frac{3}{4} + \\frac{1}{8}$.", ["$\\frac{6}{8} + \\frac{1}{8}$"], "\\frac{7}{8}"),
        pool.make_record(pool.rows("2.3")[0], stage="2.3", category="current"),
        _dsl_record("Calculate $47 + 38$?", ["$47 + 38$", "C:0110", "$= 85$"], "85"),
        pool.make_record(pool.rows("2.3")[1], stage="2.3", category="current"),
    ]


def _weighter():
    return AnswerTokenWeighter(_think()[0], answer_weight=ANSWER_WEIGHT, answer_span="offsets")


def _bare_trainer(weighter):
    trainer = object.__new__(TeacherForcingTrainer)
    trainer.config = SimpleNamespace(sharp_logits=False)
    trainer.token_weighter = weighter
    trainer._ce_chunk_elems = 0
    return trainer


def test_loss_mass_matches_the_trainer_normalizer_with_answer_masks():
    records = _records()
    batch = collate_records(records, pad_token_id=0, channel_aware=True, answer_spans=True)
    labels = align_causal_labels(batch["labels"])
    mask = align_causal_answer_mask(batch["answer_mask"])
    trainer = _bare_trainer(_weighter())
    logits = torch.randn(labels.shape[0], labels.shape[1], len(_think()[0]))
    _, stats = trainer._compute_weighted_nll_loss(
        logits, labels, input_ids=batch["input_ids"], tool_rows=batch["tool_rows"], answer_mask=mask
    )
    count = float((labels != -100).sum())
    mass = trainer.loss_mass_fn()
    total = sum(
        mass(r["labels"], tool=r["channel"] == "tool", answer_mask=r["answer_mask"]) for r in records
    )
    assert float(stats["weight_mean"]) * count == pytest.approx(total, rel=1e-6)
    # Spec 03 R-7: DSL answers and tool responses are both upweighted.
    for channel in ("dsl", "tool"):
        rows = [r for r in records if r["channel"] == channel]
        assert rows, channel
        assert sum(mass(r["labels"], tool=channel == "tool", answer_mask=r["answer_mask"]) for r in rows) > sum(
            float((r["labels"][1:] != -100).sum()) for r in rows
        )


def test_tool_response_weight_follows_answer_weight_unless_overridden():
    import torch
    labels = torch.tensor([[5, 6, 7, 8], [5, 6, 7, 8]])
    answer_mask = torch.tensor([[False, False, True, True], [False, True, True, False]])
    tool_rows = torch.tensor([True, False])
    w = AnswerTokenWeighter(_think()[0], answer_weight=7.0, answer_span="offsets")
    got = w.get_weights_for_batch(None, labels, tool_rows=tool_rows, answer_mask=answer_mask)
    assert got.tolist() == [[1.0, 1.0, 7.0, 7.0], [1.0, 7.0, 7.0, 1.0]]
    off = AnswerTokenWeighter(_think()[0], answer_weight=7.0, tool_answer_weight=1.0, answer_span="offsets")
    got = off.get_weights_for_batch(None, labels, tool_rows=tool_rows, answer_mask=answer_mask)
    assert got.tolist() == [[1.0, 1.0, 1.0, 1.0], [1.0, 7.0, 7.0, 1.0]]


def _tiny_blueberry(vocab):
    from models import ModelRegistry

    torch.manual_seed(0)
    return ModelRegistry.create("blueberry", device="cpu", d_model=32, n_heads=2, n_kv_heads=1,
                                n_layers=1, d_ff=64, vocab_size=vocab, max_seq_len=256, dropout=0.0)


def test_train_step_weights_the_shifted_answer_mask():
    records = _records()
    batch = collate_records(records, pad_token_id=0, channel_aware=True, answer_spans=True)
    vocab = len(_think()[0])
    model = _tiny_blueberry(vocab)
    trainer = TeacherForcingTrainer(
        TeacherForcingConfig(max_grad_norm=1e9, ce_chunk_elems=0), generator=model,
        gen_optimizer=torch.optim.SGD(model.parameters(), lr=0.0),
    )
    trainer.token_weighter = _weighter()
    with torch.no_grad():
        logits = model(input_ids=batch["input_ids"])["logits"].float()
    labels = align_causal_labels(batch["labels"])
    mask = align_causal_answer_mask(batch["answer_mask"])
    valid = labels != -100
    ce = F.cross_entropy(logits.reshape(-1, vocab), labels.reshape(-1), ignore_index=-100,
                         reduction="none").view_as(labels)
    row_weight = torch.full_like(labels[:, :1], ANSWER_WEIGHT, dtype=torch.float)  # Spec 03 R-7: tool rows too
    weights = torch.where(mask, row_weight, torch.ones_like(labels, dtype=torch.float)) * valid
    expected = float((weights * ce).sum() / weights.sum())
    metrics = trainer.train_step(TrainingBatch(
        batch["input_ids"], batch["labels"], tool_rows=batch["tool_rows"], answer_mask=batch["answer_mask"],
    ))
    assert float(metrics["loss_nll"]) == pytest.approx(expected, rel=1e-5)
    # The same batch with the mask NOT shifted weighs different tokens.
    unshifted = torch.where(batch["answer_mask"], row_weight, torch.ones_like(labels, dtype=torch.float)) * valid
    assert abs(float((unshifted * ce).sum() / unshifted.sum()) - expected) > 1e-4


class _SpanShardManager:
    """Shard stand-in whose formatter is think_boxed and whose rows carry answer_mask."""

    pad_token_id = 0

    def __init__(self):
        self.formatter = _think()[1]
        self.rows = [r for r in _records() if r["channel"] == "dsl"]

    def ensure_stages(self, stages, difficulty):
        return None

    def warmup(self, stages, difficulty, priority_stages=None):
        return None

    def get_batch(self, stage, count):
        rows = [self.rows[i % len(self.rows)] for i in range(count)]
        width = max(int(r["input_ids"].shape[0]) for r in rows) + 3
        out = {"input_ids": torch.zeros(count, width, dtype=torch.long),
               "attention_mask": torch.zeros(count, width, dtype=torch.long),
               "labels": torch.full((count, width), -100, dtype=torch.long),
               "answer_mask": torch.zeros(count, width, dtype=torch.bool),
               "problem_types": ["dsl"] * count}
        for i, r in enumerate(rows):
            n = int(r["input_ids"].shape[0])
            for key in ("input_ids", "attention_mask", "labels", "answer_mask"):
                out[key][i, :n] = r[key]
        return out

    def state_dict(self):
        return {}

    def load_state_dict(self, state, hot_stages=None):
        return {}

    def restore_live_state(self, state):
        return {}


def test_sampler_batches_carry_the_shard_answer_mask():
    shards = _SpanShardManager()
    sampler = CurriculumSampler(shards, current_stage="3.2", config=tvfx.default_sampler_config(), seed=3)
    batch = sampler.next_training_batch(6)
    assert batch.answer_mask is not None and batch.answer_mask.shape == batch.input_ids.shape
    for row in range(6):
        n = int(batch.attention_mask[row].sum())
        source = next(r for r in shards.rows if torch.equal(r["input_ids"], batch.input_ids[row, :n]))
        assert torch.equal(batch.answer_mask[row, :n], source["answer_mask"])
        assert not batch.answer_mask[row, n:].any()


def test_gen_em_path_reads_gold_and_generation_from_the_boxed_span():
    """compute_aime_accuracy_batch with a think_boxed batch: gold answers come
    from the last \\boxed{} of the decoded record, not from <|A|> tags."""
    from train_olympiad import compute_aime_accuracy_batch

    tokenizer, formatter = _think()
    records = [r for r in _records() if r["channel"] == "dsl"]
    batch = collate_records(records, pad_token_id=0)
    model = _tiny_blueberry(len(tokenizer))
    result = compute_aime_accuracy_batch(
        model,
        TrainingBatch(batch["input_ids"], batch["labels"], attention_mask=batch["attention_mask"]),
        tokenizer,
        max_gen_tokens=6,
        use_amp=False,
        force_per_sample=True,
        record_format=formatter.record_format,
    )
    assert result["gold_answers"] == ["\\frac{7}{8}", "85"]
    assert result["num_total"] == 2
    # An untrained model writes no closed \boxed{}: both count as missing, not as a tag parse.
    for text, extracted in zip(result["generated_texts_raw"], result["extracted_answers"]):
        assert extracted == formatter.record_format.extract_answer(text)


def test_shard_worker_rebuilds_the_think_format_and_matches_the_parent_shard():
    """The parallel warmup worker rebuilds tokenizer and formatter from the
    record_format config; its shard must equal the parent's, answer_mask too."""
    from olympiad_data.datasets import shard_manager as sm
    from olympiad_data.language import create_spinner

    tokenizer, formatter = _think()
    config = sm.ShardConfig(shard_size=24, require_certification=False, certification_manifest=False,
                            num_workers=1, generation_workers=1)
    parent = sm.ShardManager(tokenizer=tokenizer, word_spinner=create_spinner(seed=5), formatter=formatter,
                             config=config, seed=5)
    try:
        shard = parent._generate_shard("2.3", generation_epoch=0)
        sm._warmup_worker_init(rfx.SMOLLM2, "structured", 5, config, formatter.record_format.config)
        worker = sm._warmup_worker_generate(("2.3", sm.DEFAULT_GENERATION_DIFFICULTY, 0))
    finally:
        parent.shutdown()
        manager = sm._WARMUP_WK.pop("manager", None)
        if manager is not None:
            manager.shutdown()
    assert shard.answer_mask is not None and bool(shard.answer_mask.any(dim=1).all())
    for key in ("input_ids", "attention_mask", "labels", "answer_mask"):
        assert torch.equal(worker[key], getattr(shard, key)), key
    first = shard.labels[0][shard.labels[0] != -100]
    assert int(first[0]) == 49152 and int(shard.input_ids[0][shard.attention_mask[0].bool()][-1]) == 0


def test_hydra_tree_flattens_the_record_format_and_weight_keys():
    from hydra import compose, initialize_config_dir

    from olympiad_data.training.hydra_runtime import flatten_training_config, resolved_container

    root = Path(__file__).resolve().parents[2]

    def flat(overrides):
        with initialize_config_dir(version_base="1.3", config_dir=str(root / "configs")):
            config = compose(config_name="train/morph_seed_512_math_v2",
                             overrides=["runtime.output_dir=/tmp/olympiad-record-format-test", *overrides])
        return flatten_training_config(resolved_container(config))

    default = flat([])
    assert RecordFormatConfig.from_mapping(default["record_format"]) == RecordFormatConfig()
    assert (default["answer_weight"], default["tool_answer_weight"]) == (5.0, 5.0)
    on = flat(["data.record_format.mode=think_boxed", "data.record_format.tool_open='<tool>'",
               "data.record_format.tool_close='</tool>'", "trainer.answer_weight=12.0"])
    parsed = RecordFormatConfig.from_mapping(on["record_format"])
    assert parsed.enabled and parsed.tool_open == "<tool>" and parsed.answer_wrapper == "\\boxed{}"
    assert (on["answer_weight"], on["tool_answer_weight"]) == (12.0, 12.0)
    with pytest.raises(ValueError, match="record_format.mode"):
        flat(["data.record_format.mode=thinking"])
