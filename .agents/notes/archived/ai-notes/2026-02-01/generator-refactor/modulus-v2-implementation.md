# ModulusGenerator v2 Implementation

**Date:** 2026-02-01
**Status:** COMPLETED
**Stage:** 2e (Modulus 1-2 digit)

## Summary

Successfully implemented ModulusGenerator v2 following the refactored architecture pattern. The generator extends BinaryOpGenerator with modulus-specific constraints and uses the ModulusDecomposeStrategy for reasoning steps.

## Files Created/Modified

### Created
1. **`src/olympiad_data/generators/arithmetic/modulus_v2.py`** (NEW)
   - `ModulusGenerator` - Base generator class extending BinaryOpGenerator
   - `ModulusGenerator2e` - Concrete implementation for Stage 2e
   - `create_modulus_2e_generator()` - Factory function
   - Registered as `"modulus_2e_v2"` in GeneratorRegistry

### Modified
2. **`src/olympiad_data/generators/config/arithmetic_stages.py`** (UPDATED)
   - Added `MODULUS_2E_CONFIG` configuration
   - Added to `__all__` exports

## Configuration Details

### MODULUS_2E_CONFIG

```python
StageConfig(
    stage_id="2e",
    domain=Domain.ARITHMETIC,
    operation="modulus",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(2, 2),  # 2-digit mod 2-digit
            OperandShape(2, 1),  # 2-digit mod 1-digit
            OperandShape(1, 1),  # 1-digit mod 1-digit
        ),
        is_commutative=False,  # Modulus is not commutative
    ),
    difficulty_tiers=(
        # 0.00-0.30: Small numbers (dividend 5-20, divisor 2-5)
        # 0.30-0.60: Medium numbers (dividend 10-50, divisor 3-8)
        # 0.60-0.80: Larger numbers (dividend 20-70, divisor 4-10)
        # 0.80-1.00: Full range (dividend 50-99, divisor 5-15)
    ),
    reasoning_strategy="modulus_decompose",
    problem_type="modulus_1_2_digit",
)
```

## Implementation Highlights

### Key Features

1. **Modulus-Specific Constraints**
   - Ensures divisor >= 2 (avoiding division by zero/one)
   - Ensures dividend > divisor for meaningful modulus results
   - Computes quotient for reasoning steps

2. **Symbol Spinning**
   - Uses `spin_mod(rng)` for question symbols (mod, %, \mod)
   - Uses `SCRATCH_MOD` ("mod") for consistent scratchpad notation

3. **Reasoning Steps**
   - Uses `ModulusDecomposeStrategy` (already existed)
   - Generates 3 steps:
     1. Setup: Show the modulus expression
     2. Decompose: Show dividend = divisor × quotient + remainder
     3. Result: Show the remainder

4. **Override Pattern**
   - Overrides `generate()` to use dividend/divisor params instead of generic digit ranges
   - Ensures proper constraint enforcement

### Registry Pattern

The generator uses a concrete class pattern for registration:

```python
class ModulusGenerator2e(ModulusGenerator):
    """Concrete ModulusGenerator for Stage 2e (for registry)."""

    def __init__(self):
        """Initialize with Stage 2e configuration."""
        super().__init__(
            stage_id="2e",
            config=MODULUS_2E_CONFIG,
            reasoning_strategy=ModulusDecomposeStrategy(),
        )

@GeneratorRegistry.register("modulus_2e_v2")
class _ModulusGenerator2eV2(ModulusGenerator2e):
    """Registered modulus generator v2 for Stage 2e."""
    pass
```

This pattern is necessary because `GeneratorRegistry.register()` expects a class that can be instantiated without parameters.

## Testing

### Import Test
```bash
python -c "import sys; sys.path.insert(0, 'src'); from olympiad_data.generators.arithmetic.modulus_v2 import *; print('OK')"
# Output: OK
```

### Functionality Test
```python
from olympiad_data.generators.arithmetic import modulus_v2
from olympiad_data.generators.registry import GeneratorRegistry
import random

gen = GeneratorRegistry.get('modulus_2e_v2')
problem = gen.generate(difficulty=0.5, _rng=random.Random(42))
# Output: {{COMPUTE_QUERY}} $11 mod 3$?
# Answer: 2
# Steps:
#   1. $1|1 mod 3$
#   2. $1|1 = 3 × 3 + 2$
#   3. $= 2$
```

### Validation Results
Tested across multiple seeds and difficulty levels:
- Difficulty 0.2: ✓ (small numbers)
- Difficulty 0.5: ✓ (medium numbers)
- Difficulty 0.8: ✓ (larger numbers)

All modulus calculations correct: dividend % divisor = result

## Architecture Notes

### Why Override generate()?

Unlike simple binary operations (addition, multiplication), modulus has special constraints:
1. Divisor must be >= 2 (no division by 0 or 1)
2. Dividend should be > divisor for meaningful results
3. Need to compute quotient for reasoning steps

The base `BinaryOpGenerator.generate()` uses generic digit-based operand generation, which doesn't naturally enforce these constraints. Therefore, we override `generate()` to:
- Use dividend_min/max and divisor_min/max from difficulty params
- Generate divisor first, then ensure dividend > divisor
- Compute quotient for ModulusDecomposeStrategy

### Compatibility with ModulusDecomposeStrategy

The existing `ModulusDecomposeStrategy` expects problem_data with keys:
- `dividend`: The number being divided
- `divisor`: The modulus
- `result`: The remainder
- `quotient`: The integer quotient

Our generator provides both the strategy-specific keys (dividend, divisor, quotient) and the generic keys (a, b) for compatibility with the BinaryOpGenerator interface.

## Next Steps

1. **Golden Reference Generation**: Generate golden reference file for modulus_2e_v2
2. **Cross-Validation**: Compare output with original modulus_substage_2e
3. **Registry Swap**: After validation, update registry to use v2 by default
4. **Documentation**: Update generator documentation with modulus example

## Related Files

- Original implementation: `src/olympiad_data/generators/arithmetic/substage_basic.py` (line 1224-1345)
- Reasoning strategy: `src/olympiad_data/generators/reasoning/arithmetic.py` (ModulusDecomposeStrategy)
- Base class: `src/olympiad_data/generators/arithmetic/binary_op.py`
- Config types: `src/olympiad_data/generators/config/types.py`

## Lessons Learned

1. **Registry Expects Classes**: The `@GeneratorRegistry.register()` decorator expects a class that can be instantiated without parameters, not a factory function. Solution: Create a concrete subclass with parameterless `__init__`.

2. **Operation-Specific Constraints**: Not all binary operations fit the simple BinaryOpGenerator pattern. Modulus (and division) require special constraint handling, which is why we override `generate()`.

3. **Strategy Interface Flexibility**: The problem_data dict serves as a flexible interface between generators and reasoning strategies. Include both operation-specific keys (dividend/divisor) and generic keys (a/b) for maximum compatibility.

4. **Difficulty Params vs Shape Matrix**: For operations with asymmetric constraints (like modulus), difficulty params can specify different ranges for each operand (dividend vs divisor), which is more flexible than the shape matrix's digit-count approach.
