# Implementation Plan: Generator Architecture Refactor

## Overview

This plan refactors 32 arithmetic generators from a 3800-line monolithic file into a modular, configuration-driven architecture with comprehensive test contracts.

**Estimated Scope**: ~40 tasks across 5 phases
**Dependencies**: Python 3.10+, pytest, existing generator infrastructure

---

## Phase 0: Golden Reference Baseline (No Behavioral Changes)

**Goal**: Capture current behavior before any code changes

### Task 0.1: Create Golden Reference Generator Script

**File**: `scripts/generate_golden_refs.py`

Create script that:
1. Iterates all 32 substage generators by name
2. For each generator, generates 100 problems with seeds 0-99
3. Extracts: question_template, answer, numeric_answer, steps
4. Writes to `tests/golden/{generator_name}.json`

**Acceptance**:
- Script runs without error
- Creates 32 JSON files
- Each file has 100 problems
- Running twice produces identical files (determinism check)

### Task 0.2: Create Golden Reference Verification Test

**File**: `tests/test_golden_contracts.py`

Create pytest test that:
1. Loads each golden reference file
2. Regenerates problems with same seeds
3. Asserts exact match on all fields
4. Reports mismatches with diff

**Acceptance**:
- `pytest tests/test_golden_contracts.py` passes
- Test covers all 32 generators
- Clear error messages on mismatch

### Task 0.3: Generate Initial Golden References

**Action**: Run generator script, commit golden files

**Acceptance**:
- All 32 `.json` files in `tests/golden/`
- Files committed to version control
- CI runs golden tests on every commit

---

## Phase 1: Infrastructure (Additive Only)

**Goal**: Add new types and utilities without modifying existing generators

### Task 1.1: Create Config Types Module

**File**: `src/olympiad_data/generators/config/types.py`

Implement:
- `OperandShape` dataclass
- `DifficultyTier` dataclass
- `StageConfig` dataclass
- Validation in `__post_init__`

**Acceptance**:
- All types importable
- Validation rejects invalid configs
- Unit tests for each type

### Task 1.2: Create Reasoning Strategy Protocol

**File**: `src/olympiad_data/generators/reasoning/__init__.py`

Implement:
- `ReasoningStrategy` protocol
- Strategy registry for lookup by name

**Acceptance**:
- Protocol is runtime-checkable
- Can register strategies by name

### Task 1.3: Extract Carry Pattern Strategy

**File**: `src/olympiad_data/generators/reasoning/arithmetic.py`

Extract from `substage_basic.py`:
- `_compute_carry_pattern()` helper
- `CarryPatternStrategy` class implementing protocol

**Acceptance**:
- Produces identical output to current inline code
- Stateless (no instance variables)
- Unit tested with known inputs

### Task 1.4: Extract Borrow Pattern Strategy

**File**: `src/olympiad_data/generators/reasoning/arithmetic.py`

Extract from `substage_basic.py`:
- `_compute_borrow_pattern()` helper
- `BorrowPatternStrategy` class

**Acceptance**:
- Identical to current behavior
- Unit tested

### Task 1.5: Extract Distributive Strategy

**File**: `src/olympiad_data/generators/reasoning/arithmetic.py`

Extract multiplication reasoning:
- `DistributiveStrategy` with configurable decomposition depth

**Acceptance**:
- Handles 1×1, 2×1, 2×2, 3×1, 3×2, 3×3 cases
- Matches current output format

### Task 1.6: Extract Verify Factorization Strategy

**File**: `src/olympiad_data/generators/reasoning/arithmetic.py`

Extract division reasoning:
- `VerifyFactorizationStrategy`
- 3-step format: setup, verify, result

**Acceptance**:
- Matches current 2k/2m output
- Unit tested

### Task 1.7: Add RNG Parameter to Base Class

**File**: `src/olympiad_data/generators/base.py`

Modify `ProblemGenerator.generate()` signature:
- Add `_rng: Optional[random.Random] = None`
- Document parameter in docstring
- No behavioral change (existing generators ignore it)

