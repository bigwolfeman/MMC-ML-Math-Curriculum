"""GRPO RL on GSM8K for the d512 MORPH model, using the Olympiad rl/ library directly.

Reward design (the maintainer): reward a REQUIRED SETUP step (extraction) small, let the model reason
freely (validity, not template), grade the ANSWER most. Implemented as three credit routes on
the single solver phase's tokens, all landing in the same per-problem GRPO group so advantages
are nonzero:
    answer_correct  value=1.0  when grade.verified
    setup_ok        value=0.2  when setup.verified
    fail            value=0.0  when (setup.rejected | grade.rejected)   # keeps failures in the
                                                                        # baseline (else the group
                                                                        # is success-only)
Model: raw MORPHTransformer (d512_math_seed config + quant + step_46000/SFT ckpt) wrapped so
forward(input_ids)->{"logits"}. Policy runtime is custom: it feeds the model its NATIVE prompt
`<question>\n<|S|>` (the only format that engages its solver — proven by the probe), SAMPLES with
temperature (diverse rollouts = GRPO variance), captures old-policy logprobs, and keeps the
`<|A|>..<|/A|>` answer tags in the decoded text for the parser.

Run on the 3070 (off-UPS):
  cd ~/Olympiad && PYTHONPATH=~/MORPH:~/Olympiad/src HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1 \
    ~/morph-venv/bin/python scripts/rl_gsm8k_train.py \
      --ckpt ~/ckpts/sft-extract-reason-2ep/step_200.pt \
      --config scripts/eval_configs/d512_math_seed.py \
      --steps 200 --problems-per-step 8 --group-size 8 --lr 1e-6 --temperature 0.8
"""
from __future__ import annotations
import argparse, os, re, sys
from typing import Mapping
import torch
import torch.nn as nn
import torch.nn.functional as F

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
from eval_math_checkpoint import load_config_module, load_checkpoint, resolve_answer_ids

from olympiad_data.rl.rollout import (
    RolloutExecutor, RolloutTask, PolicyOutput, ParseResult,
    default_parsers, default_gates, _find_candidate_answer, _find_task,
)
from olympiad_data.rl.dsl.graph import RolloutBuilder
from olympiad_data.rl.schema import (
    TokenLogprobTrace, GateCheck, GateStatus, Artifact,
)
from olympiad_data.rl.trainer import run_rl_optimizer_step, RLTrainingConfig

_NUM = re.compile(r"-?\d[\d,]*(?:\.\d+)?")
_ANS_TAG = re.compile(r"<\|A\|>\s*(-?\d[\d,]*(?:\.\d+)?)")
_CALC = re.compile(r"<<[^>]*>>")   # GSM8K calc annotation = one arithmetic step


def _canon(s):
    s = str(s).replace(",", "").replace("$", "").strip()
    try:
        f = float(s)
        return str(int(f)) if f == int(f) else repr(f)
    except ValueError:
        return s


# ── model wrapper: raw MORPHTransformer -> forward(input_ids)->{"logits"} ────────────────
class MorphForward(nn.Module):
    def __init__(self, inner):
        super().__init__()
        self.inner = inner

    def forward(self, input_ids):
        out = self.inner(input_ids, labels=None, bag_size=0)
        return {"logits": out["logits"]}


