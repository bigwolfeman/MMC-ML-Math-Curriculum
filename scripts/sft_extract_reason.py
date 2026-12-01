"""Tiny response-masked SFT on the ~100 extract-then-reason DSL samples. Teaches the model to
read a GSM8K narrative, `given:` the quantities, and solve in its native trace — the skill the
base-rate probe showed is missing (100% DSL-engaged, ~0.3% correct).

Builds the model with the SAME quant stack as the checkpoint (eval config's target_config +
apply_quant), loads the pretrain ckpt, then full fine-tunes with AdamW at a low LR. Loss is
masked on the prompt (`question\n<|S|>`), supervised on the completion (trace + <|A|>ans<|/A|>
+ eos). Saves a MORPH-native ckpt for re-probing.

Run on the 3070:
  cd ~/Olympiad && PYTHONPATH=~/MORPH:~/Olympiad/src HF_HUB_OFFLINE=1 ~/morph-venv/bin/python \
    scripts/sft_extract_reason.py --ckpt ~/ckpts/prepretrain-math-d512/step_46000.pt \
      --config scripts/eval_configs/d512_math_seed.py --data data/sft/extract_reason_100.jsonl \
      --out ~/ckpts/sft-extract-reason --epochs 8 --lr 1e-4
"""
from __future__ import annotations
import argparse, json, math, os, random, sys
import torch

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
from eval_math_checkpoint import load_config_module, load_checkpoint


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--epochs", type=int, default=8)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--weight-decay", type=float, default=0.0)
    ap.add_argument("--grad-clip", type=float, default=1.0)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--tokenizer", default="bigcode/starcoder2-15b")
    ap.add_argument("--seed", type=int, default=1234)
    args = ap.parse_args()

    from morph.model.transformer import MORPHTransformer
    from olympiad_data.vocab import build_augmented_tokenizer

    device = torch.device(args.device)
    cfg = load_config_module(args.config)
    config = cfg.target_config()
    model = MORPHTransformer(config)
    if hasattr(cfg, "apply_quant"):
        cfg.apply_quant(model)
    load_checkpoint(args.ckpt, model)
    model.to(device).train()

    tok, _ = build_augmented_tokenizer(tokenizer_name=args.tokenizer, format_mode="structured", verbose=False)
    eos_id = tok.eos_token_id if tok.eos_token_id is not None else 0

    rows = [json.loads(l) for l in open(args.data)]
    examples = []
    for r in rows:
        p = tok.encode(r["prompt"])
        c = tok.encode(r["completion"]) + [eos_id]
        full = p + c
        # MORPH's CE does NOT shift internally (F.cross_entropy(logits[i], labels[i])) — it
        # expects PRE-SHIFTED labels (labels[i] = token at position i+1). So input = full[:-1],
        # labels = full[1:], and mask the prompt-internal positions (0..len(p)-2). Position
        # len(p)-1 (last prompt token) is the first SUPERVISED one — it predicts c[0].
        input_ids = full[:-1]
        labels = list(full[1:])
        for i in range(len(p) - 1):
            labels[i] = -100
        if len(input_ids) > config.max_seq_len:
            continue
        examples.append((input_ids, labels))
    print(f"[sft-er] {len(examples)} examples, eos={eos_id}, "
          f"lr={args.lr} epochs={args.epochs} device={device}", flush=True)

    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=args.weight_decay,
                            betas=(0.9, 0.95))
    rng = random.Random(args.seed)
    total_steps = args.epochs * len(examples)
    warmup = max(1, int(0.05 * total_steps))
    step = 0
    for ep in range(args.epochs):
        order = list(range(len(examples)))
        rng.shuffle(order)
        run = 0.0
        for idx in order:
            ids, labels = examples[idx]
            x = torch.tensor([ids], dtype=torch.long, device=device)
            y = torch.tensor([labels], dtype=torch.long, device=device)
            lr = args.lr * min(1.0, (step + 1) / warmup)     # linear warmup then flat
            for g in opt.param_groups:
                g["lr"] = lr
            with torch.autocast("cuda", dtype=torch.bfloat16, enabled=(device.type == "cuda")):
                out = model(x, labels=y, bag_size=0)
            loss = out["loss"]
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), args.grad_clip)
            opt.step()
            opt.zero_grad(set_to_none=True)
            lv = loss.item()
            if not math.isfinite(lv):
                raise RuntimeError(f"non-finite loss at step {step}")
            run += lv
            step += 1
        print(f"[sft-er] epoch {ep+1}/{args.epochs}  mean_loss={run/len(order):.4f}  "
              f"lr={lr:.2e}  step={step}", flush=True)

    os.makedirs(args.out, exist_ok=True)
    out_path = os.path.join(args.out, f"step_{step}.pt")
    torch.save({"model": model.state_dict(), "step": step,
                "sft": "extract_reason", "lr": args.lr, "epochs": args.epochs}, out_path)
    print(f"[sft-er] DONE {step} steps -> {out_path}", flush=True)


if __name__ == "__main__":
    main()
