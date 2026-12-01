# Trace family: proof_machinery.core_wide_siblings

Status: new sibling family, written to [STYLE.md](../STYLE.md) v2.1 (2026-09-26); the lint result is in §11.

Lean op lanes (Spec 03 T-606, S3-LQ, 2026-10-01): every value and claim lane block below states `op:` lines (`tool_records/ops/lean.py`); a verdict lane keeps its template until a Lean op lane can declare its labels (`ignored/spec03/s3-lq/needs/`). A proof quoted in the prose below describes the template the op lane replaced. F-1 (maintainer ruling 2026-10-05, W-F1): 24.17, 24.18 and 24.20 state the evaluated target, so the answer weight sits on the computed value in the statement (rule `claim_statement_hole`), not on a parked `have`.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: SIB-BESIDE-H4. Date: 2026-09-26.

This family holds the wide-instance siblings of ten `core` lanes of bands
24-26 (maintainer ruling R1: the old stages are not edited). All ten meet
[proof-machinery.md §8](proof-machinery.md#8-beside-stage-requirements) B-37
(DIVERSITY-1 H4). The old lanes draw 6 to 12 instances. The siblings draw the
B-37 ranges and keep the old statements and proofs. The questions also meet the
non-blocking requirements of that table B-1 and B-2 (no question forbids the proof), B-27 and
B-28 (k², k³ and 4k are computed in the trace, never printed in the question)
and B-18 and B-19 (the question discloses the route). One generator module
holds all ten: `generators/beside_siblings/proof_core_24_26.py`.

## 1. Substages covered

| id | name | generator | beside_of | requirement | lanes |
|---|---|---|---|---|---|
| 24.17 | Square Divisor, wide k | `core_square_divisor_24_17` | 24.1 | proof-machinery.md §8 B-37: k from 2 to 201; B-28: k² computed | `core` |
| 24.18 | Dependency Lemma, wide k | `core_dependency_lemma_24_18` | 24.3 | B-37: k from 2 to 201; the answer is the lemma L1 | `core` |
| 24.19 | Rewrite Chain, wide k | `core_rewrite_chain_24_19` | 24.4 | B-37: k from 2 to 201; the coefficient 4k is computed | `core` |
| 24.20 | Conjunction Bounds, wide k | `core_conjunction_bounds_24_20` | 24.5 | B-37: k from 2 to 201; k² and k³ computed | `core` |
| 24.21 | Forall Even Power | `core_forall_even_power_24_21` | 24.7 | B-37: even e from 2 to 40, 6 variable names | `core` |
| 25.17 | Minus One Non-Residue | `core_minus_one_nonresidue_25_17` | 25.1 | B-37: every m ≤ 20 where −1 is a non-residue (14 moduli) | `core` |
| 25.18 | Non-Residue by Contradiction | `core_nonresidue_raa_25_18` | 25.3 | B-37: every non-residue t of every m ≤ 13 (43 pairs) | `core` |
| 25.19 | Parity Product, wide c | `core_parity_product_25_19` | 25.7 | B-37: odd c from 1 to 399 | `core` |
| 25.20 | Non-Residue mod 8 and 9 | `core_nonresidue_mod89_25_20` | 25.9 | B-37: the 10 pairs of 25.9, new question frames | `core` |
| 26.17 | Scaled Odd Sum, wide c | `core_scaled_odd_sum_26_17` | 26.3 | B-37: c from 1 to 200 | `core` |

Every stage has one lane, so no template group mixes lanes. The ids 24.17-24.21, 25.17-25.20 and 26.17 were the next free numbers of each band when SIB-BESIDE-H4 claimed them.

```coverage
module: beside_siblings/proof_core_24_26.py
stage | lane | tool | status | note
24.17 | core | lean | record | claim, the statement is the target with k² evaluated, `k² ∣ n ^ 2` (§9, F-1; proof-machinery.md §8 B-37)
24.18 | core | lean | record | claim, record answer `n^2 = k²·m^2` read from L1; the statement is L1 with k² evaluated (§9, F-1; proof-machinery.md §8 B-37)
24.19 | core | lean | record | value, the coefficient of ab (proof-machinery.md §8 B-37)
24.20 | core | lean | record | claim, record answer (k², k³); both are evaluated in the statement (§9, F-1; proof-machinery.md §8 B-37)
24.21 | core | lean | record | claim, 6 signatures, one per variable name; 114 of the 120 instances drawn in seeds 1-400 (proof-machinery.md §8 B-37)
25.17 | core | lean | record | claim, residue split by `interval_cases` over r = n mod m (§9); every modulus m ≤ 20 where −1 is a non-residue (proof-machinery.md §8 B-37)
25.18 | core | lean | record | claim, residue split after `Classical.byContradiction` (§9, proof-machinery.md §8 B-37)
25.19 | core | lean | record | claim, parity split (proof-machinery.md §8 B-37)
25.20 | core | lean | record | claim, residue split (§9); the 10 pairs of 25.9 (proof-machinery.md §8 B-37)
26.17 | core | lean | record | claim, strong induction; `wording: 0` (proof-machinery.md §8 B-37)
```

## 2. Tool

`lean` for every lane (bands 9-30, STYLE.md §6.1). Nine lanes are claims: the
answer is the proved statement. The computed values k² and k³ sit in the
statement (24.17, 24.18, 24.20; §9, F-1), and the residue set in the proof's
case split. 24.19 is a value lane
with hole type ℤ, and its uniqueness theorem `u` is the old 24.4 one.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1`
(cert_payload lines omitted), token counts as printed.

24.17, seed 1 (tokens 209  answer '21,609 ∣ n^2'):

```text
Let n be an integer divisible by 147. Squaring the hypothesis gives the target 147^2 ∣ n^2. Evaluate 147^2 and state the target.
<|S|>
<|0|> given: n∈ℤ; H1: 147∣n
<|1|> goal: T1: 147²∣n²
<|2|> route: normalize
<|3|> eval: 147²=147·147=21,609
<|4|> sub: H1 → n=147·m, m∈ℤ → n²=21,609·m²
<|5|> check: 21,609·m²÷21,609=m²∈ℤ ✓
<|6|> answer: 21,609 ∣ n^2
<|/S|>
<|A|>
21,609 ∣ n^2
<|/A|>
```

24.18, seed 1 (tokens 277  answer 'n^2 = 21,609·m^2'):

```text
Let n be an integer with 147 ∣ n, and write n = 147m with m an integer. Give the lemma L1 that writes n^2 as a number times m^2; the target 147^2 ∣ n^2 depends on it.
<|S|>
<|0|> given: H1: 147∣n; n=147·m, m∈ℤ
<|1|> goal: L1: n²=c·m²; T1: 147²∣n² ← L1
<|2|> route: dependency_graph
<|3|> eval: n²=(147·m)²=147²·m²
<|4|> eval: 147²=147·147=21,609
<|5|> eval: L1: n²=147²·m²=21,609·m²
<|6|> check: T1 ← L1: n²÷21,609=m²∈ℤ ✓
<|7|> answer: n^2 = 21,609·m^2
<|/S|>
<|A|>
n^2 = 21,609·m^2
<|/A|>
```

24.19, seed 1 (tokens 264  answer '588ab'):

```text
Expand (a+147b)^2-(a-147b)^2 one rewrite at a time and give the resulting monomial.
<|S|>
<|0|> given: (a+147b)²−(a−147b)², a,b∈ℤ
<|1|> goal: c·ab
<|2|> route: identity_construction
<|3|> rw: (a+147b)²=a²+2·147ab+147²b²=a²+294ab+21,609b²
<|4|> rw: (a−147b)²=a²−2·147ab+147²b²=a²−294ab+21,609b²
<|5|> rw: difference=(294+294)ab=588ab
<|6|> check: a=b=1: (1+147)²−(1−147)²=21,904−21,316=588 ✓
<|7|> answer: 588ab
<|/S|>
<|A|>
588ab
<|/A|>
```

24.20, seed 1 (tokens 334  answer 'n^2 ≥ 21,609, n^3 ≥ 3,176,523'):

```text
An integer n satisfies n ≥ 147. Split the goal n^2 ≥ 147^2 ∧ n^3 ≥ 147^3 into two subgoals, close each, and state both bounds with the powers evaluated.
<|S|>
<|0|> given: n∈ℤ; H1: n≥147
<|1|> goal: T1: n²≥147² ∧ n³≥147³
<|2|> route: conjunction_split
<|3|> eval: 147²=147·147=21,609
<|4|> eval: 147³=21,609·147=3,176,523
<|5|> case: T1a: n≥147>0 → n²≥147²=21,609
<|6|> case: T1b: n≥147>0 → n³≥147³=3,176,523
<|7|> check: T1a: n²≥21,609 ∧ T1b: n³≥3,176,523 → T1 ✓
<|8|> answer: n^2 ≥ 21,609, n^3 ≥ 3,176,523
<|/S|>
<|A|>
n^2 ≥ 21,609, n^3 ≥ 3,176,523
<|/A|>
```

24.21, seed 1 (tokens 124  answer 'k^6 ≥ 0'):

```text
For all integers k, show k^6 ≥ 0: introduce a fresh k and discharge the goal.
<|S|>
<|0|> given: ∀ k∈ℤ: k^6 ≥ 0
<|1|> goal: intro k; close k^6 ≥ 0
<|2|> route: forall_intro
<|3|> eval: 6=2·3 → k^6=(k^3)²
<|4|> check: (k^3)² ≥ 0 ✓
<|5|> answer: k^6 ≥ 0
<|/S|>
<|A|>
k^6 ≥ 0
<|/A|>
```

25.17, seed 1 (tokens 267  answer '(n^2 + 1) mod 15 ≠ 0'):

```text
Show that no integer n satisfies n^2+1 ≡ 0 (mod 15), by comparing with the square residues mod 15.
<|S|>
<|0|> given: n∈ℤ; H: (n²+1) \bmod 15 = 0
<|1|> goal: ⊥
<|2|> route: square_residue_table
<|3|> rw: H → n² \bmod 15 = 15−1 = 14
<|4|> eval: r=0..14: r² \bmod 15 = 0,1,4,9,1,10,6,4,4,6,10,1,9,4,1
<|5|> eval: {n² \bmod 15} = {0, 1, 4, 6, 9, 10}
<|6|> check: 14 ∉ {0, 1, 4, 6, 9, 10} → ⊥ ✓
<|7|> answer: (n^2 + 1) mod 15 ≠ 0
<|/S|>
<|A|>
(n^2 + 1) mod 15 ≠ 0
<|/A|>
```

25.18, seed 1 (tokens 243  answer 'x^2 mod 12 ≠ 11'):

```text
Prove by contradiction that x^2 mod 12 ≠ 11 for every integer x: assume x^2 mod 12 = 11 and exhaust the residues.
<|S|>
<|0|> given: x∈ℤ
<|1|> goal: x² \bmod 12 ≠ 11
<|2|> route: by_contra
<|3|> gate: ¬(x² \bmod 12 ≠ 11) → x² \bmod 12 = 11
<|4|> eval: r=0..11: r² \bmod 12 = 0,1,4,9,4,1,0,1,4,9,4,1
<|5|> eval: {x² \bmod 12} = {0, 1, 4, 9}
<|6|> check: 11 ∉ {0, 1, 4, 9} → ⊥ ✓
<|7|> answer: x^2 mod 12 ≠ 11
<|/S|>
<|A|>
x^2 mod 12 ≠ 11
<|/A|>
```

25.19, seed 1 (tokens 240  answer '2 ∣ n(n+291)'):

```text
Show that n(n+291) is even for every integer n, by splitting on n mod 2.
<|S|>
<|0|> given: n∈ℤ; c=291
<|1|> goal: 2 ∣ n(n+291)
<|2|> route: parity_case_split
<|3|> eval: 291 \bmod 2 = 1
<|4|> case: n≡0 (\bmod 2) → n(n+291) ≡ 0·(0+1) = 0
<|5|> case: n≡1 (\bmod 2) → n(n+291) ≡ 1·(1+1) = 2 ≡ 0
<|6|> check: n≡0 → 0; n≡1 → 2≡0 (\bmod 2) → 2 ∣ n(n+291) ✓
<|7|> answer: 2 ∣ n(n+291)
<|/S|>
<|A|>
2 ∣ n(n+291)
<|/A|>
```

25.20, seed 1 (tokens 216  answer 'x^2 mod 9 ≠ 8'):

```text
Is there an integer x with x^2 ≡ 8 (mod 9)? Prove there is none from the squares mod 9.
<|S|>
<|0|> given: x∈ℤ
<|1|> goal: x² \bmod 9 ≠ 8
<|2|> route: square_residue_table
<|3|> gate: ¬(x² \bmod 9 ≠ 8) → x² \bmod 9 = 8
<|4|> eval: r=0..8: r² \bmod 9 = 0,1,4,0,7,7,0,4,1
<|5|> eval: {x² \bmod 9} = {0, 1, 4, 7}
<|6|> check: 8 ∉ {0, 1, 4, 7} → ⊥ ✓
<|7|> answer: x^2 mod 9 ≠ 8
<|/S|>
<|A|>
x^2 mod 9 ≠ 8
<|/A|>
```

26.17, seed 1 (tokens 277  answer 'S(n) = 146n^2'):

```text
Let S(n) be the sum of 146(2i+1) over i = 0, …, n−1. Find a closed form for S(n) and prove it by strong induction on n.
<|S|>
<|0|> given: S(n)=Σ_{i<n} 146(2i+1), n∈ℕ
<|1|> goal: closed form of S(n)
<|2|> route: strong_induction
<|3|> eval: S(1)=146·1=146; S(2)=146+146·3=584=146·2²
<|4|> gate: IH: S(j)=146j² ∀ j≤k
<|5|> eval: S(k+1)=S(k)+146(2k+1)=146k²+146(2k+1)=146(k²+2k+1)=146(k+1)²
<|6|> check: S(0)=0=146·0² ✓
<|7|> answer: S(n) = 146n^2
<|/S|>
<|A|>
S(n) = 146n^2
<|/A|>
```

## 4. Instance and IR

- 24.17, 24.18, 24.20: `k ∈ [2, 201]`, `n ∈ ℤ`, hypothesis `k ∣ n` (24.17, 24.18) or `n ≥ k` (24.20). 24.17 `ans := k²∣n²` (label); 24.18 `ans := n² = k²·m²` (record, `$0 := k²`); 24.20 `ans := (k², k³)` (record).
- 24.19: `k ∈ [2, 201]`; `ans := 4k`, the coefficient of `ab` in `(a+kb)² − (a−kb)²`; answer_type int (record read `$0ab`).
- 24.21: `v ∈ {n, m, x, t, k, y}`, `e ∈ {2, 4, …, 40}`; `ans := v^e ≥ 0` (claim echo, label).
- 25.17: `m ∈ {3, 4, 6, 7, 8, 9, 11, 12, 14, 15, 16, 18, 19, 20}`, the m ≤ 20 with `m − 1 ∉ {r² mod m}`; `ans := (n²+1) mod m ≠ 0` (label).
- 25.18: `(m, t)` uniform over the 43 pairs with `2 ≤ m ≤ 13`, `t ∉ {r² mod m}`; 25.20: the same over `m ∈ {8, 9}` (10 pairs); `ans := x² mod m ≠ t` (claim echo, label).
- 25.19: odd `c ∈ [1, 399]`; `ans := 2 ∣ n(n+c)` (label).
- 26.17: `c ∈ [1, 200]`, `S(n) := Σ_{i<n} c(2i+1)`; `ans := S(n) = cn²` (`S(n) = n^2` at c = 1; label).
- The data is on `cert_payload` (`instance`, `branch`, `sibling_family` and the fields above). The oracle `certification/oracles/beside_families_h4.py` recomputes each answer with its own code and binds the trace's `check:` line (C2).

## 5. Tool records

Every record below is rendered by `scripts/trace_design/make_record.py` from a
real draw of the new stage (`source: sampler`): the seed-1 draw, and the draw
with the largest record over seeds 1-400 (STYLE §9).

### 5.1 24.17 (claim)

```lane
stage: 24.17
lane: core
tool: lean
kind: claim
type: record
read: $0 ∣ n^2 => $0
hole-type: ℤ
op: square_divides(n1)
```

```record
stage: 24.17
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 152
---
Let n be an integer divisible by 147. Squaring the hypothesis gives the target 147^2 ∣ n^2. Evaluate 147^2 and state the target.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) (h1 : 147 ∣ n) : 21609 ∣ n ^ 2 := by
  rw [show (21609 : ℤ) = 147 ^ 2 by norm_num]
  exact pow_dvd_pow_of_dvd h1 2
