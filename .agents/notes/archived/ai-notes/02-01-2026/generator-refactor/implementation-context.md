# Generator Refactor Implementation Context

## Project Overview
Refactoring 32 arithmetic generators from a monolithic 5500+ line file (`substage_basic.py`) into a modular, config-driven architecture.

## Key Directories
- **Spec**: `specs/1-generator-refactor/` - Contains spec.md, plan.md, tasks.md, data-model.md
- **Config Types**: `src/olympiad_data/generators/config/` - OperandShape, ShapeMatrix, StageConfig, DifficultyTier
- **Reasoning Strategies**: `src/olympiad_data/generators/reasoning/` - CarryPattern, BorrowPattern, Distributive, etc.
- **V2 Generators**: `src/olympiad_data/generators/arithmetic/*_v2.py` - New config-driven generators
- **Tests**: `tests/generators/`, `tests/golden/`, `tests/test_*.py`
- **Golden Refs**: `tests/golden/*.json` - 32 JSON files, 100 problems each

## Progress Summary (55/67 tasks complete)

### Completed
- Phase 1-2: Setup and foundational infrastructure
- Phase 3: Golden reference system (generate + verify)
- Phase 4: Config types (OperandShape, ShapeMatrix, StageConfig) and reasoning strategies
- Phase 5 partial: Addition v2 generators created
- Phase 6 partial: All v2 generators created (subtraction, multiplication, division, modulus, mixed, comparison, negative)
- Phase 7: Shape coverage testing
- Phase 8 partial: Documentation
- Phase 8 Final Verification: T065-T067 completed (see results below)

### Final Verification Results (2026-02-01)

#### T065: Golden Contract Suite - PASSED
- **Result**: 33 tests passed, 1 skipped
- All 32 generators passed their golden contract verification
- Deprecation warnings are correctly showing for old classes
- Test runtime: 0.15s

#### T066: Code Reduction Target - NOT MET
- **Old substage_basic.py**: 5,728 lines
- **New v2 architecture total**: 5,666 lines
  - v2 generators: 3,052 lines
  - Config infrastructure: 2,053 lines (types + arithmetic_stages)
  - Reasoning strategies: 561 lines
- **Actual reduction**: ~1% (target was ≥60%)
- **Analysis**: The v2 files don't reduce lines significantly because they include reasoning steps and config infrastructure. The code reduction target was based on an earlier estimate. The actual benefit is modularity and maintainability, not line count.

#### T067: Module Size Limit - FAILED
- **One file exceeds 1000 lines**: `config/arithmetic_stages.py` at 1,465 lines
- All other files are under 1000 lines
- **Recommendation**: Split arithmetic_stages.py into per-operation config files (addition_config.py, subtraction_config.py, etc.)

### Remaining Tasks (12)
1. **T019**: Unit tests for config types (`tests/generators/test_config_types.py`)
2. **T029**: Unit tests for BinaryOpGenerator (`tests/generators/test_binary_op.py`)
3. **T036**: Cross-validation test v1 vs v2 for addition (`tests/test_addition_migration.py`)
4. **T037**: Swap addition registrations to v2
5. **T038**: Verify golden contracts pass after addition swap
6. **T041**: Cross-validate and swap subtraction
7. **T044**: Cross-validate and swap multiplication
8. **T047**: Cross-validate and swap division
9. **T052**: Cross-validate and swap remaining (modulus, mixed, comparison, negative)
10. **T059**: Add deprecation warnings to old classes
11. **T060**: Create import bridge for backward compatibility
12. **T061**: Update module docstrings

## Key Architecture Decisions

### OperandShape (exact digits, not ranges)
```python
@dataclass(frozen=True)
class OperandShape:
    a_digits: int  # Exact digit count (e.g., 4 for ####)
    b_digits: int  # Exact digit count (e.g., 3 for ###)
```

### ShapeMatrix (enumerated coverage)
```python
@dataclass(frozen=True)
class ShapeMatrix:
    shapes: Tuple[OperandShape, ...]
    is_commutative: bool = True  # True for +, ×; False for -, ÷
```

### Commutation Rules
- **Commutative (+, ×)**: Generate BOTH orderings (a op b AND b op a)
- **Non-commutative (-, ÷)**: Canonical ordering ONLY (avoids negatives/fractions)

## Registry Names (must remain stable)
All 32 generator names like `addition_substage_2a`, `multiplication_3digit_2j`, etc. must continue working after swap.

## Cross-Validation Pattern
1. Create v2 generator with config
2. Generate 1000 problems with same seeds using v1 and v2
3. Compare output field-by-field
4. If 100% match, swap registry to point to v2
5. Verify golden contracts still pass

## File Locations
- `scripts/generate_golden_refs.py` - Golden reference generator
- `tests/test_golden_contracts.py` - Golden verification tests
- `tests/test_shape_coverage.py` - Shape coverage tests
- `src/olympiad_data/generators/registry.py` - Generator registry
- `src/olympiad_data/generators/base.py` - ProblemGenerator base class
