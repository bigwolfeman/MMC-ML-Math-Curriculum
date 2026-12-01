# Generator Refactor - Subagent Context

## Project Location
`<repo>`

## Current State (65/67 tasks complete)

### Completed Infrastructure
- `src/olympiad_data/generators/config/` - OperandShape, ShapeMatrix, StageConfig dataclasses
- `src/olympiad_data/generators/reasoning/` - ReasoningStrategy protocol and implementations
- `src/olympiad_data/generators/arithmetic/binary_op.py` - BinaryOpGenerator base class
- All v2 generators: addition_v2.py, subtraction_v2.py, multiplication_v2.py, division_v2.py, modulus_v2.py, comparison_v2.py, mixed_v2.py, negative_v2.py
- tests/golden/*.json - 32 golden reference files
- tests/test_golden_contracts.py - Golden contract verification
- tests/generators/ - Config type tests, binary op tests

### Blocking Issues

#### Issue 1: T041 - Subtraction v2 Incompatibility (DECISION NEEDED)
V2 generators use shape-based operand generation, v1 uses difficulty ranges.
Since user wants A/B testing with new data, recommendation: **Regenerate golden refs from v2**.

#### Issue 2: T066 - Code Reduction NOT Met (1% vs 60% target)
Root cause: Old v1 classes in substage_basic.py not removed, just deprecated.
Fix: Remove old class bodies, keep only import bridges.

#### Issue 3: T067 - arithmetic_stages.py Too Large (1465 lines vs 1000 max)
Fix: Split into:
- arithmetic_stages/addition.py
- arithmetic_stages/subtraction.py
- arithmetic_stages/multiplication.py
- arithmetic_stages/division.py
- arithmetic_stages/other.py
- arithmetic_stages/__init__.py (re-exports)

## Key Files

### Config Files
- `src/olympiad_data/generators/config/types.py` - Core dataclasses
- `src/olympiad_data/generators/config/arithmetic_stages.py` - Stage configurations (NEEDS SPLIT)

### V2 Generators
- `src/olympiad_data/generators/arithmetic/addition_v2.py`
- `src/olympiad_data/generators/arithmetic/subtraction_v2.py`
- `src/olympiad_data/generators/arithmetic/multiplication_v2.py`
- `src/olympiad_data/generators/arithmetic/division_v2.py`
- `src/olympiad_data/generators/arithmetic/modulus_v2.py`
- `src/olympiad_data/generators/arithmetic/comparison_v2.py`
- `src/olympiad_data/generators/arithmetic/mixed_v2.py`
- `src/olympiad_data/generators/arithmetic/negative_v2.py`

### Old V1 Generator
- `src/olympiad_data/generators/arithmetic/substage_basic.py` (5728 lines - NEEDS CLEANUP)

### Test Files
- `tests/test_golden_contracts.py` - Golden reference verification
- `tests/generators/test_config_types.py` - Config type tests
- `tests/generators/test_binary_op.py` - Base class tests

## Commands

```bash
# Run tests
cd <repo>
PYTHONPATH=src pytest tests/test_golden_contracts.py -v

# Check line counts
wc -l src/olympiad_data/generators/arithmetic/substage_basic.py
wc -l src/olympiad_data/generators/config/arithmetic_stages.py

# Regenerate golden refs
PYTHONPATH=src python scripts/generate_golden_refs.py

# List registered generators
PYTHONPATH=src python3 -c "from olympiad_data.generators.registry import GeneratorRegistry; print(list(GeneratorRegistry.list_all()))"
```

## Task File Location
`<repo>/specs/1-generator-refactor/tasks.md`

When completing tasks, update the checkbox from `- [ ]` to `- [X]`.