**Acceptance**:
- Signature change is backward compatible
- Existing tests still pass
- Golden contracts still pass

### Task 1.8: Add Shape Parameters to Base Class

**File**: `src/olympiad_data/generators/base.py`

Add to `generate()` signature:
- `operand_shape: Optional[OperandShape] = None`
- `commute: Optional[bool] = None`

**Acceptance**:
- Backward compatible
- All existing tests pass

### Task 1.9: Create BinaryOpGenerator Base

**File**: `src/olympiad_data/generators/arithmetic/binary_op.py`

Implement base class:
- Constructor takes `stage_id`, `config`, `strategy`
- Implements `generate()` with shape/commutation handling
- Abstract `_compute()` and `_get_symbol()` methods

**Acceptance**:
- Can be subclassed
- Handles RNG threading
- Unit tests for core logic

### Task 1.10: Create Config Module Init

**File**: `src/olympiad_data/generators/config/__init__.py`

Export all config types.

### Task 1.11: Create Reasoning Module Init

**File**: `src/olympiad_data/generators/reasoning/__init__.py`

Export all strategies.

---

## Phase 2: Addition Family Migration

**Goal**: Migrate addition generators (2a, 2f, 2h) as proof of concept

### Task 2.1: Define Addition Stage Configs

**File**: `src/olympiad_data/generators/config/addition_stages.py`

Define configs for:
- `ADDITION_2A_CONFIG`: 1-2 digit
- `ADDITION_2F_CONFIG`: 3 digit
- `ADDITION_2H_CONFIG`: 4 digit

Include:
- Operand shapes with weights
- Difficulty tiers
- Strategy reference

**Acceptance**:
- Configs load without error
- Shapes match current behavior

### Task 2.2: Create Addition Generator V2

**File**: `src/olympiad_data/generators/arithmetic/addition_v2.py`

Implement:
- `AdditionGenerator(BinaryOpGenerator)` with `_compute = lambda a, b: a + b`
- Factory function to create configured instances

**Acceptance**:
- Clean implementation
- Uses config-driven approach

### Task 2.3: Create Parallel Registration

Register new generators under temporary names:
- `"addition_2a_v2"`
- `"addition_2f_v2"`
- `"addition_2h_v2"`

**Acceptance**:
- Both old and new names work
- No conflicts

### Task 2.4: Create Cross-Validation Tests

**File**: `tests/test_addition_migration.py`

Test that v2 generators produce identical output to v1:
- Same seed → same problem
- Run 1000 problems, all must match

**Acceptance**:
- 100% match rate
- Clear reporting of any mismatches

### Task 2.5: Swap Addition Registrations

Update registry to point old names at new implementations:
- `"addition_substage_2a"` → `AdditionGenerator` with 2a config
- Keep old classes for deprecation period

**Acceptance**:
- Golden contracts still pass
- No behavioral change

### Task 2.6: Add Shape Coverage Tests for Addition

**File**: `tests/test_shape_coverage.py`

Verify all expected shapes appear:
- (1,1), (1,2), (2,1), (2,2) for 2a
- (3,3) for 2f
- (4,4) for 2h

**Acceptance**:
- All shapes observed in 1000 samples
- Shape distribution within expected range

---

## Phase 3: Remaining Operation Families

**Goal**: Migrate all remaining generators following addition pattern

### Task 3.1: Subtraction Family (2b, 2g, 2i)

Repeat addition pattern:
- Define configs
- Create SubtractionGenerator
- Cross-validate
- Swap registrations

### Task 3.2: Multiplication Family (2c, 2c2, 2c3, 2c4, 2j, 2l)

Larger migration:
- 6 generators to consolidate
- Multiple operand shape combinations
- Distributive strategy variations

### Task 3.3: Division Family (2d, 2k, 2m)

Division-specific:
- Verify factorization strategy
- Quotient/divisor generation (ensure integer results)

