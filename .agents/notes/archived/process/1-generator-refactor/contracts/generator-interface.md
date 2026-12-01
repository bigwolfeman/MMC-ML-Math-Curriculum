# Generator Interface Contract

## ProblemGenerator.generate()

### Signature

```python
def generate(
    self,
    problem_type: Optional[str] = None,
    difficulty: float = 0.5,
    *,
    max_digits: Optional[int] = None,
    min_digits: Optional[int] = None,
    operand_shape: Optional[OperandShape] = None,
    commute: Optional[bool] = None,
    _rng: Optional[random.Random] = None,
) -> Problem
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `problem_type` | `str \| None` | `None` | Specific problem type; if None, use generator default |
| `difficulty` | `float` | `0.5` | Difficulty level in range [0.0, 1.0] |
| `max_digits` | `int \| None` | `None` | Maximum digits for operands (legacy) |
| `min_digits` | `int \| None` | `None` | Minimum digits for operands (legacy) |
| `operand_shape` | `OperandShape \| None` | `None` | Explicit shape specification; if None, sample from config |
| `commute` | `bool \| None` | `None` | Force commutation; if None, random per shape.commute_prob |
| `_rng` | `random.Random \| None` | `None` | RNG for deterministic output; if None, create new |

### Return Value

Returns a `Problem` instance with:
- `question_template`: String with `{{SLOT}}` markers
- `steps`: Tuple of `ReasoningStep` instances
- `answer`: String answer
- `stage`: Integer stage (1-18)
- `domain`: `Domain` enum value
- `problem_type`: String type identifier
- `difficulty`: Float in [0.0, 1.0]
- `numeric_answer`: Optional float
- `symbolic_answer`: Optional string

### Behavioral Contracts

#### Determinism Contract

```python
# Same RNG seed + same parameters = identical output
rng1 = random.Random(42)
rng2 = random.Random(42)
gen = GeneratorRegistry.get("addition_substage_2a")

p1 = gen.generate(difficulty=0.5, _rng=rng1)
p2 = gen.generate(difficulty=0.5, _rng=rng2)

assert p1.question_template == p2.question_template
assert p1.answer == p2.answer
assert p1.numeric_answer == p2.numeric_answer
assert len(p1.steps) == len(p2.steps)
for s1, s2 in zip(p1.steps, p2.steps):
    assert s1.content == s2.content
```

#### Commutation Contract

```python
gen = GeneratorRegistry.get("multiplication_substage_2c")

# commute=False: always a × b order (a generated first)
rng = random.Random(42)
p_no_commute = gen.generate(difficulty=0.5, commute=False, _rng=rng)

# commute=True: always b × a order (operands swapped)
rng = random.Random(42)
p_commute = gen.generate(difficulty=0.5, commute=True, _rng=rng)

# Same operands, different order in template
# (actual verification depends on parsing question_template)
```

#### Shape Contract

```python
gen = GeneratorRegistry.get("multiplication_3digit_2j")
shape = OperandShape(a_digits=(3, 3), b_digits=(1, 1), commute_prob=0.0)

rng = random.Random(42)
p = gen.generate(operand_shape=shape, _rng=rng)

# Verify shape is respected
a, b = extract_operands(p.question_template)  # Helper function
assert 100 <= a <= 999  # 3 digits
assert 1 <= b <= 9       # 1 digit
```

#### Backward Compatibility Contract

```python
# All legacy calls continue to work
gen = GeneratorRegistry.get("addition_substage_2a")

# Legacy signature (no new params)
p = gen.generate()
assert isinstance(p, Problem)

# Legacy with difficulty only
p = gen.generate(difficulty=0.8)
assert isinstance(p, Problem)

# Legacy with max_digits
p = gen.generate(max_digits=2)
assert isinstance(p, Problem)
```

---

## ReasoningStrategy Protocol

### Signature

```python
class ReasoningStrategy(Protocol):
    def generate_steps(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]
```

### Input Contract

`problem_data` must contain:

| Key | Type | Description |
|-----|------|-------------|
| `a` | `int` | First operand (after potential commutation) |
| `b` | `int` | Second operand |
| `result` | `int` | Computed result |

Strategy-specific keys:

| Strategy | Additional Keys |
|----------|-----------------|
| Carry/Borrow | (none) |
| Distributive | (none) |
| VerifyFactorization | `dividend`, `divisor`, `quotient` |
| SignRule | `sign_a`, `sign_b`, `pattern` |

### Output Contract

Returns `Tuple[ReasoningStep, ...]` where:
- At least 1 step
- Each step has non-empty `content`
- Content uses fixed scratchpad symbols (SCRATCH_TIMES, etc.)
- Steps are semantically ordered (setup → computation → result)

### Statelessness Contract

```python
strategy = CarryPatternStrategy()

data1 = {"a": 47, "b": 38, "result": 85}
data2 = {"a": 99, "b": 1, "result": 100}

# Strategies have no state; same input = same output
steps1a = strategy.generate_steps(data1)
steps1b = strategy.generate_steps(data1)
assert steps1a == steps1b

