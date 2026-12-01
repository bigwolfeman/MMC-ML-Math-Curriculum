"""Channel-aware answer weights (Spec 02 §7.2) and the trainer wiring.

(c) In one batch, with an explicit tool_answer_weight of 1.0 (the default is
    answer_weight since Spec 03 R-7; tests/training/test_record_format_weights.py
    covers it), a tool row's <|A|> content weighs exactly 1.0 while a DSL
    row's weighs answer_weight, and the DSL row's weights are bit-identical to
    the channel-free call. The batcher's per-record loss mass matches the
    trainer's normalizer for mixed batches. train_step reaches the weighter
    with the batch's tool_rows. An ID-based weighter refuses tool rows.
Also: the Hydra tree flattens the three tool keys, and the trainer's model
context lookup finds max_seq_len on both model families.
"""
from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "datasets"))
import _tool_variant_fixtures as fx  # noqa: E402

from olympiad_data.datasets.batching import collate_records  # noqa: E402
from olympiad_data.datasets.tool_variants import ToolRecordPool, ToolVariantConfig  # noqa: E402
from olympiad_data.training.answer_weighter import AnswerTokenWeighter  # noqa: E402
from olympiad_data.training.teacher_forcing import (  # noqa: E402
    TeacherForcingConfig,
    TeacherForcingTrainer,
    TrainingBatch,
    align_causal_labels,
)

ANSWER_WEIGHT = 15.0


def _pool():
    return ToolRecordPool(fx.REAL_POOL, fx.tool_tokenizer(), eos_token_id=0)


def _dsl_record(text_ids, answer_ids):
    """A DSL-shaped record over the real tokenizer ids: question masked,
    <|S|> ... <|A|> answer <|/A|> EOS supervised."""
    vocab = fx.tool_tokenizer().get_vocab()
    question = text_ids
    body = [vocab["<|S|>"], 33, 34, vocab["<|/S|>"], vocab["<|A|>"], *answer_ids,
            vocab["<|/A|>"], 0]
    ids = torch.tensor(question + body, dtype=torch.long)
    labels = ids.clone()
    labels[: len(question)] = -100
    return {"input_ids": ids, "attention_mask": torch.ones_like(ids), "labels": labels,
            "stage": "2.3", "problem_type": "dsl", "category": "current",
            "source_name": "olympiad", "source_role": "current", "channel": "dsl"}


def _mixed_batch():
    pool = _pool()
    rows = pool.rows("2.3")
    records = [
        _dsl_record([40, 41, 42, 43], [17, 18, 19]),
        pool.make_record(rows[0], stage="2.3", category="current"),
        _dsl_record([50, 51], [20]),
        pool.make_record(pool.rows("16.9")[1], stage="16.9", category="current"),
    ]
    batch = collate_records(records, pad_token_id=0, channel_aware=True)
    return records, batch


def _weighter():
    # The channel mechanism needs two different weights to be observable.
    return AnswerTokenWeighter(fx.tool_tokenizer(), answer_weight=ANSWER_WEIGHT, tool_answer_weight=1.0)


def test_tool_answer_tokens_weigh_one_and_dsl_answer_tokens_weigh_answer_weight():
    records, batch = _mixed_batch()
    assert batch["tool_rows"].tolist() == [False, True, False, True]
    weighter = _weighter()
    shifted = align_causal_labels(batch["labels"])
    weights = weighter.get_weights_for_batch(None, shifted, tool_rows=batch["tool_rows"])
    inside = weighter.answer_region(shifted)
    valid = shifted != -100
    for row, is_tool in enumerate(batch["tool_rows"].tolist()):
        answer = inside[row] & valid[row]
        assert int(answer.sum()) > 0, "each row must hold answer tokens"
        expected = 1.0 if is_tool else ANSWER_WEIGHT
        assert torch.all(weights[row][answer] == expected)
        assert torch.all(weights[row][valid[row] & ~answer] == 1.0)
        assert torch.all(weights[row][~valid[row]] == 0.0)
    # DSL rows: bit-identical to the channel-free path.
    plain = weighter.get_weights_for_batch(None, shifted)
    for row in (0, 2):
        assert torch.equal(weights[row], plain[row])
    # Stats still count tool answer tokens (they weigh 1.0, like the body).
    stats = weighter.get_answer_token_stats(shifted, weights=weights, tool_rows=batch["tool_rows"])
    assert stats["answer_tokens"] == int((inside & valid).sum())
    assert stats["sequences_with_answers"] == 4


def _bare_trainer(weighter):
    trainer = object.__new__(TeacherForcingTrainer)
    trainer.config = SimpleNamespace(sharp_logits=False)
    trainer.token_weighter = weighter
    trainer._ce_chunk_elems = 0
    return trainer


