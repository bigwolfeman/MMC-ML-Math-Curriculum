# Stage 5-6 Integration Plan

## Design Principle
New concepts are INTERWOVEN at the point where prerequisites are met,
not bolted on at the end. Each new skill appears right after the model
has learned the operations it depends on.

## Dependency Graph
```
5.1 Substitution ─────────────────────────────┐
5.2 One-step equations ──┐                     │
5.3 Two-step equations ──┤                     │
5.4 Both sides ──────────┤                     │
5.5 Distribution ────────┤                     │
5.6 Multi-distribution ──┤                     │
5.7 Frac/dec coefficients┤                     │
                         │                     │
    ┌────────────────────┘                     │
    │                                          │
    ▼                                          ▼
5.8 LITERAL EQ (simple)          5.9 FORMULA SUBSTITUTION
    add/sub/mul/div only              Numeric eval of real formulas
    Pure symbolic answers             Uses 5.1 skills + formula bank
    Depends on: 5.2-5.7              Depends on: 5.1 + stage 2-4 arithmetic
                                      (π×r², F=ma with numbers, etc.)
    │
    ▼
5.10 SLOPE & LINEAR EQUATIONS
     m = (y₂-y₁)/(x₂-x₁)
     y = mx + b conversions
     Depends on: 5.3 (two-step), fractions
     │
     ▼
5.11 FUNCTION NOTATION
     f(x), evaluation, domain
     Depends on: 5.1 (substitution)
     Bridges to 6.x composition/inverse

─── STAGE 6 BEGINS ───

6.1  Polynomial ops (existing)
6.2  FOIL (existing)
6.3  Factoring (existing)

     ┌── NEW INSERT ──┐
6.3+ COMPLETING THE SQUARE
     x² + bx + c = 0 → (x+p)² = q
     Depends on: 6.2 (FOIL for verification), 6.3 (factoring context)
     Prerequisite for: quadratic formula understanding
     └─────────────────┘

6.4  Poly division (existing)

     ┌── NEW INSERT ──┐
6.4+ SYNTHETIC DIVISION & POLYNOMIAL THEOREMS
     Synthetic division (compact 6.4)
     Remainder theorem: P(a) = remainder of P(x)÷(x-a)
     Factor theorem: (x-a) is factor iff P(a)=0
     Depends on: 6.4 (poly division), 5.1 (substitution for evaluation)
     └─────────────────┘

6.5  Quadratic equations (existing, now with completing-the-square prereq)
6.6  Systems (existing)
6.7  Rational expressions (existing)
6.8  Radical & rational equations (existing)
6.9  Exponent rules (existing)
6.10 Logarithms (existing)

     ┌── NEW INSERT ──┐
6.10+ EXPONENTIAL EQUATIONS
      Solve a^x = b → x = log_a(b)
      Solve ℯ^(kx) = c → kx = ln(c)
      Depends on: 6.9 (exponent rules), 6.10 (logarithms)
     └─────────────────┘

6.11 Symbolic constants & radicals (existing)
6.12 Inequalities & abs value (existing)

     ┌── NEW INSERT ──┐
6.12+ COMPOUND INEQUALITIES
      a < bx + c < d (AND type)
      bx + c < a OR bx + c > d (OR type)
      Depends on: 6.12.1 (linear inequalities)
     └─────────────────┘

     ┌── NEW SECTIONS ──┐
6.13 LITERAL EQUATIONS (complex)
     Distribution: a(b+c) = d, solve for b
     Target on both sides: ab + c = db, solve for b → factor out
     Exponents/roots: a² = bc, solve for a → √(bc)
     Multi-step chains with all operations
     Depends on: all of 6.1-6.12 operations
     Uses formula bank with stage-6-level rearrangement

6.14 FUNCTION COMPOSITION & INVERSES
     f(g(x)) — substitute expression into expression
     f⁻¹(x) — swap and solve (reuses equation solving)
     Depends on: 5.11 (function notation), 5.3+ (equation solving)

6.15 SEQUENCES & SERIES
     Arithmetic: aₙ = a₁ + (n-1)d, Sₙ = n(a₁+aₙ)/2
     Geometric: aₙ = a₁·rⁿ⁻¹, Sₙ = a₁(1-rⁿ)/(1-r)
     Teach Σ notation here (first use of summation operator)
     Depends on: 6.9 (exponents for geometric), basic algebra

6.16 PIECEWISE FUNCTIONS
     Evaluate f(x) = {expr₁ if condition₁, expr₂ if condition₂}
     Depends on: 5.11 (function notation), 6.12 (inequalities for conditions)
     └───────────────────┘
```

## Concrete Stage Numbering

### Stage 5 additions (after 5.7):

