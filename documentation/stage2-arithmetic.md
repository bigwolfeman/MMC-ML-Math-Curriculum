# Stage 2: Arithmetic Substages

Stage 2 covers all arithmetic operations from 1-digit basics through 8-digit PEMDAS with negatives. It contains 7 phases with 32+ active substages.

Defined in: `src/olympiad_data/curriculum/stages.py` (`SUBSTAGE_CONFIGS` dict)

---

## Phase 1: Basic Operations (1-2 Digits)

Foundation substages. Each isolates a single operation with small numbers.

| Stage | Name | Operation | Range | Steps | Mastery | Min Problems |
|-------|------|-----------|-------|-------|---------|--------------|
| **2.1** | Addition (1-2 digit) | ADD | 1-99 | 1-2 | 0.99 | 100 |
| **2.2** | Subtraction (1-2 digit) | SUB | 1-99 | 1-2 | 0.99 | 100 |
| **2.3** | Multiplication (1-2 digit) | MUL | 1-99 | 1-2 | 0.99 | 100 |
| **2.4** | Division (1-2 digit) | DIV | 1-99 | 1-2 | 0.99 | 100 |
| **2.5** | Modulus (1-2 digit) | MOD | 1-99 | 1-2 | 0.99 | 100 |

**Generator configs:** `config/arithmetic_stages/addition.py` (ADDITION_2A_CONFIG), etc.

**Difficulty tiers (example - 2.1 addition):**
- Tier 1 (0.00-0.25): 1-4 + 1-4 (no carry possible)
- Tier 2 (0.25-0.50): 5-9 + 5-9 (carry possible)
- Tier 3 (0.50-0.75): 10-50 + 10-50
- Tier 4 (0.75-1.00): 0-99 + 0-99 (full range)

---

## Phase 2: Scaled Addition & Subtraction (3-4 Digits)

Increases operand size while keeping operations simple.

| Stage | Name | Range | Steps | Mastery | Min Problems |
|-------|------|-------|-------|---------|--------------|
| **2.6** | Addition (3-digit) | 100-999 | 1-3 | 0.98 | 100 |
| **2.7** | Subtraction (3-digit) | 100-999 | 1-3 | 0.98 | 100 |
| **2.8** | Addition (4-digit) | 1000-9999 | 1-4 | 0.98 | 100 |
| **2.9** | Subtraction (4-digit) | 1000-9999 | 1-4 | 0.98 | 100 |

**Shape coverage (3-digit addition):**
- 3×3 (456 + 789), 3×2 (456 + 89), 3×1 (456 + 9)
- Plus commutative variants (89 + 456, etc.)

---

## Phase 3: Scaled Multiplication & Division (3-4 Digits)

Progressively larger operand combinations. Uses nested substages (2.10.1, 2.10.2, etc.) to control the second operand's digit count.

### 2.10.x: 3-Digit Multiplication

| Stage | Name | Pattern | Steps | Mastery | Min Problems |
|-------|------|---------|-------|---------|--------------|
| **2.10.1** | Mult (3x1 digit) | ### x # | 2-4 | 0.97 | 100 |
| **2.10.2** | Mult (3x2 digit) | ### x ## | 2-5 | 0.97 | 120 |
| **2.10.3** | Mult (3x3 digit) | ### x ### | 2-6 | 0.97 | 150 |

> **2.10** (parent) is deprecated. Use 2.10.1-2.10.3 directly.

### 2.11.x: 3-Digit Division

| Stage | Name | Pattern | Steps | Mastery | Min Problems |
|-------|------|---------|-------|---------|--------------|
| **2.11.1** | Division (3÷1 digit) | ### ÷ # | 2-4 | 0.97 | 100 |
| **2.11.2** | Division (3÷2 digit) | ### ÷ ## | 2-5 | 0.97 | 120 |
| **2.11.3** | Division (3÷3 digit) | ### ÷ ### | 2-6 | 0.97 | 150 |

> **2.11** (parent) is deprecated.

### 2.12.x: 4-Digit Multiplication

| Stage | Name | Pattern | Steps | Mastery | Min Problems |
|-------|------|---------|-------|---------|--------------|
| **2.12.1** | Mult (4x1 digit) | #### x # | 2-4 | 0.96 | 100 |
| **2.12.2** | Mult (4x2 digit) | #### x ## | 2-5 | 0.96 | 120 |
| **2.12.3** | Mult (4x3 digit) | #### x ### | 2-6 | 0.96 | 150 |
| **2.12.4** | Mult (4x4 digit) | #### x #### | 2-7 | 0.96 | 200 |

> **2.12** (parent) is deprecated.

### 2.13: 4-Digit Division

| Stage | Name | Range | Steps | Mastery | Min Problems |
|-------|------|-------|-------|---------|--------------|
| **2.13** | Division (4-digit) | 1000-9999 | 2-6 | 0.96 | 200 |

---

## Phase 4: Mixed Operations (3-4 Digits)

All four operations randomized within a single substage.

| Stage | Name | Range | Steps | Mastery |
|-------|------|-------|-------|---------|
| **2.14** | Mixed All Ops (3-digit) | 100-999 | 2-5 | 0.96 |
| **2.15** | Mixed All Ops (4-digit) | 1000-9999 | 2-6 | 0.96 |

