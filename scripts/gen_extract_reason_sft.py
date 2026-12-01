"""Generate ~100 extract-then-reason SFT samples from GSM8K-train, in the model's symbolic
proof-state DSL. Correct-by-construction: arithmetic comes from GSM8K's own <<expr=result>>
calculator annotations (never hand-computed), and every sample is verified final==#### gold.

Teaches the missing skill (probe: model engages its DSL solver 100% but parses narrative 0%):
read the prose -> `given:` the question's quantities as symbolic vars -> `goal:` the target
expression -> solve (operands substituted to vars where they match a given/prior result) ->
`check:`. Question text is GSM8K's ORIGINAL prose (the input distribution we want to learn).

Output jsonl: {"prompt","completion","answer","nsteps"} where
  prompt     = "<question>\n<|S|>"          (matches gsm8k_dsl_probe.py's inference prompt)
  completion = "\n<|0|> given: ...\n...\n<|/S|>\n<|A|>\n<ans>\n<|/A|>"
The SFT loss is masked on prompt, supervised on completion (+eos).

Run on the 3070 (off-UPS):
  cd ~/Olympiad && PYTHONPATH=~/MORPH:~/Olympiad/src HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1 \
    ~/morph-venv/bin/python scripts/gen_extract_reason_sft.py --n 100 --out data/sft/extract_reason_100.jsonl
"""
from __future__ import annotations
import argparse, json, os, re
from pathlib import Path

_CALC = re.compile(r"<<([^=<>]+)=([^=<>]+)>>")          # <<48/2=24>>
_QNUM = re.compile(r"(?<![\d.])\d+(?:\.\d+)?")            # standalone numbers in the question
_TOKENUM = re.compile(r"\d+(?:\.\d+)?")
_OPS = set("+-*/")
_VARS = [chr(c) for c in range(ord("a"), ord("z") + 1)]  # a..z


def _num(s):
    s = s.strip()
    try:
        f = float(s)
        return int(f) if f == int(f) else f
    except ValueError:
        return None


def _fmt(v):
    return str(int(v)) if isinstance(v, float) and v == int(v) else str(v)


def _sym_op(op):
    return {"*": " \\times ", "/": " \\div ", "+": " + ", "-": " - "}[op]


def _tokenize_expr(expr):
    """Split 'a+b*c' style into alternating number/op tokens. Returns list of ('num',val)/('op',c)."""
    toks, i = [], 0
    s = expr.replace(" ", "")
    while i < len(s):
        c = s[i]
        if c in _OPS:
            toks.append(("op", c)); i += 1
        else:
            m = _TOKENUM.match(s, i)
            if not m:
                return None
            toks.append(("num", _num(m.group(0)))); i += m.end() - m.start()
    return toks


