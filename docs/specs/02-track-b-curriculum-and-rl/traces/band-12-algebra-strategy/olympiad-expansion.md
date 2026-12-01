# Trace family: algebra.olympiad_expansion, band 12 (12.9-12.16)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-08, W-B7); the lint result is in §11.

Op lanes: migrated (Spec 03 STYLE §8.5, W-B7, 2026-10-08). Every lane block states `op:` lines; there is no raw lane.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md), [Spec 03](../../../03-tool-program-compiler.md). Contract: [STYLE.md](../STYLE.md). Author: W-B7. Date: 2026-10-08. Measured at `a5a25a8` plus the W-B7 patch, difficulty 1.0, seeds 1-400.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, statement and admission
predicate in this file is checked by `lint_records.py`.

The eight band-12 expansion stages each draw four lanes (`edge`, `core`,
`precondition`, `alternate`) of one question family; the lanes share their
templates, so each stage has one lane block. The tool is Lean (bands 9-30,
STYLE §6.1); the ops are in `src/olympiad_data/tool_records/ops/lean_algebra.py`
(shared with [strategy-advanced.md](strategy-advanced.md)). Each op computes
the value or the verdict from the question and refuses a guess that disagrees.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 12.9 | Coefficient comparison | `coefficient_comparison_12_9` | A + B + C of an identity (x + 1)(a x + b) + c = A x² + B x + C |
| 12.10 | Polynomial remainder | `polynomial_remainder_chain_12_10` | the remainder of a quadratic on division by x ± r |
| 12.11 | Root taxonomy | `root_taxonomy_degeneracy_12_11` | how many real roots a quadratic has (a verdict) |
| 12.12 | Complex root structure | `complex_root_structure_12_12` | a coefficient or a value of the monic real quadratic with a given complex root |
| 12.13 | Recurrence algebra | `recurrence_algebra_12_13` | u_N of an arithmetic recurrence |
| 12.14 | Parameter loci | `parameter_loci_12_14` | the parameter m that makes t = r a root |
| 12.15 | Algebraic invariants | `algebraic_invariants_12_15` | the fewest ±2 moves from a to b |
| 12.16 | Multi-lemma chain | `multi_lemma_algebra_chain_12_16` | r⁴ + s⁴ from r + s and rs |

The module is `src/olympiad_data/generators/algebra/olympiad_expansion.py`,
which also registers stages of bands 13, 14 and 22 (their own family files);
the coverage block lists the band-12 stages. Each of 12.9-12.16 registers one
generator (`GeneratorRegistry.for_stage`, checked 2026-10-08), so the rows
below are every lane the tool path draws (STYLE §6.5).

Coverage (every lane over seeds 1-400):

```coverage
module: algebra/olympiad_expansion.py
stages: 12.9 12.10 12.11 12.12 12.13 12.14 12.15 12.16
stage | lane | tool | status | note
12.9 | edge | lean | record | degenerate: the second factor vanishes at x = 1 (`(-5x+5)`), so A + B + C is the written constant, 20/400 of the stage (§8 B-5)
12.9 | core | lean | record | degenerate: the second factor vanishes at x = 1 (`(-5x+5)`), so A + B + C is the written constant, 20/400 of the stage (§8 B-5)
12.9 | precondition | lean | record | degenerate: the second factor vanishes at x = 1 (`(-5x+5)`), so A + B + C is the written constant, 20/400 of the stage (§8 B-5)
12.9 | alternate | lean | record | degenerate: the second factor vanishes at x = 1 (`(-5x+5)`), so A + B + C is the written constant, 20/400 of the stage (§8 B-5)
12.10 | edge | lean | record | excluded: a b = 1 coefficient written with no sign (`3x²x-8`), 18/400 of the stage (§8 B-1)
12.10 | core | lean | record | excluded: `3x²x-8` (§8 B-1)
12.10 | precondition | lean | record | excluded: `3x²x-8` (§8 B-1)
12.10 | alternate | lean | record | excluded: `3x²x-8` (§8 B-1)
12.11 | edge | lean | record | excluded: the a = 0 templates, whose wording decides `linear` (86/86 draws of the stage), and `3x²x` (13/400) (§8 B-2)
12.11 | core | lean | record | excluded: the a = 0 templates and `3x²x` (§8 B-2)
12.11 | precondition | lean | record | excluded: the a = 0 templates and `3x²x` (§8 B-2)
12.11 | alternate | lean | record | excluded: the a = 0 templates and `3x²x` (§8 B-2)
12.12 | edge | lean | record |
12.12 | core | lean | record |
12.12 | precondition | lean | record |
12.12 | alternate | lean | record |
12.13 | edge | lean | record |
12.13 | core | lean | record |
12.13 | precondition | lean | record |
12.13 | alternate | lean | record |
12.14 | edge | lean | record |
12.14 | core | lean | record |
12.14 | precondition | lean | record |
12.14 | alternate | lean | record |
12.15 | edge | lean | record | excluded: the "or state blocked" templates, which appear only on blocked draws (61/61 of the stage) (§8 B-3)
12.15 | core | lean | record | excluded: the "blocked" templates (§8 B-3)
12.15 | precondition | lean | record | excluded: the "blocked" templates (§8 B-3)
12.15 | alternate | lean | record | excluded: the "blocked" templates (§8 B-3)
12.16 | edge | lean | record |
12.16 | core | lean | record |
12.16 | precondition | lean | record |
12.16 | alternate | lean | record |
```

## 2. Tool

