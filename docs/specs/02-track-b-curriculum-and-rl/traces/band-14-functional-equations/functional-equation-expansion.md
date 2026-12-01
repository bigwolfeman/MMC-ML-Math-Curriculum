# Trace family: functional-equation expansion (band 14, 14.9-14.16)

Status: built (W-I13, 2026-10-08). Seven of the eight substages are Lean op lanes; 14.16 is `none` with the
measured reason (§8 B-3). Lint result in §10.

Op lanes: migrated

Every lane block below states `op:` lines of `tool_records/ops/lean_inequality.py`. Each op reads its numbers
and spans from the transcribed question, computes the value (or decides the outcome), and refuses a guess the
question does not give (`value_disagrees`, `verdict_disagrees`), so a false statement never reaches the kernel.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md), [Spec 03](../../../03-tool-program-compiler.md).
Contract: [STYLE.md](../STYLE.md) v3.0. Author: W-I13. Date: 2026-10-08. Measured at a5a25a8, difficulty 1.0,
seeds 1-400 (`ignored/spec03/w-i13/census.md`).

## 1. Substages covered

Generator module: `src/olympiad_data/generators/algebra/olympiad_expansion.py`, band 14 (14.9 to 14.16; the
module's bands 12, 13 and 22 are other families). Each substage registers one generator. The generator draws
the lane label (a stratum) apart from the question template, so every lane of a substage draws every template:
one template group per substage, and one lane block per substage that lists all eight lanes. Draws of 400:
domain 47, core 53, degenerate 53, finite 42, edge 56, surj 55, reject 47, unique 47.

| id | generator | templates | distinct answers | answer split |
|---|---|---|---|---|
| 14.9 | `substitution_dependency_graph_14_9` | 4 | 168 | values |
| 14.10 | `surjective_preimage_picking_14_10` | 4 | 4 | `0` 133, `1` 112, `2` 93, `no preimage` 62 |
| 14.11 | `constant_zero_identity_degeneracy_14_11` | 3 | 68 | values |
| 14.12 | `composition_iteration_14_12` | 3 | 70 | values |
| 14.13 | `domain_specific_fe_14_13` | 3 | 27 | 338 values, `undefined` 62 |
| 14.14 | `existence_uniqueness_fe_14_14` | 3 | 22 | values |
| 14.15 | `multi_branch_fe_parameters_14_15` | 3 | 225 | values |
| 14.16 | `fe_recognition_distractors_14_16` | 9 | 57 | `table_lookup: #` 213, `iterate_base: #` 187 |

```coverage
module: algebra/olympiad_expansion.py
stages: 14.9 14.10 14.11 14.12 14.13 14.14 14.15 14.16
stage | lane | tool | status | note
14.9 | domain | lean | record | `f(x+y) = f(x) + c y` at x = 0 gives `f(q) = f(0) + c q` (§2)
14.9 | core | lean | record | as 14.9 domain
14.9 | degenerate | lean | record | as 14.9 domain
14.9 | finite | lean | record | as 14.9 domain
14.9 | edge | lean | record | as 14.9 domain
14.9 | surj | lean | record | as 14.9 domain
14.9 | reject | lean | record | as 14.9 domain
14.9 | unique | lean | record | as 14.9 domain
14.10 | domain | lean | record | the preimage set of a stated table, `= {p}` or `= ∅` (`no preimage`) (§2)
14.10 | core | lean | record | as 14.10 domain
14.10 | degenerate | lean | record | as 14.10 domain
14.10 | finite | lean | record | as 14.10 domain
14.10 | edge | lean | record | as 14.10 domain
14.10 | surj | lean | record | as 14.10 domain
14.10 | reject | lean | record | as 14.10 domain
14.10 | unique | lean | record | as 14.10 domain
14.11 | domain | lean | record | the additive candidate's value; the constant one fails at (0, 0) (§2)
14.11 | core | lean | record | as 14.11 domain
14.11 | degenerate | lean | record | as 14.11 domain
14.11 | finite | lean | record | as 14.11 domain
14.11 | edge | lean | record | as 14.11 domain
14.11 | surj | lean | record | as 14.11 domain
14.11 | reject | lean | record | as 14.11 domain
14.11 | unique | lean | record | as 14.11 domain
14.12 | domain | lean | record | `f n = n + b` on ℤ by induction, then the third iterate (§2)
14.12 | core | lean | record | as 14.12 domain
14.12 | degenerate | lean | record | as 14.12 domain
14.12 | finite | lean | record | as 14.12 domain
14.12 | edge | lean | record | as 14.12 domain
14.12 | surj | lean | record | as 14.12 domain
14.12 | reject | lean | record | as 14.12 domain
14.12 | unique | lean | record | as 14.12 domain
14.13 | domain | lean | record | `f(2^k) = k f(2)` on (0, ∞), or `undefined` at a query outside it (§2)
14.13 | core | lean | record | as 14.13 domain
14.13 | degenerate | lean | record | as 14.13 domain
14.13 | finite | lean | record | as 14.13 domain
14.13 | edge | lean | record | as 14.13 domain
14.13 | surj | lean | record | as 14.13 domain
14.13 | reject | lean | record | as 14.13 domain
14.13 | unique | lean | record | as 14.13 domain
14.14 | domain | lean | record | `f n = n + b` on ℤ by induction, then the value (§2)
14.14 | core | lean | record | as 14.14 domain
14.14 | degenerate | lean | record | as 14.14 domain
14.14 | finite | lean | record | as 14.14 domain
14.14 | edge | lean | record | as 14.14 domain
14.14 | surj | lean | record | as 14.14 domain
14.14 | reject | lean | record | as 14.14 domain
14.14 | unique | lean | record | as 14.14 domain
14.15 | domain | lean | record | the parity map iterated twice, each step by the branch its parity selects (§2)
14.15 | core | lean | record | as 14.15 domain
14.15 | degenerate | lean | record | as 14.15 domain
14.15 | finite | lean | record | as 14.15 domain
14.15 | edge | lean | record | as 14.15 domain
14.15 | surj | lean | record | as 14.15 domain
14.15 | reject | lean | record | as 14.15 domain
14.15 | unique | lean | record | as 14.15 domain
14.16 | domain | lean | none | the answer starts with a move name (table_lookup, iterate_base) on 400 of 400 draws: selection is RL's job, and a Lean statement holds no move (§8 B-3)
14.16 | core | lean | none | §8 B-3
14.16 | degenerate | lean | none | §8 B-3
14.16 | finite | lean | none | §8 B-3
14.16 | edge | lean | none | §8 B-3
14.16 | surj | lean | none | §8 B-3
14.16 | reject | lean | none | §8 B-3
14.16 | unique | lean | none | §8 B-3
```

## 2. Tool

`lean` for every lane (band 14 is inside bands 9-30, STYLE.md §6.1; Python is refused, L04). The function is a
binder and the question's equations are its hypotheses, in question order (§5.2). The statement holds the
value the question asks for, and `u` instantiates the function with a witness that meets every hypothesis:
`(h g …).symm.trans (t g …)`. Statement forms, each kernel-checked on the 3070 before its op was written
(`ignored/spec03/w-i13/lean_probe/`):

| stage | statement | proof | `u` witness |
|---|---|---|---|
| 14.9 | `(f : ℝ → ℝ) (h1 : ∀ x y : ℝ, f (x + y) = f x + c * y) (h2 : f 0 = b) : f q = v` | `have h3 := h1 0 q`, `rw [zero_add, h2] at h3`, `linarith` | `fun x : ℝ => c * x + b` |
| 14.10 | `(f : ℕ → ℕ) (h1 : f 0 = …) (h2 : f 1 = …) (h3 : f 2 = …) : {t ∈ ({0, 1, 2} : Set ℕ) \| f t = c} = {p}` or `= ∅` | one case per input (`ext`, `rintro ⟨rfl \| rfl \| rfl, h4⟩ <;> simp_all`) | the table as a list |
| 14.11 | `(f : ℝ → ℝ) (h1 : (∀ x : ℝ, f x = s * x) ∨ ∀ x : ℝ, f x = c) (h2 : ∀ x y : ℝ, f (x + y) = f x + f y) : f q = v` | `rcases h1`; the constant case meets `h2 0 0` and fails by `norm_num` | `fun x : ℝ => s * x` |
| 14.12, 14.14 | `(f : ℤ → ℤ) (h1 : ∀ x : ℤ, f (x + 1) = f x + 1) (h2 : f 0 = b) : f (f (f q)) = v` (or `f q = v`) | `have h3 : ∀ n : ℤ, f n = n + b` by `Int.induction_on`, then `simp only [h3]`, `norm_num` | `fun x : ℤ => x + b` |
| 14.13 | `(f : ℝ → ℝ) (h1 : ∀ x y : ℝ, 0 < x → 0 < y → f (x * y) = f x + f y) (h2 : f 2 = a) : f (2^k) = k a`, or `¬ ∃ v : ℝ, ∀ f : ℝ → ℝ, … → f q = v` (`undefined`) | k − 1 instances of `h1`, `norm_num [h2]`, `linarith`; `undefined`: the witness `if 0 < x then a·log₂ x else v + 1` | `fun x : ℝ => a * Real.logb 2 x` |
| 14.15 | `(f : ℤ → ℤ) (h1 : f = fun n : ℤ => if Even n then n / 2 else 3 * n + 1) : f (f q) = v` | `subst h1`, `decide +kernel` | `f` by `rfl` |

14.10 states no codomain hypothesis: the table states `f` on every input of the domain, so the lookup needs
none, and a hypothesis the proof never uses is a kernel warning in the response (DESIGN-GUIDE N-15b). The op
still checks that the stated domain is the table's inputs and that the stated codomain holds the table's values
and the target. 14.12 and 14.14 read the function as `ℤ → ℤ`: the question states no domain (§8 B-4), and every
value it asks for is an integer the law reaches from 0. 14.13's `undefined` is a closed statement: no value is
`f(q)` for every function that meets the hypotheses, because the hypotheses say nothing at q ≤ 0.

14.15 states the two branches as one function, `if Even n then n / 2 else 3 * n + 1`, bound by its defining
equation (§5.2: `f` is used at every step). The first form was one hypothesis per branch,
`∀ n : ℤ, Even n → f n = n / 2` and `∀ n : ℤ, Odd n → f n = 3 * n + 1`, with one `rw` per step. It was
rejected after the kernel check: when the start is a multiple of 4, both steps take the even branch, the odd
hypothesis is unused, and its warning is a non-empty response (seed 3, `f(f(68))`; DESIGN-GUIDE N-15b). The
template "$f(n)=n/2$ or $3n+1$ by parity" does not say which branch is the even one; n/2 is an integer only
for even n, so a map ℤ → ℤ has one reading (§8 B-5).

The successor case of the 14.12 and 14.14 induction is `linarith [h1 k]` (the law at k), not `rw [h1, ih]`
then `ring`. The `rw` form passed the 40 pins and failed the lint on two records (14.12 seed 29 and 14.14 seed
29, base `f(0)=1`): there `rw` closes the goal by `rfl`, and the `ring` after it is the error "No goals to be
solved". `linarith` closes the goal on every base.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 14.13 --seeds 2`, SmolLM2 token count as
printed.

```text
===== seed 2  generator 0 domain_specific_fe_14_13  lane core  tokens 125  answer 'undefined'
Given $f(xy)=f(x)+f(y)$ on the positive reals and $f(2)=5$, find $f(-2)$.
<|S|>
<|0|> given: f:R⁺→R, f(xy)=f(x)+f(y), f(2)=5
<|1|> goal: f(−2)
<|2|> route: domain_gate
<|3|> gate: −2>0 ✗
<|4|> qed: −2∉R⁺ → f(−2) undefined
<|5|> answer: undefined
<|/S|>
<|A|>
undefined
<|/A|>
```

The DSL trace gates the query on the domain; the Lean record of the same draw (§5, 14.13) states that no value
is `f(-2)` for every function the hypotheses allow, and proves it with one such function that misses any
candidate value.

## 5. Lane blocks and records

### 14.9 additive shift

Largest admitted record of seeds 1-400: seed 216, 150 tokens.

```lane
stage: 14.9
lane: domain core degenerate finite edge surj reject unique
tool: lean
kind: value
type: int
hole-type: ℝ
declare: functions=f
op: additive_shift_value(m1, m2, m3)
```

```record
stage: 14.9
lane: domain
seed: 1
source: sampler
tool: lean
kind: value
tokens: 146
---
Use the substitution law $f(x+y)=f(x)+3y$ with $f(0)=-1$ to evaluate $f(-9)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, f (x + y) = f x + 3 * y) (h2 : f 0 = -1) : f (-9) = -28 := by
  have h3 := h1 0 (-9)
  rw [zero_add, h2] at h3
  linarith
<|/tool|>
<|A|>−28<|/A|><|endoftext|>
```

```record
stage: 14.9
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 142
---
Given $f(x+y)=f(x)+7y$ and $f(0)=-4$, find $f(12)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, f (x + y) = f x + 7 * y) (h2 : f 0 = -4) : f 12 = 80 := by
  have h3 := h1 0 12
  rw [zero_add, h2] at h3
  linarith
<|/tool|>
<|A|>80<|/A|><|endoftext|>
```

```record
stage: 14.9
lane: degenerate
seed: 3
source: sampler
tool: lean
kind: value
tokens: 142
---
$f(x+y)=f(x)+4y$ for all reals, and $f(0)=2$. Find $f(8)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, f (x + y) = f x + 4 * y) (h2 : f 0 = 2) : f 8 = 34 := by
  have h3 := h1 0 8
  rw [zero_add, h2] at h3
  linarith
<|/tool|>
<|A|>34<|/A|><|endoftext|>
```

```record
stage: 14.9
lane: finite
seed: 5
source: sampler
tool: lean
kind: value
tokens: 143
---
$f(x+y)=f(x)+2y$ for all reals, and $f(0)=5$. Find $f(-5)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, f (x + y) = f x + 2 * y) (h2 : f 0 = 5) : f (-5) = -5 := by
  have h3 := h1 0 (-5)
  rw [zero_add, h2] at h3
  linarith
<|/tool|>
<|A|>−5<|/A|><|endoftext|>
```

```record
stage: 14.9
lane: edge
seed: 6
source: sampler
tool: lean
kind: value
tokens: 149
---
Use the substitution law $f(x+y)=f(x)+6y$ with $f(0)=-8$ to evaluate $f(-12)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, f (x + y) = f x + 6 * y) (h2 : f 0 = -8) : f (-12) = -80 := by
  have h3 := h1 0 (-12)
  rw [zero_add, h2] at h3
  linarith
<|/tool|>
<|A|>−80<|/A|><|endoftext|>
```

```record
stage: 14.9
lane: surj
seed: 7
source: sampler
tool: lean
kind: value
tokens: 149
---
$f(x+y)=f(x)+8y$ for all reals, and $f(0)=-8$. Find $f(-10)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, f (x + y) = f x + 8 * y) (h2 : f 0 = -8) : f (-10) = -88 := by
  have h3 := h1 0 (-10)
  rw [zero_add, h2] at h3
  linarith
<|/tool|>
<|A|>−88<|/A|><|endoftext|>
```

```record
stage: 14.9
lane: reject
seed: 9
source: sampler
tool: lean
kind: value
tokens: 146
---
$f(x+y)=f(x)+6y$ for all reals, and $f(0)=-5$. Find $f(-7)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, f (x + y) = f x + 6 * y) (h2 : f 0 = -5) : f (-7) = -47 := by
  have h3 := h1 0 (-7)
  rw [zero_add, h2] at h3
  linarith
<|/tool|>
<|A|>−47<|/A|><|endoftext|>
```

```record
stage: 14.9
lane: unique
seed: 17
source: sampler
tool: lean
kind: value
tokens: 141
---
Given $f(x+y)=f(x)+7y$ and $f(0)=0$, find $f(-7)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, f (x + y) = f x + 7 * y) (h2 : f 0 = 0) : f (-7) = -49 := by
  have h3 := h1 0 (-7)
  rw [zero_add, h2] at h3
  linarith
<|/tool|>
<|A|>−49<|/A|><|endoftext|>
```

```record
stage: 14.9
lane: degenerate
seed: 216
source: sampler
tool: lean
kind: value
tokens: 150
---
$f(x+y)=f(x)+9y$ for all reals, and $f(0)=6$. Find $f(-12)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, f (x + y) = f x + 9 * y) (h2 : f 0 = 6) : f (-12) = -102 := by
  have h3 := h1 0 (-12)
  rw [zero_add, h2] at h3
  linarith
<|/tool|>
<|A|>−102<|/A|><|endoftext|>
```



























### 14.10 preimage in a stated table

Largest admitted record of seeds 1-400: seed 2, 196 tokens.

```lane
stage: 14.10
lane: domain core degenerate finite edge surj reject unique
tool: lean
kind: value verdict
type: int
hole-type: ℕ
type: no preimage => label
declare: functions=f
op: search('^Given', q) => table_preimage_or_none(m2, n1, n2, n3, n4, n5, n6)
op: search('^Solve', q) => table_preimage_or_none(m1, n2, n3, n4, n5, n6, n7)
op: table_preimage_or_none(m3, n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12)
```

```record
stage: 14.10
lane: core
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 196
---
For $f:\{0,1,2\}\to\{0,1,2\}$ with f(0)=0, f(1)=2, f(2)=2, find $t$ such that $f(t)=1$.
<|tool|>lean
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : f 0 = 0) (h2 : f 1 = 2) (h3 : f 2 = 2) : {t ∈ ({0, 1, 2} : Set ℕ) | f t = 1} = ∅ := by
  ext n
  constructor
  · rintro ⟨rfl | rfl | rfl, h4⟩ <;> simp_all
  · intro h4
    exact h4.elim
<|/tool|>
<|A|>no preimage<|/A|><|endoftext|>
```

```record
stage: 14.10
lane: degenerate
seed: 4
source: sampler
tool: lean
kind: value
tokens: 196
---
For $f:\{0,1,2\}\to\{0,1,2\}$ with f(0)=0, f(1)=1, f(2)=2, find $t$ such that $f(t)=1$.
<|tool|>lean
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : f 0 = 0) (h2 : f 1 = 1) (h3 : f 2 = 2) : {t ∈ ({0, 1, 2} : Set ℕ) | f t = 1} = {1} := by
  ext n
  constructor
  · rintro ⟨rfl | rfl | rfl, h4⟩ <;> simp_all
  · rintro rfl
    simp_all
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 14.10
lane: surj
seed: 7
source: sampler
tool: lean
kind: value
tokens: 196
---
$f:\{0,1,2\}\to\{0,1,2\}$ is given by f(0)=2, f(1)=0, f(2)=1. Find $t$ with $f(t)=0$.
<|tool|>lean
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : f 0 = 2) (h2 : f 1 = 0) (h3 : f 2 = 1) : {t ∈ ({0, 1, 2} : Set ℕ) | f t = 0} = {1} := by
  ext n
  constructor
  · rintro ⟨rfl | rfl | rfl, h4⟩ <;> simp_all
  · rintro rfl
    simp_all
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 14.10
lane: finite
seed: 23
source: sampler
tool: lean
kind: value
tokens: 179
---
Given f(0)=1, f(1)=2, f(2)=0, determine $t$ with $f(t)=2$ (or state none exists).
<|tool|>lean
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : f 0 = 1) (h2 : f 1 = 2) (h3 : f 2 = 0) : {t ∈ ({0, 1, 2} : Set ℕ) | f t = 2} = {1} := by
  ext n
  constructor
  · rintro ⟨rfl | rfl | rfl, h4⟩ <;> simp_all
  · rintro rfl
    simp_all
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 14.10
lane: unique
seed: 25
source: sampler
tool: lean
kind: value
tokens: 173
---
Solve $f(t)=1$ for the finite map f(0)=1, f(1)=2, f(2)=0.
<|tool|>lean
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : f 0 = 1) (h2 : f 1 = 2) (h3 : f 2 = 0) : {t ∈ ({0, 1, 2} : Set ℕ) | f t = 1} = {0} := by
  ext n
  constructor
  · rintro ⟨rfl | rfl | rfl, h4⟩ <;> simp_all
  · rintro rfl
    simp_all
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 14.10
lane: reject
seed: 40
source: sampler
tool: lean
kind: value
tokens: 179
---
Given f(0)=1, f(1)=0, f(2)=2, determine $t$ with $f(t)=0$ (or state none exists).
<|tool|>lean
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : f 0 = 1) (h2 : f 1 = 0) (h3 : f 2 = 2) : {t ∈ ({0, 1, 2} : Set ℕ) | f t = 0} = {1} := by
  ext n
  constructor
  · rintro ⟨rfl | rfl | rfl, h4⟩ <;> simp_all
  · rintro rfl
    simp_all
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 14.10
lane: domain
seed: 87
source: sampler
tool: lean
kind: value
tokens: 179
---
Given f(0)=1, f(1)=0, f(2)=2, determine $t$ with $f(t)=1$ (or state none exists).
<|tool|>lean
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : f 0 = 1) (h2 : f 1 = 0) (h3 : f 2 = 2) : {t ∈ ({0, 1, 2} : Set ℕ) | f t = 1} = {0} := by
  ext n
  constructor
  · rintro ⟨rfl | rfl | rfl, h4⟩ <;> simp_all
  · rintro rfl
    simp_all
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 14.10
lane: edge
seed: 91
source: sampler
tool: lean
kind: value
tokens: 173
---
Solve $f(t)=1$ for the finite map f(0)=1, f(1)=0, f(2)=2.
<|tool|>lean
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : f 0 = 1) (h2 : f 1 = 0) (h3 : f 2 = 2) : {t ∈ ({0, 1, 2} : Set ℕ) | f t = 1} = {0} := by
  ext n
  constructor
  · rintro ⟨rfl | rfl | rfl, h4⟩ <;> simp_all
  · rintro rfl
    simp_all
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

























### 14.11 the additive survivor

Largest admitted record of seeds 1-400: seed 17, 207 tokens.

```lane
stage: 14.11
lane: domain core degenerate finite edge surj reject unique
tool: lean
kind: value
type: int
hole-type: ℝ
declare: functions=f
op: search('^Only one', q) => additive_survivor(m1, m2, m3)
op: additive_survivor_stated(m1, m2, m3, m4)
```

```record
stage: 14.11
lane: domain
seed: 1
source: sampler
tool: lean
kind: value
tokens: 192
---
Only one of $f(x)=-7x$, $f(x)=-5$ is additive. Evaluate that survivor at $-6$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : (∀ x : ℝ, f x = -7 * x) ∨ ∀ x : ℝ, f x = -5) (h2 : ∀ x y : ℝ, f (x + y) = f x + f y) : f (-6) = 42 := by
  rcases h1 with h3 | h3
  · rw [h3]
    norm_num
  · have h4 := h2 0 0
    rw [add_zero, h3] at h4
    norm_num at h4
