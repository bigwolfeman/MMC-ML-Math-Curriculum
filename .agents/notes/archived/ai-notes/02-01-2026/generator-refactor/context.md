# Generator Refactor Context for Subagents

## Project Location
- Root: `<repo>`
- Spec: `specs/1-generator-refactor/`
- Source: `src/olympiad_data/generators/`
- Tests: `tests/generators/`

## PYTHONPATH Required
Always use: `PYTHONPATH=<repo>/src python3`

## What's Already Done

### Phase 1-4 (Complete)
1. **Config Types** (`src/olympiad_data/generators/config/types.py`)
   - `OperandShape` - exact digit counts
   - `ShapeMatrix` - enumerated shapes with `is_commutative`
   - `DifficultyTier` - threshold->params mapping
   - `StageConfig` - complete stage configuration

2. **Reasoning Strategies** (`src/olympiad_data/generators/reasoning/arithmetic.py`)
   - `CarryPatternStrategy` (addition)
   - `BorrowPatternStrategy` (subtraction)
   - `DistributiveStrategy` (multiplication)
   - `LongDivisionStrategy` (division)
   - `VerifyFactorizationStrategy` (division)
   - `ModulusDecomposeStrategy` (modulus)
   - `SimpleComputeStrategy` (comparison)

3. **BinaryOpGenerator** (`src/olympiad_data/generators/arithmetic/binary_op.py`)
   - Base class for all v2 generators
   - Handles RNG threading, shape selection, commutation

4. **Stage Configs** (`src/olympiad_data/generators/config/arithmetic_stages.py`)
   - All arithmetic stage configurations defined

### Phase 5-6 (Partially Complete)
V2 generators created and importing:
- `addition_v2.py` - AdditionGenerator ✓
- `subtraction_v2.py` - SubtractionGenerator ✓
- `multiplication_v2.py` - MultiplicationGenerator ✓
- `division_v2.py` - DivisionGenerator ✓
- `modulus_v2.py` - ModulusGenerator ✓
- `comparison_v2.py` - ComparisonGenerator ✓
- `mixed_v2.py` - MixedOpsGenerator ✓
- `negative_v2.py` - NegativeOpsGenerator (IMPORT ERROR - needs fix)

### Test Infrastructure
- `tests/generators/conftest.py` - pytest fixtures
- `tests/generators/helpers.py` - helper functions
- `tests/test_golden_contracts.py` - golden reference tests

## What's NOT Done

### Critical Remaining Work

1. **Fix negative_v2.py** - Import error, class not exported properly

2. **Cross-validation tests** - Need to verify v2 generators match v1 output
   - File: `tests/test_addition_migration.py` (and similar for others)
   - Must verify 1000 problems match between v1 and v2

3. **Registration swap** - V2 generators need to replace v1 in registry
   - Currently registered as `addition_2a_v2` etc.
   - Need to swap to replace `addition_substage_2a` etc.

4. **Golden reference generation** - Need `scripts/generate_golden_refs.py`
   - Generate 100 problems per generator with fixed seeds
   - Store in `tests/golden/{generator_name}.json`

5. **Shape coverage tests** (`tests/test_shape_coverage.py`)
   - `test_shape_coverage()` - verify all shapes appear
   - `test_commutation_coverage()` - verify both orderings
   - `tests/expected_shapes.py` - define expected shapes per generator

6. **Documentation** (`docs/generator-architecture.md`)
   - Architecture guide
   - How to add new stages
   - How to create custom strategies

7. **Deprecation warnings** in `substage_basic.py`

8. **Update tasks.md** - Mark completed tasks with [X]

## Key Files to Reference

- Spec: `specs/1-generator-refactor/spec.md`
- Tasks: `specs/1-generator-refactor/tasks.md`
- Contracts: `specs/1-generator-refactor/contracts/generator-interface.md`
- Data model: `specs/1-generator-refactor/data-model.md`

## Testing Commands

```bash
# Run all generator tests
PYTHONPATH=<repo>/src pytest tests/generators/ -v

# Run golden contract tests
PYTHONPATH=<repo>/src pytest tests/test_golden_contracts.py -v

# Quick import check
PYTHONPATH=<repo>/src python3 -c "from olympiad_data.generators.registry import GeneratorRegistry; print(GeneratorRegistry.list_all())"
```

## 32 Generator Names (from substage_basic.py)
```
addition_substage_2a, subtraction_substage_2b, multiplication_substage_2c,
division_substage_2d, modulus_substage_2e, addition_3digit_2f,
subtraction_3digit_2g, addition_4digit_2h, subtraction_4digit_2i,
multiplication_3digit_2j, division_3digit_2k, multiplication_4digit_2l,
division_4digit_2m, mixed_ops_2n, mixed_ops_3digit_2o, mixed_ops_4digit_2p,
multiplication_bridge_2c2, multiplication_bridge_2c3, multiplication_bridge_2c4,
comparison_2u, comparison_3digit_2v, comparison_4digit_2w, comparison_mixed_2x,
negative_add_2y, negative_sub_2z, negative_mul_2aa, negative_div_2ab, negative_mixed_2ac
```
(Note: This is 28 shown - need to verify full list)
