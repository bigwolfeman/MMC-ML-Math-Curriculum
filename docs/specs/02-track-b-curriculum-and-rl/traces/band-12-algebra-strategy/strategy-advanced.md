# Trace family: algebra.strategy_advanced (band 12, algebraic strategy 12.1-12.8)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-08, W-B7); the lint result is in §11.

Op lanes: migrated (Spec 03 STYLE §8.5, W-B7, 2026-10-08). Every lane block states `op:` lines; there is no raw lane.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md), [Spec 03](../../../03-tool-program-compiler.md). Contract: [STYLE.md](../STYLE.md). Author: W-B7. Date: 2026-10-08. Measured at `a5a25a8` plus the W-B7 patch, difficulty 1.0, seeds 1-400.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, statement and admission
predicate in this file is checked by `lint_records.py`.

Band 12 repeats the band-7 themes at olympiad strength (hidden factorization,
substitution, Vieta, symmetric values, parameter cases, conjugates, integer
roots, reciprocal identities). The tool is Lean (bands 9-30, STYLE §6.1). Each
op is in `src/olympiad_data/tool_records/ops/lean_algebra.py`; it computes the
value from the question's spans and refuses a guess that disagrees
(`value_disagrees`), then writes the statement and the proof a Mathlib user
writes for the method the question names.

## 1. Substages covered

| id | name | generator | lanes | how it differs from the others |
|---|---|---|---|---|
| 12.1 | Hidden factorization | `hidden_factorization_12_1` | 2 | a monic quadratic; factor by the sum/product ledger or as a difference of squares |
| 12.2 | Substitution choice | `substitution_choice_12_2` | 3 | a biquadratic (u = x²) or a quadratic under a named shift u = x + h |
| 12.3 | Vieta transform | `vieta_transform_12_3` | 1 | (α + p)(β + p) for the roots of a monic quadratic |
| 12.4 | Symmetric expression | `symmetric_expression_12_4` | 2 | x³ + y³ or (x − y)² from x + y and xy |
| 12.5 | Parameter cases | `parameter_cases_12_5` | 2 | the solution for every value of m (none, §8 B-1) |
| 12.6 | Rationalization | `rationalization_conjugates_12_6` | 1 | c / (√a + √b) with no radical in the denominator |
| 12.7 | Root constraints | `polynomial_root_constraints_12_7` | 3 | the integer roots of a monic cubic, or its roots with multiplicity |
| 12.8 | Identity construction | `identity_construction_12_8` | 2 | x² + 1/x² or x³ + 1/x³ from x + 1/x |

The module is `src/olympiad_data/generators/algebra/strategy_advanced.py`.
Each substage registers one generator (`GeneratorRegistry.for_stage`, checked
2026-10-08), so the rows below are every lane the tool path draws (STYLE §6.5).

Coverage (every lane over seeds 1-400):

```coverage
module: algebra/strategy_advanced.py
stages: 12.1 12.2 12.3 12.4 12.5 12.6 12.7 12.8
stage | lane | tool | status | note
12.1 | hidden_factorization | lean | record |
12.1 | hidden_difference_square | lean | record |
12.2 | biquadratic_substitution | lean | record | 15 distinct answers in 149 draws, modal 17/149
12.2 | biquadratic_domain_filter | lean | record | 6 distinct answers in 120 draws, modal 22/120
12.2 | shift_substitution | lean | record |
12.3 | shifted_product | lean | record | modal answer 0 in 42/400 draws (the shift is minus a root: the product is the polynomial at a root)
12.4 | cubic_sum | lean | record |
12.4 | difference_square | lean | record | 12 distinct answers in 191 draws, modal 27/191
12.5 | all_real_boundary | lean | none | the answer is a case split on m (`m≠-3: x=m−3; m=-3: all x`): of the comparator types int, rational, expr, lexpr, set, realset, family and label only `label` reads it, as raw text, and 18 distinct strings in 209 draws are no verdict table, so no Lean hole can be read from the guess; every number of the answer is a question number in 209/209 draws (§8 B-1)
12.5 | no_solution_boundary | lean | none | the same case split (`m≠8: x=(m²+1)/(m−8); m=8: no solution`), only `label` reads it, 113 distinct strings in 191 draws; every number of the answer is a question number in 191/191 draws (§8 B-1)
12.6 | radical_denominator | lean | record | in 37/400 draws c = a − b and the answer is √a − √b; the cancellation is still the derivation
12.7 | integer_roots_monic_cubic | lean | record |
12.7 | factor_theorem_chain | lean | record |
12.7 | root_multiplicity_taxonomy | lean | record |
12.8 | reciprocal_square | lean | record |
12.8 | reciprocal_cube | lean | record |
```

