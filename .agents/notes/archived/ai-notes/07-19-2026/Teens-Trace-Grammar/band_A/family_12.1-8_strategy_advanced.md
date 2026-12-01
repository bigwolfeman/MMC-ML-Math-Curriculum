# Family: stage-12 strategy generators — stages 12.1–12.8 (strategy_advanced.py)

## Family map

- File: `src/olympiad_data/generators/algebra/strategy_advanced.py` (one class per stage, all
  sharing `_Stage12Base`; registered `@GeneratorRegistry.register` at :224, :297, :421, :494,
  :546, :629, :696, :811).
- 12.1 hidden factorization (`hidden_factorization`, `hidden_difference_square`)
- 12.2 substitution choice (`biquadratic_substitution`, `shift_substitution`, `biquadratic_domain_filter`)
- 12.3 Vieta transform (`shifted_product`, `sum_of_squares`, `coefficient_comparison`)
- 12.4 symmetric expressions (`cubic_sum[_factored]`, `difference_square[_gap]`)
- 12.5 parameter cases (5 boundary lanes of `(m−m₀)x = m²−k`)
- 12.6 rationalization conjugates (4 lanes of `n/(√a+√b)`)
- 12.7 polynomial root constraints (`integer_roots_monic_cubic`, `root_multiplicity_taxonomy`, `factor_theorem_chain`)
- 12.8 reciprocal identities (6 lanes of `x+1/x=s` → power sums)

## Diagnosis

Answers here genuinely vary (ans 14–30 across stages) — the defects are grammar and magnitude,
not collapse:

1. **Prose skeleton**: every stage carries `signals:`/`recognize: algebraic cue=…; path:…` prose
   pairs and `prove_leaf:` label soup. All fail the trace_dsl prose guard; the `path:` tokens are
   lane-constant liturgy (the current form of the `route:` idea, but spelled as sentences).
2. **Magic jumps**:
   - 12.1/12.7 `factor: P(x)=(x−a)(x−b)…` with no visible sum/product or division work.
   - 12.7 `rewrite: quotient after division is x²−x−6` — the division is never shown.
   - 12.3/12.4/12.8 `check: substitute s=…, p=… gives V` — the arithmetic between identity and
     value is skipped (one line covers cube, multiply, subtract).
3. **Checks that are restatements**: 12.1 `check: substitute solutions {…} into original
   equation` (no numbers), 12.6 `check: conjugate product has no radical denominator -> <answer>`.
4. **Magnitude explosions**: pools include ±999/±1000 borders. 12.4/12.8 cube targets give
   ~1e9 answers (999³); 12.1/12.2 build questions with 6–7-digit coefficients
   (`u` roots up to 10⁶ after squaring). Magnitude is not the skill in any of these stages.
5. **Cross-stage duplication**: 12.3 `sum_of_squares` ≡ 12.4 `difference_square`-family ≡ old
   12.16 target; 12.3 `coefficient_comparison` ≡ 12.9. Wasted curriculum slots.
6. 12.6 uses ASCII `sqrt(...)` in questions and traces (generators/CLAUDE.md requires `√`/`\sqrt`).

## Exemplar traces (new grammar; arithmetic sympy-verified)

### 12.1 hidden factorization

Lane A (monic quadratic, sum/product ledger shown — this kills the factor magic-jump):

Q: `Solve $x^2-3x-10=0$ by factoring.`

```text
<|0|> given: x²−3x−10=0
<|1|> goal: solve x
<|2|> rw: p+q=−3, p·q=−10 → p=−5, q=2
<|3|> rw: x²−3x−10 = (x−5)(x+2)
<|4|> case: x−5=0 → x=5; x+2=0 → x=−2
<|5|> check: 25−15−10 = 0 ✓; 4+6−10 = 0 ✓
<|6|> answer: {−2,5}
```

Lane B (hidden difference of squares — completing the shift is shown):

Q: `The expanded form $x^2-8x+7=0$ hides a difference of squares; find all real roots.`

```text
<|0|> given: x²−8x+7=0
<|1|> goal: solve x
<|2|> rw: x²−8x+7 = (x−4)²−16+7 = (x−4)²−9
<|3|> rw: (x−4)² = 9 → x−4 = ±3
<|4|> eval: x = 4+3 = 7; x = 4−3 = 1
<|5|> check: 49−56+7 = 0 ✓; 1−8+7 = 0 ✓
<|6|> answer: {1,7}
```

### 12.2 substitution choice

Q: `Solve the biquadratic equation $x^4-13x^2+36=0$.`