<|/tool|>
<|A|>21,609 ∣ n^2<|/A|><|endoftext|>
```

```record
stage: 24.17
lane: core
seed: 202
source: sampler
tool: lean
kind: claim
note: the largest record over the draws of seeds 1-400 (STYLE §9)
tokens: 153
---
Hypothesis: 167 ∣ n for an integer n. Target: 167^2 ∣ n^2. Rewrite the target with 167^2 as a number.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) (h1 : 167 ∣ n) : 27889 ∣ n ^ 2 := by
  rw [show (27889 : ℤ) = 167 ^ 2 by norm_num]
  exact pow_dvd_pow_of_dvd h1 2
<|/tool|>
<|A|>27,889 ∣ n^2<|/A|><|endoftext|>
```

### 5.2 24.18 (claim)

```lane
stage: 24.18
lane: core
tool: lean
kind: claim
type: record
read: n^2 = $0·m^2 => $0
hole-type: ℤ
op: square_divides_lemma(n1)
```

```record
stage: 24.18
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 189
---
Let n be an integer with 147 ∣ n, and write n = 147m with m an integer. Give the lemma L1 that writes n^2 as a number times m^2; the target 147^2 ∣ n^2 depends on it.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) (h1 : 147 ∣ n) : ∃ m : ℤ, n = 147 * m ∧ n ^ 2 = 21609 * m ^ 2 := by
  obtain ⟨m, h2⟩ := h1
  exact ⟨m, h2, by rw [h2]; ring⟩