<|/tool|>
<|A|>42<|/A|><|endoftext|>
```

```record
stage: 14.11
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 206
---
Test $f(x)=5x$ and $f(x)=9$ against $f(x+y)=f(x)+f(y)$; evaluate the one that passes at $-4$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : (∀ x : ℝ, f x = 5 * x) ∨ ∀ x : ℝ, f x = 9) (h2 : ∀ x y : ℝ, f (x + y) = f x + f y) : f (-4) = -20 := by
  rcases h1 with h3 | h3
  · rw [h3]
    norm_num
  · have h4 := h2 0 0
    rw [add_zero, h3] at h4
    norm_num at h4
<|/tool|>
<|A|>−20<|/A|><|endoftext|>
```

```record
stage: 14.11
lane: finite
seed: 5
source: sampler
tool: lean
kind: value
tokens: 203
---
Which of $f(x)=-9x$, $f(x)=9$ satisfies $f(x+y)=f(x)+f(y)$? Evaluate the survivor at $6$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : (∀ x : ℝ, f x = -9 * x) ∨ ∀ x : ℝ, f x = 9) (h2 : ∀ x y : ℝ, f (x + y) = f x + f y) : f 6 = -54 := by
  rcases h1 with h3 | h3
  · rw [h3]
    norm_num
  · have h4 := h2 0 0
    rw [add_zero, h3] at h4
    norm_num at h4
