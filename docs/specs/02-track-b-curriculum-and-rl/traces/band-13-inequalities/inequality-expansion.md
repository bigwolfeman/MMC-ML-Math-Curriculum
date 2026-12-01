# Trace family: inequality expansion (band 13, 13.9-13.16)

Status: built (W-I13, 2026-10-08). Six of the eight substages are Lean op lanes; 13.14 and 13.16 are `none`
with the measured reason (§8 B-2, B-3). Lint result in §10.

Op lanes: migrated

Every lane block below states `op:` lines of `tool_records/ops/lean_inequality.py`. Each op reads its numbers
and spans from the transcribed question, computes the value, and refuses a guess the question does not give
(`value_disagrees`), so a false statement never reaches the kernel.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md), [Spec 03](../../../03-tool-program-compiler.md).
Contract: [STYLE.md](../STYLE.md) v3.0. Author: W-I13. Date: 2026-10-08. Measured at a5a25a8, difficulty 1.0,
seeds 1-400 (`ignored/spec03/w-i13/census.md`).

## 1. Substages covered

Generator module: `src/olympiad_data/generators/algebra/olympiad_expansion.py`, band 13 (13.9 to 13.16; the
module's bands 12 and 22 are other families). Each substage registers one generator. The generator draws the
lane label (a stratum) apart from the question template, so every lane of a substage draws every template:
one template group per substage, and one lane block per substage that lists all seven lanes. Draws of 400:
edge 61, distractor 57, boundary 61, denominator 52, equality 59, core 69, zero_scale 41.

| id | generator | templates | distinct answers | modal answer |
|---|---|---|---|---|
| 13.9 | `weighted_am_gm_13_9` | 10 | 25 | `24`, 35/400 = 8.8% |
| 13.10 | `holder_generalized_cauchy_13_10` | 4 | 50 | `0`, 61/400 = 15.2% |
| 13.11 | `jensen_tangent_bounds_13_11` | 4 | 12 | 46/400 = 11.5% |
| 13.12 | `schur_uvw_lite_13_12` | 4 | 59 | 24/400 = 6.0% |
| 13.13 | `sos_decomposition_13_13` | 4 | 29 | 65/400 = 16.2% |
| 13.14 | `homogenization_13_14` | 13 | 4 | `1`, 125/400 = 31.2% |
| 13.15 | `boundary_equality_audit_13_15` | 4 | 9 | 61/400 = 15.2% |
| 13.16 | `inequality_family_recognition_13_16` | 15 | 61 | `sq_nonneg: -4` |

```coverage
module: algebra/olympiad_expansion.py
stages: 13.9 13.10 13.11 13.12 13.13 13.14 13.15 13.16
stage | lane | tool | status | note
13.9 | edge | lean | record | weighted AM-GM as `IsLeast` over the value set (§2); excluded: the two "where is it smallest and what is its value" templates ask for the point too (§8 B-1)
13.9 | distractor | lean | record | as 13.9 edge; excluded: §8 B-1
13.9 | boundary | lean | record | as 13.9 edge; excluded: §8 B-1
13.9 | denominator | lean | record | as 13.9 edge; excluded: §8 B-1
13.9 | equality | lean | record | as 13.9 edge; excluded: §8 B-1
13.9 | core | lean | record | as 13.9 edge; excluded: §8 B-1
13.9 | zero_scale | lean | record | as 13.9 edge; excluded: §8 B-1
13.10 | edge | lean | record | the Cauchy gap at the stated a, b, x, y, evaluated over ℚ (§2); wording 0 (§9)
13.10 | distractor | lean | record | as 13.10 edge
13.10 | boundary | lean | record | as 13.10 edge
13.10 | denominator | lean | record | as 13.10 edge
13.10 | equality | lean | record | as 13.10 edge
13.10 | core | lean | record | as 13.10 edge
13.10 | zero_scale | lean | record | as 13.10 edge
13.11 | edge | lean | record | the midpoint-convexity gap of the stated f at p, q; f bound by its definition (§2)
13.11 | distractor | lean | record | as 13.11 edge
13.11 | boundary | lean | record | as 13.11 edge
13.11 | denominator | lean | record | as 13.11 edge
13.11 | equality | lean | record | as 13.11 edge
13.11 | core | lean | record | as 13.11 edge
13.11 | zero_scale | lean | record | as 13.11 edge
13.12 | edge | lean | record | the Schur expression at the stated point, decided over ℤ (§2)
13.12 | distractor | lean | record | as 13.12 edge
13.12 | boundary | lean | record | as 13.12 edge
13.12 | denominator | lean | record | as 13.12 edge
13.12 | equality | lean | record | as 13.12 edge
13.12 | core | lean | record | as 13.12 edge
13.12 | zero_scale | lean | record | as 13.12 edge
13.13 | edge | lean | record | the quadratic form q at the stated point, decided over ℤ (§2)
13.13 | distractor | lean | record | as 13.13 edge
13.13 | boundary | lean | record | as 13.13 edge
13.13 | denominator | lean | record | as 13.13 edge
13.13 | equality | lean | record | as 13.13 edge
13.13 | core | lean | record | as 13.13 edge
13.13 | zero_scale | lean | record | as 13.13 edge
13.14 | edge | lean | none | the answer is a function of the printed shape on 400 of 400 draws, and a one-point scale test proves no degree (§8 B-2)
13.14 | distractor | lean | none | §8 B-2
13.14 | boundary | lean | none | §8 B-2
13.14 | denominator | lean | none | §8 B-2
13.14 | equality | lean | none | §8 B-2
13.14 | core | lean | none | §8 B-2
13.14 | zero_scale | lean | none | §8 B-2
13.15 | edge | lean | record | the slack (x+y)²/4 − xy at the stated point, over ℚ (§2)
13.15 | distractor | lean | record | as 13.15 edge
13.15 | boundary | lean | record | as 13.15 edge
13.15 | denominator | lean | record | as 13.15 edge
13.15 | equality | lean | record | as 13.15 edge
13.15 | core | lean | record | as 13.15 edge
13.15 | zero_scale | lean | record | as 13.15 edge
13.16 | edge | lean | none | the answer starts with a route name (sq_nonneg, engel, am_gm) on 400 of 400 draws: selection is RL's job, and a Lean statement holds no route (§8 B-3)
13.16 | distractor | lean | none | §8 B-3
13.16 | boundary | lean | none | §8 B-3
13.16 | denominator | lean | none | §8 B-3
13.16 | equality | lean | none | §8 B-3
13.16 | core | lean | none | §8 B-3
13.16 | zero_scale | lean | none | §8 B-3
```

## 2. Tool

`lean` for every lane (band 13 is inside bands 9-30, STYLE.md §6.1; Python is refused, L04). Statement forms,
each kernel-checked on the 3070 before its op was written (`ignored/spec03/w-i13/lean_probe/`):

| stage | statement | proof | pinning (§5.4) |
|---|---|---|---|
| 13.9 one variable | `IsLeast {v : ℝ \| ∃ x : ℝ, 0 < x ∧ v = a * x + k / x} m` | witness, then `field_simp` and `nlinarith [sq_nonneg (x - w)]` | `h.unique t` |
| 13.9 two variables | `IsLeast {v : ℝ \| ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ x * y = P ∧ v = a * x + y} m` | witness, then `nlinarith [sq_nonneg (a * x - y)]` | `h.unique t` |
| 13.10 | `((a : ℚ) ^ 2 / x + b ^ 2 / y) * (x + y) - (a + b) ^ 2 = v`, the stated numbers in place of the letters | `norm_num` | form 1 |
| 13.11 | `(f : ℚ → ℚ) (h1 : f = fun x : ℚ => x ^ 2) : (f p + f q) / 2 - f ((p + q) / 2) = v` | `subst h1`, `norm_num` | `u` instantiates `f` by `rfl` |
| 13.12, 13.13 | the polynomial at the stated point, over ℤ | `decide +kernel` | form 1 |
| 13.15 | `((x : ℚ) + y) ^ 2 / 4 - x * y = v` | `norm_num` | form 1 |

The 13.9 extremum is the value set's least element (STYLE.md §5.6 "any other least or greatest value"), and
the witness in the proof is the equality point the DSL trace reaches by `eq_iff`. A question letter keeps its
name in the set (§5.2). Over ℝ because the extremum is over real x, y.

13.10 to 13.13 and 13.15 replace the question's letters by the numbers it states (§5.2: a numeral is never
bound). 13.11 binds `f`, which the statement uses three times, by its defining equation. 13.12 reads a bare
`(7,3,4)` in the expression's letter order x, y, z, which is the order the other three templates state as
`(x,y,z)=(…)` (the op refuses a bare tuple when the letters are not in alphabetical order). 13.13 has two
templates that say "via its SOS form" and "Using its sum-of-squares form": the Lean record pins the same value
by `decide +kernel` over ℤ. The SOS form names the DSL trace's route (`(a−b)²+(b−c)²+(c−a)²` over 2), which the
record does not restate; §11 lists this.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 13.9 --seeds 4`, SmolLM2 token count as
printed.

```text
===== seed 4  generator 0 weighted_am_gm_13_9  lane edge  tokens 196  answer '90'
For $x>0$, find the minimum of $5x + 405/x$.
<|S|>
<|0|> given: x>0, f(x)=5x+405/x
<|1|> goal: min f
<|2|> use: am_gm(5x, 405/x): 5x+405/x ≥ 2√(5x·405/x) = 2√2,025
<|3|> eval: 2√2,025 = 2·45 = 90
<|4|> eq_iff: 5x=405/x ← x² = 405/5 = 81 → x=9
<|5|> check: f(9) = 45+45 = 90 ✓
<|6|> answer: 90
<|/S|>
<|A|>
90
<|/A|>
```

## 5. Lane blocks and records

### 13.9 weighted AM-GM

The objective's place among the spans depends on the template, so one op line per template shape selects it.
Two templates ask "where is it smallest and what is its value", and the DSL answer is the value only; they
are excluded (§8 B-1).

Largest admitted record of seeds 1-400: seed 47, 177 tokens.

```lane
stage: 13.9
lane: edge distractor boundary denominator equality core zero_scale
tool: lean
kind: value
type: int
hole-type: ℝ
exclude: search('[Ww]here is', q)
op: search('with product', q) => amgm_product_value_min(m3, n1)
op: search('subject to', q) => amgm_product_min(m1, m3)
op: search('under the constraint', q) => amgm_product_min(m1, m2)
op: search('with \\$xy=', q) => amgm_product_min(m3, m2)
op: search('^For \\$[a-z]>0\\$', q) => amgm_scaled_reciprocal_min(m2)
op: amgm_scaled_reciprocal_min(m1)
```

```record
stage: 13.9
lane: edge
seed: 3
source: sampler
tool: lean
kind: value
tokens: 166
---
For positive $x,y$ with product $147$, minimize $3x+y$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ x * y = 147 ∧ v = 3 * x + y} 42 := by
  refine ⟨⟨7, 21, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, h2, h3, rfl⟩
  nlinarith [sq_nonneg (3 * x - y)]
