# PEMDAS Substages Implementation Summary

## Overview
Implemented three substages for PEMDAS (Order of Operations) Stage 2.16, progressively introducing:
1. **2.16.1**: Basic addition/subtraction with multiplication (no division, no parentheses)
2. **2.16.2**: Adds division to the mix
3. **2.16.3**: Full PEMDAS with 3 operations and parentheses

## Files Modified

### 1. Configuration Files

#### `/src/olympiad_data/generators/config/arithmetic_stages/other.py`
Added three new stage configurations:

- **PEMDAS_1_2_DIGIT_1_CONFIG** (Stage 2.16.1)
  - Operand range: 1-20
  - Operations: 2 operations (+/−, ×)
  - `allow_division: False` - NO division
  - `allow_parentheses: False` (implicit) - NO parentheses

- **PEMDAS_1_2_DIGIT_2_CONFIG** (Stage 2.16.2)
  - Operand range: 1-50
  - Operations: 2 operations (+/−, ×, ÷)
  - `allow_division: True` - division now included

- **PEMDAS_1_2_DIGIT_3_CONFIG** (Stage 2.16.3)
  - Operand range: 1-99
  - Operations: 3 operations (+/−, ×, ÷)
  - `allow_division: True`
  - `allow_parentheses: True` - parentheses now included

#### `/src/olympiad_data/generators/config/arithmetic_stages/__init__.py`
Added imports and exports for the three new configs:
```python
PEMDAS_1_2_DIGIT_1_CONFIG
PEMDAS_1_2_DIGIT_2_CONFIG
PEMDAS_1_2_DIGIT_3_CONFIG
```

### 2. Generator Implementation

#### `/src/olympiad_data/generators/arithmetic/pemdas_v2.py`

**Modified base class `PEMDASGenerator.generate()` method:**
- Changed default for `allow_division` from `True` to `False`
- Changed default for `allow_parentheses` from `True` to `False`
- This ensures substages must explicitly enable features

**Added three new generator classes:**

1. **PEMDAS_1_2digit_1** (registered as `"pemdas_1_2digit_1"`)
   - Generates problems with +/−, × only
   - Problem types: `add_multiply`, `multiply_add`
   - Example: `5 + 3 × 4 = 17`

2. **PEMDAS_1_2digit_2** (registered as `"pemdas_1_2digit_2"`)
   - Adds division operations
   - Problem types: `add_multiply`, `multiply_add`, `div_add`, `add_div`, `left_to_right`
   - Example: `20 ÷ 4 + 7 = 12`

3. **PEMDAS_1_2digit_3** (registered as `"pemdas_1_2digit_3"`)
   - Full PEMDAS with parentheses and 3 operations
   - Problem types: All types including `parentheses` and `three_operations`
   - Examples:
     - `(7 + 3) × 4 = 40`
     - `12 + 8 × 5 − 3 = 49`

**Updated __all__ export list** to include the three new classes.

## Problem Type Progression

| Substage | Operations | num_ops | Patterns | Operand Range |
|----------|-----------|---------|----------|---------------|
| 2.16.1 | +/− and × | 2 | `a + b × c`, `a × b + c` | 1-20 |
| 2.16.2 | adds ÷ | 2 | All 2-op patterns including `a ÷ b + c`, `a × b ÷ c` | 1-50 |
| 2.16.3 | all + parens | 3 | All patterns including `(a + b) × c`, `a + b × c − d` | 1-99 |

## Key Design Decisions

1. **Explicit Feature Flags**: Features like `allow_division` and `allow_parentheses` must be explicitly enabled in config (default `False`)

2. **Symbol Consistency**:
   - Scratchpads use FIXED UTF-8 symbols: ×, ÷, −, +
   - Question templates use spin functions for variety: \times/×/*, \div/÷//, etc.

3. **Progressive Complexity**:
   - 2.16.1: Foundation with just × (no division confusion)
   - 2.16.2: Adds ÷ (introduces all 4 operations)
   - 2.16.3: Adds parentheses and 3-op (full PEMDAS)

4. **Scratchpad Format**: All substages use consistent step-by-step format:
   ```
   $expression$
   First: $operation = result$
   Then: $operation = result$
   [Finally: $operation = result$]  # For 3-op problems
   $= final_result$
   ```

## Sample Problems

### 2.16.1 (Basic)
```
Question: Compute 15 + 9 × 4?
Steps:
  15 + 9 × 4
  First: 9 × 4 = 36
  Then: 15 + 36 = 51
  = 51
Answer: 51
```

### 2.16.2 (With Division)
```
Question: Compute 10 ÷ 2 + 46?
Steps:
  10 ÷ 2 + 46
  First: 10 ÷ 2 = 5
  Then: 5 + 46 = 51
  = 51
Answer: 51
```

### 2.16.3 (With Parentheses)
```
Question: Compute (73 + 74) × 10?
Steps:
  (73 + 74) × 10
  First (parentheses): 73 + 74 = 147
  Then: 147 × 10 = 1,470
  = 1,470
Answer: 1,470
```

### 2.16.3 (Three Operations)
```
Question: Compute 74 + 2 × 13 − 33?
Steps:
  74 + 2 × 13 − 33
  First (multiply): 2 × 13 = 26
  Then (add): 74 + 26 = 100
  Finally (subtract): 100 − 33 = 67
  = 67
Answer: 67
```

## Testing

Run verification script:
```bash
python verify_pemdas_substages.py
```

Generate advanced examples:
```bash
python show_advanced_2163.py
```

## Generator Registry

All three substages are registered and accessible:
```python
from olympiad_data.generators.registry import GeneratorRegistry

gen1 = GeneratorRegistry.get("pemdas_1_2digit_1")  # 2.16.1
gen2 = GeneratorRegistry.get("pemdas_1_2digit_2")  # 2.16.2
gen3 = GeneratorRegistry.get("pemdas_1_2digit_3")  # 2.16.3

# Generate problems
problem = gen1.generate(difficulty=0.5)
```

## Notes

- All division operations ensure integer results (clean division)
- Subtraction results stay positive
- Numbers are comma-formatted when ≥ 1,000
- Symbol spinning provides training variety (LaTeX, UTF-8, ASCII)
