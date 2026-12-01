# Curriculum Trace Audit — stages 12–84

Started 2026-07-24. Baseline commit `389f6c5`.

Systematic audit of generated trace quality across the whole post-arithmetic
curriculum, triggered by finding that stage 32.7 failed in training on a fused
arithmetic line. The question asked was narrow — "are solutions too easy, and do
stages cover enough topics?" — and the answer turned out to be structural.

## Documents

| File | Contents |
|---|---|
| `01-findings-36-84.md` | Completed audit of bands 36–84 (7 agents + orchestrator verification) |
| `02-findings-13-35.md` | Completed audit of bands 13–35 |
| `03-remediation-ledger.md` | **The tracking doc.** Per-defect status, owner, verification gate |
| `data/baseline-2026-07-24.csv` | Per-stage metric snapshot at `389f6c5`, 788 stages |

## The harness

`scratchpad/trace_audit.py` — five detectors over the dumped samples. Read-only.
Re-run it after every fix and diff against the baseline CSV; the thresholds are
constants at the top of the file so baseline and re-run always agree on what
"broken" means.

```bash
# regenerate the samples first (they are a snapshot, not live)
./.venv/bin/python generated_samples/dsl_rewrite/dump.py

# then audit
./.venv/bin/python scratchpad/trace_audit.py            # all bands
./.venv/bin/python scratchpad/trace_audit.py 13 35      # a range
./.venv/bin/python scratchpad/trace_audit.py 12 999 --csv out.csv
```

**Sample-dump gap:** `dump.py`'s band filter is
`(12 <= major <= 62) or (71 <= major <= 84)` — it silently skips **63–70**, so
those 57 stages had never been reviewed on disk before this audit. A patched
copy lives at `generated_samples/dsl_rewrite/_dump6370.py`. Fixing the filter in
`dump.py` itself is a ledger item.

### Detectors

| Detector | Measures | Flags at |
|---|---|---|
| `ceremony` | fraction of trace body byte-identical across all samples of a stage | ≥0.80 |
| `leak` | fraction of samples whose answer appears verbatim in the question | ≥0.50 |
| `guess` | modal-answer share (win rate for always guessing the top answer) | ≥0.50 |
| `collide` | samples whose `<\|k\|>` step indices repeat (traces >10 lines wrap the 10-token step vocab) | any |
| `dup` | stages sharing ≥90% of their `(given, answer)` problem instances | any |

The metrics are a **targeting aid, not the finding**. They are blind to the two
defects that need reading: *assertion-instead-of-derivation* (the step that IS
the skill gets asserted rather than performed) and *narrow coverage* (a stage
that never does what its name promises). Every audit pass pairs the metrics with
agents that actually read the traces.

## Baseline at `389f6c5` — 788 stages, bands 12–84

| Metric | Count | Share |
|---|---|---|
| Ceremony (≥80% constant trace body) | 201 | 26% |
| Answer leak ≥50% of samples | 94 | 12% |
| — of those, leaking ~100% | 25 | |
| Guessable (modal answer ≥50%) | 141 | 18% |
| — of those, single-answer stages | 7 | |
| Step-index collision | 126 stages / 2297 samples | 16% |
| Redundant (≥90% duplicate of a sibling) | 56 | 7% |

## The one systemic finding

`generate_reasoning()` returns `()` at two sites —
`verified_goal.py:748` (bands 57–62) and `verified_goal_breadth.py:242`
(bands 71–84) — and both then emit a hardcoded step tuple. Result: **246 stages
where only `given:` and `answer:` vary and every line between them is a
constant string.**

The math is not missing. The builders compute a structured `checks` list
(`{"op": "cauchy_tail_witness", ...}`, `{"op": "telescope_partial_sum", ...}`)
which is routed to `cert_payload` for the certification oracle and never into
`steps`. These stages are **certified correct and unlearnable at the same
time** — correctness was in the loop, learnability never was.

That makes the largest repair a rendering job at two sites, not 246 rewrites.

## Governing principle

From `CLAUDE.md`: every step must show exactly one transformation; the answer
must be a consequence, not a jump. A stage that is 100% certified can still
teach nothing — certification proves the answer is right, not that the trace
derives it.