<|/tool|>
<|A|>42<|/A|><|endoftext|>
```

```record
stage: 13.9
lane: equality
seed: 9
source: sampler
tool: lean
kind: value
tokens: 144
---
For $x>0$, find the minimum of $4x + 64/x$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = 4 * x + 64 / x} 32 := by
  refine ⟨⟨4, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - 4)]
<|/tool|>
<|A|>32<|/A|><|endoftext|>
```

```record
stage: 13.9
lane: core
seed: 14
source: sampler
tool: lean
kind: value
tokens: 148
---
Find the sharp lower bound of $6x + 150/x$ over $x>0$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = 6 * x + 150 / x} 60 := by
  refine ⟨⟨5, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - 5)]
<|/tool|>
<|A|>60<|/A|><|endoftext|>
```

```record
stage: 13.9
lane: zero_scale
seed: 19
source: sampler
tool: lean
kind: value
tokens: 164
---
For positive $x,y$ with product $54$, minimize $6x+y$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ x * y = 54 ∧ v = 6 * x + y} 36 := by
  refine ⟨⟨3, 18, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, h2, h3, rfl⟩
  nlinarith [sq_nonneg (6 * x - y)]
<|/tool|>
<|A|>36<|/A|><|endoftext|>
```

```record
stage: 13.9
lane: boundary
seed: 35
source: sampler
tool: lean
kind: value
tokens: 175
---
Find the sharp lower bound of $3x+y$ under the constraint $xy=147$ ($x,y>0$).
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ x * y = 147 ∧ v = 3 * x + y} 42 := by
  refine ⟨⟨7, 21, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, h2, h3, rfl⟩
  nlinarith [sq_nonneg (3 * x - y)]
