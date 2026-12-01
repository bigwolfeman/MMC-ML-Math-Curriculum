# Negative Operations v2 - Partial Implementation

**Date**: 2026-02-01
**Status**: Partially Complete (3 of 9 generators)
**Task**: Create v2 generators for negative number operations

## Summary

Implemented the first 3 of 9 negative number operation generators following the config-driven architecture. These generators handle operations with negative numbers, including addition/subtraction, multiplication/division, and comparisons.

## Files Created

### 1. `/src/olympiad_data/generators/arithmetic/negative_v2.py`

New module containing three generator classes:

#### NegativeAddSubGenerator (Stage 2y)
- **Purpose**: Addition and subtraction with negative numbers
- **Patterns**: 6 patterns with equal probability
  - `a + (−b)`: positive + negative
  - `(−a) + b`: negative + positive
  - `(−a) + (−b)`: negative + negative
  - `a − (−b)`: double negative
  - `(−a) − b`: negative minus positive
  - `(−a) − (−b)`: two negatives in subtraction
- **Operands**: 2-3 digit magnitudes (10-999)
- **Reasoning**: 3-step with sign simplification
- **Configuration**: Uses NEGATIVE_ADD_SUB_2Y_CONFIG

#### NegativeMulDivGenerator (Stage 2z)
- **Purpose**: Multiplication and division with negative numbers
- **Sign Patterns**: 3 patterns per operation
  - `pos_neg`: positive × negative = negative
  - `neg_pos`: negative × positive = negative
  - `neg_neg`: negative × negative = positive
- **Operations**: 50% multiplication, 50% division
- **Division**: Generates clean integer results (divisor × quotient = dividend)
- **Reasoning**: 3-step with sign rule explanation
- **Configuration**: Uses NEGATIVE_MUL_DIV_2Z_CONFIG

#### NegativeComparisonGenerator (Stage 2za)
- **Purpose**: Comparison operations with negative numbers
- **Operators**: All 6 comparison operators (<, >, ≤, ≥, =, ≠)
- **Patterns**: Strategic coverage
  - Negative vs positive
  - Negative vs negative
  - Negative vs zero
  - Equal negatives
  - Opposites (e.g., −45 and 45)
  - Diff = 1 (close values)
- **Magnitudes**: 2-4 digits (10-9999)
- **Result**: Boolean (0 for false, 1 for true)
- **Reasoning**: 2-step (comparison + result)
- **Configuration**: Uses NEGATIVE_COMPARISON_2ZA_CONFIG

### 2. `/src/olympiad_data/generators/config/arithmetic_stages.py`

Added three StageConfig definitions:

- **NEGATIVE_ADD_SUB_2Y_CONFIG**: 4 difficulty tiers scaling from 2-digit to full 2-3 digit range
- **NEGATIVE_MUL_DIV_2Z_CONFIG**: 4 difficulty tiers with quotient range controls for division
- **NEGATIVE_COMPARISON_2ZA_CONFIG**: 4 difficulty tiers scaling magnitude ranges

Updated `__all__` list to export the new configs.

## Key Design Decisions

### 1. Pattern-Based Generation
Unlike simple binary operations, negative number generators use pattern-based generation:
- Patterns are randomly selected from predefined sets
- Each pattern has specific sign placements
- This ensures comprehensive coverage of negative number scenarios

### 2. Not Subclassing BinaryOpGenerator
These generators inherit directly from `ProblemGenerator` instead of `BinaryOpGenerator` because:
- Pattern selection happens before operand generation
- Sign application is part of the pattern, not the operation
- Shape matrices are used as placeholders for validation, not direct operand sizing

### 3. Deterministic RNG Threading
All generators use the `_rng` parameter properly:
- Pattern selection uses `rng.choice()`
- Random value generation uses `rng.randint()`
- No use of global `random` module functions
- Ensures reproducibility for golden reference testing

### 4. Reasoning Strategy Names
Used string identifiers for reasoning strategies in configs:
- `"negative_sign_simplify"` for addition/subtraction
- `"negative_sign_rule"` for multiplication/division
- `"comparison_simple"` for comparisons