### Task 3.4: Modulus (2e)

Single generator:
- Simple strategy
- May not need full BinaryOpGenerator

### Task 3.5: Mixed Operations (2n, 2o, 2p)

Multi-operation generators:
- Random operation selection
- Composite strategies

### Task 3.6: Comparison Family (2u, 2v, 2w, 2x)

Boolean output generators:
- Simple 2-step reasoning
- Comparison operators

### Task 3.7: Negative Operations (2y, 2z, 2aa, 2ab, 2ac)

Sign handling:
- Sign rule strategies
- Pattern-based generation

---

## Phase 4: Cleanup and Documentation

**Goal**: Remove old code, finalize documentation

### Task 4.1: Deprecate Old Classes

Add deprecation warnings to original classes in `substage_basic.py`:
```python
warnings.warn("Use AdditionGenerator instead", DeprecationWarning)
```

### Task 4.2: Create Import Bridge

Ensure `from substage_basic import AdditionSubstage2a` still works:
- Import new classes
- Alias to old names

### Task 4.3: Remove Duplicate Code

After deprecation period:
- Delete old class definitions
- Keep only import aliases

### Task 4.4: Update Module Docstrings

Document new architecture in:
- `generators/__init__.py`
- `generators/config/__init__.py`
- `generators/reasoning/__init__.py`

### Task 4.5: Create Architecture Guide

**File**: `docs/generator-architecture.md`

Document:
- How to add new stages
- How to create custom reasoning strategies
- How to configure operand shapes

### Task 4.6: Final Golden Contract Verification

Run full golden test suite:
- All 32 generators
- All 100 problems each
- 100% pass rate

---

## Phase 5: Shape Coverage Enhancement

**Goal**: Ensure comprehensive operand shape coverage

### Task 5.1: Document Expected Shapes

Create `tests/expected_shapes.py` with shape expectations per generator.

### Task 5.2: Shape Distribution Testing

Verify shape distributions match weights in config.

### Task 5.3: Commutation Coverage Testing

Verify both `a op b` and `b op a` appear for commutative operations.

### Task 5.4: Edge Case Coverage

Test boundary conditions:
- Minimum digit values (e.g., 100 for 3-digit)
- Maximum values (e.g., 999)
- Carry/borrow at all positions

---

## Success Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| Code reduction | ≥60% | `wc -l` before/after |
| Module size | ≤1000 lines each | `wc -l` per file |
| Golden match | 100% | pytest pass rate |
| Shape coverage | 100% expected | Coverage tests |
| Test runtime | ≤60s | pytest duration |

---

## Risk Mitigation

| Risk | Mitigation |
|------|------------|
| Regression | Golden contracts block merge on mismatch |
| Missing shapes | Coverage tests fail if shape not observed |
| Performance | Benchmark before/after, alert on >10% regression |
| Import errors | Import bridge maintains compatibility |

---

## Dependencies Between Tasks

```
Phase 0 ─────────────────────────────────────────────────────────────
  0.1 → 0.2 → 0.3
         │
Phase 1  ▼ ───────────────────────────────────────────────────────────
  1.1 ─────┬─────────────────────────┐
  1.2 ─────┼─────────────────────────┤
  1.3 ◀────┼─────────────────────────┤
  1.4 ◀────┼─────────────────────────┤
  1.5 ◀────┼─────────────────────────┤
  1.6 ◀────┘                         │
  1.7 ◀──────────────────────────────┤
  1.8 ◀──────────────────────────────┤
  1.9 ◀──────────────────────────────┘
           │
Phase 2    ▼ ─────────────────────────────────────────────────────────
  2.1 → 2.2 → 2.3 → 2.4 → 2.5 → 2.6
           │
Phase 3    ▼ ─────────────────────────────────────────────────────────
  (parallel: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7)
           │
Phase 4    ▼ ─────────────────────────────────────────────────────────
  4.1 → 4.2 → 4.3 → 4.4 → 4.5 → 4.6
```
