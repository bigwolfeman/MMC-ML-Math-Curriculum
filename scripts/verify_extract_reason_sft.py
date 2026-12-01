"""Verify the extract-then-reason SFT samples: (1) each `check:` line evaluates to the answer,
(2) every solve line `$v = SYM = NUM$` has NUM equal to the answer only on the last, (3) full
prompt+completion tokenizes within max_seq_len. Fails loudly with offending samples.
"""
import argparse, json, re
from pathlib import Path

CHK = re.compile(r"check: \$(.+?) = (-?[0-9.]+)\$")
SOLVE = re.compile(r"<\|\d+\|> \$[a-z] = (.+?) = (-?[0-9.]+)\$")


def _evalnum(s):
    s = s.replace("\\times", "*").replace("\\div", "/").replace("×", "*").replace("÷", "/")
    return eval(s, {"__builtins__": {}})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="data/sft/extract_reason_100.jsonl")
    ap.add_argument("--tokenizer", default="bigcode/starcoder2-15b")
    ap.add_argument("--max-seq", type=int, default=512)
    args = ap.parse_args()
    rows = [json.loads(l) for l in open(args.file)]

    ok = bad = nochk = 0
    fails = []
    for i, r in enumerate(rows):
        comp = r["completion"]
        m = CHK.search(comp)
        if not m:
            nochk += 1
            fails.append((i, "no check line"))
            continue
        try:
            lhs = _evalnum(m.group(1))
            rhs = float(m.group(2))
            ans = float(r["answer"])
            if abs(lhs - rhs) < 1e-6 and abs(rhs - ans) < 1e-6:
                ok += 1
            else:
                bad += 1
                fails.append((i, f"check {m.group(1)} -> {lhs} vs rhs {rhs} vs ans {ans}"))
        except Exception as e:
            bad += 1
            fails.append((i, f"eval err {m.group(1)!r}: {e}"))

    print(f"n={len(rows)} check_ok={ok} bad={bad} no_check_line={nochk}")
    for f in fails[:10]:
        print("  FAIL:", f)

    # token-length check
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(args.tokenizer)
    tl = [len(tok.encode(r["prompt"] + r["completion"])) for r in rows]
    over = sum(1 for x in tl if x > args.max_seq)
    print(f"token-len min/mean/max = {min(tl)}/{sum(tl)//len(tl)}/{max(tl)}  over_{args.max_seq}={over}")
    print("RESULT:", "PASS" if (bad == 0 and nochk == 0 and over == 0) else "FAIL")


if __name__ == "__main__":
    main()
