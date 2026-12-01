# Generator Architecture

This document explains the problem generator system: folder structure, how generators work, and how to create new ones.

## Folder Structure

```
src/olympiad_data/generators/
├── __init__.py              # Imports all subpackages to trigger registration
├── base.py                  # ProblemGenerator ABC, Problem & ReasoningStep dataclasses
├── registry.py              # GeneratorRegistry (decorator-based registration)
├── CLAUDE.md                # AI development guidelines for generators
│
├── config/                  # V2 config-driven architecture
│   ├── types.py             # OperandShape, ShapeMatrix, DifficultyTier, StageConfig
│   ├── arithmetic_stages/   # Stage configs for arithmetic (Stage 2)
│   │   ├── addition.py      # ADDITION_2A_CONFIG, ADDITION_2F_CONFIG, ADDITION_2H_CONFIG
│   │   ├── subtraction.py   # Subtraction stage configs
│   │   ├── multiplication.py # Multiplication stage configs
│   │   ├── division.py      # Division stage configs
│   │   └── other.py         # Modulus, comparison, mixed, PEMDAS, negative configs
│   └── fraction_stages/     # Stage configs for fractions (Stage 3)
│       ├── basic_ops.py     # Same-denom, diff-denom, mul, div configs
│       ├── scaled_denom.py  # 2-digit and 3-digit denominator configs
│       ├── advanced.py      # Comparison, multi-step, decimal conversion configs
│       └── negative.py      # Negative fraction configs
│
├── reasoning/               # Reasoning strategy classes
│   ├── arithmetic.py        # CarryPatternStrategy, BorrowPatternStrategy,
│   │                        # DistributiveStrategy, VerifyFactorizationStrategy
│   └── fractions.py         # SameDenomAddSubStrategy, LCDAddSubStrategy,
│                            # FractionMulStrategy, FractionDivStrategy,
│                            # MixedNumberConvertStrategy
│
├── formatting/              # Stage 1 format-only generators
│   └── format_only.py
│
├── arithmetic/              # Stage 0-2 generators
│   ├── binary_op.py         # BinaryOpGenerator ABC (V2 base class)
│   ├── addition.py          # Legacy addition generator
│   ├── addition_v2.py       # V2 addition generators (config-driven)
│   ├── subtraction.py       # Legacy subtraction
│   ├── subtraction_v2.py    # V2 subtraction generators
│   ├── multiplication.py    # Legacy multiplication
│   ├── multiplication_v2.py # V2 multiplication generators
│   ├── division.py          # Legacy division
│   ├── division_v2.py       # V2 division generators
│   ├── modulus_v2.py        # V2 modulus generators
│   ├── mixed.py             # Legacy mixed operations
│   ├── mixed_v2.py          # V2 mixed operations generators
│   ├── comparison_v2.py     # V2 comparison generators (<, >, etc.)
│   ├── negative_v2.py       # V2 negative number generators
│   ├── pemdas_v2.py         # V2 PEMDAS/order-of-operations generators
│   └── substage_basic.py    # DEPRECATED legacy substage generators
│
├── fractions/               # Stage 3 generators
│   ├── simplify.py          # Legacy simplification
│   ├── simplify_v2.py       # V2 GCD/reduce generators (Stage 3.1.x)
│   ├── operations.py        # Legacy fraction operations
│   ├── core_v2.py           # V2 core fraction generators (Stages 3.2-3.7)
│   ├── advanced_v2.py       # V2 comparison, multi-step, decimal (Stages 3.12-3.14)
│   ├── negative_v2.py       # V2 negative fractions (Stage 3.15.x)
│   └── convert.py           # Fraction conversion utilities
│
├── algebra/                 # Stage 5-6 generators
│   ├── linear.py            # Linear equation generators
│   ├── quadratic.py         # Quadratic equation generators
│   ├── systems.py           # Systems of equations generators
│   ├── polynomials.py       # Polynomial generators
│   └── evaluation.py        # Expression evaluation generators
│
├── number_theory/           # Stage 7 generators
│   ├── divisibility.py      # Divisibility rule generators
│   ├── primes.py            # Prime number generators
│   ├── gcd_lcm.py           # GCD/LCM generators
│   └── modular.py           # Modular arithmetic generators
│
├── combinatorics/           # Stage 8 generators
│   ├── counting.py          # Counting principle generators
│   ├── permutations.py      # Permutation generators
│   ├── combinations.py      # Combination generators
│   └── probability.py       # Probability generators
│
└── geometry/                # Stage 9 generators
    ├── shapes.py            # Basic shape generators
    ├── triangles.py         # Triangle generators
    ├── coordinate.py        # Coordinate geometry generators
    └── angles.py            # Angle generators
```

