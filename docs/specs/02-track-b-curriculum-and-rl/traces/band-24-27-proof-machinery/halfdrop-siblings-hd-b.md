# Trace family: proof_machinery.halfdrop_siblings_hd_b

Status: new sibling family, written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27); the lint result is in §11.

Lean op lanes (Spec 03 T-606, S3-LQ, 2026-10-01): every value and claim lane block below states `op:` lines (`tool_records/ops/lean.py`); a verdict lane keeps its template until a Lean op lane can declare its labels (`ignored/spec03/s3-lq/needs/`). A proof quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: HD-B. Date: 2026-09-27.

This family holds the half-drop siblings of five `core` lanes of
[proof-machinery.md](proof-machinery.md) (maintainer ruling 2026-09-27: a lane whose
`exclude:` predicate rejects more than half of the old stage's draws is bad
data; build a stage that conveys the same mathematics with good draws only).
The old stages are not edited (maintainer ruling R1). Each old lane is now `beside`
in proof-machinery.md and names its sibling here. Three more half-drop lanes
of the same file (24.1, 24.3, 26.3) already have a sibling that removes the
cause, in [core-wide-siblings.md](core-wide-siblings.md) (24.17, 24.18, 26.17);
§6 gives the evidence, and those parents name them.

## 1. Substages covered

| id | name | generator | beside_of | why the parent's dropped draws were bad | lanes |
|---|---|---|---|---|---|
| 24.22 | Square Bound from (a−b)² ≥ 0 | `square_nonneg_bound_24_22` | 24.2 | 6 of 8 templates forbid the proof or name no claim ("Do not prove them", "leave the proof for later"), 307/400 dropped (proof-machinery.md §8 B-1) | `square_nonneg_bound` |
| 24.23 | Exists-Witness Value | `exists_witness_value_24_23` | 24.8 | 7 of 8 templates do not fix the witness ("Find and certify a witness n"), and every n ≡ 0, −1 (mod k) works, so the question does not fix the trace, 344/400 dropped (proof-machinery.md §8 B-10) | `exists_witness_value` |
| 24.24 | Linear Normal Form | `linear_normal_form_24_24` | 24.15 | 3 of 4 templates do not define the normal form ("Certify the coefficient normal form of …"), 316/400 dropped (proof-machinery.md §8 B-2) | `linear_normal_form` |
| 26.19 | Arithmetic Sum by Weak Induction | `arith_sum_closed_form_26_19` | 26.2 | 6 of 8 templates do not say what S sums, 302/400 dropped, and the 2 kept templates print the closed form, so the answer is a copy (proof-machinery.md §8 B-2) | `arith_sum_closed_form` |
| 26.20 | Largest-Proper-Divisor Run | `lpd_move_count_26_20` | 26.5 | 6 of 8 templates leave lpd undefined or do not state the process ("Certify termination of n -> n - lpd(n)"), 309/400 dropped (proof-machinery.md §8 B-2) | `lpd_move_count` |

Every stage has one lane and four question templates. Every template states
every fact the statement needs and the route of the trace, and none prints
the answer. No draw is dropped: the lane blocks have no `exclude:` and no
`degenerate:` predicate. The ids were the next free numbers of bands 24 and 26
when HD-B claimed them.

```coverage
module: beside_siblings/halfdrop_24_26.py
stage | lane | tool | status | note
24.22 | square_nonneg_bound | lean | record | value, the two sides a²+b² and 2ab (the old 24.2 statement); no draw dropped
24.23 | exists_witness_value | lean | record | value, f(w) with the witness w stated; no draw dropped
24.24 | linear_normal_form | lean | record | value, (k, m) over ℚ with gcd and sign conjuncts (the old 24.15 statement); no draw dropped
26.19 | arith_sum_closed_form | lean | record | value, the coefficients (e, f) of S(n) = e·n² + f·n, proved by weak induction; no draw dropped
26.20 | lpd_move_count | lean | record | value, `IsLeast` over iterates (the old 26.5 statement); arithmetic shadow: the record states the move count, not the monovariant; no draw dropped
```

## 2. Tool

