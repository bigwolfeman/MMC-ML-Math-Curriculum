# Research: Generator Architecture Refactor

## Decision Summary

| Topic | Decision | Rationale |
|-------|----------|-----------|
| RNG Control | Pass `_rng: Optional[random.Random]` to all generation methods | Current code uses module-level `random` which prevents deterministic testing |
| Golden Reference Format | JSON files with seed, difficulty, and full Problem fields | JSON is human-readable, diffable, and pytest-compatible |
| Test Location | Create `/tests/generators/` directory | Current tests scattered in root; need organized structure |
| Configuration Format | Python dataclasses in config modules | Matches existing patterns; YAML loading can be added later |
| Reasoning Strategy Pattern | Protocol-based with `generate_steps(problem_data) -> Tuple[ReasoningStep, ...]` | Stateless, composable, testable |
| Operand Shape Representation | `OperandShape` dataclass with digit ranges and commute probability | Explicit, type-safe, configurable |

---

## Research Findings

### 1. Current RNG Usage Patterns

**Location**: Across all generator files

**Pattern 1: Direct Module Random (Most Common)**
```python
import random
a = random.randint(params["a_min"], params["a_max"])
b = random.randint(params["b_min"], params["b_max"])
```

**Pattern 2: Fresh RNG for Symbol Spinning**
```python
rng = random.Random()  # New RNG each time
times_sym = spin_times(rng)
div_sym = spin_div(rng)
```

**Problem**: No seed control means non-deterministic output. Each `generate()` call produces unpredictable results.

**Solution**: Add `_rng` parameter that propagates through all random choices:
```python
def generate(self, difficulty=0.5, _rng=None) -> Problem:
    rng = _rng or random.Random()
    # Use rng for ALL choices
```

---

### 2. Symbol Spin System

**Location**: `src/olympiad_data/core/symbol_spin.py`

**Design Pattern**:
- Fixed UTF-8 symbols for scratchpad (no variation in reasoning steps)
- Variant symbols for questions (using `spin_*` functions with RNG)

**Fixed Scratchpad Symbols**:
```python
SCRATCH_TIMES = "×"
SCRATCH_DIV = "÷"
SCRATCH_MINUS = "−"
SCRATCH_PLUS = "+"
```

**Variant Functions** (all accept `rng: Optional[random.Random]`):
- `spin_times(rng)` → `[r'\times', '×', '*']`
- `spin_div(rng)` → `[r'\div', '÷', '/']`
- `spin_frac(num, den, rng)` → LaTeX or slash format
- `spin_sqrt(content, rng)` → Various sqrt notations

**Implication**: Symbol spin functions already support RNG; we just need to thread it through from `generate()`.

---

### 3. Difficulty Parameter Mapping

**Pattern**: `get_difficulty_params(difficulty: float) -> Dict[str, Any]`

**Tiered Approach** (from substage_basic.py):
```python
def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
    if difficulty < 0.25:
        return {"a_min": 1, "a_max": 4, "b_min": 1, "b_max": 4}
    elif difficulty < 0.5:
        return {"a_min": 5, "a_max": 9, "b_min": 5, "b_max": 9}
    elif difficulty < 0.75:
        return {"a_min": 10, "a_max": 50, "b_min": 10, "b_max": 50}
    else:
        return {"a_min": 0, "a_max": 99, "b_min": 0, "b_max": 99}
```

**Implication**: Difficulty tiers are stage-specific. Should be configurable data, not code.

---

### 4. Problem Dataclass Structure

**Location**: `src/olympiad_data/core/types.py` (lines 176-298)

```python
@dataclass(frozen=True, slots=True)
class Problem:
    question_template: str              # With {{SLOT}} markers
    steps: tuple[ReasoningStep, ...]    # Immutable reasoning steps
    answer: str                         # Raw answer (no boxing)
    stage: int                          # 1-18
    domain: Domain                      # Enum
    problem_type: str                   # e.g., "addition_1_2_digit"
    difficulty: float                   # 0.0-1.0
    spin_slots: dict[str, str] = field(default_factory=dict)
    numeric_answer: float | None = None
    symbolic_answer: str | None = None
```