## Core Concepts

### Data Flow

Every generated problem follows this pipeline:

```
ProblemGenerator.generate()
    → Problem (frozen dataclass)
        → WordSpinner → SpunProblem (question symbols varied)
            → ProblemFormatter → FormattedProblem (tokenization-ready)
                → Tokenizer → TokenizedProblem (input_ids, labels)
```

### The Problem Dataclass

```python
@dataclass(frozen=True)
class Problem:
    question_template: str          # "{{COMPUTE_QUERY}} $47 + 38$?"
    steps: Tuple[ReasoningStep, ...]  # Solution reasoning steps
    answer: str                     # "85"
    stage: int                      # Curriculum stage (1-11) or str ("2.1")
    domain: Domain                  # Domain.ARITHMETIC, Domain.ALGEBRA, etc.
    problem_type: str               # "addition_1_2_digit"
    difficulty: float               # 0.0 to 1.0
    spin_slots: Dict[str, str]      # Slot names → phrase bank categories
    numeric_answer: Optional[float] # For numeric grading
    symbolic_answer: Optional[str]  # For symbolic grading
```

### The GeneratorRegistry

All generators register themselves via decorator at import time:

```python
from olympiad_data.generators.registry import GeneratorRegistry

@GeneratorRegistry.register("my_generator_name")
class MyGenerator(ProblemGenerator):
    ...
```

The registry provides lookup by:
- **Name**: `GeneratorRegistry.get("my_generator_name")` → instance
- **Stage**: `GeneratorRegistry.for_stage("2.1")` → list of generators
- **Domain**: `GeneratorRegistry.for_domain(Domain.ARITHMETIC)` → list
- **List all**: `GeneratorRegistry.list_all()` → all registered names

### Generator Registration Flow

When `generators/__init__.py` is imported, it imports each subpackage:
```python
from olympiad_data.generators import arithmetic   # triggers arithmetic/__init__.py
from olympiad_data.generators import fractions     # triggers fractions/__init__.py
# ... etc
```

Each subpackage's `__init__.py` imports its generator modules, which have `@register` decorators at the class level. The decorators fire at import time, populating the registry.

---

## V2 Architecture (Config-Driven Generators)

The newer V2 system separates **what** a generator does from **how** it's configured. There are three layers:

### 1. Stage Configs (`config/`)

Define operand shapes, difficulty tiers, and metadata for each substage:

```python
# config/arithmetic_stages/addition.py

ADDITION_2A_CONFIG = StageConfig(
    stage_id="2.1",
    domain=Domain.ARITHMETIC,
    operation="addition",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(2, 2),  # 2-digit + 2-digit
            OperandShape(2, 1),  # 2-digit + 1-digit
            OperandShape(1, 1),  # 1-digit + 1-digit
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        DifficultyTier(threshold=0.25, params={"a_min": 1, "a_max": 4, "b_min": 1, "b_max": 4}),
        DifficultyTier(threshold=0.50, params={"a_min": 5, "a_max": 9, "b_min": 5, "b_max": 9}),
        DifficultyTier(threshold=0.75, params={"a_min": 10, "a_max": 50, "b_min": 10, "b_max": 50}),
        DifficultyTier(threshold=1.0,  params={"a_min": 0, "a_max": 99, "b_min": 0, "b_max": 99}),
    ),
    reasoning_strategy="carry_pattern",
    problem_type="addition_1_2_digit",
)
```