<|/tool|>
<|A|>42<|/A|><|endoftext|>
```

```record
stage: 13.9
lane: denominator
seed: 36
source: sampler
tool: lean
kind: value
tokens: 169
---
For $x,y>0$ with $xy=72$, find the minimum of $2x+y$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ x * y = 72 ∧ v = 2 * x + y} 24 := by
  refine ⟨⟨6, 12, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, h2, h3, rfl⟩
  nlinarith [sq_nonneg (2 * x - y)]
<|/tool|>
<|A|>24<|/A|><|endoftext|>
```

```record
stage: 13.9
lane: denominator
seed: 47
source: sampler
tool: lean
kind: value
tokens: 177
---
Find the sharp lower bound of $6x+y$ under the constraint $xy=486$ ($x,y>0$).
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ x * y = 486 ∧ v = 6 * x + y} 108 := by
  refine ⟨⟨9, 54, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, h2, h3, rfl⟩
  nlinarith [sq_nonneg (6 * x - y)]
<|/tool|>
<|A|>108<|/A|><|endoftext|>
```

```record
stage: 13.9
lane: distractor
seed: 188
source: sampler
tool: lean
kind: value
tokens: 170
---
Minimize $3x+y$ subject to $x,y>0$ and $xy=108$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ x * y = 108 ∧ v = 3 * x + y} 36 := by
  refine ⟨⟨6, 18, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, h2, h3, rfl⟩
  nlinarith [sq_nonneg (3 * x - y)]
