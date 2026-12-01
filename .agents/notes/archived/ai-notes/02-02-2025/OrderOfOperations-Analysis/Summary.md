# OrderOfOperationsGenerator: Executive Summary

## TL;DR

The `order_of_operations` generator is **working but incomplete**. It generates valid PEMDAS problems but only tests a narrow subset of order-of-operations concepts.

## What's Working

✓ Multiplication before addition: `2 + 3 × 4` → 14
✓ Multiplication before subtraction: `10 + 3 × 4 - 1` → 21
✓ Parentheses override precedence: `(2 + 3) × 4` → 20
✓ Detailed reasoning steps with multiplication decomposition
✓ Configurable difficulty via `max_digits` parameter

## Critical Missing Features

### 1. Division (HIGH PRIORITY)
**Status:** Completely absent despite docstring claiming support

The docstring promises: `"Calculate $12 \\div 3 + 2 \\times 4$?" → 12`

**Reality:** No division operations generated. Tested 50+ problems across all difficulty levels - zero division symbols found.

**Impact:** Cannot test whether students know:
- Division before addition/subtraction
- Left-to-right evaluation (`12 ÷ 3 × 2` = 8, not 2)

### 2. Left-to-Right Precedence (HIGH PRIORITY)
**Status:** Not implemented

Missing critical tests like:
- `12 ÷ 3 × 2` → 8 (common error: evaluating as 12 ÷ 6 = 2)
- `6 × 2 ÷ 3` → 4
- `2 × 3 × 4` → 24

**Impact:** Doesn't test same-precedence evaluation rules, a major PEMDAS concept.

### 3. Complex Expressions (MEDIUM PRIORITY)
**Status:** Limited to 2-3 operations

Missing:
- Nested parentheses: `((2 + 3) × 4) - 1`
- Multiple parentheses: `(2 + 3) × (4 + 5)`
- Division with parentheses: `12 ÷ (2 + 2)`

## Comparison with PemdasNegative Generators

The codebase has more complete PEMDAS generators for advanced stages:

| Feature | OrderOfOperations | PemdasNegative2zc |
|---------|------------------|-------------------|
| Division | ✗ | ✓ |
| Pattern variety | 4 types | 10+ types |
| Negative numbers | ✗ | ✓ |
| Long division steps | ✗ | ✓ |

**Finding:** PemdasNegative generators already implement division and more diverse patterns. They use `_make_long_division_steps()` helper that could be borrowed.

## Recommendation

**Quick fix (2-3 hours):**
1. Fix misleading docstring
2. Add division support by borrowing from PemdasNegative code
3. Add 2-3 new problem types: `div_add`, `add_div`, `mul_div`

**Complete fix (8-12 hours):**
1. All of above
2. Add left-to-right precedence testing
3. Add nested/multiple parentheses
4. Enhance difficulty scaling

## File Location

`<repo>/src/olympiad_data/generators/arithmetic/mixed.py`

Lines 123-570: OrderOfOperationsGenerator class

## Related Code

- `substage_basic.py` lines 512-782: PemdasNegative2zc (has division implementation)
- `substage_basic.py` lines 98-151: `_make_long_division_steps()` helper function