`lean` for every lane (bands 9-30, STYLE.md §6.1). Every lane is a value lane.
24.22, 24.24 and 26.20 keep the statement and the proof of their parent's lane
block; 24.23 generalizes the parent's statement from the witness n = k to a
stated witness n = w; 26.19 replaces the parent's claim (the closed form the
question printed) with a value statement whose holes are the coefficients of
the closed form.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1`
(cert_payload lines omitted), SmolLM2 token counts as printed.

24.22, seed 1 (tokens 282  answer '15,277 ≥ 14,652'):

```text
Let a = 74 and b = 99. From (a − b)^2 ≥ 0, derive a^2 + b^2 ≥ 2ab and state it with both sides evaluated.
<|S|>
<|0|> given: a=74, b=99, a,b∈ℝ
<|1|> goal: a²+b²≥2ab, both sides evaluated
<|2|> route: square_nonneg
<|3|> eval: (a−b)²=(74−99)²=(−25)²=625≥0
<|4|> rw: (a−b)²=a²−2ab+b² → a²+b²=2ab+(a−b)²
<|5|> eval: a²+b²=5,476+9,801=15,277
<|6|> eval: 2ab=2·74·99=14,652
<|7|> check: 15,277−14,652=625=(a−b)²≥0 ✓
<|8|> answer: 15,277 ≥ 14,652
<|/S|>
<|A|>
15,277 ≥ 14,652
<|/A|>
```

24.23, seed 1 (tokens 248  answer '5,476'):

```text
Prove that n^2 + n + 74 is composite for some natural n, using the witness n = 73. Give its value at n = 73.
<|S|>
<|0|> given: f(n)=n²+n+74, n∈ℕ; witness n=73
<|1|> goal: ∃n∈ℕ: f(n) composite; value f(73)
<|2|> route: exists_witness
<|3|> eval: f(73)=73²+73+74=5,329+73+74=5,476
<|4|> rw: f(73)=73·74+74; 73+1=74=1·74 → 74∣73·74
<|5|> eval: 5,476=74·74
<|6|> check: 1<74<5,476 ∧ 1<74 → f(73) composite ✓
<|7|> answer: 5,476
<|/S|>
<|A|>
5,476
<|/A|>
```

24.24, seed 1 (tokens 227  answer '3x = 10'):

```text
Normalize the linear equation $−6x + 16 = −9x + 26$: collect x on the left and the constants on the right, divide by the gcd, and make the x-coefficient positive. State the result as kx = m.
<|S|>
<|0|> given: −6x + 16 = −9x + 26; x∈ℚ
<|1|> goal: kx=m; k>0; \gcd(k,m)=1
<|2|> route: lean_normal_form
<|3|> rw: (−6−(−9))x=26−16 → 3x=10
<|4|> eval: \gcd(3,10)=1 → 3x=10
<|5|> eval: 3>0 → 3x=10
<|6|> check: k=3>0; \gcd(3,10)=1 ✓
<|7|> answer: 3x = 10
<|/S|>
<|A|>
3x = 10
<|/A|>
```

26.19, seed 1 (tokens 350  answer 'S(n) = 20n^2 + 35n'):

```text
Let S(n) be the sum of 55 + 40i over i = 0, 1, …, n − 1. Find S(n) as a polynomial in n and prove it by weak induction on n ≥ 1.
<|S|>
<|0|> given: S(n)=Σ_{i<n} (55+40i), n≥1
<|1|> goal: S(n)=e·n²+f·n
<|2|> route: weak_induction
<|3|> eval: S(n)=55n+40·n(n−1)/2=55n+20n²−20n=20n²+35n
<|4|> induct_on: var=n; base=1; step_var=k; hyp=weak
<|5|> base_case: S(1)=55=20·1²+35·1 ✓
<|6|> ind_hyp: range=k: S(k)=20k²+35k
<|7|> ind_step: S(k+1)=20k²+35k+(55+40k)=20k²+75k+55=20(k+1)²+35(k+1) ✓
<|8|> check: S(n)=20n²+35n ∀n≥1 ✓
<|9|> answer: S(n) = 20n^2 + 35n
<|/S|>
<|A|>
S(n) = 20n^2 + 35n
<|/A|>
```

26.20, seed 1 (tokens 404  answer '11'):

```text
Start at n = 297. A move replaces n by n − lpd(n), where lpd(n) is the largest divisor of n that is less than n. How many moves bring n to 1?
<|S|>
<|0|> given: start=297; n → n−lpd(n); lpd(n)=n÷p, p=\min\{q∈ℙ: q∣n\}
<|1|> goal: moves until n=1
<|2|> route: monovariant
<|3|> inv: μ(n)=n∈ℕ; lpd(n)≥1 → n−lpd(n)<n
<|4|> eval: 297=3·99 → 297−99=198
<|5|> eval: 198=2·99 → 198−99=99
<|6|> eval: 99=3·33 → 99−33=66
<|7|> eval: 66=2·33 → 66−33=33
<|8|> eval: 33=3·11 → 33−11=22
<|9|> eval: 22=2·11 → 22−11=11
<|0|> eval: 11=11·1 → 11−1=10
<|1|> eval: 10=2·5 → 10−5=5
<|2|> eval: 5=5·1 → 5−1=4
<|3|> eval: 4=2·2 → 4−2=2
<|4|> eval: 2=2·1 → 2−1=1
<|5|> check: n=1 after 11 moves ✓
<|6|> answer: 11
<|/S|>
<|A|>
11
<|/A|>
```

## 4. Instance and IR

- 24.22: `a, b` uniform in [2, 99]; `ans := (a² + b², 2ab)`, written `a²+b² ≥ 2ab` with both sides evaluated. 9,604 instances.
- 24.23: `k` uniform in [2, 99], `j` in {1, 2, 3}, `s` in {0, 1}; the witness `w := j·k − s`, so `k ∣ w(w+1)` and `k ∣ f(w) = w(w+1) + k`; `ans := f(w)`. 588 instances. The cofactor f(w)/k is at least 2 (it is k when w = k − 1).
- 24.24: `a, c` in ±[2, 12] with `a ≠ c`, `b, d` in ±[1, 30]; the question writes `ax ± |b| = cx ± |d|` in a `$…$` span; `ans := (k, m)` with `x = m/k` in lowest terms, `k > 0`. 1,297 distinct answers in 6,000 draws.
- 26.19: `e` in [2, 20], `d := 2e`, `a` in [1, 60] with `|a − e| ≥ 2`, `f := a − e`; `S(n) := Σ_{i<n} (a + d·i) = e·n² + f·n`; `ans := (e, f)`. The common difference is even, so the coefficients are integers; `e ≥ 2` and `|f| ≥ 2`, so the answer always writes both coefficients.
- 26.20: `n₀` uniform in [6, 300]; `ans := #moves` of `n → n − n/p(n)` (p the least prime factor) to 1, which is 3 to 13.
- The data is on `cert_payload` (`instance`, `branch`, the fields above and the template index). The oracle `certification/oracles/beside_families_hd_b.py` recomputes each answer by its own route (§6) and binds the trace's `check:` line (C2).

