# Technical Analysis: OrderOfOperationsGenerator

**File:** `<repo>/src/olympiad_data/generators/arithmetic/mixed.py`
**Class:** `OrderOfOperationsGenerator`
**Registry Name:** `order_of_operations`
**Stage:** 2
**Domain:** ARITHMETIC

---

## Executive Summary

The `OrderOfOperationsGenerator` is **NOT broken** in the sense of producing invalid outputs, but it is **INCOMPLETE** and **MISLEADING**. The generator's docstring promises comprehensive PEMDAS testing but delivers only a subset of order-of-operations patterns. Most critically:

- **NO division operations** despite docstring claiming to support them
- **NO left-to-right precedence testing** (crucial for PEMDAS)
- **NO nested parentheses** or complex expressions
- **Limited operator variety** (only multiplication with addition/subtraction)

The generator produces **valid arithmetic problems** but they are **too simple** to be considered true "order of operations" problems as understood in mathematics education.

---

## What It Claims to Generate (Docstring)

From lines 123-137:

```python
"""
Generator for order of operations problems (Stage 2).

Produces problems that test PEMDAS/BODMAS rules:
- Parentheses first
- Multiplication/Division before Addition/Subtraction
- Left to right for same precedence

Examples:
- "Calculate $3 + 4 \\times 5$?" → 23 (not 35)
- "Calculate $(3 + 4) \\times 5$?" → 35
- "Calculate $12 \\div 3 + 2 \\times 4$?" → 12
"""
```

**Claimed features:**
- PEMDAS/BODMAS rules testing
- Parentheses support ✓
- Multiplication before addition ✓
- **Division** ✗ (CLAIMED BUT NOT IMPLEMENTED)
- Left-to-right precedence ✗ (NOT TESTED)

---

## What It Actually Generates

### Supported Problem Types

From lines 148-155, the generator defines 5 problem types:

```python
problem_types = [
    "add_multiply",      # a + b × c
    "multiply_add",      # a × b + c
    "parentheses",       # (a + b) × c
    "three_operations",  # a + b × c - d
    "mixed_all",         # Various combinations
]
```

### Sample Output Analysis

**Type: `add_multiply`** (a + b × c)
```
Question: $30 + 20 × 10$?
Answer: 230
Steps:
  - $30 + 20 × 10$ [setup]
  - $= 200$ [compute]
  - $= 30 + 200$ [add_setup]
  - $= 230$ [result]
```
✓ Tests multiplication before addition
✗ Only one precedence level (× vs +)

**Type: `multiply_add`** (a × b + c)
```
Question: $26 × 9 + 35$?
Answer: 269
```
✓ Tests multiplication before addition
✗ Essentially same as add_multiply, just reordered

**Type: `parentheses`** ((a + b) × c or a × (b + c))
```
Question: $(27 + 15) * 3$?
Answer: 126
Steps:
  - $(27 + 15) × 3$ [setup]
  - $= 42 × 3$ [simplify]
  - $= 126$ [compute]
```
✓ Tests parentheses override normal precedence
✗ Only single parentheses group
✗ No nested or multiple parentheses

**Type: `three_operations`** (a + b × c - d)
```
Question: $60 + 12 × 24 - 1$?
Answer: 347
Steps:
  - $60 + 12 × 24 − 1$ [setup]
  - $= 12 × (20 + 4)$ [decompose]
  - $= (12 × 20) + (12 × 4)$ [distribute]
  - $12 × 4 = 48$ [partial]
  - $12 × 20 = 240$ [partial]
  - $= 288$ [compute]
  - $= 60 + 288 − 1$ [substitute]
  - $= 348 − 1$ [add]
  - $= 347$ [result]
```
✓ Tests multiplication before addition/subtraction
✓ Shows detailed multiplication breakdown
✗ Only one multiplication, rest is addition/subtraction

**Type: `mixed_all`**
```
Delegates to one of the above types randomly
```
✗ No additional patterns beyond the above

---

## Critical Missing Features

### 1. Division Operations (HIGH PRIORITY)

**Status:** Completely absent despite docstring example

**What's missing:**
- Division with addition: `12 ÷ 3 + 2` → 6
- Division with subtraction: `20 ÷ 4 - 1` → 4
- Division with multiplication: `12 ÷ 3 × 2` → 8
- Division in parentheses: `10 ÷ (2 + 3)` → 2