# Different input = different output
steps2 = strategy.generate_steps(data2)
assert steps1a != steps2
```

---

## Golden Reference Contract

### File Format

```json
{
  "generator_name": "addition_substage_2a",
  "generated_at": "2026-01-31T12:00:00Z",
  "python_version": "3.11.0",
  "problems": [
    {
      "index": 0,
      "seed": 42,
      "difficulty": 0.5,
      "expected": {
        "question_template": "{{COMPUTE_QUERY}} $47 + 38$?",
        "answer": "85",
        "numeric_answer": 85.0,
        "step_count": 3,
        "steps": [
          {"content": "$4|7 + 3|8$", "operation": "setup"},
          {"content": "C:0|1|0", "operation": "carry"},
          {"content": "$= 8|5$", "operation": "compute"}
        ]
      }
    }
  ]
}
```

### Verification Contract

```python
def verify_golden_reference(generator_name: str, golden: Dict) -> bool:
    gen = GeneratorRegistry.get(generator_name)

    for problem in golden["problems"]:
        rng = random.Random(problem["seed"])
        actual = gen.generate(
            difficulty=problem["difficulty"],
            _rng=rng,
        )
        expected = problem["expected"]

        # Exact string match for question template
        assert actual.question_template == expected["question_template"]

        # Exact string match for answer
        assert actual.answer == expected["answer"]

        # Numeric comparison with tolerance
        if expected["numeric_answer"] is not None:
            assert abs(actual.numeric_answer - expected["numeric_answer"]) < 1e-9

        # Step count match
        assert len(actual.steps) == expected["step_count"]

        # Step content match
        for i, (actual_step, expected_step) in enumerate(zip(actual.steps, expected["steps"])):
            assert actual_step.content == expected_step["content"], f"Step {i} mismatch"
            if expected_step.get("operation"):
                assert actual_step.operation == expected_step["operation"]

    return True
```

### Regeneration Policy

Golden references should be regenerated when:
1. Bug fix changes output (document the bug)
2. Intentional format change (document rationale)
3. New generator added

Golden references should NOT be regenerated when:
1. Refactoring internal code (that's what they test!)
2. Performance optimization
3. Adding new parameters with backward-compatible defaults

---

## Registry Contract

### Registration

```python
# Decorator registers class, not instance
@GeneratorRegistry.register("my_generator")
class MyGenerator(ProblemGenerator):
    ...

# Class is now retrievable
gen_class = GeneratorRegistry.get_class("my_generator")
assert gen_class is MyGenerator

# Instance is created on get()
gen = GeneratorRegistry.get("my_generator")
assert isinstance(gen, MyGenerator)
```

### Name Stability

All existing generator names must remain valid after refactor:

```python
REQUIRED_NAMES = [
    "addition_substage_2a",
    "subtraction_substage_2b",
    "multiplication_substage_2c",
    "division_substage_2d",
    "modulus_substage_2e",
    "addition_3digit_2f",
    "subtraction_3digit_2g",
    "addition_4digit_2h",
    "subtraction_4digit_2i",
    "multiplication_3digit_2j",
    "division_3digit_2k",
    "multiplication_4digit_2l",
    "division_4digit_2m",
    # ... all 32 substage generators
]

for name in REQUIRED_NAMES:
    gen = GeneratorRegistry.get(name)
    assert gen is not None
```

---

## Shape Coverage Contract

### Shape Matrix by Generator

Each generator has a defined shape matrix with explicit coverage requirements.

```python
# Shape matrices define REQUIRED shapes (not probabilistic)
SHAPE_MATRICES = {
    "addition_substage_2a": ShapeMatrix(
        shapes=(OperandShape(2, 2), OperandShape(2, 1)),
        is_commutative=True,  # Generates both orderings
    ),
    # Variants: (2,2), (2,2)commuted, (2,1), (1,2)commuted = 4 variants

    "multiplication_3digit_2j": ShapeMatrix(
        shapes=(OperandShape(3, 3), OperandShape(3, 2), OperandShape(3, 1)),
        is_commutative=True,
    ),
    # Variants: 3 shapes × 2 orderings = 6 variants

    "subtraction_4digit_2i": ShapeMatrix(
        shapes=(OperandShape(4, 4), OperandShape(4, 3), OperandShape(4, 2), OperandShape(4, 1)),
        is_commutative=False,  # NO commutation to avoid negative results
    ),
    # Variants: 4 shapes × 1 ordering = 4 variants
}
```

### Coverage Test Contract (Enumeration-Based)

```python
def test_shape_coverage(generator_name: str):
    """Verify deterministic coverage of all shape matrix entries."""
    gen = GeneratorRegistry.get(generator_name)
    matrix = SHAPE_MATRICES[generator_name]
    required_variants = matrix.get_all_variants()

    observed = set()

    # Generate problems cycling through all variants
    num_variants = matrix.total_variants
    # Generate 2x the variants to verify cycling works
    for seed in range(num_variants * 2):
        rng = random.Random(seed)
        p = gen.generate(_rng=rng)
        shape = extract_shape(p)  # Returns (a_digits, b_digits)
        observed.add(shape)

    # ALL required variants must be observed (not statistical - deterministic)
    for shape, is_commuted in required_variants:
        shape_tuple = (shape.a_digits, shape.b_digits)
        assert shape_tuple in observed, f"Shape {shape_tuple} (commuted={is_commuted}) never observed"

    # Verify no unexpected shapes
    expected_tuples = {(s.a_digits, s.b_digits) for s, _ in required_variants}
    unexpected = observed - expected_tuples
    assert not unexpected, f"Unexpected shapes observed: {unexpected}"
```

### Boundary Protection Contract

```python
def test_non_commutative_boundaries(generator_name: str):
    """Verify non-commutative operations respect result boundaries."""
    gen = GeneratorRegistry.get(generator_name)
    matrix = SHAPE_MATRICES[generator_name]

    if matrix.is_commutative:
        pytest.skip("Only applies to non-commutative operations")

    for seed in range(100):
        rng = random.Random(seed)
        p = gen.generate(_rng=rng)

        if "subtraction" in generator_name:
            # Result must be non-negative
            assert p.numeric_answer >= 0, f"Negative result: {p.question_template}"

        if "division" in generator_name:
            # Result must be integer >= 1 (or == 0 for exact division with 0)
            assert p.numeric_answer == int(p.numeric_answer), f"Non-integer result: {p.question_template}"
```
