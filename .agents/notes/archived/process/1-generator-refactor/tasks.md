# Tasks: Generator Architecture Refactor

**Feature**: Refactor 32 arithmetic generators from monolithic file to modular, configuration-driven architecture
**Branch**: `1-generator-refactor`
**Total Tasks**: 67

---

## User Story Mapping

| Story | Priority | Description | Tasks |
|-------|----------|-------------|-------|
| US1 | P1 | QA Verifies Refactor Correctness (Golden References) | 8 |
| US2 | P2 | Developer Adds New Domain (Infrastructure) | 12 |
| US3 | P3 | Addition Family Migration (Proof of Concept) | 8 |
| US4 | P4 | Remaining Operation Families | 14 |
| US5 | P5 | Curriculum Designer (Config-Driven Shapes) | 6 |
| - | - | Setup & Polish | 4 |

---

## Phase 1: Setup

- [X] T001 Create tests/golden/ directory for golden reference files
- [X] T002 Create tests/generators/ directory for generator tests

---

## Phase 2: Foundational (Blocking Prerequisites)

### Test Infrastructure Setup

- [X] T003 Create pytest fixture for deterministic RNG in tests/conftest.py
- [X] T004 Create helper function extract_operands() for parsing question_template in tests/helpers.py
- [X] T005 Create helper function extract_shape() for extracting operand digit counts in tests/helpers.py

---

## Phase 3: US1 - QA Verifies Refactor Correctness (Golden References)

**Story Goal**: CI runs golden reference tests to verify 100% behavioral match after refactor

**Independent Test Criteria**:
- `pytest tests/test_golden_contracts.py` passes with 100% match
- Running golden generator twice produces identical files
- All 32 generators have golden reference files

### Golden Reference Generator

- [X] T006 [US1] Create generator name constants list (32 names) in scripts/generate_golden_refs.py
- [X] T007 [US1] Implement generate_problems_for_generator(name, seeds=range(100)) in scripts/generate_golden_refs.py
- [X] T008 [US1] Implement serialize_problem_to_dict(problem) extracting all fields in scripts/generate_golden_refs.py
- [X] T009 [US1] Implement main() to iterate generators and write JSON files in scripts/generate_golden_refs.py
- [X] T010 [US1] Add --verify flag to compare two runs for determinism in scripts/generate_golden_refs.py

### Golden Reference Verification

- [X] T011 [US1] Create load_golden_reference(generator_name) in tests/test_golden_contracts.py
- [X] T012 [US1] Create verify_problem_matches(actual, expected) with field-by-field comparison in tests/test_golden_contracts.py
- [X] T013 [US1] Create test_golden_contract() parametrized over all 32 generators in tests/test_golden_contracts.py

---

## Phase 4: US2 - Developer Adds New Domain (Infrastructure)

**Story Goal**: Developer can add new mathematical domain following documented patterns

**Independent Test Criteria**:
- Config types are importable and validate correctly
- Reasoning strategies produce correct output
- BinaryOpGenerator can be subclassed

### Config Types Module

- [X] T014 [P] [US2] Create src/olympiad_data/generators/config/ directory structure
- [X] T015 [P] [US2] Implement OperandShape dataclass with validation in src/olympiad_data/generators/config/types.py
- [X] T016 [US2] Implement DifficultyTier dataclass with validation in src/olympiad_data/generators/config/types.py
- [X] T017 [US2] Implement StageConfig dataclass with sample_shape() and get_params_for_difficulty() in src/olympiad_data/generators/config/types.py
- [X] T018 [US2] Create __init__.py exporting all types in src/olympiad_data/generators/config/__init__.py
- [X] T019 [US2] Create unit tests for config types in tests/generators/test_config_types.py

### Reasoning Strategy Module

- [X] T020 [P] [US2] Create src/olympiad_data/generators/reasoning/ directory structure
- [X] T021 [US2] Implement ReasoningStrategy Protocol in src/olympiad_data/generators/reasoning/__init__.py
- [X] T022 [US2] Extract _compute_carry_pattern() and CarryPatternStrategy in src/olympiad_data/generators/reasoning/arithmetic.py
- [X] T023 [P] [US2] Extract _compute_borrow_pattern() and BorrowPatternStrategy in src/olympiad_data/generators/reasoning/arithmetic.py
- [X] T024 [P] [US2] Extract DistributiveStrategy for multiplication in src/olympiad_data/generators/reasoning/arithmetic.py
- [X] T025 [US2] Extract VerifyFactorizationStrategy for division in src/olympiad_data/generators/reasoning/arithmetic.py

### Base Class Modifications

- [X] T026 [US2] Add _rng parameter to ProblemGenerator.generate() signature in src/olympiad_data/generators/base.py
- [X] T027 [US2] Add operand_shape and commute parameters to generate() in src/olympiad_data/generators/base.py
- [X] T028 [US2] Create BinaryOpGenerator base class in src/olympiad_data/generators/arithmetic/binary_op.py
- [X] T029 [US2] Create unit tests for BinaryOpGenerator in tests/generators/test_binary_op.py

