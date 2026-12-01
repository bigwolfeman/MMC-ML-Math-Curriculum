# Trace Diversity Closure - Pass 1 Results

Generated: 2026-07-04

## Scope Completed

- Added `--bundle-config` support to `scripts/audit_trace_diversity.py`.
- Added bundle aggregation over `RunConfig` `sample_stages`.
- Added separate eval aggregation when `eval_stages` differs from `sample_stages`.
- Added `bundle_metrics.json` and `BUNDLES.md` output.
- Added non-fatal `strategy_leak` warnings for:
  - trace text containing `strategy=`;
  - trace text containing `recognize: strategy`;
  - question text containing exact strategy labels when detectable.
- Added six bundled run configs:
  - `configs/runs/stage6_bundled.yaml`
  - `configs/runs/stage7_8_strategy_bundled.yaml`
  - `configs/runs/stage9_11_geometry_bundled.yaml`
  - `configs/runs/stage12_16_competition_bundled.yaml`
  - `configs/runs/stage17_24_proof_bundled.yaml`
  - `configs/runs/stage29_40_post_imo_bundled.yaml`
- Added schema coverage that loads all six configs and verifies member substages exist in `SUBSTAGE_CONFIGS`.

## Verification

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/scripts/test_audit_trace_diversity.py tests/runs/test_schema.py
```

Result: `95 passed, 2 warnings in 0.69s`.

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/scripts/test_audit_trace_diversity.py tests/runs/test_schema.py tests/runs/test_bundle_completion.py tests/datasets/test_bundle_curriculum_sampler.py
```

Result: `103 passed, 2 warnings in 1.47s`.

Warnings were registry deprecation warnings for legacy Stage 2 multiplication generators.

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py --bundle-config configs/runs/stage9_11_geometry_bundled.yaml --samples-per-substage 50 --out Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/pass1_geometry_bundle
```

Result: `audited 3 bundles, 33 substages, 1650 samples, 30 substages with warnings -> Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/pass1_geometry_bundle`.

Artifact check:

- `metrics.json`: 33 rows, total generator errors `0`.
- `bundle_metrics.json`: 3 bundle rows.
- `BUNDLES.md`: generated.
- Bundle warnings:
  - `bundle.9.geometry_foundations`: `strategy_leak=50`
  - `bundle.10.circle_geometry`: `strategy_leak=50`
  - `bundle.11.geometry_synthesis`: `strategy_leak=50`

## Caveats

- Pass 1 only: no generator repair files were touched.
- Strategy-leak detection is intentionally a warning surface, not a fatal audit gate.
- The geometry smoke verified Stage 9-11 bundle generation only. Other new bundle configs were schema-loaded and member-validated, but their real generator audit paths were not smoke-run in this pass.
