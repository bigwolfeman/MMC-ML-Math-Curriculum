"""Inspect what the RL policy ACTUALLY sees and emits, using the EXACT rollout runtime + parser +
gate logic from rl_gsm8k_train.py (imported, no drift). For each of N curriculum problems prints:
  - the literal decoded PROMPT fed to the model (our "system prompt" — there is none beyond
    `<question>\n<|S|>`), so we can judge whether the framing is the bottleneck
  - one greedy response + K temperature samples (what real rollouts look like)
  - parsed answer vs gold, relative error, setup-gate verdict, and which reward band it hits
This is the "test model response and system prompt" diagnostic — it answers WHY reward is low.

Run on the 3070 (fits alongside the training run; ~2.3GB used, this adds ~1-1.5GB):
  cd ~/Olympiad && PYTHONPATH=~/MORPH:~/Olympiad/src HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1 \
    PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True ~/morph-venv/bin/python \
    scripts/rl_probe_responses.py --ckpt ~/ckpts/sft-er-fixed/step_200.pt \
      --config scripts/eval_configs/d512_math_seed.py --n 6 --samples 2 --temperature 1.2
"""
from __future__ import annotations
import argparse, os, sys
import torch

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
from eval_math_checkpoint import load_config_module, load_checkpoint, resolve_answer_ids
from rl_gsm8k_train import (
    MorphForward, MorphNativePolicyRuntime, morph_answer_parser,
    load_gsm8k_tasks, _canon, _rel_err, _BIND,
)


def _band(pred, gold):
    """Mirror author()'s graded chain: exact -> close(<=10%) -> mid(<=50%) -> wrong."""
    re = _rel_err(pred, gold)
    if re is None:
        return "wrong(unparsed)", None
    if re <= 1e-9:
        return "EXACT (1.0)", re
    if re <= 0.1:
        return "close (0.6)", re
    if re <= 0.5:
        return "mid (0.3)", re
    return "wrong (0.0)", re


def _setup_ok(text):
    return (text.count("given:") >= 1) or (len(_BIND.findall(text)) >= 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--samples", type=int, default=2)
    ap.add_argument("--temperature", type=float, default=1.2)
    ap.add_argument("--max-new-tokens", type=int, default=140)
    ap.add_argument("--max-calc-steps", type=int, default=2)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--tokenizer", default="bigcode/starcoder2-15b")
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
    model = MorphForward(inner).to(device).eval()

    tok, _ = build_augmented_tokenizer(tokenizer_name=args.tokenizer, format_mode="structured", verbose=False)
    a_open, a_close, eos_id = resolve_answer_ids(tok)
    s_open = tok.encode("<|S|>")

    tasks = load_gsm8k_tasks("train", max_calc_steps=args.max_calc_steps)
    import random
    rng = random.Random(args.seed)
    picks = rng.sample(tasks, args.n)

    def run(temp):
        rt = MorphNativePolicyRuntime(model, tok, device=device, s_open_ids=s_open,
                                      a_close=a_close, eos_id=eos_id,
                                      temperature=temp, max_seq_len=config.max_seq_len)
        return rt

    print(f"\n{'='*90}\nCKPT {args.ckpt}\nsetup-gate = (contains 'given:') OR (>=2 `$x =` bindings)\n{'='*90}")
    for ti, task in enumerate(picks):
        print(f"\n########## PROBLEM {ti+1}/{args.n}  gold={task.answer} ##########")
        print(f"[question] {task.problem}")
        # show the LITERAL prompt the model is fed (decoded), no marker prefix
        pids = list(tok.encode(task.problem + "\n")) + s_open
        print(f"[PROMPT FED -> {len(pids)} tok] {tok.decode(pids, skip_special_tokens=False)!r}")

        # greedy (temp 0) = the model's argmax behavior
        greedy = run(0.0).generate(phase_id="answer", policy_id="solver",
                                   prompt=task.problem, max_tokens=args.max_new_tokens)
        pr = morph_answer_parser(greedy.text, {"answer": "answer"})
        pred = pr.artifacts.get("answer") if pr.ok else None
        band, re = _band(pred, task.answer)
        print(f"\n  --- GREEDY ---")
        print(f"  [response] {greedy.text!r}")
        print(f"  parsed={pred}  gold={task.answer}  rel_err={re}  setup_ok={_setup_ok(greedy.text)}  ==> {band}")

        for k in range(args.samples):
            s = run(args.temperature).generate(phase_id="answer", policy_id="solver",
                                               prompt=task.problem, max_tokens=args.max_new_tokens)
            pr = morph_answer_parser(s.text, {"answer": "answer"})
            pred = pr.artifacts.get("answer") if pr.ok else None
            band, re = _band(pred, task.answer)
            print(f"\n  --- SAMPLE {k+1} (temp {args.temperature}) ---")
            print(f"  [response] {s.text!r}")
            print(f"  parsed={pred}  gold={task.answer}  rel_err={re}  setup_ok={_setup_ok(s.text)}  ==> {band}")


if __name__ == "__main__":
    main()