## 5. Tool records

Every record below is rendered by `scripts/trace_design/make_record.py` from a
real draw of the new stage (`source: sampler`). For each lane: the seed-1
record and the record with the most tokens over seeds 1-400 (STYLE §9).

### 5.1 24.22 (value)

Largest admitted record of seeds 1-400: seed 288, 175 tokens.

```lane
stage: 24.22
lane: square_nonneg_bound
tool: lean
kind: value
type: record
read: $0 ≥ $1 => ($0, $1)
hole-type: ℝ ; ℝ
wording: 0
op: square_nonneg_bound(n1, n2)
```

```record
stage: 24.22
lane: square_nonneg_bound
seed: 1
source: sampler
tool: lean
kind: value
tokens: 163
---
Let a = 74 and b = 99. From (a − b)^2 ≥ 0, derive a^2 + b^2 ≥ 2ab and state it with both sides evaluated.
<|tool|>lean
import Mathlib
theorem t : (74 : ℝ) ^ 2 + 99 ^ 2 = 15277 ∧ (2 : ℝ) * 74 * 99 = 14652 ∧ (2 : ℝ) * 74 * 99 ≤ 74 ^ 2 + 99 ^ 2 := by
  norm_num
<|/tool|>
<|A|>15,277 ≥ 14,652<|/A|><|endoftext|>
```