These don't correspond to existing strategy classes (those handle positive numbers), but follow the naming pattern for future implementation.

## Testing

All three generators were tested successfully:

```python
# Test NegativeAddSubGenerator
gen = NegativeAddSubGenerator(NEGATIVE_ADD_SUB_2Y_CONFIG)
problem = gen.generate(difficulty=0.5, _rng=random.Random(42))
# Result: $(−67) − (−22)$ = −45

# Test NegativeMulDivGenerator
gen = NegativeMulDivGenerator(NEGATIVE_MUL_DIV_2Z_CONFIG)
problem = gen.generate(difficulty=0.5, _rng=random.Random(42))
# Result: $836 ÷ (−38)$ = −22

# Test NegativeComparisonGenerator
gen = NegativeComparisonGenerator(NEGATIVE_COMPARISON_2ZA_CONFIG)
problem = gen.generate(difficulty=0.5, _rng=random.Random(42))
# Result: $291 ≠ −769$ = 1 (true)
```

All generators:
- Import successfully
- Instantiate with configs
- Generate valid problems
- Use deterministic RNG
- Produce correctly formatted output

## Remaining Work (6 of 9 generators)

### Negative Mixed Operations
These stages are similar patterns at different digit scales:
- **2zb**: 2-3 digit mixed ops (add/sub/mul/div with negatives)
- **2zd**: 4-5 digit mixed ops
- **2ze**: 6-7 digit mixed ops

Implementation approach:
- Could reuse single generator class with different configs
- Similar to existing Mixed2N, Mixed2O, Mixed2P pattern
- Random operation selection + random sign pattern
- 2-step reasoning (setup + result)

### PEMDAS with Negatives
These are more complex, involving 3 operands and expression trees:
- **2zc**: 1-2 digit PEMDAS with negatives
- **2zf**: 3-4 digit PEMDAS with negatives
- **2zg**: 5-6 digit PEMDAS with negatives

Implementation approach:
- Similar to existing PemdasNegative2zc, 2zf, 2zg classes
- Multiple expression patterns (10+ per stage)
- Pattern selection based on difficulty
- 3-4 step reasoning depending on complexity
- May need separate generator class or pattern-based approach

## Next Steps

1. **Implement remaining negative generators**:
   - Create NegativeMixedOpsGenerator for 2zb, 2zd, 2ze
   - Create PemdasNegativeGenerator for 2zc, 2zf, 2zg
   - Add configs to arithmetic_stages.py

2. **Register generators**:
   - Add registry decorators with v2 naming
   - Test registry lookups work

3. **Golden reference validation**:
   - Generate golden references for all 9 stages
   - Verify determinism across multiple runs
   - Check output format matches original generators

4. **Integration testing**:
   - Ensure all generators work with curriculum system
   - Test difficulty scaling
   - Verify problem type consistency

## Architecture Notes

### Why Pattern-Based?
Negative number operations require explicit sign placement that can't be captured by simple `a op b` formulas:
- `(−a) + b` is fundamentally different from `a + (−b)`
- Both must be covered for complete instruction
- Pattern enumeration ensures systematic coverage

### Config vs Implementation
The configs specify:
- Difficulty tier ranges (min_val, max_val, quot_min, quot_max, min_mag, max_mag)
- Reasoning strategy name (string identifier)
- Problem metadata (stage_id, domain, operation, problem_type)

The generator implementation:
- Pattern selection logic
- Sign application rules
- Operand generation constraints
- Reasoning step construction

This separation keeps configs declarative and generators focused on logic.

## Confidence Assessment

**Confidence: 8/10**

**Reasoning:**
- Implementation follows established patterns from modulus_v2.py
- All three generators tested and working correctly
- Deterministic RNG properly threaded
- Configs match original generator behavior

**Uncertainty:**
- Reasoning strategy names are placeholders (not connected to actual strategy classes)
- Haven't validated against golden references yet
- Remaining 6 generators may reveal additional complexity
- Registry integration not yet implemented
