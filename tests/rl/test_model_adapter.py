from __future__ import annotations

import pytest
import torch

from olympiad_data.rl.model_adapter import (
    AdapterCheckpointError,
    ModelAdapterConfig,
    build_policy_runtime,
    create_torch_policy_runtime,
    load_model_adapter,
)


class TinyTokenizer:
    eos_token_id = 99
    pad_token_id = 0

    def __init__(self) -> None:
        self.vocab = {"prompt": 7, "A": 11, "B": 12}
        self.inverse = {value: key for key, value in self.vocab.items()}

    def __call__(self, prompt: str, *, return_tensors: str):
        assert return_tensors == "pt"
        return {
            "input_ids": torch.tensor([[self.vocab[prompt]]], dtype=torch.long),
            "attention_mask": torch.ones((1, 1), dtype=torch.long),
        }

    def decode(self, token_ids, *, skip_special_tokens: bool = True):
        del skip_special_tokens
        return " ".join(self.inverse[int(token_id)] for token_id in token_ids)


class TinyGenerateModel(torch.nn.Module):
    def __init__(self) -> None:
        super().__init__()
        self.transition_logits = torch.nn.Embedding(32, 32)
        torch.nn.init.zeros_(self.transition_logits.weight)
        with torch.no_grad():
            self.transition_logits.weight[7, 11] = 1.0
            self.transition_logits.weight[11, 12] = 1.0
        self.generate_calls: list[dict[str, object]] = []

    def generate(self, input_ids: torch.Tensor, **kwargs) -> torch.Tensor:
        self.generate_calls.append(
            {
                "input_ids": input_ids.detach().cpu().tolist(),
                "kwargs": dict(kwargs),
                "training": self.training,
                "grad_enabled": torch.is_grad_enabled(),
            }
        )
        suffix = torch.tensor([[11, 12]], dtype=torch.long, device=input_ids.device)
        return torch.cat([input_ids, suffix], dim=1)

    def forward(self, input_ids: torch.Tensor) -> dict[str, torch.Tensor]:
        return {"logits": self.transition_logits(input_ids)}


class TwoParameterModel(torch.nn.Module):
    def __init__(self) -> None:
        super().__init__()
        self.scale = torch.nn.Parameter(torch.tensor([0.0], dtype=torch.float32))
        self.bias = torch.nn.Parameter(torch.tensor([0.0], dtype=torch.float32))


def test_adapter_wraps_module_and_runtime_generate_uses_real_model_generate():
    model = TinyGenerateModel()
    tokenizer = TinyTokenizer()
    adapter = load_model_adapter(
        ModelAdapterConfig(
            model_kind="module",
            device="cpu",
            generation_kwargs={"temperature": 0.0},
        ),
        model=model,
        tokenizer=tokenizer,
    )
    runtime = create_torch_policy_runtime(adapter)

    output = runtime.generate(
        phase_id="attempt",
        policy_id="solver",
        prompt="prompt",
        max_tokens=2,
    )

    assert output.text == "A B"
    assert output.prompt_token_ids == (7,)
    assert output.completion_token_ids == (11, 12)
    assert output.train_trace is not None
    assert output.train_trace.completion_token_ids == (11, 12)
    assert len(output.train_trace.completion_logprobs) == 2
    assert adapter.report.checkpoint_loaded is False
    assert adapter.report.missing_keys == ()
    assert adapter.report.unexpected_keys == ()
    assert len(model.generate_calls) == 1
    call = model.generate_calls[0]
    assert call["input_ids"] == [[7]]
    assert call["training"] is False
    assert call["grad_enabled"] is False
    assert call["kwargs"]["temperature"] == 0.0


def test_adapter_loads_state_dict_checkpoint_into_factory_model(tmp_path):
    checkpoint_model = TwoParameterModel()
    checkpoint_model.scale.data.fill_(3.0)
    checkpoint_model.bias.data.fill_(4.0)
    checkpoint_path = tmp_path / "policy.pt"
    torch.save({"state_dict": checkpoint_model.state_dict()}, checkpoint_path)

    adapter = load_model_adapter(
        ModelAdapterConfig(
            model_kind="torch_state_dict",
            checkpoint_path=checkpoint_path,
            device="cpu",
            strict=True,
        ),
        model_factory=TwoParameterModel,
        tokenizer=TinyTokenizer(),
    )

    assert adapter.report.checkpoint_loaded is True
    assert adapter.report.checkpoint_path == checkpoint_path
    assert adapter.report.missing_keys == ()
    assert adapter.report.unexpected_keys == ()
    assert adapter.model.scale.item() == pytest.approx(3.0)
    assert adapter.model.bias.item() == pytest.approx(4.0)


