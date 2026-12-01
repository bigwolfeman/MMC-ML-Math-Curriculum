# Stage 3: Fractions Substages

Stage 3 covers all fraction operations from simplification through negative fractions. It contains 6 phases with 15+ active substages.

Defined in: `src/olympiad_data/curriculum/stages.py` (`SUBSTAGE_CONFIGS` dict)
Generators: `src/olympiad_data/generators/fractions/` (V2 config-driven)
Configs: `src/olympiad_data/generators/config/fraction_stages/`

---

## Phase 0: Simplification (GCD/Reduce)

Teaches fraction reduction before any operations. Uses `simplify_v2.py` generators.

| Stage | Name | Numerator/Denom Range | Steps | Mastery | Min Problems |
|-------|------|----------------------|-------|---------|--------------|
| **3.1.1** | Simplification (2-digit) | 10-99 | 3-5 | 0.99 | 100 |
| **3.1.2** | Simplification (3-digit) | 100-999 | 3-6 | 0.98 | 100 |
| **3.1.3** | Simplification (4-digit) | 1000-9999 | 3-7 | 0.97 | 100 |

> **3.1** (parent) is deprecated.

**What the model learns:** Find GCD, divide both numerator and denominator. Scratchpad shows `gcd(a,b) = g → a/g / b/g`.

---

## Phase 1: Foundation Operations (Denominators 2-10)

Core fraction operations with small, manageable denominators. Uses `core_v2.py` generators.

| Stage | Name | Operation | Steps | Mastery | Min Problems |
|-------|------|-----------|-------|---------|--------------|
| **3.2** | Same Denom Add/Sub | a/d ± b/d | 2-4 | 0.99 | 100 |
| **3.3** | Different Denom Add/Sub | a/c ± b/d (LCD) | 3-5 | 0.98 | 150 |
| **3.4** | Fraction Multiplication | a/b × c/d | 2-5 | 0.98 | 150 |
| **3.5** | Fraction Division | a/b ÷ c/d | 3-6 | 0.98 | 150 |

**Registered generator names:**
- `fraction_same_denom_add_sub` (3.2)
- `fraction_diff_denom_add_sub` (3.3)
- `fraction_multiplication_v2` (3.4)
- `fraction_division_v2` (3.5)

**Reasoning strategies:**
- 3.2: `SameDenomAddSubStrategy` — just add/subtract numerators
- 3.3: `LCDAddSubStrategy` — find LCD, convert, then operate
- 3.4: `FractionMulStrategy` — cross-simplify, multiply across
- 3.5: `FractionDivStrategy` — flip second fraction, then multiply

---

## Phase 2: Mixed Numbers (Denominators 2-10)

Introduces whole-number + fraction combinations. Uses `core_v2.py` generators.

| Stage | Name | Operation | Steps | Mastery | Min Problems |
|-------|------|-----------|-------|---------|--------------|
| **3.6** | Mixed Number Add/Sub | 2 3/4 ± 1 1/2 | 4-7 | 0.97 | 150 |
| **3.7** | Mixed Number Mul/Div | 2 3/4 × 1 1/2 | 4-8 | 0.97 | 150 |

**Registered generator names:**
- `mixed_number_add_sub` (3.6)
- `mixed_number_mul_div` (3.7)

**What the model learns:** Convert mixed → improper, operate, convert back. Uses `MixedNumberConvertStrategy`.

---

## Phase 3: Scaled Denominators

Increases denominator size to 2-3 digits. Generators in `fractions/advanced_v2.py` and config in `config/fraction_stages/scaled_denom.py`.

### Transition & 2-Digit Denominators

| Stage | Name | Denom Range | Steps | Mastery |
|-------|------|-------------|-------|---------|
| **3.7.5** | Small 2-Digit Denom Add/Sub | 10-20 | 3-6 | 0.96 |
| **3.8** | 2-Digit Denom Add/Sub | 10-99 | 3-6 | 0.96 |
| **3.9** | 2-Digit Denom Mul/Div | 10-99 | 3-6 | 0.96 |

> Stage 3.7.5 is a transition stage bridging small denominators (2-10) to full 2-digit denominators (10-99). The ".5" notation indicates an interstitial stage.

### 3.10.x: 3-Digit Denom Add/Sub

Scales by numerator digit count while denominator is always 3 digits (100-999).

| Stage | Name | Numerator | Denom | Steps | Mastery | Min Problems |
|-------|------|-----------|-------|-------|---------|--------------|
| **3.10.1** | 3-Denom Add/Sub (1d num) | 1-9 | 100-999 | 4-7 | 0.95 | 100 |
| **3.10.2** | 3-Denom Add/Sub (2d num) | 1-99 | 100-999 | 4-7 | 0.95 | 120 |
| **3.10.3** | 3-Denom Add/Sub (3d num) | 1-999 | 100-999 | 4-7 | 0.95 | 150 |