**Key types:**
- `OperandShape(a_digits, b_digits)` — exact digit counts for each operand
- `ShapeMatrix(shapes, is_commutative)` — all shapes + whether to generate both orderings
- `DifficultyTier(threshold, params)` — maps a difficulty range to parameter dict
- `StageConfig` — complete stage definition combining all the above

### 2. Reasoning Strategies (`reasoning/`)

Generate the step-by-step solution (scratchpad) for a problem:

```python
# reasoning/arithmetic.py
class CarryPatternStrategy:
    """Generates carry notation: C:1|0|0 for column addition."""
    def generate_steps(self, a, b, result, ...) -> Tuple[ReasoningStep, ...]:
        ...
```

Available strategies:
| Strategy | Operation | What it generates |
|----------|-----------|-------------------|
| `CarryPatternStrategy` | Addition | Column-by-column with carry notation |
| `BorrowPatternStrategy` | Subtraction | Column-by-column with borrow notation |
| `DistributiveStrategy` | Multiplication | Distributive decomposition |
| `VerifyFactorizationStrategy` | Division | Shows `dividend = quotient × divisor` |
| `SameDenomAddSubStrategy` | Fraction +/- | Same denominator operations |
| `LCDAddSubStrategy` | Fraction +/- | LCD finding and conversion |
| `FractionMulStrategy` | Fraction × | Cross-simplify then multiply |
| `FractionDivStrategy` | Fraction ÷ | Flip and multiply |
| `MixedNumberConvertStrategy` | Mixed numbers | Improper ↔ mixed conversion |

### 3. Generator Classes (`arithmetic/`, `fractions/`)

The actual generators wire a config + strategy together:

```python
# arithmetic/addition_v2.py

@GeneratorRegistry.register("addition_2a_v2")
class Addition2aV2(AdditionGenerator):
    def __init__(self):
        super().__init__(
            stage_id="2.1",
            config=ADDITION_2A_CONFIG,
            reasoning_strategy=CarryPatternStrategy(),
        )
```

The `BinaryOpGenerator` base class (in `binary_op.py`) handles:
- Cycling through the shape matrix for balanced coverage
- Looking up difficulty parameters from tiers
- Generating operands within the correct digit ranges
- Threading RNG for reproducibility

Subclasses only implement:
- `_compute(a, b) → result` — the actual math
- `_get_symbol(rng) → str` — question symbol (with spin variation)
- `_get_scratchpad_symbol() → str` — fixed scratchpad symbol

---

## How to Create a New Generator

### Step 1: Define the Stage Config

Create or add to a config file in `config/arithmetic_stages/` or `config/fraction_stages/`:

```python
# config/arithmetic_stages/other.py (or a new file)

MY_NEW_CONFIG = StageConfig(
    stage_id="2.99",                    # Your substage ID
    domain=Domain.ARITHMETIC,
    operation="my_operation",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),         # 3-digit × 3-digit
            OperandShape(3, 2),         # 3-digit × 2-digit
        ),
        is_commutative=True,            # True for +, ×; False for -, ÷
    ),
    difficulty_tiers=(
        DifficultyTier(0.5, {"a_min": 100, "a_max": 500, "b_min": 10, "b_max": 99}),
        DifficultyTier(1.0, {"a_min": 100, "a_max": 999, "b_min": 10, "b_max": 999}),
    ),
    reasoning_strategy="my_strategy",
    problem_type="my_operation_3digit",
)
```

### Step 2: Create a Reasoning Strategy (if needed)

If no existing strategy fits, add one in `reasoning/`:

```python
# reasoning/arithmetic.py

class MyStrategy:
    def generate_steps(self, a, b, result, **kwargs) -> Tuple[ReasoningStep, ...]:
        steps = []
        # Build step-by-step solution using SCRATCH_* symbols
        steps.append(ReasoningStep(content=f"{a} {SCRATCH_PLUS} {b}"))
        steps.append(ReasoningStep(content=f"= {result}"))
        return tuple(steps)
```