`lean` for every lane. Band 12 is in bands 9-30, where STYLE §6.1 fixes Lean.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 12.14 --seeds 1`:

```text
===== seed 1  generator 0 parameter_loci_12_14  lane edge  tokens 166  answer '177'
Find $m$ so that $-7t^2+m-2=0$ is satisfied by $t=-5$.
<|S|>
<|0|> given: −7t²+m−2=0, root t=−5
<|1|> goal: m
<|2|> route: substitute_root
<|3|> sub: t=−5 → −7·(−5)²+m−2=0
<|4|> rw: −175+m−2=0 → m−177=0
<|5|> rw: m = 177
<|6|> check: −7·25+177−2 = −175+175 = 0 ✓
<|7|> answer: 177
<|/S|>
<|A|>
177
<|/A|>
```

## 4. Instance and IR

```text
facts:     the coefficients, the root, the start and target, the recurrence data (int)
relations: r0 := the identity at x = 1, the remainder theorem, the discriminant, the conjugate pair, the closed form, the substitution, the move count
query:     r0 (an integer, or the verdict two_real | repeated | no_real)
answer_type: int | label
```

## 5. Tool records

A statement with data and hypotheses (12.9, 12.12, 12.13, 12.16) gets `u` from
a witness the op computes (the expansion's coefficients, the conjugate pair's
b and c, the closed form, the integer roots of t² − s t + p), so it is never
vacuous (STYLE §5.4).

### Substage 12.9

The identity at x = 1 gives A + B + C in one step, `linear_combination -h1 1`. A draw whose second factor
vanishes at x = 1 answers the written constant, so it is degenerate (§8 B-5).

```lane
stage: 12.9
lane: edge core precondition alternate
tool: lean
kind: value
type: int
hole-type: ℝ
degenerate: search('\\(-(\\d+)x\\+\\1\\)', q)
op: coefficient_sum(m1, m2)
```

```record
stage: 12.9
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 130
---
Expand $(x+1)(-7x+6)-9=Ax^2+Bx+C$ and find $A+B+C$.
<|tool|>lean
import Mathlib
theorem t (A B C : ℝ) (h1 : ∀ x : ℝ, (x + 1) * (-7 * x + 6) - 9 = A * x ^ 2 + B * x + C) : A + B + C = -11 := by
  linear_combination -h1 1
<|/tool|>
<|A|>−11<|/A|><|endoftext|>
```

```record
stage: 12.9
lane: edge
seed: 15
source: sampler
tool: lean
kind: value
tokens: 133
---
In the identity $(x+1)(-9x+10)+11=Ax^2+Bx+C$, compute $A+B+C$.
<|tool|>lean
import Mathlib
theorem t (A B C : ℝ) (h1 : ∀ x : ℝ, (x + 1) * (-9 * x + 10) + 11 = A * x ^ 2 + B * x + C) : A + B + C = 13 := by
  linear_combination -h1 1
<|/tool|>
<|A|>13<|/A|><|endoftext|>
```

```record
stage: 12.9
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 128
---
In the identity $(x+1)(-7x+3)-1=Ax^2+Bx+C$, compute $A+B+C$.
<|tool|>lean
import Mathlib
theorem t (A B C : ℝ) (h1 : ∀ x : ℝ, (x + 1) * (-7 * x + 3) - 1 = A * x ^ 2 + B * x + C) : A + B + C = -9 := by
  linear_combination -h1 1
<|/tool|>
<|A|>−9<|/A|><|endoftext|>
```

```record
stage: 12.9
lane: precondition
seed: 5
source: sampler
tool: lean
kind: value
tokens: 130
---
In the identity $(x+1)(3x+12)+4=Ax^2+Bx+C$, compute $A+B+C$.
<|tool|>lean
import Mathlib
theorem t (A B C : ℝ) (h1 : ∀ x : ℝ, (x + 1) * (3 * x + 12) + 4 = A * x ^ 2 + B * x + C) : A + B + C = 34 := by
  linear_combination -h1 1
<|/tool|>
<|A|>34<|/A|><|endoftext|>
```

```record
stage: 12.9
lane: alternate
seed: 9
source: sampler
tool: lean
kind: value
tokens: 128
---
In the identity $(x+1)(3x+6)-8=Ax^2+Bx+C$, compute $A+B+C$.
<|tool|>lean
import Mathlib
theorem t (A B C : ℝ) (h1 : ∀ x : ℝ, (x + 1) * (3 * x + 6) - 8 = A * x ^ 2 + B * x + C) : A + B + C = 10 := by
  linear_combination -h1 1
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

### Substage 12.10

The remainder theorem in Mathlib, `Polynomial.modByMonic_X_sub_C_eq_C_eval`;
a divisor x + r is first written x − C(−r).

```lane
stage: 12.10
lane: edge core precondition alternate
tool: lean
kind: value
type: int
hole-type: ℤ
declare: functions=P
exclude: search('²[a-z]', q)
op: search('^Let', q) => remainder_by_linear(m1, m3)
op: remainder_by_linear(m1, m2)
```

```record
stage: 12.10
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 135
---
What is the remainder of $-7x²-4x-9$ divided by $x-2$?
<|tool|>lean
import Mathlib
theorem t : Polynomial.modByMonic (-7 * Polynomial.X ^ 2 - 4 * Polynomial.X - 9 : Polynomial ℤ) (Polynomial.X - Polynomial.C 2) = Polynomial.C (-45) := by
  rw [Polynomial.modByMonic_X_sub_C_eq_C_eval]
  norm_num
<|/tool|>
<|A|>−45<|/A|><|endoftext|>
```

