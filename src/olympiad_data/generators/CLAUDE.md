# Generator Development Guidelines

## Symbol Usage (CRITICAL)

### Scratchpads: UTF-8 Symbols + LaTeX (Zero Natural Language)

Scratchpads must contain **only mathematical notation** — UTF-8 symbols where they exist, LaTeX where they don't. **No English words, abbreviations, or natural language of any kind.** Every token must be signal.

**The hierarchy:**
1. **UTF-8 symbol** if one exists (×, ÷, −, →, ≡, π, etc.) — most token-efficient
2. **LaTeX command** if no UTF-8 symbol exists (`\gcd`, `\operatorname{lcm}`, `\bmod`, `\frac{a}{b}`, `\sqrt{x}`) — still pure math notation
3. **NEVER plain English** — `gcd`, `lcm`, `mod` as bare ASCII text are English abbreviations, not symbols. They are noise.

Import from `olympiad_data.core.symbol_spin`:
```python
from olympiad_data.core.symbol_spin import (
    SCRATCH_TIMES,   # × (multiplication)
    SCRATCH_DIV,     # ÷ (division)
    SCRATCH_MINUS,   # − (proper minus, not hyphen)
    SCRATCH_PLUS,    # +
    SCRATCH_EQUALS,  # =
    SCRATCH_ARROW,   # → (transformations)
    SCRATCH_GCD,     # \gcd (LaTeX — NO bare "gcd")
    SCRATCH_LCM,     # \operatorname{lcm} (LaTeX — NO bare "lcm")
    SCRATCH_MOD,     # \bmod (LaTeX — NO bare "mod")
    SCRATCH_EQUIV,   # ≡ (congruence)
    SCRATCH_MID,     # ∣ (divides)
    SCRATCH_NMID,    # ∤ (does not divide)
    SCRATCH_DEGREE,  # °
    SCRATCH_ANGLE,   # ∠
    SCRATCH_PI,      # π
    SCRATCH_TRIANGLE,# △
    SCRATCH_LT,      # <
    SCRATCH_GT,      # >
    SCRATCH_LE,      # ≤
    SCRATCH_GE,      # ≥
    SCRATCH_NE,      # ≠
)
```

**NOTE:** `SCRATCH_GCD`, `SCRATCH_LCM`, and `SCRATCH_MOD` must resolve to LaTeX (`\gcd`, `\operatorname{lcm}`, `\bmod`), not bare ASCII text. If the constants in `symbol_spin.py` still say `"gcd"`, `"lcm"`, `"mod"` — they need to be updated.

Example scratchpad:
```
<|S|>
<|1|> 345 × 23
<|2|> 345 × 20 = 6,900
<|3|> 345 × 3 = 1,035
<|4|> 6,900 + 1,035 = 7,935
<|/S|>
<|A|>
7,935
<|/A|><|endoftext|>
```

### Questions: Spin for Variation (spin_* Functions)

Question templates must use **spin_* functions** so the model sees all notations:
- UTF-8: `×`, `÷`, `−`
- ASCII: `*`, `/`, `-`
- LaTeX: `\times`, `\div`, `\frac{}{}`

```python
from olympiad_data.core.symbol_spin import spin_times, spin_div, spin_frac

# In generate():
symbol = spin_times(rng)  # Returns one of: \times, ×, *
question_template = f"{{{{COMPUTE_QUERY}}}} ${a} {symbol} {b}$?"
```

Available spinners:
- `spin_plus()`, `spin_minus()`, `spin_times()`, `spin_div()`, `spin_cdot()`
- `spin_frac(num, den)` - returns `\frac{n}{d}` or `n/d`
- `spin_sqrt(content)` - returns `\sqrt{x}`, `√(x)`, or `sqrt(x)`
- `spin_gcd()`, `spin_mod()`, `spin_equiv()`
- `spin_degree()`, `spin_angle()`, `spin_pi()`, `spin_triangle()`
- `spin_lt()`, `spin_gt()`, `spin_le()`, `spin_ge()`, `spin_eq()`, `spin_ne()`
- `spin_binom(n, k)` - returns `\binom{n}{k}`, `C(n,k)`, or `nCk`

### No Natural Language in Scratchpads

Scratchpads are **pure math notation** — zero natural language. Every word is noise that slows convergence.

**BAD:**
```
<|1|> Multiply first: 2/3 × 3/4
<|2|> Parentheses first: 1/4 + 1/2
<|3|> Convert: 1/2 = 0.5
<|4|> Cross multiply to compare
<|5|> gcd(8,12) = 4              ← "gcd" is English, not a symbol
```

**GOOD:**
```
<|1|> 2/3 × 3/4
<|2|> (1/4 + 1/2)
<|3|> 1/2 → 0.5
<|4|> 3 × 7 = 21, 4 × 5 = 20
<|5|> \gcd(8,12) = 4             ← LaTeX math operator
```

Use symbols to indicate operations:
- `→` for conversions/transformations
- Parentheses to show grouping/priority
- LaTeX commands for mathematical functions (`\gcd`, `\operatorname{lcm}`, `\bmod`)
- Just show the math, not instructions about the math

### No Magic Jumps in Scratchpads

A **magic jump** is a scratchpad step that skips the computation and just shows input → output. This forces memorization instead of learning the operation.

**BAD (magic jump):**
```
<|1|> −4/15 ÷ −19/12 = 16/95     ← WHERE did 16/95 come from?
```

