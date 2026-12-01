# Substages 2.29.1, 2.29.2, 2.29.3 Implementation

Implementation of negative mixed operations with 4-5 digit numbers, broken into three focused substages.

## Overview

| Substage | Operations | Focus | Magnitude Range |
|----------|------------|-------|-----------------|
| 2.29.1 | + / − only | Sign simplification | 1,000-99,999 |
| 2.29.2 | × only | Negative multiplication rule | 1,000-9,999 × 2-99 |
| 2.29.3 | ÷ + all mixed | Division sign rule, then mix all | dividends to 99,999 |

## Implementation Details

### Location
File: `src/olympiad_data/generators/arithmetic/substage_basic.py`

### Generator Classes

1. **NegativeMixed229_1** (registered as `"negative_mixed_2.29.1"`)
   - Stage property: `"2.29.1"`
   - Operations: Addition and subtraction only
   - Shows sign simplification when subtracting negatives: `a − (−b) = a + b`

2. **NegativeMixed229_2** (registered as `"negative_mixed_2.29.2"`)
   - Stage property: `"2.29.2"`
   - Operations: Multiplication only
   - Shows explicit sign rules in scratchpad

3. **NegativeMixed229_3** (registered as `"negative_mixed_2.29.3"`)
   - Stage property: `"2.29.3"`
   - Operations: All four operations (randomly selected)
   - Division shows sign rule + long division steps

## Sample Problems

### Substage 2.29.1: Addition/Subtraction

**Example 1 (Simple addition):**
```
Question: {{COMPUTE_QUERY}} $−34,054 + 76,840$?

Scratchpad:
<|1|> $−34,054 + 76,840$
<|2|> $= 42,786$

Answer: 42,786
```

**Example 2 (Sign simplification):**
```
Question: {{COMPUTE_QUERY}} $52,664 − −13,841$?

Scratchpad:
<|1|> $52,664 − −13,841$
<|2|> $52,664 + 13,841$
<|3|> $= 66,505$

Answer: 66,505
```

### Substage 2.29.2: Multiplication

**Example 1 (Negative × Negative):**
```
Question: {{COMPUTE_QUERY}} $−5,380 × −22$?

Scratchpad:
<|1|> $−5,380 × −22$
<|2|> $(−) × (−) = (+)$
<|3|> $= 118,360$

Answer: 118,360
```

**Example 2 (Positive × Negative):**
```
Question: {{COMPUTE_QUERY}} $2,594 × −26$?

Scratchpad:
<|1|> $2,594 × −26$
<|2|> $(+) × (−) = (−)$
<|3|> $= −67,444$

Answer: −67,444
```

### Substage 2.29.3: Division + All Mixed

**Example 1 (Division with negative ÷ negative):**
```
Question: {{COMPUTE_QUERY}} $−24,108 ÷ −164$?

Scratchpad:
<|1|> $−24,108 ÷ −164$
<|2|> $(−) ÷ (−) = (+)$
<|3|> $241 ÷ 164 = 1$, $164 × 1 = 164$, $241 − 164 = 77$
<|4|> $770 ÷ 164 = 4$, $164 × 4 = 656$, $770 − 656 = 114$
<|5|> $1,148 ÷ 164 = 7$, $164 × 7 = 1,148$, $1,148 − 1,148 = 0$
<|6|> $= 147$

Answer: 147
```

**Example 2 (Subtraction with double negative):**
```
Question: {{COMPUTE_QUERY}} $−74,350 − −64,541$?

Scratchpad:
<|1|> $−74,350 − −64,541$
<|2|> $−74,350 + 64,541$
<|3|> $= −9,809$

Answer: −9,809
```

**Example 3 (Multiplication with sign rule):**
```
Question: {{COMPUTE_QUERY}} $4 × −1,828$?

Scratchpad:
<|1|> $4 × −1,828$
<|2|> $(+) × (−) = (−)$
<|3|> $= −7,312$

Answer: −7,312
```

## Key Design Features

### 2.29.1: Addition/Subtraction
- **Focus**: Sign simplification
- **Pattern**: When `a − (−b)`, show intermediate step: `a + b`
- **Range**: Both operands 1,000 to 99,999
- **Commutative**: Addition only (not subtraction)

### 2.29.2: Multiplication
- **Focus**: Sign rules for multiplication
- **Pattern**: Always show sign rule: `(−) × (−) = (+)`, `(−) × (+) = (−)`, etc.
- **Range**: 1,000-9,999 × 2-99
- **Commutative**: Yes (randomly swap operands)

### 2.29.3: Division + Mixed
- **Focus**: Division with sign rules, then random from all operations
- **Division pattern**: Sign rule + long division steps on absolute values
- **Range**: Dividends up to 99,999
- **Operations**: Random selection from +, −, ×, ÷

## Usage

### Direct instantiation:
```python
from olympiad_data.generators.registry import GeneratorRegistry

gen1 = GeneratorRegistry.get("negative_mixed_2.29.1")
gen2 = GeneratorRegistry.get("negative_mixed_2.29.2")
gen3 = GeneratorRegistry.get("negative_mixed_2.29.3")

problem = gen1.generate(difficulty=0.5)
```

### Stage lookup:
```python
from olympiad_data.generators.registry import GeneratorRegistry

generators = GeneratorRegistry.for_stage("2.29.1", instantiate=True)
```

## Validation

Run verification script:
```bash
python verify_substages_2_29.py
```

All generators:
- ✓ Register correctly with the GeneratorRegistry
- ✓ Return correct stage property (2.29.1, 2.29.2, 2.29.3)
- ✓ Generate valid problems
- ✓ Pass validation
- ✓ Follow symbol guidelines (SCRATCH_* constants in scratchpads)
- ✓ Use _format_negative() for consistent number formatting

## Implementation Notes

1. **Helper function used**: `_format_negative(n)` from substage_basic.py
   - Formats negative numbers with UTF-8 minus sign (−)
   - Uses `format_answer()` for comma-separated formatting

2. **Symbol usage**:
   - Scratchpads use SCRATCH_TIMES, SCRATCH_DIV, SCRATCH_MINUS, SCRATCH_PLUS
   - Questions use spin_times(), spin_div() for variation

3. **Long division**:
   - Uses `_make_long_division_steps()` helper for division problems
   - Shows step-by-step long division on absolute values
   - Applies sign rule separately

4. **Scratchpad patterns**:
   - Sign simplification: Show intermediate step for `a − (−b) → a + b`
   - Sign rules: Explicitly state rule before computation
   - Long division: Full breakdown of division process
