# IMO Coverage Gap Closure Implementation Report

Date: 2026-07-01
Status: Implemented and locally verified for generator/trace/curriculum surfaces.

## Summary

This pass moved the Stage 11-19 curriculum from strategy-label breadth toward semantic trace depth.

Main outcomes:

- Fixed reproduced semantic bugs:
  - Odd functional-equation traces no longer assign nonzero values to `f(0)`.
  - Simple regular graph traces no longer emit degree greater than `vertices-1`.
- Added narrow semantic guards to the shared strategy validator:
  - odd-function zero legality
  - simple regular graph degree/incidence legality
  - CRT compatibility and positive modulus checks
  - finite valuation guard for `v_p(0)`
  - proof dependency references inside dependency/assembly braces
- Expanded domain coverage:
  - Algebra: hidden square-difference distractors, biquadratic domain filtering, coefficient comparison, root multiplicity taxonomy, factor-theorem chains.
  - Inequalities: weighted AM-GM, homogenization, 3-variable Engel, sign-aware endpoints, Jensen/tangent, UVW/PQR-lite, SOS, equality/boundary audits.
  - Functional equations: integer codomain legality, substitution dependency chains, surjective preimage picking, additive zero, multiplicative `f(0)=1`, finite composition, branch membership, affine degeneracy.
  - Combinatorics: restricted permutations, derangements, rook inclusion-exclusion, Ramsey R(3,3), Turan-lite, bounded-degree extremal graphs, tree coloring/edges, matchings, Catalan/lattice paths, partitions, generating functions, expectation.
  - Number theory: non-coprime CRT, inverse gcd gates, `p=2` LTE, zero valuation rejection, Euler/Fermat/Wilson, phi/tau, Legendre-lite nonresidues, Pell, sum of two squares, bounded exponential Diophantine.
  - Geometry: semantic precondition checks, auxiliary construction witness validation, Stage `11.15` auxiliary construction discovery.
  - Mixed/proof assembly: distractor-rich Stage 17 first-move recognition and Stage 19 proof assembly dependency checks.
- Wired Stage `11.15` into `SUBSTAGE_CONFIGS` and `configs/runs/stage11_full.yaml`.
- Normalized trace wording away from prose connectors such as `because` / `so`; trace surfaces now use compact DSL fields and symbolic implications.

## Verification Run

Commands run in `<repo>`:

- `PYTHONPATH=src pytest -q tests/traces/test_strategy_validator.py`
  - `10 passed, 2 warnings`
- `PYTHONPATH=src pytest -q tests/generators/test_stage14_functional_equation_strategy.py tests/traces/test_strategy_validator.py`
  - `18 passed, 2 warnings`
- `PYTHONPATH=src pytest -q tests/traces/test_geometry_validator.py tests/generators/test_stage9_10_11_geometry_strategy.py`
  - `101 passed, 2 warnings`
- `PYTHONPATH=src pytest -q tests/generators/test_stage16_number_theory_strategy.py tests/generators/test_stage8_number_theory_strategy_generators.py`
  - `18 passed, 2 warnings`
- `PYTHONPATH=src pytest -q tests/generators/test_stage12_algebraic_strategy.py tests/generators/test_stage13_inequality_strategy.py tests/generators/test_new_generators.py`
  - `22 passed, 2 warnings`
- `PYTHONPATH=src pytest -q tests/generators/test_stage15_combinatorics_strategy.py tests/traces/test_strategy_validator.py tests/generators/test_new_generators.py`
  - `24 passed, 2 warnings`
- `PYTHONPATH=src pytest -q tests/generators/test_stage9_10_11_geometry_strategy.py tests/traces/test_geometry_validator.py tests/generators/test_stage12_algebraic_strategy.py tests/generators/test_stage13_inequality_strategy.py tests/generators/test_stage14_functional_equation_strategy.py tests/generators/test_stage15_combinatorics_strategy.py tests/generators/test_stage16_number_theory_strategy.py tests/generators/test_stage17_mixed_strategy_recognition.py tests/generators/test_stage18_formalization_bridge.py tests/generators/test_stage19_mixed_assembly.py tests/traces/test_strategy_validator.py`
  - `178 passed, 2 warnings`
- `PYTHONPATH=src pytest -q tests/generators tests/traces tests/curriculum/test_stage_migration.py tests/runs`
  - `635 passed, 4 warnings`
- `PYTHONPATH=src python -m compileall -q ...` on the touched generator/trace/curriculum modules
  - exit `0`
- `git diff --check`
  - exit `0`
- Registry sweep over Stages 11-19:
  - every configured substage had at least one registered generator
  - Stage `11.15` registered as `auxiliary_construction_discovery_11_15`
- Seed sweep over Stages 11-19:
  - `8000` generated problems
  - `errors 0`
  - `style_hits 0`

Warnings observed were existing registry deprecations for `Multiplication2jV2` and `Multiplication2lV2`, plus existing pytest collection warnings for helper classes in `tests/generators/test_binary_op.py`.

## Not Verified

- No training run was started.
- Full `pytest -q` for the entire repository was not run in this final pass.
- Question-template spin was covered by existing generator tests, but the 8000-sample sweep intentionally checked trace/answer surfaces rather than raw question templates because geometry question templates still contain spinner slots before formatting.
- Semantic validators are still bounded guards, not Lean/Z3 theorem proving.
