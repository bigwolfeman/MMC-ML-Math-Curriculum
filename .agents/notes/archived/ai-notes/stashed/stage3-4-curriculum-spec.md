# Stage 3 & 4 Curriculum Specification

**Date:** 2026-02-02
**Status:** Specification Document

---

## Design Principles

1. **Model is stronger** - Stage 2 taught arithmetic thoroughly. More aggressive pacing.
2. **Combine operations** - Add/Sub together, keep Multiplication separate
3. **Shorter stages** - ~17-20 substages per stage
4. **Quick negative onboarding** - Use X.N.X substage pattern
5. **Full digit ranges** - Cover complete ranges (0-99, 0-999, etc.)
6. **No rounding** - Save for later sig fig stage
7. **No percentages** - Save for later stage

---

# Stage 3: Fractions

## Substage Overview

| Stage | Name | Operations | Denominator Range | Notes |
|-------|------|------------|-------------------|-------|
| 3.1 | Same Denom Add/Sub | +, − | 2-10 | Proper fractions only |
| 3.2 | Different Denom Add/Sub | +, − | 2-10 | Improper allowed, find LCD |
| 3.3 | Fraction Multiplication | × | 2-10 | Cross multiply, simplify |
| 3.4 | Fraction Division | ÷ | 2-10 | Flip and multiply |
| 3.5 | Mixed Number Add/Sub | +, − | 2-10 | Convert ↔ improper |
| 3.6 | Mixed Number Mul/Div | ×, ÷ | 2-10 | Convert to improper first |
| 3.7 | 2-Digit Denom Add/Sub | +, − | 10-99 | All fraction types |
| 3.8 | 2-Digit Denom Mul/Div | ×, ÷ | 10-99 | All fraction types |
| 3.9 | 3-Digit Denom Add/Sub | +, − | 100-999 | All fraction types |
| 3.10 | 3-Digit Denom Mul/Div | ×, ÷ | 100-999 | All fraction types |
| 3.11 | Fraction Comparison | <, >, = | 2-99 | Cross multiply, answer is relationship |
| 3.12 | Multi-Step Fractions | +, −, ×, ÷ | 2-50 | PEMDAS with fractions |
| 3.13 | Fraction→Decimal | conversion | 2-100 | Bar on repeating digit (0.3̄) |
| 3.14.1 | Negative Frac Add/Sub | +, − | 2-20 | Sign handling |
| 3.14.2 | Negative Frac Mul/Div | ×, ÷ | 2-20 | Sign rules |
| 3.14.3 | Negative Frac Mixed | all | 2-50 | Full negative coverage |
| 3.14.4 | Negative Frac Compare | <, >, = | 2-50 | Answer is relationship |

**Total: 17 substages**

---

## Stage 3 Scratchpad Examples

**Symbol Usage:** Scratchpads use UTF-8 symbols (×, ÷, −), not LaTeX commands.
Fractions use inline notation `a/b` for simplicity; use `$\frac{a}{b}$` only for complex stacked display.

### 3.1 Same Denominator Add/Sub

**Boundaries:** Denominators 2-10, numerators 1 to (denom-1) for proper fractions

```
<|S|>
<|1|> 3/7 + 2/7
<|2|> = (3 + 2)/7
<|3|> = 5/7
<|/S|>
<|A|>
5/7
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 5/8 − 3/8
<|2|> = (5 − 3)/8
<|3|> = 2/8
<|4|> gcd(2, 8) = 2
<|5|> = 1/4
<|/S|>
<|A|>
1/4
<|/A|><|endoftext|>
```

### 3.2 Different Denominator Add/Sub

**Boundaries:** Denominators 2-10, result can be improper

```
<|S|>
<|1|> 3/4 + 2/3
<|2|> lcm(4, 3) = 12
<|3|> 3/4 = (3 × 3)/(4 × 3) = 9/12
<|4|> 2/3 = (2 × 4)/(3 × 4) = 8/12
<|5|> = 9/12 + 8/12
<|6|> = (9 + 8)/12
<|7|> = 17/12
<|/S|>
<|A|>
17/12
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 5/6 − 1/4
<|2|> lcm(6, 4) = 12
<|3|> 5/6 = (5 × 2)/(6 × 2) = 10/12
<|4|> 1/4 = (1 × 3)/(4 × 3) = 3/12
<|5|> = 10/12 − 3/12
<|6|> = (10 − 3)/12
<|7|> = 7/12
<|/S|>
<|A|>
7/12
<|/A|><|endoftext|>
```

