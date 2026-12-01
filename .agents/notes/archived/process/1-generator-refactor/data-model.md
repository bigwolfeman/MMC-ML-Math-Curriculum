# Data Model: Generator Architecture Refactor

## Entity Relationship Diagram

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  StageConfig    │────▶│  OperandShape   │     │ReasoningStrategy│
│                 │ 1:N │                 │     │   (Protocol)    │
│ - stage_id      │     │ - a_digits      │     │                 │
│ - domain        │     │ - b_digits      │     │ + generate_steps│
│ - shapes[]      │     │ - commute_prob  │     └────────┬────────┘
│ - diff_tiers    │     │ - weight        │              │
│ - strategy_ref  │     └─────────────────┘              │
└────────┬────────┘                                      │
         │                                               │
         │ configures                                    │ implements
         ▼                                               │
┌─────────────────┐                            ┌─────────┴─────────┐
│BinaryOpGenerator│◀───────────────────────────│ CarryStrategy     │
│                 │                            │ BorrowStrategy    │
│ - stage_id      │                            │ DistributiveStrat │
│ - config        │                            │ VerifyFactorStrat │
│ - strategy      │                            │ SignRuleStrategy  │
│                 │                            └───────────────────┘
│ + generate()    │
│ + _compute()    │
└────────┬────────┘
         │ produces
         ▼
┌─────────────────┐     ┌─────────────────┐
│    Problem      │────▶│ ReasoningStep   │
│   (existing)    │ 1:N │   (existing)    │
└─────────────────┘     └─────────────────┘


┌─────────────────┐
│ GoldenReference │  (test fixture)
│                 │
│ - generator_name│
│ - seed          │
│ - difficulty    │
│ - expected{}    │
└─────────────────┘
```

---

## New Entities

### OperandShape

Defines a specific digit combination for binary operations (exact counts, not ranges).

```python
@dataclass(frozen=True)
class OperandShape:
    """Specification for exact operand digit counts in binary operations."""

    a_digits: int  # Exact digit count for operand a (e.g., 4 for ####)
    b_digits: int  # Exact digit count for operand b (e.g., 3 for ###)

    def __post_init__(self):
        # Validation
        assert 1 <= self.a_digits <= 10, f"a_digits must be 1-10, got {self.a_digits}"
        assert 1 <= self.b_digits <= 10, f"b_digits must be 1-10, got {self.b_digits}"

    @property
    def key(self) -> str:
        """Canonical identifier for logging/debugging."""
        return f"{self.a_digits}x{self.b_digits}"

    def commuted(self) -> "OperandShape":
        """Return shape with operands swapped."""
        return OperandShape(a_digits=self.b_digits, b_digits=self.a_digits)

    def value_range(self, digit_count: int) -> Tuple[int, int]:
        """Return (min_value, max_value) for given digit count."""
        if digit_count == 1:
            return (1, 9)  # Exclude 0 as leading digit
        min_val = 10 ** (digit_count - 1)
        max_val = (10 ** digit_count) - 1
        return (min_val, max_val)
```

**Relationships**:
- Contained by `ShapeMatrix.shapes` (1:N)
- Used by `BinaryOpGenerator.generate()` for operand generation

---

### ShapeMatrix

Complete enumeration of required shapes for a stage, ensuring systematic coverage.

```python
@dataclass(frozen=True)
class ShapeMatrix:
    """Defines all required operand shape combinations for a stage.

    IMPORTANT: is_commutative must be False for subtraction and division
    to avoid boundary violations:
    - Subtraction: ### - #### would produce negative results
    - Division: ### ÷ #### would produce fractions < 1
    """

    shapes: Tuple[OperandShape, ...]  # All required (a_digits, b_digits) combinations
    is_commutative: bool = True       # True for +, ×; False for −, ÷

    def __post_init__(self):
        assert self.shapes, "At least one shape required"

    def get_all_variants(self) -> List[Tuple[OperandShape, bool]]:
        """Return all shapes with commutation flag.

        Returns:
            List of (shape, is_commuted) tuples.
            For commutative ops: each shape appears twice (original + commuted).
            For non-commutative: each shape appears once (canonical order only).
        """
        variants = []
        for shape in self.shapes:
            variants.append((shape, False))  # Original: a op b
            if self.is_commutative:
                variants.append((shape.commuted(), True))  # Commuted: b op a
        return variants

    @property
    def total_variants(self) -> int:
        """Total number of shape variants to cover."""
        multiplier = 2 if self.is_commutative else 1
        return len(self.shapes) * multiplier


# Example: 4-digit ADDITION (commutative)
ADDITION_4DIGIT_MATRIX = ShapeMatrix(
    shapes=(
        OperandShape(4, 4),  # #### + ####
        OperandShape(4, 3),  # #### + ###
        OperandShape(4, 2),  # #### + ##
        OperandShape(4, 1),  # #### + #
    ),
    is_commutative=True,  # Also generates ### + ####, ## + ####, # + ####
)
# Total variants: 4 shapes × 2 orderings = 8


