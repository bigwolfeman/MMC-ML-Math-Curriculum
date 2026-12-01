# The 5 "remaining coin flips" are NOT coin flips — they are answer leaks

**Date:** 2026-07-25, gathered for the post-compaction discussion. **Measured,
not inferred** — each rate below is a heuristic run against 400 draws.

I labelled these as coin-flip stages (50% guessable). That is **wrong and too
generous**. A model that reads ONE field off the question scores **100%**:

| stage | name | the shortcut | rate |
|---|---|---|---|
| 71.4 | Subsequences and Divergence | `distinct=True` in the `given:` line → `diverges` | **100%** |
| 71.6 | Limsup/Liminf Windows | identical to 71.4 | **100%** |
| 79.1 | Units and Consistency | the word `invalid` appears in the question → `inconsistent` | **100%** |
| 52.6.3 | p-Series Threshold | compare the GIVEN `p` to 1 | **100%** |
| 71.7 | Series Gates | compare the GIVEN `p` to 1, or `r` to 1 | **100%** |

71.7 draws two lanes: `p-series p=…` (191/400) and `geometric r=…` (209/400).
A single p-vs-1 heuristic scores 100% on the p-series lane; my first pass
reported 48% only because the regex skipped the geometric half, which needs
the matching r-vs-1 rule. **Do not quote 48% — that was my measurement error,
caught by counting how many draws the regex actually matched.**

These belong to the `value_leak` class the root `CLAUDE.md` documents, not to
the guessability class. Converting them to verdict+witness would NOT help:
the witness would be derived from the same leaked field.

## 71.4 AND 71.6 ARE THE SAME GENERATOR

**Byte-identical traces on 300/300 seeds** once the family label is
neutralised. Only the question wording differs. This is the
"19 stages are 3 generators" pattern already documented in the root
`CLAUDE.md` — one of them should be retired or genuinely redesigned, not
patched twice.

## WHAT WOULD ACTUALLY FIX THEM

Each needs the deciding fact REMOVED from the question, so the model has to
produce it:

- **71.4 / 71.6** — stop stating `distinct=`. Give the two subsequence limits
  and make the model compare them. The witness is then the gap
  `|even_limit − odd_limit|`, which is 0 exactly when the sequence converges.
  And pick ONE of the two stages; they are the same problem.
- **79.1** — stop stating `invalid`/`valid`. Give the two dimension vectors and
  make the model compute whether the operation is defined. The witness is the
  resulting dimension vector, or the component where they disagree.
  Note the question ALSO states the target vector (`mass*area -> [1,2,0,0]`),
  which is a second leak.
- **52.6.3 / 71.7** — `p` is handed over, so the task is one comparison. Give
  the series in a form where p must be EXTRACTED (`Σ n^(−3/2)`, `Σ 1/(n·√n)`,
  `Σ 1/∛(n^4)`) and make the answer carry it: `converges,p=3/2`. Now the work
  is recognising the exponent, and the witness proves it was recognised.
  These two are near-duplicates of each other as well.

## METHOD NOTE

The answer-shape census (`scripts/audit_answer_shape.py`) flags a 2-answer
stage as guessable at 50%. It cannot see that the answer is COPYABLE, which is
strictly worse. The right detector is the one already in the repo for this:
predict the answer with a one-line heuristic over the question and measure the
hit rate — the same technique `tests/generators/test_shortcut_38_47.py` uses.
Any stage where a heuristic scores ~100% is leaking, whatever its answer shape.