## 2. Tool

`lean` for every record lane. Band 12 is in bands 9-30, where STYLE §6.1 fixes
Lean.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 12.1 --seeds 1`:

```text
===== seed 1  generator 0 hidden_factorization_12_1  lane hidden_factorization  tokens 187  answer '{6,12}'
Solve $x^2-18x+72=0$ by factoring.
<|S|>
<|0|> given: x²−18x+72=0
<|1|> goal: solve x
<|2|> route: factor
<|3|> rw: p+q=18, p·q=72 → p=6, q=12
<|4|> rw: x²−18x+72 = (x−6)(x−12)
<|5|> case: (x−6)=0 → x=6; (x−12)=0 → x=12
<|6|> check: 36−108+72 = 0 ✓; 144−216+72 = 0 ✓
<|7|> answer: {6,12}
<|/S|>
<|A|>
{6,12}
<|/A|>
```

## 4. Instance and IR

```text
facts:     the coefficients of the question's equation or expression (int)
relations: r0 := the method the substage names (a factorization, Vieta, a symmetric identity, a conjugate)
query:     r0 (a set of roots, a value, a pair (double root, simple root))
answer_type: set | int | expr | record
```

## 5. Tool records

Every lane block is a Lean op lane (STYLE §8.5). The statement pins the value
(STYLE §5.4): a set equality or a closed equality pins it directly; a statement
with data and hypotheses (12.3, 12.4, 12.8) gets `u` from a witness the op
computes from the question's numbers (integer roots of t² − s t + p, or
(s − √(s² − 4))/2 for x + 1/x = s), so the statement is never vacuous.

### Substage 12.1

A root set factors the polynomial once (`linear_combination`) and splits the
product with `mul_eq_zero`. The difference-of-squares lane writes the factors
around the shift x + b/2: `(x − 5 − 6) * (x − 5 + 6) = 0`.

```lane
stage: 12.1
lane: hidden_factorization
tool: lean
kind: value
type: set
hole-type: Set ℝ
op: real_root_set(m1)
```

```record
stage: 12.1
lane: hidden_factorization
seed: 1
source: sampler
tool: lean
kind: value
tokens: 205
---
Solve $x^2-18x+72=0$ by factoring.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | x ^ 2 - 18 * x + 72 = 0} = {6, 12} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x - 6) * (x - 12) = 0 := by linear_combination h1
    simp only [mul_eq_zero] at h2
    rcases h2 with h3 | h3
    · left; linarith
    · right; linarith
  · rintro (rfl | rfl) <;> norm_num
<|/tool|>
<|A|>{6,12}<|/A|><|endoftext|>
```

```record
stage: 12.1
lane: hidden_factorization
seed: 361
source: sampler
tool: lean
kind: value
tokens: 216
---
Find all roots of $x^2-23x+132=0$ using the sum/product ledger.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | x ^ 2 - 23 * x + 132 = 0} = {11, 12} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x - 11) * (x - 12) = 0 := by linear_combination h1
    simp only [mul_eq_zero] at h2
    rcases h2 with h3 | h3
    · left; linarith
    · right; linarith
  · rintro (rfl | rfl) <;> norm_num
<|/tool|>
<|A|>{11,12}<|/A|><|endoftext|>
```

```lane
stage: 12.1
lane: hidden_difference_square
tool: lean
kind: value
type: set
hole-type: Set ℝ
op: root_set_by_square(m1)
```

```record
stage: 12.1
lane: hidden_difference_square
seed: 5
source: sampler
tool: lean
kind: value
tokens: 218
---
Solve $x^2-10x-11=0$ by writing it as a difference of squares.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | x ^ 2 - 10 * x - 11 = 0} = {-1, 11} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x - 5 - 6) * (x - 5 + 6) = 0 := by linear_combination h1
    simp only [mul_eq_zero] at h2
    rcases h2 with h3 | h3
    · right; linarith
    · left; linarith
  · rintro (rfl | rfl) <;> norm_num
