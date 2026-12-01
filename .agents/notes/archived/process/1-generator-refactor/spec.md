# Generator Architecture Refactor Specification

## Feature Summary

Refactor the problem generator architecture from a monolithic 3800+ line file (`substage_basic.py`) into a modular, configuration-driven system that:

1. Reduces code duplication across 32 similar generator classes
2. Enables YAML-based curriculum configuration for training runs
3. Provides explicit control over operand shapes (digit combinations) and commutation
4. Maintains exact backward compatibility through golden reference test contracts
5. Establishes patterns reusable across all mathematical domains

## Problem Statement

### Current Pain Points

1. **Maintainability Crisis**: `substage_basic.py` contains 3804 lines with 32 generators, violating the 1000-line module limit
2. **Massive Code Duplication**: Similar generators (e.g., AdditionSubstage2a, Addition3Digit2f, Addition4Digit2h) repeat 90% of their logic
3. **Hidden Operand Shape Logic**: Digit combinations (3-digit × 1-digit vs 1-digit × 3-digit) are implicit, not systematically controlled
4. **Commutation Handled Ad-Hoc**: 50% random swap is scattered across generators rather than being a first-class concept
5. **No Curriculum Configuration**: Training stages/substages cannot be configured externally via YAML
6. **Difficult to Extend**: Adding new domains requires understanding the entire monolithic file

### Business Impact

- Training curriculum changes require code modifications instead of config changes
- Coverage gaps in operand shape combinations reduce model robustness
- Code reviews and debugging are impractical for 3800-line files
- Onboarding new contributors is difficult due to complexity

## User Scenarios & Testing

### Scenario 1: Curriculum Designer Configures Training Run

**Actor**: ML Researcher / Curriculum Designer

**Flow**:
1. Researcher opens curriculum YAML configuration
2. Defines training sequence: stages, substages, step counts, pass criteria
3. Specifies operand shape distributions for specific substages
4. Runs training with the configuration
5. System loads generators according to configuration
6. Training proceeds through defined curriculum

**Acceptance Criteria**:
- Configuration changes require no code modifications
- Invalid configurations produce clear error messages
- Configuration supports stage/substage ordering, step limits, and accuracy thresholds

### Scenario 2: Developer Adds New Mathematical Domain

**Actor**: Software Developer

**Flow**:
1. Developer creates new domain directory under generators/
2. Defines reasoning strategies for domain operations
3. Creates stage configuration with operand shapes and difficulty tiers
4. Registers generators using factory pattern
5. Generators automatically integrate with curriculum system

**Acceptance Criteria**:
- New domain requires no modifications to existing code
- Follows documented patterns from arithmetic domain
- Integrates with registry, curriculum, and test systems

### Scenario 3: QA Verifies Refactor Correctness

**Actor**: Quality Assurance / CI System

**Flow**:
1. CI runs golden reference tests before and after refactor
2. Tests verify deterministic output given same RNG seed
3. Tests verify all operand shape combinations are reachable
4. Tests verify commutation produces both orderings
5. Build fails if any generated problem differs from golden reference

**Acceptance Criteria**:
- 100% match with golden reference for all 32 generators
- Shape coverage tests verify expected digit combinations appear
- Commutation tests verify both a op b and b op a are generated

### Scenario 4: Researcher Debugs Training Anomaly

**Actor**: ML Researcher

**Flow**:
1. Researcher notices model underperforms on 3-digit × 1-digit multiplication
2. Examines curriculum configuration for operand shape distribution
3. Adjusts shape weights to increase coverage of weak area
4. Re-runs training with modified configuration
5. Monitors improvement without code changes

**Acceptance Criteria**:
- Operand shapes are explicit in configuration
- Shape distribution can be modified per-substage
- No code changes required for distribution adjustments

## Functional Requirements

### FR-1: Deterministic Generation with RNG Control

**Description**: All generators must accept an optional random number generator for deterministic output.

**Details**:
- Every `generate()` method accepts optional `_rng: random.Random` parameter
- When `_rng` is provided, all random choices use it exclusively
- When `_rng` is None, generators create their own RNG (current behavior)
- No global random state modification