# Example: 4-digit SUBTRACTION (non-commutative)
SUBTRACTION_4DIGIT_MATRIX = ShapeMatrix(
    shapes=(
        OperandShape(4, 4),  # #### - ####
        OperandShape(4, 3),  # #### - ###
        OperandShape(4, 2),  # #### - ##
        OperandShape(4, 1),  # #### - #
    ),
    is_commutative=False,  # NO commutation to avoid negative results
)
# Total variants: 4 shapes × 1 ordering = 4
```

**Relationships**:
- Contains `OperandShape[]` (1:N)
- Contained by `StageConfig.shape_matrix` (1:1)
- Used by coverage tests to verify complete enumeration

---

### DifficultyTier

Maps difficulty thresholds to parameter ranges.

```python
@dataclass(frozen=True)
class DifficultyTier:
    """Parameter ranges for a difficulty level."""

    threshold: float           # Upper bound of this tier (e.g., 0.25, 0.5, 0.75, 1.0)
    params: Dict[str, Any]     # Parameters for this tier

    def __post_init__(self):
        assert 0.0 < self.threshold <= 1.0
```

**Example**:
```python
DifficultyTier(threshold=0.25, params={"a_min": 1, "a_max": 4, "b_min": 1, "b_max": 4})
DifficultyTier(threshold=0.50, params={"a_min": 5, "a_max": 9, "b_min": 5, "b_max": 9})
```

---

### StageConfig

Complete configuration for a curriculum stage or substage.

```python
@dataclass(frozen=True)
class StageConfig:
    """Configuration for a generator stage."""

    stage_id: str                          # e.g., "2a", "2j", "2k"
    domain: Domain                         # Mathematical domain
    operation: str                         # e.g., "addition", "multiplication"
    shape_matrix: ShapeMatrix              # All required shape combinations
    difficulty_tiers: Tuple[DifficultyTier, ...]  # Ordered by threshold
    reasoning_strategy: str                # Name of strategy to use
    problem_type: str                      # Type identifier for Problem

    def __post_init__(self):
        assert self.difficulty_tiers, "At least one difficulty tier required"
        # Verify tiers are ordered by threshold
        thresholds = [t.threshold for t in self.difficulty_tiers]
        assert thresholds == sorted(thresholds)

    def get_shape_variants(self) -> List[Tuple[OperandShape, bool]]:
        """Get all shape variants to be generated.

        Returns:
            List of (shape, is_commuted) tuples for complete coverage.
        """
        return self.shape_matrix.get_all_variants()

    def get_params_for_difficulty(self, difficulty: float) -> Dict[str, Any]:
        """Get parameters for the given difficulty level."""
        for tier in self.difficulty_tiers:
            if difficulty <= tier.threshold:
                return tier.params
        return self.difficulty_tiers[-1].params  # Fallback to highest tier


# Example: Complete stage config
ADDITION_4DIGIT_CONFIG = StageConfig(
    stage_id="2h",
    domain=Domain.ARITHMETIC,
    operation="addition",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 4),
            OperandShape(4, 3),
            OperandShape(4, 2),
            OperandShape(4, 1),
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        DifficultyTier(0.5, {"carry_prob": 0.3}),
        DifficultyTier(1.0, {"carry_prob": 0.7}),
    ),
    reasoning_strategy="carry_pattern",
    problem_type="addition_4_digit",
)
```

**Relationships**:
- Contains `ShapeMatrix` (1:1)
- Contains `DifficultyTier[]` (1:N)
- References `ReasoningStrategy` by name
- Used by `BinaryOpGenerator` for configuration

---

### ReasoningStrategy (Protocol)

Interface for generating solution step traces.

```python
from typing import Protocol