**GOOD (each transformation visible):**
```
<|1|> (−) × (−) → (+)
<|2|> 4/15 ÷ 19/12
<|3|> 4/15 × 12/19
<|4|> (4 × 12)/(15 × 19) = 48/285
<|5|> \gcd(48,285) = 3
<|6|> 16/95
```

Every step must show **exactly one transformation**. If a human would need to do mental math to verify the step, it's a magic jump. The model can abbreviate operations it has *already mastered in earlier stages*, but new concepts introduced by the current stage must be fully decomposed.

### Why This Matters (Signal-to-Noise Theory)

The signal-to-noise ratio (SNR) of training data determines convergence speed:
- **High SNR** → WGS transitions directly to SGS without memorization (fast graduation)
- **Low SNR** → model recruits "helper weights" to memorize failure modes → grokking required → slow convergence

Every design decision in generators should maximize signal:
1. **Pure symbology** — UTF-8/LaTeX only, zero English = maximum signal density per token
2. **No magic jumps** — Each step is one learnable transformation = model learns operations, not lookup tables
3. **Question diversity (spin)** — Model sees all notations (LaTeX, UTF-8, ASCII) = robust SGS across input formats
4. **Token efficiency** — UTF-8 symbols tokenize better than LaTeX commands when available
5. **Carry notation** in arithmetic reduced convergence 5× (120k → 25k steps) — one signal addition

---

## Data Generation Principles

### 1. Commutative Coverage (Critical for SGS Robustness)
All stages need to generate problems with operand order variations:
- `a op b = c` AND `b op a = c` — the reverse is literally out-of-distribution if not trained
- For non-commutative ops (subtraction, division): include both `a - b` and `b - a` where valid
- For multi-operand expressions: generate permutations (not necessarily all, but many)
- **Why:** Training on only one order produces 99.99% accuracy on that order but drops to ~90% on the reverse. Including both orders produces faster convergence AND a more robust SGS. The additional solution space is contained within the same SGS, so it's free signal.
- For fractions: `a/b op c/d` AND `c/d op a/b` where the operation permits

### 2. Shape Variety
For N-digit operations, don't just generate `N × N`. Include mixed shapes:
- 3-digit multiplication: `### * ###`, `### * #`, `### * ##`
- Plus all commutative variants: `# * ###`, `## * ###`
- This is handled by the `ShapeMatrix` and `OperandShape` system in configs

### 3. Inclusive Boundaries
The top difficulty tier should still generate:
- The **smallest** valid numbers for the stage
- The **largest** valid numbers for the stage
- Don't narrow the range too much at high difficulty

### 4. Edge Cases with Weighting
Weight these cases for good model exposure:
- **Near-zero differences**: `a - b` where result is in [-3, 3], especially 0
- **Rollover points**: `999 + 1`, `1000 - 1`, `99 * 1 + 1`
- **Boundary values**: min/max of each digit range (10, 99, 100, 999, etc.)

Implement edge case injection with configurable probability (e.g., 10-20% of problems).

### 5. Invalid Operations
Some operations are not valid for certain inputs:
- Division must have integer results (generate divisor first, then dividend = divisor * quotient)
- Subtraction results should stay in valid range for the stage
- Modulus divisor must be > 0

## Scratchpad Consistency

### Progressive Complexity
Scratchpads should be **consistent** across stages:
- 2-digit to 3-digit multiplication shouldn't drastically change the scratchpad format
- Use the same decomposition patterns, just with more digits

### Simplification as Complexity Grows
For multi-step operations (PEMDAS, mixed ops):
- The model has already learned basic operations
- Don't break down absolutely everything
- Focus scratchpad on the NEW concepts being taught
- Example: In PEMDAS, show order of operations clearly but can abbreviate simple arithmetic the model already knows

### Look at Previous Stages
Before implementing a new stage:
1. Read the generator for the previous stage in the sequence
2. Match scratchpad format and reasoning step patterns
3. Extend rather than reinvent

## Generator Architecture (V2 System)

### Config-Driven Design
Generators should use the config system:
```python
from olympiad_data.generators.config.types import StageConfig, ShapeMatrix, OperandShape, DifficultyTier

config = StageConfig(
    stage_id="2.17",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # 1-digit × 1-digit
            OperandShape(2, 2),  # 2-digit × 2-digit
            OperandShape(1, 2),  # Mixed
            OperandShape(2, 1),  # Commutative variant
        ),
        is_commutative=True,  # Generate both orderings
    ),
    difficulty_tiers=(...),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_1_2digit",
)
```

### Stage Property
Generators must return the correct stage ID:
```python
@property
def stage(self) -> str:
    return self._config.stage_id  # NOT hardcoded "2"
```

### Problem Creation
Problems must use `self.stage`, not a hardcoded value:
```python
return Problem(
    question_template=...,
    stage=self.stage,  # NOT stage=2
    ...
)
```

## Reporting Issues

If you find mistakes in generators you're not working on:
- Report to the user with file path and line numbers
- Describe what's wrong and what it should be
- Don't fix unless asked (to avoid scope creep)

## Testing Generators

After creating/modifying a generator:
```python
import sys
sys.path.insert(0, 'src')
from olympiad_data.generators.registry import GeneratorRegistry

# Check registration
gens = GeneratorRegistry.for_stage('2.17', instantiate=False)
print(f'Generators: {gens}')

# Test generation
gen = GeneratorRegistry.get('pemdas_1_2digit_2q')
for i in range(5):
    problem = gen.generate(difficulty=0.5)
    print(f'{problem.question_template} -> {problem.answer}')
    print(f'Stage: {problem.stage}')  # Should be "2.17"
```
