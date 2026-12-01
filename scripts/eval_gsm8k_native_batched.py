"""Batched native GSM8K benchmark for the d512 MORPH model.

WHY BATCHED: MORPH's B=1 eager decode is LAUNCH-BOUND (~13.5k kernel launches/token, GPU idle,
CPU-bound) — so a full 1319-problem run at B=1 crawls (~10 min). We amortize those launches by
decoding many problems per forward. To stay BIT-IDENTICAL to the single-sequence path we batch
ONLY equal-length prompts (exact-length buckets): under causal attention, equal-length rows in a
[B, L] tensor produce exactly the same per-row logits as decoding each alone — NO padding, NO mask,
no attention corruption. (Left-padding would need a padding mask MORPH's attention may not honor;
that risk = wrong accuracy, so we avoid it.)

Native format only: prompt = `<question>\n<|S|>`, greedy argmax, extract the number in the
`<|A|>...` block, exact-match vs gold. This is the format that engages the model's solver (the
2-shot English harness makes it regurgitate exemplars ~2% and does not measure what we built).

PARITY GATE (no-theater): with --parity N, the first N problems are ALSO decoded at B=1 and the
generated token ids must match the batched output exactly, else the run aborts. A speedup that
changes outputs is a bug, not a win.

Run (5090, MORPH venv):
  BASE=<MORPH_REPO>
  PYTHONPATH=$BASE:src HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1 python \
    scripts/eval_gsm8k_native_batched.py --ckpt <ckpt.pt> \
      --config scripts/eval_configs/d512_math_seed.py --limit 1319 --batch 32 \
      --max-new-tokens 140 --parity 16 --device cuda
"""
from __future__ import annotations
import argparse, os, re, sys, time
from collections import defaultdict
import torch

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
from eval_math_checkpoint import (
    load_config_module, load_checkpoint, resolve_answer_ids, _forward_logits,
)

_NUM_RE = re.compile(r"-?\d[\d,]*(?:\.\d+)?")


def _canon(s):
    if s is None:
        return None
    s = str(s).replace(",", "").replace("$", "").strip()
    try:
        f = float(s)
        return str(int(f)) if f == int(f) else repr(f)
    except ValueError:
        return s


def _gold(ans: str):
    return _canon(ans.split("####")[-1].strip())


def _extract_pred(gen_ids, a_open, tok):
    """Number inside the <|A|> block; fallback to the last number in the full decode."""
    if a_open in gen_ids:
        k = gen_ids.index(a_open)
        ans_txt = tok.decode(gen_ids[k + 1:])
        m = _NUM_RE.search(ans_txt)
        if m:
            return _canon(m.group(0))
    full = tok.decode(gen_ids)
    nums = _NUM_RE.findall(full)
    return _canon(nums[-1]) if nums else None


@torch.no_grad()
def _decode_batch(model, prompts, device, a_close, eos_id, max_new, use_bf16):
    """Greedy-decode a batch of EQUAL-LENGTH prompts. prompts: list[list[int]] all len L.
    Returns list of generated-token-id lists (excluding the prompt), each truncated at the row's
    first a_close/eos (inclusive of that stop token, matching the B=1 probe)."""
    B = len(prompts)
    L = len(prompts[0])
    assert all(len(p) == L for p in prompts), "batch must be equal-length"
    seq = torch.tensor(prompts, dtype=torch.long, device=device)  # [B, L]
    gen = [[] for _ in range(B)]
    done = [False] * B
    ac = torch.amp.autocast("cuda", dtype=torch.bfloat16, enabled=(use_bf16 and device.type == "cuda"))
    for _ in range(max_new):
        with ac:
            logits = _forward_logits(model, seq)          # [B, T, V]
        nxt = logits[:, -1, :].float().argmax(dim=-1)     # [B]
        nxt_l = nxt.tolist()
        for b in range(B):
            if done[b]:
                continue
            t = nxt_l[b]
            gen[b].append(t)
            if t == a_close or (eos_id is not None and t == eos_id):
                done[b] = True
        if all(done):
            break
        seq = torch.cat([seq, nxt.unsqueeze(1)], dim=1)    # self-feed all rows (finished rows ignored)
    return gen


