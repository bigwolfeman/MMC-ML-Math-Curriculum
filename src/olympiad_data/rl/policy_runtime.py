"""Model-backed policy runtime boundary for RL rollout execution."""

from __future__ import annotations

import inspect
import hashlib
import json
from collections.abc import Mapping
from itertools import chain
from typing import Any, Callable

import torch

from olympiad_data.rl.rollout import PolicyOutput, PolicyRuntime
from olympiad_data.rl.schema import TokenLogprobTrace


class TorchPolicyRuntime:
    """Run RL policy calls against a torch model and tokenizer."""

    def __init__(
        self,
        model: torch.nn.Module,
        tokenizer: Any,
        *,
        device: str | torch.device | None = None,
        eos_token_id: int | None = None,
        pad_token_id: int | None = None,
        generation_kwargs: Mapping[str, Any] | None = None,
    ):
        self.model = model
        self.tokenizer = tokenizer
        self.device = torch.device(device) if device is not None else self._infer_device(model)
        self.eos_token_id = eos_token_id if eos_token_id is not None else _tokenizer_attr(tokenizer, "eos_token_id")
        self.pad_token_id = pad_token_id if pad_token_id is not None else _tokenizer_attr(tokenizer, "pad_token_id")
        self.generation_kwargs = dict(generation_kwargs or {})
        if hasattr(self.model, "to"):
            self.model.to(self.device)

    def generate(
        self,
        *,
        phase_id: str,
        policy_id: str,
        prompt: str,
        max_tokens: int,
        generation_profile: str | None = None,
    ) -> PolicyOutput:
        del generation_profile
        if max_tokens < 1:
            raise ValueError("max_tokens must be >= 1")

        if hasattr(self.model, "eval"):
            self.model.eval()
        tokenized = self._tokenize(prompt)
        input_ids = tokenized["input_ids"]

        with torch.no_grad():
            native_generate = getattr(self.model, "generate", None)
            if callable(native_generate):
                generated = self._call_generate(native_generate, input_ids, tokenized, max_tokens)
            else:
                generated = self._greedy_forward_loop(input_ids, max_tokens)

        new_token_ids = _new_tokens(generated, input_ids, max_tokens)
        new_token_ids = self._trim_special_tokens(new_token_ids)
        prompt_token_ids = tuple(int(token_id) for token_id in input_ids.reshape(-1).detach().cpu().tolist())
        completion_token_ids = tuple(int(token_id) for token_id in new_token_ids.detach().cpu().tolist())
        with torch.no_grad():
            completion_logprobs = self._score_completion_logprobs(input_ids, new_token_ids)
        return PolicyOutput(
            text=self._decode(new_token_ids),
            prompt_token_ids=prompt_token_ids,
            completion_token_ids=completion_token_ids,
            train_trace=TokenLogprobTrace(
                policy_id=policy_id,
                phase_id=phase_id,
                prompt_token_ids=prompt_token_ids,
                completion_token_ids=completion_token_ids,
                completion_logprobs=completion_logprobs,
                model_fingerprint=_model_fingerprint(self.model),
                tokenizer_fingerprint=_tokenizer_fingerprint(self.tokenizer),
                generation_config_hash=_generation_config_hash(self.generation_kwargs),
            ),
        )

    @staticmethod
    def _infer_device(model: torch.nn.Module) -> torch.device:
        for tensor in chain(model.parameters(), model.buffers()):
            return tensor.device
        return torch.device("cpu")

    def _tokenize(self, prompt: str) -> dict[str, torch.Tensor]:
        if callable(self.tokenizer):
            encoded = self.tokenizer(prompt, return_tensors="pt")
        elif hasattr(self.tokenizer, "encode"):
            encoded = self.tokenizer.encode(prompt, return_tensors="pt")
        else:
            raise TypeError("tokenizer must be callable or provide encode()")

        if isinstance(encoded, torch.Tensor):
            input_ids = encoded
            tokenized: dict[str, torch.Tensor] = {"input_ids": input_ids}
        elif isinstance(encoded, Mapping):
            if "input_ids" not in encoded:
                raise RuntimeError("tokenizer output did not include input_ids")
            tokenized = {
                key: value
                for key, value in encoded.items()
                if isinstance(value, torch.Tensor)
            }
            input_ids = tokenized["input_ids"]
        else:
            input_ids = torch.as_tensor(encoded, dtype=torch.long)
            tokenized = {"input_ids": input_ids}

        if input_ids.ndim == 1:
            input_ids = input_ids.unsqueeze(0)
        if input_ids.ndim != 2:
            raise RuntimeError(f"tokenizer input_ids must be rank 1 or 2, got rank {input_ids.ndim}")

        tokenized["input_ids"] = input_ids.to(device=self.device, dtype=torch.long)
        for key, value in tuple(tokenized.items()):
            if key != "input_ids":
                tokenized[key] = value.to(self.device)
        return tokenized

    def _call_generate(
        self,
        generate_fn: Callable[..., Any],
        input_ids: torch.Tensor,
        tokenized: Mapping[str, torch.Tensor],
        max_tokens: int,
    ) -> torch.Tensor:
        kwargs = self._accepted_generate_kwargs(
            generate_fn,
            tokenized=tokenized,
            max_tokens=max_tokens,
            prompt_length=input_ids.shape[1],
        )
        output = generate_fn(input_ids, **kwargs)
        return _sequence_tensor(output, self.device)

    def _accepted_generate_kwargs(
        self,
        generate_fn: Callable[..., Any],
        *,
        tokenized: Mapping[str, torch.Tensor],
        max_tokens: int,
        prompt_length: int,
    ) -> dict[str, Any]:
        kwargs: dict[str, Any] = {"max_new_tokens": max_tokens}
        if self.eos_token_id is not None:
            kwargs["eos_token_id"] = self.eos_token_id
        if self.pad_token_id is not None:
            kwargs["pad_token_id"] = self.pad_token_id
        if "attention_mask" in tokenized:
            kwargs["attention_mask"] = tokenized["attention_mask"]
        kwargs.update(self.generation_kwargs)

        try:
            signature = inspect.signature(generate_fn)
        except (TypeError, ValueError):
            return kwargs

        parameters = signature.parameters
        if any(param.kind is inspect.Parameter.VAR_KEYWORD for param in parameters.values()):
            return kwargs
        accepted = set(parameters)
        if "max_new_tokens" not in accepted and "max_length" in accepted:
            kwargs.pop("max_new_tokens", None)
            kwargs["max_length"] = prompt_length + max_tokens
        elif "max_new_tokens" not in accepted and "max_tokens" in accepted:
            kwargs.pop("max_new_tokens", None)
            kwargs["max_tokens"] = max_tokens
        return {key: value for key, value in kwargs.items() if key in accepted}

    def _greedy_forward_loop(self, input_ids: torch.Tensor, max_tokens: int) -> torch.Tensor:
        generated = input_ids
        for _ in range(max_tokens):
            outputs = self.model(generated)
            logits = _extract_logits(outputs)
            if logits.ndim != 3:
                raise RuntimeError(f"model logits must be rank 3 [batch, seq, vocab], got rank {logits.ndim}")
            next_token = logits[:, -1, :].argmax(dim=-1, keepdim=True)
            generated = torch.cat([generated, next_token.to(generated.device)], dim=1)
            if self.eos_token_id is not None and torch.all(next_token == self.eos_token_id):
                break
        return generated

    def _trim_special_tokens(self, token_ids: torch.Tensor) -> torch.Tensor:
        stop_ids = {token_id for token_id in (self.eos_token_id, self.pad_token_id) if token_id is not None}
        if not stop_ids or token_ids.numel() == 0:
            return token_ids
        flat = token_ids.reshape(-1)
        for index, token_id in enumerate(flat.tolist()):
            if token_id in stop_ids:
                return flat[:index]
        return flat

    def _decode(self, token_ids: torch.Tensor) -> str:
        values = token_ids.detach().cpu().tolist()
        if hasattr(self.tokenizer, "decode"):
            try:
                return self.tokenizer.decode(values, skip_special_tokens=True)
            except TypeError:
                return self.tokenizer.decode(values)
        if hasattr(self.tokenizer, "batch_decode"):
            try:
                return self.tokenizer.batch_decode([values], skip_special_tokens=True)[0]
            except TypeError:
                return self.tokenizer.batch_decode([values])[0]
        raise TypeError("tokenizer must provide decode() or batch_decode()")

    def _score_completion_logprobs(
        self,
        input_ids: torch.Tensor,
        completion_token_ids: torch.Tensor,
    ) -> tuple[float, ...]:
        if completion_token_ids.numel() == 0:
            return ()
        prompt_ids = input_ids.reshape(-1).to(device=self.device, dtype=torch.long)
        completion_ids = completion_token_ids.reshape(-1).to(device=self.device, dtype=torch.long)
        sequence = torch.cat([prompt_ids, completion_ids], dim=0)
        model_input = sequence[:-1].unsqueeze(0)
        targets = sequence[1:].unsqueeze(0)
        completion_start = prompt_ids.numel() - 1
        completion_end = completion_start + completion_ids.numel()
        outputs = self.model(model_input)
        logits = _extract_logits(outputs)
        if logits.ndim != 3:
            raise RuntimeError(f"model logits must be rank 3 [batch, seq, vocab], got rank {logits.ndim}")
        if logits.shape[:2] != model_input.shape:
            raise RuntimeError(
                f"model logits shape {tuple(logits.shape[:2])} must match input_ids shape {tuple(model_input.shape)}"
            )
        selected_targets = targets[:, completion_start:completion_end]
        if logits.shape[-1] <= int(selected_targets.max().item()):
            raise ValueError(
                f"model vocab size {logits.shape[-1]} cannot score token id {int(selected_targets.max().item())}"
            )
        selected_logits = logits[:, completion_start:completion_end, :]
        selected_logprobs = torch.log_softmax(selected_logits.float(), dim=-1)
        values = selected_logprobs.gather(dim=-1, index=selected_targets.unsqueeze(-1)).squeeze(0).squeeze(-1)
        return tuple(float(value) for value in values.detach().cpu().tolist())


