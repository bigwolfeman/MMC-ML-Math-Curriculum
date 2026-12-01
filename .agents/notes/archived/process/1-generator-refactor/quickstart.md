# Quickstart: Generator Architecture Refactor

## Prerequisites

- Python 3.10+
- pytest installed (`uv pip install pytest`)
- Repository cloned and on branch `1-generator-refactor`

## Getting Started

### 1. Generate Golden References (Phase 0)

Before any code changes, capture current behavior:

```bash
# Create the script first, then run:
python scripts/generate_golden_refs.py

# Verify determinism:
python scripts/generate_golden_refs.py --verify

# Run contract tests:
pytest tests/test_golden_contracts.py -v
```

### 2. Understand Current Architecture

Key files to review:
- `src/olympiad_data/generators/base.py` - ProblemGenerator ABC
- `src/olympiad_data/generators/registry.py` - Registration system
- `src/olympiad_data/generators/arithmetic/substage_basic.py` - Current 29 generators

### 3. New File Locations

After refactor, code will be organized as:

```
src/olympiad_data/generators/
├── config/
│   ├── __init__.py
│   ├── types.py              # OperandShape, StageConfig, DifficultyTier
│   └── arithmetic_stages.py  # Stage configs for arithmetic
│
├── reasoning/
│   ├── __init__.py           # ReasoningStrategy protocol
│   └── arithmetic.py         # Carry, Borrow, Distributive strategies
│
├── arithmetic/
│   ├── binary_op.py          # BinaryOpGenerator base class
│   ├── addition_v2.py        # New AdditionGenerator
│   ├── subtraction_v2.py     # New SubtractionGenerator
│   └── ...                   # Other operation generators
```

## Development Workflow

### Adding a New Strategy

1. Create strategy class in `reasoning/arithmetic.py`:

```python
class MyStrategy:
    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        a = problem_data["a"]
        b = problem_data["b"]
        result = problem_data["result"]

        return (
            ReasoningStep(content=f"${a} + {b}$", operation="setup"),
            ReasoningStep(content=f"$= {result}$", operation="compute"),
        )
```

2. Register in strategy registry.

### Adding a New Stage Config

1. Define config in `config/arithmetic_stages.py`:

```python
MY_STAGE_CONFIG = StageConfig(
    stage_id="2x",
    domain=Domain.ARITHMETIC,
    operation="addition",
    operand_shapes=(
        OperandShape(a_digits=(2, 2), b_digits=(2, 2), weight=1.0),
    ),
    difficulty_tiers=(
        DifficultyTier(threshold=0.5, params={"a_min": 10, "a_max": 50}),
        DifficultyTier(threshold=1.0, params={"a_min": 10, "a_max": 99}),
    ),
    reasoning_strategy="carry_pattern",
    problem_type="my_addition",
)
```

2. Register generator using factory.

### Running Tests

```bash
# Run all tests
pytest

# Run golden contract tests only
pytest tests/test_golden_contracts.py -v

# Run shape coverage tests
pytest tests/test_shape_coverage.py -v

# Run with coverage
pytest --cov=olympiad_data.generators
```

### Verifying Migration

For each generator migration:

1. Create v2 generator with same behavior
2. Register under temporary name (e.g., "addition_2a_v2")
3. Run cross-validation test:

```python
def test_v1_v2_equivalence():
    v1 = GeneratorRegistry.get("addition_substage_2a")
    v2 = GeneratorRegistry.get("addition_2a_v2")

    for seed in range(1000):
        rng1 = random.Random(seed)
        rng2 = random.Random(seed)

        p1 = v1.generate(difficulty=0.5, _rng=rng1)
        p2 = v2.generate(difficulty=0.5, _rng=rng2)

        assert p1.question_template == p2.question_template
        assert p1.answer == p2.answer
```

4. Once passing, swap registration names.

## Key Design Decisions

### Why RNG Parameter?

Current generators use `random.randint()` directly, making output non-deterministic. The `_rng` parameter allows:
- Deterministic testing with golden references
- Reproducible experiments
- Parallel generation without interference

### Why OperandShape?

Digit combinations (3×1, 3×2, 3×3) are currently implicit. OperandShape makes them:
- Explicit and documented
- Configurable from outside
- Testable for coverage

### Why Reasoning Strategies?

Reasoning step generation is duplicated across generators. Strategies:
- Eliminate duplication
- Enable composition
- Simplify testing

## Common Issues

### Golden Test Failures After Refactor

If a golden test fails, it means behavior changed. Either:
1. **Bug in refactor**: Fix the implementation
2. **Intentional change**: Regenerate golden files with documentation

### Shape Not Observed

If a shape coverage test fails:
1. Check operand shape weights in config
2. Increase sample count for rare shapes
3. Verify shape constraints don't exclude values

### Import Errors

During migration, ensure:
1. Old imports still work via bridge
2. New modules are properly exported
3. Circular imports avoided

## Resources

- **Spec**: `specs/1-generator-refactor/spec.md`
- **Data Model**: `specs/1-generator-refactor/data-model.md`
- **Contracts**: `specs/1-generator-refactor/contracts/`
- **Tasks**: `specs/1-generator-refactor/tasks.md`