**Rationale**: Required for golden reference testing and reproducible experiments.

### FR-2: Operand Shape as First-Class Concept with Enumerated Coverage

**Description**: Operand digit combinations must be explicitly enumerated and systematically covered, not sampled probabilistically.

**Details**:
- Each stage defines a **shape matrix**: the complete set of (a_digits, b_digits) combinations
- For a 4-digit stage, the shape matrix includes: `(4,4), (4,3), (4,2), (4,1)` at minimum
- Generators cycle through all shapes in the matrix to ensure complete coverage
- `OperandShape` dataclass defines: a_digits, b_digits (exact digit counts, not ranges)
- Generators accept optional `operand_shape` parameter to request a specific shape
- Shape iteration is deterministic given an RNG seed

**Example - 4-digit Addition Stage Shape Matrix**:
```
#### + #### = ####-#####  (4,4)
#### + ###  = ###-#####   (4,3)
#### + ##   = ##-#####    (4,2)
#### + #    = #-#####     (4,1)
```

**Rationale**: Ensures every digit combination is trained, preventing coverage gaps that reduce model robustness.

### FR-3: Guaranteed Commutation Coverage (Commutative Operations Only)

**Description**: For commutative operations, BOTH orderings (a op b AND b op a) must be generated. Non-commutative operations use canonical ordering only.

**Details**:
- **Commutative operations (+, ×)**: Each shape produces TWO problems: `a op b = c` AND `b op a = c`
- **Non-commutative operations (−, ÷)**: Only canonical ordering to avoid boundary violations:
  - Subtraction: Always `larger - smaller = positive` (avoids negative results)
  - Division: Always `dividend ÷ divisor` where dividend ≥ divisor (avoids fractions)
- Asymmetric shapes (e.g., 4,3) for commutative ops generate: `#### + ### = X` AND `### + #### = X`
- Generators accept optional `commute: bool` parameter to force specific ordering
- Problem metadata includes `commuted: bool` field for analysis

**Example - Commutative (Multiplication 3-digit Stage)**:
```
Shape (3,1): 123 × 4 = 492  AND  4 × 123 = 492
Shape (3,2): 123 × 45 = 5535  AND  45 × 123 = 5535
```

**Example - Non-Commutative (Subtraction 4-digit Stage)**:
```
Shape (4,4): 8765 - 4321 = 4444  (canonical only, no commutation)
Shape (4,3): 8765 - 432 = 8333   (canonical only)
Shape (4,2): 8765 - 43 = 8722    (canonical only)
```

**Boundary Protection**:
- Subtraction never produces negative results (a ≥ b enforced)
- Division produces integer quotients only (remainder handled separately or excluded)
- Shape matrix `is_commutative=False` for −, ÷ operations

**Rationale**: Models must learn commutative property through exposure to both orderings, while non-commutative operations maintain valid result boundaries.

### FR-4: Configuration-Driven Stage Definitions

**Description**: Stage and substage definitions must be data-driven, not hard-coded in generator classes.

**Details**:
- `StageConfig` dataclass defines: stage_id, domain, operand_shapes, difficulty_tiers
- Configuration stored in Python modules (stage2.py) or loadable from YAML
- Factory functions create generator instances from configuration
- Registry population happens at import time from configuration

**Rationale**: Reduces code duplication and enables curriculum configuration without code changes.

### FR-5: Composable Reasoning Strategies

**Description**: Reasoning step generation must be extracted into reusable strategy components.

**Details**:
- `ReasoningStrategy` protocol defines `generate_steps(problem_data) -> Tuple[ReasoningStep, ...]`
- Strategies implemented: carry_pattern, borrow_pattern, distributive_decomposition, verify_factorization, sign_rule
- Generators compose strategies rather than implementing reasoning inline
- Strategies are stateless and pure functions

**Rationale**: Eliminates duplicate reasoning logic across similar generators.

### FR-6: Parameterized Generator Base Classes

**Description**: Operation families should use single parameterized class instead of multiple near-identical classes.