### 3.3 Fraction Multiplication

**Boundaries:** Denominators 2-10, always simplify result

```
<|S|>
<|1|> 2/3 × 4/5
<|2|> = (2 × 4)/(3 × 5)
<|3|> = 8/15
<|/S|>
<|A|>
8/15
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 3/4 × 2/9
<|2|> = (3 × 2)/(4 × 9)
<|3|> = 6/36
<|4|> gcd(6, 36) = 6
<|5|> = (6 ÷ 6)/(36 ÷ 6)
<|6|> = 1/6
<|/S|>
<|A|>
1/6
<|/A|><|endoftext|>
```

### 3.4 Fraction Division

**Boundaries:** Denominators 2-10, divisor ≠ 0

```
<|S|>
<|1|> 3/4 ÷ 2/5
<|2|> = 3/4 × 5/2
<|3|> = (3 × 5)/(4 × 2)
<|4|> = 15/8
<|/S|>
<|A|>
15/8
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 5/6 ÷ 10/9
<|2|> = 5/6 × 9/10
<|3|> = (5 × 9)/(6 × 10)
<|4|> = 45/60
<|5|> gcd(45, 60) = 15
<|6|> = (45 ÷ 15)/(60 ÷ 15)
<|7|> = 3/4
<|/S|>
<|A|>
3/4
<|/A|><|endoftext|>
```

### 3.5 Mixed Number Add/Sub

**Boundaries:** Whole part 1-10, denominators 2-10

```
<|S|>
<|1|> 2 1/4 + 1 2/3
<|2|> 2 1/4 = (2 × 4 + 1)/4 = 9/4
<|3|> 1 2/3 = (1 × 3 + 2)/3 = 5/3
<|4|> lcm(4, 3) = 12
<|5|> 9/4 = 27/12
<|6|> 5/3 = 20/12
<|7|> = (27 + 20)/12 = 47/12
<|8|> 47 ÷ 12 = 3 R 11
<|9|> = 3 11/12
<|/S|>
<|A|>
3 11/12
<|/A|><|endoftext|>
```

### 3.6 Mixed Number Mul/Div

**Boundaries:** Whole part 1-10, denominators 2-10

```
<|S|>
<|1|> 1 1/2 × 2 2/3
<|2|> 1 1/2 = (1 × 2 + 1)/2 = 3/2
<|3|> 2 2/3 = (2 × 3 + 2)/3 = 8/3
<|4|> = 3/2 × 8/3
<|5|> = (3 × 8)/(2 × 3)
<|6|> = 24/6
<|7|> = 4
<|/S|>
<|A|>
4
<|/A|><|endoftext|>
```

### 3.7-3.10 Scaled Denominators

**Boundaries 3.7-3.8:** Denominators 10-99
**Boundaries 3.9-3.10:** Denominators 100-999

```
<|S|>
<|1|> 7/12 + 5/18
<|2|> lcm(12, 18) = 36
<|3|> 7/12 = (7 × 3)/(12 × 3) = 21/36
<|4|> 5/18 = (5 × 2)/(18 × 2) = 10/36
<|5|> = (21 + 10)/36
<|6|> = 31/36
<|/S|>
<|A|>
31/36
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 15/128 × 32/45
<|2|> = (15 × 32)/(128 × 45)
<|3|> 15 × 32 = 480
<|4|> 128 × 45 = 5,760
<|5|> = 480/5,760
<|6|> gcd(480, 5760) = 480
<|7|> = (480 ÷ 480)/(5,760 ÷ 480)
<|8|> = 1/12
<|/S|>
<|A|>
1/12
<|/A|><|endoftext|>
```

### 3.11 Fraction Comparison

**Boundaries:** Denominators 2-99. Question asks "Compare X and Y?", answer states the relationship.

```
<|S|>
<|1|> 3/4 ? 5/7
<|2|> 3 × 7 = 21
<|3|> 4 × 5 = 20
<|4|> 21 > 20
<|5|> 3/4 > 5/7
<|/S|>
<|A|>
3/4 > 5/7
<|/A|><|endoftext|>
```

### 3.12 Multi-Step Fractions

**Boundaries:** Denominators 2-50, 2-4 operations

