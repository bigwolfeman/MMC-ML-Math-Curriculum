# Generator Refactor Implementation Context

## Current Status (2026-02-01)
- Phases 1-4: COMPLETED
- Phase 5 (Addition v2): IN PROGRESS - configs done, need implementation
- Phase 6 (Modulus v2): COMPLETED - 2e implemented and tested
- Phase 6 (Negative ops v2): PARTIALLY COMPLETED - 2y, 2z, 2za implemented (3 of 9)
- Phase 6 (Other operations): PENDING

**IMPORTANT**: Training is running with current code. Do NOT modify substage_basic.py.
Golden contract tests have some failures due to non-determinism in original generators.
Focus on v2 implementations that will be deterministic via _rng parameter.

## Project Overview
Refactoring 32 arithmetic generators from monolithic `substage_basic.py` (~3800 lines) into modular, config-driven architecture.

## Completed Work (Phases 1-4)

### Phase 1-2: Setup
- `tests/golden/` - 32 golden reference JSON files generated
- `tests/generators/` - Test infrastructure with conftest.py and helpers.py
- `scripts/generate_golden_refs.py` - Golden reference generator script

### Phase 3: Golden References
- All 32 generators have golden reference files in tests/golden/
- Format: `{generator_name}.json` with 100 problems each, seeds 0-99

### Phase 4: Infrastructure
- `src/olympiad_data/generators/config/types.py` - OperandShape, ShapeMatrix, DifficultyTier, StageConfig dataclasses
- `src/olympiad_data/generators/config/__init__.py` - Exports all config types
- `src/olympiad_data/generators/reasoning/arithmetic.py` - CarryPatternStrategy, BorrowPatternStrategy, DistributiveStrategy, VerifyFactorizationStrategy
- `src/olympiad_data/generators/reasoning/__init__.py` - ReasoningStrategy protocol
- `src/olympiad_data/generators/arithmetic/binary_op.py` - BinaryOpGenerator base class

### Partial Phase 5: Addition Configs
- `src/olympiad_data/generators/config/arithmetic_stages.py` - ADDITION_2A_CONFIG, ADDITION_2F_CONFIG, ADDITION_2H_CONFIG defined

### Phase 6 Partial: Modulus Implementation (COMPLETED)
- `src/olympiad_data/generators/config/arithmetic_stages.py` - MODULUS_2E_CONFIG added
- `src/olympiad_data/generators/arithmetic/modulus_v2.py` - ModulusGenerator implementation
  - Extends BinaryOpGenerator with modulus-specific constraints
  - Ensures divisor >= 2 and dividend > divisor
  - Uses ModulusDecomposeStrategy for reasoning
  - Registered as "modulus_2e_v2"
- Tested and validated across multiple seeds and difficulty levels
- See: `Ai-notes/2026-02-01/generator-refactor/modulus-v2-implementation.md` for details

### Phase 6 Partial: Negative Operations Implementation (PARTIALLY COMPLETED)
- `src/olympiad_data/generators/config/arithmetic_stages.py` - Added configs:
  - NEGATIVE_ADD_SUB_2Y_CONFIG (stage 2y)
  - NEGATIVE_MUL_DIV_2Z_CONFIG (stage 2z)
  - NEGATIVE_COMPARISON_2ZA_CONFIG (stage 2za)
- `src/olympiad_data/generators/arithmetic/negative_v2.py` - Created with 3 generators:
  - **NegativeAddSubGenerator**: Addition/subtraction with negative numbers (2y)
    - Pattern-based generation (6 patterns: a+(−b), (−a)+b, etc.)
    - 3-step reasoning with sign simplification
    - Difficulty tiers for 2-3 digit magnitudes
  - **NegativeMulDivGenerator**: Multiplication/division with negative numbers (2z)
    - Sign pattern generation (pos_neg, neg_pos, neg_neg)
    - 3-step reasoning with sign rules
    - Clean division generation (integer results only)
  - **NegativeComparisonGenerator**: Comparison operations with negatives (2za)
    - All comparison operators (<, >, ≤, ≥, =, ≠)
    - Strategic pattern coverage (neg vs pos, neg vs neg, opposites, etc.)
    - Returns boolean results (0 or 1)