def _tokenizer_attr(tokenizer: Any, name: str) -> int | None:
    value = getattr(tokenizer, name, None)
    return int(value) if value is not None else None


def _sequence_tensor(output: Any, device: torch.device) -> torch.Tensor:
    if isinstance(output, torch.Tensor):
        sequence = output
    elif hasattr(output, "sequences"):
        sequence = output.sequences
    elif isinstance(output, Mapping) and "sequences" in output:
        sequence = output["sequences"]
    elif isinstance(output, tuple) and output:
        sequence = output[0]
    else:
        raise RuntimeError("model.generate did not return a token sequence")

    if not isinstance(sequence, torch.Tensor):
        sequence = torch.as_tensor(sequence, dtype=torch.long)
    if sequence.ndim == 1:
        sequence = sequence.unsqueeze(0)
    if sequence.ndim != 2:
        raise RuntimeError(f"generated sequence must be rank 1 or 2, got rank {sequence.ndim}")
    return sequence.to(device=device, dtype=torch.long)


def _new_tokens(generated: torch.Tensor, input_ids: torch.Tensor, max_tokens: int) -> torch.Tensor:
    prompt_length = input_ids.shape[1]
    generated_prefix = generated[:, :prompt_length]
    prompt_prefix = input_ids.to(generated.device)
    if generated.shape[1] >= prompt_length and torch.equal(generated_prefix, prompt_prefix):
        new_token_ids = generated[:, prompt_length:]
    else:
        new_token_ids = generated
    return new_token_ids[:, :max_tokens].reshape(-1)