```
<|S|>
<|1|> 1/2 + 2/3 × 3/4
<|2|> 2/3 × 3/4 = (2 × 3)/(3 × 4) = 6/12 = 1/2
<|3|> = 1/2 + 1/2
<|4|> = (1 + 1)/2
<|5|> = 2/2 = 1
<|/S|>
<|A|>
1
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> (1/4 + 1/2) × 2/3
<|2|> lcm(4, 2) = 4
<|3|> 1/4 + 1/2 → 1/4 + 2/4 = 3/4
<|4|> = 3/4 × 2/3
<|5|> = (3 × 2)/(4 × 3) = 6/12
<|6|> = 1/2
<|/S|>
<|A|>
1/2
<|/A|><|endoftext|>
```

### 3.13 Fraction to Decimal Conversion

**Boundaries:** Denominators 2-100, use bar notation for repeating

```
<|S|>
<|1|> 3/4 to decimal
<|2|> 3 ÷ 4 = 0.75
<|/S|>
<|A|>
0.75
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 1/3 to decimal
<|2|> 1 ÷ 3 = 0.3̄
<|/S|>
<|A|>
0.3̄
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 5/12 to decimal
<|2|> 5 ÷ 12 = 0.416̄
<|/S|>
<|A|>
0.416̄
<|/A|><|endoftext|>
```

### 3.14.X Negative Fractions

**Boundaries 3.14.1-3.14.2:** Denominators 2-20
**Boundaries 3.14.3-3.14.4:** Denominators 2-50

```
<|S|>
<|1|> −3/4 + 1/2
<|2|> lcm(4, 2) = 4
<|3|> −3/4 = −3/4
<|4|> 1/2 = 2/4
<|5|> = −3/4 + 2/4
<|6|> = (−3 + 2)/4
<|7|> = −1/4
<|/S|>
<|A|>
-1/4
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> −2/3 × −3/5
<|2|> (−) × (−) = (+)
<|3|> = (2 × 3)/(3 × 5)
<|4|> = 6/15
<|5|> gcd(6, 15) = 3
<|6|> = 2/5
<|/S|>
<|A|>
2/5
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> −2/3 ? 1/4
<|2|> (−) < (+)
<|3|> −2/3 < 1/4
<|/S|>
<|A|>
−2/3 < 1/4
<|/A|><|endoftext|>
```

---

# Stage 4: Decimals

## Substage Overview

| Stage | Name | Format | Operations | Notes |
|-------|------|--------|------------|-------|
| 4.1 | 1-Place Add/Sub | #.# | +, − | Includes #.#, ##.#, #.## |
| 4.2 | 1-Place Multiply | #.# | × | Count decimal places |
| 4.3 | 1-Place Division | #.# | ÷ | May have decimal quotient |
| 4.4 | 2-Place Add/Sub | ##.## | +, − | Mixed: ##.#, #.##, ##.## |
| 4.5 | 2-Place Multiply | ##.## | × | |
| 4.6 | 2-Place Division | ##.## | ÷ | |
| 4.7 | 3-Place Operations | ###.### | +, −, ×, ÷ | Combined ops |
| 4.8 | 4-Place Operations | ####.#### | +, −, ×, ÷ | Combined ops |
| 4.9 | Large Scale Ops | #####.#### to #######.#### | +, −, ×, ÷ | 5-7 before, up to 4 after |
| 4.10 | Decimal Comparison | mixed | <, >, =, ≤, ≥, ≠ | Varying decimal lengths |
| 4.11 | Decimal→Fraction | conversion | | Simplify result |
| 4.12 | Fraction-Decimal Mixed | mixed | +, −, ×, ÷ | Convert then operate |
| 4.13 | Multi-Step Decimals | mixed | +, −, ×, ÷ | PEMDAS with decimals |
| 4.14.1 | Negative Dec Add/Sub | all scales | +, − | |
| 4.14.2 | Negative Dec Mul/Div | all scales | ×, ÷ | |
| 4.14.3 | Negative Dec Mixed | all | all | Full negative coverage |

**Total: 16 substages**

**Weighting:** Substages 4.1-4.9 should generate ~15% of problems in the small range (0.0-3.0) for high-precision small number coverage.

---

## Stage 4 Scratchpad Examples

**Symbol Usage:** Scratchpads use UTF-8 symbols (×, ÷, −), not LaTeX commands.