class ReasoningStrategy(Protocol):
    """Protocol for reasoning step generation."""

    def generate_steps(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps from problem data.

        Args:
            problem_data: Dict containing operation inputs and results
                         e.g., {"a": 47, "b": 38, "result": 85, ...}

        Returns:
            Tuple of ReasoningStep instances
        """
        ...
```

**Implementations**:

| Strategy | Operations | Key Steps |
|----------|------------|-----------|
| `CarryPatternStrategy` | Addition | setup, carry pattern, compute |
| `BorrowPatternStrategy` | Subtraction | setup, borrow pattern, compute |
| `DistributiveStrategy` | Multiplication | setup, decompose, distribute, partials, compute |
| `VerifyFactorizationStrategy` | Division | setup, verify (divisor × quotient = dividend), result |
| `SignRuleStrategy` | Negative ops | setup, sign rule display, result |
| `SimpleComputeStrategy` | Comparison, modulus | setup, result |

---

### GoldenReference (Test Fixture)

Test fixture for verifying generator output.

```python
@dataclass
class GoldenReference:
    """Golden reference for contract testing."""

    generator_name: str        # Registry name
    seed: int                  # RNG seed used
    difficulty: float          # Difficulty parameter
    expected: Dict[str, Any]   # Expected Problem fields

    # expected contains:
    # - question_template: str
    # - answer: str
    # - numeric_answer: float | None
    # - steps: List[Dict] with {"content": str, "operation": str | None}
```

**File Format** (`tests/golden/{generator_name}.json`):
```json
{
  "generator_name": "addition_substage_2a",
  "problems": [
    {
      "seed": 42,
      "difficulty": 0.5,
      "expected": {
        "question_template": "{{COMPUTE_QUERY}} $47 + 38$?",
        "answer": "85",
        "numeric_answer": 85.0,
        "steps": [
          {"content": "$4|7 + 3|8$", "operation": "setup"},
          {"content": "C:0|1|0", "operation": "carry"},
          {"content": "$= 8|5$", "operation": "compute"}
        ]
      }
    },
    // ... 99 more problems
  ]
}
```

---

## Modified Entities

### ProblemGenerator (Base Class)

**Added to signature**:

```python
class ProblemGenerator(ABC):
    @abstractmethod
    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        operand_shape: Optional[OperandShape] = None,  # NEW
        commute: Optional[bool] = None,                 # NEW
        _rng: Optional[random.Random] = None,           # NEW
    ) -> Problem:
        ...
```

**Backward Compatibility**: All new parameters are optional with `None` defaults.

---

### BinaryOpGenerator (New Base Class)

Parameterized generator for all binary operations.

```python
class BinaryOpGenerator(ProblemGenerator):
    """Base class for parameterized binary operation generators."""

    def __init__(
        self,
        stage_id: str,
        config: StageConfig,
        reasoning_strategy: ReasoningStrategy,
    ):
        self._stage_id = stage_id
        self._config = config
        self._strategy = reasoning_strategy

    @property
    def stage(self) -> str:
        return self._stage_id

    @property
    def domain(self) -> Domain:
        return self._config.domain

    @property
    def problem_types(self) -> List[str]:
        return [self._config.problem_type]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        operand_shape: Optional[OperandShape] = None,
        commute: Optional[bool] = None,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        rng = _rng or random.Random()

        # Sample or use provided shape
        shape = operand_shape or self._config.sample_shape(rng)

        # Get difficulty params
        params = self._config.get_params_for_difficulty(difficulty)

        # Generate operands respecting shape
        a = self._generate_operand(shape.a_digits, params, rng)
        b = self._generate_operand(shape.b_digits, params, rng)

        # Handle commutation
        should_commute = commute if commute is not None else (rng.random() < shape.commute_prob)
        if should_commute:
            a, b = b, a

        # Compute result (subclass implements)
        result = self._compute(a, b)

        # Generate reasoning
        problem_data = self._build_problem_data(a, b, result, rng)
        steps = self._strategy.generate_steps(problem_data)

        return self._build_problem(a, b, result, steps, difficulty, rng)

    @abstractmethod
    def _compute(self, a: int, b: int) -> int:
        """Subclass implements the actual operation."""
        ...

    @abstractmethod
    def _get_symbol(self, rng: random.Random) -> str:
        """Get operation symbol for question template."""
        ...
```

---

## State Transitions

### Generator Registration Flow

```
1. Import module
   │
   ▼
2. @GeneratorRegistry.register(name) executes
   │
   ├─▶ Store class in _generators[name]
   │
   ├─▶ Temporary instantiation for indexing
   │
   └─▶ Add to _by_stage[stage] and _by_domain[domain]

3. Later: GeneratorRegistry.get(name)
   │
   ▼
4. Instantiate and optionally cache
```

### Problem Generation Flow

```
1. generate(difficulty, _rng, operand_shape, commute)
   │
   ├─▶ Create/use RNG
   │
   ├─▶ Sample or use provided shape
   │
   ├─▶ Get params for difficulty tier
   │
   ▼
2. Generate operands a, b from shape
   │
   ├─▶ Sample digit counts from shape
   │
   ├─▶ Generate values with params constraints
   │
   ▼
3. Apply commutation decision
   │
   ├─▶ commute=True → swap(a, b)
   │   commute=False → keep order
   │   commute=None → random per commute_prob
   │
   ▼
4. Compute result = _compute(a, b)
   │
   ▼
5. Generate reasoning steps via strategy
   │
   ▼
6. Build and return Problem instance
```

---

## Validation Rules

### OperandShape
- `a_digits[0] <= a_digits[1]` (min <= max)
- `b_digits[0] <= b_digits[1]` (min <= max)
- Digit counts in range [1, 10]
- `commute_prob` in range [0.0, 1.0]
- `weight > 0`

### StageConfig
- At least one operand shape
- At least one difficulty tier
- Difficulty tiers ordered by threshold
- Valid domain enum value
- Non-empty stage_id, operation, problem_type

### GoldenReference
- Generator name exists in registry
- Seed is non-negative integer
- Difficulty in range [0.0, 1.0]
- Expected fields match Problem structure

### Problem (existing, unchanged)
- Stage in range [1, 18]
- Difficulty in range [0.0, 1.0]
- Non-empty question_template, answer, problem_type
- At least one reasoning step