def test_loss_mass_matches_the_trainer_normalizer_for_mixed_channels():
    records, batch = _mixed_batch()
    trainer = _bare_trainer(_weighter())
    shifted = align_causal_labels(batch["labels"])
    vocab = len(fx.tool_tokenizer())
    logits = torch.randn(shifted.shape[0], shifted.shape[1], vocab)
    _, stats = trainer._compute_weighted_nll_loss(
        logits, shifted, input_ids=batch["input_ids"], tool_rows=batch["tool_rows"]
    )
    count = float((shifted != -100).sum())
    mass = trainer.loss_mass_fn()
    total = sum(mass(r["labels"], tool=r["channel"] == "tool") for r in records)
    assert float(stats["weight_mean"]) * count == pytest.approx(total, rel=1e-6)
    # Without the channel the DSL weight would land on the tool answers.
    wrong = sum(mass(r["labels"]) for r in records)
    assert wrong > total


class _IdWeighter:
    def __init__(self):
        self.weight_tensor = torch.ones(60000)

    def get_weights_for_ids(self, ids):
        return torch.ones_like(ids, dtype=torch.float)


def test_id_weighter_refuses_tool_rows():
    records, batch = _mixed_batch()
    trainer = _bare_trainer(_IdWeighter())
    shifted = align_causal_labels(batch["labels"])
    with pytest.raises(ValueError, match="AnswerTokenWeighter"):
        trainer._compute_weighted_nll_loss(torch.randn(*shifted.shape, 8), shifted,
                                           tool_rows=batch["tool_rows"])
    with pytest.raises(ValueError, match="AnswerTokenWeighter"):
        trainer.loss_mass_fn()(records[1]["labels"], tool=True)


def _tiny_blueberry(vocab):
    from models import ModelRegistry

    torch.manual_seed(0)
    return ModelRegistry.create("blueberry", device="cpu", d_model=32, n_heads=2, n_kv_heads=1,
                                n_layers=1, d_ff=64, vocab_size=vocab, max_seq_len=256, dropout=0.0)


def test_train_step_passes_the_batch_channels_to_the_weighter():
    """All-tool vs all-DSL on the same ids: the tool loss is the plain token
    mean (every weight 1.0), the DSL loss is not."""
    _, batch = _mixed_batch()
    vocab = len(fx.tool_tokenizer())
    losses = {}
    for name, tool_rows in (("dsl", None), ("tool", torch.ones(4, dtype=torch.bool))):
        model = _tiny_blueberry(vocab)
        trainer = TeacherForcingTrainer(
            TeacherForcingConfig(max_grad_norm=1e9, ce_chunk_elems=0), generator=model,
            gen_optimizer=torch.optim.SGD(model.parameters(), lr=0.0),
        )
        trainer.token_weighter = _weighter()
        metrics = trainer.train_step(TrainingBatch(batch["input_ids"], batch["labels"],
                                                   tool_rows=tool_rows))
        losses[name] = (float(metrics["loss_nll"]), float(metrics["weight/loss_unweighted"]))
    tool_loss, tool_unweighted = losses["tool"]
    dsl_loss, dsl_unweighted = losses["dsl"]
    assert tool_unweighted == pytest.approx(dsl_unweighted, rel=1e-6)
    assert tool_loss == pytest.approx(tool_unweighted, rel=1e-5)
    assert abs(dsl_loss - dsl_unweighted) > 1e-3


def test_hydra_tree_flattens_the_tool_keys():
    from hydra import compose, initialize_config_dir
    from olympiad_data.training.hydra_runtime import flatten_training_config, resolved_container

    root = Path(__file__).resolve().parents[2]

    def flat(overrides):
        with initialize_config_dir(version_base="1.3", config_dir=str(root / "configs")):
            config = compose(config_name="train/morph_seed_512_math_v2",
                             overrides=["runtime.output_dir=/tmp/olympiad-tool-test", *overrides])
        return flatten_training_config(resolved_container(config))

    default = flat([])
    assert (default["tool_variant_fraction"], default["tool_pool_dir"],
            default["tool_variant_missing_stage"]) == (0.0, None, "error")
    assert not ToolVariantConfig.from_flat_config(default).enabled
    on = flat(["curriculum.post_stage1.tool_variant_fraction=0.2",
               f"curriculum.post_stage1.tool_pool_dir={fx.REAL_POOL}"])
    config = ToolVariantConfig.from_flat_config(on)
    assert config.enabled and config.fraction == 0.2 and config.pool_dir == str(fx.REAL_POOL)
    no_pool = flat(["curriculum.post_stage1.tool_variant_fraction=0.2"])
    with pytest.raises(ValueError, match="needs tool_pool_dir"):
        ToolVariantConfig.from_flat_config(no_pool)


def test_model_context_limit_reads_both_model_families():
    from train_olympiad import _model_context_limit

    assert _model_context_limit(SimpleNamespace(seed_config=SimpleNamespace(max_seq_len=512))) == 512
    assert _model_context_limit(SimpleNamespace(config=SimpleNamespace(max_seq_len=2048))) == 2048
    assert _model_context_limit(_tiny_blueberry(64)) == 256
    with pytest.raises(ValueError, match="max_seq_len"):
        _model_context_limit(SimpleNamespace())