**Why it matters:** Division has the same precedence as multiplication. Without division, the generator cannot test:
- Whether students know ÷ comes before +/-
- Left-to-right evaluation for same-precedence operators
- Division with parentheses

**Evidence:** Tested 50+ generated problems across all types and difficulties - zero division symbols found.

### 2. Left-to-Right Precedence Testing (HIGH PRIORITY)

**Status:** Not implemented

**What's missing:**
- Sequential multiplication: `2 × 3 × 4` → 24
- Sequential division: `24 ÷ 2 ÷ 3` → 4
- Mixed multiply/divide: `12 ÷ 3 × 2` → 8 (not 2!)
- Mixed multiply/divide: `6 × 2 ÷ 3` → 4 (not 4!)

**Why it matters:** A common PEMDAS error is evaluating `12 ÷ 3 × 2` as `12 ÷ (3 × 2) = 2` instead of `(12 ÷ 3) × 2 = 8`. The generator never tests this crucial concept.

### 3. Complex/Nested Parentheses (MEDIUM PRIORITY)

**Status:** Only single parentheses groups supported

**What's missing:**
- Multiple groups: `(2 + 3) × (4 + 5)` → 45
- Nested groups: `2 × ((3 + 4) - 1)` → 12
- Division with parentheses: `(10 + 2) ÷ (3 + 1)` → 3

### 4. Subtraction Before Parentheses (MEDIUM PRIORITY)

**Status:** Not implemented

**What's missing:**
- Subtraction with parentheses: `10 - (2 + 3)` → 5
- Tests whether students incorrectly compute left-to-right: `10 - 2 + 3 = 11` vs `10 - (2 + 3) = 5`

### 5. Four-Operation Expressions (LOW PRIORITY)

**Status:** Only up to 3 operations

**What's missing:**
- `2 + 3 × 4 ÷ 2 - 1` → 7
- More realistic "challenge" expressions

---

## Code Architecture Analysis

### Current Implementation

The generator has separate methods for each pattern:

```python
def _generate_add_multiply()      # a + b × c
def _generate_multiply_add()      # a × b + c
def _generate_parentheses()       # (a + b) × c
def _generate_three_ops()         # a + b × c - d
def _generate_mixed()             # random choice of above
```

**Observations:**
- Each method is ~80-100 lines
- Heavy focus on detailed multiplication steps (decomposition, partial products)
- Well-structured retry loops to keep answers in bounds
- Good use of `max_digits` parameter for difficulty scaling

**Architecture issues:**
- No division logic anywhere in the file
- No infrastructure for generating division operands (divisor/quotient selection)
- No support for operator sequences beyond 2-3 operations
- Parentheses only tested in one configuration

### Related Generators

**PemdasNegative2zc/2zf/2zg** (in `substage_basic.py`)

These generators DO implement more diverse PEMDAS patterns:

```python
patterns = [
    "neg_a_plus_b_times_c",          # (-a) + b × c
    "a_times_neg_b_plus_c",          # a × (-b) + c
    "a_div_neg_b_plus_c",            # a ÷ (-b) + c  ← HAS DIVISION!
    "neg_a_div_neg_b_times_c",       # (-a) ÷ (-b) × c  ← HAS DIVISION!
    "paren_a_plus_neg_b_times_c",    # (a + (-b)) × c
    # ... many more
]
```

**Key differences:**
- PemdasNegative classes support division
- PemdasNegative classes test sign rules (negative numbers)
- More pattern variety (10+ patterns vs 4 patterns)
- Use long division steps from `_make_long_division_steps()`

**Why separate generators?**
- OrderOfOperations is for Stage 2 (basic positive PEMDAS)
- PemdasNegative is for Stages 2.29-2.33 (advanced with negatives)
- Suggests OrderOfOperations was meant as a simpler introduction

---

## Why It's "Broken" (But Not Really)

### It's NOT broken in terms of:
- Correctness: All generated problems have correct answers
- Code quality: Well-structured, no bugs found
- Reasoning steps: Detailed, mathematically sound

### It IS broken in terms of:
- **False advertising:** Docstring promises division, doesn't deliver
- **Incomplete coverage:** Misses major PEMDAS concepts (division, left-to-right)
- **Educational value:** Too simple to truly test order of operations understanding
- **Name confusion:** Called "OrderOfOperationsGenerator" but only tests multiplication precedence

---

## Root Cause Analysis

