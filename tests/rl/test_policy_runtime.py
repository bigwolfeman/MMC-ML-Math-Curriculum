from __future__ import annotations

import pytest
import torch

from olympiad_data.rl.policy_runtime import PolicyRuntime, TorchPolicyRuntime
from olympiad_data.rl.rollout import PolicyOutput


class ToyTokenizer:
    eos_token_id = 99
    pad_token_id = 0

    def __init__(self):
        self.calls: list[str] = []
        self.decoded: list[list[int]] = []
        self.vocab = {
            "solve": 10,
            "this": 11,
            "A": 20,
            "B": 21,
            "C": 22,
            "X": 30,
            "Y": 31,
            "Z": 32,
        }
        self.inverse = {value: key for key, value in self.vocab.items()}

    def __call__(self, prompt: str, *, return_tensors: str):
        assert return_tensors == "pt"
        self.calls.append(prompt)
        ids = [self.vocab.get(piece, 1) for piece in prompt.split()]
        return {
            "input_ids": torch.tensor([ids], dtype=torch.long),
            "attention_mask": torch.ones((1, len(ids)), dtype=torch.long),
        }

    def decode(self, token_ids, *, skip_special_tokens: bool = True):
        ids = list(token_ids)
        self.decoded.append(ids)
        pieces = []
        for token_id in ids:
            if skip_special_tokens and token_id in {self.eos_token_id, self.pad_token_id}:
                continue
            pieces.append(self.inverse[token_id])
        return " ".join(pieces)


