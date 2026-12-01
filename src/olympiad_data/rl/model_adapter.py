"""RL model/checkpoint adapter boundary."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from types import MappingProxyType
from typing import Any, Literal

import torch

from olympiad_data.rl.policy_runtime import TorchPolicyRuntime

ModelKind = Literal["module", "factory", "torch_state_dict"]
DEFAULT_STATE_DICT_KEYS = ("state_dict", "model_state_dict", "generator_state_dict")


@dataclass(frozen=True)
class ModelAdapterConfig:
    """Immutable runtime config for loading an RL policy model."""

    model_kind: ModelKind = "module"
    checkpoint_path: str | Path | None = None
    tokenizer_ref: str | None = None
    device: str | torch.device = "cpu"
    dtype: str | torch.dtype | None = None
    generation_kwargs: Mapping[str, Any] = field(default_factory=dict)
    strict: bool = True
    checkpoint_state_key: str | None = None

    def __post_init__(self) -> None:
        if self.model_kind not in {"module", "factory", "torch_state_dict"}:
            raise ValueError(f"unsupported model_kind: {self.model_kind!r}")
        checkpoint_path = None if self.checkpoint_path is None else Path(self.checkpoint_path)
        object.__setattr__(self, "checkpoint_path", checkpoint_path)
        object.__setattr__(self, "device", _resolve_device(self.device))
        object.__setattr__(self, "dtype", _resolve_dtype(self.dtype))
        object.__setattr__(self, "generation_kwargs", MappingProxyType(dict(self.generation_kwargs)))


@dataclass(frozen=True)
class AdapterLoadReport:
    """Checkpoint loading result surfaced to callers."""

    checkpoint_path: Path | None
    checkpoint_loaded: bool
    strict: bool
    missing_keys: tuple[str, ...] = ()
    unexpected_keys: tuple[str, ...] = ()


@dataclass(frozen=True)
class LoadedModelAdapter:
    """Loaded model/tokenizer pair plus the load report."""

    model: torch.nn.Module
    tokenizer: Any
    config: ModelAdapterConfig
    report: AdapterLoadReport

    @property
    def device(self) -> torch.device:
        return self.config.device

    @property
    def dtype(self) -> torch.dtype | None:
        return self.config.dtype


class AdapterCheckpointError(RuntimeError):
    """Raised when a checkpoint cannot be loaded into the requested model."""

    def __init__(self, message: str, report: AdapterLoadReport):
        super().__init__(message)
        self.report = report


def load_model_adapter(
    config: ModelAdapterConfig,
    *,
    model: torch.nn.Module | None = None,
    tokenizer: Any | None = None,
    model_factory: Callable[[], torch.nn.Module | tuple[Any, ...]] | None = None,
    tokenizer_factory: Callable[[], Any] | None = None,
    strict: bool | None = None,
) -> LoadedModelAdapter:
    """Load a real model/tokenizer pair for RL policy runtime use."""

    effective_strict = config.strict if strict is None else bool(strict)
    loaded_model = _resolve_model(config, model=model, model_factory=model_factory)
    loaded_tokenizer = _resolve_tokenizer(config, tokenizer=tokenizer, tokenizer_factory=tokenizer_factory)

    missing_keys: tuple[str, ...] = ()
    unexpected_keys: tuple[str, ...] = ()
    checkpoint_loaded = False
    if config.checkpoint_path is not None:
        state_dict = _load_checkpoint_state_dict_with_key(
            config.checkpoint_path,
            config.checkpoint_state_key,
        )
        missing_keys, unexpected_keys = _state_dict_key_diff(loaded_model, state_dict)
        report = AdapterLoadReport(
            checkpoint_path=config.checkpoint_path,
            checkpoint_loaded=True,
            strict=effective_strict,
            missing_keys=missing_keys,
            unexpected_keys=unexpected_keys,
        )
        if effective_strict and (missing_keys or unexpected_keys):
            raise AdapterCheckpointError(_format_checkpoint_mismatch(report), report)
        try:
            loaded = loaded_model.load_state_dict(state_dict, strict=effective_strict)
        except RuntimeError as exc:
            raise AdapterCheckpointError(f"checkpoint load failed for {config.checkpoint_path}: {exc}", report) from exc
        missing_keys = tuple(loaded.missing_keys)
        unexpected_keys = tuple(loaded.unexpected_keys)
        checkpoint_loaded = True
    elif config.model_kind == "torch_state_dict":
        raise ValueError("model_kind='torch_state_dict' requires checkpoint_path")

    _apply_device_dtype(loaded_model, device=config.device, dtype=config.dtype)
    report = AdapterLoadReport(
        checkpoint_path=config.checkpoint_path,
        checkpoint_loaded=checkpoint_loaded,
        strict=effective_strict,
        missing_keys=missing_keys,
        unexpected_keys=unexpected_keys,
    )
    return LoadedModelAdapter(model=loaded_model, tokenizer=loaded_tokenizer, config=config, report=report)


def create_torch_policy_runtime(adapter: LoadedModelAdapter) -> TorchPolicyRuntime:
    """Create a TorchPolicyRuntime from a loaded adapter."""

    return TorchPolicyRuntime(
        adapter.model,
        adapter.tokenizer,
        device=adapter.config.device,
        generation_kwargs=adapter.config.generation_kwargs,
    )


def build_policy_runtime(
    *,
    model_config: Mapping[str, Any],
    runtime_config: Mapping[str, Any],
    model: torch.nn.Module | None = None,
    tokenizer: Any | None = None,
    model_factory: Callable[[], torch.nn.Module | tuple[Any, ...]] | None = None,
    tokenizer_factory: Callable[[], Any] | None = None,
) -> TorchPolicyRuntime:
    """Build a TorchPolicyRuntime from a config mapping plus real factories.

    YAML may name a checkpoint and runtime generation knobs, but object
    construction remains a Python boundary: callers must provide either a model
    object/factory or a registry-backed ``model.registry_name`` with kwargs.
    """

    cfg = _adapter_config_from_mappings(model_config, runtime_config)
    resolved_model_factory = model_factory or _registry_model_factory(model_config, device=cfg.device)
    resolved_tokenizer_factory = tokenizer_factory or _configured_tokenizer_factory(model_config)
    adapter = load_model_adapter(
        cfg,
        model=model,
        tokenizer=tokenizer,
        model_factory=resolved_model_factory,
        tokenizer_factory=resolved_tokenizer_factory,
    )
    return create_torch_policy_runtime(adapter)


def _resolve_model(
    config: ModelAdapterConfig,
    *,
    model: torch.nn.Module | None,
    model_factory: Callable[[], torch.nn.Module | tuple[Any, ...]] | None,
) -> torch.nn.Module:
    if model is not None:
        if not isinstance(model, torch.nn.Module):
            raise TypeError("model must be a torch.nn.Module")
        return model
    if config.model_kind in {"factory", "torch_state_dict"}:
        if model_factory is None:
            raise ValueError(f"model_kind={config.model_kind!r} requires model_factory or model")
        candidate = model_factory()
        if isinstance(candidate, torch.nn.Module):
            return candidate
        if isinstance(candidate, tuple) and candidate and isinstance(candidate[0], torch.nn.Module):
            return candidate[0]
        raise TypeError("model_factory must return a torch.nn.Module or tuple with a torch.nn.Module first")
    raise ValueError("model_kind='module' requires model")


def _resolve_tokenizer(
    config: ModelAdapterConfig,
    *,
    tokenizer: Any | None,
    tokenizer_factory: Callable[[], Any] | None,
) -> Any:
    if tokenizer is not None:
        return tokenizer
    if tokenizer_factory is not None:
        return tokenizer_factory()
    if config.tokenizer_ref is not None:
        raise ValueError("tokenizer_ref is only a reference label here; pass tokenizer or tokenizer_factory")
    raise ValueError("tokenizer or tokenizer_factory is required")


def _adapter_config_from_mappings(
    model_config: Mapping[str, Any],
    runtime_config: Mapping[str, Any],
) -> ModelAdapterConfig:
    checkpoint = model_config.get("checkpoint_path", model_config.get("checkpoint_ref"))
    model_kind = model_config.get("model_kind")
    if model_kind is None:
        model_kind = "torch_state_dict" if checkpoint is not None else "factory"
    generation = runtime_config.get("generation", {})
    if not isinstance(generation, Mapping):
        raise ValueError("runtime.generation must be a mapping when provided")
    device = model_config.get("device", runtime_config.get("device", "cpu"))
    return ModelAdapterConfig(
        model_kind=model_kind,
        checkpoint_path=checkpoint,
        tokenizer_ref=model_config.get("tokenizer_ref"),
        device=device,
        dtype=model_config.get("dtype"),
        generation_kwargs=dict(generation),
        strict=bool(model_config.get("strict", True)),
        checkpoint_state_key=model_config.get("checkpoint_state_key"),
    )


def _registry_model_factory(model_config: Mapping[str, Any], *, device: torch.device) -> Callable[[], torch.nn.Module] | None:
    registry_name = model_config.get("registry_name")
    if registry_name is None:
        return None
    if not isinstance(registry_name, str) or not registry_name.strip():
        raise ValueError("model.registry_name must be a non-empty string")
    kwargs = model_config.get("kwargs", {})
    if not isinstance(kwargs, Mapping):
        raise ValueError("model.kwargs must be a mapping")
    factory_kwargs = dict(kwargs)
    factory_kwargs.setdefault("device", str(device))

    def factory() -> torch.nn.Module:
        from models import ModelRegistry

        model = ModelRegistry.create(registry_name, **factory_kwargs)
        if not isinstance(model, torch.nn.Module):
            raise TypeError(f"ModelRegistry.create({registry_name!r}) did not return a torch.nn.Module")
        return model

    return factory


def _configured_tokenizer_factory(model_config: Mapping[str, Any]) -> Callable[[], Any] | None:
    tokenizer_config = model_config.get("tokenizer")
    if tokenizer_config is None:
        return None
    if not isinstance(tokenizer_config, Mapping):
        raise ValueError("model.tokenizer must be a mapping")

    def factory() -> Any:
        from olympiad_data.vocab import CompactTokenizer, build_augmented_tokenizer

        base_name = tokenizer_config.get("base", "bigcode/starcoder2-15b")
        format_mode = tokenizer_config.get("format_mode", "structured")
        base_tokenizer, _formatter = build_augmented_tokenizer(
            tokenizer_name=str(base_name),
            format_mode=str(format_mode),
            verbose=bool(tokenizer_config.get("verbose", False)),
        )
        vocab_map = tokenizer_config.get("vocab_map")
        tokenizer: Any = CompactTokenizer(base_tokenizer, vocab_map) if vocab_map else base_tokenizer
        if tokenizer_config.get("masked", False):
            from olympiad_data.datasets.tokenizer import MaskedTokenizer

            tokenizer = MaskedTokenizer(tokenizer, tier=int(tokenizer_config.get("initial_tier", 10)))
        return tokenizer

    return factory


def _load_checkpoint_state_dict(checkpoint_path: Path) -> Mapping[str, torch.Tensor]:
    return _load_checkpoint_state_dict_with_key(checkpoint_path, None)


def _load_checkpoint_state_dict_with_key(
    checkpoint_path: Path,
    state_key: str | None,
) -> Mapping[str, torch.Tensor]:
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"checkpoint not found: {checkpoint_path}")
    checkpoint = _torch_load_checkpoint(checkpoint_path)
    state_dict = _extract_state_dict(checkpoint, state_key=state_key)
    if not state_dict:
        raise ValueError(f"checkpoint contains an empty state_dict: {checkpoint_path}")
    return state_dict


def _torch_load_checkpoint(checkpoint_path: Path) -> Any:
    from olympiad_data.training.checkpoint_io import load_training_checkpoint

    return load_training_checkpoint(checkpoint_path)


def _extract_state_dict(checkpoint: Any, *, state_key: str | None = None) -> Mapping[str, torch.Tensor]:
    if isinstance(checkpoint, Mapping):
        if state_key is not None:
            candidate = checkpoint.get(state_key)
            if _looks_like_state_dict(candidate):
                return candidate
            raise ValueError(f"checkpoint does not contain state_dict key {state_key!r}")
        for key in DEFAULT_STATE_DICT_KEYS:
            candidate = checkpoint.get(key)
            if _looks_like_state_dict(candidate):
                return candidate
        if _looks_like_state_dict(checkpoint):
            return checkpoint
    raise ValueError(
        "checkpoint must be a state_dict or contain one of "
        f"{list(DEFAULT_STATE_DICT_KEYS)}"
    )


def _looks_like_state_dict(value: Any) -> bool:
    return isinstance(value, Mapping) and all(isinstance(key, str) and torch.is_tensor(tensor) for key, tensor in value.items())


def _state_dict_key_diff(
    model: torch.nn.Module,
    state_dict: Mapping[str, torch.Tensor],
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    model_keys = tuple(model.state_dict().keys())
    checkpoint_keys = set(state_dict.keys())
    missing_keys = tuple(key for key in model_keys if key not in checkpoint_keys)
    model_key_set = set(model_keys)
    unexpected_keys = tuple(key for key in state_dict.keys() if key not in model_key_set)
    return missing_keys, unexpected_keys


def _format_checkpoint_mismatch(report: AdapterLoadReport) -> str:
    parts = [f"checkpoint key mismatch for {report.checkpoint_path}"]
    if report.missing_keys:
        parts.append(f"missing_keys={list(report.missing_keys)}")
    if report.unexpected_keys:
        parts.append(f"unexpected_keys={list(report.unexpected_keys)}")
    return "; ".join(parts)


def _apply_device_dtype(model: torch.nn.Module, *, device: torch.device, dtype: torch.dtype | None) -> None:
    model.to(device)
    if dtype is not None:
        model.to(dtype=dtype)


def _resolve_dtype(dtype: str | torch.dtype | None) -> torch.dtype | None:
    if dtype is None or isinstance(dtype, torch.dtype):
        return dtype
    normalized = dtype.lower().replace("-", "_")
    aliases = {
        "bf16": torch.bfloat16,
        "bfloat16": torch.bfloat16,
        "fp16": torch.float16,
        "float16": torch.float16,
        "half": torch.float16,
        "fp32": torch.float32,
        "float32": torch.float32,
        "float": torch.float32,
        "fp64": torch.float64,
        "float64": torch.float64,
        "double": torch.float64,
    }
    if normalized in aliases:
        return aliases[normalized]
    candidate = getattr(torch, normalized, None)
    if isinstance(candidate, torch.dtype):
        return candidate
    raise ValueError(f"unsupported dtype: {dtype!r}")


def _resolve_device(device: str | torch.device) -> torch.device:
    if isinstance(device, torch.device):
        return device
    if str(device).lower() == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return torch.device(device)


__all__ = [
    "AdapterCheckpointError",
    "AdapterLoadReport",
    "LoadedModelAdapter",
    "ModelAdapterConfig",
    "ModelKind",
    "build_policy_runtime",
    "create_torch_policy_runtime",
    "load_model_adapter",
]
