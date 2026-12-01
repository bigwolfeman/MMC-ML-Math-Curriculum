# Trace family: functional-equation strategy (band 14)

Status: PILOT (2026-09-29, H4). One substage of this module is built: 14.3
(injective, surjective and bijective lookups), three Lean lanes. The other
seven substages are `none` until a later pass builds them. Lint result in
§10.

Op lanes: migrated

The three 14.3 lanes are Lean op lanes (Spec 03 T-502, S3-LN 2026-10-01):
each `op:` line names a Lean op of `ops/lean.py` (`LEAN_OPS`), which reads
its arguments from the transcribed question and builds the statement, the
proof (a named recipe) and the theorems checked beside `t`. Seeds 1-400 and
the 11 rare `injective_collapse` surfaces of §11: every body, `u` and `ht` is
byte for byte the one the template lanes wrote, and 0 answers changed
(`ignored/spec03/s3-ln/t403.py`, `t403_rare.py`).

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract:
[STYLE.md](../STYLE.md) v2.7. Author: H4 (2026-09-29). Measured at the
working tree, SmolLM2-135M tokenizer, difficulty 1.0.

A **trace family** is a set of substages whose tool record has the same
shape up to parameters. One family, one file.

## 1. Substages covered

Generator module: `src/olympiad_data/generators/algebra/functional_equation_strategy.py`
(`dump_lanes.py --list-module algebra/functional_equation_strategy.py`: 14.1
to 14.8). Each substage registers one generator. Lanes and draw counts are
seeds 1-400.

| id | generator | lanes (draws of 400) |
|---|---|---|
| 14.1 | `plug_identity_values_14_1` | zero_reveals_constant 149, positive_domain_legality 120, integer_codomain_check 131 |
| 14.2 | `compare_substitutions_14_2` | shift_difference_telescopes 149, backward_shift_legality 120, two_anchor_linear_value 131 |
| 14.3 | `injective_surjective_14_3` | injective_collapse 149, surjective_missing_preimage 131, bijective_inverse_lookup 120 |
| 14.4 | `parity_additivity_14_4` | additive_integer_value 182, zero_from_additivity 57, odd_function_negation 161 |
| 14.5 | `constrained_cauchy_14_5` | multiplicative_from_addition 302, zero_solution_degeneracy 57, nonzero_f0_forced 41 |
| 14.6 | `finite_domain_table_14_6` | compose_two_tables 100, iterate_finite_table 109, fixed_point_orbit 97, inverse_table_lookup 94 |
| 14.7 | `branch_constraints_14_7` | piecewise_continuity_parameter 182, domain_gap_reject 57, piecewise_branch_value 161 |
| 14.8 | `prove_uniqueness_14_8` | linear_function_unique 209, affine_degeneracy_branch 191 |

## 0. Status and the tool decision

Band 14 is inside bands 9-30, where STYLE.md §6.1 fixes Lean. Python is not
allowed here (L04): band 14 is not one of the dual bands 15, 16, 20, 23, 31,
35. The brief asked whether a Python program could serve 14.3
`injective_collapse`. It cannot, for a reason beyond L04: the only Python
program for "$f(9x-7)=f(-x+9)$, solve for $x$" is
`sympy.solve(sympy.Eq(9 * x - 7, -x + 9), x)`, which drops `f` and the
injectivity hypothesis and performs the stage's own step (collapse the
arguments) by hand. The Lean statement keeps both: it takes
`h1 : Function.Injective f` and the equation `h2`, and the proof is
`h1 h2` followed by `linarith`, so the kernel checks that the step the stage
teaches is what gives the value.

The three statements, kernel-checked on the 3070 (scratch prototypes, then
through the linter in §10):

