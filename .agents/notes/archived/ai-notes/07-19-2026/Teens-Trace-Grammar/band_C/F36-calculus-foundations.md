# Family 36 — calculus_foundations.py (stages 36.1–36.13)

## 1. Family map

Shared skeleton `_CalculusBase.generate` (calculus_foundations.py:95-134),
13 builders `_b_*` (137-337), specs 340-354. Exact polynomial arithmetic via
`utils/exact_polynomial` (little-endian coefficient tuples).
- 36.1 difference quotient, 36.2 limit-by-cancel, 36.3 power rule,
  36.4 product rule, 36.5 tangent line, 36.6 monotonicity, 36.7 interval
  optimization, 36.8 antiderivative, 36.9 definite integral, 36.10 sequence
  bound, 36.11 geometric series, 36.12 ε–δ atom, 36.13 assembly.
- Oracle: `certification/oracles/calculus.py` — parses `given: family=...`
  k=v + `prove_leaf: ... answer=`, recomputes.

## 2. Diagnosis

Same skeleton as 32/33: `_rng` unused, ≤6 hardcoded instances per substage,
answer delivered by `prove_leaf:`, no computation lines, prose
`check: calculus_tangent_line independently recomputes the answer`.
11 lines → `<|0|> answer:` wraparound on every sample.

Quoting 36.5 sample 0:
```text
<|0|> given: family=tangent_line; p=('2', '3'); x0='2'
<|2|> signals: symbolic_polynomial_or_exact_fraction check=calculus_tangent_line
<|6|> prove_leaf: L_calc calculus_tangent_line answer=y=3x+2
<|7|> check: point=(2,8)
<|0|> answer: y=3x+2
```
The derivative is never taken; the point-check `point=(2,8)` cites values the
trace never derived.

Lane-specific rot:
- **36.2 the answer is stated in the question.** `_b_limit_simplification`
  returns `answer = m` where the question surface includes `slope=m`
  (`given: family=removable_linear_limit; root=3; slope=4` → answer 4).
  Zero-computation lane; the model copies a given.
- **36.6 monotonicity**: answer determined by sign of p[2] — a 2-way
  verdict, sign never computed in-trace.
- **36.10**: `a_n = n/(n+1) < 1` — `lt_1=yes` in 100% of instances
  (n≥0 always). Half the answer string is constant.
- **36.13 assembly**: derivative+max of ≤4 fixed polynomials.
- Coefficient-tuple answers `('3', '0', '-2', '1')` are little-endian
  strings — unreadable serialization noise (see F32-33 §2).

## 3. Exemplar traces (new grammar)

Polynomials rendered as expressions (`x³−2x²+5`), not coefficient tuples.
Arithmetic verified.

### 36.3 power rule (one term per eval)

Q: `p(x)=x³−2x²+5. Compute p′(x).`
```text
<|0|> given: p(x)=x³−2x²+5
<|1|> goal: p′(x)
<|2|> eval: d/dx x³=3x²
<|3|> eval: d/dx −2x²=−4x
<|4|> eval: d/dx 5=0
<|5|> rw: p′(x)=3x²−4x
<|6|> check: p′(1)=3−4=−1 ✓
<|7|> answer: 3x²−4x
```

### 36.5 tangent line (derivative actually taken)

Q: `p(x)=x²+1, x₀=2. Tangent line at x₀.`
```text
<|0|> given: p(x)=x²+1, x₀=2
<|1|> goal: tangent at x₀=2
<|2|> eval: p(2)=4+1=5
<|3|> eval: p′(x)=2x
<|4|> eval: m=p′(2)=4
<|5|> rw: y=5+4(x−2)
<|6|> rw: y=4x−3
<|7|> check: 4·2−3=5 ✓
<|8|> answer: y=4x−3
```

### 36.2 limit by cancellation — REDESIGN (currently answer ⊂ question)

Q: `Compute lim_{x→3} (x²−9)/(x−3).`
```text
<|0|> given: lim_{x→3} (x²−9)/(x−3)
<|1|> goal: limit value
<|2|> gate: x→3, x≠3 → ÷(x−3) legal
<|3|> rw: x²−9=(x−3)(x+3)
<|4|> rw: (x−3)(x+3)/(x−3)=x+3
<|5|> sub: x=3 → 3+3=6
<|6|> check: (x−3)∤0 near 3 ✓
<|7|> answer: 6
```
Sample the root a and quadratic (x²−a²)/(x−a) or (x²−(a+b)x+ab)/(x−a);
answer a+3 ≠ anything stated verbatim in the question.

### 36.1 difference quotient

Q: `p(x)=x²−3x+2, x₀=2, h=1. Compute (p(x₀+h)−p(x₀))/h.` *(little-endian
('2','-3','1') = 2−3x+x² — rendered properly)*
```text
<|0|> given: p(x)=x²−3x+2, x₀=2, h=1
<|1|> goal: Δp/h
<|2|> eval: p(3)=9−9+2=2
<|3|> eval: p(2)=4−6+2=0
<|4|> gate: h=1≠0 → ÷1
<|5|> rw: (2−0)/1=2
<|6|> check: 2·1=2−0 ✓
<|7|> answer: 2
```