<|/tool|>
<|A|>36<|/A|><|endoftext|>
```
























### 13.10 Cauchy gap

Largest admitted record of seeds 1-400: seed 119, 136 tokens.

```lane
stage: 13.10
lane: edge distractor boundary denominator equality core zero_scale
tool: lean
kind: value
type: rational
hole-type: ℚ
wording: 0
op: search('^Compute the Cauchy-Schwarz', q) => eval_at_rational(m1, m2, m3, m4, m5)
op: search('^For \\$[a-z],[a-z]>0\\$', q) => eval_at_rational(m6, m2, m3, m4, m5)
op: search('compute the Cauchy gap', q) => eval_at_rational(m6, m1, m2, m3, m4)
op: eval_at_rational(m5, m1, m2, m3, m4)
```

```record
stage: 13.10
lane: boundary
seed: 5
source: sampler
tool: lean
kind: value
tokens: 131
---
For $a=3$, $b=6$, $x=9$, $y=36$ ($x,y>0$), compute the Cauchy gap $(a^2/x+b^2/y)(x+y)-(a+b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((3 : ℚ) ^ 2 / 9 + 6 ^ 2 / 36) * (9 + 36) - (3 + 6) ^ 2 = 9 := by
  norm_num
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 13.10
lane: denominator
seed: 13
source: sampler
tool: lean
kind: value
tokens: 117
---
With $a=6$, $b=2$, $x=4$, $y=4$, evaluate $(a^2/x+b^2/y)(x+y)-(a+b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((6 : ℚ) ^ 2 / 4 + 2 ^ 2 / 4) * (4 + 4) - (6 + 2) ^ 2 = 16 := by
  norm_num
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

```record
stage: 13.10
lane: zero_scale
seed: 20
source: sampler
tool: lean
kind: value
tokens: 128
---
For $a=2$, $b=3$, $x=4$, $y=9$ ($x,y>0$), compute the Cauchy gap $(a^2/x+b^2/y)(x+y)-(a+b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((2 : ℚ) ^ 2 / 4 + 3 ^ 2 / 9) * (4 + 9) - (2 + 3) ^ 2 = 1 := by
  norm_num
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 13.10
lane: edge
seed: 22
source: sampler
tool: lean
kind: value
tokens: 123
---
Compute the Cauchy-Schwarz slack $(a^2/x+b^2/y)(x+y)-(a+b)^2$ at $a=5$, $b=4$, $x=1$, $y=1$.
<|tool|>lean
import Mathlib
theorem t : ((5 : ℚ) ^ 2 / 1 + 4 ^ 2 / 1) * (1 + 1) - (5 + 4) ^ 2 = 1 := by
  norm_num
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 13.10
lane: core
seed: 32
source: sampler
tool: lean
kind: value
tokens: 125
---
For $x,y>0$ with $a=2$, $b=3$, $x=4$, $y=1$, find $(a^2/x+b^2/y)(x+y)-(a+b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((2 : ℚ) ^ 2 / 4 + 3 ^ 2 / 1) * (4 + 1) - (2 + 3) ^ 2 = 25 := by
  norm_num
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

```record
stage: 13.10
lane: equality
seed: 41
source: sampler
tool: lean
kind: value
tokens: 123
---
Compute the Cauchy-Schwarz slack $(a^2/x+b^2/y)(x+y)-(a+b)^2$ at $a=2$, $b=4$, $x=4$, $y=4$.
<|tool|>lean
import Mathlib
theorem t : ((2 : ℚ) ^ 2 / 4 + 4 ^ 2 / 4) * (4 + 4) - (2 + 4) ^ 2 = 4 := by
  norm_num
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 13.10
lane: distractor
seed: 56
source: sampler
tool: lean
kind: value
tokens: 128
---
For $x,y>0$ with $a=4$, $b=6$, $x=16$, $y=6$, find $(a^2/x+b^2/y)(x+y)-(a+b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((4 : ℚ) ^ 2 / 16 + 6 ^ 2 / 6) * (16 + 6) - (4 + 6) ^ 2 = 54 := by
  norm_num
<|/tool|>
<|A|>54<|/A|><|endoftext|>
```

```record
stage: 13.10
lane: denominator
seed: 119
source: sampler
tool: lean
kind: value
tokens: 136
---
For $a=5$, $b=6$, $x=25$, $y=12$ ($x,y>0$), compute the Cauchy gap $(a^2/x+b^2/y)(x+y)-(a+b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((5 : ℚ) ^ 2 / 25 + 6 ^ 2 / 12) * (25 + 12) - (5 + 6) ^ 2 = 27 := by
  norm_num
<|/tool|>
<|A|>27<|/A|><|endoftext|>
```
























### 13.11 midpoint-convexity gap

Largest admitted record of seeds 1-400: seed 103, 143 tokens.

```lane
stage: 13.11
lane: edge distractor boundary denominator equality core zero_scale
tool: lean
kind: value
type: rational
hole-type: ℚ
declare: functions=f
op: search('gap of', q) => midpoint_gap(m1, m2, m3)
op: midpoint_gap_stated(m1, m2, m3, m4)
```

```record
stage: 13.11
lane: distractor
seed: 2
source: sampler
tool: lean
kind: value
tokens: 136
---
For the convex $f(x)=x^2$ with $p=-8$, $q=-4$, compute the Jensen gap $(f(p)+f(q))/2-f((p+q)/2)$.
<|tool|>lean
import Mathlib
theorem t (f : ℚ → ℚ) (h1 : f = fun x : ℚ => x ^ 2) : (f (-8) + f (-4)) / 2 - f ((-8 - 4) / 2) = 4 := by
  subst h1
  norm_num
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 13.11
lane: denominator
seed: 7
source: sampler
tool: lean
kind: value
tokens: 141
---
For the convex $f(x)=x^2$ with $p=3$, $q=25$, compute the Jensen gap $(f(p)+f(q))/2-f((p+q)/2)$.
<|tool|>lean
import Mathlib
theorem t (f : ℚ → ℚ) (h1 : f = fun x : ℚ => x ^ 2) : (f 3 + f 25) / 2 - f ((3 + 25) / 2) = 121 := by
  subst h1
  norm_num
<|/tool|>
<|A|>121<|/A|><|endoftext|>
```

```record
stage: 13.11
lane: equality
seed: 12
source: sampler
tool: lean
kind: value
tokens: 124
---
Compute the midpoint-convexity gap of $f(x)=x^2$ at $p=7$, $q=29$.
<|tool|>lean
import Mathlib
theorem t (f : ℚ → ℚ) (h1 : f = fun x : ℚ => x ^ 2) : (f 7 + f 29) / 2 - f ((7 + 29) / 2) = 121 := by
  subst h1
  norm_num
<|/tool|>
<|A|>121<|/A|><|endoftext|>
```

```record
stage: 13.11
lane: boundary
seed: 17
source: sampler
tool: lean
kind: value
tokens: 122
---
Compute the midpoint-convexity gap of $f(x)=x^2$ at $p=0$, $q=12$.
<|tool|>lean
import Mathlib
theorem t (f : ℚ → ℚ) (h1 : f = fun x : ℚ => x ^ 2) : (f 0 + f 12) / 2 - f ((0 + 12) / 2) = 36 := by
  subst h1
  norm_num
<|/tool|>
<|A|>36<|/A|><|endoftext|>
```

```record
stage: 13.11
lane: edge
seed: 21
source: sampler
tool: lean
kind: value
tokens: 124
---
Compute the midpoint-convexity gap of $f(x)=x^2$ at $p=4$, $q=26$.
<|tool|>lean
import Mathlib
theorem t (f : ℚ → ℚ) (h1 : f = fun x : ℚ => x ^ 2) : (f 4 + f 26) / 2 - f ((4 + 26) / 2) = 121 := by
  subst h1
  norm_num
<|/tool|>
<|A|>121<|/A|><|endoftext|>
```

```record
stage: 13.11
lane: core
seed: 28
source: sampler
tool: lean
kind: value
tokens: 135
---
With $f(x)=x^2$, $p=8$, $q=28$, evaluate $(f(p)+f(q))/2-f((p+q)/2)$.
<|tool|>lean
import Mathlib
theorem t (f : ℚ → ℚ) (h1 : f = fun x : ℚ => x ^ 2) : (f 8 + f 28) / 2 - f ((8 + 28) / 2) = 100 := by
  subst h1
  norm_num
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 13.11
lane: zero_scale
seed: 37
source: sampler
tool: lean
kind: value
tokens: 117
---
Compute the midpoint-convexity gap of $f(x)=x^2$ at $p=7$, $q=9$.
<|tool|>lean
import Mathlib
theorem t (f : ℚ → ℚ) (h1 : f = fun x : ℚ => x ^ 2) : (f 7 + f 9) / 2 - f ((7 + 9) / 2) = 1 := by
  subst h1
  norm_num
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 13.11
lane: zero_scale
seed: 103
source: sampler
tool: lean
kind: value
tokens: 143
---
For the convex $f(x)=x^2$ with $p=-3$, $q=21$, compute the Jensen gap $(f(p)+f(q))/2-f((p+q)/2)$.
<|tool|>lean
import Mathlib
theorem t (f : ℚ → ℚ) (h1 : f = fun x : ℚ => x ^ 2) : (f (-3) + f 21) / 2 - f ((-3 + 21) / 2) = 144 := by
  subst h1
  norm_num
<|/tool|>
<|A|>144<|/A|><|endoftext|>
```
























### 13.12 Schur expression

Largest admitted record of seeds 1-400: seed 34, 143 tokens.

```lane
stage: 13.12
lane: edge distractor boundary denominator equality core zero_scale
tool: lean
kind: value
type: int
hole-type: ℤ
declare: functions=none
op: search('^For', q) => eval_at_int(m2, m1)
op: search('^Let', q) => eval_at_int(m1, m3)
op: eval_at_int(m1, m2)
```

```record
stage: 13.12
lane: distractor
seed: 6
source: sampler
tool: lean
kind: value
tokens: 139
---
Let $S = x(x-y)(x-z)+y(y-x)(y-z)+z(z-x)(z-y)$. Compute $S$ at $(x,y,z)=(1,3,2)$.
<|tool|>lean
import Mathlib
theorem t : (1 : ℤ) * (1 - 3) * (1 - 2) + 3 * (3 - 1) * (3 - 2) + 2 * (2 - 1) * (2 - 3) = 6 := by
  decide +kernel
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

```record
stage: 13.12
lane: equality
seed: 9
source: sampler
tool: lean
kind: value
tokens: 141
---
Let $S = x(x-y)(x-z)+y(y-x)(y-z)+z(z-x)(z-y)$. Compute $S$ at $(x,y,z)=(4,1,6)$.
<|tool|>lean
import Mathlib
theorem t : (4 : ℤ) * (4 - 1) * (4 - 6) + 1 * (1 - 4) * (1 - 6) + 6 * (6 - 4) * (6 - 1) = 51 := by
  decide +kernel
<|/tool|>
<|A|>51<|/A|><|endoftext|>
```

```record
stage: 13.12
lane: boundary
seed: 17
source: sampler
tool: lean
kind: value
tokens: 132
---
Evaluate the Schur expression $x(x-y)(x-z)+y(y-x)(y-z)+z(z-x)(z-y)$ at $(4,2,6)$.
<|tool|>lean
import Mathlib
theorem t : (4 : ℤ) * (4 - 2) * (4 - 6) + 2 * (2 - 4) * (2 - 6) + 6 * (6 - 4) * (6 - 2) = 48 := by
  decide +kernel
<|/tool|>
<|A|>48<|/A|><|endoftext|>
```

```record
stage: 13.12
lane: core
seed: 28
source: sampler
tool: lean
kind: value
tokens: 138
---
Find $S = x(x-y)(x-z)+y(y-x)(y-z)+z(z-x)(z-y)$ when $(x,y,z)=(2,1,6)$.
<|tool|>lean
import Mathlib
theorem t : (2 : ℤ) * (2 - 1) * (2 - 6) + 1 * (1 - 2) * (1 - 6) + 6 * (6 - 2) * (6 - 1) = 117 := by
  decide +kernel
<|/tool|>
<|A|>117<|/A|><|endoftext|>
```

```record
stage: 13.12
lane: boundary
seed: 34
source: sampler
tool: lean
kind: value
tokens: 143
---
Let $S = x(x-y)(x-z)+y(y-x)(y-z)+z(z-x)(z-y)$. Compute $S$ at $(x,y,z)=(0,6,1)$.
<|tool|>lean
import Mathlib
theorem t : (0 : ℤ) * (0 - 6) * (0 - 1) + 6 * (6 - 0) * (6 - 1) + 1 * (1 - 0) * (1 - 6) = 175 := by
  decide +kernel
<|/tool|>
<|A|>175<|/A|><|endoftext|>
```

```record
stage: 13.12
lane: denominator
seed: 36
source: sampler
tool: lean
kind: value
tokens: 139
---
For $(x,y,z)=(1,1,6)$, compute $S = x(x-y)(x-z)+y(y-x)(y-z)+z(z-x)(z-y)$.
<|tool|>lean
import Mathlib
theorem t : (1 : ℤ) * (1 - 1) * (1 - 6) + 1 * (1 - 1) * (1 - 6) + 6 * (6 - 1) * (6 - 1) = 150 := by
  decide +kernel
<|/tool|>
<|A|>150<|/A|><|endoftext|>
```

```record
stage: 13.12
lane: edge
seed: 51
source: sampler
tool: lean
kind: value
tokens: 139
---
For $(x,y,z)=(2,1,6)$, compute $S = x(x-y)(x-z)+y(y-x)(y-z)+z(z-x)(z-y)$.
<|tool|>lean
import Mathlib
theorem t : (2 : ℤ) * (2 - 1) * (2 - 6) + 1 * (1 - 2) * (1 - 6) + 6 * (6 - 2) * (6 - 1) = 117 := by
  decide +kernel
<|/tool|>
<|A|>117<|/A|><|endoftext|>
```

```record
stage: 13.12
lane: zero_scale
seed: 69
source: sampler
tool: lean
kind: value
tokens: 135
---
For $(x,y,z)=(2,2,0)$, compute $S = x(x-y)(x-z)+y(y-x)(y-z)+z(z-x)(z-y)$.
<|tool|>lean
import Mathlib
theorem t : (2 : ℤ) * (2 - 2) * (2 - 0) + 2 * (2 - 2) * (2 - 0) + 0 * (0 - 2) * (0 - 2) = 0 := by
  decide +kernel
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```
























### 13.13 quadratic form

Largest admitted record of seeds 1-400: seed 6, 123 tokens.

```lane
stage: 13.13
lane: edge distractor boundary denominator equality core zero_scale
tool: lean
kind: value
type: int
hole-type: ℤ
op: search('^For', q) => eval_at_int(m2, m1)
op: search('^Let', q) => eval_at_int(m1, m3)
op: eval_at_int(m1, m2)
```

```record
stage: 13.13
lane: boundary
seed: 5
source: sampler
tool: lean
kind: value
tokens: 109
---
Find $q = a^2+b^2+c^2-ab-bc-ca$ when $(a,b,c)=(5,8,0)$.
<|tool|>lean
import Mathlib
theorem t : (5 : ℤ) ^ 2 + 8 ^ 2 + 0 ^ 2 - 5 * 8 - 8 * 0 - 0 * 5 = 49 := by
  decide +kernel
<|/tool|>
<|A|>49<|/A|><|endoftext|>
```

```record
stage: 13.13
lane: distractor
seed: 6
source: sampler
tool: lean
kind: value
tokens: 123
---
Let $q = a^2+b^2+c^2-ab-bc-ca$. Using its sum-of-squares form, compute $q$ at $(a,b,c)=(1,7,4)$.
<|tool|>lean
import Mathlib
theorem t : (1 : ℤ) ^ 2 + 7 ^ 2 + 4 ^ 2 - 1 * 7 - 7 * 4 - 4 * 1 = 27 := by
  decide +kernel
<|/tool|>
<|A|>27<|/A|><|endoftext|>
```

```record
stage: 13.13
lane: equality
seed: 9
source: sampler
tool: lean
kind: value
tokens: 121
---
Let $q = a^2+b^2+c^2-ab-bc-ca$. Using its sum-of-squares form, compute $q$ at $(a,b,c)=(4,2,2)$.
<|tool|>lean
import Mathlib
theorem t : (4 : ℤ) ^ 2 + 2 ^ 2 + 2 ^ 2 - 4 * 2 - 2 * 2 - 2 * 4 = 4 := by
  decide +kernel
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 13.13
lane: edge
seed: 18
source: sampler
tool: lean
kind: value
tokens: 107
---
For $(a,b,c)=(4,4,4)$, evaluate $q = a^2+b^2+c^2-ab-bc-ca$.
<|tool|>lean
import Mathlib
theorem t : (4 : ℤ) ^ 2 + 4 ^ 2 + 4 ^ 2 - 4 * 4 - 4 * 4 - 4 * 4 = 0 := by
  decide +kernel
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 13.13
lane: zero_scale
seed: 20
source: sampler
tool: lean
kind: value
tokens: 107
---
For $(a,b,c)=(2,4,1)$, evaluate $q = a^2+b^2+c^2-ab-bc-ca$.
<|tool|>lean
import Mathlib
theorem t : (2 : ℤ) ^ 2 + 4 ^ 2 + 1 ^ 2 - 2 * 4 - 4 * 1 - 1 * 2 = 7 := by
  decide +kernel
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

```record
stage: 13.13
lane: core
seed: 28
source: sampler
tool: lean
kind: value
tokens: 114
---
Compute $q = a^2+b^2+c^2-ab-bc-ca$ at $(a,b,c)=(8,9,2)$ via its SOS form.
<|tool|>lean
import Mathlib
theorem t : (8 : ℤ) ^ 2 + 9 ^ 2 + 2 ^ 2 - 8 * 9 - 9 * 2 - 2 * 8 = 43 := by
  decide +kernel
<|/tool|>
<|A|>43<|/A|><|endoftext|>
```

```record
stage: 13.13
lane: denominator
seed: 36
source: sampler
tool: lean
kind: value
tokens: 107
---
For $(a,b,c)=(1,1,1)$, evaluate $q = a^2+b^2+c^2-ab-bc-ca$.
<|tool|>lean
import Mathlib
theorem t : (1 : ℤ) ^ 2 + 1 ^ 2 + 1 ^ 2 - 1 * 1 - 1 * 1 - 1 * 1 = 0 := by
  decide +kernel
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```






















### 13.15 slack of xy ≤ (x+y)²/4

Largest admitted record of seeds 1-400: seed 26, 94 tokens.

```lane
stage: 13.15
lane: edge distractor boundary denominator equality core zero_scale
tool: lean
kind: value
type: rational
hole-type: ℚ
declare: pairs=tuple
op: search('xy \\\\le \\(x\\+y\\)\\^2/4', q) and search('^(For|How far)', q) => product_bound_slack(m1)
op: search('xy \\\\le \\(x\\+y\\)\\^2/4', q) => product_bound_slack(m2)
```

```record
stage: 13.15
lane: distractor
seed: 2
source: sampler
tool: lean
kind: value
tokens: 85
---
Audit the bound $xy \le (x+y)^2/4$ at $(x,y)=(1,5)$: compute the slack.
<|tool|>lean
import Mathlib
theorem t : ((1 : ℚ) + 5) ^ 2 / 4 - 1 * 5 = 4 := by
  norm_num
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 13.15
lane: edge
seed: 3
source: sampler
tool: lean
kind: value
tokens: 91
---
How far is $(x,y)=(3,15)$ from equality in $xy \le (x+y)^2/4$? Give the slack.
<|tool|>lean
import Mathlib
theorem t : ((3 : ℚ) + 15) ^ 2 / 4 - 3 * 15 = 36 := by
  norm_num
<|/tool|>
<|A|>36<|/A|><|endoftext|>
```

```record
stage: 13.15
lane: boundary
seed: 5
source: sampler
tool: lean
kind: value
tokens: 86
---
How far is $(x,y)=(6,8)$ from equality in $xy \le (x+y)^2/4$? Give the slack.
<|tool|>lean
import Mathlib
theorem t : ((6 : ℚ) + 8) ^ 2 / 4 - 6 * 8 = 1 := by
  norm_num
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 13.15
lane: denominator
seed: 7
source: sampler
tool: lean
kind: value
tokens: 85
---
Audit the bound $xy \le (x+y)^2/4$ at $(x,y)=(7,9)$: compute the slack.
<|tool|>lean
import Mathlib
theorem t : ((7 : ℚ) + 9) ^ 2 / 4 - 7 * 9 = 1 := by
  norm_num
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 13.15
lane: equality
seed: 25
source: sampler
tool: lean
kind: value
tokens: 83
---
For $(x,y)=(1,9)$, find the slack in $xy \le (x+y)^2/4$.
<|tool|>lean
import Mathlib
theorem t : ((1 : ℚ) + 9) ^ 2 / 4 - 1 * 9 = 16 := by
  norm_num
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

```record
stage: 13.15
lane: zero_scale
seed: 26
source: sampler
tool: lean
kind: value
tokens: 94
---
How far is $(x,y)=(11,19)$ from equality in $xy \le (x+y)^2/4$? Give the slack.
<|tool|>lean
import Mathlib
theorem t : ((11 : ℚ) + 19) ^ 2 / 4 - 11 * 19 = 16 := by
  norm_num
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

```record
stage: 13.15
lane: core
seed: 28
source: sampler
tool: lean
kind: value
tokens: 84
---
Compute the slack of $xy \le (x+y)^2/4$ at $(x,y)=(9,15)$.
<|tool|>lean
import Mathlib
theorem t : ((9 : ℚ) + 15) ^ 2 / 4 - 9 * 15 = 9 := by
  norm_num
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```






















## 8. Beside-stage requirements

Old stages are never edited (R1). Each defect is a requirement for a corrected sibling stage. B-1 blocks two
templates of 13.9, which admission rejects (STYLE.md §6.4); B-2 and B-3 block whole stages (`none`); the others
do not block the tool record. Counts are seeds 1-400 at difficulty 1.0 (`ignored/spec03/w-i13/census.md`);
line numbers are for `olympiad_expansion.py` at a5a25a8.

| id | requirement for the sibling stage | blocks | evidence |
|---|---|---|---|
| B-1 | The question asks for exactly what the answer holds. A template that asks where the minimum is and what its value is answers with both, or is not used. | **blocks those templates** (13.9) | 68/400 draws: "For positive $x$, where is $2x + 72/x$ smallest and what is its value?" (:532, 33 draws) and "Where is $5x+y$ smallest for $x,y>0$, $xy=405$, and what is its value?" (:553, 35 draws); the DSL answer is the value only (seed 1 answers `24`). Per lane: equality 15, core 12, edge 11, boundary 9, denominator 9, distractor 7, zero_scale 5. The model file's B-1 (13.1-13.8) excludes the same template kind. |
| B-2 | The homogeneity degree is computed, not read off the printed shape, and the question asks what a statement can prove: `∀ t x y, f (t x) (t y) = t^d f x y` for the degree, or two points that refute every degree for "not homogeneous". | **blocks the stage** (13.14, `none`) | The answer is a function of the expression's shape on 400 of 400 draws: `#x+#y` gives 1 (125), `#x^#+#xy` gives 2 (100), `#x^#+#xy^#` gives 3 (107), `x^#+#x` gives `not homogeneous` (68); no shape has two answers. The question prescribes a scale test at one point (`$(1,3)$`, `$t=2$`), which proves no degree: an equation `f(2·1, 2·3) = 2^d f(1, 3)` at one point says nothing about the other points. A Lean record of the one-point equation would certify the copy; a record of the full identity would state a degree the printed exponent already gives. |
| B-3 | A recognition stage whose answer names a route is RL's job (§6.2); the sibling asks for the value only, or the route is chosen in RL. | **blocks the stage** (13.16, `none`) | Every answer starts with a tactic name: `sq_nonneg: #` 152, `engel: #` 130, `am_gm: #` 118 (:782-:835). A Lean statement holds a value, not a route, so the route part has no statement (recognition C-1). |
| B-4 | A point is written with its coordinates named, `(x,y,z)=(7,3,4)`. | does not block | 96/400 draws of 13.12 write "at $(7,3,4)$" (:650). The op reads the bare triple in the expression's letter order x, y, z, which the other three templates state; the Schur expression is symmetric, so no reading changes the value, and the op refuses a bare tuple when the letters are not in alphabetical order. |
| B-5 | A template that names a method (the sum-of-squares form) gets a record that uses it, or does not name it. | does not block | 181/400 draws of 13.13 say "Using its sum-of-squares form" (:679) or "via its SOS form" (:680). The Lean record pins the same value by `decide +kernel` over ℤ, a closed evaluation; it does not restate `((a−b)²+(b−c)²+(c−a)²)/2`. The model file's §10 question 1 (technique words against the Lean proof) is the same open question. |

## 9. Conventions and wording numbers

| id | convention | reason | rejected alternative |
|---|---|---|---|
| F-1 | One lane block per substage lists all seven lanes. | The generator draws the lane label apart from the template (one template group per substage), so every lane draws the same questions; one block keeps one op line per template for all of them. | One block per lane: seven copies of the same op lines. |
| F-2 | 13.10 declares `wording: 0`. Two templates state `$x,y>0$` (:587, :590; 196/400 draws), a condition on the letters x and y; the record replaces the letters by the stated positive values, so the condition holds by evaluation and its 0 has no place in a closed statement. No draw of seeds 1-400 states a value 0 for a, b, x or y (0 of 400), so the exemption hides no given. | STYLE.md §8.4.1 (`wording:` with a reason). | Writing `0 < 8 ∧ 0 < 2 ∧` before the evaluation: a hypothesis about numerals, which `norm_num` proves and the question does not ask. |
| F-3 | 13.10, 13.11 and 13.15 are typed `rational` (comparator) over ℚ; 13.12 and 13.13 are `int` over ℤ. | The 13.10 gap, the 13.11 gap and the 13.15 slack are rational for some inputs (`a=1, b=3, x=2, y=1` gives 25/2; `p=-4, q=3` gives 49/4; `(2,5)` gives 9/4); the generator draws only integer values, but the op must not depend on that. Those three bodies were kernel-checked (`ignored/spec03/w-i13/unreached/`). | `int`: a fractional draw would be unreadable as a guess (`guess_unreadable`). |
| F-4 | 13.15 declares `pairs=tuple`. | `(x,y)=(2,12)` is a point; the transcriber reads a bare pair as residue `pair-or-interval` unless the lane says which. | None: without it the point is unreadable. |
| F-5 | 13.12 declares `functions=none`. | `x(x-y)` is a product; without the declaration the transcriber may read `x(` as a call. | None. |
| F-6 | 13.9's value set is over ℝ and names the question's letters. | The extremum is over real x, y; STYLE.md §5.2 keeps the question's names. | ℚ: the minimum over ℚ is the same here, but the question's domain is the reals. |

## 10. Lint

```text
$ ./.venv/bin/python scripts/trace_design/lint_records.py --jobs 2 \
    docs/specs/02-track-b-curriculum-and-rl/traces/band-13-inequalities/inequality-expansion.md \
    docs/specs/02-track-b-curriculum-and-rl/traces/band-14-functional-equations/functional-equation-expansion.md
  band-13-inequalities/inequality-expansion.md: python 0/0 pass, lean 46/46 pass, beside exemplars 0/0 pass, controls 0/0 pass
  band-14-functional-equations/functional-equation-expansion.md: python 0/0 pass, lean 60/60 pass, beside exemplars 0/0 pass, controls 0/0 pass
== coverage: {'rows': 120, 'record': 98, 'beside': 0, 'none': 22, 'lean_lanes': 98, 'python_draws': 0, 'python_programs': 0, 'lean_probes': 58}
SUMMARY PASS (v2 rules): admissible records 106 (106 pass, 0 fail; python 0/0, lean 106/106), beside design exemplars (NOT admissible) 0/0, controls 0/0, violations 0
```

## 11. Not verified

- **Admitted bodies past the pins.** 40 records (one per stage, op line and outcome) and 10 forms seeds 1-400
  never draw were kernel-checked directly; admission kernel-checks every admitted body, and §10 is the lint
  over every record of this file. No other check covers a body.
- **Technique words** (B-5). Whether a question that says "via its SOS form" may get an evaluation proof is
  The maintainer's open question 1 of the model file; this file does not settle it.
- **Kernel time.** Per-theorem time against the 10 s budget was not measured; every probe file of 2 to 4
  theorems took 3.3 to 3.6 s wall on the shared 3070, Mathlib import included.
