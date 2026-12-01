# Stage 9-11 Geometry Redesign Handoff

## Stage Topology

Stage 9 is Euclidean Geometry Foundations:
- `9.1` triangle angle chase
- `9.2` parallel angle chase
- `9.3` isosceles angle chase
- `9.4` right-triangle altitude/projection
- `9.5` similar-triangle side ratios
- `9.6` area ratios from common height
- `9.7` special right triangles

Stage 10 is Circle Geometry Strategy:
- `10.1` inscribed angles
- `10.2` cyclic quadrilaterals
- `10.3` tangent-chord angles
- `10.4` intersecting chords
- `10.5` secant-tangent power
- `10.6` equal tangent lengths
- `10.7` equal powers / radical-axis style equations

Stage 11 is Geometry Synthesis and Coordinate Bridge:
- `11.1` Ceva ratios
- `11.2` Menelaus ratios
- `11.3` centroid median ratios
- `11.4` coordinate line intersections
- `11.5` affine section ratios
- `11.6` reflections and rotations
- `11.7` shoelace area
- `11.8` Ptolemy cyclic quadrilaterals
- `11.9` Stewart median lengths
- `11.10` mass points
- `11.11` homothety scale
- `11.12` inversion power distance invariant
- `11.13` angle-bisector side ratios

## Files

- `src/olympiad_data/generators/geometry/strategy_common.py`
- `src/olympiad_data/generators/geometry/foundations_strategy.py`
- `src/olympiad_data/generators/geometry/circle_strategy.py`
- `src/olympiad_data/generators/geometry/synthesis_strategy.py`
- `src/olympiad_data/generators/geometry/__init__.py`
- `src/olympiad_data/curriculum/stages.py`
- `configs/runs/stage9_full.yaml`
- `configs/runs/stage10_full.yaml`
- `configs/runs/stage11_full.yaml`
- `tests/generators/test_stage9_10_11_geometry_strategy.py`

## SNR Notes

- Scratchpads use math notation only in the new geometry stages; no `\text{...}` in Stage 9-11 strategy traces.
- Each trace begins from a theorem/invariant equation, substitutes values, then isolates or computes.
- Edge weighting includes angle boundaries, ratio-one cases, adjacent/fractional ratios, coordinate zero/axis cases, and magnitude borders like `99`, `100`, `999`, and `1,000`.
- The expanded Stage 11 uses curated exact cases for Ptolemy, Stewart, homothety, and inversion so traces stay theorem-first and arithmetic-clean instead of drifting into proof prose.
- Stage 11 now uses canonical proof-state DSL lines before theorem execution: `given:`, `fact:`, `goal:`, and `use:`. Questions may be word-spun; trace lines must remain canonical and slot-free.
- Old measurement-heavy geometry generators are de-indexed to stage `-2`; the exact dotted substages are the active training surfaces.
- During audit, low-SNR duplicate steps in Stage 7.1, 7.2, and 7.5 were also fixed.

## Verification

- `PYTHONPATH=src pytest tests/generators/test_stage9_10_11_geometry_strategy.py -q` -> `5 passed, 2 warnings`
- Strict Stage 9-11 generation/render sweep -> `4,200` samples, `0` failures
- Duplicate-aware strict Stage 7-8 sweep -> `2,800` samples, `0` failures
- `PYTHONPATH=src pytest tests/generators -q` -> `173 passed, 4 warnings`
- `PYTHONPATH=src pytest tests/curriculum/test_stage_migration.py -q` -> `27 passed, 2 warnings`
- Stage 9/10/11 run-config coverage check -> all run IDs matched `get_substages`, no missing or extra IDs
- `compileall` on touched geometry/curriculum/test files -> exit `0`
- `git diff --check` -> exit `0`

Expansion verification after adding `11.8`-`11.13`:
- `PYTHONPATH=src pytest tests/generators/test_stage9_10_11_geometry_strategy.py -q` -> `5 passed, 2 warnings`
- Strict Stage 9-11 generation/render sweep -> `6,750` samples, `0` failures
- `PYTHONPATH=src pytest tests/generators -q` -> `173 passed, 4 warnings`
- `PYTHONPATH=src pytest tests/curriculum/test_stage_migration.py -q` -> `27 passed, 2 warnings`
- `PYTHONPATH=src pytest tests/runs -q` -> `239 passed, 2 warnings`
- `compileall` on touched geometry/curriculum/test files -> exit `0`
- `git diff --check` -> exit `0`

Proof-state DSL refactor verification:
- `PYTHONPATH=src pytest tests/generators/test_stage9_10_11_geometry_strategy.py -q` -> `5 passed, 2 warnings`
- Strict Stage 9-11 generation/render sweep -> `6,750` samples, `0` failures
- `PYTHONPATH=src pytest tests/generators -q` -> `173 passed, 4 warnings`
- `PYTHONPATH=src pytest tests/curriculum/test_stage_migration.py -q` -> `27 passed, 2 warnings`
- `PYTHONPATH=src pytest tests/runs -q` -> `239 passed, 2 warnings`

## Residual Risk

- No training run was performed.
- The golden/shape/v2 suite was not rerun.
- The subagent CLI background jobs did not produce usable final reports; bad drafts from those jobs were audited and replaced in the main context.