### 36.7 interval optimization (candidate values all computed)

Q: `p(x)=−x², candidates x∈[−1,0,2]. Maximize p over candidates.`
```text
<|0|> given: p(x)=−x², candidates=[−1,0,2]
<|1|> goal: max p
<|2|> eval: p(−1)=−1
<|3|> eval: p(0)=0
<|4|> eval: p(2)=−4
<|5|> rw: max(−1,0,−4)=0
<|6|> check: 0≥−1, 0≥−4 ✓
<|7|> answer: 0
```

### 36.9 definite integral

Q: `Compute ∫₀³ 2x dx.`
```text
<|0|> given: ∫₀³ 2x dx
<|1|> goal: integral value
<|2|> eval: F(x)=x²
<|3|> eval: F(3)=9
<|4|> eval: F(0)=0
<|5|> rw: 9−0=9
<|6|> check: F′=2x ✓
<|7|> answer: 9
```
The `check: F′=2x` line is the antiderivative verification — the actual
FTC discipline.

### 36.11 geometric series

Q: `r=1/2, n=4 terms. Compute Σ_{k=0}^{3} r^k.`
```text
<|0|> given: r=1/2, n=4
<|1|> goal: Σ r^k, k<4
<|2|> rw: S=(1−r⁴)/(1−r)
<|3|> eval: r⁴=1/16
<|4|> eval: S=(15/16)/(1/2)=15/8
<|5|> check: 1+1/2+1/4+1/8=15/8 ✓
<|6|> answer: 15/8
```

### 36.12 ε–δ atom

Q: `f(x)=3x, ε=1/5. Find δ with |3x−3a|<ε when |x−a|<δ.`
```text
<|0|> given: f(x)=3x, ε=1/5
<|1|> goal: δ
<|2|> rw: |3x−3a|=3|x−a|
<|3|> gate: |3|=3≠0 → ÷3
<|4|> rw: δ=ε/3=1/15
<|5|> check: 3·(1/15)=1/5=ε ✓
<|6|> answer: 1/15
```

## 4. Lane redesign

- **Sample polynomials** (degree ≤3, |coeff|≤9; boundary draws larger) and
  evaluation points; construct clean-cancellation limits forward.
- **36.2**: the redesigned factor-and-cancel form above replaces the
  copy-the-slope lane entirely — this is the single worst lane in the family.
- **36.6 monotonicity**: expose the sign computation:
  `eval: p′(x)=2x−4`, `rw: p′=0 → x=2`, `eval: p′(0)=−4<0, p′(3)=2>0` →
  `answer: dec_then_inc(split=2)` — the split point makes the answer vary.
- **36.10**: drop the constant `lt_1` half; ask for `a_n` and the comparison
  target sampled (`a_n vs a_{n+1}` monotonicity check → verdict varies), or
  ask for the first n with a_n > c for sampled c (numeric varied answer).
- **36.13 assembly**: citation form — `fact F1: p′(x)=−2x [power]`,
  `fact F2: p(0)=0 max [F1 sign]`, answer = the max value from sampled p.
- Coefficient tuples die; polynomial-expression rendering everywhere
  (formatter must render exponents consistently with stages 5/6 conventions).

## 5. Coverage report

- POOR: no chain rule despite 36.4's title "Product and Chain Rule" — only
  the product rule exists. Chain on (ax+b)^n is in-budget and missing.
- No second-derivative/concavity lane; no critical-point lane where the
  model *finds* candidates (36.7 hands them over). Recommend: 36.7 draws
  where candidates = roots of p′ computed in-trace (quadratic p → linear p′,
  trivially solvable with stage-5 skills).
- 36.10 as designed teaches one fixed sequence; after redesign it is a
  bounds/monotonicity atom — the only analysis-flavored reasoning here.
  Bands 52 (analysis closure, band D) build on it; keep the surfaces aligned.
- 36.8 antiderivative and 36.9 FTC overlap heavily; 36.8's value is the
  `+C` discipline — make the check line
  `check: d/dx(x²+C)=2x ∀C ✓` explicit or fold into 36.9.

## 6. Cert-oracle notes

- `oracles/calculus.py:102-127` — parses `given: family=...` + reads answer
  from `prove_leaf:`. Recomputes via exact_polynomial. Same two ORACLE-UPDATE
  items as family 32/33: answer source moves to `problem.answer`; given-parser
  must read the expression rendering (or metadata dict — preferred, since
  parsing `x³−2x²+5` back to coefficients adds a parser where a dict
  suffices).
- The redesigned 36.2 changes the family key (`removable_linear_limit` →
  factored-quadratic form) — oracle branch must be rewritten, not just
  re-keyed (NEW-OP for its recomputation).
- 36.6's new split-point answer needs oracle recomputation of the vertex —
  one line with exact fractions.
