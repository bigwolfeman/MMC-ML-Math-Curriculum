# Before and After Comparison

## Old Implementation (Broken)

### Code
```python
def generate_reasoning(
    self,
    problem_data: Dict[str, Any],
) -> Tuple[ReasoningStep, ...]:
    """Generate simple 2-step reasoning for multiplication.

    Uses fixed SCRATCH_TIMES (x) for consistent scratchpad notation.
    """
    a = problem_data["a"]
    b = problem_data["b"]
    result = problem_data["result"]

    # Format all numbers with commas
    a_fmt = format_answer(a)
    b_fmt = format_answer(b)
    result_fmt = format_answer(result)

    return (
        ReasoningStep(content=f"${a_fmt} {SCRATCH_TIMES} {b_fmt}$", operation="setup"),
        ReasoningStep(content=f"$= {result_fmt}$", operation="compute"),
    )
```

### Output Example (1,282 × 481)
```
<|1|> $1,282 × 481$
<|2|> $= 616,642$
```

### Problems
1. ❌ Only 2 steps - no intermediate reasoning
2. ❌ Model has no examples of HOW to multiply
3. ❌ Violates mandatory scratchpad requirement
4. ❌ Training stalls at 333k steps

---

## New Implementation (Fixed)

### Code
```python
def generate_reasoning(
    self,
    problem_data: Dict[str, Any],
) -> Tuple[ReasoningStep, ...]:
    """Generate detailed distributive property decomposition for multiplication.

    Uses fixed SCRATCH_TIMES (×) for consistent scratchpad notation.

    Shows:
    1. Original problem
    2. Decompose b into place values
    3. Distribute a across all place values
    4. Calculate each partial product (smallest to largest place)
    5. Show final sum
    """
    a = problem_data["a"]
    b = problem_data["b"]
    result = problem_data["result"]

    # Format all numbers with commas
    a_fmt = format_answer(a)
    b_fmt = format_answer(b)
    result_fmt = format_answer(result)

    steps = []

    # Step 1: Setup
    steps.append(ReasoningStep(content=f"${a_fmt} {SCRATCH_TIMES} {b_fmt}$", operation="setup"))

    # Decompose b into place values (skip zeros)
    place_values = []
    temp_b = b
    place = 1

    while temp_b > 0:
        digit = temp_b % 10
        if digit > 0:
            place_values.append(digit * place)
        temp_b //= 10
        place *= 10

    # If b is single digit, use simple format
    if len(place_values) == 1:
        return (
            ReasoningStep(content=f"${a_fmt} {SCRATCH_TIMES} {b_fmt}$", operation="setup"),
            ReasoningStep(content=f"$= {result_fmt}$", operation="compute"),
        )

    # Step 2: Decompose b into place values
    place_sum = " + ".join([format_answer(pv) for pv in reversed(place_values)])
    steps.append(ReasoningStep(
        content=f"$= {a_fmt} {SCRATCH_TIMES} ({place_sum})$",
        operation="decompose"
    ))

    # Step 3: Show distribution
    distribution = " + ".join([f"({a_fmt} {SCRATCH_TIMES} {format_answer(pv)})" for pv in reversed(place_values)])
    steps.append(ReasoningStep(
        content=f"$= {distribution}$",
        operation="distribute"
    ))

    # Steps 4+: Calculate each partial product (from smallest place to largest)
    partial_products = []
    for pv in place_values:  # Note: place_values is already in ascending order
        partial = a * pv
        partial_products.append(partial)
        steps.append(ReasoningStep(
            content=f"${a_fmt} {SCRATCH_TIMES} {format_answer(pv)} = {format_answer(partial)}$",
            operation="partial"
        ))

    # Final step: Show result
    steps.append(ReasoningStep(content=f"$= {result_fmt}$", operation="compute"))

    return tuple(steps)
```

### Output Example (1,282 × 481)
```
<|1|> $1,282 × 481$
<|2|> $= 1,282 × (400 + 80 + 1)$
<|3|> $= (1,282 × 400) + (1,282 × 80) + (1,282 × 1)$
<|4|> $1,282 × 1 = 1,282$
<|5|> $1,282 × 80 = 102,560$
<|6|> $1,282 × 400 = 512,800$
<|7|> $= 616,642$
```

### Improvements
1. ✅ 7 steps showing complete reasoning chain
2. ✅ Demonstrates distributive property decomposition
3. ✅ Shows all partial products explicitly
4. ✅ Fulfills mandatory scratchpad requirement
5. ✅ Model can learn the multiplication algorithm
6. ✅ Handles edge cases (zeros, single digits, etc.)

---

## Key Differences

| Aspect | Old | New |
|--------|-----|-----|
| **Step Count** | Always 2 | 2 (single digit) to 8+ (multi-digit) |
| **Intermediate Steps** | None | Full decomposition |
| **Algorithm Shown** | No | Yes (distributive property) |
| **Partial Products** | No | Yes (all shown explicitly) |
| **Zero Handling** | N/A | Smart (skips zero places) |
| **Educational Value** | Low | High |
| **Training Effectiveness** | Poor (stuck) | Expected to improve |

---

## Impact on Training

### Before
- Model sees: "1,282 × 481 = 616,642"
- Model learns: Nothing about HOW to multiply
- Result: Stuck at 333k steps, cannot generalize

### After
- Model sees: Complete decomposition with all steps
- Model learns: Distributive property, place values, partial products
- Expected: Model can learn to multiply and generalize to new problems

---

## Code Complexity

### Old
- **Lines of Code:** ~10
- **Logic Complexity:** Trivial
- **Edge Cases:** None

### New
- **Lines of Code:** ~50
- **Logic Complexity:** Moderate
- **Edge Cases:** Many (zeros, digits, formatting)

**Trade-off:** Increased complexity for significantly better training data quality.