| lane | statement form | pinning (§5.4) |
|---|---|---|
| `injective_collapse` | `(f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) (h2 : f (L) = f (R)) : x = v` | `u` instantiates `f := id` at `x := v` |
| `surjective_missing_preimage` | `(f : ℕ → ℕ) (h1 : Set.MapsTo f D C) (h2 : Set.SurjOn f D C) (h3 : f i = a) (h4 : f j = b) : f k = v` | `u` instantiates `f` with the completed table |
| `bijective_inverse_lookup` | `(f : ℕ → ℕ) (h1 : Set.BijOn f D C)` (C the stated carrier, or the table's values), the table, `: {v ∈ D \| f v = t} = {p}` | `u` instantiates `f` with the table |

`f : ℕ → ℕ` with `Set.MapsTo`/`Set.SurjOn`/`Set.BijOn` on the stated finite
sets transcribes "a surjective $f:\{0,1,2\}\to\{0,1,2\}$" with the
question's own numbers. The alternative `f : Fin 3 → Fin 3` with
`Function.Surjective f` was rejected: no hole type reads a `Fin 3` value
(`lane_spec._parse_type` has ℕ ℤ ℚ ℝ and collections of them), so the hole
would need a cast `(f 1 : ℕ) = 2`, and the `3` of `Fin 3` states the set
through its size rather than as the question writes it.

## 2. Tool

`lean` for every lane of 14.3. No Python block (L04).

```coverage
module: algebra/functional_equation_strategy.py
stage | lane | tool | status | note
14.1 | zero_reveals_constant | lean | none | not built in the H4 pilot (§0)
14.1 | positive_domain_legality | lean | none | not built in the H4 pilot (§0)
14.1 | integer_codomain_check | lean | none | not built in the H4 pilot (§0)
14.2 | shift_difference_telescopes | lean | none | not built in the H4 pilot (§0)
14.2 | backward_shift_legality | lean | none | not built in the H4 pilot (§0)
14.2 | two_anchor_linear_value | lean | none | not built in the H4 pilot (§0)
14.3 | injective_collapse | lean | record | §0: the equation collapses by `h1 h2`; 23 surfaces, one per pair of side shapes the generator can draw
14.3 | surjective_missing_preimage | lean | record | excluded: template "Complete the finite onto table" states no codomain (§8 B-1)
14.3 | bijective_inverse_lookup | lean | record | §0: the answer is a lookup in the stated table (§8 B-2); three templates state no carrier, so their `h1` is `Set.BijOn` from the table's inputs onto its values
14.4 | additive_integer_value | lean | none | not built in the H4 pilot (§0)
14.4 | zero_from_additivity | lean | none | not built in the H4 pilot (§0)
14.4 | odd_function_negation | lean | none | not built in the H4 pilot (§0)
14.5 | multiplicative_from_addition | lean | none | not built in the H4 pilot (§0)
14.5 | zero_solution_degeneracy | lean | none | not built in the H4 pilot (§0)
14.5 | nonzero_f0_forced | lean | none | not built in the H4 pilot (§0)
14.6 | compose_two_tables | lean | none | not built in the H4 pilot (§0)
14.6 | iterate_finite_table | lean | none | not built in the H4 pilot (§0)
14.6 | fixed_point_orbit | lean | none | not built in the H4 pilot (§0)
14.6 | inverse_table_lookup | lean | none | not built in the H4 pilot (§0)
14.7 | piecewise_continuity_parameter | lean | none | not built in the H4 pilot (§0)
14.7 | domain_gap_reject | lean | none | not built in the H4 pilot (§0)
14.7 | piecewise_branch_value | lean | none | not built in the H4 pilot (§0)
14.8 | linear_function_unique | lean | none | not built in the H4 pilot (§0)
14.8 | affine_degeneracy_branch | lean | none | not built in the H4 pilot (§0)
```

Counts: 24 rows; 3 `record`, 0 `beside`, 22 `none`.

## 3. Current DSL record

14.3, seed 1 (`sample_stage.py`, the training path):

```text
An injective function satisfies $f(9x-7)=f(-x+9)$. Solve for $x$.
<|S|>
<|0|> given: f injective, f(9x−7)=f(−x+9)
<|1|> goal: x
<|2|> use: inj(f): f(a)=f(b) → a=b
<|3|> rw: 9x−7 = −x+9
<|4|> rw: 10x−16 = 0 → x = 8/5
<|5|> check: 9(8/5)−7 = −(8/5)+9 ✓
<|6|> answer: 8/5
<|/S|>
<|A|>
8/5
<|/A|>
```

## 5. Lane blocks and records

### 14.3 injective_collapse

The question writes each side as `kx±c` with the terms that are 0 left out
and `1x` written `x` (`_qlinear`). Seven side shapes, and the right side's
constant is the left side's coefficient, so 23 (left, right) pairs can be
drawn. Seeds 1-400 draw 12 of them (the rare ones need a coefficient of ±1
or 0 on both sides); 10 more first appear between seeds 457 and 4477, and
the 23rd (`$f(-x)=f(x-1)$`) has no draw by seed 20000. §11 says how the 11
surfaces without a coverage draw were checked. One surface per pair: the statement
writes the side as the question does (`f (-x + 9)`, `f (4 * x)`,
`f (-6)`), never `f (-1 * x + 9)` or `f (0 * x + -6)`. The proof is the
same on every surface: `h1 h2` collapses the equation, `linarith` solves the
linear one.

The op `injective_collapse(m1)` reads the `$f(…)=f(…)$` span (`declare:
functions=f`), so one op line covers all 23 surfaces: the statement prints
each side with `span_term`, as the question writes it. The template "If $f$
is one-to-one and $f(…)=f(…)$" writes `$f$` first, so its line takes `m2`.

Largest admitted record of seeds 1-400: seed 336, 130 tokens

```lane
stage: 14.3
lane: injective_collapse
tool: lean
kind: value
type: rational
hole-type: ℝ
declare: functions=f
op: search('is one-to-one and', q) => injective_collapse(m2)
op: injective_collapse(m1)
```

```record
stage: 14.3
lane: injective_collapse
seed: 336
source: sampler
tool: lean
kind: value
tokens: 130
---
If $f$ is one-to-one and $f(8x-3)=f(-5x+8)$, find $x$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) (h2 : f (8 * x - 3) = f (-5 * x + 8)) : x = 11 / 13 := by
  have h3 := h1 h2
  linarith
<|/tool|>
<|A|>11/13<|/A|><|endoftext|>
```

Records: seeds 1, 2, 4, 21, 66, 70, 221.

```record
stage: 14.3
lane: injective_collapse
seed: 1
source: sampler
tool: lean
kind: value
tokens: 118
---
An injective function satisfies $f(9x-7)=f(-x+9)$. Solve for $x$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) (h2 : f (9 * x - 7) = f (-x + 9)) : x = 8 / 5 := by
  have h3 := h1 h2
  linarith
<|/tool|>
<|A|>8/5<|/A|><|endoftext|>
```

```record
stage: 14.3
lane: injective_collapse
seed: 2
source: sampler
tool: lean
kind: value
tokens: 111
---
Use injectivity to solve $f(-7x-7)=f(3x-7)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) (h2 : f (-7 * x - 7) = f (3 * x - 7)) : x = 0 := by
  have h3 := h1 h2
  linarith
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 14.3
lane: injective_collapse
seed: 4
source: sampler
tool: lean
kind: value
tokens: 113
---
Given the one-to-one condition, solve the input equality in $f(-6)=f(4x)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) (h2 : f (-6) = f (4 * x)) : x = -3 / 2 := by
  have h3 := h1 h2
  linarith
<|/tool|>
<|A|>−3/2<|/A|><|endoftext|>
```

```record
stage: 14.3
lane: injective_collapse
seed: 21
source: sampler
tool: lean
kind: value
tokens: 112
---
Given the one-to-one condition, solve the input equality in $f(4x+4)=f(4)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) (h2 : f (4 * x + 4) = f 4) : x = 0 := by
  have h3 := h1 h2
  linarith
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 14.3
lane: injective_collapse
seed: 66
source: sampler
tool: lean
kind: value
tokens: 107
---
Given the one-to-one condition, solve the input equality in $f(4)=f(-2x)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) (h2 : f 4 = f (-2 * x)) : x = -2 := by
  have h3 := h1 h2
  linarith
<|/tool|>
<|A|>−2<|/A|><|endoftext|>
```

```record
stage: 14.3
lane: injective_collapse
seed: 70
source: sampler
tool: lean
kind: value
tokens: 102
---
Use injectivity to solve $f(5)=f(6x)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) (h2 : f 5 = f (6 * x)) : x = 5 / 6 := by
  have h3 := h1 h2
  linarith
<|/tool|>
<|A|>5/6<|/A|><|endoftext|>
```

```record
stage: 14.3
lane: injective_collapse
seed: 221
source: sampler
tool: lean
kind: value
tokens: 129
---
If $f$ is one-to-one and $f(4x-7)=f(7x+4)$, find $x$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) (h2 : f (4 * x - 7) = f (7 * x + 4)) : x = -11 / 3 := by
  have h3 := h1 h2
  linarith
<|/tool|>
<|A|>−11/3<|/A|><|endoftext|>
```

### 14.3 surjective_missing_preimage

`Set.SurjOn f D C` is "f is onto C from D" with the question's sets. Onto
gives an input `n ∈ D` with `f n = v` for the one value the two stated facts
do not hit; the two stated inputs map elsewhere, so `n` is the queried input.
The statement does not carry `Set.MapsTo f D C` (the "f : D → C" of the
question): onto-ness alone decides the value, the proof never uses the
codomain bound, and the kernel prints an unused-variable warning for such a
hypothesis, which would become the record's response (DESIGN-GUIDE N-15b;
S3-LQ, 2026-10-01: 99 of 99 admitted draws printed it before). The template
"Given surjective $f$ on $\{0,1,2\}$" states one set for both, so its op
line fills `D` and `C` from the same question numbers. The template "Complete the finite onto table
f(0)=1, f(2)=0 by filling in $f(1)$" states no codomain, and without it the
missing value is not determined: it is excluded (§8 B-1, 32 of 131 draws).
The op `onto_missing_value` takes 11 question numbers: the domain, the
codomain, the two stated facts and the queried input; the "on $\{0,1,2\}$"
line passes the domain numbers again as the codomain. Its proof is the recipe
`surjective_preimage`.