### 3.11.x: 3-Digit Denom Mul/Div

Same scaling pattern for multiplication and division.

| Stage | Name | Numerator | Denom | Steps | Mastery | Min Problems |
|-------|------|-----------|-------|-------|---------|--------------|
| **3.11.1** | 3-Denom Mul/Div (1d num) | 1-9 | 100-999 | 4-7 | 0.95 | 100 |
| **3.11.2** | 3-Denom Mul/Div (2d num) | 1-99 | 100-999 | 4-7 | 0.95 | 100 |
| **3.11.3** | 3-Denom Mul/Div (3d num) | 1-999 | 100-999 | 4-7 | 0.95 | 100 |

---

## Phase 4: Advanced Operations

Introduces cross-domain fraction skills. Generators in `fractions/advanced_v2.py`, configs in `config/fraction_stages/advanced.py`.

| Stage | Name | Description | Denom Range | Steps | Mastery | Min Problems |
|-------|------|-------------|-------------|-------|---------|--------------|
| **3.12** | Fraction Comparison | Cross-multiply to compare | 2-99 | 3-5 | 0.96 | 150 |
| **3.13** | Multi-Step Fractions | PEMDAS with multiple fraction ops | 2-50 | 4-8 | 0.95 | 200 |
| **3.14** | Fraction to Decimal | Convert fractions → decimals | 2-100 | 2-4 | 0.96 | 150 |

**3.12 example:** "Which is larger: 3/7 or 5/11?" → Cross multiply: 3×11=33 vs 5×7=35 → 5/11 > 3/7

**3.13 example:** "Compute 2/3 × (1/4 + 1/2)" → Multi-step with PEMDAS

**3.14 example:** "Convert 3/8 to a decimal" → 3 ÷ 8 = 0.375

---

## Phase 5: Negative Fractions

Extends all operations to negative numerators/denominators. Generators in `fractions/negative_v2.py`, configs in `config/fraction_stages/negative.py`.

| Stage | Name | Operations | Denom Range | Steps | Mastery | Min Problems |
|-------|------|------------|-------------|-------|---------|--------------|
| **3.15.1** | Negative Frac Add/Sub | +, - with negatives | 2-20 | 3-6 | 0.96 | 150 |
| **3.15.2** | Negative Frac Mul/Div | ×, ÷ with sign rules | 2-20 | 3-7 | 0.96 | 150 |
| **3.15.3** | Negative Frac Mixed | All operations mixed | 2-50 | 3-8 | 0.95 | 200 |
| **3.15.4** | Negative Frac Compare | Compare negative fractions | 2-50 | 3-5 | 0.95 | 150 |

> **3.15** (parent) is deprecated. Use 3.15.1-3.15.4 directly.

**What the model learns:** Sign rules for fractions (negative × negative = positive, etc.), proper handling of negative results in simplification.

---

## Progression Design

### Difficulty Curve
```
3.1 (reduce) → 3.2-3.5 (basic ops) → 3.6-3.7 (mixed numbers)
    → 3.7.5-3.9 (2-digit denoms) → 3.10-3.11 (3-digit denoms)
        → 3.12-3.14 (advanced) → 3.15 (negatives)
```

### Mastery Thresholds
- **Foundation (3.1-3.2):** 0.99 — simplification and same-denom must be near-perfect
- **Core (3.3-3.5):** 0.98 — LCD and mul/div are essential skills
- **Mixed (3.6-3.7):** 0.97 — improper ↔ mixed conversion
- **Scaled (3.8-3.11):** 0.95-0.96 — larger numbers, harder LCD
- **Advanced (3.12-3.15):** 0.95-0.96 — multi-step and negatives

### Denominator Scaling Pattern
| Phase | Denominator Range |
|-------|------------------|
| Phase 0-2 | 2-10 (single digit) |
| Phase 3 (transition) | 10-20 |
| Phase 3 (full) | 10-99 (2-digit) |
| Phase 3B | 100-999 (3-digit) |
| Phase 4-5 | 2-100 (mixed) |

### Generator File Map

| Stages | Generator File | Config File |
|--------|---------------|-------------|
| 3.1.x | `fractions/simplify_v2.py` | `config/fraction_stages/basic_ops.py` |
| 3.2-3.7 | `fractions/core_v2.py` | `config/fraction_stages/basic_ops.py` |
| 3.7.5-3.9 | `fractions/advanced_v2.py` | `config/fraction_stages/scaled_denom.py` |
| 3.10.x-3.11.x | `fractions/advanced_v2.py` | `config/fraction_stages/scaled_denom.py` |
| 3.12-3.14 | `fractions/advanced_v2.py` | `config/fraction_stages/advanced.py` |
| 3.15.x | `fractions/negative_v2.py` | `config/fraction_stages/negative.py` |

### Deprecated Parent Stages
`3.1`, `3.15` — exist for checkpoint compatibility but are marked `exclude_from_review=True`.