<|/tool|>
<|A|>n^2 = 21,609·m^2<|/A|><|endoftext|>
```

```record
stage: 24.18
lane: core
seed: 205
source: sampler
tool: lean
kind: claim
note: the largest record over the draws of seeds 1-400 (STYLE §9)
tokens: 189
---
Let n be an integer with 125 ∣ n, and write n = 125m with m an integer. Give the lemma L1 that writes n^2 as a number times m^2; the target 125^2 ∣ n^2 depends on it.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) (h1 : 125 ∣ n) : ∃ m : ℤ, n = 125 * m ∧ n ^ 2 = 15625 * m ^ 2 := by
  obtain ⟨m, h2⟩ := h1
  exact ⟨m, h2, by rw [h2]; ring⟩
<|/tool|>
<|A|>n^2 = 15,625·m^2<|/A|><|endoftext|>
```

### 5.3 24.19 (value)

```lane
stage: 24.19
lane: core
tool: lean
kind: value
type: record
read: $0ab => $0
hole-type: ℤ
op: square_difference_coefficient(n1)
```

```record
stage: 24.19
lane: core
seed: 1
source: sampler
tool: lean
kind: value
tokens: 103
---
Expand (a+147b)^2-(a-147b)^2 one rewrite at a time and give the resulting monomial.
<|tool|>lean
import Mathlib
theorem t (a b : ℤ) : (a + 147 * b) ^ 2 - (a - 147 * b) ^ 2 = 588 * a * b := by
  ring
