"""The Spec 02 §2.4 identity gate (G-01) and the run manifest it binds to.

The gate compares a pretrained base model with the same model after the
record tokens were added and the embedding was grown (C-14), on a fixed probe
of base-tokenizer ids (so both models read the same input):

1. Old-token logits must be bit-identical: ``resized.logits[..., :V0]`` equals
   ``base.logits`` at every real probe position (``torch.equal``). The probe
   holds no new id, the old rows are copied, so any difference is a bug.
2. The probability mass the new tokens receive, at every real position:
   pass when mean <= 1e-3 and max <= 1e-2. When the mean rows fail, the new
   rows are scaled toward zero along ``scales`` until they pass; the chosen
   scale is recorded. No passing scale raises.
3. The shift of the old tokens' probabilities comes only from the softmax
   renormalization over the new rows: ``log p_resized = log p_base +
   log(1 - new_mass)`` for every old token, checked to ``renorm_atol`` with
   the softmax algebra in fp64 over the fp32 logits.

Run it on CPU in fp32 with a fixed thread count: a CPU logits hash depends on
the thread count (measured in Spec 01), and the gate's statement is exact
equality. ``scripts/smollm2_identity_gate.py`` runs it on the real model and
saves the step-zero artifact (step 5); the trainer refuses an
``hf_causal_lm`` run whose manifest does not match a passed report
(``check_gate_binding``).
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

import torch

__all__ = [
    "IdentityGateError",
    "IdentityGateThresholds",
    "build_run_manifest",
    "check_gate_binding",
    "probe_digest",
    "run_identity_gate",
]

DEFAULT_SCALES = (1.0, 0.5, 0.25, 0.125, 0.0625, 0.03125, 0.015625, 0.0)


class IdentityGateError(RuntimeError):
    """The gate failed; the message carries the measured numbers."""


@dataclass(frozen=True)
class IdentityGateThresholds:
    mean_mass_max: float = 1.0e-3
    max_mass_max: float = 1.0e-2
    renorm_atol: float = 1.0e-9


@dataclass
class _ScaleResult:
    scale: float
    positions: int = 0
    mass_sum: float = 0.0
    mass_max: float = 0.0
    old_logit_mismatches: int = 0
    old_logit_max_abs_diff: float = 0.0
    renorm_max_abs_dev: float = 0.0

    def summary(self, thresholds: IdentityGateThresholds) -> Dict[str, Any]:
        mean = self.mass_sum / self.positions if self.positions else float("nan")
        return {
            "scale": self.scale,
            "positions": self.positions,
            "new_token_mass_mean": mean,
            "new_token_mass_max": self.mass_max,
            "mass_pass": bool(mean <= thresholds.mean_mass_max and self.mass_max <= thresholds.max_mass_max),
            "old_logits_bit_identical": self.old_logit_mismatches == 0,
            "old_logit_mismatches": self.old_logit_mismatches,
            "old_logit_max_abs_diff": self.old_logit_max_abs_diff,
            "renorm_max_abs_dev": self.renorm_max_abs_dev,
            "renorm_pass": bool(self.renorm_max_abs_dev <= thresholds.renorm_atol),
        }


def probe_digest(probe_ids: Sequence[Sequence[int]]) -> str:
    """sha256 of the probe token ids (one line of ids per prompt)."""
    digest = hashlib.sha256()
    for ids in probe_ids:
        digest.update((",".join(str(int(i)) for i in ids) + "\n").encode("ascii"))
    return digest.hexdigest()


def _new_rows(model: Any, old_vocab: int) -> List[torch.Tensor]:
    """The weight tensors whose rows >= old_vocab are the new tokens (one if tied)."""
    embedding = model.get_input_embeddings().weight
    head = model.get_output_embeddings()
    tensors = [embedding]
    if head is not None and head.weight.data_ptr() != embedding.data_ptr():
        tensors.append(head.weight)
        if getattr(head, "bias", None) is not None:
            tensors.append(head.bias)
    return tensors


def _batches(probe_ids: Sequence[Sequence[int]], batch_size: int, pad_id: int):
    for start in range(0, len(probe_ids), batch_size):
        chunk = probe_ids[start:start + batch_size]
        width = max(len(ids) for ids in chunk)
        ids = torch.full((len(chunk), width), pad_id, dtype=torch.long)
        real = torch.zeros((len(chunk), width), dtype=torch.bool)
        for row, seq in enumerate(chunk):
            ids[row, :len(seq)] = torch.tensor(list(seq), dtype=torch.long)
            real[row, :len(seq)] = True
        yield ids, real


@torch.no_grad()
def _measure(base: Any, resized: Any, probe_ids, old_vocab: int, batch_size: int, pad_id: int,
             result: _ScaleResult, base_cache: List[torch.Tensor]) -> None:
    for index, (ids, real) in enumerate(_batches(probe_ids, batch_size, pad_id)):
        if index < len(base_cache):
            base_logits = base_cache[index]
        else:
            base_logits = base(input_ids=ids, use_cache=False).logits[real].float()
            base_cache.append(base_logits)
        logits = resized(input_ids=ids, use_cache=False).logits[real].float()
        old = logits[:, :old_vocab]
        equal = old == base_logits
        result.old_logit_mismatches += int((~equal).sum())
        result.old_logit_max_abs_diff = max(result.old_logit_max_abs_diff, float((old - base_logits).abs().max()))
        # The softmax algebra runs in fp64 on the fp32 logits: the question is
        # whether the old-token shift IS the renormalization, and an fp32
        # logsumexp over ~49k logits alone rounds at ~2e-5 (measured).
        logits64 = logits.double()
        log_z = torch.logsumexp(logits64, dim=-1)
        log_mass = torch.logsumexp(logits64[:, old_vocab:], dim=-1) - log_z
        mass = log_mass.exp()
        result.positions += int(mass.numel())
        result.mass_sum += float(mass.sum())
        result.mass_max = max(result.mass_max, float(mass.max()))
        # log(1 - mass) as the old tokens' own log share: no cancellation when
        # the new rows take almost all the mass (a failing scale).
        log_keep = torch.logsumexp(logits64[:, :old_vocab], dim=-1) - log_z
        expected = torch.log_softmax(base_logits.double(), dim=-1) + log_keep.unsqueeze(-1)
        actual = logits64[:, :old_vocab] - log_z.unsqueeze(-1)
        result.renorm_max_abs_dev = max(result.renorm_max_abs_dev, float((actual - expected).abs().max()))


def run_identity_gate(
    base: Any,
    resized: Any,
    probe_ids: Sequence[Sequence[int]],
    *,
    new_ids: Sequence[int],
    pad_id: int,
    thresholds: IdentityGateThresholds = IdentityGateThresholds(),
    scales: Sequence[float] = DEFAULT_SCALES,
    batch_size: int = 4,
) -> Dict[str, Any]:
    """Run G-01; returns the report, raises ``IdentityGateError`` on a failure.

    ``base`` and ``resized`` are HF causal LMs (eval mode, fp32, same device).
    ``resized`` must hold ``base``'s rows unchanged below ``V0 = base rows``
    and exactly ``new_ids = [V0, V0 + n)`` above; its new rows are the
    scale-1 init (the mean rows) and are rescaled in place to the chosen
    scale. Probe ids must all be below ``V0``.
    """
    old_vocab = int(base.get_input_embeddings().weight.shape[0])
    total = int(resized.get_input_embeddings().weight.shape[0])
    if list(new_ids) != list(range(old_vocab, total)):
        raise IdentityGateError(f"new ids {list(new_ids)} are not the grown rows [{old_vocab}, {total})")
    if not new_ids:
        raise IdentityGateError("the resized model has no new rows; there is nothing to gate")
    for tensor_base, tensor_new in zip(_new_rows(base, old_vocab), _new_rows(resized, old_vocab)):
        if not torch.equal(tensor_base, tensor_new[:old_vocab]):
            raise IdentityGateError("an existing embedding/head row changed in the resize")
    for ids in probe_ids:
        if not ids or max(ids) >= old_vocab or min(ids) < 0:
            raise IdentityGateError("a probe prompt is empty or holds an id outside the base vocabulary")
    if dict(base.named_parameters()).keys() != dict(resized.named_parameters()).keys():
        raise IdentityGateError("base and resized models have different parameter names")
    for name, tensor in resized.named_parameters():
        if tensor.dtype != torch.float32 or tensor.device.type != "cpu":
            raise IdentityGateError(f"{name} is {tensor.dtype} on {tensor.device}; the gate runs fp32 on CPU")

    init_rows = [t.detach()[old_vocab:].clone() for t in _new_rows(resized, old_vocab)]
    base_cache: List[torch.Tensor] = []
    tried: List[Dict[str, Any]] = []
    chosen: Optional[Dict[str, Any]] = None
    for scale in scales:
        with torch.no_grad():
            for tensor, rows in zip(_new_rows(resized, old_vocab), init_rows):
                tensor[old_vocab:] = rows * scale
        result = _ScaleResult(scale=float(scale))
        _measure(base, resized, probe_ids, old_vocab, batch_size, pad_id, result, base_cache)
        summary = result.summary(thresholds)
        tried.append(summary)
        if not summary["old_logits_bit_identical"]:
            raise IdentityGateError(
                f"old-token logits are not bit-identical at scale {scale}: "
                f"{summary['old_logit_mismatches']} mismatching logits, max |diff| "
                f"{summary['old_logit_max_abs_diff']:.3e}"
            )
        if not summary["renorm_pass"]:
            raise IdentityGateError(
                f"old-token probabilities moved by more than the renormalization at scale {scale}: "
                f"max deviation {summary['renorm_max_abs_dev']:.3e} > {thresholds.renorm_atol:.1e}"
            )
        if summary["mass_pass"]:
            chosen = summary
            break
    if chosen is None:
        raise IdentityGateError(
            "no new-row scale passes the probe-mass gate: "
            + "; ".join(
                f"scale {t['scale']}: mean {t['new_token_mass_mean']:.3e}, max {t['new_token_mass_max']:.3e}"
                for t in tried
            )
        )
    return {
        "gate": "G-01 (Spec 02 §2.4)",
        "passed": True,
        "thresholds": asdict(thresholds),
        "chosen_scale": chosen["scale"],
        "chosen": chosen,
        "tried": tried,
        "probe_prompts": len(probe_ids),
        "probe_tokens": sum(len(ids) for ids in probe_ids),
        "probe_sha256": probe_digest(probe_ids),
        "old_vocab_size": old_vocab,
        "new_ids": list(new_ids),
        "torch_threads": torch.get_num_threads(),
        "torch_version": torch.__version__,
        "dtype": "float32",
        "device": "cpu",
    }


def build_run_manifest(
    *,
    model_source: dict,
    tokenizer_source: dict,
    record_tokens: dict,
    resize: dict,
    trainable_parameters: int,
) -> dict:
    """§2.4 steps 1-3 in one record, cross-checked.

    ``record_tokens`` is ``core.record_format.record_token_manifest``;
    ``resize`` is ``vocab.embedding_resize.resize_token_embeddings_mean``'s
    facts. The token ids the tokenizer calls new must be exactly the rows the
    model grew, or this raises.
    """
    tokenizer_new = [t["id"] for t in record_tokens["tokens"] if t["new_row"]]
    if tokenizer_new != list(resize["new_ids"]):
        raise ValueError(
            f"tokenizer new-row ids {tokenizer_new} != model grown rows {resize['new_ids']}"
        )
    if int(record_tokens["vocab_size"]) != int(resize["new_rows"]):
        raise ValueError(
            f"tokenizer vocab {record_tokens['vocab_size']} != model rows {resize['new_rows']}"
        )
    if int(record_tokens["base_vocab_size"]) != int(resize["old_rows"]):
        raise ValueError(
            f"tokenizer base vocab {record_tokens['base_vocab_size']} != pretrained rows {resize['old_rows']}"
        )
    return {
        "source": {"model": model_source, "tokenizer": tokenizer_source},
        "record_tokens": record_tokens,
        "resize": dict(resize),
        "init_rule": (
            f"new rows = {resize['scale']} x mean of the {resize['old_rows']} pretrained rows "
            "(vocab.embedding_resize.resize_token_embeddings_mean)"
        ),
        "trainable_parameters": int(trainable_parameters),
        "frozen_parameters": 0,
    }


def _binding_view(manifest: dict) -> dict:
    model = manifest["source"]["model"]
    return {
        "model_id": model["id"],
        "model_revision": model["revision"],
        "config_sha256": model["config_sha256"],
        "safetensors_sha256": model["safetensors_sha256"],
        "tokenizer_sha256": manifest["source"]["tokenizer"]["sha256"],
        "record_token_ids": [(t["token"], t["id"]) for t in manifest["record_tokens"]["tokens"]],
        "eos_id": manifest["record_tokens"]["eos"]["id"],
        "new_ids": list(manifest["resize"]["new_ids"]),
        "scale": float(manifest["resize"]["scale"]),
    }


def check_gate_binding(report_path: Path, manifest: dict) -> dict:
    """The gate report of this exact start point, or raise.

    The report (written by ``scripts/smollm2_identity_gate.py``) must say
    passed and its manifest must match this run's: model id, revision,
    config and safetensors digests, tokenizer digest, record token ids, EOS
    id, grown rows and the new-row scale. Returns the report.
    """
    report_path = Path(report_path)
    if not report_path.is_file():
        raise FileNotFoundError(
            f"identity gate report {report_path} does not exist; run scripts/smollm2_identity_gate.py first"
        )
    report = json.loads(report_path.read_text(encoding="utf-8"))
    gate = report.get("identity_gate") or {}
    if gate.get("passed") is not True:
        raise IdentityGateError(f"{report_path}: the identity gate did not pass")
    ours, theirs = _binding_view(manifest), _binding_view(report["manifest"])
    if theirs["scale"] != float(gate["chosen_scale"]):
        raise IdentityGateError(f"{report_path}: manifest scale {theirs['scale']} != chosen scale {gate['chosen_scale']}")
    diff = sorted(key for key in ours if _jsonable(ours[key]) != _jsonable(theirs[key]))
    if diff:
        raise IdentityGateError(
            f"{report_path} gated a different start point; mismatched: "
            + ", ".join(f"{key} (run {ours[key]!r} vs report {theirs[key]!r})" for key in diff)
        )
    return report


def _jsonable(value: Any) -> Any:
    """Tuples become lists, as they do after a JSON round trip."""
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if isinstance(value, dict):
        return {k: _jsonable(v) for k, v in value.items()}
    return value