- **Status**: 3 of 9 negative generators implemented
- **Remaining**: 2zb, 2zc, 2zd, 2ze, 2zf, 2zg
  - Negative mixed ops (2zb, 2zd, 2ze): Similar pattern at different digit scales
  - PEMDAS with negatives (2zc, 2zf, 2zg): Complex 3-operand expressions
- All generators tested and working with _rng parameter for determinism
- NOT registered in registry yet (v2 naming pattern to be applied later)

## Remaining Work

### Phase 5: Complete Addition Migration
1. Create `src/olympiad_data/generators/arithmetic/addition_v2.py`:
   - AdditionGenerator(BinaryOpGenerator) implementation
   - Factory function `create_addition_generator(stage_id)`
   - Register under v2 names first, then swap
2. Create cross-validation test in `tests/test_addition_migration.py`
3. Verify golden contracts pass after swap

### Phase 6: Remaining Operation Families
Each family needs:
- Stage configs in arithmetic_stages.py
- Generator v2 implementation
- Registry swap

Families:
- Subtraction: 2b, 2g, 2i (non-commutative, BorrowPatternStrategy) - configs added
- Multiplication: 2c, 2c2, 2c3, 2c4, 2j, 2l (commutative, DistributiveStrategy)
- Division: 2d, 2k, 2m (non-commutative, VerifyFactorizationStrategy)
- Modulus: 2e (non-commutative) - ✅ COMPLETED
- Mixed: 2n, 2o, 2p (multi-operation)
- Comparison: 2u, 2v, 2w, 2x
- Negative: 2y, 2z, 2za, 2zb, 2zc, 2zd, 2ze, 2zf, 2zg
  - ✅ 2y (negative_add_sub) - COMPLETED
  - ✅ 2z (negative_mul_div) - COMPLETED
  - ✅ 2za (negative_comparison) - COMPLETED
  - ❌ 2zb, 2zd, 2ze (negative_mixed_ops) - PENDING
  - ❌ 2zc, 2zf, 2zg (pemdas_negative) - PENDING

### Phase 7-8: Polish
- Shape coverage tests
- Documentation
- Deprecation warnings
- Final verification

## Key Files to Read

1. **Spec**: `specs/1-generator-refactor/spec.md` - FR-2, FR-3 are critical (deterministic shape coverage, commutation)
2. **Data Model**: `specs/1-generator-refactor/data-model.md` - ShapeMatrix, is_commutative flag
3. **Contracts**: `specs/1-generator-refactor/contracts/generator-interface.md` - Golden reference format
4. **Existing Code**: `src/olympiad_data/generators/arithmetic/substage_basic.py` - Original 32 generators to match

## Architecture Summary

### Shape Matrix (Enumerated Coverage)
```python
ShapeMatrix(
    shapes=(OperandShape(4, 4), OperandShape(4, 3), OperandShape(4, 2), OperandShape(4, 1)),
    is_commutative=True,  # True for +, *; False for -, /
)
```

### Generator Pattern
```python
class AdditionGenerator(BinaryOpGenerator):
    def _compute(self, a: int, b: int) -> int:
        return a + b

    def _get_symbol(self, rng) -> str:
        return spin_plus(rng)

    def _get_scratchpad_symbol(self) -> str:
        return SCRATCH_PLUS
```

### Registry Pattern
```python
@GeneratorRegistry.register("addition_substage_2a")
def _():
    return AdditionGenerator(ADDITION_2A_CONFIG, CarryPatternStrategy())
```

## Important Constraints

1. **Golden Contract**: New generators MUST produce identical output to originals for same RNG seed
2. **Backward Compatibility**: All existing registry names must continue working
3. **Non-Commutative Boundary**: Subtraction/Division MUST NOT commute (avoids negative/fractional results)
4. **No Breaking Changes**: Training is running - don't modify substage_basic.py behavior

## Test Commands

```bash
# Verify golden contracts
python scripts/generate_golden_refs.py --verify

# Run specific test
pytest tests/test_golden_contracts.py -v

# Check a single generator
pytest tests/test_golden_contracts.py::test_golden_contract[addition_substage_2a] -v
```