<|/tool|>
<|A|>588ab<|/A|><|endoftext|>
```

```record
stage: 24.19
lane: core
seed: 28
source: sampler
tool: lean
kind: value
note: the largest record over the draws of seeds 1-400 (STYLE §9)
tokens: 106
---
Rewrite (a+192b)^2-(a-192b)^2 step by step until no square remains. Which monomial is left?
<|tool|>lean
import Mathlib
theorem t (a b : ℤ) : (a + 192 * b) ^ 2 - (a - 192 * b) ^ 2 = 768 * a * b := by
  ring
<|/tool|>
<|A|>768ab<|/A|><|endoftext|>
```

### 5.4 24.20 (claim)

```lane
stage: 24.20
lane: core
tool: lean
kind: claim
type: record
read: n^2 ≥ $0, n^3 ≥ $1 => ($0, $1)
hole-type: ℤ ; ℤ
op: power_bounds_evaluated(n1)
```

```record
stage: 24.20
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 170
---
An integer n satisfies n ≥ 147. Split the goal n^2 ≥ 147^2 ∧ n^3 ≥ 147^3 into two subgoals, close each, and state both bounds with the powers evaluated.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) (h1 : n ≥ 147) : n ^ 2 ≥ 21609 ∧ n ^ 3 ≥ 3176523 := by
  constructor
  · nlinarith
  · nlinarith [sq_nonneg (n - 147)]
