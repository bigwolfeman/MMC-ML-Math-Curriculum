# Trace Diversity Audit Results

Date: 2026-07-03

## Commands Run

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/scripts/test_audit_trace_diversity.py
PYTHONPATH=src .venv/bin/python -m py_compile scripts/audit_trace_diversity.py
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py \
  --stages 6-40 \
  --samples-per-substage 200 \
  --out Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/broad_200
```

Results:

- audit tool unit tests: `3 passed, 2 warnings`
- py_compile: exit 0
- broad audit: `488 substages, 97,600 samples, 448 stages with warnings`
- generator errors: `0`

Raw outputs:

- `audits/broad_200/SUMMARY.md`
- `audits/broad_200/metrics.json`
- `audits/broad_200/samples.jsonl`

The raw JSONL is about 106 MB and is intentionally kept under `Ai-notes`.

## Warning Type Counts

| Warning Type | Count |
| --- | ---: |
| `top_trace` | 376 |
| `low_trace_signatures` | 363 |
| `low_question_frames` | 255 |
| `top_branch` | 245 |
| `low_branch_signatures` | 225 |
| `top_question` | 185 |
| `no_edge_tags` | 3 |

The dominant failure is repeated normalized trace structure, not generator
failure or lack of raw numeric variety.

## Parent Stage Summary

| Parent | Substages | Warned | Median Q Frames | Median Trace Sigs | Median Branch Sigs | Avg Top Trace |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | 82 | 55 | 14 | 16 | 4 | 27% |
| 7 | 7 | 6 | 24 | 18 | 2 | 19% |
| 8 | 7 | 7 | 6 | 4 | 5 | 49% |
| 9 | 9 | 9 | 2 | 2 | 2 | 68% |
| 10 | 9 | 9 | 2 | 1 | 2 | 78% |
| 11 | 15 | 13 | 2 | 2 | 2 | 57% |
| 12 | 16 | 13 | 3 | 4 | 7 | 53% |
| 13 | 16 | 16 | 6 | 2 | 4 | 65% |
| 14 | 16 | 15 | 3 | 4 | 2 | 48% |
| 15 | 18 | 17 | 6 | 3 | 5 | 67% |
| 16 | 18 | 14 | 6 | 3 | 5 | 44% |
| 17 | 15 | 15 | 3 | 1 | 6 | 76% |
| 18 | 16 | 16 | 3 | 1 | 2 | 96% |
| 19 | 18 | 18 | 3 | 1 | 2 | 100% |
| 20 | 15 | 15 | 3 | 1 | 8 | 97% |
| 21 | 15 | 15 | 2 | 2 | 3 | 53% |
| 22 | 12 | 12 | 3 | 2 | 8 | 91% |
| 23 | 12 | 11 | 3 | 3 | 3 | 57% |
| 24 | 15 | 15 | 3 | 1 | 1 | 93% |
| 29 | 10 | 10 | 3 | 1 | 1 | 100% |
| 30 | 12 | 12 | 3 | 1 | 1 | 99% |
| 31 | 15 | 15 | 10 | 2 | 7 | 53% |
| 32 | 12 | 12 | 16 | 2 | 4 | 75% |
| 33 | 12 | 12 | 16 | 1 | 4 | 88% |
| 34 | 12 | 12 | 10 | 2 | 3 | 71% |
| 35 | 13 | 13 | 10 | 2 | 6 | 54% |
| 36 | 13 | 13 | 16 | 2 | 4 | 69% |
| 37 | 12 | 12 | 16 | 2 | 2 | 75% |
| 38 | 18 | 18 | 10 | 1 | 4 | 100% |
| 39 | 16 | 16 | 10 | 1 | 4 | 100% |
| 40 | 12 | 12 | 8 | 1 | 1 | 100% |

## Read

Stage 6 is comparatively healthy. It still has warnings, but the median
substage has 16 trace signatures and many question frames. It needs targeted
edge/branch work, not a total rewrite.

The worst deficit is not Stage 20 alone. The proof/formal/assembly bands have
the strongest collapse:

- Stage 18: median trace signatures = 1, average top trace = 96%.
- Stage 19: median trace signatures = 1, average top trace = 100%.
- Stage 20: median trace signatures = 1, average top trace = 97%.
- Stage 24: median trace signatures = 1, average top trace = 93%.
- Stage 29-30: almost every substage is one trace skeleton.
- Stage 38-40: post-IMO abstract algebra has good question frames, but trace
  signature collapse is complete.

Geometry foundations are also thin:

- Stage 9: median 2 question frames, 2 trace signatures.
- Stage 10: median 2 question frames, 1 trace signature.
- Stage 11: median 2 question frames, 2 trace signatures.

This confirms the user's concern: bundling helps exposure, but it does not fix
substage-level semantic collapse by itself.

## Highest Priority Targets

1. Geometry foundations and synthesis: stages 9-11.
   - Worst normalized prompt repetition.
   - Repeated trace skeletons.
   - Needs theorem-precondition and auxiliary-construction branches.

2. Formal/proof bridge: stages 18, 19, 24, 29, 30.
   - Most traces collapse to one signature.
   - Need 2-4 lemma graph variants, rejection branches, and varied dependency
     shapes.

3. Combinatorics strategy: stage 20.
   - Branch signatures are better than proof bands, but trace signatures are
     still mostly one per substage.
   - Needs real Burnside/Hall/graph/bijection/assembly branch variants.

4. Post-IMO abstract algebra: stages 38-40.
   - Question frames are decent.
   - Trace structure is effectively one skeleton per substage.
   - Needs identity/subgroup/quotient/ring failure and witness branches.

5. Number theory and algebra strategy: stages 8, 13-16, 22-23.
   - Better than proof bands but still thin.
   - Needs non-coprime CRT, valuation, equality/attainment, sign-domain, and
     theorem-family branches.

## /goal Recommendation

Do not try to repair all 448 warned substages by hand in one loop.

Use this /goal sequence:

1. Harden the audit tool:
   - add bundle-level aggregation.
   - add optional per-generator metadata hooks.
   - add explicit strategy-leak detection (`strategy=`, theorem names in
     recognition traces, overly direct question labels).

2. Bundle configs:
   - create the remaining band bundle YAMLs.
   - add tests that load them.
   - add bundle-level audit reports.

3. Repair pass A:
   - stages 9-11 and 18-20.
   - these are the worst and most central to IMO.

4. Repair pass B:
   - stages 21-24 and 29-30.

5. Repair pass C:
   - stages 31-40, especially 38-40.

6. Repair pass D:
   - stages 6-8 and 12-16.
   - mostly targeted edge/branch enrichment, not wholesale rewrite.

Acceptance after each pass:

- rerun broad audit for touched stages at 200 samples/substage.
- no generator errors.
- warning count falls in touched band.
- top trace dominance falls materially, even if not fully solved.
- focused generator/certification tests pass.

## Caveats

The audit is heuristic. It infers branch signatures from text and operations,
so it can undercount good math when a generator does not expose explicit branch
metadata. That is acceptable for this first pass because the dominant result is
extreme: many stages have exactly one normalized trace signature across 200
samples. This is not a subtle metric artifact.
