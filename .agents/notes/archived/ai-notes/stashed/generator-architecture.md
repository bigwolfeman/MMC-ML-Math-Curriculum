# Generator Architecture Guide

This document describes the refactored generator architecture for arithmetic problem generation. The new system replaces the monolithic `substage_basic.py` (3800+ lines) with a modular, configuration-driven design.

## Table of Contents

1. [Overview](#overview)
2. [Key Concepts](#key-concepts)
3. [Architecture Components](#architecture-components)
4. [How to Add a New Stage](#how-to-add-a-new-stage)
5. [How to Create a Custom Reasoning Strategy](#how-to-create-a-custom-reasoning-strategy)
6. [Registry System](#registry-system)
7. [Migration Guide: v1 to v2](#migration-guide-v1-to-v2)

---

## Overview

The generator architecture follows a **configuration-driven** design pattern where:

- **StageConfig** defines WHAT to generate (shapes, difficulty tiers, problem type)
- **BinaryOpGenerator** defines HOW to generate (operation logic, symbols)
- **ReasoningStrategy** defines HOW to explain (solution steps)

This separation allows adding new stages without writing new classes - just define a new configuration.

### Design Principles

1. **Configuration over Code**: Stage behavior is defined by data, not class hierarchies
2. **Explicit Shape Coverage**: All operand digit combinations are enumerated, not sampled probabilistically
3. **Composable Strategies**: Reasoning step generation is extracted into reusable components
4. **Deterministic Generation**: All generators accept an RNG for reproducible output
5. **Backward Compatibility**: All existing registry names continue to work

---

## Key Concepts

### OperandShape

Defines exact digit counts for binary operations.

```python
from olympiad_data.generators.config.types import OperandShape

# 4-digit + 3-digit
shape = OperandShape(a_digits=4, b_digits=3)
print(shape.key)  # "4x3"

# Get value range for 4 digits
min_val, max_val = shape.value_range(4)  # (1000, 9999)

# Get commuted version
commuted = shape.commuted()  # OperandShape(3, 4)
```

**File**: `src/olympiad_data/generators/config/types.py`

### ShapeMatrix

Complete enumeration of required shapes for a stage.

```python
from olympiad_data.generators.config.types import ShapeMatrix, OperandShape

# Commutative operation (addition, multiplication)
add_matrix = ShapeMatrix(
    shapes=(
        OperandShape(4, 4),  # 4-digit + 4-digit
        OperandShape(4, 3),  # 4-digit + 3-digit
        OperandShape(4, 2),  # 4-digit + 2-digit
        OperandShape(4, 1),  # 4-digit + 1-digit
    ),
    is_commutative=True,  # Generates BOTH a+b AND b+a
)

# Total variants: 4 shapes x 2 orderings = 8
print(add_matrix.total_variants)  # 8

# Get all variants with commutation flag
variants = add_matrix.get_all_variants()
# [(OperandShape(4,4), False), (OperandShape(4,4), True),
#  (OperandShape(4,3), False), (OperandShape(3,4), True), ...]

# Non-commutative operation (subtraction, division)
sub_matrix = ShapeMatrix(
    shapes=(OperandShape(4, 4), OperandShape(4, 3)),
    is_commutative=False,  # Only canonical ordering (avoids negative results)
)
print(sub_matrix.total_variants)  # 2
```

**Critical Note**: Set `is_commutative=False` for subtraction and division to avoid:
- Subtraction producing negative results (`3-digit - 4-digit`)
- Division producing fractions (`3-digit / 4-digit`)

### DifficultyTier

Maps difficulty thresholds to parameter ranges.

```python
from olympiad_data.generators.config.types import DifficultyTier

# Easy tier (difficulty 0.0 - 0.25)
easy = DifficultyTier(
    threshold=0.25,
    params={"a_min": 1, "a_max": 4, "b_min": 1, "b_max": 4}
)

# Hard tier (difficulty 0.75 - 1.0)
hard = DifficultyTier(
    threshold=1.0,
    params={"a_min": 50, "a_max": 99, "b_min": 50, "b_max": 99}
)
```

Tiers must be ordered by threshold (ascending) and the final tier should have `threshold=1.0`.

### StageConfig

Complete configuration for a curriculum stage.

```python
from olympiad_data.core.types import Domain
from olympiad_data.generators.config.types import (
    StageConfig, ShapeMatrix, OperandShape, DifficultyTier
)

ADDITION_2H_CONFIG = StageConfig(
    stage_id="2h",                    # Stage identifier
    domain=Domain.ARITHMETIC,          # Mathematical domain
    operation="addition",              # Operation name
    shape_matrix=ShapeMatrix(          # Required shapes
        shapes=(
            OperandShape(4, 4),
            OperandShape(4, 3),
            OperandShape(4, 2),
            OperandShape(4, 1),
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(                 # Progressive difficulty
        DifficultyTier(0.3, {"a_min": 1000, "a_max": 3000, "b_min": 1, "b_max": 3000}),
        DifficultyTier(0.6, {"a_min": 2500, "a_max": 6000, "b_min": 1, "b_max": 6000}),
        DifficultyTier(1.0, {"a_min": 5000, "a_max": 9999, "b_min": 1, "b_max": 9999}),
    ),
    reasoning_strategy="carry_pattern", # Strategy name
    problem_type="addition_4digit",     # Problem type identifier
)

# Usage
params = ADDITION_2H_CONFIG.get_params_for_difficulty(0.5)
# Returns tier with threshold=0.6: {"a_min": 2500, ...}

variants = ADDITION_2H_CONFIG.get_shape_variants()
# Returns all (shape, is_commuted) pairs for complete coverage
```

**File**: `src/olympiad_data/generators/config/arithmetic_stages.py`

### BinaryOpGenerator

Abstract base class for all `a OP b` generators.

```python
from olympiad_data.generators.arithmetic.binary_op import BinaryOpGenerator

class AdditionGenerator(BinaryOpGenerator):
    """Addition generator using config-driven architecture."""

    def _compute(self, a: int, b: int) -> int:
        """Compute the operation result."""
        return a + b

    def _get_symbol(self, rng: random.Random) -> str:
        """Get the operation symbol for question template."""
        return "+"

    def _get_scratchpad_symbol(self) -> str:
        """Get fixed symbol for reasoning steps."""
        return "+"
```

The base class handles:
- Shape sampling from the config's shape matrix
- Operand generation respecting digit counts
- Commutation logic
- Difficulty tier parameter lookup
- Problem construction with reasoning steps

**File**: `src/olympiad_data/generators/arithmetic/binary_op.py`

---

## Architecture Components

### Directory Structure

```
src/olympiad_data/generators/
├── config/
│   ├── __init__.py           # Exports all config types
│   ├── types.py              # OperandShape, ShapeMatrix, DifficultyTier, StageConfig
│   └── arithmetic_stages.py  # All arithmetic stage configurations
├── reasoning/
│   ├── __init__.py           # Exports ReasoningStrategy protocol
│   └── arithmetic.py         # CarryPattern, BorrowPattern, Distributive, etc.
├── arithmetic/
│   ├── binary_op.py          # BinaryOpGenerator base class
│   ├── addition_v2.py        # AdditionGenerator
│   ├── subtraction_v2.py     # SubtractionGenerator
│   ├── multiplication_v2.py  # MultiplicationGenerator
│   ├── division_v2.py        # DivisionGenerator
│   ├── modulus_v2.py         # ModulusGenerator
│   ├── comparison_v2.py      # ComparisonGenerator
│   ├── mixed_v2.py           # MixedOpsGenerator
│   └── negative_v2.py        # NegativeAddSubGenerator, etc.
├── base.py                   # ProblemGenerator abstract base
└── registry.py               # GeneratorRegistry
```

### Component Flow

```
StageConfig (defines behavior)
     │
     ▼
BinaryOpGenerator (executes config)
     │
     ├──► _get_next_shape_variant() → selects shape from matrix
     ├──► _generate_operand() → creates operands with correct digit count
     ├──► _compute() → performs the operation (subclass implements)
     └──► ReasoningStrategy.generate_steps() → creates solution steps
           │
           ▼
        Problem (output)
```

---

## How to Add a New Stage

Adding a new arithmetic stage requires 3 steps:

### Step 1: Define the Stage Configuration

Create or update configurations in `arithmetic_stages.py`:

```python
# src/olympiad_data/generators/config/arithmetic_stages.py

ADDITION_5DIGIT_CONFIG = StageConfig(
    stage_id="2s",                     # New stage ID
    domain=Domain.ARITHMETIC,
    operation="addition",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(5, 5),        # 5-digit + 5-digit
            OperandShape(5, 4),        # 5-digit + 4-digit
            OperandShape(5, 3),        # 5-digit + 3-digit
            OperandShape(5, 2),        # 5-digit + 2-digit
            OperandShape(5, 1),        # 5-digit + 1-digit
        ),
        is_commutative=True,           # Addition is commutative
    ),
    difficulty_tiers=(
        DifficultyTier(0.3, {"a_min": 10000, "a_max": 30000, "b_min": 1, "b_max": 30000}),
        DifficultyTier(0.6, {"a_min": 25000, "a_max": 60000, "b_min": 1, "b_max": 60000}),
        DifficultyTier(1.0, {"a_min": 50000, "a_max": 99999, "b_min": 1, "b_max": 99999}),
    ),
    reasoning_strategy="carry_pattern",
    problem_type="addition_5digit",
)

# Add to __all__
__all__ = [
    # ... existing exports
    "ADDITION_5DIGIT_CONFIG",
]
```

### Step 2: Register the Generator

Add a registration class in the appropriate generator module:

```python
# src/olympiad_data/generators/arithmetic/addition_v2.py

from olympiad_data.generators.config.arithmetic_stages import ADDITION_5DIGIT_CONFIG

@GeneratorRegistry.register("addition_5digit_2s")
class Addition5DigitV2(AdditionGenerator):
    """Addition generator for Stage 2s (5 digits)."""

    def __init__(self):
        super().__init__("2s", ADDITION_5DIGIT_CONFIG, CarryPatternStrategy())
```

### Step 3: Verify with Tests

Create a test to verify the generator works correctly:

```python
# tests/test_addition_5digit.py

import random
from olympiad_data.generators.registry import GeneratorRegistry

def test_addition_5digit_generates_correctly():
    gen = GeneratorRegistry.get("addition_5digit_2s")
    rng = random.Random(42)

    for _ in range(10):
        problem = gen.generate(difficulty=0.5, _rng=rng)

        assert problem.numeric_answer is not None
        assert problem.domain.value == "arithmetic"
        assert len(problem.steps) >= 2

        # Verify 5-digit operands appear
        # (extraction logic depends on question format)
```

---

## How to Create a Custom Reasoning Strategy

Reasoning strategies encapsulate how to generate solution steps. They follow the `ReasoningStrategy` protocol.

### Step 1: Implement the Protocol

```python
# src/olympiad_data/generators/reasoning/custom.py

from typing import Any, Dict, Tuple
from olympiad_data.core.types import ReasoningStep
from olympiad_data.generators.reasoning import ReasoningStrategy

class MyCustomStrategy:
    """Custom reasoning strategy for special operations."""

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps from problem data.

        Args:
            problem_data: Dict containing at minimum:
                - a: First operand
                - b: Second operand
                - result: Computed result

        Returns:
            Tuple of ReasoningStep instances
        """
        a = problem_data["a"]
        b = problem_data["b"]
        result = problem_data["result"]

        return (
            ReasoningStep(content=f"${a} op {b}$", operation="setup"),
            ReasoningStep(content=f"Intermediate step: ...", operation="compute"),
            ReasoningStep(content=f"$= {result}$", operation="result"),
        )
```

### Step 2: Use in a Generator

```python
# In your generator class

from olympiad_data.generators.reasoning.custom import MyCustomStrategy

@GeneratorRegistry.register("my_custom_generator")
class MyCustomGenerator(BinaryOpGenerator):
    def __init__(self):
        config = MY_CUSTOM_CONFIG
        strategy = MyCustomStrategy()  # Use your strategy
        super().__init__("custom", config, strategy)

    def _compute(self, a: int, b: int) -> int:
        return a * b + 1  # Your operation

    def _get_symbol(self, rng: random.Random) -> str:
        return "op"

    def _get_scratchpad_symbol(self) -> str:
        return "op"
```

### Available Built-in Strategies

| Strategy | Operations | Steps Generated |
|----------|------------|-----------------|
| `CarryPatternStrategy` | Addition | setup, carry pattern (C:1\|0\|...), compute |
| `BorrowPatternStrategy` | Subtraction | setup, borrow pattern (B:0\|1\|...), compute |
| `DistributiveStrategy` | Multiplication | setup, decompose, distribute, partial, compute |
| `LongDivisionStrategy` | Division (multi-step) | setup, division steps, result |
| `VerifyFactorizationStrategy` | Division (simple) | setup, factor verification, result |
| `ModulusDecomposeStrategy` | Modulus | setup, decomposition, result |
| `SimpleComputeStrategy` | Comparison, etc. | setup, result |

**File**: `src/olympiad_data/generators/reasoning/arithmetic.py`

---

## Registry System

The `GeneratorRegistry` manages all generator registrations and provides lookup functionality.

### Registration

Generators are registered using a decorator:

```python
from olympiad_data.generators.registry import GeneratorRegistry

@GeneratorRegistry.register("addition_substage_2a")
class AdditionSubstage2a(AdditionGenerator):
    def __init__(self):
        super().__init__("2a", ADDITION_2A_CONFIG, CarryPatternStrategy())
```

### Retrieval

```python
from olympiad_data.generators.registry import GeneratorRegistry

# Get a generator instance
gen = GeneratorRegistry.get("addition_substage_2a")

# Get the generator class
gen_class = GeneratorRegistry.get_class("addition_substage_2a")

# List all registered generators
all_names = GeneratorRegistry.list_all()

# Get generators by domain
arithmetic_gens = GeneratorRegistry.get_by_domain(Domain.ARITHMETIC)

# Get generators by stage
stage_2_gens = GeneratorRegistry.get_by_stage("2")
```

### Name Conventions

All v1 generator names are preserved for backward compatibility:

```
addition_substage_2a     # 1-2 digit addition
subtraction_substage_2b  # 1-2 digit subtraction
multiplication_substage_2c  # 1-2 digit multiplication
division_substage_2d     # 1-2 digit division
modulus_substage_2e      # modulus
addition_3digit_2f       # 3-digit addition
subtraction_3digit_2g    # 3-digit subtraction
addition_4digit_2h       # 4-digit addition
subtraction_4digit_2i    # 4-digit subtraction
multiplication_3digit_2j # 3-digit multiplication
division_3digit_2k       # 3-digit division
multiplication_4digit_2l # 4-digit multiplication
division_4digit_2m       # 4-digit division
# ... etc
```

---

## Migration Guide: v1 to v2

### For Users of Generators

**No changes required.** All existing code using `GeneratorRegistry.get("generator_name")` continues to work identically.

```python
# This works exactly the same before and after refactor
from olympiad_data.generators.registry import GeneratorRegistry

gen = GeneratorRegistry.get("addition_substage_2a")
problem = gen.generate(difficulty=0.5)
```

### For Contributors Extending Generators

If you previously subclassed generator classes directly from `substage_basic.py`:

**Before (v1)**:
```python
from olympiad_data.generators.arithmetic.substage_basic import AdditionSubstage2a

class MyCustomAddition(AdditionSubstage2a):
    def generate(self, **kwargs):
        problem = super().generate(**kwargs)
        # customize...
        return problem
```

**After (v2)**:
```python
from olympiad_data.generators.arithmetic.addition_v2 import AdditionGenerator
from olympiad_data.generators.config.arithmetic_stages import ADDITION_2A_CONFIG
from olympiad_data.generators.reasoning.arithmetic import CarryPatternStrategy

class MyCustomAddition(AdditionGenerator):
    def __init__(self):
        super().__init__("2a", ADDITION_2A_CONFIG, CarryPatternStrategy())

    def generate(self, **kwargs):
        problem = super().generate(**kwargs)
        # customize...
        return problem
```

### New Features Available

The v2 architecture provides new capabilities:

```python
import random
from olympiad_data.generators.config.types import OperandShape

gen = GeneratorRegistry.get("addition_substage_2a")

# Deterministic generation with RNG
rng = random.Random(42)
problem = gen.generate(difficulty=0.5, _rng=rng)

# Force specific shape
shape = OperandShape(a_digits=2, b_digits=1)
problem = gen.generate(operand_shape=shape, _rng=rng)

# Force commutation
problem = gen.generate(commute=True, _rng=rng)   # Always b + a
problem = gen.generate(commute=False, _rng=rng)  # Always a + b
```

### Testing Migration

To verify your code works with v2 generators:

1. Run existing tests - they should pass unchanged
2. Add determinism tests with `_rng` parameter
3. Optionally add shape coverage tests

```python
def test_determinism():
    gen = GeneratorRegistry.get("addition_substage_2a")

    p1 = gen.generate(difficulty=0.5, _rng=random.Random(42))
    p2 = gen.generate(difficulty=0.5, _rng=random.Random(42))

    assert p1.question_template == p2.question_template
    assert p1.answer == p2.answer
    assert p1.numeric_answer == p2.numeric_answer
```

---

## Quick Reference

### File Locations

| Component | Path |
|-----------|------|
| Config types | `src/olympiad_data/generators/config/types.py` |
| Stage configs | `src/olympiad_data/generators/config/arithmetic_stages.py` |
| Reasoning strategies | `src/olympiad_data/generators/reasoning/arithmetic.py` |
| Base class | `src/olympiad_data/generators/arithmetic/binary_op.py` |
| Addition generator | `src/olympiad_data/generators/arithmetic/addition_v2.py` |
| Registry | `src/olympiad_data/generators/registry.py` |

### Common Patterns

**Create a generator for an existing operation type:**
```python
@GeneratorRegistry.register("my_addition_stage")
class MyAdditionStage(AdditionGenerator):
    def __init__(self):
        super().__init__("my_stage", MY_STAGE_CONFIG, CarryPatternStrategy())
```

**Create a generator for a new operation type:**
```python
class MyOperationGenerator(BinaryOpGenerator):
    def _compute(self, a: int, b: int) -> int:
        return ...  # Your operation

    def _get_symbol(self, rng: random.Random) -> str:
        return "..."  # Symbol for question

    def _get_scratchpad_symbol(self) -> str:
        return "..."  # Symbol for reasoning steps
```

**Test a generator:**
```python
def test_my_generator():
    gen = GeneratorRegistry.get("my_generator_name")
    rng = random.Random(42)

    for _ in range(100):
        problem = gen.generate(difficulty=0.5, _rng=rng)
        assert problem.numeric_answer is not None
```