```record
stage: 24.22
lane: square_nonneg_bound
seed: 288
source: sampler
tool: lean
kind: value
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 175
---
With a = 65 and b = 96, prove a^2 + b^2 ≥ 2ab from (a − b)^2 = a^2 − 2ab + b^2 ≥ 0, with each side written as a number.
<|tool|>lean
import Mathlib
theorem t : (65 : ℝ) ^ 2 + 96 ^ 2 = 13441 ∧ (2 : ℝ) * 65 * 96 = 12480 ∧ (2 : ℝ) * 65 * 96 ≤ 65 ^ 2 + 96 ^ 2 := by
  norm_num
<|/tool|>
<|A|>13,441 ≥ 12,480<|/A|><|endoftext|>
```

### 5.2 24.23 (value)

Largest admitted record of seeds 1-400: seed 37, 220 tokens.

```lane
stage: 24.23
lane: exists_witness_value
tool: lean
kind: value
type: int
hole-type: ℕ
op: exists_composite_witness(n2, n3)
```

```record
stage: 24.23
lane: exists_witness_value
seed: 1
source: sampler
tool: lean
kind: value
tokens: 210
---
Prove that n^2 + n + 74 is composite for some natural n, using the witness n = 73. Give its value at n = 73.
<|tool|>lean
import Mathlib
theorem t : 73 ^ 2 + 73 + 74 = 5476 ∧ ∃ n : ℕ, 1 < n ^ 2 + n + 74 ∧ ¬ Nat.Prime (n ^ 2 + n + 74) := by
  refine ⟨by decide +kernel, 73, by decide +kernel, ?_⟩
  have h1 : 73 ^ 2 + 73 + 74 = 74 * 74 := by decide +kernel
  rw [h1]
  exact Nat.not_prime_mul (by decide +kernel) (by decide +kernel)
<|/tool|>
<|A|>5,476<|/A|><|endoftext|>
```

```record
stage: 24.23
lane: exists_witness_value
seed: 37
source: sampler
tool: lean
kind: value
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 220
---
For f(n) = n^2 + n + 81, compute f(243) and factor it to prove that f(n) is composite for some natural n.
<|tool|>lean
import Mathlib
theorem t : 243 ^ 2 + 243 + 81 = 59373 ∧ ∃ n : ℕ, 1 < n ^ 2 + n + 81 ∧ ¬ Nat.Prime (n ^ 2 + n + 81) := by
  refine ⟨by decide +kernel, 243, by decide +kernel, ?_⟩
  have h1 : 243 ^ 2 + 243 + 81 = 81 * 733 := by decide +kernel
  rw [h1]
  exact Nat.not_prime_mul (by decide +kernel) (by decide +kernel)
<|/tool|>
<|A|>59,373<|/A|><|endoftext|>
```

### 5.3 24.24 (value)

Largest admitted record of seeds 1-400: seed 139, 225 tokens.

```lane
stage: 24.24
lane: linear_normal_form
tool: lean
kind: value
type: record
read: x = $0 => (1, $0)
read: $0x = $1 => ($0, $1)
hole-type: ℤ ; ℤ
op: linear_normal_form(m1)
```

```record
stage: 24.24
lane: linear_normal_form
seed: 1
source: sampler
tool: lean
kind: value
tokens: 218
---
Normalize the linear equation $−6x + 16 = −9x + 26$: collect x on the left and the constants on the right, divide by the gcd, and make the x-coefficient positive. State the result as kx = m.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℚ, -6 * x + 16 = -9 * x + 26 ↔ (3 : ℤ) * x = (10 : ℤ)) ∧ (10 : ℤ).gcd 3 = 1 ∧ (0 : ℤ) < 3 := by
  refine ⟨fun x : ℚ => ⟨fun h1 => by push_cast; linarith, fun h1 => by push_cast at h1; linarith⟩, by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>3x = 10<|/A|><|endoftext|>
```

```record
stage: 24.24
lane: linear_normal_form
seed: 119
source: sampler
tool: lean
kind: value
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 224
---
Normalize the linear equation $−10x − 29 = 3x + 21$: collect x on the left and the constants on the right, divide by the gcd, and make the x-coefficient positive. State the result as kx = m.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℚ, -10 * x - 29 = 3 * x + 21 ↔ (13 : ℤ) * x = (-50 : ℤ)) ∧ (-50 : ℤ).gcd 13 = 1 ∧ (0 : ℤ) < 13 := by
  refine ⟨fun x : ℚ => ⟨fun h1 => by push_cast; linarith, fun h1 => by push_cast at h1; linarith⟩, by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>13x = −50<|/A|><|endoftext|>
```

