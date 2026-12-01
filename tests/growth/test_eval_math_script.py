"""Unit tests for the math-eval core (src/growth/math_eval.py).

Covers answer-region span extraction from input_ids and the teacher-forced
metric computation on a synthetic mini-batch — no full model required.
"""
import sys
from pathlib import Path

import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from growth.math_eval import (  # noqa: E402
    answer_region_span,
    merge_tf_metrics,
    prompt_boundary,
    score_gen_em,
    teacher_forced_metrics,
)

A_OPEN, A_CLOSE = 7, 8


# ----------------------------------------------------------------------------
# span extraction
# ----------------------------------------------------------------------------
def test_answer_span_basic():
    # <|A|> at idx2, <|/A|> at idx5 -> content tokens at [3,5)
    ids = [1, 2, A_OPEN, 3, 4, A_CLOSE, 0]
    assert answer_region_span(ids, A_OPEN, A_CLOSE) == (3, 5)


def test_answer_span_tensor_input():
    ids = torch.tensor([1, 2, A_OPEN, 3, 4, A_CLOSE, 0])
    assert answer_region_span(ids, A_OPEN, A_CLOSE) == (3, 5)


def test_answer_span_missing_close_extends_to_end():
    ids = [1, A_OPEN, 3, 4, 5]
    assert answer_region_span(ids, A_OPEN, A_CLOSE) == (2, 5)


def test_answer_span_missing_open_returns_none():
    ids = [1, 2, 3, 4, A_CLOSE]
    assert answer_region_span(ids, A_OPEN, A_CLOSE) is None


def test_prompt_boundary_is_after_open_tag():
    ids = [1, 2, A_OPEN, 3, 4, A_CLOSE, 0]
    # prompt = everything up to and INCLUDING <|A|> -> length 3
    assert prompt_boundary(ids, A_OPEN) == 3
    assert prompt_boundary([1, 2, 3], A_OPEN) is None


# ----------------------------------------------------------------------------
# teacher-forced metrics on synthetic logits
# ----------------------------------------------------------------------------
def _perfect_logits(ids: torch.Tensor, V: int, big: float = 20.0) -> torch.Tensor:
    """logits[b,t] one-hot (large) at ids[b,t+1] -> argmax predicts next token."""
    B, T = ids.shape
    logits = torch.zeros(B, T, V)
    for b in range(B):
        for t in range(T - 1):
            logits[b, t, ids[b, t + 1]] = big
    return logits


def test_tf_metrics_perfect_predictor():
    V = 10
    # two docs with distinct answer spans
    ids = torch.tensor([
        [1, 2, A_OPEN, 3, 4, A_CLOSE, 0],   # answer content [3,4] -> 2 tokens
        [5, A_OPEN, 6, A_CLOSE, 0, 0, 0],   # answer content [6]   -> 1 token
    ])
    logits = _perfect_logits(ids, V)
    m = teacher_forced_metrics(logits, ids, A_OPEN, A_CLOSE, pad_id=None)

    assert m["docs"] == 2
    assert m["docs_with_answer"] == 2
    # answer tokens: doc0 targets at pos 3,4 ; doc1 target at pos 2 => 3 total
    assert m["answer_tokens"] == 3
    assert m["answer_top1_acc"] == pytest.approx(1.0)
    assert m["answer_ce"] < 0.01               # perfect predictor -> ~0 CE
    assert m["tf_ce"] < 0.01
    assert m["tf_tokens"] == 2 * 6             # T-1 shifted positions per doc


def test_tf_metrics_wrong_predictor_zero_acc():
    V = 10
    ids = torch.tensor([[1, 2, A_OPEN, 3, 4, A_CLOSE, 0]])
    logits = _perfect_logits(ids, V)
    # sabotage the two answer predictions (positions 2 and 3 predict pos 3,4)
    logits[0, 2, :] = 0.0
    logits[0, 2, 9] = 20.0   # predict token 9 (wrong; true is 3)
    logits[0, 3, :] = 0.0
    logits[0, 3, 9] = 20.0   # predict token 9 (wrong; true is 4)
    m = teacher_forced_metrics(logits, ids, A_OPEN, A_CLOSE, pad_id=None)
    assert m["answer_tokens"] == 2
    assert m["answer_top1_acc"] == pytest.approx(0.0)
    assert m["answer_ce"] > 5.0                # confidently wrong -> high CE


def test_tf_metrics_pad_excluded_from_tf_ce():
    V = 10
    pad = 0
    ids = torch.tensor([[1, 2, A_OPEN, 3, A_CLOSE, pad, pad]])
    logits = _perfect_logits(ids, V)
    m = teacher_forced_metrics(logits, ids, A_OPEN, A_CLOSE, pad_id=pad)
    # shifted targets: [2, A_OPEN, 3, A_CLOSE, pad, pad]; two pads excluded
    assert m["tf_tokens"] == 4


def test_tf_metrics_no_answer_span():
    V = 10
    ids = torch.tensor([[1, 2, 3, 4, 5, 6, 0]])  # no <|A|>
    logits = _perfect_logits(ids, V)
    m = teacher_forced_metrics(logits, ids, A_OPEN, A_CLOSE, pad_id=0)
    assert m["docs_with_answer"] == 0
    assert m["answer_tokens"] == 0
    assert m["answer_ce"] != m["answer_ce"]      # NaN
    assert m["tf_tokens"] > 0                     # full-seq CE still computed


def test_merge_tf_metrics_token_weighted():
    a = {"tf_ce": 2.0, "tf_tokens": 10, "answer_ce": 1.0, "answer_top1_acc": 1.0,
         "answer_tokens": 5, "docs": 2, "docs_with_answer": 2}
    b = {"tf_ce": 4.0, "tf_tokens": 30, "answer_ce": 3.0, "answer_top1_acc": 0.0,
         "answer_tokens": 15, "docs": 3, "docs_with_answer": 3}
    m = merge_tf_metrics([a, b])
    # token-weighted: (2*10 + 4*30)/40 = 3.5
    assert m["tf_ce"] == pytest.approx(3.5)
    assert m["tf_tokens"] == 40
    # answer_ce: (1*5 + 3*15)/20 = 2.5 ; acc: (1*5 + 0*15)/20 = 0.25
    assert m["answer_ce"] == pytest.approx(2.5)
    assert m["answer_top1_acc"] == pytest.approx(0.25)
    assert m["docs"] == 5 and m["docs_with_answer"] == 5


# ----------------------------------------------------------------------------
# gen_em scoring
# ----------------------------------------------------------------------------
def test_score_gen_em_tagged_and_bare():
    preds = [
        "42<|/A|> garbage",     # bare answer content, no open tag in gen
        "<|A|>17<|/A|>",        # fully tagged
        "999",                   # wrong bare
    ]
    gold = ["42", "17", "5"]
    r = score_gen_em(preds, gold)
    assert r["num_total"] == 3
    assert r["num_correct"] == 2
    assert r["gen_em"] == pytest.approx(2 / 3)
    # only the fully-tagged one counts as "answerable" via tag extraction
    assert r["answerable"] == 1


def test_score_gen_em_empty_gold_never_correct():
    r = score_gen_em(["", "  "], ["", ""])
    assert r["num_correct"] == 0
    assert r["gen_em"] == pytest.approx(0.0)