```record
stage: 12.10
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 188
---
Divide $P(x)=-7x²-10x-1$ by $x+4$ and give the remainder.
<|tool|>lean
import Mathlib
theorem t : Polynomial.modByMonic (-7 * Polynomial.X ^ 2 - 10 * Polynomial.X - 1 : Polynomial ℤ) (Polynomial.X + Polynomial.C 4) = Polynomial.C (-73) := by
  rw [show (Polynomial.X + Polynomial.C 4 : Polynomial ℤ) = Polynomial.X - Polynomial.C (-4) by rw [Polynomial.C_neg]; ring, Polynomial.modByMonic_X_sub_C_eq_C_eval]
  norm_num
<|/tool|>
<|A|>−73<|/A|><|endoftext|>
```

```record
stage: 12.10
lane: core
seed: 6
source: sampler
tool: lean
kind: value
tokens: 192
---
Let $P(x)=7x²+12x-4$. Find the remainder when $P(x)$ is divided by $x+6$.
<|tool|>lean
import Mathlib
theorem t : Polynomial.modByMonic (7 * Polynomial.X ^ 2 + 12 * Polynomial.X - 4 : Polynomial ℤ) (Polynomial.X + Polynomial.C 6) = Polynomial.C 176 := by
  rw [show (Polynomial.X + Polynomial.C 6 : Polynomial ℤ) = Polynomial.X - Polynomial.C (-6) by rw [Polynomial.C_neg]; ring, Polynomial.modByMonic_X_sub_C_eq_C_eval]
  norm_num
<|/tool|>
<|A|>176<|/A|><|endoftext|>
```

```record
stage: 12.10
lane: core
seed: 200
source: sampler
tool: lean
kind: value
tokens: 197
---
Let $P(x)=-3x²+11x+10$. Find the remainder when $P(x)$ is divided by $x+6$.
<|tool|>lean
import Mathlib
theorem t : Polynomial.modByMonic (-3 * Polynomial.X ^ 2 + 11 * Polynomial.X + 10 : Polynomial ℤ) (Polynomial.X + Polynomial.C 6) = Polynomial.C (-164) := by
  rw [show (Polynomial.X + Polynomial.C 6 : Polynomial ℤ) = Polynomial.X - Polynomial.C (-6) by rw [Polynomial.C_neg]; ring, Polynomial.modByMonic_X_sub_C_eq_C_eval]
  norm_num
<|/tool|>
<|A|>−164<|/A|><|endoftext|>
```

```record
stage: 12.10
lane: precondition
seed: 5
source: sampler
tool: lean
kind: value
tokens: 142
---
Divide $P(x)=3x²+10x+11$ by $x-5$ and give the remainder.
<|tool|>lean
import Mathlib
theorem t : Polynomial.modByMonic (3 * Polynomial.X ^ 2 + 10 * Polynomial.X + 11 : Polynomial ℤ) (Polynomial.X - Polynomial.C 5) = Polynomial.C 136 := by
  rw [Polynomial.modByMonic_X_sub_C_eq_C_eval]
  norm_num
<|/tool|>
<|A|>136<|/A|><|endoftext|>
```

```record
stage: 12.10
lane: alternate
seed: 9
source: sampler
tool: lean
kind: value
tokens: 183
---
Divide $P(x)=3x²-4x-8$ by $x+4$ and give the remainder.
<|tool|>lean
import Mathlib
theorem t : Polynomial.modByMonic (3 * Polynomial.X ^ 2 - 4 * Polynomial.X - 8 : Polynomial ℤ) (Polynomial.X + Polynomial.C 4) = Polynomial.C 56 := by
  rw [show (Polynomial.X + Polynomial.C 4 : Polynomial ℤ) = Polynomial.X - Polynomial.C (-4) by rw [Polynomial.C_neg]; ring, Polynomial.modByMonic_X_sub_C_eq_C_eval]
  norm_num
<|/tool|>
<|A|>56<|/A|><|endoftext|>
```

### Substage 12.11

A verdict op lane: the op decides the outcome from the discriminant and
refuses a guess that names another (`verdict_disagrees`); each record refutes
the two other outcomes beside `t`.

```lane
stage: 12.11
lane: edge core precondition alternate
tool: lean
kind: verdict
type: two_real => label
type: repeated => label
type: no_real => label
exclude: search('a=0', q)
exclude: search('²[a-z]', q)
op: quadratic_root_type(m1)
```

```record
stage: 12.11
lane: edge
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 138
---
How many real roots does $2x²-1x-6=0$ have (two_real / repeated / no_real / linear)?
<|tool|>lean
import Mathlib
theorem t : ∃ x y : ℝ, x ≠ y ∧ 2 * x ^ 2 - 1 * x - 6 = 0 ∧ 2 * y ^ 2 - 1 * y - 6 = 0 := by
  refine ⟨2, -3 / 2, by norm_num, by norm_num, by norm_num⟩
<|/tool|>
<|A|>two_real<|/A|><|endoftext|>
```

```record
stage: 12.11
lane: edge
seed: 4
source: sampler
tool: lean
kind: verdict
tokens: 173
---
Classify the roots of $-2x²+8x-8=0$ (two_real / repeated / no_real / linear).
<|tool|>lean
import Mathlib
theorem t : ∃! x : ℝ, -2 * x ^ 2 + 8 * x - 8 = 0 := by
  refine ⟨2, by norm_num, fun (y : ℝ) h1 => ?_⟩
  have h2 : (y - 2) ^ 2 = 0 := by linear_combination -1 / 2 * h1
  have h3 : y - 2 = 0 := pow_eq_zero_iff two_ne_zero |>.1 h2
  linarith
<|/tool|>
<|A|>repeated<|/A|><|endoftext|>
```