```record
stage: 24.24
lane: linear_normal_form
seed: 139
source: sampler
tool: lean
kind: value
tokens: 225
---
Normalize the linear equation $10x + 25 = −10x + 12$: collect x on the left and the constants on the right, divide by the gcd, and make the x-coefficient positive. State the result as kx = m.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℚ, 10 * x + 25 = -10 * x + 12 ↔ (20 : ℤ) * x = (-13 : ℤ)) ∧ (-13 : ℤ).gcd 20 = 1 ∧ (0 : ℤ) < 20 := by
  refine ⟨fun x : ℚ => ⟨fun h1 => by push_cast; linarith, fun h1 => by push_cast at h1; linarith⟩, by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>20x = −13<|/A|><|endoftext|>
```

### 5.4 26.19 (value)

Largest admitted record of seeds 1-400: seed 1, 204 tokens.

```lane
stage: 26.19
lane: arith_sum_closed_form
tool: lean
kind: value
type: record
read: S(n) = $0n^2 + $1n => ($0, $1)
read: S(n) = $0n^2 - $1n => ($0, -$1)
hole-type: ℤ ; ℤ
wording: 0
op: arith_sum_closed_form(n1, n2)
```

```record
stage: 26.19
lane: arith_sum_closed_form
seed: 1
source: sampler
tool: lean
kind: value
tokens: 204
---
Let S(n) be the sum of 55 + 40i over i = 0, 1, …, n − 1. Find S(n) as a polynomial in n and prove it by weak induction on n ≥ 1.
<|tool|>lean
import Mathlib
theorem t : ∀ n : ℕ, 1 ≤ n → ∑ i ∈ Finset.range n, (55 + 40 * (i : ℤ)) = 20 * n ^ 2 + 35 * n := by
  intro n h1
  induction n, h1 using Nat.le_induction with
  | base => norm_num
  | succ k h2 ih => rw [Finset.sum_range_succ, ih]; push_cast; ring
<|/tool|>
<|A|>S(n) = 20n^2 + 35n<|/A|><|endoftext|>
```

```record
stage: 26.19
lane: arith_sum_closed_form
seed: 205
source: sampler
tool: lean
kind: value
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 204
---
Let S(n) be the sum of 47 + 34i over i = 0, 1, …, n − 1. Find S(n) as a polynomial in n and prove it by weak induction on n ≥ 1.
<|tool|>lean
import Mathlib
theorem t : ∀ n : ℕ, 1 ≤ n → ∑ i ∈ Finset.range n, (47 + 34 * (i : ℤ)) = 17 * n ^ 2 + 30 * n := by
  intro n h1
  induction n, h1 using Nat.le_induction with
  | base => norm_num
  | succ k h2 ih => rw [Finset.sum_range_succ, ih]; push_cast; ring
<|/tool|>
<|A|>S(n) = 17n^2 + 30n<|/A|><|endoftext|>
```

### 5.5 26.20 (value)

Largest admitted record of seeds 1-400: seed 1, 163 tokens.

```lane
stage: 26.20
lane: lpd_move_count
tool: lean
kind: value
type: int
hole-type: ℕ
op: lpd_move_count(n1)
```

```record
stage: 26.20
lane: lpd_move_count
seed: 1
source: sampler
tool: lean
kind: value
tokens: 163
---
Start at n = 297. A move replaces n by n − lpd(n), where lpd(n) is the largest divisor of n that is less than n. How many moves bring n to 1?
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | (fun n : ℕ => n - n / Nat.minFac n)^[v] 297 = 1} 11 := by
  constructor
  · decide +kernel
  · intro v h1
    by_contra h2
    rw [not_le] at h2
    interval_cases v <;> exact absurd h1 (by decide +kernel)
<|/tool|>
<|A|>11<|/A|><|endoftext|>
```