### Likely Development History

1. **Initial implementation** focused on multiplication precedence (easiest case)
2. **Detailed steps added** for multiplication (decomposition, partial products)
3. **Docstring written** with aspirational examples including division
4. **Division never implemented** - possibly forgotten or deemed too complex
5. **Generator shipped** in incomplete state

### Why Division Was Skipped

**Hypothesis:** Division adds complexity for constraint satisfaction:

```python
# Multiplication: easy to bound
a = random.randint(2, 99)
b = random.randint(2, 99)
result = a * b  # Always valid

# Division: requires integer results
divisor = random.randint(2, 99)
quotient = random.randint(2, 99)
dividend = divisor * quotient  # Must construct backward!
```

Division requires "constructing backward" (quotient × divisor = dividend) to ensure integer results. The generator already does this for division in other contexts (see `_make_long_division_steps` usage in PemdasNegative), but it was never added here.

**Evidence:** The helper function `_make_long_division_steps()` exists in `substage_basic.py` and is used by PemdasNegative generators. The infrastructure is there, just not integrated.

---

## What Should Be Fixed

### Priority 1: Add Division Support (CRITICAL)

**New problem types to add:**
```python
"div_add",           # a ÷ b + c
"add_div",           # a + b ÷ c
"div_sub",           # a ÷ b - c
"mul_div",           # a × b ÷ c (left-to-right!)
"div_mul",           # a ÷ b × c (left-to-right!)
```

**Implementation approach:**
```python
def _generate_div_add(self, difficulty, max_digits, min_digits):
    """Generate a ÷ b + c type problem."""
    # Construct backward for integer results
    divisor = random.randint(2, max_operand)
    quotient = random.randint(1, max_operand)
    dividend = divisor * quotient
    c = random.randint(min_operand, max_operand)

    result = quotient + c

    # Use existing _make_long_division_steps helper
    # Build reasoning: division first, then addition
```

### Priority 2: Add Left-to-Right Testing (CRITICAL)

**New problem types:**
```python
"mul_mul",           # a × b × c
"div_div",           # a ÷ b ÷ c
"mul_div_lr",        # a × b ÷ c (emphasize L→R)
"div_mul_lr",        # a ÷ b × c (emphasize L→R)
```

**Why critical:** This is a common student error. Expression `12 ÷ 3 × 2`:
- Correct: (12 ÷ 3) × 2 = 4 × 2 = 8
- Common error: 12 ÷ (3 × 2) = 12 ÷ 6 = 2

### Priority 3: Fix Docstring (IMMEDIATE)

Either:
1. **Remove division claim** from docstring until implemented, OR
2. **Implement division** to match docstring promises

Current docstring is misleading to users.

### Priority 4: Add Nested Parentheses (MEDIUM)

**New problem types:**
```python
"nested_paren",      # ((a + b) × c) + d
"multi_paren",       # (a + b) × (c + d)
"paren_div",         # (a + b) ÷ c or a ÷ (b + c)
```

### Priority 5: Enhance Difficulty Scaling (LOW)

Current difficulty levels scale operand size but not expression complexity. Consider:

```python
# Low difficulty (0.0-0.3): 2 operators, small numbers
# Mid difficulty (0.3-0.7): 3 operators, medium numbers
# High difficulty (0.7-1.0): 4+ operators, large numbers, nested parens
```

---

## Comparison: OrderOfOperations vs PemdasNegative

| Feature | OrderOfOperations | PemdasNegative |
|---------|------------------|----------------|
| Division support | ✗ No | ✓ Yes |
| Pattern variety | 4 base patterns | 10+ patterns |
| Negative numbers | ✗ No | ✓ Yes |
| Long division steps | ✗ Not used | ✓ Used |
| Nested parentheses | ✗ No | ✓ Some |
| Sign rule teaching | N/A | ✓ Yes |
| Stage | 2 (basic) | 2.29-2.33 (advanced) |
| Target difficulty | Simple intro | Complex with negatives |

**Implication:** PemdasNegative is more complete PEMDAS implementation, just with negative numbers added. Could potentially unify or refactor.

---

## Proposed Solution Paths

### Option A: Minimal Fix (Quick)

**Scope:** Fix docstring, add basic division
**Time:** 2-3 hours
**Changes:**
1. Update docstring to remove division claim OR
2. Add `_generate_div_add()` and `_generate_add_div()` methods
3. Add to `problem_types` list
4. Borrow `_make_long_division_steps()` from substage_basic.py