<|/tool|>
<|A|>{−1,11}<|/A|><|endoftext|>
```

```record
stage: 12.1
lane: hidden_difference_square
seed: 365
source: sampler
tool: lean
kind: value
tokens: 225
---
The expanded form $x^2-22x+120=0$ hides a difference of squares; find all real roots.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | x ^ 2 - 22 * x + 120 = 0} = {10, 12} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x - 11 - 1) * (x - 11 + 1) = 0 := by linear_combination h1
    simp only [mul_eq_zero] at h2
    rcases h2 with h3 | h3
    · right; linarith
    · left; linarith
  · rintro (rfl | rfl) <;> norm_num
<|/tool|>
<|A|>{10,12}<|/A|><|endoftext|>
```

### Substage 12.2

The biquadratic lanes factor into linear factors and, in the domain-filter
lane, a positive-definite factor x² + k that `nlinarith` refutes. The `2` of
the named substitution `u = x²` reaches no statement when the quartic has no
x² term (`x^4-81=0`, 2 draws), so the block names it in `wording:`. The shift
lane writes the factors around the shift the question names, and the op checks
that the shift centres the roots; the shift number (1 to 6 in seeds 1-400)
reaches the proof, not the statement, so the block names 1-6 in `wording:`.

```lane
stage: 12.2
lane: biquadratic_substitution biquadratic_domain_filter
tool: lean
kind: value
type: set
hole-type: Set ℝ
wording: 2
op: search('^Use', q) => real_root_set(m2)
op: real_root_set(m1)
```

```record
stage: 12.2
lane: biquadratic_substitution
seed: 1
source: sampler
tool: lean
kind: value
tokens: 279
---
Use $u=x^2$ to solve $x^4-26x^2+25=0$ (include the domain audit).
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | x ^ 4 - 26 * x ^ 2 + 25 = 0} = {-5, -1, 1, 5} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x + 5) * ((x + 1) * ((x - 1) * (x - 5))) = 0 := by linear_combination h1
    simp only [mul_eq_zero] at h2
    rcases h2 with h3 | h3 | h3 | h3
    · left; linarith
    · right; left; linarith
    · right; right; left; linarith
    · right; right; right; linarith
  · rintro (rfl | rfl | rfl | rfl) <;> norm_num
<|/tool|>
<|A|>{−5,−1,1,5}<|/A|><|endoftext|>
```

```record
stage: 12.2
lane: biquadratic_substitution
seed: 3
source: sampler
tool: lean
kind: value
tokens: 274
---
Solve the equation $x^4-61x^2+900=0$ over the reals.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | x ^ 4 - 61 * x ^ 2 + 900 = 0} = {-6, -5, 5, 6} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x + 6) * ((x + 5) * ((x - 5) * (x - 6))) = 0 := by linear_combination h1
    simp only [mul_eq_zero] at h2
    rcases h2 with h3 | h3 | h3 | h3
    · left; linarith
    · right; left; linarith
    · right; right; left; linarith
    · right; right; right; linarith
  · rintro (rfl | rfl | rfl | rfl) <;> norm_num
<|/tool|>
<|A|>{−6,−5,5,6}<|/A|><|endoftext|>
```

```record
stage: 12.2
lane: biquadratic_substitution
seed: 54
source: sampler
tool: lean
kind: value
tokens: 281
---
Use $u=x^2$ to solve $x^4-52x^2+576=0$ (include the domain audit).
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | x ^ 4 - 52 * x ^ 2 + 576 = 0} = {-6, -4, 4, 6} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x + 6) * ((x + 4) * ((x - 4) * (x - 6))) = 0 := by linear_combination h1
    simp only [mul_eq_zero] at h2
    rcases h2 with h3 | h3 | h3 | h3
    · left; linarith
    · right; left; linarith
    · right; right; left; linarith
    · right; right; right; linarith
  · rintro (rfl | rfl | rfl | rfl) <;> norm_num
<|/tool|>
<|A|>{−6,−4,4,6}<|/A|><|endoftext|>
```

```record
stage: 12.2
lane: biquadratic_domain_filter
seed: 5
source: sampler
tool: lean
kind: value
tokens: 239
---
Find all real roots of $x^4-5x^2-36=0$.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | x ^ 4 - 5 * x ^ 2 - 36 = 0} = {-3, 3} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x + 3) * ((x - 3) * (x ^ 2 + 4)) = 0 := by linear_combination h1
    simp only [mul_eq_zero] at h2
    rcases h2 with h3 | h3 | h3
    · left; linarith
    · right; linarith
    · exfalso; nlinarith [sq_nonneg (2 * x)]
  · rintro (rfl | rfl) <;> norm_num