```
5.8.1  Literal Eq: Add/Sub         — a + b = c, solve for a → a = c - b
5.8.2  Literal Eq: Mul/Div         — ab = c, solve for a → a = c/b
5.8.3  Literal Eq: Two-Step        — ab + c = d, solve for a → a = (d-c)/b
5.8.4  Literal Eq: Denominator     — a/b + c = d, solve for b (target in denom)
5.8.5  Literal Eq: Distribution    — a(b+c) = d, solve for b → b = d/a - c

5.9.1  Formula Sub: Geometry       — A = lw, l=5, w=3, find A → 15
5.9.2  Formula Sub: Physics        — F = ma, m=10, a=9.8, find F → 98
5.9.3  Formula Sub: Mixed          — V = πr²h, π=3.14, r=3, h=10 → 282.6
5.9.4  Formula Sub: Multi-Step     — given 3+ values, compute through 2+ operations

5.10.1 Slope: From Two Points      — m = (y₂-y₁)/(x₂-x₁), given coords
5.10.2 Slope: Slope-Intercept Form — Convert ax+by=c → y=mx+b
5.10.3 Slope: Write Equation       — Given point + slope → y = mx + b
5.10.4 Slope: Parallel/Perpendicular — Same slope vs negative reciprocal

5.11.1 Functions: Notation/Eval    — f(x) = 2x+3, find f(5)
5.11.2 Functions: Multi-Variable   — f(x,y) = 3x + 2y, find f(4,7)
5.11.3 Functions: Domain           — f(x) = 1/(x-3), what x is excluded?
```

### Stage 6 insertions:

```
EXISTING 6.1-6.3 unchanged

NEW 6.3.7  Completing the Square (simple)     — x² + bx + c = 0 → (x+p)² = q
NEW 6.3.8  Completing the Square (leading a)   — ax² + bx + c = 0 → a(x+p)² = q

EXISTING 6.4.1-6.4.3 unchanged

NEW 6.4.4  Synthetic Division                 — compact polynomial division
NEW 6.4.5  Remainder Theorem                  — P(a) = remainder when P(x) ÷ (x-a)
NEW 6.4.6  Factor Theorem                     — (x-a) is factor iff P(a) = 0

EXISTING 6.5-6.10 unchanged

NEW 6.10.4 Exponential Equations (integer)    — 3^x = 81 → x = 4
NEW 6.10.5 Exponential Equations (log solve)  — 5^x = 200 → x = log₅(200)
NEW 6.10.6 Natural Exponential Equations      — ℯ^(kx) = c → x = ln(c)/k

EXISTING 6.11-6.12 unchanged

NEW 6.12.4 Compound Inequalities (AND)        — a < 2x+1 < b
NEW 6.12.5 Compound Inequalities (OR)         — 2x+1 < a OR 2x+1 > b

NEW 6.13.1 Literal Eq: Both Sides             — ab + c = db + e, solve for b → factor
NEW 6.13.2 Literal Eq: With Roots             — a² = bc, solve for a → √(bc)
NEW 6.13.3 Literal Eq: Multi-Step             — (ab+c)/d = e, solve for a
NEW 6.13.4 Literal Eq: Formula Rearrangement  — Real formulas requiring 3+ steps
                                                 (e.g., solve T = 2π√(L/g) for L)

NEW 6.14.1 Function Composition               — f(g(x)) with polynomial/linear
NEW 6.14.2 Function Inverse (linear)          — f(x) = 2x+3, find f⁻¹(x)
NEW 6.14.3 Function Inverse (rational)        — f(x) = (x+1)/(x-2), find f⁻¹(x)

NEW 6.15.1 Arithmetic Sequences               — find nth term, common difference
NEW 6.15.2 Arithmetic Series                  — Sₙ = n(a₁+aₙ)/2, Σ notation
NEW 6.15.3 Geometric Sequences                — find nth term, common ratio
NEW 6.15.4 Geometric Series                   — Sₙ = a₁(1-rⁿ)/(1-r)

NEW 6.16.1 Piecewise Evaluation               — evaluate f(x) given conditions
NEW 6.16.2 Piecewise Solve                    — find x where f(x) = k across pieces
```

## Integration with Formula Bank

The formula bank (79 formulas) feeds into MULTIPLE stages:

| Formula complexity | Stage | Mode |
|---|---|---|
| 1-2 ops, no exponents | 5.8 (literal simple) | Symbolic |
| Any formula, plug in values | 5.9 (formula sub) | Numeric |
| Slope/line formulas | 5.10 | Both |
| 3+ ops, exponents, roots | 6.13 (literal complex) | Symbolic |
| Any formula, solve for var + plug in rest | 6.13 | Mixed |

## Variable Randomization Per Stage

| Stage | Variable strategy |
|---|---|
| 5.8-5.9 | Mix of conventional (from formula bank) + randomized from 67-symbol pool |
| 5.10 | Conventional (x, y, m, b) + randomized |
| 5.11 | f, g, h for functions + randomized arguments |
| 6.13 | Heavy randomization — all 67 symbols in rotation |
| 6.14 | f, g, h for functions, randomized internal vars |
| 6.15 | Conventional (a, d, r, n, S) + randomized |
| 6.16 | f for function, randomized vars in expressions |

## Run Config Updates Needed

- `stage5_full.yaml`: Add 5.8.x through 5.11.x
- `stage6_full.yaml`: Add insertions (6.3.7-8, 6.4.4-6, 6.10.4-6, 6.12.4-5)
                       and new sections (6.13-6.16)
- `stages.py`: Register all new SubStageConfigs
- New generator files needed:
  - `algebra/literal_equations.py` — 5.8 + 6.13
  - `algebra/formula_substitution.py` — 5.9
  - `algebra/slope_linear.py` — 5.10
  - `algebra/functions.py` — 5.11 + 6.14
  - `algebra/completing_square.py` — 6.3.7-8
  - `algebra/synthetic_division.py` — 6.4.4-6
  - `algebra/exponential_equations.py` — 6.10.4-6
  - `algebra/compound_inequalities.py` — 6.12.4-5
  - `algebra/piecewise.py` — 6.16
  - (sequences.py and series.py already exist — verify/extend for 6.15)