<|/tool|>
<|A|>n^2 ≥ 21,609, n^3 ≥ 3,176,523<|/A|><|endoftext|>
```

```record
stage: 24.20
lane: core
seed: 372
source: sampler
tool: lean
kind: claim
note: the largest record over the draws of seeds 1-400 (STYLE §9)
tokens: 174
---
From n ≥ 183, close the conjunction n^2 ≥ 183^2 ∧ n^3 ≥ 183^3 one half at a time; report each half with 183^2 and 183^3 evaluated.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) (h1 : n ≥ 183) : n ^ 2 ≥ 33489 ∧ n ^ 3 ≥ 6128487 := by
  constructor
  · nlinarith
  · nlinarith [sq_nonneg (n - 183)]
<|/tool|>
<|A|>n^2 ≥ 33,489, n^3 ≥ 6,128,487<|/A|><|endoftext|>
```

### 5.5 24.21 (claim)

```lane
stage: 24.21
lane: core
tool: lean
kind: claim
type: label
op: search('n[*^]', q) => even_power_nonneg_n(n1, n2)
op: search('m[*^]', q) => even_power_nonneg_m(n1, n2)
op: search('x[*^]', q) => even_power_nonneg_x(n1, n2)
op: search('t[*^]', q) => even_power_nonneg_t(n1, n2)
op: search('k[*^]', q) => even_power_nonneg_k(n1, n2)
op: search('y[*^]', q) => even_power_nonneg_y(n1, n2)
```

```record
stage: 24.21
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 109
---
For all integers k, show k^6 ≥ 0: introduce a fresh k and discharge the goal.
<|tool|>lean
import Mathlib
theorem t : ∀ k : ℤ, k ^ 6 ≥ 0 := by
  intro k
  have h1 : (6 : ℕ) = 3 + 3 := by decide +kernel
  exact Even.pow_nonneg ⟨3, h1⟩ k
<|/tool|>
<|A|>k^6 ≥ 0<|/A|><|endoftext|>
```

```record
stage: 24.21
lane: core
seed: 120
source: sampler
tool: lean
kind: claim
note: the largest record over the draws of seeds 1-400 (STYLE §9)
tokens: 118
---
Over the integers, certify the universal claim m^38 ≥ 0 for all m by forall-introduction.
<|tool|>lean
import Mathlib
theorem t : ∀ m : ℤ, m ^ 38 ≥ 0 := by
  intro m
  have h1 : (38 : ℕ) = 19 + 19 := by decide +kernel
  exact Even.pow_nonneg ⟨19, h1⟩ m