```text
<|0|> given: x⁴−13x²+36=0
<|1|> goal: solve x over R
<|2|> sub: u=x² → u²−13u+36=0
<|3|> rw: u²−13u+36 = (u−4)(u−9); 4+9=13, 4·9=36
<|4|> gate: u=x²≥0: 4≥0 ✓, 9≥0 ✓
<|5|> inv: x²=4 → x=±2; x²=9 → x=±3
<|6|> check: 2⁴−13·2²+36 = 16−52+36 = 0 ✓
<|7|> answer: {−3,−2,2,3}
```

Domain-filter lane (the reject branch carries data, not narration):

Q: `Use $u=x^2$ for $x^4-3x^2-4=0$, including the domain audit.`

```text
<|0|> given: x⁴−3x²−4=0
<|1|> goal: solve x over R
<|2|> sub: u=x² → u²−3u−4=0
<|3|> rw: u²−3u−4 = (u−4)(u+1); −4+1=−3, (−4)·1=−4
<|4|> gate: u=x²≥0: u=4 ✓; u=−1<0 ✗ reject
<|5|> inv: x²=4 → x=±2
<|6|> check: 2⁴−3·2²−4 = 16−12−4 = 0 ✓
<|7|> answer: {−2,2}
```

### 12.3 Vieta transform — keep `shifted_product` ONLY (see lane redesign)

Q: `Let $\alpha,\beta$ be roots of $x^2-5x+6=0$. Find $(\alpha+2)(\beta+2)$.`

```text
<|0|> given: α,β roots of x²−5x+6=0
<|1|> goal: (α+2)(β+2)
<|2|> use: vieta(x²−5x+6): α+β=5, αβ=6
<|3|> rw: (α+2)(β+2) = αβ+2(α+β)+2²
<|4|> eval: 6+2·5+4 = 6+10+4 = 20
<|5|> check: roots 2,3: (2+2)(3+2) = 4·5 = 20 ✓
<|6|> answer: 20
```

Q: `Let $\alpha,\beta$ be roots of $x^2+3x-10=0$. Find $(\alpha-1)(\beta-1)$.`

```text
<|0|> given: α,β roots of x²+3x−10=0
<|1|> goal: (α−1)(β−1)
<|2|> use: vieta(x²+3x−10): α+β=−3, αβ=−10
<|3|> rw: (α−1)(β−1) = αβ−(α+β)+1
<|4|> eval: −10−(−3)+1 = −10+3+1 = −6
<|5|> check: roots 2,−5: (2−1)(−5−1) = 1·(−6) = −6 ✓
<|6|> answer: −6
```

(The `check:` exhibits the integer roots the generator sampled — an independent verification
path that costs one line.)

### 12.4 symmetric expressions (given s,p — question keeps stating both aggregates)

Q: `Given $x+y=4$ and $xy=-3$, evaluate $x^3+y^3$.` (s,p pools capped at |s|,|p| ≤ 12 → answers ≤ 4 digits)

```text
<|0|> given: x+y=4, xy=−3
<|1|> goal: x³+y³
<|2|> use: sym_id(x,y): x³+y³ = (x+y)³−3xy(x+y)
<|3|> eval: 4³−3·(−3)·4 = 64+36 = 100
<|4|> check: t=1: (1+1)³ = 8 = 1+1+3·1·2 ✓
<|5|> answer: 100
```

(Check verifies the IDENTITY on independent data x=y=1: 2³=8 and x³+y³+3xy(x+y)=1+1+6=8 ✓.)

Q: `Given $x+y=-2$ and $xy=-8$, evaluate $(x-y)^2$.`

```text
<|0|> given: x+y=−2, xy=−8
<|1|> goal: (x−y)²
<|2|> use: sym_id(x,y): (x−y)² = (x+y)²−4xy
<|3|> eval: (−2)²−4·(−8) = 4+32 = 36
<|4|> check: x=2, y=−4: 2−4=−2, 2·(−4)=−8, (2−(−4))² = 36 ✓
<|5|> answer: 36
```

### 12.5 parameter cases — split into two honest lanes

Lane A (factorable RHS → boundary is `all x`):

Q: `Solve $(m-3)x=m^2-9$ for $x$, recording the boundary value of $m$ separately.`