Largest admitted record of seeds 1-400: seed 9, 204 tokens

```lane
stage: 14.3
lane: surjective_missing_preimage
tool: lean
kind: value
type: int
hole-type: ℕ
op: search(' on \\$', q) => onto_missing_value(n1, n2, n3, n1, n2, n3, n4, n5, n6, n7, n8)
op: onto_missing_value(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11)
exclude: search('Complete the finite onto table', q)
```

Records: seeds 7, 9, 13, 36.

```record
stage: 14.3
lane: surjective_missing_preimage
seed: 7
source: sampler
tool: lean
kind: value
tokens: 203
---
A surjective $f:\{0,1,2\}\to\{0,1,2\}$ has f(0)=0, f(2)=1. Find $f(1)$.
<|tool|>lean
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : Set.SurjOn f {0, 1, 2} {0, 1, 2}) (h2 : f 0 = 0) (h3 : f 2 = 1) : f 1 = 2 := by
  obtain ⟨n, h4, h5⟩ := h1 (show (2 : ℕ) ∈ ({0, 1, 2} : Set ℕ) by simp)
  rcases h4 with rfl | rfl | rfl <;> simp_all
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 14.3
lane: surjective_missing_preimage
seed: 9
source: sampler
tool: lean
kind: value
tokens: 204
---
Use onto-ness for $f:\{0,1,2\}\to\{0,1,2\}$ with f(0)=2, f(2)=1 to find $f(1)$.
<|tool|>lean
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : Set.SurjOn f {0, 1, 2} {0, 1, 2}) (h2 : f 0 = 2) (h3 : f 2 = 1) : f 1 = 0 := by
  obtain ⟨n, h4, h5⟩ := h1 (show (0 : ℕ) ∈ ({0, 1, 2} : Set ℕ) by simp)
  rcases h4 with rfl | rfl | rfl <;> simp_all
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 14.3
lane: surjective_missing_preimage
seed: 13
source: sampler
tool: lean
kind: value
tokens: 195
---
Given surjective $f$ on $\{0,1,2\}$ with f(0)=1, f(1)=0, determine $f(2)$.
<|tool|>lean
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : Set.SurjOn f {0, 1, 2} {0, 1, 2}) (h2 : f 0 = 1) (h3 : f 1 = 0) : f 2 = 2 := by
  obtain ⟨n, h4, h5⟩ := h1 (show (2 : ℕ) ∈ ({0, 1, 2} : Set ℕ) by simp)
  rcases h4 with rfl | rfl | rfl <;> simp_all
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 14.3
lane: surjective_missing_preimage
seed: 36
source: sampler
tool: lean
kind: value
tokens: 204
---
Use onto-ness for $f:\{0,1,2\}\to\{0,1,2\}$ with f(1)=1, f(2)=2 to find $f(0)$.
<|tool|>lean
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : Set.SurjOn f {0, 1, 2} {0, 1, 2}) (h2 : f 1 = 1) (h3 : f 2 = 2) : f 0 = 0 := by
  obtain ⟨n, h4, h5⟩ := h1 (show (0 : ℕ) ∈ ({0, 1, 2} : Set ℕ) by simp)
  rcases h4 with rfl | rfl | rfl <;> simp_all
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

### 14.3 bijective_inverse_lookup

The table states `f` on all three inputs, so the preimage of the target is a
lookup: `{v ∈ D | f v = t} = {p}`, the separation form of STYLE.md §5.6 for
the points of a domain where a function takes a value. The set variable is
`x` where the question names it ("solve $f(x)=2$") and `v` otherwise
(§5.2). Only the first template states the carrier
($f:\{0,1,2\}\to\{0,1,2\}$); its domain is `D`. The other three state a
table and nothing else, so `D` is the table's inputs. The statement carries
the table and no `Set.BijOn`: the table decides the preimage without
bijectivity, the proof never uses it, and the kernel prints an
unused-variable warning for it, which would become the record's response
(DESIGN-GUIDE N-15; the question defect is D-39, §8 B-2; S3-LQ, 2026-10-01:
120 of 120 admitted draws printed it before). The `1` of `$f^{-1}(t)$` is
notation (`wording:`, §9). Three ops write the three surfaces:
`bijection_preimage` (the stated domain, the table and the target; the stated
codomain is not a premise of the lookup), `table_bijection_preimage` (the
"unique input" template states the target first, so its line passes `n1`
last) and `table_bijection_solve` (the set variable is the question's letter
`v2`). All three prove with the recipe `table_preimage`.

Largest admitted record of seeds 1-400: seed 19, 193 tokens

```lane
stage: 14.3
lane: bijective_inverse_lookup
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('preimage of', q) => bijection_preimage(n1, n2, n3, n7, n8, n9, n10, n11, n12, n13)
op: search('to solve', q) => table_bijection_solve(v2, n1, n2, n3, n4, n5, n6, n7)
op: search('f\\^\\{-1\\}', q) => table_bijection_preimage(n1, n2, n3, n4, n5, n6, n8)
op: search('unique input', q) => table_bijection_preimage(n2, n3, n4, n5, n6, n7, n1)
wording: 1
```

Records: seeds 5, 10, 19, 24, 37.

```record
stage: 14.3
lane: bijective_inverse_lookup
seed: 5
source: sampler
tool: lean
kind: value
tokens: 180
---
For the one-to-one, onto table f(0)=1, f(1)=0, f(2)=2, determine $f^{-1}(2)$.
<|tool|>lean
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : f 0 = 1) (h2 : f 1 = 0) (h3 : f 2 = 2) : {v ∈ ({0, 1, 2} : Set ℕ) | f v = 2} = {2} := by
  ext n
  constructor
  · rintro ⟨rfl | rfl | rfl, h4⟩ <;> simp_all
  · rintro rfl
    simp_all
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 14.3
lane: bijective_inverse_lookup
seed: 10
source: sampler
tool: lean
kind: value
tokens: 172
---
Find the unique input mapped to 1 by the bijection f(0)=0, f(1)=1, f(2)=2.
<|tool|>lean
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : f 0 = 0) (h2 : f 1 = 1) (h3 : f 2 = 2) : {v ∈ ({0, 1, 2} : Set ℕ) | f v = 1} = {1} := by
  ext n
  constructor
  · rintro ⟨rfl | rfl | rfl, h4⟩ <;> simp_all
  · rintro rfl
    simp_all
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 14.3
lane: bijective_inverse_lookup
seed: 19
source: sampler
tool: lean
kind: value
tokens: 193
---
A bijection $f:\{0,1,2\}\to\{0,1,2\}$ has f(0)=0, f(1)=1, f(2)=2. Find the preimage of 2.
<|tool|>lean
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : f 0 = 0) (h2 : f 1 = 1) (h3 : f 2 = 2) : {v ∈ ({0, 1, 2} : Set ℕ) | f v = 2} = {2} := by
  ext n
  constructor
  · rintro ⟨rfl | rfl | rfl, h4⟩ <;> simp_all
  · rintro rfl
    simp_all
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 14.3
lane: bijective_inverse_lookup
seed: 24
source: sampler
tool: lean
kind: value
tokens: 173
---
Use the finite bijection f(0)=1, f(1)=2, f(2)=0 to solve $f(x)=2$.
<|tool|>lean
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : f 0 = 1) (h2 : f 1 = 2) (h3 : f 2 = 0) : {x ∈ ({0, 1, 2} : Set ℕ) | f x = 2} = {1} := by
  ext n
  constructor
  · rintro ⟨rfl | rfl | rfl, h4⟩ <;> simp_all
  · rintro rfl
    simp_all
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 14.3
lane: bijective_inverse_lookup
seed: 37
source: sampler
tool: lean
kind: value
tokens: 193
---
A bijection $f:\{0,1,2\}\to\{0,1,2\}$ has f(0)=2, f(1)=0, f(2)=1. Find the preimage of 0.
<|tool|>lean
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : f 0 = 2) (h2 : f 1 = 0) (h3 : f 2 = 1) : {v ∈ ({0, 1, 2} : Set ℕ) | f v = 0} = {1} := by
  ext n
  constructor
  · rintro ⟨rfl | rfl | rfl, h4⟩ <;> simp_all
  · rintro rfl
    simp_all
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

