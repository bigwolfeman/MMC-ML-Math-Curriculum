# Stage 3 & 4 Curriculum Proposal

**Date:** 2026-02-02
**Status:** Draft for Review

---

## Design Principles

1. **Model is stronger now** - Stage 2 taught arithmetic thoroughly. We can be more aggressive.
2. **Combine operations** - Add/Sub together, Division/Mod together where sensible
3. **Multiplication separate** - Keep multiplication isolated due to its distinct mechanics
4. **Shorter stages** - Target ~15-20 substages per stage (vs Stage 2's 32)
5. **Quick negative onboarding** - Use X.N.X substage pattern for rapid negative coverage
6. **Full digit ranges** - Cover 0-99 for 2-digit denominators, 0-999 for 3-digit, etc.

---

## Stage 3: Fractions (~18 substages)

### Phase 1: Foundation (3.1-3.4)

| Stage | Name | Description | Denominators | Notes |
|-------|------|-------------|--------------|-------|
| 3.1 | Add/Sub Same Denom | a/d ± b/d | 2-10 | Proper fractions only |
| 3.2 | Add/Sub Different Denom | a/c ± b/d | 2-10 | Improper allowed, must find LCD |
| 3.3 | Multiplication | (a/b) × (c/d) | 2-10 | Straightforward cross-multiply |
| 3.4 | Division | (a/b) ÷ (c/d) | 2-10 | Flip and multiply |

### Phase 2: Mixed Numbers (3.5-3.6)

| Stage | Name | Description | Denominators | Notes |
|-------|------|-------------|--------------|-------|
| 3.5 | Mixed Number Add/Sub | Mixed ± Mixed | 2-10 | Convert to improper, operate, convert back |
| 3.6 | Mixed Number Mul/Div | Mixed × or ÷ Mixed | 2-10 | Convert to improper first |

### Phase 3: Scaled Denominators (3.7-3.10)

| Stage | Name | Description | Denominators | Notes |
|-------|------|-------------|--------------|-------|
| 3.7 | 2-Digit Denom Add/Sub | All add/sub operations | 10-99 | Includes mixed numbers |
| 3.8 | 2-Digit Denom Mul/Div | All mul/div operations | 10-99 | |
| 3.9 | 3-Digit Denom Add/Sub | All add/sub operations | 100-999 | |
| 3.10 | 3-Digit Denom Mul/Div | All mul/div operations | 100-999 | |

### Phase 4: Comparison & Mixed Ops (3.11-3.13)

| Stage | Name | Description | Denominators | Notes |
|-------|------|-------------|--------------|-------|
| 3.11 | Fraction Comparison | a/b < > = c/d | 2-99 | Cross-multiply to compare |
| 3.12 | Mixed Operations | Multi-step fraction problems | 2-50 | PEMDAS with fractions |
| 3.13 | Fraction-Decimal Convert | a/b ↔ decimal | 2-100 | Bridge to Stage 4 |

### Phase 5: Negative Fractions (3.14.X - Quick Onboard)

| Stage | Name | Description | Notes |
|-------|------|-------------|-------|
| 3.14.1 | Negative Add/Sub | (-a/b) ± (c/d) | Small denoms (2-20) |
| 3.14.2 | Negative Mul/Div | (-a/b) × or ÷ (c/d) | Sign rules |
| 3.14.3 | Negative Mixed Ops | All operations with negatives | Full range |
| 3.14.4 | Negative Comparison | Compare negative fractions | |

**Total Stage 3: ~17 substages**

---

## Stage 4: Decimals (~16 substages)

### Phase 1: Single Decimal Place (4.1-4.3)

| Stage | Name | Format | Description |
|-------|------|--------|-------------|
| 4.1 | Basic Add/Sub | #.# ± #.# | Single digit each side, includes ##.# and #.## |
| 4.2 | Basic Multiplication | #.# × #.# | Count decimal places |
| 4.3 | Basic Division | #.# ÷ #.# | Integer quotients first, then decimal |

### Phase 2: Two Decimal Places (4.4-4.6)

| Stage | Name | Format | Description |
|-------|------|--------|-------------|
| 4.4 | 2-Place Add/Sub | ##.## ± ##.## | Includes mixed: ##.#, #.##, ##.## |
| 4.5 | 2-Place Multiplication | ##.## × ##.## | |
| 4.6 | 2-Place Division | ##.## ÷ ##.## | |

### Phase 3: Three+ Decimal Places (4.7-4.9)

| Stage | Name | Format | Description |
|-------|------|--------|-------------|
| 4.7 | 3-Place Operations | ###.### | Add/Sub/Mul combined |
| 4.8 | 4-Place Operations | ####.#### | Add/Sub/Mul combined |
| 4.9 | Large Scale | #####.#### to #######.#### | 5-7 digits before, 4 after |

### Phase 4: Special Focus (4.10-4.12)

| Stage | Name | Description | Notes |
|-------|------|-------------|-------|
| 4.10 | Small Range Focus | Operations in 0.0-3.0 range | High precision, small numbers |
| 4.11 | Decimal Comparison | Compare decimals of varying lengths | Align decimal points |
| 4.12 | Decimal-Fraction Convert | decimal ↔ a/b | Connect back to Stage 3 |

### Phase 5: Negative Decimals (4.13.X - Quick Onboard)

| Stage | Name | Description | Notes |
|-------|------|-------------|-------|
| 4.13.1 | Negative Add/Sub | All scales | |
| 4.13.2 | Negative Mul/Div | Sign rules | |
| 4.13.3 | Negative Mixed Ops | Full coverage | |

**Total Stage 4: ~16 substages**

---

## Scratchpad Considerations

### Fractions
```
Problem: 3/4 + 2/3 = ?

Find LCD: LCM(4,3) = 12
Convert: 3/4 = 9/12
Convert: 2/3 = 8/12
Add: 9/12 + 8/12 = 17/12
Simplify: 17/12 = 1 5/12

= 1 5/12
```

### Decimals
```
Problem: 3.45 × 2.1 = ?

Multiply as integers: 345 × 21 = 7245
Count decimal places: 2 + 1 = 3
Place decimal: 7.245

= 7.245
```

### Key Principles
1. **Consistent format** - Similar structure to Stage 2 scratchpads
2. **Show the "why"** - LCD reasoning, decimal place counting
3. **Simplify at end** - Always reduce fractions, remove trailing zeros
4. **Build on prior knowledge** - Reference integer operations the model knows

---

## Shape Matrix Considerations

### Fractions
- Numerator/Denominator digit combinations: (1,1), (1,2), (2,1), (2,2), (2,3), (3,2), (3,3)
- Both operands should vary independently
- Commutative coverage for add/mul

### Decimals
- Before/after decimal combinations: (1,1), (2,1), (1,2), (2,2), (3,2), (2,3), etc.
- Include "clean" numbers (1.0, 2.5) mixed with complex ones
- Edge cases: trailing zeros, leading zeros after decimal (0.01)

---

## Edge Cases to Weight

### Fractions
- Results that simplify (6/8 → 3/4)
- Results that become whole numbers (4/4 → 1)
- Zero numerator results
- Unit fractions (1/n)
- Equivalent fraction pairs

### Decimals
- Results requiring rounding
- Trailing zeros (1.50 → 1.5)
- Leading zeros (0.05)
- Clean conversions (0.5 = 1/2, 0.25 = 1/4)
- Repeating decimals in conversion (1/3 → 0.333...)

---

## Open Questions

1. **Repeating decimals** - How to handle 1/3 = 0.333...? Truncate? Round? Use notation?
2. **Rounding** - Should we have explicit rounding substages or embed in operations?
3. **Mixed fraction-decimal operations** - e.g., 1/2 + 0.25 = ? Include or skip?
4. **Percentage** - Save for Stage 5 or include at end of Stage 4?

---

## Summary

| Stage | Substages | Focus |
|-------|-----------|-------|
| 3 (Fractions) | ~17 | Operations, scaling, mixed numbers, negatives |
| 4 (Decimals) | ~16 | Precision scaling, special ranges, negatives |

**Combined: ~33 substages** (comparable to Stage 2's 32, but covering 2 major topics)