<|/tool|>
<|A|>{−3,3}<|/A|><|endoftext|>
```

```lane
stage: 12.2
lane: shift_substitution
tool: lean
kind: value
type: set
hole-type: Set ℝ
wording: 1 2 3 4 5 6
op: search('^Solve', q) => root_set_by_shift(m2, m1)
op: root_set_by_shift(m1, m2)
```

```record
stage: 12.2
lane: shift_substitution
seed: 7
source: sampler
tool: lean
kind: value
tokens: 207
---
Complete the square via $u=x-4$ and solve $x^2-8x=0$.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | x ^ 2 - 8 * x = 0} = {0, 8} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x - 4 - 4) * (x - 4 + 4) = 0 := by linear_combination h1
    simp only [mul_eq_zero] at h2
    rcases h2 with h3 | h3
    · right; linarith
    · left; linarith
  · rintro (rfl | rfl) <;> norm_num
<|/tool|>
<|A|>{0,8}<|/A|><|endoftext|>
```

```record
stage: 12.2
lane: shift_substitution
seed: 9
source: sampler
tool: lean
kind: value
tokens: 215
---
Solve $x^2+8x+7=0$ by the shift substitution $u=x+4$.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | x ^ 2 + 8 * x + 7 = 0} = {-7, -1} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x + 4 - 3) * (x + 4 + 3) = 0 := by linear_combination h1
    simp only [mul_eq_zero] at h2
    rcases h2 with h3 | h3
    · right; linarith
    · left; linarith
  · rintro (rfl | rfl) <;> norm_num
<|/tool|>
<|A|>{−7,−1}<|/A|><|endoftext|>
```

```record
stage: 12.2
lane: shift_substitution
seed: 248
source: sampler
tool: lean
kind: value
tokens: 221
---
Complete the square via $u=x+6$ and solve $x^2+12x+20=0$.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | x ^ 2 + 12 * x + 20 = 0} = {-10, -2} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x + 6 - 4) * (x + 6 + 4) = 0 := by linear_combination h1
    simp only [mul_eq_zero] at h2
    rcases h2 with h3 | h3
    · right; linarith
    · left; linarith
  · rintro (rfl | rfl) <;> norm_num
<|/tool|>
<|A|>{−10,−2}<|/A|><|endoftext|>
```

### Substage 12.3

"α, β are the roots of q" is the factorisation `∀ x, q x = (x − α)(x − β)`;
the product (α + p)(β + p) is that identity at x = −p. The `0` of `q = 0`
reaches no statement, so the block names it in `wording:`.

```lane
stage: 12.3
lane: shifted_product
tool: lean
kind: value
type: int
hole-type: ℝ
wording: 0
op: vieta_shifted_product(m2, m3)
```

```record
stage: 12.3
lane: shifted_product
seed: 1
source: sampler
tool: lean
kind: value
tokens: 131
---
Let $\alpha,\beta$ be the roots of $x^2+12x+35=0$. Find $(α-1)(β-1)$.
<|tool|>lean
import Mathlib
theorem t (α β : ℝ) (h1 : ∀ x : ℝ, x ^ 2 + 12 * x + 35 = (x - α) * (x - β)) : (α - 1) * (β - 1) = 48 := by
  linear_combination -h1 1
<|/tool|>
<|A|>48<|/A|><|endoftext|>
```

```record
stage: 12.3
lane: shifted_product
seed: 92
source: sampler
tool: lean
kind: value
tokens: 133
---
For the roots $\alpha,\beta$ of $x^2-11x+28=0$, evaluate $(α+5)(β+5)$.
<|tool|>lean
import Mathlib
theorem t (α β : ℝ) (h1 : ∀ x : ℝ, x ^ 2 - 11 * x + 28 = (x - α) * (x - β)) : (α + 5) * (β + 5) = 108 := by
  linear_combination -h1 (-5)
