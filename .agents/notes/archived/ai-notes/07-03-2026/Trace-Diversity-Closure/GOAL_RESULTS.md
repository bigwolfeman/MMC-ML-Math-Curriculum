# Trace Diversity Closure Results

Date: 2026-07-03

## Scope Completed

Implemented Pass 1 and Pass 2 from `GOAL_SPEC.md`.

Pass 1:
- Added bundle-aware trace diversity audit support.
- Added non-fatal strategy-leak detection.
- Added bundle audit reports: `bundle_metrics.json` and `BUNDLES.md`.
- Added six bundled run configs:
  - `configs/runs/stage6_bundled.yaml`
  - `configs/runs/stage7_8_strategy_bundled.yaml`
  - `configs/runs/stage9_11_geometry_bundled.yaml`
  - `configs/runs/stage12_16_competition_bundled.yaml`
  - `configs/runs/stage17_24_proof_bundled.yaml`
  - `configs/runs/stage29_40_post_imo_bundled.yaml`

Pass 2:
- Expanded targeted geometry substages `9.5`, `9.9`, `10.2`, `10.6`, `11.1`, `11.2`, `11.9`, `11.10`, `11.13`.
- Added operation-level proof-shape variation to Stage 18 and Stage 19 formal/proof assembly traces.
- Added Stage 20 branch/dependency graph variation.
- Replaced generated `recognize: strategy=...` markers in touched Stage 18-20/24 generators with `recognize: key=...`, while keeping validator and certification semantics intact.
- Canonicalized formal artifact fingerprints so `key=` remains artifact-compatible with existing checked Lean artifacts.
- Extended the geometry trace validator for the new Stage 9-11 geometry branch theorem keys.

## Primary Files Changed

- `scripts/audit_trace_diversity.py`
- `tests/scripts/test_audit_trace_diversity.py`
- `tests/runs/test_schema.py`
- `tests/runs/test_bundle_completion.py`
- `tests/datasets/test_bundle_curriculum_sampler.py`
- `configs/runs/*_bundled.yaml`
- `src/olympiad_data/generators/geometry/foundations_strategy.py`
- `src/olympiad_data/generators/geometry/circle_strategy.py`
- `src/olympiad_data/generators/geometry/missing_topics.py`
- `src/olympiad_data/generators/geometry/synthesis_strategy.py`
- `src/olympiad_data/generators/formalization_bridge.py`
- `src/olympiad_data/generators/mixed_assembly.py`
- `src/olympiad_data/generators/olympiad_capstone.py`
- `src/olympiad_data/generators/combinatorics/deep_strategy.py`
- `src/olympiad_data/traces/strategy.py`
- `src/olympiad_data/traces/geometry.py`
- `src/olympiad_data/certification/formal_artifacts.py`
- `src/olympiad_data/certification/oracles/formal_state.py`
- `src/olympiad_data/certification/oracles/number_theory.py`
- `tests/generators/test_geometry_missing_topics.py`
- `tests/generators/test_stage19_mixed_assembly.py`

Note: the worktree also contains unrelated dirty files from other concurrent work, including model/config/vocab files. They are not part of this trace-diversity result.

## Audits Run

Pass 1 bundle smoke:

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py \
  --bundle-config configs/runs/stage9_11_geometry_bundled.yaml \
  --samples-per-substage 50 \
  --out Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/pass1_geometry_bundle
```

Result:

```text
audited 3 bundles, 33 substages, 1650 samples, 30 substages with warnings
```

Pass 2 integrated audit:

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py \
  --stages 9-11,18-20 \
  --samples-per-substage 200 \
  --out Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/pass2_after
```

Result:

```text
audited 82 substages, 16400 samples, 80 stages with warnings
```

Both audits completed with total generator errors = `0`.

## Before / After Deltas

Baseline: `Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/broad_200/metrics.json`

After: `Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/pass2_after/metrics.json`

Targeted geometry worst rows:

```text
9.5   q 1->4 | trace 1->4 | branch 2->8  | top_trace 100%->25% | warnings 6->1 | errors 0->0
9.9   q 1->4 | trace 1->4 | branch 2->6  | top_trace 100%->25% | warnings 6->1 | errors 0->0
10.2  q 1->4 | trace 1->4 | branch 3->12 | top_trace 100%->25% | warnings 6->1 | errors 0->0
10.6  q 1->4 | trace 1->4 | branch 3->8  | top_trace 100%->25% | warnings 6->1 | errors 0->0
11.1  q 1->4 | trace 1->4 | branch 1->4  | top_trace 100%->25% | warnings 6->1 | errors 0->0
11.2  q 1->4 | trace 1->4 | branch 1->4  | top_trace 100%->25% | warnings 6->1 | errors 0->0
11.9  q 1->4 | trace 1->4 | branch 1->6  | top_trace 100%->25% | warnings 6->1 | errors 0->0
11.10 q 1->4 | trace 1->4 | branch 2->8  | top_trace 100%->25% | warnings 6->1 | errors 0->0
11.13 q 1->4 | trace 1->4 | branch 2->6  | top_trace 100%->25% | warnings 6->1 | errors 0->0
```