<|/tool|>
<|A|>m^38 ≥ 0<|/A|><|endoftext|>
```

### 5.6 25.17 (claim)

```lane
stage: 25.17
lane: core
tool: lean
kind: claim
type: label
op: search('≡ 0', q) => square_plus_one_nonzero(n4)
op: square_plus_one_nonzero(n3)
```

```record
stage: 25.17
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 193
---
Show that no integer n satisfies n^2+1 ≡ 0 (mod 15), by comparing with the square residues mod 15.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : (n ^ 2 + 1) % 15 ≠ 0 := by
  have h1 : 0 ≤ n % 15 := Int.emod_nonneg n (by norm_num)
  have h2 : n % 15 < 15 := Int.emod_lt_of_pos n (by norm_num)
  interval_cases h3 : n % 15 <;> simp [pow_succ, Int.add_emod, Int.mul_emod, h3]
<|/tool|>
<|A|>(n^2 + 1) mod 15 ≠ 0<|/A|><|endoftext|>
```

```record
stage: 25.17
lane: core
seed: 372
source: sampler
tool: lean
kind: claim
note: the largest record over the draws of seeds 1-400 (STYLE §9)
tokens: 195
---
Assume n^2+1 ≡ 0 (mod 18) for an integer n and derive a contradiction from the square residues mod 18.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : (n ^ 2 + 1) % 18 ≠ 0 := by
  have h1 : 0 ≤ n % 18 := Int.emod_nonneg n (by norm_num)
  have h2 : n % 18 < 18 := Int.emod_lt_of_pos n (by norm_num)
  interval_cases h3 : n % 18 <;> simp [pow_succ, Int.add_emod, Int.mul_emod, h3]
<|/tool|>
<|A|>(n^2 + 1) mod 18 ≠ 0<|/A|><|endoftext|>
```

### 5.7 25.18 (claim)

```lane
stage: 25.18
lane: core
tool: lean
kind: claim
type: label
op: search('≡', q) => square_nonresidue(n3, n2)
op: search('is not a square residue', q) => square_nonresidue(n2, n1)
op: square_nonresidue(n2, n3)
```

```record
stage: 25.18
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 192
---
Prove by contradiction that x^2 mod 12 ≠ 11 for every integer x: assume x^2 mod 12 = 11 and exhaust the residues.
<|tool|>lean
import Mathlib
theorem t (x : ℤ) : x ^ 2 % 12 ≠ 11 := by
  intro h1
  have h2 : 0 ≤ x % 12 := Int.emod_nonneg x (by norm_num)
  have h3 : x % 12 < 12 := Int.emod_lt_of_pos x (by norm_num)
  interval_cases h4 : x % 12 <;> simp [pow_succ, Int.mul_emod, h4] at h1
<|/tool|>
<|A|>x^2 mod 12 ≠ 11<|/A|><|endoftext|>
```

```record
stage: 25.18
lane: core
seed: 280
source: sampler
tool: lean
kind: claim
note: the largest record over the draws of seeds 1-400 (STYLE §9)
tokens: 192
---
Prove by contradiction that x^2 mod 11 ≠ 10 for every integer x: assume x^2 mod 11 = 10 and exhaust the residues.
<|tool|>lean
import Mathlib
theorem t (x : ℤ) : x ^ 2 % 11 ≠ 10 := by
  intro h1
  have h2 : 0 ≤ x % 11 := Int.emod_nonneg x (by norm_num)
  have h3 : x % 11 < 11 := Int.emod_lt_of_pos x (by norm_num)
  interval_cases h4 : x % 11 <;> simp [pow_succ, Int.mul_emod, h4] at h1
<|/tool|>
<|A|>x^2 mod 11 ≠ 10<|/A|><|endoftext|>
```

### 5.8 25.19 (claim)

```lane
stage: 25.19
lane: core
tool: lean
kind: claim
type: label
op: search('2 divides', q) => parity_product(n2)
op: parity_product(n1)
```

```record
stage: 25.19
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 150
---
Show that n(n+291) is even for every integer n, by splitting on n mod 2.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : 2 ∣ n * (n + 291) := by
  have h1 : n % 2 = 0 ∨ n % 2 = 1 := by omega
  rcases h1 with h2 | h2 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h2]
<|/tool|>
<|A|>2 ∣ n(n+291)<|/A|><|endoftext|>
```

```record
stage: 25.19
lane: core
seed: 37
source: sampler
tool: lean
kind: claim
note: the largest record over the draws of seeds 1-400 (STYLE §9)
tokens: 157
---
For every integer n, decide the parity of n(n+317) from the two cases n even and n odd, and state the result.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : 2 ∣ n * (n + 317) := by
  have h1 : n % 2 = 0 ∨ n % 2 = 1 := by omega
  rcases h1 with h2 | h2 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h2]