```record
stage: 12.11
lane: edge
seed: 324
source: sampler
tool: lean
kind: verdict
tokens: 248
---
How many real roots does $-3x²-7x+8=0$ have (two_real / repeated / no_real / linear)?
<|tool|>lean
import Mathlib
theorem t : ∃ x y : ℝ, x ≠ y ∧ -3 * x ^ 2 - 7 * x + 8 = 0 ∧ -3 * y ^ 2 - 7 * y + 8 = 0 := by
  have h1 : √145 ^ 2 = 145 := Real.sq_sqrt (by norm_num)
  have h2 : 0 < √145 := Real.sqrt_pos.2 (by norm_num)
  refine ⟨-7 / 6 + √145 / 6, -7 / 6 - √145 / 6, ?_, ?_, ?_⟩
  · intro h3
    linarith
  · linear_combination -1 / 12 * h1
  · linear_combination -1 / 12 * h1
<|/tool|>
<|A|>two_real<|/A|><|endoftext|>
```

```record
stage: 12.11
lane: core
seed: 6
source: sampler
tool: lean
kind: verdict
tokens: 247
---
Classify the roots of $5x²-8x-9=0$ (two_real / repeated / no_real / linear).
<|tool|>lean
import Mathlib
theorem t : ∃ x y : ℝ, x ≠ y ∧ 5 * x ^ 2 - 8 * x - 9 = 0 ∧ 5 * y ^ 2 - 8 * y - 9 = 0 := by
  have h1 : √244 ^ 2 = 244 := Real.sq_sqrt (by norm_num)
  have h2 : 0 < √244 := Real.sqrt_pos.2 (by norm_num)
  refine ⟨4 / 5 + √244 / 10, 4 / 5 - √244 / 10, ?_, ?_, ?_⟩
  · intro h3
    linarith
  · linear_combination 1 / 20 * h1
  · linear_combination 1 / 20 * h1
<|/tool|>
<|A|>two_real<|/A|><|endoftext|>
```

```record
stage: 12.11
lane: precondition
seed: 5
source: sampler
tool: lean
kind: verdict
tokens: 247
---
Classify the roots of $-4x²-9x+5=0$ (two_real / repeated / no_real / linear).
<|tool|>lean
import Mathlib
theorem t : ∃ x y : ℝ, x ≠ y ∧ -4 * x ^ 2 - 9 * x + 5 = 0 ∧ -4 * y ^ 2 - 9 * y + 5 = 0 := by
  have h1 : √161 ^ 2 = 161 := Real.sq_sqrt (by norm_num)
  have h2 : 0 < √161 := Real.sqrt_pos.2 (by norm_num)
  refine ⟨-9 / 8 + √161 / 8, -9 / 8 - √161 / 8, ?_, ?_, ?_⟩
  · intro h3
    linarith
  · linear_combination -1 / 16 * h1
  · linear_combination -1 / 16 * h1
<|/tool|>
<|A|>two_real<|/A|><|endoftext|>
```

```record
stage: 12.11
lane: precondition
seed: 7
source: sampler
tool: lean
kind: verdict
tokens: 120
---
Determine the root type of $-2x²+2x-1=0$.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℝ, -2 * x ^ 2 + 2 * x - 1 ≠ 0 := by
  intro x h1
  have h2 : (-4 * x + 2) ^ 2 = -4 := by linear_combination -8 * h1
  linarith [sq_nonneg (-4 * x + 2)]
<|/tool|>
<|A|>no_real<|/A|><|endoftext|>
```

```record
stage: 12.11
lane: alternate
seed: 9
source: sampler
tool: lean
kind: verdict
tokens: 234
---
Determine the root type of $5x²-5x-4=0$.
<|tool|>lean
import Mathlib
theorem t : ∃ x y : ℝ, x ≠ y ∧ 5 * x ^ 2 - 5 * x - 4 = 0 ∧ 5 * y ^ 2 - 5 * y - 4 = 0 := by
  have h1 : √105 ^ 2 = 105 := Real.sq_sqrt (by norm_num)
  have h2 : 0 < √105 := Real.sqrt_pos.2 (by norm_num)
  refine ⟨1 / 2 + √105 / 10, 1 / 2 - √105 / 10, ?_, ?_, ?_⟩
  · intro h3
    linarith
  · linear_combination 1 / 20 * h1
  · linear_combination 1 / 20 * h1
<|/tool|>
<|A|>two_real<|/A|><|endoftext|>
```

### Substage 12.12

```lane
stage: 12.12
lane: edge core precondition alternate
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('\\$P\\$.*linear', q) => conjugate_linear_coefficient(m2)
op: search('linear', q) => conjugate_linear_coefficient(m1)
op: search('\\$P\\$.*constant', q) => conjugate_constant_coefficient(m2)
op: search('constant', q) => conjugate_constant_coefficient(m1)
op: search('\\$P\\$', q) => conjugate_value_at(m2, n3)
op: conjugate_value_at(m1, n3)
```

```record
stage: 12.12
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 120
---
A monic quadratic with real coefficients has root $z=7+2i$. Find its linear coefficient.
<|tool|>lean
import Mathlib
theorem t (b c : ℝ) (h1 : (7 + 2 * Complex.I) ^ 2 + b * (7 + 2 * Complex.I) + c = 0) : b = -14 := by
  have h2 := congrArg Complex.im h1
  simp [sq] at h2
  linarith
<|/tool|>
<|A|>−14<|/A|><|endoftext|>
```

