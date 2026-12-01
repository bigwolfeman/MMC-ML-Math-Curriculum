"""Fast BATCHED GRPO for GSM8K on the d512 MORPH model.

The B=1 rollout loop (scripts/rl_gsm8k_train.py) is launch-bound: 48 rollouts x ~60 sequential
decode steps = ~2880 B=1 forwards/step → ~20s/step. This driver batches the bottleneck.

KEY IDEA: a GRPO group is G rollouts of the SAME problem = G IDENTICAL prompts. Temperature-sample
all G in ONE batched forward (multinomial per row) → G diverse rollouts, ~G× fewer generation
passes.

NUMERICAL CORRECTNESS (why batching is safe here, though it was NOT for benchmarking): generation
only produces token SAMPLES — batch-size fp brittleness is irrelevant to sampling. The PPO ratio
uses OLD and NEW logprobs that are BOTH computed by the same batched-recompute forward (right-padded,
causal → pads after valid tokens can't affect valid positions). Same batch path for both sides →
ratio is exact (≈1 before the update). We never mix a B=1 number with a B=G number.

Reward (the maintainer): setup is a GATE (no `given:`/bindings → 0, never graded); graded answer bands
otherwise: exact 1.0 / close(rel≤0.1) 0.6 / mid(rel≤0.5) 0.3 / else 0.0. Only bands carry variance.

Run (5090, MORPH venv):
  BASE=<MORPH_REPO>
  PYTHONPATH=$BASE:src HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
    python scripts/rl_gsm8k_batched.py --ckpt <ckpt.pt> \
      --config scripts/eval_configs/d512_math_seed.py --steps 500 --problems-per-step 8 \
      --group-size 12 --lr 1e-5 --temperature 1.0 --max-new-tokens 120 --max-calc-steps 2 \
      --out <out_dir>
"""
from __future__ import annotations
import argparse, os, re, sys, time, random
import torch
import torch.nn as nn
import torch.nn.functional as F

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
from eval_math_checkpoint import load_config_module, load_checkpoint, resolve_answer_ids, _forward_logits
from rl_gsm8k_train import _canon, _rel_err, _BIND, load_gsm8k_tasks

_ANS_TAG = re.compile(r"<\|A\|>\s*(-?\d[\d,]*(?:\.\d+)?)")
_NUM = re.compile(r"-?\d[\d,]*(?:\.\d+)?")


def extract_answer(text):
    m = list(_ANS_TAG.finditer(text))
    if m:
        return _canon(m[-1].group(1))
    nums = _NUM.findall(text)
    return _canon(nums[-1]) if nums else None


def setup_ok(text):
    return (text.count("given:") >= 1) or (len(_BIND.findall(text)) >= 2)


def reward_band(text, gold):
    """setup-as-gate + graded distance. Returns (reward, band_name)."""
    if not setup_ok(text):
        return 0.0, "no_setup"
    re_ = _rel_err(extract_answer(text), gold)
    if re_ is None:
        return 0.0, "wrong"
    if re_ <= 1e-9:
        return 1.0, "exact"
    if re_ <= 0.1:
        return 0.6, "close"
    if re_ <= 0.5:
        return 0.3, "mid"
    return 0.0, "wrong"


@torch.no_grad()
def generate_group(model, prompt_ids, G, temp, max_new, a_close, eos_id, device):
    """Batched temperature sampling of G rollouts from ONE prompt. Returns list of G completion-id
    lists, each truncated at (incl.) the first a_close/eos."""
    seq = torch.tensor([list(prompt_ids)] * G, dtype=torch.long, device=device)   # [G, L]
    comp = [[] for _ in range(G)]
    done = [False] * G
    for _ in range(max_new):
        logits = _forward_logits(model, seq)[:, -1, :].float()                    # [G, V]
        probs = F.softmax(logits / temp, dim=-1)
        nxt = torch.multinomial(probs, 1).squeeze(1)                              # [G]
        nl = nxt.tolist()
        for b in range(G):
            if done[b]:
                continue
            comp[b].append(nl[b])
            if nl[b] == a_close or (eos_id is not None and nl[b] == eos_id):
                done[b] = True
        if all(done):
            break
        seq = torch.cat([seq, nxt.unsqueeze(1)], dim=1)                           # self-feed (done rows ignored)
    return comp


