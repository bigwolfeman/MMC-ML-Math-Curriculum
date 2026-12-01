"""Diagnostic: load a checkpoint and inference it on diverse prompts to see actual behavior.
Prints load_checkpoint remap stats (catches save/load round-trip bugs) and, for each prompt,
the raw first generated token ids (catches immediate-eos) + decoded text (specials kept).
"""
from __future__ import annotations
import argparse, os, sys
import torch
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
from eval_math_checkpoint import load_config_module, load_checkpoint, resolve_answer_ids

PROMPTS = [
    ("SEEN-train", "Natalia sold clips to 48 friends in April, and half as many in May. How many clips did she sell altogether?"),
    ("trivial-arith", "Determine $8 + 1$?"),
    ("trivial-arith2", "Compute $7 + 4$?"),
    ("unseen-gsm8k", "James writes a 3-page letter to 2 different friends twice a week. How many pages does he write a year?"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--max-new", type=int, default=80)
    ap.add_argument("--tokenizer", default="bigcode/starcoder2-15b")
    args = ap.parse_args()
    from morph.model.transformer import MORPHTransformer
    from olympiad_data.vocab import build_augmented_tokenizer
    dev = torch.device(args.device)
    cfg = load_config_module(args.config); config = cfg.target_config()
    model = MORPHTransformer(config)
    if hasattr(cfg, "apply_quant"):
        cfg.apply_quant(model)
    print(">>> LOAD REPORT:")
    rep = load_checkpoint(args.ckpt, model)
    print("    ", rep)
    model.to(dev).eval()
    tok, _ = build_augmented_tokenizer(tokenizer_name=args.tokenizer, format_mode="structured", verbose=False)
    a_open, a_close, eos_id = resolve_answer_ids(tok)
    s_open = tok.encode("<|S|>")
    for tag, q in PROMPTS:
        pids = tok.encode(q + "\n") + s_open
        seq = torch.tensor([pids], dtype=torch.long, device=dev)
        gen = []
        with torch.no_grad():
            for _ in range(args.max_new):
                logits = model(seq, labels=None, bag_size=0)["logits"][0, -1, :].float()
                nxt = int(logits.argmax().item())
                gen.append(nxt)
                if nxt == a_close or nxt == eos_id:
                    break
                seq = torch.cat([seq, torch.tensor([[nxt]], dtype=torch.long, device=dev)], dim=1)
        text = tok.decode(gen, skip_special_tokens=False)
        print(f"\n=== {tag} ===")
        print(f"first gen ids: {gen[:12]}  (eos_id={eos_id}, a_close={a_close})  n_gen={len(gen)}")
        print(f"decoded: {text[:300]!r}")


if __name__ == "__main__":
    main()