<|/tool|>
<|A|>108<|/A|><|endoftext|>
```

### Substage 12.4

```lane
stage: 12.4
lane: cubic_sum difference_square
tool: lean
kind: value
type: int
hole-type: ℝ
op: symmetric_from_sum_product(m1, m2, m3)
```

```record
stage: 12.4
lane: cubic_sum
seed: 1
source: sampler
tool: lean
kind: value
tokens: 143
---
If $x+y=-2$, $xy=-15$, find $x^3+y^3$.
<|tool|>lean
import Mathlib
theorem t (x y : ℝ) (h1 : x + y = -2) (h2 : x * y = -15) : x ^ 3 + y ^ 3 = -98 := by
  rw [show x ^ 3 + y ^ 3 = (x + y) ^ 3 - 3 * (x + y) * (x * y) by ring, h1, h2]
  norm_num
<|/tool|>
<|A|>−98<|/A|><|endoftext|>
```

```record
stage: 12.4
lane: cubic_sum
seed: 363
source: sampler
tool: lean
kind: value
tokens: 146
---
Given $x+y=-4$ and $xy=-12$, evaluate $x^3+y^3$.
<|tool|>lean
import Mathlib
theorem t (x y : ℝ) (h1 : x + y = -4) (h2 : x * y = -12) : x ^ 3 + y ^ 3 = -208 := by
  rw [show x ^ 3 + y ^ 3 = (x + y) ^ 3 - 3 * (x + y) * (x * y) by ring, h1, h2]
  norm_num
<|/tool|>
<|A|>−208<|/A|><|endoftext|>
```

```record
stage: 12.4
lane: difference_square
seed: 5
source: sampler
tool: lean
kind: value
tokens: 131
---
For $x+y=4$ and $xy=-5$, compute $(x-y)^2$.
<|tool|>lean
import Mathlib
theorem t (x y : ℝ) (h1 : x + y = 4) (h2 : x * y = -5) : (x - y) ^ 2 = 36 := by
  rw [show (x - y) ^ 2 = (x + y) ^ 2 - 4 * (x * y) by ring, h1, h2]
  norm_num
<|/tool|>
<|A|>36<|/A|><|endoftext|>
```

### Substage 12.6

```lane
stage: 12.6
lane: radical_denominator
tool: lean
kind: value
type: expr
hole-type: ℝ
op: rationalize_conjugate(m1)
```

```record
stage: 12.6
lane: radical_denominator
seed: 1
source: sampler
tool: lean
kind: value
tokens: 162
---
Simplify $\frac{8}{\sqrt{5}+\sqrt{3}}$ by multiplying by the conjugate.
<|tool|>lean
import Mathlib
theorem t : 8 / (√5 + √3) = -4 * √3 + 4 * √5 := by
  have h1 : √5 ^ 2 = 5 := Real.sq_sqrt (by norm_num)
  have h2 : √3 ^ 2 = 3 := Real.sq_sqrt (by norm_num)
  rw [div_eq_iff (by positivity)]
  linear_combination -4 * h1 + 4 * h2
<|/tool|>
<|A|>4(√5−√3)<|/A|><|endoftext|>
```

```record
stage: 12.6
lane: radical_denominator
seed: 290
source: sampler
tool: lean
kind: value
tokens: 195
---
Rewrite $\frac{11}{\sqrt{15}+\sqrt{10}}$ with no radical in the denominator.
<|tool|>lean
import Mathlib
theorem t : 11 / (√15 + √10) = -11 * √10 / 5 + 11 * √15 / 5 := by
  have h1 : √15 ^ 2 = 15 := Real.sq_sqrt (by norm_num)
  have h2 : √10 ^ 2 = 10 := Real.sq_sqrt (by norm_num)
  rw [div_eq_iff (by positivity)]
  linear_combination -11 / 5 * h1 + 11 / 5 * h2
<|/tool|>
<|A|>11(√15−√10)/5<|/A|><|endoftext|>
```

### Substage 12.7

`declare: functions=P` reads `P(x) = p` as a definition. The integer-root
lanes state the set over ℤ; the multiplicity lane states the multiset of roots,
`P.roots = {r, r, s}`, and its `u` decides which of the two roots is the double
one from the multiset equality.

```lane
stage: 12.7
lane: integer_roots_monic_cubic factor_theorem_chain
tool: lean
kind: value
type: set
hole-type: Set ℤ
declare: functions=P
op: integer_root_set(m1)
```

```record
stage: 12.7
lane: integer_roots_monic_cubic
seed: 1
source: sampler
tool: lean
kind: value
tokens: 244
---
Find all integer roots of $P(x)=x^3-21x-20$ using one certified divisor at a time.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | x ^ 3 - 21 * x - 20 = 0} = {-4, -1, 5} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x + 4) * ((x + 1) * (x - 5)) = 0 := by linear_combination h1
    simp only [mul_eq_zero] at h2
    rcases h2 with h3 | h3 | h3
    · left; linarith
    · right; left; linarith
    · right; right; linarith
  · rintro (rfl | rfl | rfl) <;> norm_num