<|/tool|>
<|A|>−54<|/A|><|endoftext|>
```

```record
stage: 14.11
lane: surj
seed: 7
source: sampler
tool: lean
kind: value
tokens: 204
---
Which of $f(x)=6x$, $f(x)=6$ satisfies $f(x+y)=f(x)+f(y)$? Evaluate the survivor at $-8$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : (∀ x : ℝ, f x = 6 * x) ∨ ∀ x : ℝ, f x = 6) (h2 : ∀ x y : ℝ, f (x + y) = f x + f y) : f (-8) = -48 := by
  rcases h1 with h3 | h3
  · rw [h3]
    norm_num
  · have h4 := h2 0 0
    rw [add_zero, h3] at h4
    norm_num at h4
<|/tool|>
<|A|>−48<|/A|><|endoftext|>
```

```record
stage: 14.11
lane: edge
seed: 14
source: sampler
tool: lean
kind: value
tokens: 190
---
Only one of $f(x)=-2x$, $f(x)=-5$ is additive. Evaluate that survivor at $-1$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : (∀ x : ℝ, f x = -2 * x) ∨ ∀ x : ℝ, f x = -5) (h2 : ∀ x y : ℝ, f (x + y) = f x + f y) : f (-1) = 2 := by
  rcases h1 with h3 | h3
  · rw [h3]
    norm_num
  · have h4 := h2 0 0
    rw [add_zero, h3] at h4
    norm_num at h4
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 14.11
lane: unique
seed: 17
source: sampler
tool: lean
kind: value
tokens: 207
---
Test $f(x)=5x$ and $f(x)=-5$ against $f(x+y)=f(x)+f(y)$; evaluate the one that passes at $-4$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : (∀ x : ℝ, f x = 5 * x) ∨ ∀ x : ℝ, f x = -5) (h2 : ∀ x y : ℝ, f (x + y) = f x + f y) : f (-4) = -20 := by
  rcases h1 with h3 | h3
  · rw [h3]
    norm_num
  · have h4 := h2 0 0
    rw [add_zero, h3] at h4
    norm_num at h4
