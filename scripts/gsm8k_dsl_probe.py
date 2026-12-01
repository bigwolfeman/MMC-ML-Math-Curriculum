"""DSL-native GSM8K probe — tests whether the model does better on GSM8K when prompted in ITS
OWN trace format (question + <|S|> scratchpad trigger) vs the English few-shot we used before.

This is the empirical test of the hypothesis "the model wants to solve math with its reasoning
traces; English-CoT prompting suppresses that." We prompt `{question}\n<|S|>`, greedy-decode the
native trace through `<|A|> N <|/A|>`, extract N, compare to gold. Prints full decoded traces so
we can SEE whether the model (a) engages its DSL solver and (b) parses the word-problem narrative.

NOT a benchmark harness — a diagnostic. Run small on CPU during a GPU-busy window:
  OLYMPIAD_REPO=... PYTHONPATH=<MORPH> python scripts/gsm8k_dsl_probe.py \
    --ckpt <ck> --config scripts/eval_configs/d512_math_seed.py --limit 20 --device cpu --no-bf16
"""
from __future__ import annotations
import argparse, os, re, sys
import torch

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
from eval_math_checkpoint import load_config_module, load_checkpoint, _forward_logits, resolve_answer_ids

_NUM_RE = re.compile(r"-?\d[\d,]*(?:\.\d+)?")


def _canon(s):
    s = s.replace(",", "").replace("$", "").strip()
    try:
        f = float(s)
        return str(int(f)) if f == int(f) else repr(f)
    except ValueError:
        return s


def _gold(ans):
    return _canon(_NUM_RE.search(ans.split("####")[-1]).group(0)) if "####" in ans else None


@torch.no_grad()
def _gen(model, ids, device, a_close, eos_id, max_new, max_seq, use_bf16):
    seq = torch.tensor([ids], dtype=torch.long, device=device)
    ac = torch.amp.autocast("cuda", dtype=torch.bfloat16, enabled=(use_bf16 and device.type == "cuda"))
    out = []
    for _ in range(min(max_new, max_seq - len(ids))):
        with ac:
            logits = _forward_logits(model, seq)
        nxt = int(logits[0, -1, :].float().argmax().item())
        out.append(nxt)
        if nxt == a_close or (eos_id is not None and nxt == eos_id):
            break
        seq = torch.cat([seq, torch.tensor([[nxt]], dtype=torch.long, device=device)], dim=1)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ckpt", required=True)
    p.add_argument("--config", required=True)
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--device", default="cpu")
    p.add_argument("--max-new-tokens", type=int, default=96)
    p.add_argument("--tokenizer", default="bigcode/starcoder2-15b")
    p.add_argument("--no-bf16", action="store_true")
    p.add_argument("--show", type=int, default=8, help="print full traces for the first N")
    args = p.parse_args()

    from morph.model.transformer import MORPHTransformer
    from olympiad_data.vocab import build_augmented_tokenizer
    from datasets import load_dataset

    device = torch.device(args.device)
    cfg = load_config_module(args.config)
    config = cfg.target_config()
    model = MORPHTransformer(config)
    if hasattr(cfg, "apply_quant"):
        cfg.apply_quant(model)
    load_checkpoint(args.ckpt, model)
    model.to(device).eval()

    tok, _ = build_augmented_tokenizer(tokenizer_name=args.tokenizer, format_mode="structured", verbose=False)
    a_open, a_close, eos_id = resolve_answer_ids(tok)
    s_open = tok.encode("<|S|>")  # scratchpad trigger the model was trained to continue from
    print(f"[*] <|S|> ids={s_open} <|A|>={a_open} <|/A|>={a_close} eos={eos_id}")

    ds = load_dataset("gsm8k", "main", split="test")
    ds = ds.select(range(min(args.limit, len(ds))))
    use_bf16 = not args.no_bf16

    correct = parsed = engaged = 0
    for i, ex in enumerate(ds):
        gold = _gold(ex["answer"])
        # native mode: question then newline then the scratchpad-open token
        prompt = tok.encode(ex["question"] + "\n") + s_open
        prompt = prompt[: config.max_seq_len - args.max_new_tokens]
        gen = _gen(model, prompt, device, a_close, eos_id, args.max_new_tokens,
                   config.max_seq_len, use_bf16)
        full = tok.decode(gen)
        # answer between <|A|> and end
        ans_txt = ""
        if a_open in gen:
            k = gen.index(a_open)
            ans_txt = tok.decode(gen[k + 1:])
        m = _NUM_RE.search(ans_txt) or (_NUM_RE.findall(full) or [None])[-1:]
        pred = _canon(m.group(0)) if hasattr(m, "group") else (_canon(m[0]) if m and m[0] else None)
        engaged_dsl = ("<|0|>" in full or "<|1|>" in full or "<|S|>" in full or a_open in gen)
        if engaged_dsl:
            engaged += 1
        if pred is not None:
            parsed += 1
            if pred == gold:
                correct += 1
        if i < args.show:
            print("=" * 72)
            print("Q:", ex["question"][:200])
            print("GEN:", full[:400])
            print(f"pred={pred} gold={gold} engaged_dsl={engaged_dsl}")
    n = len(ds)
    print("\n" + "=" * 72)
    print(f"DSL-native probe: n={n} correct={correct} ({100*correct/n:.1f}%) "
          f"parsed={parsed} dsl_engaged={engaged} ({100*engaged/n:.0f}%)")


if __name__ == "__main__":
    main()
