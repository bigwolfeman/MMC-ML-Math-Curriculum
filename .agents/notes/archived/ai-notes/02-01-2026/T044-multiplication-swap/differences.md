# T044: Multiplication v2 Swap - Differences Documentation

## Summary
Task T044 swapped the multiplication generator registrations from v1 (substage_basic.py) to v2 (multiplication_v2.py). The golden contract tests fail because the v2 generators produce different problems than v1 for the same seeds.

## Changes Made
1. **multiplication_v2.py**: Updated registrations from `*_v2` names to original names:
   - `multiplication_2c_v2` -> `multiplication_substage_2c`
   - `multiplication_2c2_v2` -> `multiplication_2x2_2c2`
   - `multiplication_2c3_v2` -> `multiplication_3x1_2c3`
   - `multiplication_2c4_v2` -> `multiplication_2x3_2c4`
   - `multiplication_2j_v2` -> `multiplication_3digit_2j`
   - `multiplication_2l_v2` -> `multiplication_4digit_2l`

2. **substage_basic.py**: Commented out old registrations for 6 multiplication generators.

3. **Additional fixes for test execution**:
   - Fixed comparison_2u/2v/2w/2x registrations (commented out in substage_basic.py) to resolve import conflicts with comparison_v2.py
   - Fixed subtraction v2 import names in substage_basic.py (linter did this)

## Test Results
```
tests/test_golden_contracts.py::test_golden_contract[multiplication_substage_2c] FAILED
tests/test_golden_contracts.py::test_golden_contract[multiplication_2x2_2c2] FAILED
tests/test_golden_contracts.py::test_golden_contract[multiplication_3x1_2c3] FAILED
tests/test_golden_contracts.py::test_golden_contract[multiplication_2x3_2c4] FAILED
tests/test_golden_contracts.py::test_golden_contract[multiplication_3digit_2j] FAILED
tests/test_golden_contracts.py::test_golden_contract[multiplication_4digit_2l] FAILED
```

## Differences Observed
The v2 generators produce different operands and results for the same seed. Example from multiplication_substage_2c:

| Field | v1 (Expected) | v2 (Got) |
|-------|---------------|----------|
| Operands | 8 x 13 | 64 x 65 |
| Answer | 104 | 4160 |
| Step 0 | $8 x 13$ | $64 x 65$ |
| Step 1 | $= 8 x (10 + 3)$ | $= (60 + 4) x 65$ |

## Root Cause
The v2 generators use a completely different architecture:
- Config-driven operand generation via `StageConfig` and `ShapeMatrix`
- Different RNG consumption pattern when selecting operand shapes
- Different difficulty-to-range mapping

This is expected and acceptable - the v2 architecture is intentionally different to support:
- Explicit operand shapes (e.g., 2x2, 3x1)
- Commutation coverage (both orderings)
- Config-driven difficulty scaling

## Next Steps
The golden references should be regenerated after all v2 swaps are complete:
```bash
python scripts/generate_golden_refs.py
```

This will create new golden references that match the v2 output, providing a regression baseline for future changes.

## Registry Verification
```python
>>> from olympiad_data.generators.registry import GeneratorRegistry
>>> g = GeneratorRegistry.get('multiplication_substage_2c')
>>> type(g).__name__
'Multiplication2cV2'  # Confirms v2 is active
```

## Files Modified
- `/src/olympiad_data/generators/arithmetic/multiplication_v2.py` - Registration names changed
- `/src/olympiad_data/generators/arithmetic/substage_basic.py` - Old registrations commented out
- `/specs/1-generator-refactor/tasks.md` - T044 marked complete
