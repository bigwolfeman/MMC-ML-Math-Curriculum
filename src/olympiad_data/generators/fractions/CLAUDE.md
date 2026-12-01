# Fractions Generator Guidelines

**Parent guidelines:** See `../CLAUDE.md` for all symbol usage rules, signal-to-noise theory, commutative coverage, scratchpad standards, and V2 architecture patterns. Everything there applies here.

## Fraction-Specific Rules

### Scratchpad Decomposition for Fractions

Each fraction operation type has specific steps that MUST be shown (no magic jumps):

**Addition/Subtraction (different denominators):**
```
<|1|> \operatorname{lcm}(4,3) = 12
<|2|> 3/4 → 9/12
<|3|> 2/3 → 8/12
<|4|> 9/12 − 8/12 = 1/12
```

**Multiplication:**
```
<|1|> (3 × 5)/(4 × 7) = 15/28
```
Or with cancellation:
```
<|1|> 4/6 × 3/8
<|2|> \gcd(4,8) = 4, \gcd(3,6) = 3
<|3|> (1 × 1)/(2 × 2) = 1/4
```

**Division (reciprocal flip MUST be shown):**
```
<|1|> 4/15 ÷ 19/12
<|2|> 4/15 × 12/19
<|3|> (4 × 12)/(15 × 19) = 48/285
<|4|> \gcd(48,285) = 3
<|5|> 16/95
```

**Negative fractions (sign rule MUST be shown):**
```
<|1|> (−) × (−) → (+)
<|2|> 4/15 × 12/19
...
```

### Commutative Coverage for Fractions

- `a/b + c/d` AND `c/d + a/b`
- `a/b × c/d` AND `c/d × a/b`
- For subtraction/division (non-commutative): both `a/b − c/d` and `c/d − a/b` where valid
- For multi-operand mixed ops: permute operand positions

### Known Issues (Stage 3.15.3)

1. **`_evaluate_pemdas()` magic jumps** — compresses operations to single steps without showing intermediate work. Division has no reciprocal flip, LCD computation collapsed.
2. **Non-negative samples** — independent `negative_prob` per operand means `(1-p)^n` chance of all-positive problems in negative stages. Need guarantee of at least one negative operand.

### Symbol Constants for Fractions

All fraction scratchpads should use:
- `\gcd(a,b)` — NOT bare `gcd(a,b)`
- `\operatorname{lcm}(a,b)` — NOT bare `lcm(a,b)`
- `→` for conversions (e.g., `3/4 → 9/12`)
- `×` for multiplication in numerator/denominator products
- `÷` for division (before showing reciprocal flip)
