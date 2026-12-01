# Cross-Cancellation Trace Design

## Problem Statement

Fraction mul/div stages (3.7.1, 3.9, 3.11.x, 3.13, 3.15.2, 3.15.3.x) multiply first, then simplify on large products. Cross-cancellation reduces intermediates BEFORE multiplying, adding pure signal.

## Current Trace (multiplication)

```
<|1|> 5/385 × 5/386
<|2|> 5 × 5 = 25
<|3|> 385 × 386 = 148610
<|4|> = 25/148610
<|5|> $\gcd(25, 148610) = 5$
<|6|> = (25 ÷ 5)/(148610 ÷ 5)
<|7|> = 5/29722
```

## New Trace (multiplication with cross-cancellation)

Cross-cancel checks: gcd(n1, d2) and gcd(n2, d1).
Only show steps for cancellations that actually fire (gcd > 1).

### Case: Both cross-pairs cancel

```
<|1|> 9/162 × 2/176
<|2|> $\gcd(9, 176) = 1$           ← SKIP (gcd=1, don't show)
<|3|> $\gcd(2, 162) = 2$ → 9/81 × 1/176
<|4|> $\gcd(9, 176) = 1$           ← SKIP (already checked n1 vs d2)
wait, need to re-check after first cancel? No — cross-cancel is independent pairs.
```

Revised — show only productive cancellations, one per step:

```
<|1|> 9/162 × 2/176
<|2|> $\gcd(2, 162) = 2$ → 9/81 × 1/176
<|3|> 9 × 1 = 9
<|4|> 81 × 176 = 14256
<|5|> = 9/14256
<|6|> $\gcd(9, 14256) = 9$
<|7|> = (9 ÷ 9)/(14256 ÷ 9)
<|8|> = 1/1584
```

Better example where BOTH cancel:

```
<|1|> 6/35 × 5/18
<|2|> $\gcd(6, 18) = 6$ → 1/35 × 5/3
<|3|> $\gcd(5, 35) = 5$ → 1/7 × 1/3
<|4|> 1 × 1 = 1
<|5|> 7 × 3 = 21
<|6|> = 1/21
<|7|> $\gcd(1, 21) = 1$
```

### Case: One cross-pair cancels

```
<|1|> 5/385 × 5/386
<|2|> $\gcd(5, 385) = 5$ → 5/77 × 1/386
<|3|> 5 × 1 = 5
<|4|> 77 × 386 = 29722
<|5|> = 5/29722
<|6|> $\gcd(5, 29722) = 1$
```

### Case: No cancellation possible

Falls back to current trace (no cross-cancel steps shown):

```
<|1|> 7/241 × 9/373
<|2|> 7 × 9 = 63
<|3|> 241 × 373 = 89893
<|4|> = 63/89893
<|5|> $\gcd(63, 89893) = 1$
```

## New Trace (division with cross-cancellation)

Cross-cancel happens AFTER the reciprocal flip. The flipped form is a multiplication.

### Current:
```
<|1|> 9/255 ÷ 6/163
<|2|> = 9/255 × 163/6
<|3|> 9 × 163 = 1467
<|4|> 255 × 6 = 1530
<|5|> = 1467/1530
<|6|> $\gcd(1467, 1530) = 9$
<|7|> = (1467 ÷ 9)/(1530 ÷ 9)
<|8|> = 163/170
```

### New (after flip, cross-cancel on the multiplication):
```
<|1|> 9/255 ÷ 6/163
<|2|> = 9/255 × 163/6
<|3|> $\gcd(9, 6) = 3$ → 3/255 × 163/2
<|4|> $\gcd(163, 255) = 1$         ← SKIP (gcd=1)
<|5|> 3 × 163 = 489
<|6|> 255 × 2 = 510
<|7|> = 489/510
<|8|> $\gcd(489, 510) = 3$
<|9|> = (489 ÷ 3)/(510 ÷ 3)
<|10|> = 163/170
```

Note: residual gcd can still exist when original fractions weren't in lowest terms.
Cross-cancel handles cross-pair factors; same-fraction factors may remain.
This is expected — we're not doing pre-simplification.

## Negative Fractions (3.15.2)

Sign rule step comes first, then cross-cancel on absolute values:

