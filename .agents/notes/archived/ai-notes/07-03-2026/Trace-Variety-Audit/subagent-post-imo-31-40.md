# Post-IMO Stages 31-40 Variety Audit

Date: 2026-07-03

Scope: Stages 31-40.

Note: the intended background subagent runner exited without output in this
environment, so this report records the main-agent fallback sampler and the
local worktree repairs already present.

## Sampling

Sampled all 135 leaf substages across stages 31-40 with
`SUBSTAGE_CONFIGS` and `GeneratorRegistry.for_stage(substage)`, 12 deterministic
seeds per leaf.

Result:

```text
post-IMO substages: 135
warnings under conservative metric: 135
```

Every substage warned on low normalized trace-signature count. The dominant
pattern is fixed proof/checker DSL with different payload values.

## Repairs Present In Worktree

Files changed in this band:
- `src/olympiad_data/generators/linear_algebra.py`
- `src/olympiad_data/generators/calculus_foundations.py`
- `src/olympiad_data/generators/ml_math_bridge.py`
- `src/olympiad_data/generators/probability_stats.py`
- `src/olympiad_data/generators/boolean_logic.py`
- `src/olympiad_data/generators/discrete_structures.py`
- `src/olympiad_data/generators/abstract_algebra/groups.py`
- `src/olympiad_data/generators/abstract_algebra/rings.py`
- `src/olympiad_data/generators/abstract_algebra/assembly.py`

Repair type:
- Expanded compact question-frame banks.
- Added tests that sample 12 seeded questions and fail when surfaces collapse
  to too few unique questions or one repeated suffix.
- Did not spin checker/proof DSL traces.

## Remaining Weak Areas

Stages 31-40 are still certified/checker-heavy rather than distribution-rich.
The next pass should add real semantic families:
- Stage 31: distribution shape, zero-probability, denominator, and finite-count
  edge lanes.
- Stage 32/33: rank drop, singularity, nullspace, basis degeneracy, repeated
  eigenvalue, and projection edge lanes.
- Stage 34/35: vacuous truth, empty/full carrier, identity/relation/map boundary
  lanes.
- Stage 36/37: endpoint, zero denominator/support, saturation, and finite ML
  loss/gradient edge lanes.
- Stage 38/39/40: finite carrier edge lanes, non-closure/zero-divisor/ideal
  rejection, and multi-atom proof assembly variants.

## Verification

Commands run after the current worktree edits:

```bash
python -m compileall -q <touched generator files>
PYTHONPATH=src .venv/bin/python -m pytest -q <focused generator suite>
PYTHONPATH=src .venv/bin/python -m pytest -q <focused certification suite>
PYTHONPATH=src .venv/bin/python -m pytest -q
```

Results:
- `compileall`: exit 0.
- Focused generator suite: `72 passed, 2 warnings in 1.53s`.
- Focused certification suite: `129 passed, 2 warnings in 1.10s`.
- Full suite: `1323 passed, 6 skipped, 2 xpassed, 250 warnings in 15.18s`.

Unverified edge:
- Stage 31-40 trace-signature warnings remain. The current repairs improve
  question surfaces and tests; they do not yet add the full semantic family
  diversity listed above.