**Details**:
- `BinaryOpGenerator` base class handles: shape sampling, commutation, formatting, problem construction
- Subclasses implement only: `_compute(a, b) -> result`, operation symbol, validation range
- One `AdditionGenerator` class serves all addition substages via configuration
- Backward-compatible registration names maintained

**Rationale**: Reduces 29 classes to approximately 8-10 parameterized classes.

### FR-7: Golden Reference Test Contract

**Description**: Refactored generators must produce identical output to original generators given same inputs.

**Details**:
- Golden reference files contain: seed, difficulty, expected problem fields
- Contract tests verify: question_template, answer, numeric_answer, steps content, steps count
- Tests run for all 32 generators with 100 problems each
- CI blocks merge if any contract test fails

**Rationale**: Ensures refactor does not change generated content, only code structure.

### FR-8: Enumerated Shape Coverage Testing

**Description**: Tests must verify deterministic coverage of all shape matrix entries and commutation variants.

**Details**:
- Each generator has a documented **shape matrix** (all required (a_digits, b_digits) combinations)
- Tests verify that generating N problems produces ALL shapes in the matrix
- For commutative operations, tests verify BOTH orderings appear for each shape
- Coverage is deterministic: same seed produces same shape sequence
- Test fails if any shape or commutation variant is missing

**Shape Matrix Examples**:
```python
# 4-digit addition (commutative): 4 shapes × 2 orderings = 8 variants
ADDITION_4DIGIT_SHAPES = [
    (4, 4), (4, 3), (4, 2), (4, 1),  # canonical
    (4, 4), (3, 4), (2, 4), (1, 4),  # commuted (4,4 same but different values)
]

# 4-digit subtraction (non-commutative): 4 shapes, no commutation
SUBTRACTION_4DIGIT_SHAPES = [
    (4, 4), (4, 3), (4, 2), (4, 1),
]
```

**Rationale**: Enumeration-based testing guarantees complete coverage, unlike probabilistic sampling which may miss edge cases.

### FR-9: Modular File Organization

**Description**: Generators must be organized into focused, manageable modules.

**Details**:
- No module exceeds 1000 lines
- Each operation family (addition, subtraction, etc.) in separate module
- Shared utilities in dedicated modules (reasoning/, config/)
- Clear import hierarchy with no circular dependencies

**Rationale**: Improves maintainability, code review quality, and developer onboarding.

### FR-10: Backward Compatibility Layer

**Description**: Existing code using current generator names must continue working.

**Details**:
- All current registry names remain valid (e.g., "addition_substage_2a")
- `substage_basic.py` becomes thin import wrapper during transition
- Deprecation warnings added for direct class imports (optional)
- No changes required to calling code (training scripts, curriculum system)

**Rationale**: Enables incremental migration without breaking existing functionality.

## Success Criteria

1. **Code Reduction**: Total generator code reduced by at least 60% (from ~3800 lines to ~1500 lines or fewer)
2. **Module Size Compliance**: No module exceeds 1000 lines after refactor
3. **Golden Reference Match**: 100% of generated problems match golden references (32 generators × 100 problems each)
4. **Shape Coverage**: 100% of shape matrix entries and commutation variants covered (deterministic enumeration)
5. **Zero Breaking Changes**: All existing training scripts and curriculum code work without modification
6. **Test Execution Time**: Contract and coverage tests complete within 60 seconds total
7. **Documentation Coverage**: All new public APIs have docstrings with examples

## Key Entities

