# T041: Subtraction v2 Cross-Validation Results

## Status: BLOCKED

The subtraction v2 generators cannot be swapped because they produce fundamentally different output than the v1 generators.

## Root Cause: Operand Generation Algorithm Mismatch

### V1 Generator (substage_basic.py)
- Uses **difficulty-dependent ranges** for operand generation
- Example for stage 2b at difficulty 0.5:
  - `a_min=5, a_max=9, b_min=5, b_max=9` (single digits)
  - Then swaps if a < b to ensure non-negative result
- The random number generator is used ONCE per operand within bounds

### V2 Generator (subtraction_v2.py / binary_op.py)
- Uses **shape matrix** to determine digit counts (e.g., 2-digit - 1-digit)
- Generates operands based on DIGIT COUNT ignoring difficulty params:
  ```python
  def _generate_operand(self, digit_count: int, params: Dict, rng: random.Random) -> int:
      if digit_count == 1:
          return rng.randint(1, 9)  # params IGNORED!
      else:
          min_val = 10 ** (digit_count - 1)
          max_val = (10 ** digit_count) - 1
          return rng.randint(min_val, max_val)  # params IGNORED!
  ```
- RNG is also used to select shape variant, changing consumption pattern

## Impact
With the same seed (e.g., seed=0, difficulty=0.5):

| Generator | Question | Answer |
|-----------|----------|--------|
| V1 | `$36 - 11$?` | 25 |
| V2 | `$63 \- 1$?` | 62 |

The questions and answers are completely different because:
1. V2 uses RNG to select shape first (consuming RNG state)
2. V2 generates operands based on digit count, not difficulty ranges
3. Different RNG consumption pattern leads to different operand values

## Resolution Options

### Option 1: Modify V2 to Match V1 (Recommended)
Update `_generate_operand` in `binary_op.py` to respect difficulty params:
```python
def _generate_operand(self, digit_count: int, params: Dict, rng: random.Random) -> int:
    # Use params['a_min'], params['a_max'] for first operand
    # Use params['b_min'], params['b_max'] for second operand
    # Constrain to digit_count where possible
    pass
```

Challenges:
- Shape matrix specifies digit counts that may conflict with difficulty ranges
- E.g., shape says "2-digit" but difficulty says "1-9" (single digit)
- Need to reconcile or prioritize one over the other

### Option 2: Regenerate Golden References
Accept that v2 is a new behavioral contract and regenerate golden refs from v2.

Challenges:
- Loses the "correctness guarantee" that golden refs provide
- Would need to manually verify v2 output is valid

### Option 3: Different Architecture
Redesign v2 to use v1's algorithm but with cleaner code structure.
This defeats the purpose of the config-driven shape matrix approach.

## Files Changed (Reverted)

The following changes were attempted and then reverted:

1. `subtraction_v2.py`: Changed registration from `subtraction_2b_v2` to `subtraction_substage_2b` with `override=True`
2. `substage_basic.py`: Commented out v1 `@GeneratorRegistry.register` decorators

After tests failed, changes were reverted to preserve golden contract compliance.

## Current State

- V1 generators remain registered under original names
- V2 generators registered under temporary names (`subtraction_2b_v2`, etc.)
- Golden contract tests PASS
- Task T041 marked as BLOCKED pending architectural decision

## Next Steps

1. Discuss with team: Prioritize golden compatibility vs config-driven architecture
2. If golden compatibility wins: Update BinaryOpGenerator._generate_operand
3. If new architecture wins: Regenerate golden refs from v2
4. Update T041 status after decision