<|/tool|>
<|A|>−20<|/A|><|endoftext|>
```

```record
stage: 14.11
lane: degenerate
seed: 39
source: sampler
tool: lean
kind: value
tokens: 192
---
Only one of $f(x)=-9x$, $f(x)=-6$ is additive. Evaluate that survivor at $-2$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : (∀ x : ℝ, f x = -9 * x) ∨ ∀ x : ℝ, f x = -6) (h2 : ∀ x y : ℝ, f (x + y) = f x + f y) : f (-2) = 18 := by
  rcases h1 with h3 | h3
  · rw [h3]
    norm_num
  · have h4 := h2 0 0
    rw [add_zero, h3] at h4
    norm_num at h4
<|/tool|>
<|A|>18<|/A|><|endoftext|>
```

```record
stage: 14.11
lane: reject
seed: 61
source: sampler
tool: lean
kind: value
tokens: 188
---
Only one of $f(x)=-3x$, $f(x)=8$ is additive. Evaluate that survivor at $2$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : (∀ x : ℝ, f x = -3 * x) ∨ ∀ x : ℝ, f x = 8) (h2 : ∀ x y : ℝ, f (x + y) = f x + f y) : f 2 = -6 := by
  rcases h1 with h3 | h3
  · rw [h3]
    norm_num
  · have h4 := h2 0 0
    rw [add_zero, h3] at h4
    norm_num at h4