### OperandShape
Defines a specific digit combination for binary operations.
- `a_digits`: Exact digit count for first operand (e.g., 4 for ####)
- `b_digits`: Exact digit count for second operand (e.g., 3 for ###)
- `key`: Canonical string identifier (e.g., "4x3")

### ShapeMatrix
Complete enumeration of required shapes for a stage.
- `shapes`: List of OperandShape defining all required (a_digits, b_digits) combinations
- `is_commutative`: Whether operation requires both orderings
- `get_all_variants()`: Returns shapes + commuted shapes for commutative ops

### StageConfig
Configuration for a curriculum stage or substage.
- `stage_id`: String identifier (e.g., "2a", "2j")
- `domain`: Mathematical domain enum
- `shape_matrix`: ShapeMatrix defining all required digit combinations
- `difficulty_tiers`: Mapping of difficulty thresholds to parameter ranges
- `reasoning_strategy`: Reference to reasoning strategy for this stage

### ReasoningStrategy (Protocol)
Interface for generating solution step traces.
- `generate_steps(problem_data: Dict) -> Tuple[ReasoningStep, ...]`
- Stateless, pure function
- Implementations: CarryPatternStrategy, DistributiveStrategy, VerifyFactorizationStrategy, etc.

### BinaryOpGenerator
Parameterized base class for all a OP b generators.
- Constructed with stage_id, config, reasoning_strategy
- Handles shape sampling, commutation, formatting
- Subclasses implement `_compute(a, b)` and validation

### GoldenReference
Test fixture for verifying generator output.
- `generator_name`: Registry name
- `seed`: RNG seed for reproducibility
- `difficulty`: Difficulty parameter used
- `expected`: Dict with question_template, answer, numeric_answer, steps

## Dependencies & Assumptions

### Dependencies
- Python 3.10+ (dataclasses, type hints)
- pytest for test framework
- Existing `olympiad_data.generators.base` and `olympiad_data.generators.registry` modules
- Existing `olympiad_data.core.digit_format` and `olympiad_data.core.symbol_spin` utilities

### Assumptions
- Current generators are correct (golden references capture correct behavior)
- 100 problems per generator sufficient for golden reference coverage
- Operand shape combinations can be enumerated for each substage
- No external systems depend on generator internals (only public Problem interface)
- YAML curriculum configuration is future work; this refactor enables but does not implement it

## Scope Boundaries

### In Scope
- Refactoring arithmetic generators (substage_basic.py and related)
- Creating configuration-driven architecture
- Implementing golden reference test contract
- Extracting reasoning strategies
- Modular file reorganization
- Operand shape and commutation control

### Out of Scope
- YAML curriculum configuration system (future feature this enables)
- Refactoring non-arithmetic domains (algebra, geometry, etc.) - pattern established only
- Changes to Problem, ReasoningStep, or Registry interfaces
- Performance optimization beyond current behavior
- New mathematical operations or stages
- Training script modifications

## Migration Strategy

### Phase 1: Golden Reference Generation (No Code Changes)
1. Create golden reference generation script
2. Generate 100 problems per generator with fixed seeds
3. Store in `tests/golden/` as JSON files
4. Verify generation is deterministic (run twice, compare)

### Phase 2: Infrastructure (Additive Only)
1. Add `_rng` parameter to ProblemGenerator.generate() signature (optional, backward compatible)
2. Create `generators/config/types.py` with OperandShape, StageConfig dataclasses
3. Create `generators/reasoning/` module with strategy protocol and implementations
4. Add contract test framework in `tests/test_generator_contracts.py`

### Phase 3: Single Family Migration (Addition)
1. Create `generators/config/arithmetic_stages.py` with addition stage configs
2. Create `generators/arithmetic/addition_v2.py` with parameterized AdditionGenerator
3. Register under new names (e.g., "addition_2a_v2")
4. Run contract tests comparing v2 to v1
5. Once passing, swap registrations

### Phase 4: Remaining Families
1. Migrate subtraction, multiplication, division families
2. Migrate mixed operations, comparison, negative operations
3. Run full contract test suite after each family

### Phase 5: Cleanup
1. Remove old generator classes
2. Delete or minimize substage_basic.py (keep as import bridge if needed)
3. Update documentation
4. Final contract test verification

## Risks & Mitigations

### Risk: Hidden State in Generators
Some generators may have hidden state affecting output.
**Mitigation**: Golden reference tests catch any behavioral differences.

### Risk: Floating Point Comparison Issues
Numeric answers may have floating point precision differences.
**Mitigation**: Use tolerance-based comparison for numeric_answer field.

### Risk: RNG Implementation Differences
Different Python versions may have different RNG sequences.
**Mitigation**: Pin Python version in CI, document version requirements.

### Risk: Large Migration Scope
32 generators is substantial refactoring work.
**Mitigation**: Phase-by-phase approach with contract tests at each phase.