```
<|1|> −2/3 × −3/5
<|2|> (−) × (−) → (+)
<|3|> $\gcd(3, 3) = 3$ → 2/1 × 1/5
<|4|> 2 × 1 = 2
<|5|> 1 × 5 = 5
<|6|> = 2/5
<|7|> $\gcd(2, 5) = 1$
```

Wait — 3.15.2 currently doesn't show sign rule as a step, it uses the NegativeFractionStrategy wrapper. Let me look at what it actually does... It shows the sign in the compute step: `= {format_fraction(result_num * result_sign, result_den)}`. The sign handling is inline. Cross-cancel should apply to the absolute values before sign application.

## Mixed Numbers (3.7.1)

Cross-cancel applies AFTER converting mixed → improper. The MixedNumberConvertStrategy has its own mul/div logic inline. We'd need to add cross-cancel there too.

```
<|1|> 1 1/2 × 2 2/3
<|2|> 1 1/2 = (1 × 2 + 1)/2 = 3/2
<|3|> 2 2/3 = (2 × 3 + 2)/3 = 8/3
<|4|> = 3/2 × 8/3
<|5|> $\gcd(3, 3) = 3$ → 1/2 × 8/1
<|6|> $\gcd(8, 2) = 2$ → 1/1 × 4/1
<|7|> = 4
```

## Multi-Step PEMDAS (3.13) and Negative Mixed (3.15.3.x)

These have inline mul/div steps within PEMDAS evaluation. The mul step currently shows:
```
f1 × f2 = (n1 × n2)/(d1 × d2) = result
```

Adding cross-cancel here would make the step multi-line/verbose. Two options:
1. Decompose mul into sub-steps (more consistent but more tokens)
2. Show cross-cancel inline: `3/4 × 2/9 → $\gcd(3,9)=3$ → 1/4 × 2/3 = 2/12 = 1/6`

Option 2 keeps it compact for multi-op expressions. But it's dense.

**Decision: defer PEMDAS stages (3.13, 3.15.3.x) for now.** These use small denoms (2-50 for 3.13, 2-20 for 3.15.3). The highest leverage is 3.7.1, 3.9, 3.11.x, 3.15.2.

## Implementation Scope

### Must change (reasoning strategies):
1. `FractionMulStrategy.generate_steps()` — add cross-cancel before multiply
2. `FractionDivStrategy.generate_steps()` — add cross-cancel after flip, before multiply
3. `MixedNumberConvertStrategy.generate_steps()` — add cross-cancel for mul/div path
4. `NegativeFractionMulDivGenerator.generate_reasoning()` — add cross-cancel on abs values

### Must change (generators passing data):
- `ScaledDenomMulDivGenerator.generate()` — compute and pass cross-cancel gcds
- `MixedNumberMulDivGenerator.generate()` — compute and pass cross-cancel gcds
- `NegativeFractionMulDivGenerator.generate()` — compute and pass cross-cancel gcds

### Skip for now:
- 3.4 (FractionMulGenerator) — user said leave alone
- 3.5 (FractionDivGenerator) — user said leave alone
- 3.13 (MultiStepFractionGenerator) — small denoms, PEMDAS complexity
- 3.15.3.x (NegativeFractionMixedGenerator) — small denoms, PEMDAS complexity

## Cross-Cancel Algorithm

```python
from math import gcd

def cross_cancel(n1, d1, n2, d2):
    """Compute cross-cancellation factors for (n1/d1) × (n2/d2).

    Returns (n1', d1', n2', d2', cancel_steps) where cancel_steps
    is a list of (gcd_val, description) for non-trivial cancellations.
    """
    cancels = []

    # Check gcd(n1, d2) — first numerator vs second denominator
    g1 = gcd(abs(n1), abs(d2))
    if g1 > 1:
        n1 = n1 // g1
        d2 = d2 // g1
        cancels.append(("n1_d2", g1))

    # Check gcd(n2, d1) — second numerator vs first denominator
    g2 = gcd(abs(n2), abs(d1))
    if g2 > 1:
        n2 = n2 // g2
        d1 = d1 // g2
        cancels.append(("n2_d1", g2))

    return n1, d1, n2, d2, cancels
```