### 4.1 Single Decimal Place Add/Sub

**Boundaries:** 0.1-9.9, also include ##.# (10.0-99.9) and #.## (0.01-9.99)

```
<|S|>
<|1|> 3.4 + 2.7
<|2|> = 6.1
<|/S|>
<|A|>
6.1
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 15.3 − 8.7
<|2|> = 6.6
<|/S|>
<|A|>
6.6
<|/A|><|endoftext|>
```

### 4.2 Single Decimal Place Multiply

**Boundaries:** 0.1-9.9, result may have 2 decimal places

```
<|S|>
<|1|> 2.5 × 3.2
<|2|> = (2 + 0.5) × 3.2
<|3|> = 6.4 + 1.6
<|4|> = 8
<|/S|>
<|A|>
8
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 4.3 × 2.1
<|2|> = (4 + 0.3) × 2.1
<|3|> = 8.4 + 0.63
<|4|> = 9.03
<|/S|>
<|A|>
9.03
<|/A|><|endoftext|>
```

### 4.3 Single Decimal Place Division

**Boundaries:** 0.1-9.9, quotient may be decimal

```
<|S|>
<|1|> 7.5 ÷ 2.5
<|2|> = 75 ÷ 25
<|3|> = 3
<|/S|>
<|A|>
3
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 8.4 ÷ 2.1
<|2|> = 84 ÷ 21
<|3|> = 4
<|/S|>
<|A|>
4
<|/A|><|endoftext|>
```

### 4.4-4.6 Two Decimal Places