## 8. Beside-stage requirements

Requirements for a corrected sibling stage (R1); the old stage is not
edited. B-1 blocks one template of one lane (excluded). The others do not
block the tool record, so the lanes keep status `record`. Each is filed for
the orchestrator's repair queue (run-first policy); none is fixed here.

| id | lane | requirement for the sibling stage | blocks? | evidence |
|---|---|---|---|---|
| B-1 | 14.3 `surjective_missing_preimage` | Every template states the codomain. "Complete the finite onto table f(0)=1, f(2)=0 by filling in $f(1)$" states neither domain nor codomain, and "onto" then fixes nothing: over the codomain {0, 1, 2, 3} no onto map exists, over {0, 1} the table is already onto and `f(1)` is free. | that template only: excluded | `functional_equation_strategy.py:400` (template 4 of the lane); 32 of 131 lane draws in seeds 1-400 (seed 11) |
| B-2 | 14.3 `bijective_inverse_lookup` | The answer is not read off the question. Every draw states the full table `f(0)=a, f(1)=b, f(2)=c` and asks for the input mapped to one of its values, so the answer is the argument written next to the target, and 3 answers (0, 1, 2) cover the lane (modal 44 of 120, 36.7%). The sibling states `f` in a form the lookup must compute (a rule, a composite, or an inverse of an inverse), or merges the lane into 14.6 `inverse_table_lookup`. | no | lane dump seeds 1-400: 120 draws, answers 0/1/2 only, the answer string is in the question on 120 of 120 |
| B-3 | 14.3 `surjective_missing_preimage` | The same small space: 3 answers, modal 50 of 131 (38.2%), every draw a permutation of {0, 1, 2} with one entry hidden. The sibling widens the carrier (4 to 6 elements) so the missing value is not guessable at one in three. | no | lane dump seeds 1-400 |
| B-4 | 14.3 `bijective_inverse_lookup` | Three of four templates never state the carrier ("the finite bijection f(0)=…", "the one-to-one, onto table …", "the unique input mapped to t by the bijection …"). The answer does not need it, but "onto" and "bijection" then only say that the table is a bijection onto its own values, which is what the Lean record states (`Set.BijOn` from the listed inputs onto the listed values). The sibling states the carrier in every template. | no | templates 2-4 of the lane, 95 of 120 draws |

