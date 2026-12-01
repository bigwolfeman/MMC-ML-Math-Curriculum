#!/usr/bin/env python
"""Load a MORPH seed checkpoint and hash its weights and its logits.

Two modes.

``--make-bundle``
    Read a training checkpoint and write a probe bundle: the generator state
    dict plus the recorded model config, and nothing else. The bundle holds no
    pickled trainer class, so it loads with ``weights_only=True`` and stays
    loadable no matter what happens to the trainer module. Build the bundle
    once, before the code change.

``--bundle``
    Rebuild the model through ``ModelRegistry``, load the bundle's weights with
    ``strict=True``, run a fixed forward pass, and hash the logits. Run it
    before the change and after, on the same device, then diff with
    ``compare_manifests.py``.

``--checkpoint ... --via {trainer,rl_adapter}``
    The same fixed forward pass, but with the weights arriving through a REAL
    production loader instead of the bundle: either
    ``TeacherForcingTrainer.load_checkpoint`` or the RL stack's
    ``model_adapter``. The bundle mode proves the model builds and runs the
    same; this mode proves the loader the training script actually calls hands
    it the same weights. The logits hash is directly comparable to a bundle run
    on the same device.

Device note, measured: the CPU path is pinned to one intra-op thread because its
logits hash changes with the thread count. On GPU this model routes through Triton kernels, whose
numerics are not guaranteed identical across architectures. CPU always takes
the pure PyTorch reference path. So a bit-exact comparison is valid
same-device only; an sm_86 result is not comparable to an sm_120 result.

Usage:
    ./.venv/bin/python scripts/equivalence/model_probe.py \\
        --make-bundle checkpoints/<run>/final_step_N.pt --out probe_bundle.pt
    ./.venv/bin/python scripts/equivalence/model_probe.py \\
        --bundle probe_bundle.pt --device cpu --out probe-before.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import torch

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

BATCH, SEQ = 2, 64


def sha256_tensor(tensor: torch.Tensor) -> str:
    array = tensor.detach().cpu().contiguous()
    return hashlib.sha256(memoryview(array.numpy()).tobytes()).hexdigest()


def sha256_state_dict(state_dict: dict[str, torch.Tensor]) -> str:
    """Order-independent only in the sense that we sort; content-exact."""
    hasher = hashlib.sha256()
    for key in sorted(state_dict):
        hasher.update(key.encode())
        value = state_dict[key]
        hasher.update(str(tuple(value.shape)).encode())
        hasher.update(str(value.dtype).encode())
        hasher.update(sha256_tensor(value).encode())
    return hasher.hexdigest()


def make_bundle(checkpoint_path: Path, out_path: Path) -> int:
    """Strip a training checkpoint down to weights plus model config.

    weights_only=False is required here because the source checkpoint pickles
    the trainer config class. That is exactly the coupling the bundle removes:
    after this runs, nothing downstream needs that class to be importable.
    """
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
    state_dict = {k: v.clone() for k, v in checkpoint["generator_state_dict"].items()}
    model_cfg = dict(checkpoint["resolved_training_config"]["model"])

    bundle = {
        "state_dict": state_dict,
        "model_cfg": model_cfg,
        "global_step": int(checkpoint["global_step"]),
        "source": str(checkpoint_path),
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(bundle, out_path)

    print(f"source: {checkpoint_path}")
    print(f"global_step: {bundle['global_step']}")
    print(f"tensors: {len(state_dict)}")
    print(f"params: {sum(v.numel() for v in state_dict.values()):,}")
    print(f"state_dict_sha256: {sha256_state_dict(state_dict)}")
    print(f"written: {out_path} ({out_path.stat().st_size:,} bytes)")
    return 0


def run_probe(bundle_path: Path, device: str, out_path: Path | None, label: str) -> int:
    torch.manual_seed(0)
    torch.use_deterministic_algorithms(True, warn_only=True)

    bundle = torch.load(bundle_path, map_location="cpu", weights_only=True)
    state_dict: dict[str, torch.Tensor] = bundle["state_dict"]
    model_cfg: dict[str, Any] = bundle["model_cfg"]

    return _forward_and_record(
        state_dict, model_cfg, int(bundle["global_step"]), device, out_path, label,
        source=str(bundle_path),
    )


def _forward_and_record(
    state_dict: dict[str, torch.Tensor],
    model_cfg: dict[str, Any],
    global_step: int,
    device: str,
    out_path: Path | None,
    label: str,
    source: str,
) -> int:
    torch.manual_seed(0)
    torch.use_deterministic_algorithms(True, warn_only=True)
    # MEASURED: the CPU reference path's logits hash is a function of the intra-op
    # thread count -- 1, 2 and 4 threads give three different hashes, differing in
    # the last ULP, because the reduction order changes. Pin it, or a "before" run
    # on an idle box and an "after" run on a busy one disagree for no reason.
    torch.set_num_threads(1)

    from models import ModelRegistry

    kwargs = {k: v for k, v in model_cfg.items() if k not in ("name", "vocab_size")}
    model = ModelRegistry.create(
        "morph_seed", vocab_size=model_cfg["vocab_size"], device=device, **kwargs
    )
    result = model.load_state_dict(state_dict, strict=True)
    if result.missing_keys or result.unexpected_keys:
        raise SystemExit(
            f"strict load reported missing={result.missing_keys} "
            f"unexpected={result.unexpected_keys}"
        )

    model.eval()
    for parameter in model.parameters():
        parameter.requires_grad_(False)

    vocab_size = int(model_cfg["vocab_size"])
    ids = (torch.arange(BATCH * SEQ, dtype=torch.long) % vocab_size).reshape(BATCH, SEQ)
    ids = ids.to(device)

    with torch.no_grad():
        output = model(ids)
    logits = output["logits"] if isinstance(output, dict) else output

    logits_bytes = logits.float().cpu().numpy().tobytes()
    record = {
        "schema": "olympiad-equivalence/probe/1",
        "label": label,
        "bundle": source,
        "device": device,
        "torch_version": torch.__version__,
        "cuda_device_name": (
            torch.cuda.get_device_name(0) if device.startswith("cuda") else None
        ),
        "global_step": global_step,
        "tensor_count": len(state_dict),
        "param_count": int(sum(v.numel() for v in state_dict.values())),
        "state_dict_sha256": sha256_state_dict(state_dict),
        "model_cfg_sha256": hashlib.sha256(
            json.dumps(model_cfg, sort_keys=True, default=repr).encode()
        ).hexdigest(),
        "logits_shape": list(logits.shape),
        "logits_dtype": str(logits.dtype),
        "logits_sha256": hashlib.sha256(logits_bytes).hexdigest(),
        "logits_first8": [repr(v) for v in logits.flatten()[:8].tolist()],
    }

    for key, value in record.items():
        print(f"{key}: {value}")
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(record, indent=1, sort_keys=True))
        print(f"written: {out_path}")
    return 0


def _load_state_dict_via(checkpoint_path: Path, via: str, model_cfg: dict[str, Any], device: str):
    """Return (state_dict, global_step) as the named production loader yields it."""
    if via == "rl_adapter":
        from olympiad_data.rl.model_adapter import _torch_load_checkpoint, _extract_state_dict

        checkpoint = _torch_load_checkpoint(checkpoint_path)
        state_dict = dict(_extract_state_dict(checkpoint, state_key="generator_state_dict"))
        return state_dict, int(checkpoint["global_step"])

    if via != "trainer":
        raise SystemExit(f"unknown --via: {via!r}")

    # The trainer loads in place, so build a throwaway model, let
    # load_checkpoint fill it, and read the weights back out.
    import torch as _torch
    from models import ModelRegistry
    from olympiad_data.training.teacher_forcing import (
        TeacherForcingConfig,
        TeacherForcingTrainer,
    )

    kwargs = {k: v for k, v in model_cfg.items() if k not in ("name", "vocab_size")}
    scratch = ModelRegistry.create(
        "morph_seed", vocab_size=model_cfg["vocab_size"], device=device, **kwargs
    )
    trainer = TeacherForcingTrainer(
        config=TeacherForcingConfig(enabled=False),
        generator=scratch,
        gen_optimizer=_torch.optim.AdamW(scratch.parameters()),
    )
    trainer.load_checkpoint(str(checkpoint_path), load_optimizer=False)
    state_dict = {k: v.detach().cpu().clone() for k, v in scratch.state_dict().items()}
    return state_dict, int(trainer.global_step)


def probe_checkpoint(
    checkpoint_path: Path, via: str, bundle_path: Path | None, device: str,
    out_path: Path | None, label: str,
) -> int:
    """Run the fixed probe with weights pulled through a production loader.

    The model config comes from the reference bundle when one is given, so the
    model under test is built exactly as the bundle run built it and only the
    weight path differs. Without a bundle it comes from the checkpoint's own
    ``resolved_training_config``; the record's ``model_cfg_sha256`` is what
    proves the two agree, and the comparator checks it.
    """
    if bundle_path is not None:
        reference = torch.load(bundle_path, map_location="cpu", weights_only=True)
        model_cfg: dict[str, Any] = reference["model_cfg"]
    else:
        from olympiad_data.training.teacher_forcing import TeacherForcingConfig

        torch.serialization.add_safe_globals([TeacherForcingConfig])
        head = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
        model_cfg = dict(head["resolved_training_config"]["model"])

    state_dict, global_step = _load_state_dict_via(checkpoint_path, via, model_cfg, device)
    return _forward_and_record(
        state_dict, model_cfg, global_step, device, out_path, label,
        source=f"{checkpoint_path} via {via}",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--make-bundle", type=Path, help="source checkpoint path")
    parser.add_argument("--bundle", type=Path, help="probe bundle path")
    parser.add_argument(
        "--checkpoint", type=Path,
        help="training checkpoint to probe through a production loader "
             "(needs --bundle for the model config and --via)",
    )
    parser.add_argument("--via", choices=("trainer", "rl_adapter"))
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--label", default="")
    args = parser.parse_args()

    if args.make_bundle:
        if args.out is None:
            parser.error("--make-bundle needs --out")
        return make_bundle(args.make_bundle, args.out)
    if args.checkpoint:
        if args.via is None:
            parser.error("--checkpoint needs --via")
        return probe_checkpoint(
            args.checkpoint, args.via, args.bundle, args.device, args.out, args.label
        )
    if args.bundle:
        return run_probe(args.bundle, args.device, args.out, args.label)
    parser.error("pass --make-bundle or --bundle")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