<|/tool|>
<|A|>−6<|/A|><|endoftext|>
```

























### 14.12 iterates of a unit shift

Largest admitted record of seeds 1-400: seed 13, 235 tokens.

```lane
stage: 14.12
lane: domain core degenerate finite edge surj reject unique
tool: lean
kind: value
type: int
hole-type: ℤ
declare: functions=f
op: search('three times', q) => unit_shift_iterate3(m1, m2, m3, m4)
op: unit_shift_value(m1, m2, m3)
```

```record
stage: 14.12
lane: degenerate
seed: 3
source: sampler
tool: lean
kind: value
tokens: 234
---
Iterate $f$ three times on $3$ where $f(x+1)=f(x)+1$ and $f(0)=-5$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f (x + 1) = f x + 1) (h2 : f 0 = -5) : f (f (f 3)) = -12 := by
  have h3 : ∀ n : ℤ, f n = n - 5 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h2
    | succ k ih => linarith [h1 k]
    | pred k ih =>
      have h4 := h1 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>−12<|/A|><|endoftext|>
```

```record
stage: 14.12
lane: finite
seed: 5
source: sampler
tool: lean
kind: value
tokens: 232
---
Given $f(x+1)=f(x)+1$ with $f(0)=8$, compute $f(f(f(-9)))$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f (x + 1) = f x + 1) (h2 : f 0 = 8) : f (f (f (-9))) = 15 := by
  have h3 : ∀ n : ℤ, f n = n + 8 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h2
    | succ k ih => linarith [h1 k]
    | pred k ih =>
      have h4 := h1 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>15<|/A|><|endoftext|>
```

```record
stage: 14.12
lane: surj
seed: 7
source: sampler
tool: lean
kind: value
tokens: 229
---
$f(x+1)=f(x)+1$ and $f(0)=4$. Evaluate $f(f(f(-8)))$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f (x + 1) = f x + 1) (h2 : f 0 = 4) : f (f (f (-8))) = 4 := by
  have h3 : ∀ n : ℤ, f n = n + 4 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h2
    | succ k ih => linarith [h1 k]
    | pred k ih =>
      have h4 := h1 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 14.12
lane: core
seed: 10
source: sampler
tool: lean
kind: value
tokens: 234
---
Given $f(x+1)=f(x)+1$ with $f(0)=-9$, compute $f(f(f(-3)))$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f (x + 1) = f x + 1) (h2 : f 0 = -9) : f (f (f (-3))) = -30 := by
  have h3 : ∀ n : ℤ, f n = n - 9 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h2
    | succ k ih => linarith [h1 k]
    | pred k ih =>
      have h4 := h1 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>−30<|/A|><|endoftext|>
```

```record
stage: 14.12
lane: reject
seed: 11
source: sampler
tool: lean
kind: value
tokens: 232
---
Iterate $f$ three times on $6$ where $f(x+1)=f(x)+1$ and $f(0)=6$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f (x + 1) = f x + 1) (h2 : f 0 = 6) : f (f (f 6)) = 24 := by
  have h3 : ∀ n : ℤ, f n = n + 6 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h2
    | succ k ih => linarith [h1 k]
    | pred k ih =>
      have h4 := h1 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>24<|/A|><|endoftext|>
```

```record
stage: 14.12
lane: finite
seed: 13
source: sampler
tool: lean
kind: value
tokens: 235
---
Iterate $f$ three times on $-2$ where $f(x+1)=f(x)+1$ and $f(0)=-4$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f (x + 1) = f x + 1) (h2 : f 0 = -4) : f (f (f (-2))) = -14 := by
  have h3 : ∀ n : ℤ, f n = n - 4 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h2
    | succ k ih => linarith [h1 k]
    | pred k ih =>
      have h4 := h1 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>−14<|/A|><|endoftext|>
```

```record
stage: 14.12
lane: unique
seed: 17
source: sampler
tool: lean
kind: value
tokens: 231
---
$f(x+1)=f(x)+1$ and $f(0)=3$. Evaluate $f(f(f(1)))$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f (x + 1) = f x + 1) (h2 : f 0 = 3) : f (f (f 1)) = 10 := by
  have h3 : ∀ n : ℤ, f n = n + 3 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h2
    | succ k ih => linarith [h1 k]
    | pred k ih =>
      have h4 := h1 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 14.12
lane: domain
seed: 20
source: sampler
tool: lean
kind: value
tokens: 234
---
Iterate $f$ three times on $2$ where $f(x+1)=f(x)+1$ and $f(0)=-6$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f (x + 1) = f x + 1) (h2 : f 0 = -6) : f (f (f 2)) = -16 := by
  have h3 : ∀ n : ℤ, f n = n - 6 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h2
    | succ k ih => linarith [h1 k]
    | pred k ih =>
      have h4 := h1 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>−16<|/A|><|endoftext|>
```

```record
stage: 14.12
lane: edge
seed: 29
source: sampler
tool: lean
kind: value
tokens: 232
---
Iterate $f$ three times on $-7$ where $f(x+1)=f(x)+1$ and $f(0)=1$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f (x + 1) = f x + 1) (h2 : f 0 = 1) : f (f (f (-7))) = -4 := by
  have h3 : ∀ n : ℤ, f n = n + 1 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h2
    | succ k ih => linarith [h1 k]
    | pred k ih =>
      have h4 := h1 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>−4<|/A|><|endoftext|>