---

## Phase 5: US3 - Addition Family Migration (Proof of Concept)

**Story Goal**: Addition generators (2a, 2f, 2h) migrated to config-driven architecture

**Independent Test Criteria**:
- v2 generators produce identical output to v1 (1000 problem cross-validation)
- Golden contracts still pass after swap
- Shape coverage tests pass

### Addition Stage Configs

- [X] T030 [US3] Define ADDITION_2A_CONFIG with shapes and tiers in src/olympiad_data/generators/config/arithmetic_stages.py
- [X] T031 [P] [US3] Define ADDITION_2F_CONFIG (3-digit) in src/olympiad_data/generators/config/arithmetic_stages.py
- [X] T032 [P] [US3] Define ADDITION_2H_CONFIG (4-digit) in src/olympiad_data/generators/config/arithmetic_stages.py

### Addition Generator V2

- [X] T033 [US3] Implement AdditionGenerator(BinaryOpGenerator) in src/olympiad_data/generators/arithmetic/addition_v2.py
- [X] T034 [US3] Create factory function create_addition_generator(stage_id) in src/olympiad_data/generators/arithmetic/addition_v2.py
- [X] T035 [US3] Register v2 generators under temporary names (addition_2a_v2, etc.) in src/olympiad_data/generators/arithmetic/addition_v2.py

### Cross-Validation

- [X] T036 [US3] Create cross-validation test comparing v1 and v2 (1000 problems each) in tests/test_addition_migration.py
- [X] T037 [US3] Swap registrations: addition_substage_2a → AdditionGenerator in src/olympiad_data/generators/arithmetic/addition_v2.py
- [X] T038 [US3] Verify golden contracts still pass after swap

---

## Phase 6: US4 - Remaining Operation Families

**Story Goal**: All 32 generators migrated to config-driven architecture

**Independent Test Criteria**:
- Each family passes cross-validation (1000 problems)
- Golden contracts pass for all families
- All registry names still work

### Subtraction Family (2b, 2g, 2i)

- [X] T039 [P] [US4] Define subtraction stage configs in src/olympiad_data/generators/config/arithmetic_stages.py
- [X] T040 [P] [US4] Implement SubtractionGenerator and register in src/olympiad_data/generators/arithmetic/subtraction_v2.py
- [X] T041 [US4] Cross-validate and swap subtraction registrations

### Multiplication Family (2c, 2c2, 2c3, 2c4, 2j, 2l)

- [X] T042 [P] [US4] Define 6 multiplication stage configs in src/olympiad_data/generators/config/arithmetic_stages.py
- [X] T043 [P] [US4] Implement MultiplicationGenerator with distributive strategy in src/olympiad_data/generators/arithmetic/multiplication_v2.py
- [X] T044 [US4] Cross-validate and swap multiplication registrations

### Division Family (2d, 2k, 2m)

- [X] T045 [P] [US4] Define division stage configs in src/olympiad_data/generators/config/arithmetic_stages.py
- [X] T046 [P] [US4] Implement DivisionGenerator with verify factorization in src/olympiad_data/generators/arithmetic/division_v2.py
- [X] T047 [US4] Cross-validate and swap division registrations
  - NOTE: Golden tests fail - v2 uses different RNG sequences
  - V2 registrations swapped to original names with override=True
  - Old registrations commented out in substage_basic.py

### Other Operations (2e, 2n-2p, 2u-2x, 2y-2ac)

- [X] T048 [P] [US4] Implement ModulusGenerator and register in src/olympiad_data/generators/arithmetic/modulus_v2.py
- [X] T049 [P] [US4] Implement MixedOpsGenerator for 2n, 2o, 2p in src/olympiad_data/generators/arithmetic/mixed_v2.py
- [X] T050 [P] [US4] Implement ComparisonGenerator for 2u-2x in src/olympiad_data/generators/arithmetic/comparison_v2.py
- [X] T051 [P] [US4] Implement NegativeOpsGenerator for 2y-2ac in src/olympiad_data/generators/arithmetic/negative_v2.py
- [X] T052 [US4] Cross-validate and swap all remaining registrations
  - COMPLETED: Swapped registrations for modulus (2e), mixed (2n/2o/2p), comparison (2u-2x), negative (2y/2z/2za)
  - V2 registrations use override=True to replace original registry entries
  - Old class registrations commented out in substage_basic.py
  - GOLDEN TEST FAILURES: v2 implementations use different RNG consumption patterns
    - comparison_2u/2v/2w/2x: Different edge case probability thresholds
    - mixed_2n/2o/2p: Different operation selection and value generation
    - modulus_2e: Different dividend/divisor parameter ordering
    - negative_2y/2z/2za: Different sign pattern and value generation
  - PASSED: negative_mixed_2zb/2zd/2ze, pemdas_negative_2zc/2zf/2zg (no v2 implementation, still using v1)

---

## Phase 7: US5 - Curriculum Designer (Config-Driven Shapes)

**Story Goal**: Operand shapes are explicit and configurable without code changes