**Validation**: `__post_init__` validates stage (1-18), difficulty (0.0-1.0), non-empty fields.

**Implication**: Problem interface is stable; refactor focuses on generation, not output format.

---

### 5. Registry System

**Location**: `src/olympiad_data/generators/registry.py`

**Key Mechanics**:
- Decorator `@GeneratorRegistry.register(name)` stores **class**, not instance
- Lazy instantiation via `get(name)`
- Secondary indices by stage and domain
- `for_substage("2a")` has sophisticated fallback logic

**for_substage() Behavior**:
1. Check for generators registered exactly to "2a"
2. If none, fall back to parent stage 2 with operation filtering
3. Filter by `allowed_operations` from curriculum config

**Implication**: New parameterized generators must register with same names for backward compatibility.

---

### 6. Test Infrastructure Gaps

**Current State**:
- 9 test files in project root (should be in `/tests/`)
- No `conftest.py` for shared fixtures
- No golden reference/snapshot testing
- Mixed pytest and direct script execution

**Required for Refactor**:
1. Create `/tests/generators/` directory structure
2. Implement golden reference generation script
3. Create pytest fixtures for deterministic RNG
4. Add shape coverage validation tests

---

### 7. Operand Shape Analysis

**Current Behavior** (implicit in generators):
- Multiplication 2j: 3-digit × 1-3 digit (commutation 50%)
- Division 2k: Varied divisor digits (1/3 each for 1, 2, 3 digits)
- Addition 2a: 1-2 digit × 1-2 digit

**Missing Explicit Control**:
- No way to request specific shape (e.g., "3-digit × 1-digit only")
- No tracking of observed shapes during training
- Commutation is implicit 50% swap, not logged

**Solution**: `OperandShape` as first-class concept with explicit sampling and logging.

---

## Alternatives Considered

### RNG Approach

| Option | Pros | Cons | Decision |
|--------|------|------|----------|
| Global seed at startup | Simple | Breaks parallel generation, test isolation | ❌ |
| Per-generator seed | Reproducible per generator | Coupling between generators | ❌ |
| **Pass RNG instance** | Fully composable, test-friendly | Requires signature changes | ✅ |

### Configuration Format

| Option | Pros | Cons | Decision |
|--------|------|------|----------|
| YAML files | Human-editable, external tooling | Runtime parsing, validation complexity | Deferred |
| **Python dataclasses** | Type-safe, IDE support, validated | Requires code for changes | ✅ Phase 1 |
| JSON Schema | Portable, validatable | Less readable, no type hints | ❌ |

### Test Contract Approach

| Option | Pros | Cons | Decision |
|--------|------|------|----------|
| Structural testing | Fast, validates shape | Doesn't catch subtle bugs | Partial |
| **Golden references** | Catches any behavioral change | Brittle to intentional changes | ✅ Primary |
| Property-based | Covers edge cases | Slow, complex assertions | Supplementary |

---

## Technical Constraints Identified

1. **Stage property returns mixed types**: Some return `int`, some return `str` ("2a"). Registry handles both.

2. **Problem stage field is int-only**: `Problem.stage` validates 1-18. Substage info may need separate field.

3. **Symbol spin uses fresh RNG**: `rng = random.Random()` without seed. Must propagate caller's RNG.

4. **No kwargs forwarding**: Current `generate()` uses `**kwargs` but doesn't forward to internal methods.

5. **Difficulty params not composed**: Each generator has its own `get_difficulty_params()`, can't override from outside.

---

## Open Questions Resolved

| Question | Resolution |
|----------|------------|
| How many problems for golden reference? | 100 per generator (statistically meaningful, fast to generate) |
| Which fields to compare? | question_template, answer, numeric_answer, steps[].content |
| Float comparison tolerance? | 1e-9 (matches Python float precision for integers) |
| Handle intentional changes? | Regenerate golden files with documented justification |