```



























### 14.13 the logarithm rule on (0, ∞)

Largest admitted record of seeds 1-400: seed 62, 262 tokens.

```lane
stage: 14.13
lane: domain core degenerate finite edge surj reject unique
tool: lean
kind: value verdict
type: int
hole-type: ℝ
type: undefined => label
declare: functions=f
op: search('^Given', q) => log_rule_value_or_undefined(m1, m2, m3)
op: log_rule_value_or_undefined(m2, m3, m4)
```

```record
stage: 14.13
lane: core
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 254
---
Given $f(xy)=f(x)+f(y)$ on the positive reals and $f(2)=5$, find $f(-2)$.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ v : ℝ, ∀ f : ℝ → ℝ, (∀ x y : ℝ, 0 < x → 0 < y → f (x * y) = f x + f y) → f 2 = 5 → f (-2) = v := by
  rintro ⟨v, h1⟩
  have h2 := h1 (fun x : ℝ => if 0 < x then 5 * Real.logb 2 x else v + 1) (fun (x y : ℝ) h3 h4 => by simp [h3, h4, mul_pos h3 h4, Real.logb_mul h3.ne' h4.ne', mul_add]) (by norm_num [Real.logb_self_eq_one])
  norm_num at h2
<|/tool|>
<|A|>undefined<|/A|><|endoftext|>
```

```record
stage: 14.13
lane: degenerate
seed: 3
source: sampler
tool: lean
kind: value
tokens: 186
---
Given $f(xy)=f(x)+f(y)$ on the positive reals and $f(2)=-5$, find $f(8)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, 0 < x → 0 < y → f (x * y) = f x + f y) (h2 : f 2 = -5) : f 8 = -15 := by
  have h3 := h1 2 2 (by norm_num) (by norm_num)
  have h4 := h1 2 4 (by norm_num) (by norm_num)
  norm_num [h2] at h3 h4
  linarith
<|/tool|>
<|A|>−15<|/A|><|endoftext|>
```

```record
stage: 14.13
lane: finite
seed: 5
source: sampler
tool: lean
kind: value
tokens: 192
---
$f:(0,\infty)\to R$ satisfies $f(xy)=f(x)+f(y)$ and $f(2)=-9$. Find $f(8)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, 0 < x → 0 < y → f (x * y) = f x + f y) (h2 : f 2 = -9) : f 8 = -27 := by
  have h3 := h1 2 2 (by norm_num) (by norm_num)
  have h4 := h1 2 4 (by norm_num) (by norm_num)
  norm_num [h2] at h3 h4
  linarith
<|/tool|>
<|A|>−27<|/A|><|endoftext|>
```

```record
stage: 14.13
lane: surj
seed: 7
source: sampler
tool: lean
kind: value
tokens: 165
---
$f:(0,\infty)\to R$ satisfies $f(xy)=f(x)+f(y)$ and $f(2)=6$. Find $f(4)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, 0 < x → 0 < y → f (x * y) = f x + f y) (h2 : f 2 = 6) : f 4 = 12 := by
  have h3 := h1 2 2 (by norm_num) (by norm_num)
  norm_num [h2] at h3
  linarith
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```record
stage: 14.13
lane: reject
seed: 11
source: sampler
tool: lean
kind: value
tokens: 184
---
Given $f(xy)=f(x)+f(y)$ on the positive reals and $f(2)=8$, find $f(8)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, 0 < x → 0 < y → f (x * y) = f x + f y) (h2 : f 2 = 8) : f 8 = 24 := by
  have h3 := h1 2 2 (by norm_num) (by norm_num)
  have h4 := h1 2 4 (by norm_num) (by norm_num)
  norm_num [h2] at h3 h4
  linarith
<|/tool|>
<|A|>24<|/A|><|endoftext|>
```

```record
stage: 14.13
lane: edge
seed: 14
source: sampler
tool: lean
kind: value
tokens: 184
---
Given $f(xy)=f(x)+f(y)$ on the positive reals and $f(2)=-2$, find $f(8)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, 0 < x → 0 < y → f (x * y) = f x + f y) (h2 : f 2 = -2) : f 8 = -6 := by
  have h3 := h1 2 2 (by norm_num) (by norm_num)
  have h4 := h1 2 4 (by norm_num) (by norm_num)
  norm_num [h2] at h3 h4
  linarith
<|/tool|>
<|A|>−6<|/A|><|endoftext|>
```

```record
stage: 14.13
lane: unique
seed: 17
source: sampler
tool: lean
kind: value
tokens: 190
---
$f:(0,\infty)\to R$ satisfies $f(xy)=f(x)+f(y)$ and $f(2)=5$. Find $f(8)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, 0 < x → 0 < y → f (x * y) = f x + f y) (h2 : f 2 = 5) : f 8 = 15 := by
  have h3 := h1 2 2 (by norm_num) (by norm_num)
  have h4 := h1 2 4 (by norm_num) (by norm_num)
  norm_num [h2] at h3 h4
  linarith
<|/tool|>
<|A|>15<|/A|><|endoftext|>
```

```record
stage: 14.13
lane: domain
seed: 20
source: sampler
tool: lean
kind: value
tokens: 186
---
Given $f(xy)=f(x)+f(y)$ on the positive reals and $f(2)=-6$, find $f(8)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, 0 < x → 0 < y → f (x * y) = f x + f y) (h2 : f 2 = -6) : f 8 = -18 := by
  have h3 := h1 2 2 (by norm_num) (by norm_num)
  have h4 := h1 2 4 (by norm_num) (by norm_num)
  norm_num [h2] at h3 h4
  linarith
<|/tool|>
<|A|>−18<|/A|><|endoftext|>
```

```record
stage: 14.13
lane: domain
seed: 62
source: sampler
tool: lean
kind: verdict
tokens: 262
---
For $f:(0,\infty)\to R$ with $f(xy)=f(x)+f(y)$ and $f(2)=-2$, evaluate $f(-8)$.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ v : ℝ, ∀ f : ℝ → ℝ, (∀ x y : ℝ, 0 < x → 0 < y → f (x * y) = f x + f y) → f 2 = -2 → f (-8) = v := by
  rintro ⟨v, h1⟩
  have h2 := h1 (fun x : ℝ => if 0 < x then -2 * Real.logb 2 x else v + 1) (fun (x y : ℝ) h3 h4 => by simp [h3, h4, mul_pos h3 h4, Real.logb_mul h3.ne' h4.ne', mul_add]) (by norm_num [Real.logb_self_eq_one])
  norm_num at h2
<|/tool|>
<|A|>undefined<|/A|><|endoftext|>
```



























### 14.14 a unit shift forces every value

Largest admitted record of seeds 1-400: seed 1, 228 tokens.

```lane
stage: 14.14
lane: domain core degenerate finite edge surj reject unique
tool: lean
kind: value
type: int
hole-type: ℤ
declare: functions=f
op: search('^Use the base', q) => unit_shift_value(m2, m1, m3)
op: unit_shift_value(m1, m2, m3)
```