## 9. Conventions and wording numbers

- `wording: 1` in the `bijective_inverse_lookup` block is the exponent of
  $f^{-1}(t)$ in the template "determine $f^{-1}(t)$": notation for the
  inverse, not a given. The number 1 is also a table input on every draw of
  the lane; those draws still carry it through a bound slot (`#9`).
- The domain `{0, 1, 2}` of the bijective and surjective lanes is always the
  set the question writes (or the table's inputs); the `u` witnesses build
  `f` as `[f 0, f 1, f 2].getD n 0`, which relies on that domain being `0, 1,
  2` in order. Every draw of seeds 1-400 has it (the generator's `_PERMS3`).

## 10. Lint

`OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= PYTHONPATH=src flock /tmp/olympiad-phaseB-local.lock ./.venv/bin/python scripts/trace_design/lint_records.py --jobs 2 docs/specs/02-track-b-curriculum-and-rl/traces/band-14-functional-equations/functional-equation-strategy.md` (2026-09-29, H4):

```text
== coverage: {'rows': 24, 'record': 3, 'beside': 0, 'none': 21, 'lean_lanes': 3, 'python_draws': 0, 'python_programs': 0, 'lean_probes': 55}
SUMMARY PASS (v2 rules): admissible records 16 (16 pass, 0 fail; python 0/0, lean 16/16), beside design exemplars (NOT admissible) 0/0, controls 0/0, violations 0
```

The Lean bodies and probes came from the MAC-checked cache of an earlier
run on the 3070 in the same session. Admission over seeds 1-400 kernel-checked
211 distinct Lean bodies on the 3070 afresh: 0 failed, 368 draws admitted,
32 excluded (the codomain-less template).

## 11. Not verified

- Seeds 1-400 draw 12 of the 23 `injective_collapse` surfaces, so L84-L86
  check only those 12 surfaces on coverage draws. The other 11 were
  kernel-checked (`t`, `u`, `ht`) on the 3070 outside the linter, on real
  draws at seeds 457, 505, 515, 768, 815, 890, 1047, 1877, 3381 and 4477, and
  on one constructed question for surface 19 (`$f(-x)=f(x-1)$`, answer 1/2),
  whose first draw is past seed 20000: all 11 ok
  (`scratchpad/h4/check_surfaces.py`). They have no record in this file.
  The op lane was checked on the same 11 (2026-09-30,
  `ignored/spec03/s3-ln/t403_rare.py`): every body, `u` and `ht` equals the
  template lane's and the kernel accepts all 11.
- The surjective and bijective records print the unused-variable linter
  warning on `h1` (`Set.MapsTo` and `Set.BijOn` are stated and not used).
  Under Spec 03 R-1 that warning is the record's `<tool_response>`, word for
  word: 219 of 368 admitted records of seeds 1-400 carry it.
- The bijective statement holds `h1 : Set.BijOn …`, which the proof does not
  need: the question is a lookup (§8 B-2). The record transcribes the
  question; it does not teach a use of bijectivity.
- The `exclude:` of the codomain-less surjective template (32 of 131 draws)
  is a judgment, not a maintainer ruling.
- No training run has used these records.
