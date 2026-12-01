from __future__ import annotations

import pytest
import torch
from torch import nn

from olympiad_data.training.grading import compute_aime_accuracy
from olympiad_data.training.teacher_forcing import TrainingBatch
from train_olympiad import compute_aime_accuracy_batch


class _TerminationTokenizer:
    eos_token_id = 0

    def decode(self, token_ids) -> str:
        pieces = {
            0: "<|endoftext|>",
            1: "question-one",
            2: "question-two",
            5: "loop ",
            8: "<|A|>1<|/A|>",
            9: "<|A|>2<|/A|>",
        }
        return "".join(pieces.get(int(token_id), "") for token_id in token_ids)

    def convert_tokens_to_ids(self, token: str) -> int:
        assert token == "<|S|>"
        return 7


class _TerminationModel(nn.Module):
    def __init__(self) -> None:
        super().__init__()
        self.anchor = nn.Parameter(torch.zeros(()))
        self.seed_config = type(
            "SeedConfig",
            (),
            {"pad_token_id": 0, "max_seq_len": 4},
        )()

    # Sends compute_aime_accuracy_batch to the batched canvas.
    right_padding_inert = True

    def forward(self, input_ids):
        batch, length = input_ids.shape
        logits = torch.full((batch, length, 10), -100.0)
        for row in range(batch):
            next_token = 0 if int(input_ids[row, 0]) == 1 else 5
            logits[row, :, next_token] = 100.0 + self.anchor
        return {"logits": logits}


def test_grading_distinguishes_length_limit_from_malformed_answer_tags() -> None:
    result = compute_aime_accuracy(
        generated_texts=[
            "<|S|> looping trace",
            "<|S|> trace <|/S|> <|/A|><|endoftext|>",
            "<|S|> trace <|/S|> <|A|> 7/9 <|/A|><|endoftext|>",
        ],
        gold_answers=["1/2", "3/4", "7/9"],
        generation_hit_limit=[True, False, False],
    )

    assert result["num_truncated"] == 1
    assert result["num_malformed"] == 1
    assert result["answerable"] == 1
    assert result["num_correct"] == 1
    assert result["accuracy"] == pytest.approx(1 / 3)
    assert result["missing_answer_reasons"] == [
        "length_limit",
        "malformed_answer_tags",
        None,
    ]


def test_grading_rejects_misaligned_generation_termination_metadata() -> None:
    with pytest.raises(ValueError, match="generation_hit_limit length"):
        compute_aime_accuracy(
            generated_texts=["<|S|> incomplete"],
            gold_answers=["1"],
            generation_hit_limit=[],
        )


def test_batched_generation_reports_eos_malformed_separately_from_limit() -> None:
    batch = TrainingBatch(
        input_ids=torch.tensor([[1, 8], [2, 9]]),
        target_ids=torch.tensor([[-100, 8], [-100, 9]]),
        attention_mask=torch.ones((2, 2), dtype=torch.long),
    )

    result = compute_aime_accuracy_batch(
        model=_TerminationModel(),
        batch=batch,
        tokenizer=_TerminationTokenizer(),
        max_gen_tokens=3,
        use_amp=False,
    )

    assert result["num_truncated"] == 1
    assert result["num_malformed"] == 1
    assert result["missing_answer_reasons"] == [
        "malformed_answer_tags",
        "length_limit",
    ]