```record
stage: 14.14
lane: domain
seed: 1
source: sampler
tool: lean
kind: value
tokens: 228
---
$f(x+1)=f(x)+1$ and $f(0)=-7$. Show each value is forced and find $f(5)$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f (x + 1) = f x + 1) (h2 : f 0 = -7) : f 5 = -2 := by
  have h3 : ∀ n : ℤ, f n = n - 7 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h2
    | succ k ih => linarith [h1 k]
    | pred k ih =>
      have h4 := h1 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>−2<|/A|><|endoftext|>
```

```record
stage: 14.14
lane: degenerate
seed: 3
source: sampler
tool: lean
kind: value
tokens: 225
---
Use the base $f(0)=-5$ and $f(x+1)=f(x)+1$ to force $f(5)$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : f 0 = -5) (h2 : ∀ x : ℤ, f (x + 1) = f x + 1) : f 5 = 0 := by
  have h3 : ∀ n : ℤ, f n = n - 5 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h1
    | succ k ih => linarith [h2 k]
    | pred k ih =>
      have h4 := h2 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 14.14
lane: finite
seed: 5
source: sampler
tool: lean
kind: value
tokens: 227
---
Given $f(x+1)=f(x)+1$ with $f(0)=8$, force each value and find $f(3)$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f (x + 1) = f x + 1) (h2 : f 0 = 8) : f 3 = 11 := by
  have h3 : ∀ n : ℤ, f n = n + 8 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h2
    | succ k ih => linarith [h1 k]
    | pred k ih =>
      have h4 := h1 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>11<|/A|><|endoftext|>
```

```record
stage: 14.14
lane: surj
seed: 7
source: sampler
tool: lean
kind: value
tokens: 226
---
$f(x+1)=f(x)+1$ and $f(0)=4$. Show each value is forced and find $f(3)$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f (x + 1) = f x + 1) (h2 : f 0 = 4) : f 3 = 7 := by
  have h3 : ∀ n : ℤ, f n = n + 4 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h2
    | succ k ih => linarith [h1 k]
    | pred k ih =>
      have h4 := h1 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

```record
stage: 14.14
lane: core
seed: 10
source: sampler
tool: lean
kind: value
tokens: 227
---
Given $f(x+1)=f(x)+1$ with $f(0)=-9$, force each value and find $f(4)$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f (x + 1) = f x + 1) (h2 : f 0 = -9) : f 4 = -5 := by
  have h3 : ∀ n : ℤ, f n = n - 9 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h2
    | succ k ih => linarith [h1 k]
    | pred k ih =>
      have h4 := h1 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>−5<|/A|><|endoftext|>
```

```record
stage: 14.14
lane: reject
seed: 11
source: sampler
tool: lean
kind: value
tokens: 226
---
Use the base $f(0)=6$ and $f(x+1)=f(x)+1$ to force $f(6)$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : f 0 = 6) (h2 : ∀ x : ℤ, f (x + 1) = f x + 1) : f 6 = 12 := by
  have h3 : ∀ n : ℤ, f n = n + 6 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h1
    | succ k ih => linarith [h2 k]
    | pred k ih =>
      have h4 := h2 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```record
stage: 14.14
lane: unique
seed: 17
source: sampler
tool: lean
kind: value
tokens: 226
---
$f(x+1)=f(x)+1$ and $f(0)=3$. Show each value is forced and find $f(5)$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f (x + 1) = f x + 1) (h2 : f 0 = 3) : f 5 = 8 := by
  have h3 : ∀ n : ℤ, f n = n + 3 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h2
    | succ k ih => linarith [h1 k]
    | pred k ih =>
      have h4 := h1 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

```record
stage: 14.14
lane: domain
seed: 20
source: sampler
tool: lean
kind: value
tokens: 226
---
Use the base $f(0)=-6$ and $f(x+1)=f(x)+1$ to force $f(5)$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : f 0 = -6) (h2 : ∀ x : ℤ, f (x + 1) = f x + 1) : f 5 = -1 := by
  have h3 : ∀ n : ℤ, f n = n - 6 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h1
    | succ k ih => linarith [h2 k]
    | pred k ih =>
      have h4 := h2 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>−1<|/A|><|endoftext|>
