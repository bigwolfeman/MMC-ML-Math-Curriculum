"""Measure every stage against the 512-token ceiling, and say what truncates.

`SyntheticMathDataset` truncates from the RIGHT. The answer block sits at the
END of the sequence, so a trace that overruns does not lose a decorative tail --
it loses `<|A|>...<|/A|>`, the exact span carrying the 10-15x answer-token
weighting. An over-budget stage therefore does not train weakly, it trains the
model to emit a scratchpad and stop.

This is easy to cause by accident: every fix that decomposes a magic jump makes
the trace LONGER, so the trace-quality work and the token ceiling pull in
opposite directions. Bands 71-84 have had a token gate since the breadth
rebuild (`tests/generators/test_steps_c{1,2,3}.py`); nothing below 71 did. This
sweeps all of them.

Reported per stage:
    tokens   -- worst case over `--samples` draws, through the real spin +
                format path, +1 for the EOS the dataset appends
    answer   -- whether the `<|A|>` block still survives at 512. This is the
                number that matters; total length only matters because of it.

Usage:
    PYTHONPATH=src python scripts/audit_token_budget.py --samples 40
    PYTHONPATH=src python scripts/audit_token_budget.py --stages 34.1,32.8
"""
from __future__ import annotations

import argparse
import random
import sys
from collections import defaultdict

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.core.formatter import ProblemFormatter
from olympiad_data.core.tokenizer import create_special_tokens_dict
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import PHRASE_BANKS
from olympiad_data.language.spinner import WordSpinner

CEILING = 512
ANSWER_OPEN = "<|A|>"


def _load_tokenizer():
    import transformers

    tok = transformers.AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    tok.add_special_tokens(create_special_tokens_dict())
    return tok


def measure(stage: str, samples: int, tok, formatter, spinner) -> dict | None:
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    if not names:
        return None
    gen = GeneratorRegistry.get(names[0])
    texts, answer_starts = [], []
    for seed in range(samples):
        try:
            problem = gen.generate(_rng=random.Random(seed))
        except Exception as exc:  # a stage that cannot build is a separate bug
            return {"stage": stage, "error": type(exc).__name__}
        text = formatter.format(spinner.spin_problem(problem)).text
        texts.append(text)
        answer_starts.append(text.rfind(ANSWER_OPEN))

    encoded = tok(texts, add_special_tokens=False)["input_ids"]
    worst = 0
    lost = 0       # answer block never begins
    clipped = 0    # answer block begins but is cut off mid-way
    for text, ids, start in zip(texts, encoded, answer_starts):
        # +1 for the EOS the dataset appends before truncating.
        total = len(ids) + 1
        worst = max(worst, total)
        if total <= CEILING:
            continue
        # ANY overrun damages the answer, because the answer block is last and
        # truncation is right-side: the tokens dropped are the tail of
        # `<|A|>...<|/A|>` plus the EOS. The only question is how much is left.
        # Tokenize the prefix up to `<|A|>` rather than assuming a char ratio.
        prefix = len(tok(text[:start], add_special_tokens=False)["input_ids"])
        if start < 0 or prefix >= CEILING:
            lost += 1
        else:
            clipped += 1
    return {
        "stage": stage,
        "tokens": worst,
        "lost": lost,
        "clipped": clipped,
        "damaged": lost + clipped,
        "samples": samples,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=int, default=40)
    parser.add_argument("--stages", help="comma-separated; default = all")
    parser.add_argument("--min-band", type=int, default=2)
    parser.add_argument("--max-band", type=int, default=84)
    args = parser.parse_args()

    if args.stages:
        wanted = [s.strip() for s in args.stages.split(",") if s.strip()]
    else:
        wanted = [
            stage
            for stage, config in sorted(SUBSTAGE_CONFIGS.items())
            if "." in stage
            and stage.replace(".", "").isdigit()
            and args.min_band <= config.parent_stage <= args.max_band
        ]

    tok = _load_tokenizer()
    formatter = ProblemFormatter()
    spinner = WordSpinner(PHRASE_BANKS, seed=0)

    rows, errors = [], []
    for stage in wanted:
        result = measure(stage, args.samples, tok, formatter, spinner)
        if result is None:
            continue
        if "error" in result:
            errors.append(result)
        else:
            rows.append(result)

    over = sorted((r for r in rows if r["tokens"] > CEILING),
                  key=lambda r: -r["tokens"])
    print(f"{len(rows)} stages, {args.samples} draws each, ceiling {CEILING}\n")
    print(f"  OVER CEILING (answer damaged) {len(over):>4}   <- EVERY one of "
          f"these loses answer tokens")
    if errors:
        print(f"  failed to generate            {len(errors):>4}  "
              f"{[e['stage'] for e in errors][:8]}")

    if over:
        print("\nANSWER DAMAGED BY TRUNCATION")
        print("  lost    = the answer block never begins within the window")
        print("  clipped = it begins but is cut off part-way through")
        print("  Both are failures. An earlier version of this script called "
              "the second case\n  'answer survives', which was wrong -- "
              "truncation is right-side, so anything\n  past 512 eats the tail "
              "of <|A|>...<|/A|> and its EOS, not a decorative suffix.")
        for r in over:
            print(f"  {r['stage']:>8}  {r['tokens']:>4} tokens   "
                  f"lost {r['lost']}/{r['samples']}, "
                  f"clipped {r['clipped']}/{r['samples']}")

    bands: dict[int, int] = defaultdict(int)
    for r in over:
        bands[int(r["stage"].split(".")[0])] += 1
    if bands:
        print("\n  over-ceiling by band: "
              + ", ".join(f"{b}:{c}" for b, c in sorted(bands.items())))

    worst = sorted(rows, key=lambda r: -r["tokens"])[:10]
    print("\nLONGEST STAGES (headroom check)")
    for r in worst:
        print(f"  {r['stage']:>8}  {r['tokens']:>4}")

    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