```record
stage: 12.12
lane: edge
seed: 3
source: sampler
tool: lean
kind: value
tokens: 137
---
The monic real quadratic $P$ has root $z=7+9i$. Compute its constant coefficient.
<|tool|>lean
import Mathlib
theorem t (b c : ℝ) (h1 : (7 + 9 * Complex.I) ^ 2 + b * (7 + 9 * Complex.I) + c = 0) : c = 130 := by
  have h2 := congrArg Complex.re h1
  have h3 := congrArg Complex.im h1
  simp [sq] at h2 h3
  linarith
<|/tool|>
<|A|>130<|/A|><|endoftext|>
```

```record
stage: 12.12
lane: edge
seed: 4
source: sampler
tool: lean
kind: value
tokens: 152
---
The monic real quadratic $P$ has root $z=-3+2i$. Compute its value P(1).
<|tool|>lean
import Mathlib
theorem t (b c : ℝ) (h1 : (-3 + 2 * Complex.I) ^ 2 + b * (-3 + 2 * Complex.I) + c = 0) : 1 ^ 2 + b * 1 + c = 20 := by
  have h2 := congrArg Complex.re h1
  have h3 := congrArg Complex.im h1
  simp [sq] at h2 h3
  norm_num
  linarith
<|/tool|>
<|A|>20<|/A|><|endoftext|>
```

```record
stage: 12.12
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 122
---
A monic quadratic with real coefficients has root $z=-10+2i$. Find its linear coefficient.
<|tool|>lean
import Mathlib
theorem t (b c : ℝ) (h1 : (-10 + 2 * Complex.I) ^ 2 + b * (-10 + 2 * Complex.I) + c = 0) : b = 20 := by
  have h2 := congrArg Complex.im h1
  simp [sq] at h2
  linarith
<|/tool|>
<|A|>20<|/A|><|endoftext|>
```

```record
stage: 12.12
lane: core
seed: 6
source: sampler
tool: lean
kind: value
tokens: 134
---
A monic quadratic with real coefficients has root $z=4+5i$. Find its constant coefficient.
<|tool|>lean
import Mathlib
theorem t (b c : ℝ) (h1 : (4 + 5 * Complex.I) ^ 2 + b * (4 + 5 * Complex.I) + c = 0) : c = 41 := by
  have h2 := congrArg Complex.re h1
  have h3 := congrArg Complex.im h1
  simp [sq] at h2 h3
  linarith
<|/tool|>
<|A|>41<|/A|><|endoftext|>
```

```record
stage: 12.12
lane: precondition
seed: 5
source: sampler
tool: lean
kind: value
tokens: 158
---
Given a monic real-coefficient quadratic with root $z=12+6i$, find the value P(1).
<|tool|>lean
import Mathlib
theorem t (b c : ℝ) (h1 : (12 + 6 * Complex.I) ^ 2 + b * (12 + 6 * Complex.I) + c = 0) : 1 ^ 2 + b * 1 + c = 157 := by
  have h2 := congrArg Complex.re h1
  have h3 := congrArg Complex.im h1
  simp [sq] at h2 h3
  norm_num
  linarith
<|/tool|>
<|A|>157<|/A|><|endoftext|>
```

```record
stage: 12.12
lane: precondition
seed: 16
source: sampler
tool: lean
kind: value
tokens: 119
---
The monic real quadratic $P$ has root $z=4+8i$. Compute its linear coefficient.
<|tool|>lean
import Mathlib
theorem t (b c : ℝ) (h1 : (4 + 8 * Complex.I) ^ 2 + b * (4 + 8 * Complex.I) + c = 0) : b = -8 := by
  have h2 := congrArg Complex.im h1
  simp [sq] at h2
  linarith
<|/tool|>
<|A|>−8<|/A|><|endoftext|>
```

```record
stage: 12.12
lane: alternate
seed: 9
source: sampler
tool: lean
kind: value
tokens: 120
---
A monic quadratic with real coefficients has root $z=8+6i$. Find its linear coefficient.
<|tool|>lean
import Mathlib
theorem t (b c : ℝ) (h1 : (8 + 6 * Complex.I) ^ 2 + b * (8 + 6 * Complex.I) + c = 0) : b = -16 := by
  have h2 := congrArg Complex.im h1
  simp [sq] at h2
  linarith
<|/tool|>
<|A|>−16<|/A|><|endoftext|>
```

```record
stage: 12.12
lane: alternate
seed: 226
source: sampler
tool: lean
kind: value
tokens: 161
---
Given a monic real-coefficient quadratic with root $z=-11+11i$, find the value P(1).
<|tool|>lean
import Mathlib
theorem t (b c : ℝ) (h1 : (-11 + 11 * Complex.I) ^ 2 + b * (-11 + 11 * Complex.I) + c = 0) : 1 ^ 2 + b * 1 + c = 265 := by
  have h2 := congrArg Complex.re h1
  have h3 := congrArg Complex.im h1
  simp [sq] at h2 h3
  norm_num
  linarith
<|/tool|>
<|A|>265<|/A|><|endoftext|>
```

### Substage 12.13

The question's subscripts are not math the transcriber reads (`u_0`, residue
`subscript`), so the op takes the question's numbers: u₀, the step and the
index. The sign of the step picks the op.

```lane
stage: 12.13
lane: edge core precondition alternate
tool: lean
kind: value
type: int
hole-type: ℤ
op: search('u_k-', q) => arithmetic_recurrence_sub(n2, n4, n5)
op: arithmetic_recurrence_add(n2, n4, n5)
```