```

```record
stage: 14.14
lane: edge
seed: 29
source: sampler
tool: lean
kind: value
tokens: 224
---
Use the base $f(0)=1$ and $f(x+1)=f(x)+1$ to force $f(3)$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : f 0 = 1) (h2 : ∀ x : ℤ, f (x + 1) = f x + 1) : f 3 = 4 := by
  have h3 : ∀ n : ℤ, f n = n + 1 := by
    intro n
    induction n using Int.induction_on with
    | zero => simpa using h1
    | succ k ih => linarith [h2 k]
    | pred k ih =>
      have h4 := h2 (-(k : ℤ) - 1)
      rw [sub_add_cancel, ih] at h4
      linarith
  simp only [h3]
  norm_num
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```



























### 14.15 the parity map

Largest admitted record of seeds 1-400: seed 8, 136 tokens.

```lane
stage: 14.15
lane: domain core degenerate finite edge surj reject unique
tool: lean
kind: value
type: int
hole-type: ℤ
declare: functions=f
op: search('^For the piecewise', q) => parity_map_iterate(m1, m2, m3)
op: search('^With', q) => parity_map_iterate(m1, m3, m5)
op: parity_map_iterate(m2, m4, m6)
```

```record
stage: 14.15
lane: finite
seed: 5
source: sampler
tool: lean
kind: value
tokens: 120
---
For the piecewise $f(n)=n/2$ or $3n+1$ by parity, evaluate $f(f(355))$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : f = fun n : ℤ => if Even n then n / 2 else 3 * n + 1) : f (f 355) = 533 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>533<|/A|><|endoftext|>
```

```record
stage: 14.15
lane: degenerate
seed: 8
source: sampler
tool: lean
kind: value
tokens: 136
---
$f:Z\to Z$ has $f(n)=n/2$ for even $n$ and $f(n)=3n+1$ for odd $n$. Evaluate $f(f(194))$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : f = fun n : ℤ => if Even n then n / 2 else 3 * n + 1) : f (f 194) = 292 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>292<|/A|><|endoftext|>
```

```record
stage: 14.15
lane: reject
seed: 12
source: sampler
tool: lean
kind: value
tokens: 118
---
For the piecewise $f(n)=n/2$ or $3n+1$ by parity, evaluate $f(f(272))$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : f = fun n : ℤ => if Even n then n / 2 else 3 * n + 1) : f (f 272) = 68 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>68<|/A|><|endoftext|>
```

```record
stage: 14.15
lane: unique
seed: 17
source: sampler
tool: lean
kind: value
tokens: 130
---
With $f(n)=n/2$ (even $n$) and $f(n)=3n+1$ (odd $n$), compute $f(f(189))$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : f = fun n : ℤ => if Even n then n / 2 else 3 * n + 1) : f (f 189) = 284 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>284<|/A|><|endoftext|>
```

```record
stage: 14.15
lane: domain
seed: 21
source: sampler
tool: lean
kind: value
tokens: 118
---
For the piecewise $f(n)=n/2$ or $3n+1$ by parity, evaluate $f(f(216))$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : f = fun n : ℤ => if Even n then n / 2 else 3 * n + 1) : f (f 216) = 54 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>54<|/A|><|endoftext|>
```

```record
stage: 14.15
lane: edge
seed: 29
source: sampler
tool: lean
kind: value
tokens: 128
---
With $f(n)=n/2$ (even $n$) and $f(n)=3n+1$ (odd $n$), compute $f(f(312))$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : f = fun n : ℤ => if Even n then n / 2 else 3 * n + 1) : f (f 312) = 78 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>78<|/A|><|endoftext|>
```

```record
stage: 14.15
lane: core
seed: 31
source: sampler
tool: lean
kind: value
tokens: 130
---
With $f(n)=n/2$ (even $n$) and $f(n)=3n+1$ (odd $n$), compute $f(f(393))$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : f = fun n : ℤ => if Even n then n / 2 else 3 * n + 1) : f (f 393) = 590 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>590<|/A|><|endoftext|>
```

```record
stage: 14.15
lane: surj
seed: 34
source: sampler
tool: lean
kind: value
tokens: 136
---
$f:Z\to Z$ has $f(n)=n/2$ for even $n$ and $f(n)=3n+1$ for odd $n$. Evaluate $f(f(119))$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : f = fun n : ℤ => if Even n then n / 2 else 3 * n + 1) : f (f 119) = 179 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>179<|/A|><|endoftext|>
```

























## 8. Beside-stage requirements

Old stages are never edited (R1). Each defect is a requirement for a corrected sibling stage. B-3 blocks one
stage (`none`); the others do not block the tool record. Counts are seeds 1-400 at difficulty 1.0
(`ignored/spec03/w-i13/census.md`); line numbers are for `olympiad_expansion.py` at a5a25a8.

| id | requirement for the sibling stage | blocks | evidence |
|---|---|---|---|
| B-1 | The instance space is large enough that the answer is not a lookup: tables of more than three inputs. | does not block | 14.10 draws 26 distinct tables and 102 distinct (table, target) instances in 400 draws; the six permutations of {0,1,2} take 338 of 400 (:914-:975, the generator's own note: "CANNED, AND BLOCKED", 96 instances plus the reject lane, blocked by `certification/oracles/algebra.py:949-953`, which hardcodes the domain {0,1,2}). The record is correct; its guess is memorizable. |
| B-2 | The candidate that survives is not always in the same place in the question. | does not block | 14.11 lists the linear candidate first on 400 of 400 draws (:977-:986), so "evaluate the first one" is right every time without the additivity test. The record still refutes the constant candidate at (0, 0). |
| B-3 | A recognition stage whose answer names a move is RL's job (§6.2); the sibling asks for the value only, or the move is chosen in RL. | **blocks the stage** (14.16, `none`) | Every answer starts with a move name: `table_lookup: #` 213, `iterate_base: #` 187. A Lean statement holds a value, not a move (recognition C-1). |
| B-4 | The question states the domain of f. | does not block | 14.12 and 14.14 state no domain on 400 of 400 draws each (:1004-:1006, :1065-:1067). The record reads f : ℤ → ℤ: every value asked for is an integer that the law reaches from 0, and "show each value is forced" is a statement about ℤ. Over ℝ the same values are forced at the integers, so the answer does not change. |
| B-5 | A piecewise rule names the case of each branch. | does not block | 122/400 draws of 14.15 say "$f(n)=n/2$ or $3n+1$ by parity" without saying which branch is the even one. n/2 is an integer only for even n, so a map ℤ → ℤ has one reading, which the record states. |
| B-6 | The question writes the number sets as ℝ and ℤ (`\mathbb{R}`, `\mathbb{Z}`). | does not block | 14.13 writes `R` on 278/400 draws (:1026-:1027, :1042-:1043) and 14.15 writes `Z\to Z` on 140/400; the transcriber reads them as letters (residue spans the ops do not reference). |

## 9. Conventions and wording numbers

No lane declares `wording:`: every question number reaches the statement.

| id | convention | reason | rejected alternative |
|---|---|---|---|
| F-1 | One lane block per substage lists all eight lanes. | The generator draws the lane label apart from the template (one template group per substage). | One block per lane: eight copies of the same op lines. |
| F-2 | Hypotheses follow the question's order: in "Use the base $f(0)=3$ and $f(x+1)=f(x)+1$ to force $f(4)$" the base is `h1` and the law `h2`. | STYLE.md §5.2 (binders in question order); the op reads the order from the span positions. | A fixed law-then-base order: a statement that reorders the question. |
| F-3 | 14.10's set variable is the question's `t`, and the statement has no codomain hypothesis. | §5.2 names; a hypothesis the proof never uses is a kernel warning in the response (DESIGN-GUIDE N-15b). The op still checks the stated domain and codomain. | `Set.MapsTo f D C`: unused, a warning. |
| F-4 | 14.12 and 14.14 read f : ℤ → ℤ (B-4). | The induction `Int.induction_on` proves `f n = n + b` for every integer; the question's numbers are integers. | ℝ → ℝ with casts: a longer proof of the same values. |
| F-5 | 14.13's `undefined` is the closed statement `¬ ∃ v : ℝ, ∀ f : ℝ → ℝ, law → base → f q = v`. | No value is determined at q ≤ 0; the witness `if 0 < x then a·log₂ x else v + 1` meets the hypotheses and misses every v. A bare domain gate `¬ (0 < q)` would leave the law and the base ungrounded (L31). | `f q = 0` or any value: false (some f meeting the hypotheses has another value at q). |
| F-6 | 14.15 binds f by one defining equation `f = fun n : ℤ => if Even n then n / 2 else 3 * n + 1`. | §5.2; one hypothesis per branch leaves the odd one unused when both steps are even (seed 3, `f(f(68))`), a kernel warning in the response (§2). | Two hypotheses with one `rw` per step. |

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

- **Admitted bodies past the pins.** 40 records (one per stage, op line and outcome over both files) and 10
  forms seeds 1-400 never draw were kernel-checked directly; admission kernel-checks every admitted body, and
  §10 is the lint over every record of this file.
- **Kernel time.** Per-theorem time against the 10 s budget was not measured; every probe file took 3.3 to
  3.6 s wall on the shared 3070, Mathlib import included.
- **The ℝ reading of 14.12 and 14.14** (B-4) was not stated in Lean; the claim that it forces the same values
  is mathematics, not a kernel check.