Representative Stage 18/19 proof rows:

```text
18.1  q 3->3 | trace 1->4 | branch 2->6 | top_trace 100%->26% | warnings 6->2 | errors 0->0
18.8  q 3->3 | trace 1->4 | branch 1->3 | top_trace 100%->28% | warnings 6->3 | errors 0->0
18.16 q 3->3 | trace 1->4 | branch 3->6 | top_trace 100%->30% | warnings 6->3 | errors 0->0
19.1  q 3->3 | trace 1->4 | branch 2->4 | top_trace 100%->28% | warnings 5->2 | errors 0->0
19.5  q 3->3 | trace 1->4 | branch 2->4 | top_trace 100%->32% | warnings 6->2 | errors 0->0
19.10 q 3->3 | trace 1->4 | branch 3->7 | top_trace 100%->30% | warnings 5->2 | errors 0->0
19.18 q 3->3 | trace 1->4 | branch 1->2 | top_trace 100%->30% | warnings 6->4 | errors 0->0
```

Representative Stage 20 rows:

```text
20.1  q 3->3 | trace 1->9  | branch 8->12 | top_trace 100%->27% | warnings 4->2 | errors 0->0
20.5  q 3->3 | trace 2->15 | branch 6->9  | top_trace 60%->16%  | warnings 3->2 | errors 0->0
20.15 q 3->3 | trace 1->4  | branch 4->8  | top_trace 100%->28% | warnings 4->2 | errors 0->0
```

Touched-band totals:

```text
broad_200:    rows 82 | warning_rows 80 | errors 0 | strategy_leaks 0
pass2_after: rows 82 | warning_rows 80 | errors 0 | strategy_leaks 0
```

Warning-row count did not drop because the audit thresholds remain intentionally strict. The important movement is reduced top-trace dominance and increased trace/branch signatures in the targeted collapse rows.

## Tests Run

Focused Pass 1 gate:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q \
  tests/scripts/test_audit_trace_diversity.py \
  tests/runs/test_schema.py \
  tests/runs/test_bundle_completion.py \
  tests/datasets/test_bundle_curriculum_sampler.py
```

Result:

```text
103 passed, 2 warnings
```

Focused Stage 18/19/24 certification gate:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q \
  tests/generators/test_stage18_formalization_bridge.py \
  tests/generators/test_stage19_mixed_assembly.py \
  tests/certification/test_formal_state_oracles.py \
  tests/certification/test_proof_assembly_c3.py \
  tests/certification/test_formal_artifacts.py \
  tests/certification/test_geometry_proof_oracles.py
```

Result:

```text
70 passed, 2 warnings
```

Geometry validator gate after adding new branch keys:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/traces/test_geometry_validator.py
```

Result:

```text
96 passed, 2 warnings
```

Broad generator/certification/scripts gate:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/generators tests/certification tests/scripts
```

Result:

```text
475 passed, 4 warnings
```

Full suite:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q
```

Result:

```text
1349 passed, 6 skipped, 2 xpassed, 250 warnings
```

Diff hygiene:

```bash
git diff --check
```

Result: exit code `0`.

## Remaining Risks / Not Verified

- I did not train on these traces; SNR quality still needs the model-learning feedback loop.
- The non-geometry bundled configs were schema-loaded but not all smoke-audited at 50+ samples per substage.
- Warning rows remain high because many untouched geometry substages still have 1-2 trace signatures. Worst remaining examples in `pass2_after`: `9.8`, `9.3`, `9.4`, `9.7`, `10.1`, `10.3`, `11.3`, `11.8`, `11.11`, `11.12`, `11.15`, `9.6`.
- Stage 18/19 now have operation-level variation, but not all have truly different multi-lemma graph structures. This pass improved collapse without attempting a full proof-corpus redesign.
- Existing Lean artifacts were not regenerated. I preserved compatibility through fingerprint canonicalization for `key=` recognition lines.
- I did not commit or push because the worktree contains unrelated dirty files from concurrent work.