```text
<|0|> given: (m−3)x = m²−9
<|1|> goal: solve x, cases in m
<|2|> case: m≠3 → x = (m²−9)÷(m−3)
<|3|> rw: m²−9 = (m−3)(m+3) → x = m+3
<|4|> case: m=3 → 0·x = 9−9 = 0 → all x
<|5|> check: m=4: x=4+3=7; (4−3)·7 = 7 = 16−9 ✓
<|6|> answer: m≠3: x=m+3; m=3: all x
```

Lane B (non-factorable RHS → boundary is `no solution`):

Q: `Give the generic solution and the exceptional value for $(m+2)x=m^2+1$.`

```text
<|0|> given: (m+2)x = m²+1
<|1|> goal: solve x, cases in m
<|2|> case: m≠−2 → x = (m²+1)÷(m+2)
<|3|> case: m=−2 → 0·x = (−2)²+1 = 5
<|4|> rw: 0≠5 → no solution
<|5|> check: m=0: 2x = 0+1 → x=1/2; 2·1/2 = 1 ✓
<|6|> answer: m≠−2: x=(m²+1)/(m+2); m=−2: no solution
```

The compound answer string stays (the case split IS the skill), but the generic branch must
SIMPLIFY when factorable (`x=m+3`, not `(m²−9)/(m−3)`) so the answer is not a template echo.

### 12.6 rationalization (UTF-8 `√`; sampled pairs where the integer denominator sometimes
cancels the numerator — that cancellation is the varied part)

Q: `Rewrite $\frac{6}{\sqrt{7}+\sqrt{5}}$ with no radical in the denominator.`

```text
<|0|> given: 6/(√7+√5)
<|1|> goal: rational denominator
<|2|> rw: ×(√7−√5)/(√7−√5) → 6(√7−√5)/((√7)²−(√5)²)
<|3|> eval: (√7)²−(√5)² = 7−5 = 2
<|4|> rw: 6(√7−√5)/2 = 3(√7−√5)
<|5|> check: (√7+√5)(√7−√5) = 7−5 = 2; 3·2 = 6 ✓
<|6|> answer: 3(√7−√5)
```

Q: `Simplify $\frac{5}{\sqrt{11}+\sqrt{6}}$ by multiplying by the right conjugate.`

```text
<|0|> given: 5/(√11+√6)
<|1|> goal: rational denominator
<|2|> rw: ×(√11−√6)/(√11−√6) → 5(√11−√6)/(11−6)
<|3|> eval: 11−6 = 5
<|4|> rw: 5(√11−√6)/5 = √11−√6
<|5|> check: (√11+√6)(√11−√6) = 11−6 = 5 ✓
<|6|> answer: √11−√6
```

### 12.7 root constraints — synthetic division shown (kills the quotient magic-jump)

Q: `Find all integer roots of $P(x)=x^3-2x^2-5x+6$ using one certified divisor at a time.`

```text
<|0|> given: P(x)=x³−2x²−5x+6
<|1|> goal: integer roots
<|2|> gate: integer root ∣ 6 → candidates ±1,±2,±3,±6
<|3|> eval: P(1) = 1−2−5+6 = 0 → root 1
<|4|> eval: div(x−1): 1 | −2+1=−1 | −5−1=−6 | 6−6=0
<|5|> rw: P(x) = (x−1)(x²−x−6) = (x−1)(x−3)(x+2)
<|6|> check: 1+(−2)+3 = 2 ✓ (=−coeff); 1·(−2)·3 = −6 ✓ (=−const)
<|7|> answer: {−2,1,3}
```

Multiplicity lane:

Q: `Classify the integer roots and multiplicities of $P(x)=x^3-3x^2+4$.`

```text
<|0|> given: P(x)=x³−3x²+4
<|1|> goal: roots with multiplicity
<|2|> gate: integer root ∣ 4 → candidates ±1,±2,±4
<|3|> eval: P(−1) = −1−3+4 = 0 → root −1
<|4|> eval: div(x+1): 1 | −3−1=−4 | 0+4=4 | 4−4=0
<|5|> rw: P(x) = (x+1)(x²−4x+4) = (x+1)(x−2)²
<|6|> check: P(2) = 8−12+4 = 0 ✓
<|7|> answer: −1 mult 1; 2 mult 2
```

(Synthetic-division line format `1 | −3−1=−4 | 0+4=4 | 4−4=0` shows each Horner update as one
visible computation; verified against sympy `div`.)

### 12.8 reciprocal identities (s pool capped at |s| ≤ 12; cube answers stay ≤ 4 digits)

Q: `Given $x+1/x=3$ and $x\ne 0$, evaluate $x^2+1/x^2$.`

