#!/usr/bin/env python3
"""Run the Spec 02 §2.4 identity gate (G-01) and save the step-zero artifact.

Steps (§2.4):
1. Resolve the model and tokenizer from the LOCAL HF cache (nothing is
   downloaded) and digest them: model id, revision, config.json,
   *.safetensors, tokenizer files.
2. Add the record tokens (``data.record_format``, think_boxed) and grow the
   embedding through the same factory the trainer uses (``hf_causal_lm``).
3. New rows start at the mean of the pretrained rows; measure the new-token
   probability mass on the frozen 256-prompt probe (mean <= 1e-3, max <=
   1e-2) and scale the rows toward zero until it passes.
4. Old-token logits must be bit-identical to the base model's; the old-token
   probability shift must be the softmax renormalization alone.
5. Save the resized model, the tokenizer and the report with the manifest.

CPU, fp32, a fixed thread count (a CPU logits hash depends on it). Exit code
0 only when the gate passed; any failure raises with the numbers.

The trainer reads the report through ``model.identity_gate_report`` and
refuses a run whose start point differs from the gated one.

Usage:
    CUDA_VISIBLE_DEVICES="" HF_HUB_OFFLINE=1 ./.venv/bin/python scripts/smollm2_identity_gate.py \\
        --model-id HuggingFaceTB/SmolLM2-135M --revision <40-hex commit> \\
        --out-dir checkpoints/smollm2_135m_step_zero
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--model-id", required=True, help="hub id (resolved from the local cache) or a local directory")
    parser.add_argument("--revision", default=None, help="40-hex commit hash; required for a hub id")
    parser.add_argument("--tokenizer", default="HuggingFaceTB/SmolLM2-135M")
    parser.add_argument("--probe", type=Path, default=REPO_ROOT / "data/identity_gate/probe_v1.jsonl")
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--attn-implementation", default="sdpa")
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()

    if os.environ.get("CUDA_VISIBLE_DEVICES", None) != "":
        raise SystemExit('run with CUDA_VISIBLE_DEVICES="": the gate is a CPU fp32 measurement')
    import torch

    torch.set_num_threads(args.threads)
    from transformers import AutoTokenizer

    from models.hf_causal_lm.identity_gate import build_run_manifest, run_identity_gate
    from models.hf_causal_lm.source_manifest import (
        file_sha256,
        model_source_manifest,
        resolve_source,
        tokenizer_source_manifest,
    )
    from models.hf_causal_lm.wrapper import create_hf_causal_lm, load_pretrained_causal_lm
    from olympiad_data.core.record_format import MODE_THINK_BOXED, RecordFormatConfig, record_token_manifest
    from olympiad_data.vocab import build_augmented_tokenizer

    started = time.time()
    record_format = RecordFormatConfig(mode=MODE_THINK_BOXED)
    tokenizer, formatter = build_augmented_tokenizer(
        tokenizer_name=args.tokenizer, record_format=record_format, local_files_only=True
    )
    base_tokenizer = AutoTokenizer.from_pretrained(args.tokenizer, local_files_only=True)
    rows = [json.loads(line) for line in args.probe.read_text(encoding="utf-8").splitlines() if line.strip()]
    probe_ids = [base_tokenizer(row["text"], add_special_tokens=True)["input_ids"] for row in rows]

    wrapper = create_hf_causal_lm(
        len(tokenizer), "cpu", hf_model_id=args.model_id, hf_revision=args.revision,
        new_row_scale=1.0, attn_implementation=args.attn_implementation,
    ).eval()
    source = resolve_source(args.model_id, args.revision, require_pinned=True)
    base = load_pretrained_causal_lm(source, attn_implementation=args.attn_implementation)
    if model_source_manifest(source) != wrapper.source_manifest:
        raise RuntimeError("the base and the resized model were loaded from different files")
    tokenizer_source = tokenizer_source_manifest(resolve_source(args.tokenizer, None, require_pinned=False))
    record_tokens = record_token_manifest(tokenizer, formatter.record_format)

    report = run_identity_gate(
        base, wrapper.hf_model, probe_ids,
        new_ids=wrapper.resize["new_ids"],
        pad_id=int(base_tokenizer.eos_token_id),
        batch_size=args.batch_size,
    )
    resize = {**wrapper.resize, "scale": report["chosen_scale"]}
    manifest = build_run_manifest(
        model_source=wrapper.source_manifest,
        tokenizer_source=tokenizer_source,
        record_tokens=record_tokens,
        resize=resize,
        trainable_parameters=sum(p.numel() for p in wrapper.hf_model.parameters() if p.requires_grad),
    )

    out = args.out_dir
    (out / "model").mkdir(parents=True, exist_ok=True)
    wrapper.hf_model.save_pretrained(out / "model", safe_serialization=True)
    tokenizer.save_pretrained(out / "tokenizer")
    step_zero = {name.name: file_sha256(name) for name in sorted((out / "model").glob("*.safetensors"))}
    document = {
        "manifest": manifest,
        "identity_gate": report,
        "probe": {"path": str(args.probe), "file_sha256": file_sha256(args.probe), "prompts": len(rows)},
        "step_zero": {"model_dir": str(out / "model"), "safetensors_sha256": step_zero,
                      "tokenizer_dir": str(out / "tokenizer")},
        "seconds": round(time.time() - started, 1),
    }
    path = out / "identity_gate_report.json"
    path.write_text(json.dumps(document, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    chosen = report["chosen"]
    print(f"G-01 PASSED for {args.model_id}@{manifest['source']['model']['revision']}")
    print(f"  probe: {report['probe_prompts']} prompts, {chosen['positions']} positions, threads {report['torch_threads']}")
    print(f"  old-token logits bit-identical: {chosen['old_logits_bit_identical']} "
          f"(mismatches {chosen['old_logit_mismatches']}, max |diff| {chosen['old_logit_max_abs_diff']:.3e})")
    print(f"  new-token mass: mean {chosen['new_token_mass_mean']:.3e}, max {chosen['new_token_mass_max']:.3e} "
          f"at scale {report['chosen_scale']}")
    print(f"  renormalization max deviation: {chosen['renorm_max_abs_dev']:.3e}")
    print(f"  new ids: {report['new_ids']}; report {path}; {document['seconds']} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
