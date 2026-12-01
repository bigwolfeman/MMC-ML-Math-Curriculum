"""Loss-side contract of token-budget batching, on CPU.

1. ``TeacherForcingTrainer.loss_mass_fn`` summed over a batch's records equals
   the normalizer the trainer divides by, for every weighting mode.
2. ``TrainingBatch.loss_scale`` scales the gradient exactly and leaves the
   logged loss unscaled.
3. Record isolation: a record's logits and its share of the weighted loss do
   not depend on which records share its batch or on extra right padding (the
   token-budget batcher changes both). Checked on a tiny blueberry model.
"""
from __future__ import annotations

import copy
from types import SimpleNamespace

import pytest
import torch

from olympiad_data.training.answer_weighter import AnswerTokenWeighter
from olympiad_data.training.teacher_forcing import (
    TeacherForcingConfig,
    TeacherForcingTrainer,
    TrainingBatch,
    align_causal_labels,
)

VOCAB = 1024
A_START, A_END = 1000, 1001


class _Tokenizer:
    def get_vocab(self):
        return {"<|A|>": A_START, "<|/A|>": A_END}


class _IdWeighter:
    """Stand-in for TokenWeighter: a per-id weight table."""

    def __init__(self):
        g = torch.Generator().manual_seed(5)
        self.weight_tensor = torch.rand(VOCAB, generator=g) + 0.25
        self.vocab_size = VOCAB

    def get_weights_for_ids(self, token_ids):
        safe = token_ids.clamp(0, VOCAB - 1)
        w = self.weight_tensor.to(token_ids.device)[safe]
        return w.masked_fill((token_ids < 0) | (token_ids >= VOCAB), 0.0)


def _records(seed: int, count: int):
    g = torch.Generator().manual_seed(seed)
    out = []
    for _ in range(count):
        n = int(torch.randint(8, 40, (1,), generator=g))
        ids = torch.randint(1, 900, (n,), generator=g)
        a = int(torch.randint(3, n - 3, (1,), generator=g))
        ids[a] = A_START
        ids[a + 2] = A_END
        labels = ids.clone()
        labels[: a // 2] = -100
        out.append((ids, labels))
    return out


def _pad(records, width=None):
    width = width or max(ids.shape[0] for ids, _ in records)
    ids = torch.zeros(len(records), width, dtype=torch.long)
    labels = torch.full_like(ids, -100)
    for row, (i, l) in enumerate(records):
        ids[row, : i.shape[0]] = i
        labels[row, : l.shape[0]] = l
    return ids, labels


def _bare_trainer(weighter):
    trainer = object.__new__(TeacherForcingTrainer)
    trainer.config = SimpleNamespace(sharp_logits=False)
    trainer.token_weighter = weighter
    trainer._ce_chunk_elems = 0
    return trainer


@pytest.mark.parametrize("mode", ["none", "answer", "ids"])
def test_loss_mass_sums_to_the_trainer_normalizer(mode):
    weighter = {"none": None, "answer": AnswerTokenWeighter(_Tokenizer(), answer_weight=10.0),
                "ids": _IdWeighter()}[mode]
    trainer = _bare_trainer(weighter)
    records = _records(1, 9)
    ids, labels = _pad(records, width=48)
    shifted = align_causal_labels(labels)
    if weighter is None:
        normalizer = float((shifted != -100).sum())
    elif mode == "answer":
        normalizer = float(weighter.get_weights_for_batch(ids, shifted).sum())
    else:
        normalizer = float((weighter.get_weights_for_ids(shifted) * (shifted != -100)).sum())
    mass = trainer.loss_mass_fn()
    assert sum(mass(l) for _, l in records) == pytest.approx(normalizer, rel=1e-6)
    # And the trainer's own loss uses that normalizer: weight_mean * count.
    if weighter is not None:
        logits = torch.randn(ids.shape[0], ids.shape[1], VOCAB)
        _, stats = trainer._compute_weighted_nll_loss(logits, shifted, input_ids=ids)
        count = float((shifted != -100).sum())
        assert float(stats["weight_mean"]) * count == pytest.approx(normalizer, rel=1e-5)


def _tiny_blueberry():
    from models import ModelRegistry

    torch.manual_seed(0)
    return ModelRegistry.create("blueberry", device="cpu", d_model=64, n_heads=2, n_kv_heads=1,
                                n_layers=2, d_ff=128, vocab_size=VOCAB, max_seq_len=128, dropout=0.0)


def _trainer_with_model(model):
    opt = torch.optim.SGD(model.parameters(), lr=0.0)
    trainer = TeacherForcingTrainer(TeacherForcingConfig(max_grad_norm=1e9, ce_chunk_elems=0),
                                    generator=model, gen_optimizer=opt)
    trainer.token_weighter = AnswerTokenWeighter(_Tokenizer(), answer_weight=10.0)
    return trainer


def _grads(model):
    return [p.grad.detach().clone() for p in model.parameters() if p.grad is not None]


def test_loss_scale_scales_gradients_and_not_the_logged_loss():
    base = _tiny_blueberry()
    ids, labels = _pad(_records(2, 6))
    results = []
    for scale in (None, 2.5):
        model = copy.deepcopy(base)
        trainer = _trainer_with_model(model)
        metrics = trainer.train_step(TrainingBatch(ids, labels, loss_scale=scale), accumulate_only=True)
        results.append((float(metrics["loss_nll"]), _grads(model), metrics))
    (loss_a, grads_a, _), (loss_b, grads_b, metrics_b) = results
    assert loss_a == loss_b
    assert metrics_b["loss_scale"] == 2.5
    assert len(grads_a) == len(grads_b) > 0
    for ga, gb in zip(grads_a, grads_b):
        torch.testing.assert_close(gb, 2.5 * ga, rtol=1e-5, atol=1e-7)


def test_record_logits_and_loss_terms_ignore_batch_mates_and_padding():
    model = _tiny_blueberry().eval()
    records = _records(3, 7)
    weighter = AnswerTokenWeighter(_Tokenizer(), answer_weight=10.0)
    target = records[0]
    alone_ids, alone_labels = _pad([target])
    mixed_ids, mixed_labels = _pad(records[::-1], width=96)  # target is the last row
    with torch.no_grad():
        alone = model(input_ids=alone_ids)["logits"][0]
        mixed = model(input_ids=mixed_ids)["logits"][-1]
    n = target[0].shape[0]
    torch.testing.assert_close(mixed[:n], alone[:n], rtol=1e-5, atol=1e-5)

    def weighted_terms(logits, labels):
        shifted = align_causal_labels(labels.reshape(1, -1))[0]
        w = weighter.get_weights_for_batch(None, shifted.reshape(1, -1))[0]
        ce = torch.nn.functional.cross_entropy(logits, shifted.clamp_min(0), reduction="none")
        return (w * ce)[: n], w[: n]

    terms_a, w_a = weighted_terms(alone[: alone_labels.shape[1]], alone_labels[0])
    terms_b, w_b = weighted_terms(mixed, mixed_labels[-1])
    torch.testing.assert_close(w_b, w_a)
    torch.testing.assert_close(terms_b, terms_a, rtol=1e-5, atol=1e-5)
    # Pad columns carry no weight, so extra padding adds nothing to the sum.
    shifted_all = align_causal_labels(mixed_labels)
    pad_cols = mixed_ids == 0
    assert torch.all(weighter.get_weights_for_batch(None, shifted_all)[pad_cols] == 0)