def group_logprobs(model, prompt_ids, completions, pad_id, device):
    """Batched completion-token logprobs for a group (identical prompt, differing completions).
    Right-pads to max seq len (causal → pads harmless). Returns list of [Lc_b] tensors (grad follows
    model.train()/no_grad context)."""
    Lp = len(prompt_ids)
    seqs = [list(prompt_ids) + c for c in completions]
    Lmax = max(len(s) for s in seqs)
    B = len(seqs)
    inp = torch.full((B, Lmax), pad_id, dtype=torch.long, device=device)
    for b, s in enumerate(seqs):
        inp[b, :len(s)] = torch.tensor(s, dtype=torch.long, device=device)
    logits = _forward_logits(model, inp)                                          # [B, Lmax, V]
    logp = torch.log_softmax(logits.float(), dim=-1)
    out = []
    for b, c in enumerate(completions):
        Lc = len(c)
        idx = torch.arange(Lp - 1, Lp - 1 + Lc, device=device)                    # logits[i] predicts token i+1
        tgt = torch.tensor(c, dtype=torch.long, device=device)
        out.append(logp[b, idx, :].gather(1, tgt.unsqueeze(1)).squeeze(1))        # [Lc]
    return out


class MorphForward(nn.Module):
    def __init__(self, inner):
        super().__init__()
        self.inner = inner

    def forward(self, input_ids):
        return {"logits": self.inner(input_ids, labels=None, bag_size=0)["logits"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--steps", type=int, default=500)
    ap.add_argument("--problems-per-step", type=int, default=8)
    ap.add_argument("--group-size", type=int, default=12)
    ap.add_argument("--lr", type=float, default=1e-5)
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--max-new-tokens", type=int, default=120)
    ap.add_argument("--max-calc-steps", type=int, default=2)
    ap.add_argument("--clip-eps", type=float, default=0.2)
    ap.add_argument("--grad-clip", type=float, default=1.0)
    ap.add_argument("--save-every", type=int, default=100)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--tokenizer", default="bigcode/starcoder2-15b")
    ap.add_argument("--out", default=None)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    from morph.model.transformer import MORPHTransformer
    from olympiad_data.vocab import build_augmented_tokenizer

    device = torch.device(args.device)
    cfg = load_config_module(args.config)
    config = cfg.target_config()
    inner = MORPHTransformer(config)
    if hasattr(cfg, "apply_quant"):
        cfg.apply_quant(inner)
    load_checkpoint(args.ckpt, inner)
    model = inner.to(device)   # raw MORPHTransformer; _forward_logits calls model(ids, labels=None, bag_size=0)

    tok, _ = build_augmented_tokenizer(tokenizer_name=args.tokenizer, format_mode="structured", verbose=False)
    a_open, a_close, eos_id = resolve_answer_ids(tok)
    s_open = tok.encode("<|S|>")
    pad_id = tok.pad_token_id if tok.pad_token_id is not None else (eos_id if eos_id is not None else 0)
    max_prompt = config.max_seq_len - args.max_new_tokens

    tasks = load_gsm8k_tasks("train", max_calc_steps=args.max_calc_steps)
    rng = random.Random(args.seed)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, betas=(0.9, 0.95), weight_decay=0.0)
    G, P, eps = args.group_size, args.problems_per_step, args.clip_eps
    print(f"[rl-batched] {len(tasks)} tasks (max_calc_steps={args.max_calc_steps}); steps={args.steps} "
          f"P={P} G={G} lr={args.lr} temp={args.temperature} maxnew={args.max_new_tokens}", flush=True)

    for step in range(args.steps):
        t_step = time.time()
        batch = rng.sample(tasks, P)
        # ── 1. generate all groups (batched per problem) ────────────────────────────────────
        model.eval()
        groups = []   # each: (prompt_ids, [completions], [rewards], gold)
        band_tot = {"exact": 0, "close": 0, "mid": 0, "wrong": 0, "no_setup": 0}
        for task in batch:
            q = task.problem
            pids = list(tok.encode(q + "\n")) + s_open
            pids = pids[:max_prompt]
            comps = generate_group(model, pids, G, args.temperature, args.max_new_tokens,
                                   a_close, eos_id, device)
            rewards, texts = [], []
            for c in comps:
                txt = tok.decode(c, skip_special_tokens=False)
                r, band = reward_band(txt, task.answer)
                rewards.append(r); band_tot[band] += 1
            groups.append((pids, comps, rewards))

        # ── 2. GRPO advantages (group-normalized); drop zero-variance groups ─────────────────
        live = []
        for pids, comps, rewards in groups:
            rt = torch.tensor(rewards, dtype=torch.float32)
            if rt.std() < 1e-6:
                continue                          # no within-group signal → 0 gradient anyway
            adv = (rt - rt.mean()) / (rt.std() + 1e-6)
            live.append((pids, comps, adv.tolist()))
        mean_r = sum(r for _, _, rs in groups for r in rs) / max(1, P * G)
        if not live:
            print(f"[rl {step:4d}] loss=0.0 gnorm=0.000 reward={mean_r:.3f} (all groups zero-variance) | "
                  f"exact={band_tot['exact']} close={band_tot['close']} mid={band_tot['mid']} "
                  f"wrong={band_tot['wrong']} nosetup={band_tot['no_setup']} /{P*G}", flush=True)
            continue

        # ── 3. GRPO update (single optimizer step per rollout batch ⇒ PPO ratio ≡ 1, clip inert,
        # so this is REINFORCE with the group-normalized advantage as baseline). Only ONE logprob
        # forward needed. Backward per group (frees graph), one optimizer step. ──────────────
        model.train()
        opt.zero_grad(set_to_none=True)
        total_loss = 0.0
        for gi, (pids, comps, advs) in enumerate(live):
            new_lp = group_logprobs(model, pids, comps, pad_id, device)
            gloss = 0.0
            gtok = 0
            for b in range(len(comps)):
                gloss = gloss + (-(advs[b] * new_lp[b].sum()))                     # -adv * Σ_t logπ(token_t)
                gtok += new_lp[b].numel()
            (gloss / max(1, gtok) / len(live)).backward()
            total_loss += float(gloss.detach()) / max(1, gtok)
        gnorm = torch.nn.utils.clip_grad_norm_(model.parameters(), args.grad_clip)
        opt.step()

        print(f"[rl {step:4d}] loss={total_loss/len(live):.4f} gnorm={float(gnorm):.3f} reward={mean_r:.3f} "
              f"| exact={band_tot['exact']} close={band_tot['close']} mid={band_tot['mid']} "
              f"wrong={band_tot['wrong']} nosetup={band_tot['no_setup']} /{P*G} live_groups={len(live)}/{P} "
              f"{time.time()-t_step:.1f}s", flush=True)
        if device.type == "cuda":
            torch.cuda.empty_cache()

        if args.out and (step + 1) % args.save_every == 0:
            os.makedirs(args.out, exist_ok=True)
            p = os.path.join(args.out, f"step_{step+1}.pt")
            torch.save({"model": inner.state_dict(), "step": step + 1}, p)
            print(f"[rl] saved {p}", flush=True)

    if args.out:
        os.makedirs(args.out, exist_ok=True)
        p = os.path.join(args.out, f"step_{args.steps}.pt")
        torch.save({"model": inner.state_dict(), "step": args.steps}, p)
        print(f"[rl] DONE saved {p}", flush=True)


if __name__ == "__main__":
    main()
