# Geometry Pass 2

Worker B scope: stages 9-11 geometry diversity repair.

Audit command:

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py \
  --stages 9-11 \
  --samples-per-substage 200 \
  --out Ai-notes/07-03-2026/Trace-Diversity-Closure/audits/worker_geometry_after
```

Result: 33 substages, 6,600 samples, 0 generator errors in metrics.

| Stage | Question frames | Trace signatures | Branch signatures | Top trace |
|---|---:|---:|---:|---:|
| 9.5 | 1 -> 4 | 1 -> 4 | 2 -> 8 | 100% -> 25% |
| 9.9 | 1 -> 4 | 1 -> 4 | 2 -> 6 | 100% -> 25% |
| 10.2 | 1 -> 4 | 1 -> 4 | 3 -> 12 | 100% -> 25% |
| 10.6 | 1 -> 4 | 1 -> 4 | 3 -> 8 | 100% -> 25% |
| 11.1 | 1 -> 4 | 1 -> 4 | 1 -> 4 | 100% -> 25% |
| 11.2 | 1 -> 4 | 1 -> 4 | 1 -> 4 | 100% -> 25% |
| 11.9 | 1 -> 4 | 1 -> 4 | 1 -> 6 | 100% -> 25% |
| 11.10 | 1 -> 4 | 1 -> 4 | 2 -> 8 | 100% -> 25% |
| 11.13 | 1 -> 4 | 1 -> 4 | 2 -> 6 | 100% -> 25% |

Residual caveat: these rows still report `low_question_frames=4`; the audit threshold is 8 frames. Top question and top trace concentration are now 25% for all repaired rows.

Focused gates run:

```bash
PYTHONPATH=src .venv/bin/python -m py_compile \
  src/olympiad_data/generators/geometry/foundations_strategy.py \
  src/olympiad_data/generators/geometry/circle_strategy.py \
  src/olympiad_data/generators/geometry/synthesis_strategy.py \
  src/olympiad_data/generators/geometry/missing_topics.py

PYTHONPATH=src .venv/bin/python -m pytest -q \
  tests/generators/test_stage9_10_11_geometry_strategy.py \
  tests/generators/test_geometry_missing_topics.py \
  tests/generators/test_stage9_foundations_dsl_contract.py \
  tests/generators/test_stage10_circle_dsl_contract.py
```

Test result: 16 passed, 2 registry deprecation warnings.