Rules for scratchpads:
- Use UTF-8 `SCRATCH_*` constants only (no LaTeX, no natural language)
- Be consistent with existing scratchpad patterns
- See `generators/CLAUDE.md` for full symbol reference

### Step 3: Create the Generator Class

For arithmetic (binary operations), extend `BinaryOpGenerator`:

```python
# arithmetic/my_operation_v2.py

from olympiad_data.generators.arithmetic.binary_op import BinaryOpGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.config.arithmetic_stages.other import MY_NEW_CONFIG
from olympiad_data.generators.reasoning.arithmetic import MyStrategy

@GeneratorRegistry.register("my_operation_v2")
class MyOperationGenerator(BinaryOpGenerator):
    def __init__(self):
        super().__init__(
            stage_id="2.99",
            config=MY_NEW_CONFIG,
            reasoning_strategy=MyStrategy(),
        )

    def _compute(self, a: int, b: int) -> int:
        return a + b  # Your operation

    def _get_symbol(self, rng) -> str:
        return spin_plus(rng)  # Varied symbol for questions

    def _get_scratchpad_symbol(self) -> str:
        return SCRATCH_PLUS  # Fixed symbol for scratchpad
```

For non-binary operations (fractions, algebra, etc.), extend `ProblemGenerator` directly and implement:
- `stage` property → stage ID string
- `domain` property → `Domain` enum
- `problem_types` property → list of type strings
- `generate(problem_type, difficulty)` → `Problem`
- `generate_reasoning(problem_data)` → reasoning steps

### Step 4: Register the Substage

Add your substage to `src/olympiad_data/curriculum/stages.py` in `SUBSTAGE_CONFIGS`:

```python
"2.99": SubStageConfig(
    stage_id="2.99",
    parent_stage=2,
    name="My Operation",
    description="Description of what this substage teaches",
    vocab_tier=2,
    allowed_domains=frozenset({Domain.ARITHMETIC}),
    min_steps=2,
    max_steps=4,
    mastery_threshold=0.97,
    min_problems_for_advancement=100,
    ...
),
```

### Step 5: Import for Registration

Ensure your module gets imported. Add it to the appropriate `__init__.py`:

```python
# arithmetic/__init__.py
from . import my_operation_v2  # noqa: F401
```

### Step 6: Test

```python
import sys
sys.path.insert(0, 'src')
from olympiad_data.generators.registry import GeneratorRegistry

# Verify registration
gen = GeneratorRegistry.get('my_operation_v2')
print(f'Registered: {gen}')

# Test generation at various difficulties
for diff in [0.1, 0.5, 0.9]:
    problem = gen.generate(difficulty=diff)
    print(f'  d={diff}: {problem.question_template} → {problem.answer}')
    print(f'  Stage: {problem.stage}, Steps: {len(problem.steps)}')
```

---

## Symbol Spinning System

Questions use **spin functions** for notation variety. The model trains on all formats:

| Spin Function | Possible Outputs |
|---------------|-----------------|
| `spin_plus(rng)` | `+` |
| `spin_minus(rng)` | `-`, `−` |
| `spin_times(rng)` | `\times`, `×`, `*` |
| `spin_div(rng)` | `\div`, `÷`, `/` |
| `spin_frac(n, d)` | `\frac{n}{d}`, `n/d` |
| `spin_sqrt(x)` | `\sqrt{x}`, `√(x)`, `sqrt(x)` |

Scratchpads always use the fixed `SCRATCH_*` constants for consistency.

---

## Legacy vs V2 Generators

| Aspect | Legacy | V2 (Config-Driven) |
|--------|--------|---------------------|
| Config | Hardcoded in class | External `StageConfig` |
| Shapes | Manual range logic | `ShapeMatrix` + `OperandShape` |
| Difficulty | Custom per-generator | Uniform `DifficultyTier` system |
| Reasoning | Inline in `generate()` | Separate strategy classes |
| Registration | Same decorator | Same decorator |
| Status | Deprecated | Active development |

Legacy generators in `substage_basic.py` and non-`_v2` files are being phased out. All new generators should use the V2 architecture.