# ── custom policy runtime: native prompt, temperature sampling, old-logprob capture ─────
class MorphNativePolicyRuntime:
    def __init__(self, model, tokenizer, *, device, s_open_ids, a_close, eos_id,
                 temperature=0.8, max_seq_len=512):
        self.model = model
        self.tok = tokenizer
        self.device = device
        self.s_open = list(s_open_ids)
        self.a_close = a_close
        self.eos_id = eos_id
        self.temperature = temperature
        self.max_seq_len = max_seq_len

    @staticmethod
    def _question(prompt: str) -> str:
        for marker in ("source.problem:", "problem:"):
            if marker in prompt:
                return prompt.split(marker, 1)[1].strip()
        return prompt.strip()

    def generate(self, *, phase_id, policy_id, prompt, max_tokens, generation_profile=None):
        q = self._question(prompt)
        pids = list(self.tok.encode(q + "\n")) + self.s_open
        pids = pids[: self.max_seq_len - max(8, min(max_tokens, self.max_seq_len // 2))]
        self.model.eval()
        seq = torch.tensor([pids], dtype=torch.long, device=self.device)
        gen_ids, logps = [], []
        budget = min(max_tokens, self.max_seq_len - len(pids))
        with torch.no_grad():
            for _ in range(max(1, budget)):
                logits = self.model(seq)["logits"][0, -1, :].float()
                # Old logprob is ALWAYS taken under the true (temp-1.0) policy, because the trainer
                # scores NEW logprobs with log_softmax on raw logits (trainer.py
                # _completion_logprobs_from_prompt). If we stored temp-scaled old logprobs the PPO
                # ratio exp(new-old) would be inconsistent whenever temperature != 1.0. Temperature
                # is a SAMPLING/exploration knob only, not part of the policy accounting.
                lsm = F.log_softmax(logits, dim=-1)
                if self.temperature and self.temperature > 0:
                    probs = F.softmax(logits / self.temperature, dim=-1)
                    nxt = int(torch.multinomial(probs, 1).item())
                else:
                    nxt = int(lsm.argmax().item())
                logp = float(lsm[nxt].item())
                gen_ids.append(nxt); logps.append(logp)
                if nxt == self.a_close or (self.eos_id is not None and nxt == self.eos_id):
                    break
                seq = torch.cat([seq, torch.tensor([[nxt]], dtype=torch.long, device=self.device)], dim=1)
        text = self.tok.decode(gen_ids, skip_special_tokens=False)
        return PolicyOutput(
            text=text,
            prompt_token_ids=tuple(pids),
            completion_token_ids=tuple(gen_ids),
            train_trace=TokenLogprobTrace(
                policy_id=policy_id, phase_id=phase_id,
                prompt_token_ids=tuple(pids), completion_token_ids=tuple(gen_ids),
                completion_logprobs=tuple(logps),
                model_fingerprint="morph_d512", tokenizer_fingerprint="starcoder2_aug",
                generation_config_hash=f"temp{self.temperature}",
            ),
        )


# ── custom parser + setup gate ──────────────────────────────────────────────────────────
def morph_answer_parser(text: str, output_schema: Mapping[str, str]) -> ParseResult:
    m = list(_ANS_TAG.finditer(text))
    if m:
        answer = _canon(m[-1].group(1))
    else:  # fallback: last number in the trace
        nums = _NUM.findall(text)
        if not nums:
            return ParseResult(ok=False, artifacts={}, error="no answer")
        answer = _canon(nums[-1])
    arts = {}
    for name, type_name in output_schema.items():
        clean = type_name.removesuffix("?")
        if clean == "answer":
            arts[name] = answer
    return ParseResult(ok=True, artifacts=arts)


_BIND = re.compile(r"\$[A-Za-z]\w*\s*=")   # native binding line: $a = ... , $m_1 = ...


def _rel_err(pred, target):
    try:
        p = float(str(pred).replace(",", "")); t = float(str(target).replace(",", ""))
    except (TypeError, ValueError):
        return None
    denom = abs(t) if t != 0 else 1.0
    return abs(p - t) / denom


def make_distance_gate(name: str, tol: float):
    """Graded answer gate: VERIFIED when the parsed answer is within relative tolerance `tol`
    of the hidden target. Densifies the reward so a group of rollouts has variance (different
    closeness) even with zero exact matches -> nonzero GRPO advantage -> gradient."""
    def gate(inputs: Mapping[str, "Artifact"]) -> GateCheck:
        answer = _find_candidate_answer(inputs)
        task = _find_task(inputs)
        if answer is None or task is None:
            return GateCheck(gate=name, backend="python", status=GateStatus.ERROR,
                             message=f"{name} needs answer + task")
        re = _rel_err(answer, task.answer)
        ok = re is not None and re <= tol
        return GateCheck(gate=name, backend="python",
                         status=GateStatus.VERIFIED if ok else GateStatus.REFUTED,
                         message=f"{name}: rel_err<= {tol}")
    return gate


def setup_valid_gate(inputs: Mapping[str, "Artifact"]) -> GateCheck:
    # Valid setup = the model performed the required EXTRACTION: either the taught `given:` keyword
    # OR its NATIVE style of >=2 symbolic bindings ($x = n$). Matched to what the base model already
    # emits so the shaping reward has variance WITHOUT a destructive SFT. Lenient by design
    # (validity, not template).
    text = ""
    for art in inputs.values():
        v = getattr(art, "value", None)
        if isinstance(v, str) and len(v) > len(text):
            text = v
    ok = (text.count("given:") >= 1) or (len(_BIND.findall(text)) >= 2)
    return GateCheck(
        gate="setup_valid", backend="python",
        status=GateStatus.VERIFIED if ok else GateStatus.REFUTED,
        message="setup requires given: or >=2 symbolic bindings",
    )


# ── graph (the maintainer's reward) ──────────────────────────────────────────────────────────────
def author(g):
    solver = g.policy("solver", model_ref="trainable")
    answer = g.policy_call(
        "answer", policy=solver, prompt="", parser="morph_answer_v1",
        inputs={"problem": g.source.problem},
        outputs={"completion_text": "completion_text", "answer": "answer"},
        max_tokens=256,
    )
    ti = {"answer": answer.answer, "task": g.source.task}
    setup = g.verify("setup_check",
                     inputs={"completion": answer.completion_text, "task": g.source.task},
                     gates=["setup_valid"])
    g_exact = g.verify("grade_exact", inputs=ti, gates=["answer_exact"])
    g_close = g.verify("grade_close", inputs=ti, gates=["answer_close"])
    g_mid = g.verify("grade_mid", inputs=ti, gates=["answer_mid"])
    t_ok = g.terminate("stop_correct", status="success")
    t_close = g.terminate("stop_close", status="success")
    t_mid = g.terminate("stop_mid", status="success")
    t_fail = g.terminate("stop_fail", status="failed")
    unk = g.terminate("stop_unknown", status="unknown")
    to = g.terminate("stop_timeout", status="timeout")
    er = g.terminate("stop_error", status="error")
    # SETUP IS A GATE, not a rewarded band (the maintainer v2). setup.rejected -> 0 and we NEVER grade;
    # setup.verified -> grade the answer. Only the correctness bands pay (exact/close/mid), so
    # every rollout that cleared the gate competes purely on ANSWER quality -> all reward variance
    # is answer-driven (kills the v1 flat-0.15 credit that had 0 within-group variance -> 0 grad).
    setup.on(verified=g_exact, rejected=t_fail, unknown=unk, timeout=to, error=er)
    g_exact.on(verified=t_ok, rejected=g_close, unknown=unk, timeout=to, error=er)
    g_close.on(verified=t_close, rejected=g_mid, unknown=unk, timeout=to, error=er)
    g_mid.on(verified=t_mid, rejected=t_fail, unknown=unk, timeout=to, error=er)
    g.credit("answer_correct", when=g_exact.verified, target=answer.tokens, value=1.0)
    g.credit("answer_close", when=g_close.verified, target=answer.tokens, value=0.6)
    g.credit("answer_mid", when=g_mid.verified, target=answer.tokens, value=0.3)
    # zero-value credits: reward is 0.0 either way, kept ONLY so the band log distinguishes
    # "cleared gate but wrong answer" from "never did setup".
    g.credit("answer_wrong", when=(setup.verified & g_mid.rejected), target=answer.tokens, value=0.0)
    g.credit("no_setup", when=setup.rejected, target=answer.tokens, value=0.0)


def build_graph(parsers, gates):
    b = RolloutBuilder("gsm8k_setup_answer_v1")
    author(b)
    return b.build(registered_parsers=frozenset(parsers), registered_gates=frozenset(gates))


# ── GSM8K tasks ─────────────────────────────────────────────────────────────────────────
def load_gsm8k_tasks(split, limit=None, max_calc_steps=None):
    """Curriculum filter (the maintainer v2 #2): keep only problems whose gold solution has between 1 and
    `max_calc_steps` `<<expr=res>>` calc annotations. Short-chain problems have a much higher base
    solve rate, so a group of rollouts actually contains a winner -> nonzero GRPO advantage."""
    from datasets import load_dataset
    ds = load_dataset("gsm8k", "main", split=split)
    if limit:
        ds = ds.select(range(min(limit, len(ds))))
    tasks = []
    for i, ex in enumerate(ds):
        ans = ex["answer"]
        n_calc = len(_CALC.findall(ans))
        if max_calc_steps is not None and not (1 <= n_calc <= max_calc_steps):
            continue
        gold = ans.split("####")[-1].strip()
        tasks.append(RolloutTask(recipe_id=f"gsm8k_{split}_{i}", problem=ex["question"],
                                 answer=_canon(gold), stage_id="gsm8k", seed=i))
    return tasks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--steps", type=int, default=200)
    ap.add_argument("--problems-per-step", type=int, default=8)
    ap.add_argument("--group-size", type=int, default=8)
    ap.add_argument("--lr", type=float, default=1e-6)
    ap.add_argument("--temperature", type=float, default=0.8)
    ap.add_argument("--max-new-tokens", type=int, default=256)
    ap.add_argument("--max-calc-steps", type=int, default=None,
                    help="curriculum: keep only GSM8K problems with 1..N calc annotations")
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
    model = MorphForward(inner).to(device)
    model.train()

    tok, _ = build_augmented_tokenizer(tokenizer_name=args.tokenizer, format_mode="structured", verbose=False)
    a_open, a_close, eos_id = resolve_answer_ids(tok)
    s_open = tok.encode("<|S|>")

    parsers = {**default_parsers(), "morph_answer_v1": morph_answer_parser}
    gates = {**default_gates(), "setup_valid": setup_valid_gate,
             "answer_close": make_distance_gate("answer_close", 0.1),
             "answer_mid": make_distance_gate("answer_mid", 0.5)}
    graph = build_graph(parsers, gates)
    optim = torch.optim.AdamW(model.parameters(), lr=args.lr, betas=(0.9, 0.95), weight_decay=0.0)
    rlcfg = RLTrainingConfig(min_group_size=2, clip_epsilon=0.2, max_grad_norm=1.0)

    tasks = load_gsm8k_tasks("train", max_calc_steps=args.max_calc_steps)
    import random
    rng = random.Random(args.seed)
    runtime = MorphNativePolicyRuntime(model, tok, device=device, s_open_ids=s_open,
                                       a_close=a_close, eos_id=eos_id,
                                       temperature=args.temperature, max_seq_len=config.max_seq_len)

    print(f"[rl] {len(tasks)} gsm8k train tasks (max_calc_steps={args.max_calc_steps}); "
          f"steps={args.steps} problems/step={args.problems_per_step} G={args.group_size} "
          f"lr={args.lr} temp={args.temperature}", flush=True)

    for step in range(args.steps):
        batch_tasks = rng.sample(tasks, args.problems_per_step)
        records = []
        band = {"answer_correct": 0, "answer_close": 0, "answer_mid": 0,
                "answer_wrong": 0, "no_setup": 0}
        for task in batch_tasks:
            for _ in range(args.group_size):
                rec = RolloutExecutor(graph, policy_runtime=runtime, parsers=parsers, gates=gates).execute(task)
                records.append(rec)
                for ce in rec.credit_events:
                    if ce.route in band:
                        band[ce.route] += 1
        try:
            result = run_rl_optimizer_step(model, optim, records, tokenizer=tok, config=rlcfg)
            loss = float(result.loss); gn = float(result.grad_norm)
            mr = float(result.mean_reward); ma = float(result.mean_advantage)
        except Exception as e:
            print(f"[rl {step}] SKIP step: {type(e).__name__}: {e}", flush=True)
            del records
            if device.type == "cuda":
                torch.cuda.empty_cache()
            continue
        n = len(records)
        print(f"[rl {step:4d}] loss={loss:.4f} gnorm={gn:.3f} reward={mr:.3f} adv|={ma:.3f} | "
              f"exact={band['answer_correct']} close={band['answer_close']} mid={band['answer_mid']} "
              f"wrong={band['answer_wrong']} nosetup={band['no_setup']} /{n}", flush=True)
        del records
        if device.type == "cuda":
            torch.cuda.empty_cache()

        if args.out and (step + 1) % 50 == 0:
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