def test_adapter_loads_morph_style_generator_state_dict_checkpoint(tmp_path):
    checkpoint_model = TwoParameterModel()
    checkpoint_model.scale.data.fill_(6.0)
    checkpoint_model.bias.data.fill_(7.0)
    checkpoint_path = tmp_path / "morph_seed.pt"
    torch.save({"generator_state_dict": checkpoint_model.state_dict(), "global_step": 12}, checkpoint_path)

    adapter = load_model_adapter(
        ModelAdapterConfig(
            model_kind="torch_state_dict",
            checkpoint_path=checkpoint_path,
            checkpoint_state_key="generator_state_dict",
            device="auto",
            strict=True,
        ),
        model_factory=TwoParameterModel,
        tokenizer=TinyTokenizer(),
    )

    assert adapter.report.checkpoint_loaded is True
    assert adapter.model.scale.item() == pytest.approx(6.0)
    assert adapter.model.bias.item() == pytest.approx(7.0)
    assert adapter.config.device.type in {"cpu", "cuda"}


def test_build_policy_runtime_accepts_injected_factories_and_generation_config():
    model = TinyGenerateModel()
    runtime = build_policy_runtime(
        model_config={"model_kind": "factory", "device": "cpu", "dtype": "float32"},
        runtime_config={"kind": "model_adapter", "generation": {"temperature": 0.0}},
        model_factory=lambda: model,
        tokenizer_factory=TinyTokenizer,
    )

    output = runtime.generate(phase_id="attempt", policy_id="solver", prompt="prompt", max_tokens=2)

    assert output.text == "A B"
    assert output.prompt_token_ids == (7,)
    assert output.completion_token_ids == (11, 12)
    assert output.train_trace is not None
    assert len(output.train_trace.completion_logprobs) == 2
    assert model.generate_calls[0]["kwargs"]["temperature"] == 0.0


def test_registry_model_factory_receives_resolved_adapter_device():
    from models import ModelRegistry

    seen: list[str] = []

    @ModelRegistry.register("rl_test_device_capture")
    def _create_device_capture_model(*, device: str, **kwargs):
        del kwargs
        seen.append(device)
        return TinyGenerateModel()

    runtime = build_policy_runtime(
        model_config={
            "model_kind": "factory",
            "registry_name": "rl_test_device_capture",
            "device": "cpu",
            "dtype": "float32",
            "kwargs": {},
        },
        runtime_config={"kind": "model_adapter", "generation": {"temperature": 0.0}},
        tokenizer_factory=TinyTokenizer,
    )

    assert isinstance(runtime.model, TinyGenerateModel)
    assert seen == ["cpu"]


def test_adapter_strict_checkpoint_load_fails_on_missing_keys(tmp_path):
    checkpoint_path = tmp_path / "incomplete.pt"
    torch.save({"state_dict": {"scale": torch.tensor([5.0])}}, checkpoint_path)

    with pytest.raises(AdapterCheckpointError, match="missing_keys") as exc_info:
        load_model_adapter(
            ModelAdapterConfig(
                model_kind="torch_state_dict",
                checkpoint_path=checkpoint_path,
                strict=True,
            ),
            model_factory=TwoParameterModel,
            tokenizer=TinyTokenizer(),
        )

    assert exc_info.value.report.missing_keys == ("bias",)
    assert exc_info.value.report.unexpected_keys == ()


def test_adapter_applies_dtype_and_device_to_loaded_model():
    adapter = load_model_adapter(
        ModelAdapterConfig(
            model_kind="factory",
            device="cpu",
            dtype="float64",
        ),
        model_factory=TwoParameterModel,
        tokenizer=TinyTokenizer(),
    )

    assert next(adapter.model.parameters()).device.type == "cpu"
    assert adapter.model.scale.dtype is torch.float64
    assert adapter.model.bias.dtype is torch.float64


def test_adapter_fails_loudly_instead_of_creating_placeholder_dependencies(tmp_path):
    missing_checkpoint = tmp_path / "missing.pt"
    with pytest.raises(FileNotFoundError, match="checkpoint not found"):
        load_model_adapter(
            ModelAdapterConfig(
                model_kind="torch_state_dict",
                checkpoint_path=missing_checkpoint,
            ),
            model_factory=TwoParameterModel,
            tokenizer=TinyTokenizer(),
        )

    with pytest.raises(ValueError, match="tokenizer_ref"):
        load_model_adapter(
            ModelAdapterConfig(model_kind="module", tokenizer_ref="compact:v1"),
            model=TinyGenerateModel(),
        )
