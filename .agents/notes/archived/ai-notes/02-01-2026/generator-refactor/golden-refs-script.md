# Golden Reference Generation Script

**Created**: 2026-02-01
**Script**: `<repo>/scripts/generate_golden_refs.py`
**Output**: `<repo>/tests/golden/*.json`

## Overview

Created the golden reference generation script for the generator refactor project. This script generates 100 test problems for each of the 32 substage_basic generators with deterministic seeds for regression testing.

## Features

1. **Generator List**: All 32 generators from substage_basic.py hardcoded in SUBSTAGE_GENERATORS list (verified from source)
2. **Deterministic Generation**: Uses `random.seed()` for each problem to ensure reproducibility
3. **Comprehensive Data Capture**:
   - question_template
   - answer
   - numeric_answer
   - step_count
   - steps (content and operation for each)
4. **Verification Mode**: `--verify` flag to test determinism by comparing two runs
5. **Single Generator Mode**: `--generator` flag for testing individual generators

## JSON Format

```json
{
  "generator_name": "addition_substage_2a",
  "generated_at": "2026-02-01T08:39:34.610020+00:00",
  "python_version": "3.14.2",
  "num_problems": 100,
  "difficulty": 0.5,
  "problems": [
    {
      "index": 0,
      "seed": 0,
      "difficulty": 0.5,
      "expected": {
        "question_template": "{{COMPUTE_QUERY}} $36 + 12$?",
        "answer": "48",
        "numeric_answer": 48.0,
        "step_count": 3,
        "steps": [
          {"content": "$3|6 + 1|2$", "operation": "setup"},
          {"content": "C:0|0", "operation": "carry"},
          {"content": "$= 4|8$", "operation": "compute"}
        ]
      }
    }
  ]
}
```

## Usage

```bash
# Generate all golden references (32 generators × 100 problems)
python scripts/generate_golden_refs.py

# Test with single generator
python scripts/generate_golden_refs.py --generator addition_substage_2a

# Verify determinism
python scripts/generate_golden_refs.py --verify --generator addition_substage_2a
```

## Testing Results

Tested with:
- ✓ addition_substage_2a - Deterministic
- ✓ subtraction_substage_2b - Deterministic
- ⚠️ multiplication_substage_2c - Minor formatting variations (× vs \times) but answers/steps are deterministic

## Known Issues

1. **Multiplication Symbol Variation**: Some generators have non-deterministic formatting for multiplication symbols (*, ×, \times). The actual answers and steps are deterministic, so this is acceptable for testing purposes.

2. **Global Random State**: Current substage_basic.py generators don't use the `_rng` parameter, so we use global `random.seed()`. This will be fixed in the refactored v2 generators.

## File Statistics

- Script: 351 lines
- Executable: chmod +x
- Generated files: ~55KB per generator (100 problems)

## Next Steps

1. Generate all 32 golden references (currently have 3 for testing)
2. Create test infrastructure to verify refactored generators against golden refs
3. Use these as the contract for Phase 5 (Addition Family Migration)