def _extract_logits(outputs: Any) -> torch.Tensor:
    if isinstance(outputs, torch.Tensor):
        return outputs
    if isinstance(outputs, Mapping) and "logits" in outputs:
        return outputs["logits"]
    if hasattr(outputs, "logits"):
        return outputs.logits
    if isinstance(outputs, tuple) and outputs:
        return outputs[0]
    raise RuntimeError("model forward did not return logits")


def _model_fingerprint(model: torch.nn.Module) -> str:
    digest = hashlib.sha256()
    digest.update(f"{type(model).__module__}.{type(model).__qualname__}".encode("utf-8"))
    parameter_count = sum(param.numel() for param in model.parameters())
    trainable_count = sum(param.numel() for param in model.parameters() if param.requires_grad)
    digest.update(str(parameter_count).encode("ascii"))
    digest.update(str(trainable_count).encode("ascii"))
    for name, tensor in sorted(model.state_dict().items()):
        if not torch.is_tensor(tensor):
            continue
        detached = tensor.detach().cpu().contiguous()
        digest.update(name.encode("utf-8"))
        digest.update(str(tuple(detached.shape)).encode("ascii"))
        digest.update(str(detached.dtype).encode("ascii"))
        digest.update(detached.reshape(-1).view(torch.uint8).numpy().tobytes())
    return (
        f"{type(model).__module__}.{type(model).__qualname__}:"
        f"params={parameter_count}:trainable={trainable_count}:sha256={digest.hexdigest()}"
    )


def _tokenizer_fingerprint(tokenizer: Any) -> str:
    size = None
    try:
        size = len(tokenizer)
    except TypeError:
        size = getattr(tokenizer, "vocab_size", None)
    return f"{type(tokenizer).__module__}.{type(tokenizer).__qualname__}:size={size}"


def _generation_config_hash(generation_kwargs: Mapping[str, Any]) -> str:
    payload = json.dumps(_json_safe_mapping(generation_kwargs), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _json_safe_mapping(value: Mapping[str, Any]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, item in value.items():
        if isinstance(item, (str, int, float, bool)) or item is None:
            result[str(key)] = item
        else:
            result[str(key)] = repr(item)
    return result