---

## Phase 5: PEMDAS (Order of Operations)

Introduces multi-operation expressions requiring correct evaluation order.

### 2.16.x: PEMDAS (1-2 Digits)

| Stage | Name | Pattern | Steps | Mastery |
|-------|------|---------|-------|---------|
| **2.16.1** | PEMDAS (a+b×c) | Addition with multiplication | 2-4 | 0.98 |
| **2.16.2** | PEMDAS (a×b+c) | Multiplication with addition | 2-4 | 0.98 |
| **2.16.3** | PEMDAS (parentheses) | Explicit grouping: a×(b+c) | 2-5 | 0.98 |

> **2.16** (parent) is deprecated.

### 2.17.x: PEMDAS (3-4 Digits)

| Stage | Name | Steps | Mastery |
|-------|------|-------|---------|
| **2.17.1** | PEMDAS 3-4d (a+b×c) | 2-6 | 0.98 |
| **2.17.2** | PEMDAS 3-4d (a×b+c) | 2-8 | 0.98 |
| **2.17.3** | PEMDAS 3-4d (parentheses) | 2-10 | 0.98 |

> **2.17** (parent) is deprecated.

### 2.18.x: PEMDAS (5-6 Digits)

| Stage | Name | Steps | Mastery |
|-------|------|-------|---------|
| **2.18.1** | PEMDAS 5-6d (a+b×c) | 2-8 | 0.97 |
| **2.18.2** | PEMDAS 5-6d (a×b+c) | 2-10 | 0.97 |
| **2.18.3** | PEMDAS 5-6d (parentheses) | 2-12 | 0.97 |

> **2.18** (parent) is deprecated.

### 2.19: Advanced PEMDAS

| Stage | Name | Digits | Steps | Mastery |
|-------|------|--------|-------|---------|
| **2.19** | PEMDAS (7-8 digit) | 7-8 | 3-20 | 0.95 |

---

## Phase 6: Comparison Operators

Introduces <, >, ≤, ≥, =, ≠ with increasing number sizes.

| Stage | Name | Digit Range | Steps | Mastery |
|-------|------|-------------|-------|---------|
| **2.20** | Comparisons (2-digit) | 2 | 1-2 | 0.99 |
| **2.21** | Comparisons (3-4 digit) | 3-4 | 1-2 | 0.98 |
| **2.22** | Comparisons (5-6 digit) | 5-6 | 1-2 | 0.97 |
| **2.23** | Comparisons (7-8 digit) | 7-8 | 1-2 | 0.96 |

---

## Phase 7: Negative Numbers

Extends all previous operations to include negative operands.

### Basic Negatives

| Stage | Name | Digits | Steps | Mastery |
|-------|------|--------|-------|---------|
| **2.24** | Negative Add/Sub | 2-3 | 2-3 | 0.98 |
| **2.25** | Negative Mul/Div | 2-3 | 2-3 | 0.97 |
| **2.26** | Negative Comparisons | 2-4 | 1-2 | 0.97 |
| **2.27** | Negative Mixed Ops | 2-3 | 1-3 | 0.96 |
| **2.28** | PEMDAS with Negatives (1-2d) | 1-2 | 2-4 | 0.95 |

### 2.29.x: Scaled Negative Mixed (4-5 Digits)

| Stage | Name | Digits | Steps | Mastery |
|-------|------|--------|-------|---------|
| **2.29.1** | Negative Mixed (4-digit) | 4 | 2 | 0.95 |
| **2.29.2** | Negative Mixed (4-5 digit) | 4-5 | 2 | 0.95 |
| **2.29.3** | Negative Mixed (5-digit) | 5 | 2 | 0.95 |

> **2.29** (parent) is deprecated.

### Advanced Negatives

| Stage | Name | Digits | Steps | Mastery |
|-------|------|--------|-------|---------|
| **2.30** | Negative Mixed (6-7 digit) | 6-7 | 2 | 0.95 |
| **2.31** | PEMDAS Negative (3-4 digit) | 3-4 | 2-5 | 0.95 |
| **2.32** | PEMDAS Negative (5-6 digit) | 5-6 | 2-5 | 0.95 |

---

## Progression Design

### Mastery Threshold Curve
- **Foundation (2.1-2.5):** 0.99 — must near-perfect simple ops before scaling
- **Scaling (2.6-2.9):** 0.98 — slight relaxation for larger numbers
- **Complex (2.10-2.15):** 0.96-0.97 — multi-digit mul/div harder
- **PEMDAS (2.16-2.19):** 0.95-0.98 — multi-step reasoning
- **Negatives (2.24-2.32):** 0.95-0.98 — sign rules add complexity

### Min Problems Scaling
- Simple operations: 100 problems minimum
- 2-operand scaling: 120 problems
- Full-range complex: 150-200 problems

### Deprecated Parent Stages
The following stage IDs exist for backward compatibility but should not be used in new training configs:
`2.10`, `2.11`, `2.12`, `2.16`, `2.17`, `2.18`, `2.29`

These are marked `exclude_from_review=True` in the curriculum config. Use their decimal substages instead (e.g., `2.10.1` through `2.10.3`).