```record
stage: 26.20
lane: lpd_move_count
seed: 37
source: sampler
tool: lean
kind: value
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 163
---
Start at n = 269. A move replaces n by n − lpd(n), where lpd(n) is the largest divisor of n that is less than n. How many moves bring n to 1?
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | (fun n : ℕ => n - n / Nat.minFac n)^[v] 269 = 1} 12 := by
  constructor
  · decide +kernel
  · intro v h1
    by_contra h2
    rw [not_le] at h2
    interval_cases v <;> exact absurd h1 (by decide +kernel)
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

## 6. Contract check

- 24.22: every template names the premise (a − b)² ≥ 0 and asks for a² + b² ≥ 2ab with both sides as numbers. The trace squares a − b, rewrites the identity, evaluates both sides and checks that their difference is (a − b)². No template forbids the proof (the parent's cause, B-1).
- 24.23: every template states the polynomial n² + n + k and the witness n = w, and asks for the value f(w). The trace evaluates f(w), writes f(w) = w(w + 1) + k and names the multiple of k among w, w + 1, divides by k, and checks 1 < k < f(w). Which factor to name is computed from the stated numbers (w or w + 1 is the multiple of k), not a free choice. The witness is j·k or j·k − 1 with j in 1..3, so the model cannot read it off k (the parent's one kept template always used n = k).
- 24.24: every template defines the normal form (kx = m, k > 0, no common factor of k and m). The trace collects terms, divides by the gcd and fixes the sign, one line each; the sign line is present on every draw.
- 26.19: every template states the sum (first term a, difference d, n terms from i = 0) and asks for the closed form as a polynomial in n with weak induction. The answer is computed from a and d: e = d/2, f = a − d/2. The parent printed the closed form in every kept template.
- 26.20: every template defines lpd(n) as the largest divisor of n below n (T3 describes the move without the name) and asks for the number of moves to 1. The trace states the monovariant n, then one line per move with the least prime factor p and lpd = n/p.
- Hidden choices: none. Each question fixes the route, and every value in the trace is computed from the question's numbers.
- Oracle routes (`beside_families_hd_b.py`): 24.22 recomputes both sides and checks their difference against (a − b)²; 24.23 computes w(w + 1) + k and refutes a witness with no factor k; 24.24 solves ax + b = cx + d over ℚ and reads k and m off the root in lowest terms (the generator divides by a gcd); 26.19 fits e and f to S(1) and S(2) and checks S(3..8); 26.20 finds each largest proper divisor by a downward scan (the generator divides by the least prime factor).

**The reused siblings of 24.1, 24.3 and 26.3.** [core-wide-siblings.md](core-wide-siblings.md)
holds 24.17 (beside 24.1), 24.18 (beside 24.3) and 26.17 (beside 26.3), built
by SIB-BESIDE-H4 for §8 B-37. Their question banks meet the causes of the three
half drops: no template forbids the proof (24.1's cause, B-1), every template
states the hypothesis k ∣ n (24.3's cause, B-2) and what S sums (26.3's cause,
B-2), and k² and the closed form are computed, not printed. Their lane blocks
have no `exclude:` or `degenerate:` predicate. A second sibling of the same
mathematics would be a duplicate stage (root CLAUDE.md: "Before adding a new
stage, check it does not already exist under another name"), so HD-B points
the three parents at them. Their gates over seeds 1-400, measured with
`scripts/audit_sibling_gates.py` on 2026-09-27, are in §11.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

Requirements that these siblings still carry, for a later sibling. None blocks
a tool record.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | 26.20: the answer is a move count from 3 to 13, so the modal answer share is high by nature (10 moves). A wider start range adds moves and DSL tokens (the largest seed of 6,000 is 452 SmolLM2 tokens at n₀ ≤ 300). | modal share 0.292 over seeds 1-400, 0.260 over 6,000 | no |
| B-2 | 24.24: the value m (or k) equals a number printed in the question on some draws by coincidence (a single digit such as 5 in `x = 5`). No template prints the answer; the value is the root m/k of the stated equation. | answer field in the question: 27/400 draws, 2-digit fields 0/400; 471/6,000 and 68/6,000 | no |

## 9. Conventions

- 24.22 and 26.19 declare `wording: 0`. 24.22's questions name the premise "(a − b)^2 ≥ 0", whose 0 is not a given of the statement (the statement is the old 24.2 one, which evaluates both sides). 26.19's questions write the sum "over i = 0, …, n − 1"; the statement writes `Finset.range n`, which has no 0.
- 24.24 writes the equation in a `$…$` span so that the two operators between a term in x and a constant are the question's own (`@1=o1`, `@2=o3`; `o2` is the `=`). The coefficients are never 0 or ±1 and the constants never 0, so one signature template serves every draw. The parent needed 28 surfaces for the same equation shapes.
- 26.19 draws an even common difference, so e = d/2 is an integer and the hole type is ℤ; `e ≥ 2` and `|f| ≥ 2` keep one spelling of the answer (`S(n) = en^2 ± |f|n`), so two `read:` lines read every draw.
- 26.20 keeps the parent's statement: lpd(n) is `n / Nat.minFac n` (proof-machinery.md §6 choice 5).

## 10. Open questions for the maintainer

- 24.1, 24.3 and 26.3 point at the existing siblings 24.17, 24.18 and 26.17 instead of three new stages (§6). If a second, differently worded sibling is wanted for them, that is a new decision.

## 11. Not verified

Lint: `./.venv/bin/python scripts/trace_design/lint_records.py --jobs 2 <this file>` → `SUMMARY PASS (v2 rules): admissible records 10 (10 pass, 0 fail; python 0/0, lean 10/10), beside design exemplars (NOT admissible) 0/0, controls 0/0, violations 0`, exit 0, with 32 Lean probes (L86) and no record over 512 tokens. Run together with proof-machinery.md and core-wide-siblings.md (after the 8 parent lanes went to `beside`): admissible records 126/126, beside exemplars 30/30, and the only violations are the two L66 half drops of 25.12 and 25.14, which HD-A owns.

Admission (`olympiad_data.tool_records.admission admit --bands 24-26 --stages 24.22,24.23,24.24,26.19,26.20,24.17,24.18,26.17 --seeds 1-400 --tools lean`): 3,200 draws, 3,200 admitted, 0 rejected (no `template_excluded`, `degenerate_instance`, `lean_rejected` or `uniqueness_failed`), 16/16 exemplars match.

Gates over seeds 1-400 at difficulty 1.0 (`scripts/audit_sibling_gates.py`, training path: generator, spinner, formatter; tokens with EOS):

| stage | distinct questions | distinct answers | modal share | answer in question (≥2 chars) | question → 2 answers | question → 2 traces | cert fail | max DSL tokens StarCoder2 / SmolLM2 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 24.22 | 399 | 384 | 0.005 | 0 (0) | 0 | 0 | 0 | 310 / 299 |
| 24.23 | 365 | 285 | 0.010 | 0 (0) | 0 | 0 | 0 | 272 / 273 |
| 24.24 | 400 | 287 | 0.025 | 27 (0) | 0 | 0 | 0 | 259 / 248 |
| 26.19 | 381 | 338 | 0.007 | 0 (0) | 0 | 0 | 0 | 360 / 351 |
| 26.20 | 337 | 11 | 0.292 | 0 (0) | 0 | 0 | 0 | 462 / 452 |
| 24.17 (reused) | 344 | 172 | 0.015 | 0 (0) | 0 | 0 | 0 | 210 / 211 |
| 24.18 (reused) | 334 | 172 | 0.015 | 0 (0) | 0 | 0 | 0 | 275 / 278 |
| 26.17 (reused) | 334 | 172 | 0.015 | 0 (0) | 0 | 0 | 0 | 288 / 288 |

26.20's largest DSL record over 6,000 seeds (1,178 of the 1,180 start and template pairs) is also 462 / 452; the test `test_26_20_longest_run_fits_512` checks the longest run (n₀ = 283, 13 moves) under every template. The 24.24 answer-in-question count is §8 B-2 here (single digits by coincidence).

Not verified:

- The Lean kernel checked the 10 records of §5, 32 L86 probes and, through admission, every draw of seeds 1-400 (with `u`). Draws past seed 400 were not kernel-checked. 26.20's longest run (n₀ = 283, 13 moves) is seed 266, so admission checked it.
- No training run has used these stages. `configs/runs/halfdrop_siblings_hd_b.yaml` is not wired into any schedule (the orchestrator wires the new end-of-run schedule).
- The review-only rules of STYLE.md §10 were read, not checked by a tool.
- The header counts of proof-machinery.md (lanes per status, the L66 sentence) were not updated; HD-A edits the same file.