```record
stage: 12.13
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 188
---
$u_0=47$ and $u_{k+1}=u_k-10$. Compute $u_{7}$.
<|tool|>lean
import Mathlib
theorem t (u : ℕ → ℤ) (h1 : u 0 = 47) (h2 : ∀ k : ℕ, u (k + 1) = u k - 10) : u 7 = -23 := by
  have h3 : ∀ k : ℕ, u k = 47 - 10 * k := by
    intro k
    induction k with
    | zero => simp [h1]
    | succ k ih => rw [h2, ih]; push_cast; ring
  rw [h3]
  norm_num
<|/tool|>
<|A|>−23<|/A|><|endoftext|>
```

```record
stage: 12.13
lane: edge
seed: 3
source: sampler
tool: lean
kind: value
tokens: 187
---
A sequence has $u_0=53$ and $u_{k+1}=u_k+6$. Find $u_{5}$.
<|tool|>lean
import Mathlib
theorem t (u : ℕ → ℤ) (h1 : u 0 = 53) (h2 : ∀ k : ℕ, u (k + 1) = u k + 6) : u 5 = 83 := by
  have h3 : ∀ k : ℕ, u k = 53 + 6 * k := by
    intro k
    induction k with
    | zero => simp [h1]
    | succ k ih => rw [h2, ih]; push_cast; ring
  rw [h3]
  norm_num
<|/tool|>
<|A|>83<|/A|><|endoftext|>
```

```record
stage: 12.13
lane: edge
seed: 22
source: sampler
tool: lean
kind: value
tokens: 195
---
A sequence has $u_0=-37$ and $u_{k+1}=u_k-12$. Find $u_{12}$.
<|tool|>lean
import Mathlib
theorem t (u : ℕ → ℤ) (h1 : u 0 = -37) (h2 : ∀ k : ℕ, u (k + 1) = u k - 12) : u 12 = -181 := by
  have h3 : ∀ k : ℕ, u k = -37 - 12 * k := by
    intro k
    induction k with
    | zero => simp [h1]
    | succ k ih => rw [h2, ih]; push_cast; ring
  rw [h3]
  norm_num
<|/tool|>
<|A|>−181<|/A|><|endoftext|>
```

```record
stage: 12.13
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 190
---
$u_0=-76$ and $u_{k+1}=u_k-10$. Compute $u_{8}$.
<|tool|>lean
import Mathlib
theorem t (u : ℕ → ℤ) (h1 : u 0 = -76) (h2 : ∀ k : ℕ, u (k + 1) = u k - 10) : u 8 = -156 := by
  have h3 : ∀ k : ℕ, u k = -76 - 10 * k := by
    intro k
    induction k with
    | zero => simp [h1]
    | succ k ih => rw [h2, ih]; push_cast; ring
  rw [h3]
  norm_num
<|/tool|>
<|A|>−156<|/A|><|endoftext|>
```

```record
stage: 12.13
lane: precondition
seed: 5
source: sampler
tool: lean
kind: value
tokens: 183
---
$u_0=91$ and $u_{k+1}=u_k-1$. Compute $u_{11}$.
<|tool|>lean
import Mathlib
theorem t (u : ℕ → ℤ) (h1 : u 0 = 91) (h2 : ∀ k : ℕ, u (k + 1) = u k - 1) : u 11 = 80 := by
  have h3 : ∀ k : ℕ, u k = 91 - k := by
    intro k
    induction k with
    | zero => simp [h1]
    | succ k ih => rw [h2, ih]; push_cast; ring
  rw [h3]
  norm_num
<|/tool|>
<|A|>80<|/A|><|endoftext|>
```

```record
stage: 12.13
lane: alternate
seed: 9
source: sampler
tool: lean
kind: value
tokens: 181
---
$u_0=58$ and $u_{k+1}=u_k-1$. Compute $u_{7}$.
<|tool|>lean
import Mathlib
theorem t (u : ℕ → ℤ) (h1 : u 0 = 58) (h2 : ∀ k : ℕ, u (k + 1) = u k - 1) : u 7 = 51 := by
  have h3 : ∀ k : ℕ, u k = 58 - k := by
    intro k
    induction k with
    | zero => simp [h1]
    | succ k ih => rw [h2, ih]; push_cast; ring
  rw [h3]
  norm_num
<|/tool|>
<|A|>51<|/A|><|endoftext|>
```

### Substage 12.14

```lane
stage: 12.14
lane: edge core precondition alternate
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^Determine', q) => parameter_from_root(m1, m3, m2)
op: parameter_from_root(m1, m2, m3)
```

```record
stage: 12.14
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 121
---
Find $m$ so that $-7t^2+m-2=0$ is satisfied by $t=-5$.
<|tool|>lean
import Mathlib
theorem t : {m : ℝ | -7 * (-5) ^ 2 + m - 2 = 0} = {177} := by
  ext m
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor <;> intro h1 <;> linarith
<|/tool|>
<|A|>177<|/A|><|endoftext|>
```

```record
stage: 12.14
lane: edge
seed: 3
source: sampler
tool: lean
kind: value
tokens: 115
---
Determine $m$ if $t=-1$ solves $9t^2+m-10=0$.
<|tool|>lean
import Mathlib
theorem t : {m : ℝ | 9 * (-1) ^ 2 + m - 10 = 0} = {1} := by
  ext m
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor <;> intro h1 <;> linarith
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 12.14
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 121
---
For which $m$ does $-7t^2+m-13=0$ have root $t=-1$?
<|tool|>lean
import Mathlib
theorem t : {m : ℝ | -7 * (-1) ^ 2 + m - 13 = 0} = {20} := by
  ext m
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor <;> intro h1 <;> linarith
<|/tool|>
<|A|>20<|/A|><|endoftext|>
```