<|/tool|>
<|A|>{−4,−1,5}<|/A|><|endoftext|>
```

```record
stage: 12.7
lane: factor_theorem_chain
seed: 5
source: sampler
tool: lean
kind: value
tokens: 241
---
For $P(x)=x^3+5x^2-x-5$, determine its integer roots.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | x ^ 3 + 5 * x ^ 2 - x - 5 = 0} = {-5, -1, 1} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x + 5) * ((x + 1) * (x - 1)) = 0 := by linear_combination h1
    simp only [mul_eq_zero] at h2
    rcases h2 with h3 | h3 | h3
    · left; linarith
    · right; left; linarith
    · right; right; linarith
  · rintro (rfl | rfl | rfl) <;> norm_num
<|/tool|>
<|A|>{−5,−1,1}<|/A|><|endoftext|>
```

```record
stage: 12.7
lane: factor_theorem_chain
seed: 42
source: sampler
tool: lean
kind: value
tokens: 260
---
Find all integer roots of $P(x)=x^3+10x^2+29x+20$ using one certified divisor at a time.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | x ^ 3 + 10 * x ^ 2 + 29 * x + 20 = 0} = {-5, -4, -1} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x + 5) * ((x + 4) * (x + 1)) = 0 := by linear_combination h1
    simp only [mul_eq_zero] at h2
    rcases h2 with h3 | h3 | h3
    · left; linarith
    · right; left; linarith
    · right; right; linarith
  · rintro (rfl | rfl | rfl) <;> norm_num
<|/tool|>
<|A|>{−5,−4,−1}<|/A|><|endoftext|>
```

```lane
stage: 12.7
lane: root_multiplicity_taxonomy
tool: lean
kind: value
type: record
read: $0 multiplicity 2; $1 multiplicity 1 => ($0, $1)
hole-type: ℤ ; ℤ
declare: functions=P
op: root_multiplicities(m1)
```

```record
stage: 12.7
lane: root_multiplicity_taxonomy
seed: 7
source: sampler
tool: lean
kind: value
tokens: 208
---
Classify the integer roots and multiplicities of $P(x)=x^3+3x^2-4$.
<|tool|>lean
import Mathlib
theorem t : (Polynomial.X ^ 3 + 3 * Polynomial.X ^ 2 - 4 : Polynomial ℤ).roots = {-2, -2, 1} := by
  have h1 : (Polynomial.X ^ 3 + 3 * Polynomial.X ^ 2 - 4 : Polynomial ℤ) = (({-2, -2, 1} : Multiset ℤ).map fun (a : ℤ) => Polynomial.X - Polynomial.C a).prod := by
    simp
    ring
  rw [h1, Polynomial.roots_multiset_prod_X_sub_C]
<|/tool|>
<|A|>−2 multiplicity 2; 1 multiplicity 1<|/A|><|endoftext|>
```

```record
stage: 12.7
lane: root_multiplicity_taxonomy
seed: 124
source: sampler
tool: lean
kind: value
tokens: 236
---
Classify the integer roots and multiplicities of $P(x)=x^3+10x^2+32x+32$.
<|tool|>lean
import Mathlib
theorem t : (Polynomial.X ^ 3 + 10 * Polynomial.X ^ 2 + 32 * Polynomial.X + 32 : Polynomial ℤ).roots = {-4, -4, -2} := by
  have h1 : (Polynomial.X ^ 3 + 10 * Polynomial.X ^ 2 + 32 * Polynomial.X + 32 : Polynomial ℤ) = (({-4, -4, -2} : Multiset ℤ).map fun (a : ℤ) => Polynomial.X - Polynomial.C a).prod := by
    simp
    ring
  rw [h1, Polynomial.roots_multiset_prod_X_sub_C]