class NativeGenerateModel(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.transition_logits = torch.nn.Embedding(128, 128)
        torch.nn.init.zeros_(self.transition_logits.weight)
        with torch.no_grad():
            self.transition_logits.weight[11, 20] = 1.0
            self.transition_logits.weight[20, 21] = 2.0
        self.calls: list[dict[str, object]] = []

    def generate(
        self,
        prompt_ids: torch.Tensor,
        *,
        max_new_tokens: int,
        eos_token_id: int | None = None,
        pad_token_id: int | None = None,
        attention_mask: torch.Tensor | None = None,
    ) -> torch.Tensor:
        self.calls.append(
            {
                "grad_enabled": torch.is_grad_enabled(),
                "training": self.training,
                "prompt_ids": prompt_ids.detach().cpu().tolist(),
                "max_new_tokens": max_new_tokens,
                "eos_token_id": eos_token_id,
                "pad_token_id": pad_token_id,
                "attention_mask": attention_mask.detach().cpu().tolist() if attention_mask is not None else None,
            }
        )
        extra = torch.tensor([[20, 21, 22]], dtype=torch.long, device=prompt_ids.device)
        return torch.cat([prompt_ids, extra], dim=1)

    def forward(self, input_ids: torch.Tensor) -> dict[str, torch.Tensor]:
        return {"logits": self.transition_logits(input_ids)}


class ForwardOnlyModel(torch.nn.Module):
    def __init__(self, token_sequence: list[int], vocab_size: int = 128):
        super().__init__()
        self.weight = torch.nn.Parameter(torch.zeros(()))
        self.token_sequence = list(token_sequence)
        self.vocab_size = vocab_size
        self.calls: list[dict[str, object]] = []

    def forward(self, input_ids: torch.Tensor) -> dict[str, torch.Tensor]:
        step = len(self.calls)
        next_token = self.token_sequence[min(step, len(self.token_sequence) - 1)]
        self.calls.append(
            {
                "grad_enabled": torch.is_grad_enabled(),
                "training": self.training,
                "input_len": input_ids.shape[1],
            }
        )
        logits = torch.full(
            (input_ids.shape[0], input_ids.shape[1], self.vocab_size),
            -1000.0,
            dtype=torch.float32,
            device=input_ids.device,
        )
        logits[:, -1, next_token] = 1000.0
        return {"logits": logits}


def test_policy_runtime_protocol_accepts_torch_runtime():
    tokenizer = ToyTokenizer()
    runtime: PolicyRuntime = TorchPolicyRuntime(NativeGenerateModel(), tokenizer)

    output = runtime.generate(
        phase_id="attempt_1",
        policy_id="solver",
        prompt="solve this",
        max_tokens=1,
    )

    assert isinstance(output, PolicyOutput)
    assert output.text == "A"


def test_torch_policy_runtime_uses_model_generate_and_decodes_only_new_tokens():
    tokenizer = ToyTokenizer()
    model = NativeGenerateModel()
    runtime = TorchPolicyRuntime(model, tokenizer)

    output = runtime.generate(
        phase_id="attempt_1",
        policy_id="solver",
        prompt="solve this",
        max_tokens=2,
        generation_profile="greedy",
    )

    assert output.text == "A B"
    assert output.prompt_token_ids == (10, 11)
    assert output.completion_token_ids == (20, 21)
    assert output.train_trace is not None
    assert output.train_trace.policy_id == "solver"
    assert output.train_trace.phase_id == "attempt_1"
    assert output.train_trace.prompt_token_ids == (10, 11)
    assert output.train_trace.completion_token_ids == (20, 21)
    assert len(output.train_trace.completion_logprobs) == 2
    assert all(isinstance(value, float) for value in output.train_trace.completion_logprobs)
    assert tokenizer.calls == ["solve this"]
    assert tokenizer.decoded == [[20, 21]]
    assert len(model.calls) == 1
    call = model.calls[0]
    assert call["prompt_ids"] == [[10, 11]]
    assert call["max_new_tokens"] == 2
    assert call["eos_token_id"] == 99
    assert call["pad_token_id"] == 0
    assert call["attention_mask"] == [[1, 1]]
    assert call["grad_enabled"] is False
    assert call["training"] is False


def test_torch_policy_runtime_model_fingerprint_changes_when_weights_change():
    tokenizer = ToyTokenizer()
    model = NativeGenerateModel()
    runtime = TorchPolicyRuntime(model, tokenizer)

    first = runtime.generate(
        phase_id="attempt_1",
        policy_id="solver",
        prompt="solve this",
        max_tokens=1,
    )
    assert first.train_trace is not None
    with torch.no_grad():
        model.transition_logits.weight[11, 20] += 1.0
    second = runtime.generate(
        phase_id="attempt_1",
        policy_id="solver",
        prompt="solve this",
        max_tokens=1,
    )
    assert second.train_trace is not None

    assert first.train_trace.model_fingerprint != second.train_trace.model_fingerprint


def test_torch_policy_runtime_forward_loop_fallback_is_greedy_and_max_token_capped():
    tokenizer = ToyTokenizer()
    model = ForwardOnlyModel([30, 31, 32])
    runtime = TorchPolicyRuntime(model, tokenizer)

    output = runtime.generate(
        phase_id="reflect",
        policy_id="reflector",
        prompt="solve",
        max_tokens=3,
    )

    assert output.text == "X Y Z"
    assert output.prompt_token_ids == (10,)
    assert output.train_trace is not None
    assert len(output.train_trace.completion_logprobs) == 3
    assert tokenizer.calls == ["solve"]
    assert tokenizer.decoded == [[30, 31, 32]]
    assert [call["input_len"] for call in model.calls] == [1, 2, 3, 3]
    assert all(call["grad_enabled"] is False for call in model.calls)
    assert all(call["training"] is False for call in model.calls)


def test_torch_policy_runtime_forward_loop_stops_at_eos_and_strips_eos_token():
    tokenizer = ToyTokenizer()
    model = ForwardOnlyModel([30, tokenizer.eos_token_id, 31])
    runtime = TorchPolicyRuntime(model, tokenizer)

    output = runtime.generate(
        phase_id="reflect",
        policy_id="reflector",
        prompt="solve",
        max_tokens=5,
    )

    assert output.text == "X"
    assert tokenizer.decoded == [[30]]
    assert output.train_trace is not None
    assert len(output.train_trace.completion_logprobs) == 1
    assert [call["input_len"] for call in model.calls] == [1, 2, 1]


def test_torch_policy_runtime_rejects_nonpositive_max_tokens_before_tokenization():
    tokenizer = ToyTokenizer()
    runtime = TorchPolicyRuntime(NativeGenerateModel(), tokenizer)

    with pytest.raises(ValueError, match="max_tokens must be >= 1"):
        runtime.generate(
            phase_id="attempt_1",
            policy_id="solver",
            prompt="solve this",
            max_tokens=0,
        )

    assert tokenizer.calls == []