**Pros:** Fast, maintains existing code structure
**Cons:** Still incomplete (no left-to-right, no nested parens)

### Option B: Comprehensive Rewrite (Thorough)

**Scope:** Full PEMDAS coverage
**Time:** 8-12 hours
**Changes:**
1. Add all missing problem types (division, left-to-right, nested)
2. Refactor to template-based generation (like PemdasNegative)
3. Add difficulty-based complexity scaling
4. Comprehensive testing

**Pros:** Complete PEMDAS implementation, educational value
**Cons:** Large scope, more testing needed

### Option C: Deprecate & Redirect (Pragmatic)

**Scope:** Deprecate current generator, use PemdasNegative without negatives
**Time:** 4-6 hours
**Changes:**
1. Mark OrderOfOperationsGenerator as deprecated
2. Create OrderOfOperationsV2 based on PemdasNegative code
3. Remove negative number patterns, keep positive-only
4. Register as `order_of_operations_v2`

**Pros:** Leverages proven code, comprehensive coverage
**Cons:** Code duplication, need to strip out negative logic

### Option D: Merge & Unify (Long-term)

**Scope:** Unify all PEMDAS generators into one configurable class
**Time:** 12-16 hours
**Changes:**
1. Create base `PemdasGenerator` class
2. Support flags: `allow_negatives`, `allow_division`, `max_operators`, etc.
3. Refactor OrderOfOperations and PemdasNegative to use base
4. Single source of truth for PEMDAS logic

**Pros:** Best long-term architecture, DRY principle
**Cons:** Large scope, requires regression testing

---

## Recommended Action: Option A + Partial B

**Phase 1 (Immediate):**
1. Update docstring to accurately reflect current capabilities
2. Add division support (2-3 new problem types)
3. Test division integration

**Phase 2 (Next sprint):**
4. Add left-to-right precedence testing (critical PEMDAS concept)
5. Enhance difficulty scaling

**Phase 3 (Future):**
6. Add nested parentheses
7. Consider refactoring with PemdasNegative for code reuse

---

## Testing Recommendations

### Current Testing Gaps

From `test_pipeline.py` line 57:
```python
"order_of_operations",  # Listed but how thoroughly tested?
```

**Needed tests:**

```python
def test_order_of_operations_has_division():
    """Verify division is actually generated."""
    gen = GeneratorRegistry.get('order_of_operations')
    problems = [gen.generate(difficulty=0.5) for _ in range(100)]
    has_div = any('÷' in p.question_template or '\\div' in p.question_template
                  for p in problems)
    assert has_div, "Generator should produce division problems"

def test_order_of_operations_precedence():
    """Verify correct PEMDAS evaluation."""
    gen = GeneratorRegistry.get('order_of_operations')
    # Test specific known cases
    # a + b × c should equal a + (b × c), not (a + b) × c

def test_order_of_operations_left_to_right():
    """Verify left-to-right for same precedence."""
    gen = GeneratorRegistry.get('order_of_operations')
    # Generate a ÷ b × c problems
    # Verify answer = (a ÷ b) × c, not a ÷ (b × c)
```

---

## File References

**Main file:** `<repo>/src/olympiad_data/generators/arithmetic/mixed.py`
- Lines 123-570: OrderOfOperationsGenerator class

**Related files:**
- `<repo>/src/olympiad_data/generators/arithmetic/substage_basic.py`
  - Lines 512-782: PemdasNegative2zc (has division!)
  - Lines 98-151: `_make_long_division_steps()` helper

**Test files:**
- `<repo>/tests/test_pipeline.py`
  - Line 57: Lists order_of_operations in test

---

## Confidence Assessment

**Accuracy: 9/10**

High confidence because:
- Tested generator extensively (50+ problems across all types)
- Read complete source code
- Verified division absence empirically
- Compared with related PemdasNegative generators
- Tested with various difficulty levels and max_digits

Remaining uncertainty:
- Haven't traced through entire problem generation pipeline end-to-end
- Possible division could be added by downstream formatting (unlikely but unverified)
- Haven't tested integration with full curriculum system

**Recommendation reliability: 9/10**

Based on:
- Clear gap analysis (missing features vs claimed features)
- Comparison with working PemdasNegative implementation
- Standard PEMDAS educational requirements
- Feasibility assessment of fixes