<|/tool|>
<|A|>−4 multiplicity 2; −2 multiplicity 1<|/A|><|endoftext|>
```

### Substage 12.8

A question that states x ≠ 0 has it as a hypothesis; a question that does not
derives it from x + 1/x = s (s ≠ 0) before `field_simp`.

```lane
stage: 12.8
lane: reciprocal_square reciprocal_cube
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^Do not solve', q) => reciprocal_power(m3, m2)
op: reciprocal_power_ne(m1, m2, m3)
```

```record
stage: 12.8
lane: reciprocal_square
seed: 1
source: sampler
tool: lean
kind: value
tokens: 154
---
Given $x+1/x=49$ and $x\ne 0$, evaluate $x^2+1/x^2$.
<|tool|>lean
import Mathlib
theorem t (x : ℝ) (h1 : x + 1 / x = 49) (h2 : x ≠ 0) : x ^ 2 + 1 / x ^ 2 = 2399 := by
  rw [show x ^ 2 + 1 / x ^ 2 = (x + 1 / x) ^ 2 - 2 by field_simp; ring, h1]
  norm_num
<|/tool|>
<|A|>2,399<|/A|><|endoftext|>
```

```record
stage: 12.8
lane: reciprocal_cube
seed: 5
source: sampler
tool: lean
kind: value
tokens: 182
---
Do not solve for $x$; derive $x^3+1/x^3$ from $x+1/x=93$.
<|tool|>lean
import Mathlib
theorem t (x : ℝ) (h1 : x + 1 / x = 93) : x ^ 3 + 1 / x ^ 3 = 804078 := by
  have h2 : x ≠ 0 := by
    rintro rfl
    norm_num at h1
  rw [show x ^ 3 + 1 / x ^ 3 = (x + 1 / x) ^ 3 - 3 * (x + 1 / x) by field_simp; ring, h1]
  norm_num
<|/tool|>
<|A|>804,078<|/A|><|endoftext|>
```

```record
stage: 12.8
lane: reciprocal_cube
seed: 7
source: sampler
tool: lean
kind: value
tokens: 183
---
Do not solve for $x$; derive $x^3+1/x^3$ from $x+1/x=-61$.
<|tool|>lean
import Mathlib
theorem t (x : ℝ) (h1 : x + 1 / x = -61) : x ^ 3 + 1 / x ^ 3 = -226798 := by
  have h2 : x ≠ 0 := by
    rintro rfl
    norm_num at h1
  rw [show x ^ 3 + 1 / x ^ 3 = (x + 1 / x) ^ 3 - 3 * (x + 1 / x) by field_simp; ring, h1]
  norm_num
<|/tool|>
<|A|>−226,798<|/A|><|endoftext|>
```

## 6. Contract check

The question names the method and gives every coefficient; the op line fixes
the statement and the proof shape from the question's spans. The answer is
computed: the largest modal share of an admitted lane over seeds 1-400 is 12.2
`biquadratic_domain_filter`, 22/120 (18%, 6 distinct answers), and 12.3, where
0 is the answer in 42/400 draws because the generator often shifts by minus a
root. Neither answer is in the question.

## 7. Phrase classes

The production bank of STYLE §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | 12.5: give the case split a typed form a comparator can read (a `cases` type, the W-B7 needs item `ignored/spec03/w-b7/needs/cases-comparator.md`), and draw a boundary value that is not a question number. | only `label` reads the answers; every answer number is a question number in 209/209 and 191/191 draws | blocks |
| B-2 | 12.3: write the roots as `$α,β$` (the glyphs the target uses), not `$\alpha,\beta$`; the transcriber reads no span for the LaTeX commands. | 400/400 draws, seed 1 `Let $\alpha,\beta$ be the roots of …. Find $(α-1)(β-1)$` | does not block |

## 9. Conventions

- A root set is `{x : T | p = 0} = {…}` with the carrier the question names
  (ℝ for "solve" and "real roots", ℤ for "integer roots"); the set literal is
  ascending (`lane_spec.lean_literal`).
- The factors of a root set are monic linear factors in ascending root order,
  right-nested, so `mul_eq_zero` gives the cases in the order of the set
  literal; a definite quadratic factor comes last.

## 10. Open questions for the maintainer

None.

## 11. Not verified

- The lint and admission results are in the W-B7 report (`ignored/spec03/w-b7/`); this file records the statuses.
- The `wording:` lines of 12.2 and 12.3 excuse a number from statement grounding; the shift number of 12.2 is checked by the op (it must centre the roots), the `0` of 12.3 is the right side of `q = 0`.