```text
<|0|> given: x+1/x=3, x≠0
<|1|> goal: x²+1/x²
<|2|> rw: (x+1/x)² = x²+2+1/x²
<|3|> rw: x²+1/x² = 3²−2
<|4|> eval: 9−2 = 7
<|5|> check: t=2: (2+1/2)² = 25/4 = 4+1/4+2 ✓
<|6|> answer: 7
```

Q: `Do not solve for $x$; derive $x^3+1/x^3$ from $x+1/x=4$.`

```text
<|0|> given: x+1/x=4, x≠0
<|1|> goal: x³+1/x³
<|2|> rw: (x+1/x)³ = x³+1/x³+3(x+1/x)
<|3|> rw: x³+1/x³ = 4³−3·4
<|4|> eval: 64−12 = 52
<|5|> check: t=2: (2+1/2)³ = 125/8 = 8+1/8+15/2 ✓
<|6|> answer: 52
```

(Both `check:` lines verify the identity itself on independent grounded data t=2 — the honest
version of "check" when the actual x is irrational. 125/8 = 65/8+60/8 verified.)

## Lane redesign

- 12.3: **keep `shifted_product` only** and extend shifts to negative c (goal `(α−c)(β−c)`
  included). `sum_of_squares` duplicates 12.4; `coefficient_comparison` duplicates 12.9 — both
  DIE here.
- 12.4: keep `cubic_sum` + `difference_square` (the `_factored`/`_gap` variants were only
  identity-string cosmetics — fold; identity form can vary freely inside the one lane).
- 12.5: five lanes fold into two (all-real boundary / no-solution boundary) + boundary-position
  sampling. Lane names were sampling strata pretending to be skills.
- 12.6: four lanes fold into one with a near-cancel/large-gap sampling mix; the visible variety
  axis becomes "does the integer denominator cancel the numerator".
- 12.8: six lanes fold into two (square target / cube target); `nonzero_audit`/`construct`
  variants were prose-only differences.
- Magnitude caps everywhere: root/operand pools ≤ |24|, s-pools ≤ |12|, drop ±999/±1000
  borders in 12.1/12.2/12.4/12.7/12.8. Answers stay ≤4 digits per the brief.

## Coverage report

- Duplication (see above): 12.3↔12.4↔12.9↔old-12.16 all sat on symmetric-function evaluation.
  After the redesign each slot is distinct: 12.3 shifted products, 12.4 single-identity power
  sums, 12.9 coefficient expansion, 12.16 CHAINED symmetric reduction (see the 12.9–16 family
  doc, updated exemplar: r⁴+s⁴ via fact-cited two-lemma chain).
- MISSING in 12.x: completing the square as an explicit target (12.1 lane B touches it only as
  a factoring trick); vertex/extremum-of-quadratic never appears in 12.x yet 13.x assumes it
  (13.8 `completed_square_minimum`). Recommend a 12.x substage or fold into 12.1 lane B weight.
- MISSING: cubic Vieta (three-root sum/pairs/product read from coefficients). 12.7 exposes the
  data (its check line now uses it) but no stage asks for it directly. Cheap extension of 12.4.
- 12.2 `shift_substitution` lane: KEEP (only place where substitution CHOICE u=x+shift is
  taught) but the current expr builder emits `(x + 100)^2 - ...` strings whose expansion the
  model never sees — the new grammar version must show the expanded↔shifted equivalence in one
  `rw:` line or sample small shifts only.

## Cert-oracle notes

`_check_stage12_strategy_leaf` (algebra.py:716) dispatches on `prove_leaf:` ids:
`factorization_identity` (:737 — expands `root_multiset` against the given-line polynomial,
REFUTES on mismatch), `substitution_identity` (:765 — u-roots × rewrite polynomial + shift
lift), `vieta_identity` (:807), `symmetric_identity` (:838), plus conjugate/parameter/reciprocal
leaf checkers below. These are REAL C2 verifiers keyed to prove_leaf witness soup.

New surface: all witnesses these oracles need remain machine-readable —
roots appear in `rw: … = (x−5)(x+2)` / `case:` lines, u-roots in `rw: u²−13u+36 = (u−4)(u−9)`,
s/p in `use: vieta(...)` or the question, shift in the goal. Classification: **ORACLE-UPDATE**
for every checker in this family (re-key parsers from `prove_leaf:` params to the structured
`rw:`/`use:`/`eval:` lines; refutation semantics unchanged). No NEW-OP needed — the closed
vocabulary covers all lines above (given/goal/rw/eval/sub/gate/inv/case/use/check/answer).