<|/tool|>
<|A|>2 ∣ n(n+317)<|/A|><|endoftext|>
```

### 5.9 25.20 (claim)

```lane
stage: 25.20
lane: core
tool: lean
kind: claim
type: label
op: search('≡|divisible', q) => square_nonresidue(n3, n2)
op: search('remainder', q) => square_nonresidue(n2, n1)
op: search('List the squares', q) => square_nonresidue(n1, n4)
op: square_nonresidue(n2, n3)
```

```record
stage: 25.20
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 175
---
Is there an integer x with x^2 ≡ 8 (mod 9)? Prove there is none from the squares mod 9.
<|tool|>lean
import Mathlib
theorem t (x : ℤ) : x ^ 2 % 9 ≠ 8 := by
  intro h1
  have h2 : 0 ≤ x % 9 := Int.emod_nonneg x (by norm_num)
  have h3 : x % 9 < 9 := Int.emod_lt_of_pos x (by norm_num)
  interval_cases h4 : x % 9 <;> simp [pow_succ, Int.mul_emod, h4] at h1
<|/tool|>
<|A|>x^2 mod 9 ≠ 8<|/A|><|endoftext|>
```

```record
stage: 25.20
lane: core
seed: 36
source: sampler
tool: lean
kind: claim
note: the largest record over the draws of seeds 1-400 (STYLE §9)
tokens: 175
---
Is there an integer x with x^2 ≡ 2 (mod 8)? Prove there is none from the squares mod 8.
<|tool|>lean
import Mathlib
theorem t (x : ℤ) : x ^ 2 % 8 ≠ 2 := by
  intro h1
  have h2 : 0 ≤ x % 8 := Int.emod_nonneg x (by norm_num)
  have h3 : x % 8 < 8 := Int.emod_lt_of_pos x (by norm_num)
  interval_cases h4 : x % 8 <;> simp [pow_succ, Int.mul_emod, h4] at h1
<|/tool|>
<|A|>x^2 mod 8 ≠ 2<|/A|><|endoftext|>
```

### 5.10 26.17 (claim)

```lane
stage: 26.17
lane: core
tool: lean
kind: claim
type: label
wording: 0
op: search('Σ', q) => odd_sum_strong_induction(n3)
op: odd_sum_strong_induction(n1)
```

```record
stage: 26.17
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 193
---
Let S(n) be the sum of 146(2i+1) over i = 0, …, n−1. Find a closed form for S(n) and prove it by strong induction on n.
<|tool|>lean
import Mathlib
theorem t : ∀ n : ℕ, ∑ i ∈ Finset.range n, 146 * (2 * i + 1) = 146 * n ^ 2 := by
  intro n
  induction n using Nat.strong_induction_on with
  | _ n ih =>
    rcases n with _ | k
    · simp
    · rw [Finset.sum_range_succ, ih k (Nat.lt_succ_self k)]; ring
<|/tool|>
<|A|>S(n) = 146n^2<|/A|><|endoftext|>
```

```record
stage: 26.17
lane: core
seed: 37
source: sampler
tool: lean
kind: claim
note: the largest record over the draws of seeds 1-400 (STYLE §9)
tokens: 203
---
For natural n, S(n) = 159(2·0+1) + 159(2·1+1) + … + 159(2(n−1)+1). State the closed form and prove it by strong induction.
<|tool|>lean
import Mathlib
theorem t : ∀ n : ℕ, ∑ i ∈ Finset.range n, 159 * (2 * i + 1) = 159 * n ^ 2 := by
  intro n
  induction n using Nat.strong_induction_on with
  | _ n ih =>
    rcases n with _ | k
    · simp
    · rw [Finset.sum_range_succ, ih k (Nat.lt_succ_self k)]; ring
