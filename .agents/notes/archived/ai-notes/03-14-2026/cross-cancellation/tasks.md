# Cross-Cancellation Implementation Tasks

## Task 1: Add cross_cancel helper to reasoning/fractions.py
- Add `_cross_cancel(n1, d1, n2, d2)` helper function
- Returns (n1', d1', n2', d2', cancels_list)
- cancels_list: list of tuples describing what was cancelled

## Task 2: Modify FractionMulStrategy
- After setup step, call _cross_cancel
- For each cancel: add step showing gcd and arrow to new expression
- Use cancelled values for compute_num/compute_den/compute steps
- Post-multiply gcd/simplify still applies (for residual factors)

## Task 3: Modify FractionDivStrategy
- After flip step, call _cross_cancel on the flipped multiplication
- Same pattern as mul: show cancel steps, then multiply reduced values

## Task 4: Modify MixedNumberConvertStrategy (core_v2.py)
- For mul/div paths: add cross-cancel after improper conversion
- Needs cross-cancel on the improper fractions before multiplying

## Task 5: Modify NegativeFractionMulDivGenerator (negative_v2.py)
- Has its OWN inline reasoning (not delegating to strategies)
- Add cross-cancel on absolute values before multiply step

## Task 6: Update generators to pass cross-cancel data
- ScaledDenomMulDivGenerator: recompute result after cross-cancel
- MixedNumberMulDivGenerator: recompute result after cross-cancel
- NegativeFractionMulDivGenerator: recompute result after cross-cancel

## Task 7: Verify output ✅
- 300 samples across all 6 affected stages: 0 errors
- 200 deep-verified answer consistency checks: 0 mismatches
- 58% of all samples benefit from cross-cancellation
- 153/154 existing tests pass (1 pre-existing failure in stage 7 mapping)
- Trace continuity verified: cancelled values match subsequent multiply steps

## Stages affected:
- 3.7.1 (mixed mul/div) — Task 4
- 3.9 (2-digit denom mul/div) — Tasks 2, 3
- 3.11.1-3 (3-digit denom mul/div) — Tasks 2, 3
- 3.15.2 (negative mul/div) — Task 5