def build_sample(q, ans_field):
    steps = _CALC.findall(ans_field)                       # [(expr,res), ...]
    if not (1 <= len(steps) <= 3):
        return None
    gold = ans_field.split("####")[-1].strip().replace(",", "")
    gold_v = _num(gold)
    if gold_v is None:
        return None

    # givens: distinct numbers appearing in the QUESTION, in order
    q_nums, seen = [], set()
    for m in _QNUM.findall(q.replace(",", "")):
        v = _num(m)
        if v is not None and v not in seen:
            seen.add(v); q_nums.append(v)
    if not (1 <= len(q_nums) <= 4):
        return None
    # value2var: ONE var per distinct VALUE. A collision (a computed result equalling an
    # existing given/result value) makes symbol attribution ambiguous — e.g. a "16 slices/large"
    # given vs a "16 small slices" result both -> the same 16 -> wrong relation. Drop those.
    value2var = {}                                         # value -> var (givens ∪ results)
    vi = 0
    lines = []
    for v in q_nums:
        if v in value2var:                                 # duplicate given value (deduped already, guard)
            return None
        value2var[v] = _VARS[vi]; vi += 1
        lines.append(f"given: ${value2var[v]} = {_fmt(v)}$")

    # Only values >=5 are substituted into symbols. Values 1-4 are the common word-multipliers
    # (half=2, twice=2, triple=3, quarter=4) that alias a small given with a different meaning —
    # keep them literal in the solve (the given line still lists them; extraction stays correct).
    def _subst(val):
        return value2var[val] if (val in value2var and isinstance(val, int) and val >= 5) else _fmt(val)

    results_order, used_symbol = [], False
    solve_lines, final_sym, final_num = [], None, None
    step_operands = []                                     # operand values per step (for dangling check)
    for expr, res in steps:
        res_v = _num(res.replace(",", ""))
        toks = _tokenize_expr(expr.replace(",", ""))
        if res_v is None or toks is None:
            return None
        sym_parts, num_parts, operands = [], [], []
        for kind, val in toks:
            if kind == "op":
                sym_parts.append(_sym_op(val)); num_parts.append(_sym_op(val))
            else:
                num_parts.append(_fmt(val)); operands.append(val)
                sym = _subst(val)
                if sym != _fmt(val):
                    used_symbol = True
                sym_parts.append(sym)
        if res_v in value2var:                             # COLLISION → ambiguous symbol → drop
            return None
        rvar = _VARS[vi]; vi += 1
        value2var[res_v] = rvar; results_order.append(res_v)
        step_operands.append(operands)
        sym = "".join(sym_parts); num = "".join(num_parts)
        solve_lines.append(f"${rvar} = {sym} = {_fmt(res_v)}$")
        final_sym, final_num = sym, num
    if vi > len(_VARS):
        return None
    if results_order[-1] != gold_v:                        # final result must equal #### gold
        return None
    if not used_symbol:                                    # every kept sample must demo extract→use
        return None
    # DANGLING check: every non-final computed result must be consumed as an operand in a LATER
    # step. A dangling result means the <<>> chain skipped prose-derived reasoning (incoherent
    # trace, e.g. a stray "2*2=4" plus a magic "/7"); drop those.
    for i, rv in enumerate(results_order[:-1]):
        if not any(rv in step_operands[j] for j in range(i + 1, len(step_operands))):
            return None
    # MAGIC-LITERAL check: every operand >=5 must be a given, a prior result, or a small set of
    # world-knowledge constants (time/percent). A large literal from nowhere (the "/7" case) means
    # a prose-derived number was dropped → incoherent trace.
    _WORLD = {5, 6, 7, 10, 12, 15, 20, 24, 25, 30, 50, 52, 60, 100, 1000}
    known = set(q_nums)
    for i, operands in enumerate(step_operands):
        for val in operands:
            if isinstance(val, int) and val >= 5 and val not in known and val not in _WORLD:
                return None
        known.add(results_order[i])

    body = lines + [f"goal: ${final_sym}$"] + solve_lines + [f"check: ${final_num} = {_fmt(gold_v)}$"]
    if len(body) > 10:                                     # must fit <|0|>..<|9|>
        return None
    numbered = "\n".join(f"<|{i}|> {ln}" for i, ln in enumerate(body))
    completion = f"\n{numbered}\n<|/S|>\n<|A|>\n{_fmt(gold_v)}\n<|/A|>"
    return {"prompt": q.strip() + "\n<|S|>", "completion": completion,
            "answer": _fmt(gold_v), "nsteps": len(steps)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--out", default="data/sft/extract_reason_100.jsonl")
    ap.add_argument("--show", type=int, default=4)
    args = ap.parse_args()
    from datasets import load_dataset
    ds = load_dataset("gsm8k", "main", split="train")

    out, kept = [], 0
    for ex in ds:
        s = build_sample(ex["question"], ex["answer"])
        if s is None:
            continue
        out.append(s); kept += 1
        if kept <= args.show:
            print("=" * 70)
            print(s["prompt"])
            print(s["completion"])
        if kept >= args.n:
            break
    Path(os.path.dirname(args.out) or ".").mkdir(parents=True, exist_ok=True)
    with open(args.out, "w") as f:
        for s in out:
            f.write(json.dumps(s) + "\n")
    dist = {}
    for s in out:
        dist[s["nsteps"]] = dist.get(s["nsteps"], 0) + 1
    print(f"\n[gen] wrote {len(out)} samples -> {args.out}  nsteps dist={dist}")


if __name__ == "__main__":
    main()