<|/tool|>
<|A|>S(n) = 159n^2<|/A|><|endoftext|>
```

## 6. Contract check

- 24.17: the question states k and the target k²∣n² and asks to evaluate k²; the trace evaluates k², substitutes n = k·m and checks the quotient. One route.
- 24.18: the question names the lemma L1 (n² as a number times m²) and the substitution n = km; the trace expands (km)², evaluates k² and states L1.
- 24.19: the question asks for the expansion one rewrite at a time; the trace expands each square, subtracts and reads the coefficient 4k.
- 24.20: the question names the conjunction split; the trace evaluates k² and k³ and derives each bound from n ≥ k ≥ 0.
- 24.21: the question names forall-introduction; the trace writes e = 2·(e/2) and the square. The answer is the claim itself (claim echo, proof-machinery.md §8 taxonomy), so the stage teaches the proof, not the value.
- 25.17, 25.18, 25.20: the question names the residue table (25.18 also names the contradiction); the trace lists r² mod m for r = 0, …, m−1 in order, the residue set, and the membership check. 25.18 and 25.20 are claim echoes; 25.17's answer restates the question's congruence as a non-divisibility.
- 25.19: the question names the split on n mod 2; the trace reduces c mod 2 and evaluates both cases in order 0, 1.
- 26.17: the question names strong induction; the trace evaluates S(1), S(2), states the hypothesis, does the step and checks S(0). The answer cn² is not in the question.
- Hidden choices: none. Each question fixes the route, and every value in the trace is computed from the question's numbers.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

Requirements that these siblings still carry, for a later sibling. None blocks
a tool record.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | 25.17 and 25.20 have 14 and 10 instances, the whole range B-37 allows. The modal answer share is 0.09 and 0.12. More instances need a wider modulus range, which B-37 does not ask for. | draws of seeds 1-400 | no |

## 9. Conventions

- 26.17 declares `wording: 0`: the question writes the sum as "over i = 0, …, n−1", and the statement writes `Finset.range n`, which has no 0.
- 25.17, 25.18 and 25.20 prove the residue table with one proof text for every m: bound r = n mod m to 0 ≤ r < m, rewrite the claim to r, and `interval_cases r <;> norm_num` checks the m residues in order, as the DSL's table does. Reason: STYLE v2.2 gives a lane one proof text (§8.4.4, L83), and the old 25.1 and 25.3 proof writes an m-term disjunction and an m-way `rcases`, whose text changes with m. That form was also long: 503-554 SmolLM2 tokens at m = 18, 19, 20 over seeds 1-400. Rejected: `decide` over `ZMod m`, which is shorter but hides the residue order the DSL shows.
- 24.17, 24.18 and 24.20 state the evaluated target the answer names (maintainer ruling 2026-10-05, lean-recipes.md F-1): 24.17 `theorem t (n : ℤ) (h1 : 147 ∣ n) : 21609 ∣ n ^ 2`, proved by `rw [show (21609 : ℤ) = 147 ^ 2 by norm_num]` and `exact pow_dvd_pow_of_dvd h1 2`; 24.18 the lemma L1 itself, `∃ m : ℤ, n = 147 * m ∧ n ^ 2 = 21609 * m ^ 2`, proved by `obtain` and `ring`; 24.20 `n ^ 2 ≥ 21609 ∧ n ^ 3 ≥ 3176523`, one `nlinarith` per goal. The statement is the model's output, not the question, so a computed value there does not copy the question (B-28 is about the question). The op computes k² and k³ from the question and refuses a guess that reads otherwise (`value_disagrees`), because no uniqueness theorem pins a claim's value (`147 ∣ n → 49 ∣ n ^ 2` holds too). Rejected: the v2.2 form `k ^ 2 ∣ n ^ 2` with `have h2 : (k : ℤ) ^ 2 = k² := by norm_num`, `rw [h2]` and `exact h2 ▸ …` (F-1: the `rw` and the `▸` are no-ops, the value is parked in a `have` the proof needs only by name); for 24.18, the target `k² ∣ n ^ 2` with L1 inside the proof, because the answer is L1, not the target.

## 10. Open questions for the maintainer

None.

## 11. Not verified

Lint: `./.venv/bin/python scripts/trace_design/lint_records.py docs/specs/02-track-b-curriculum-and-rl/traces/band-24-27-proof-machinery/core-wide-siblings.md --jobs 1` → `SUMMARY PASS (v2 rules): admissible records 20 (20 pass, 0 fail; python 0/0, lean 20/20), beside design exemplars (NOT admissible) 0/0, controls 0/0, violations 0`, with 60 Lean probes (L86) and no record over 512 tokens.

Not verified:

- The Lean kernel checked the records of §5 and two extra files through `scripts/trace_design/lean_check.sh` (exit 0, no `sorryAx`, no warning). The first (79 theorems) holds the lane proof text at every one of the 14 moduli of 25.17, the 43 pairs of 25.18, the 10 pairs of 25.20, and e = 2 and 40 for each of the 6 variable names of 24.21. The second (73 theorems, before the residue proof changed) holds k = 201 for 24.17-24.20, c = 399 for 25.19 and c = 200 for 26.17; earlier checks covered k = 2 and 200 and c = 1. Draws between the bounds of 24.17-24.20, 25.19 and 26.17 were not all checked; the lint's L86 probe checks one per question template.
- The admission path that would emit these records from the sampler (the tool_records emitter) was not run on these stages. The records are rendered by `make_record.py` with bodies built from the lane templates.
- The review-only rules of STYLE.md §10 were read, not checked by a tool.
- No training run has used these stages. The fragment `configs/runs/beside_siblings_bundled.yaml` is not wired into a run config.