```record
stage: 12.14
lane: core
seed: 127
source: sampler
tool: lean
kind: value
tokens: 123
---
Find $m$ so that $-6t^2+m-17=0$ is satisfied by $t=-6$.
<|tool|>lean
import Mathlib
theorem t : {m : ℝ | -6 * (-6) ^ 2 + m - 17 = 0} = {233} := by
  ext m
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor <;> intro h1 <;> linarith
<|/tool|>
<|A|>233<|/A|><|endoftext|>
```

```record
stage: 12.14
lane: precondition
seed: 5
source: sampler
tool: lean
kind: value
tokens: 124
---
Find $m$ so that $3t^2+m+15=0$ is satisfied by $t=-6$.
<|tool|>lean
import Mathlib
theorem t : {m : ℝ | 3 * (-6) ^ 2 + m + 15 = 0} = {-123} := by
  ext m
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor <;> intro h1 <;> linarith
<|/tool|>
<|A|>−123<|/A|><|endoftext|>
```

```record
stage: 12.14
lane: alternate
seed: 9
source: sampler
tool: lean
kind: value
tokens: 120
---
For which $m$ does $3t^2+m-1=0$ have root $t=-4$?
<|tool|>lean
import Mathlib
theorem t : {m : ℝ | 3 * (-4) ^ 2 + m - 1 = 0} = {-47} := by
  ext m
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor <;> intro h1 <;> linarith
<|/tool|>
<|A|>−47<|/A|><|endoftext|>
```

### Substage 12.15

```lane
stage: 12.15
lane: edge core precondition alternate
tool: lean
kind: value
type: int
hole-type: ℕ
exclude: search('blocked', q)
op: search('^Moves', q) => least_moves(n1, n3, n4)
op: search('^From', q) => least_moves(n3, n1, n2)
op: least_moves(n1, n2, n3)
```

```record
stage: 12.15
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 163
---
Moves change $x$ by $+2$ or $-2$. Starting at $16$, what is the minimum number of moves to reach $36$?
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∃ p q : ℕ, p + q = v ∧ (16 : ℤ) + 2 * p - 2 * q = 36} 10 := by
  refine ⟨⟨10, 0, rfl, by norm_num⟩, ?_⟩
  rintro v ⟨p, q, rfl, h1⟩
  omega
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 12.15
lane: edge
seed: 3
source: sampler
tool: lean
kind: value
tokens: 144
---
From $17$, reach $9$ using $\pm2$ steps in the fewest moves.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∃ p q : ℕ, p + q = v ∧ (17 : ℤ) + 2 * p - 2 * q = 9} 4 := by
  refine ⟨⟨0, 4, rfl, by norm_num⟩, ?_⟩
  rintro v ⟨p, q, rfl, h1⟩
  omega
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 12.15
lane: core
seed: 6
source: sampler
tool: lean
kind: value
tokens: 164
---
Moves change $x$ by $+2$ or $-2$. Starting at $11$, what is the minimum number of moves to reach $-17$?
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∃ p q : ℕ, p + q = v ∧ (11 : ℤ) + 2 * p - 2 * q = -17} 14 := by
  refine ⟨⟨0, 14, rfl, by norm_num⟩, ?_⟩
  rintro v ⟨p, q, rfl, h1⟩
  omega
<|/tool|>
<|A|>14<|/A|><|endoftext|>
```

```record
stage: 12.15
lane: precondition
seed: 5
source: sampler
tool: lean
kind: value
tokens: 147
---
From $2$, reach $26$ using $\pm2$ steps in the fewest moves.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∃ p q : ℕ, p + q = v ∧ (2 : ℤ) + 2 * p - 2 * q = 26} 12 := by
  refine ⟨⟨12, 0, rfl, by norm_num⟩, ?_⟩
  rintro v ⟨p, q, rfl, h1⟩
  omega
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```record
stage: 12.15
lane: precondition
seed: 7
source: sampler
tool: lean
kind: value
tokens: 165
---
Moves change $x$ by $+2$ or $-2$. Starting at $-11$, what is the minimum number of moves to reach $-39$?
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∃ p q : ℕ, p + q = v ∧ (-11 : ℤ) + 2 * p - 2 * q = -39} 14 := by
  refine ⟨⟨0, 14, rfl, by norm_num⟩, ?_⟩
  rintro v ⟨p, q, rfl, h1⟩
  omega
<|/tool|>
<|A|>14<|/A|><|endoftext|>
```

```record
stage: 12.15
lane: alternate
seed: 9
source: sampler
tool: lean
kind: value
tokens: 162
---
Moves change $x$ by $+2$ or $-2$. Starting at $19$, what is the minimum number of moves to reach $-3$?
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∃ p q : ℕ, p + q = v ∧ (19 : ℤ) + 2 * p - 2 * q = -3} 11 := by
  refine ⟨⟨0, 11, rfl, by norm_num⟩, ?_⟩
  rintro v ⟨p, q, rfl, h1⟩
  omega
<|/tool|>
<|A|>11<|/A|><|endoftext|>
```

```record
stage: 12.15
lane: alternate
seed: 11
source: sampler
tool: lean
kind: value
tokens: 148
---
Using steps of $\pm2$, how few moves take $15$ to $35$?
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∃ p q : ℕ, p + q = v ∧ (15 : ℤ) + 2 * p - 2 * q = 35} 10 := by
  refine ⟨⟨10, 0, rfl, by norm_num⟩, ?_⟩
  rintro v ⟨p, q, rfl, h1⟩
  omega
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

### Substage 12.16

```lane
stage: 12.16
lane: edge core precondition alternate
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^Real numbers', q) => symmetric_from_sum_product(m2, m3, m4)
op: symmetric_from_sum_product(m1, m2, m3)
```