**Boundaries:** 0.01-99.99, mixed formats (##.#, #.##, ##.##)

```
<|S|>
<|1|> 25.43 + 17.89
<|2|> = 43.32
<|/S|>
<|A|>
43.32
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 12.45 × 3.2
<|2|> = (12 + 0.45) × 3.2
<|3|> = 38.4 + 1.44
<|4|> = 39.84
<|/S|>
<|A|>
39.84
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 15.75 ÷ 3.15
<|2|> = 1575 ÷ 315
<|3|> = 5
<|/S|>
<|A|>
5
<|/A|><|endoftext|>
```

### 4.7-4.9 Larger Decimal Places

**Boundaries 4.7:** 0.001-999.999
**Boundaries 4.8:** 0.0001-9999.9999
**Boundaries 4.9:** 5-7 digits before decimal, up to 4 after

```
<|S|>
<|1|> 123.456 + 234.567
<|2|> = 358.023
<|/S|>
<|A|>
358.023
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 1234.5678 × 12.34
<|2|> = (1234 + 0.5678) × 12.34
<|3|> = 15227.56 + 7.006652
<|4|> = 15234.566652
<|/S|>
<|A|>
15234.566652
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 12345.6789 + 234567.123
<|2|> = 246912.8019
<|/S|>
<|A|>
246912.8019
<|/A|><|endoftext|>
```

### 4.10 Decimal Comparison

**Boundaries:** Mixed decimal lengths, all comparison operators

```
<|S|>
<|1|> 0.75 ? 0.750
<|2|> 0.750 = 0.750
<|/S|>
<|A|>
1
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 0.5 ? 0.49
<|2|> 0.50 > 0.49
<|/S|>
<|A|>
1
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 12.125 ? 12.13
<|2|> 12.125 < 12.130
<|/S|>
<|A|>
1
<|/A|><|endoftext|>
```

### 4.11 Decimal to Fraction Conversion

**Boundaries:** Up to 4 decimal places, always simplify

```
<|S|>
<|1|> 0.8 → fraction
<|2|> = 8/10
<|3|> gcd(8, 10) = 2
<|4|> = 4/5
<|/S|>
<|A|>
4/5
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 0.75 → fraction
<|2|> = 75/100
<|3|> gcd(75, 100) = 25
<|4|> = 3/4
<|/S|>
<|A|>
3/4
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 0.125 → fraction
<|2|> = 125/1000
<|3|> gcd(125, 1000) = 125
<|4|> = 1/8
<|/S|>
<|A|>
1/8
<|/A|><|endoftext|>
```

### 4.12 Fraction-Decimal Mixed Operations

**Boundaries:** Fractions with denom 2-100, decimals up to 4 places

```
<|S|>
<|1|> 1/2 + 0.25
<|2|> 1/2 → 0.5
<|3|> = 0.5 + 0.25
<|4|> = 0.75
<|/S|>
<|A|>
0.75
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 0.6 × 5/3
<|2|> 0.6 → 3/5
<|3|> = 3/5 × 5/3
<|4|> = 15/15
<|5|> = 1
<|/S|>
<|A|>
1
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 3/4 − 0.125
<|2|> 3/4 → 0.75
<|3|> = 0.75 − 0.125
<|4|> = 0.625
<|/S|>
<|A|>
0.625
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 1.25 ÷ 1/4
<|2|> 1.25 → 5/4
<|3|> = 5/4 ÷ 1/4
<|4|> = 5/4 × 4/1
<|5|> = 20/4
<|6|> = 5
<|/S|>
<|A|>
5
<|/A|><|endoftext|>
```

### 4.13 Multi-Step Decimals

**Boundaries:** 2-4 operations, mixed decimal places

```
<|S|>
<|1|> 2.5 + 1.25 × 4.0
<|2|> 1.25 × 4.0 = 5
<|3|> = 2.5 + 5
<|4|> = 7.5
<|/S|>
<|A|>
7.5
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> (3.75 + 1.5) ÷ 2.5
<|2|> 3.75 + 1.5 = 5.25
<|3|> = 5.25 ÷ 2.5
<|4|> = 525 ÷ 250
<|5|> = 2.1
<|/S|>
<|A|>
2.1
<|/A|><|endoftext|>
```

### 4.14.X Negative Decimals

**Boundaries:** All decimal scales covered in 4.1-4.9

```
<|S|>
<|1|> −3.25 + 1.5
<|2|> |−3.25| > |1.50|
<|3|> 3.25 − 1.50 = 1.75
<|4|> = −1.75
<|/S|>
<|A|>
-1.75
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> −2.5 × −1.25
<|2|> (−) × (−) = (+)
<|3|> = 2.5 × 1.25
<|4|> = 3.125
<|/S|>
<|A|>
3.125
<|/A|><|endoftext|>
```

```
<|S|>
<|1|> 4.50 ÷ −1.5
<|2|> (+) ÷ (−) = (−)
<|3|> = 450 ÷ 150
<|4|> = −3
<|/S|>
<|A|>
-3
<|/A|><|endoftext|>
```

---

## Edge Cases to Weight (Both Stages)

### Fractions
| Edge Case | Example | Weight |
|-----------|---------|--------|
| Result simplifies | 6/8 → 3/4 | 15% |
| Result is whole number | 4/4 → 1 | 10% |
| Zero numerator | 0/5 = 0 | 5% |
| Unit fractions | 1/n operations | 10% |
| LCD is product | LCM(3,5)=15 | 10% |
| LCD has common factor | LCM(4,6)=12 | 15% |

### Decimals
| Edge Case | Example | Weight |
|-----------|---------|--------|
| Trailing zeros | 1.50 → 1.5 | 10% |
| Leading zeros | 0.05 | 10% |
| Clean conversions | 0.5 = 1/2 | 15% |
| Repeating decimals | 1/3 = 0.3̄ | 10% |
| Exact integer result | 2.5 × 4 = 10 | 10% |
| Many carries | 9.99 + 0.02 | 10% |

---

## Shape Matrix Guidelines

### Fractions
Generate with varied numerator/denominator digit combinations:
- (1,1): #/# - single digit both
- (1,2): #/## - single num, double denom
- (2,1): ##/# - double num, single denom
- (2,2): ##/## - double digit both
- (2,3): ##/### - larger denominators
- (3,3): ###/### - 3-digit operations

Both operands vary independently. Include a × b and b × a for commutative ops.

### Decimals
Generate with varied before/after decimal combinations:
- (1,1): #.# - single digit each side
- (2,1): ##.# - two before, one after
- (1,2): #.## - one before, two after
- (2,2): ##.## - two each side
- (3,2): ###.## - three before, two after
- (3,3): ###.### - three each side
- (4,4): ####.#### - four each side
- (5-7,4): #####.#### to #######.#### - large scale

Include mixed lengths in same substage (e.g., ##.# + #.## in 4.4).

---

## Summary

| Stage | Substages | Focus |
|-------|-----------|-------|
| 3 (Fractions) | 17 | LCD, mixed numbers, scaling, conversion, negatives |
| 4 (Decimals) | 16 | Precision scaling, conversions, mixed ops, negatives |

**Combined: 33 substages**