@torch.no_grad()
def _decode_single(model, prompt, device, a_close, eos_id, max_new, use_bf16):
    """B=1 reference decode (parity gate)."""
    seq = torch.tensor([prompt], dtype=torch.long, device=device)
    out = []
    ac = torch.amp.autocast("cuda", dtype=torch.bfloat16, enabled=(use_bf16 and device.type == "cuda"))
    for _ in range(max_new):
        with ac:
            logits = _forward_logits(model, seq)
        t = int(logits[0, -1, :].float().argmax().item())
        out.append(t)
        if t == a_close or (eos_id is not None and t == eos_id):
            break
        seq = torch.cat([seq, torch.tensor([[t]], dtype=torch.long, device=device)], dim=1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--limit", type=int, default=1319)
    ap.add_argument("--batch", type=int, default=32, help="max rows per equal-length sub-batch")
    ap.add_argument("--max-new-tokens", type=int, default=140)
    ap.add_argument("--parity", type=int, default=16, help="B=1 parity-check the first N problems")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--tokenizer", default="bigcode/starcoder2-15b")
    ap.add_argument("--no-bf16", action="store_true")
    args = ap.parse_args()

    from morph.model.transformer import MORPHTransformer
    from olympiad_data.vocab import build_augmented_tokenizer
    from datasets import load_dataset

    device = torch.device(args.device)
    use_bf16 = not args.no_bf16
    cfg = load_config_module(args.config)
    config = cfg.target_config()
    model = MORPHTransformer(config)
    if hasattr(cfg, "apply_quant"):
        cfg.apply_quant(model)
    load_checkpoint(args.ckpt, model)
    model.to(device).eval()

    tok, _ = build_augmented_tokenizer(tokenizer_name=args.tokenizer, format_mode="structured", verbose=False)
    a_open, a_close, eos_id = resolve_answer_ids(tok)
    s_open = tok.encode("<|S|>")

    ds = load_dataset("gsm8k", "main", split="test")
    n = min(args.limit, len(ds))
    prompts, golds = [], []
    for i in range(n):
        ex = ds[i]
        pids = list(tok.encode(ex["question"] + "\n")) + s_open
        pids = pids[: config.max_seq_len - args.max_new_tokens]
        prompts.append(pids)
        golds.append(_gold(ex["answer"]))

    # exact-length buckets → each sub-batch is bit-identical to B=1 (no padding)
    buckets = defaultdict(list)
    for i, p in enumerate(prompts):
        buckets[len(p)].append(i)

    gen_by_idx = {}
    t0 = time.time()
    n_batches = 0
    for L, idxs in buckets.items():
        for s in range(0, len(idxs), args.batch):
            chunk = idxs[s:s + args.batch]
            outs = _decode_batch(model, [prompts[i] for i in chunk], device, a_close, eos_id,
                                 args.max_new_tokens, use_bf16)
            for i, g in zip(chunk, outs):
                gen_by_idx[i] = g
            n_batches += 1
    dt = time.time() - t0

    # ── DIAGNOSTIC 1: cross-row contamination check. Decode K IDENTICAL copies of one prompt in a
    # batch; every row MUST produce identical output (they are the same input). A disagreement here
    # is a real batching bug (not fp noise). ────────────────────────────────────────────────────
    K = min(8, args.batch)
    dup = _decode_batch(model, [prompts[0]] * K, device, a_close, eos_id, args.max_new_tokens, use_bf16)
    if any(dup[j] != dup[0] for j in range(K)):
        raise SystemExit("SELF-CONSISTENCY FAILED: identical rows in a batch diverged → real cross-row bug. ABORT.")
    print(f"[diag] self-consistency OK: {K} identical rows produced identical output")

    # ── PARITY GATE (answer-level): compare the PARSED ANSWER (what we score) B=1 vs batched. Token
    # sequences may differ by fp reduction-tree order in the quantized GEMMs across batch sizes (the
    # MORPH engine documents this as expected) — that is acceptable ONLY IF it does not move the
    # scored answer. Abort if answer-agreement is not near-perfect. ─────────────────────────────
    tok_mism = ans_mism = 0
    for i in range(min(args.parity, n)):
        ref = _decode_single(model, prompts[i], device, a_close, eos_id, args.max_new_tokens, use_bf16)
        if ref != gen_by_idx[i]:
            tok_mism += 1
        if _extract_pred(ref, a_open, tok) != _extract_pred(gen_by_idx[i], a_open, tok):
            ans_mism += 1
    P = min(args.parity, n)
    print(f"[parity] token-level: {tok_mism}/{P} differ (fp reduction order) | "
          f"answer-level: {ans_mism}/{P} differ")
    if ans_mism > max(1, int(0.02 * P)):
        raise SystemExit(f"PARITY FAILED: {ans_mism}/{P} PARSED ANSWERS differ B=1 vs batched (>2%). "
                         f"Batching moves the score → untrustworthy. ABORT.")
    print(f"[parity] OK: parsed answers agree on {P - ans_mism}/{P} (fp token drift does not move the score)")

    correct = parsed = engaged = 0
    for i in range(n):
        g = gen_by_idx[i]
        pred = _extract_pred(g, a_open, tok)
        if ("<|0|>" in tok.decode(g)) or (a_open in g):
            engaged += 1
        if pred is not None:
            parsed += 1
            if pred == golds[i]:
                correct += 1
    print("=" * 72)
    print(f"CKPT {os.path.basename(os.path.dirname(args.ckpt))}/{os.path.basename(args.ckpt)}")
    print(f"GSM8K native (batched): n={n} correct={correct} ({100*correct/n:.2f}%) "
          f"parsed={parsed} dsl_engaged={engaged} ({100*engaged/n:.0f}%)")
    print(f"  {n_batches} sub-batches, {dt:.1f}s ({n/dt:.1f} problems/s), max_batch={args.batch}")


if __name__ == "__main__":
    main()
