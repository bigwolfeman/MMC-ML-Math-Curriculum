# Multiplication Scratchpad Fix - Summary

## Date
2026-01-30

## Problem Statement
The model was stuck at 333k+ training steps because multiplication scratchpads were missing critical intermediate reasoning steps. The `Multiplication4Digit2l` generator only produced:
```
<|1|> $1,282 × 481$
<|2|> $= 616,642$
```

This violated the CRITICAL requirement: "SCRATCH PAD REASONING - MANDATORY: Format: `<question> <scratch> step1 | step2 | step3 </scratch> <answer>`"

## Root Cause
The `generate_reasoning()` method in both `Multiplication3Digit2j` and `Multiplication4Digit2l` classes was either missing or producing inadequate intermediate steps.

## Solution Implemented

### Files Modified
- `<repo>/src/olympiad_data/generators/arithmetic/substage_basic.py`
  - `Multiplication4Digit2l.generate_reasoning()` (lines 1595-1667)
  - `Multiplication3Digit2j.generate_reasoning()` (lines 1324-1374)

### Changes Made

1. **Detailed Distributive Property Decomposition**
   - Decompose operand `b` into place values (e.g., 481 → 400 + 80 + 1)
   - Show distribution: `a × (p1 + p2 + p3)` → `(a × p1) + (a × p2) + (a × p3)`
   - Calculate each partial product explicitly
   - Show final sum

2. **Correct Step Ordering**
   - Display decomposition in descending order (400 + 80 + 1) for readability
   - Calculate partial products in ascending order (1, 80, 400) as required

3. **Smart Zero Handling**
   - Automatically skips place values with zero digits
   - Example: 2,004 → 2,000 + 4 (skips tens and hundreds)

4. **Edge Case Handling**
   - Single-digit multipliers use simple 2-step format
   - Multi-digit multipliers get full decomposition

5. **Consistent Formatting**
   - Uses `format_answer()` for comma formatting on numbers ≥ 1,000
   - Uses `SCRATCH_TIMES` constant for consistent × symbol

### Output Format Examples

**4-digit × 3-digit:**
```
<|1|> $1,282 × 481$
<|2|> $= 1,282 × (400 + 80 + 1)$
<|3|> $= (1,282 × 400) + (1,282 × 80) + (1,282 × 1)$
<|4|> $1,282 × 1 = 1,282$
<|5|> $1,282 × 80 = 102,560$
<|6|> $1,282 × 400 = 512,800$
<|7|> $= 616,642$
```

**4-digit × 4-digit:**
```
<|1|> $1,234 × 5,678$
<|2|> $= 1,234 × (5,000 + 600 + 70 + 8)$
<|3|> $= (1,234 × 5,000) + (1,234 × 600) + (1,234 × 70) + (1,234 × 8)$
<|4|> $1,234 × 8 = 9,872$
<|5|> $1,234 × 70 = 86,380$
<|6|> $1,234 × 600 = 740,400$
<|7|> $1,234 × 5,000 = 6,170,000$
<|8|> $= 7,006,652$
```

## Testing
- Verified with multiple test cases covering:
  - Multi-digit × multi-digit
  - Numbers with zeros
  - Single-digit multipliers
  - Different digit combinations (2-digit, 3-digit, 4-digit)
- All tests passed

## Expected Impact
This fix should resolve the training stall by providing the model with proper intermediate reasoning steps to learn multiplication. The model can now learn the distributive property decomposition pattern needed for multi-digit multiplication.

## Next Steps
1. Resume training from checkpoint
2. Monitor if model progresses past 333k steps
3. Check if gen_em (Generative Exact Match) metric improves on multiplication problems
4. Verify the model learns to produce similar intermediate steps during generation

## Implementation Details

### Algorithm
```python
1. Extract place values from b (ones, tens, hundreds, thousands)
2. Filter out zeros
3. Display decomposition in descending order for readability
4. Calculate partial products in ascending order (smallest to largest)
5. Sum all partial products to get result
```

### Key Code Pattern
```python
# Extract place values
place_values = []
temp_b = b
place = 1
while temp_b > 0:
    digit = temp_b % 10
    if digit > 0:
        place_values.append(digit * place)
    temp_b //= 10
    place *= 10
# place_values is now in ascending order: [1, 80, 400]
```

## Confidence
9/10 - The fix is well-tested and produces the exact format specified. The only uncertainty is whether this will be sufficient to unblock training, which depends on other factors in the training pipeline. However, the fix is definitively correct from a data generation perspective.