```record
stage: 12.16
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 168
---
Real numbers $r,s$ satisfy $r+s=-8$ and $rs=7$. Compute $r^4+s^4$.
<|tool|>lean
import Mathlib
theorem t (r s : ℝ) (h1 : r + s = -8) (h2 : r * s = 7) : r ^ 4 + s ^ 4 = 2402 := by
  rw [show r ^ 4 + s ^ 4 = (r + s) ^ 4 - 4 * (r + s) ^ 2 * (r * s) + 2 * (r * s) ^ 2 by ring, h1, h2]
  norm_num
<|/tool|>
<|A|>2,402<|/A|><|endoftext|>
```

```record
stage: 12.16
lane: edge
seed: 143
source: sampler
tool: lean
kind: value
tokens: 174
---
Real numbers $r,s$ satisfy $r+s=-17$ and $rs=72$. Compute $r^4+s^4$.
<|tool|>lean
import Mathlib
theorem t (r s : ℝ) (h1 : r + s = -17) (h2 : r * s = 72) : r ^ 4 + s ^ 4 = 10657 := by
  rw [show r ^ 4 + s ^ 4 = (r + s) ^ 4 - 4 * (r + s) ^ 2 * (r * s) + 2 * (r * s) ^ 2 by ring, h1, h2]
  norm_num
<|/tool|>
<|A|>10,657<|/A|><|endoftext|>
```

```record
stage: 12.16
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 165
---
If $r+s=-14$ and $rs=49$, find $r^4+s^4$.
<|tool|>lean
import Mathlib
theorem t (r s : ℝ) (h1 : r + s = -14) (h2 : r * s = 49) : r ^ 4 + s ^ 4 = 4802 := by
  rw [show r ^ 4 + s ^ 4 = (r + s) ^ 4 - 4 * (r + s) ^ 2 * (r * s) + 2 * (r * s) ^ 2 by ring, h1, h2]
  norm_num
<|/tool|>
<|A|>4,802<|/A|><|endoftext|>
```

```record
stage: 12.16
lane: precondition
seed: 5
source: sampler
tool: lean
kind: value
tokens: 172
---
Real numbers $r,s$ satisfy $r+s=11$ and $rs=24$. Compute $r^4+s^4$.
<|tool|>lean
import Mathlib
theorem t (r s : ℝ) (h1 : r + s = 11) (h2 : r * s = 24) : r ^ 4 + s ^ 4 = 4177 := by
  rw [show r ^ 4 + s ^ 4 = (r + s) ^ 4 - 4 * (r + s) ^ 2 * (r * s) + 2 * (r * s) ^ 2 by ring, h1, h2]
  norm_num
<|/tool|>
<|A|>4,177<|/A|><|endoftext|>
```

```record
stage: 12.16
lane: alternate
seed: 9
source: sampler
tool: lean
kind: value
tokens: 163
---
Real numbers $r,s$ satisfy $r+s=2$ and $rs=-3$. Compute $r^4+s^4$.
<|tool|>lean
import Mathlib
theorem t (r s : ℝ) (h1 : r + s = 2) (h2 : r * s = -3) : r ^ 4 + s ^ 4 = 82 := by
  rw [show r ^ 4 + s ^ 4 = (r + s) ^ 4 - 4 * (r + s) ^ 2 * (r * s) + 2 * (r * s) ^ 2 by ring, h1, h2]
  norm_num
<|/tool|>
<|A|>82<|/A|><|endoftext|>
```

## 6. Contract check

The question fixes the method and the data; the op line fixes the statement
and the proof shape. 12.11 is a verdict over three outcomes with modal shares
of 29-37% per lane before the exclusions; its label is in the question's
option list `(two_real / repeated / no_real / linear)` on the listing
templates, which is a choice list, not a copy: the label is decided by the
discriminant.

## 7. Phrase classes

The production bank of STYLE §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | 12.10: write a unit middle coefficient with its sign (`3x²+x-8`, not `3x²x-8`). | 18/400 draws, seed 8 `Divide $P(x)=3x²x-8$ by $x+3$` | does not block |
| B-2 | 12.11: do not decide the verdict by the wording; the a = 0 templates ("viewed as … with $a=0$", "as a degenerate quadratic") always answer `linear`; write a unit coefficient with its sign. | `a=0` in 86/400 draws, all `linear`; `²x` 13/400 | does not block |
| B-3 | 12.15: use one template set for reachable and blocked draws; the "or state blocked" templates appear only on blocked draws. | 61/61 blocked draws use them, 0/339 reachable draws | does not block |
| B-4 | 12.9, 12.10, 12.11, 12.14: write a unit coefficient as `x`, not `1x`. | 12.9 26/400, 12.10 73/400, 12.11 58/400, 12.14 45/400 | does not block |
| B-5 | 12.9: do not draw a second factor that vanishes at x = 1 (`(-5x+5)`): A + B + C is then the constant the question writes. | 20/400 draws, `In the identity $(x+1)(-5x+5)+3=Ax^2+Bx+C$` → 3 | does not block |

## 9. Conventions

- A coefficient asked for by a complex root is stated over ℝ with the root in ℂ:
  `(b c : ℝ) (h1 : (7 + 2 * Complex.I) ^ 2 + b * (7 + 2 * Complex.I) + c = 0)`.
- A recurrence is `u : ℕ → ℤ` with `h1 : u 0 = a` and `h2 : ∀ k, u (k + 1) = u k ± d`.

## 10. Open questions for the maintainer

None.

## 11. Not verified

- The lint and admission results are in the W-B7 report (`ignored/spec03/w-b7/`); this file records the statuses.