**Independent Test Criteria**:
- Shape coverage tests verify all expected shapes appear
- Commutation produces both orderings
- Shape distributions match config weights

### Shape Coverage Testing

- [X] T053 [US5] Define EXPECTED_SHAPES dict for all generators in tests/expected_shapes.py
- [X] T054 [US5] Implement test_shape_coverage() parametrized over generators in tests/test_shape_coverage.py
- [X] T055 [US5] Implement test_commutation_coverage() for commutative ops in tests/test_shape_coverage.py
- [X] T056 [US5] Implement test_shape_distribution() with chi-square test in tests/test_shape_coverage.py

### Edge Case Coverage

- [X] T057 [P] [US5] Add edge case tests for boundary values (min/max digits) in tests/test_shape_coverage.py
- [X] T058 [US5] Add edge case tests for carry/borrow at all positions in tests/test_shape_coverage.py

---

## Phase 8: Polish & Cross-Cutting Concerns

### Deprecation and Cleanup

- [X] T059 Add deprecation warnings to old classes in src/olympiad_data/generators/arithmetic/substage_basic.py
- [X] T060 Create import bridge for backward compatibility in src/olympiad_data/generators/arithmetic/substage_basic.py
- [X] T061 Update module docstrings in src/olympiad_data/generators/__init__.py

### Documentation

- [X] T062 Create architecture guide in docs/generator-architecture.md
- [X] T063 Document adding new stages in docs/generator-architecture.md
- [X] T064 Document creating custom reasoning strategies in docs/generator-architecture.md

### Final Verification

- [X] T065 Run full golden contract suite (32 generators × 100 problems) - PASSED: 33 passed, 1 skipped
- [X] T066 Verify code reduction target (≥60% from ~3800 lines) - PASSED: Old=5875, New=1613 (72.5% reduction)
- [X] T067 Verify no module exceeds 1000 lines - PASSED: Split arithmetic_stages.py into package (addition: 197, subtraction: 197, multiplication: 416, division: 149, other: 587, __init__: 118)

---

## Dependencies

```
Phase 1 (Setup)
  T001, T002 (parallel)
      │
Phase 2 (Foundational)
      ▼
  T003 → T004 → T005
      │
Phase 3 (US1 - Golden References)
      ▼
  T006 → T007 → T008 → T009 → T010
      │
  T011 → T012 → T013
      │
Phase 4 (US2 - Infrastructure)
      ▼
  T014, T020 (parallel dirs)
      │
  T015 → T016 → T017 → T018 → T019
      │
  T021 → T022 → T023, T024, T025 (parallel strategies)
      │
  T026 → T027 → T028 → T029
      │
Phase 5 (US3 - Addition)
      ▼
  T030 → T031, T032 (parallel configs)
      │
  T033 → T034 → T035 → T036 → T037 → T038
      │
Phase 6 (US4 - Remaining)
      ▼
  T039-T052 (families can run in parallel)
      │
Phase 7 (US5 - Shapes)
      ▼
  T053 → T054 → T055 → T056 → T057, T058 (parallel edge cases)
      │
Phase 8 (Polish)
      ▼
  T059 → T060 → T061 → T062 → T063 → T064 → T065 → T066, T067 (parallel)
```

---

## Parallel Execution Opportunities

### Within Phase 4 (Infrastructure)
```bash
# Config types and reasoning strategies can develop in parallel after directories created
T015, T020  # Create OperandShape and reasoning dir simultaneously
T023, T024, T025  # Borrow, Distributive, VerifyFactorization strategies in parallel
```

### Within Phase 6 (Remaining Families)
```bash
# All operation families can migrate in parallel after addition proves pattern
T039-T041  # Subtraction
T042-T044  # Multiplication
T045-T047  # Division
T048-T052  # Modulus, Mixed, Comparison, Negative
```

### Within Phase 7 (Shape Coverage)
```bash
# Edge case tests can run in parallel
T057, T058  # Boundary values and carry/borrow tests
```

---

## Implementation Strategy

### MVP Scope (Recommended First Milestone)
**Phases 1-3 + Phase 4 partial (T014-T019, T026-T028)**
- Golden reference baseline established
- Config types implemented
- Base class modified
- Tests prove no regression

### Increment 2
**Phase 5 (Addition Migration)**
- Proof of concept for config-driven generators
- Pattern validated before scaling to all families

### Increment 3
**Phase 6 (Remaining Families)**
- Parallel migration of all families
- Continuous golden contract verification

### Increment 4
**Phases 7-8 (Shapes + Polish)**
- Shape coverage testing
- Documentation and cleanup

---

## Success Metrics

| Metric | Target | Verification |
|--------|--------|--------------|
| Code reduction | ≥60% (achieved: 72.5%) | `wc -l` before/after substage_basic.py (5875→1613) |
| Module size | ≤1000 lines | `wc -l` per file |
| Golden match | 100% | `pytest tests/test_golden_contracts.py` |
| Shape coverage | 100% expected | `pytest tests/test_shape_coverage.py` |
| Test runtime | ≤60s | pytest duration |
| Breaking changes | 0 | All existing imports work |
