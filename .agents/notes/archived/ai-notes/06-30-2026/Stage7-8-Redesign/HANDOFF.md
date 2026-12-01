# Stage 7/8 Redesign Handoff

Date: 2026-06-30

## Curriculum Decision

Stage 7 and Stage 8 were redefined instead of preserving the old order.

- Stage 7 is now Algebraic Strategy Bridge.
- Stage 8 is now Number Theory Strategy.
- Existing combinatorics generators were moved off Stage 8 and parked on Stage 10 so they do not pollute the new number-theory stage.
- Legacy basic number-theory drills remain callable by generator name but no longer register under active Stage 7/8 training surfaces.
- Legacy 6-digit arithmetic generators no longer register under parent Stage 7.

## Stage 7: Algebraic Strategy Bridge

Substages:

- `7.1` Strategic Substitution
- `7.2` Hidden Factorization
- `7.3` Symmetric Expressions
- `7.4` Vieta Root Transformations
- `7.5` Bounding Inequalities
- `7.6` Parameter Case Splits
- `7.7` Functional Equations

Generator module:

- `src/olympiad_data/generators/algebra/strategy_bridge.py`

Run config:

- `configs/runs/stage7_full.yaml`

## Stage 8: Number Theory Strategy

Substages:

- `8.1` Residue Class Cases
- `8.2` Modular Contradiction
- `8.3` GCD Euclidean Structure
- `8.4` Prime Valuations
- `8.5` Divisibility Constraints
- `8.6` Diophantine Families
- `8.7` Pythagorean Parametrization

Generator module:

- `src/olympiad_data/generators/number_theory/strategy.py`

Run config:

- `configs/runs/stage8_full.yaml`

## Trace Design Rules Applied

- Compact math-first traces.
- No unregistered `{{...}}` slots in Stage 7/8 formatted samples.
- No intentional natural-language proof paragraphs inside traces.
- Tactic bridge lines are explicit: substitution, common factor, invariant, denominator transform, square bound, critical parameter, residue table, gcd condition, valuation rule, or Euclid parameter line.
- Edge weighting includes zero, repeated roots, negative/sign boundaries, residue `m-1`, gcd/no-solution branches, and magnitude borders around `9/10`, `99/100`, and `999/1,000`.

## Verification

Focused integration:

```text
PYTHONPATH=src pytest tests/generators/test_stage7_strategy_bridge_generators.py tests/generators/test_stage8_number_theory_strategy_generators.py tests/generators/test_new_generators.py tests/curriculum/test_stage_migration.py -q
48 passed, 2 warnings in 0.72s
```

Strict Stage 7/8 generation and formatting sweep:

```text
stage7+stage8 substages: 14
generated/formatted samples: 2,800
failures: 0
max_steps:
7.1=6, 7.2=4, 7.3=3, 7.4=6, 7.5=4, 7.6=4, 7.7=5
8.1=4, 8.2=4, 8.3=4, 8.4=5, 8.5=4, 8.6=5, 8.7=4
```

Full generator suite:

```text
PYTHONPATH=src pytest tests/generators -q
168 passed, 4 warnings in 0.86s
```

Curriculum migration:

```text
PYTHONPATH=src pytest tests/curriculum/test_stage_migration.py -q
27 passed, 2 warnings in 0.59s
```

Compile/diff:

```text
PYTHONPATH=src python -m compileall src/olympiad_data/generators/algebra/strategy_bridge.py src/olympiad_data/generators/number_theory/strategy.py src/olympiad_data/curriculum/stages.py tests/generators/test_stage7_strategy_bridge_generators.py tests/generators/test_stage8_number_theory_strategy_generators.py tests/generators/test_new_generators.py
exit 0

git diff --check
exit 0
```

## Unverified

- No training run was performed.
- No golden/shape/v2 suite was run in this pass.
- The next useful signal is model learning behavior on `7.1-7.7` and `8.1-8.7`.
