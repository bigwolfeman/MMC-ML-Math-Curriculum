import torch

from scripts.eval_general_benchmarks import (
    _greedy_generate,
    _greedy_generate_batch_exact,
)


class _NextTokenModel(torch.nn.Module):
    def __init__(self, vocab_size: int = 32):
        super().__init__()
        self.vocab_size = vocab_size

    def forward(self, ids, labels=None, bag_size=0):
        batch, length = ids.shape
        logits = torch.full((batch, length, self.vocab_size), -1000.0)
        nxt = (ids[:, -1] + 1) % self.vocab_size
        logits[torch.arange(batch), -1, nxt] = 1000.0
        return {"logits": logits}


def test_exact_length_batch_generation_matches_single_sequence_contract():
    model = _NextTokenModel()
    prompts = [[1, 2, 3], [7, 8, 9], [12, 13, 14]]
    expected = [
        _greedy_generate(model, prompt, torch.device("cpu"), 4, 32, (31,), False)
        for prompt in prompts
    ]

    actual = _greedy_generate_batch_exact(
        model, prompts, torch.device("cpu"), 4, 32, (31,), False
    )

    assert actual == expected


def test_exact_length_batch_rejects_padding_theater():
    model = _NextTokenModel()

    try:
        _greedy_generate_batch_exact(
            model, [[1, 2], [3, 4, 5]], torch.device("cpu"), 2, 32, (31,), False
        )
    except ValueError as exc:
        assert "unequal prompt lengths" in str(exc)
    else:
        raise AssertionError("unequal prompt lengths must fail closed")
