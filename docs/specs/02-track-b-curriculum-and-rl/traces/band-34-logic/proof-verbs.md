# Trace family: proof_verbs (band 34: for all, induction, contradiction; stages 34.13-34.21)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-16, W-C36); the `lint_records.py` result is in §11.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-C36 (Spec 03 stage building, T-703). Date: 2026-10-16. Measured at `4a2e379` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is a Lean op lane (STYLE v3.0 §8.5). The ops
are in `ops/lean_logic.py` (W-C36), except 34.19, which uses the 18.6 op
`square_residue_obstruction` of `ops/lean_meta.py`: its statement is already
the claim 34.19 names. An op reads the question's references, computes the
value itself and refuses a guess that is not that value (`value_disagrees`),
and it refuses references that are not an instance of the object its proof
assumes (`op_arg_type`) before it writes a statement.

The band-34 stages 34.1-34.12 (boolean logic) are in
[boolean-logic.md](boolean-logic.md); this file does not change them.

**Result.** 9 lanes. 8 `record`, 0 `beside`, 1 `none`.

## 1. Substages covered

Every stage is one generator of `src/olympiad_data/generators/proof_verbs.py`
with one lane, and every lane is its own template group.

| id | name | generator | question | answer (seed 1) |
|---|---|---|---|---|
| 34.13 | for all: residue image | `forall_residue_image_34_13` | every value of P(n) mod m over all integers n, P = a n² + b n + c | `{1,3}` |
| 34.14 | for all: forward difference | `forall_forward_difference_34_14` | P(n+1) − P(n) for a cubic P, expanded | `3n²+21n+3` |
| 34.15 | for all: order of a power | `forall_order_of_power_34_15` | ord(g^d) in an arbitrary group with ord(g) = k, and the gcd | `ord=3;gcd=7` |
| 34.16 | weak induction | `induction_weak_closed_form_34_16` | certify the closed form C = S by weak induction, then S(N) | `130` |
| 34.17 | strong induction | `induction_strong_split_recurrence_34_17` | certify C(n) = a n² for a split recurrence by strong induction, then T(N) | `108` |
| 34.18 | structural induction | `induction_structural_tree_34_18` | certify h(t) = (b + c) L(t) − c by structural induction, then h(t₀) | `28` |
| 34.19 | contradiction: residue table | `contradiction_qr_table_34_19` | show x² ≡ t (mod m) has no solution, give the square-residue table | `{0,1,4}` |
| 34.20 | contradiction: valuation parity | `contradiction_valuation_parity_34_20` | show N is not a square by the parity of v_p(N), give v_p(N) | `3` |
| 34.21 | contradiction: Erdős–Gallai | `contradiction_erdos_gallai_34_21` | show a degree sequence is not graphic at k = 2, give the deficit L − R | `3` |

```coverage
module: proof_verbs.py
stage | lane | tool | status | note
34.13 | forall_residue_image | lean | record | 28 answers, 290 instances, modal 10%
34.14 | forall_forward_difference | lean | record | 338 answers, 398 instances, modal 1%
34.15 | forall_order_of_power | lean | record | 50 answers, 137 instances, modal 6%; the gcd part of the answer is the question's d when d divides k (§8 B-3)
34.16 | induction_weak_closed_form | lean | record | 220 answers, 291 instances, modal 2%
34.17 | induction_strong_split_recurrence | lean | record | 20 answers, 20 instances, modal 6% (§8 B-2)
34.18 | induction_structural_tree | lean | none | no op can read the question: the tree is written in the span `t_0=node(leaf,...)`, which the transcriber keeps as residue (`subscript`), and `h(\mathrm{leaf})=b` is residue (`text-group`); no atom carries the tree, so no op can count its leaves (§8 B-1)
34.19 | contradiction_qr_table | lean | record | 7 answers, 49 instances, modal 22%
34.20 | contradiction_valuation_parity | lean | record | 4 answers, 303 instances, modal 29%
34.21 | contradiction_erdos_gallai | lean | record | 5 answers, 366 instances, modal 35%; over 512: the claim "no simple graph has these degrees" is proved for every instance by one linear-arithmetic argument over the ten adjacency indicators of `Fin 5`, which needs the indicator sum, symmetry, looplessness and ten bounds as hypotheses before `omega` (§9)
```

Counts: 9 rows; 8 `record`, 0 `beside`, 1 `none`. The census numbers are
over seeds 1-400 (every draw; no lane has a predicate): distinct answers,
distinct instances (the generator's instance data) and the share of the most
common answer.

## 2. Tool

Band 34 is in bands 31-84 (STYLE.md §6.1): a lane is `lean` when it passes
the probe, else `python`. Every lane with an op passes it: its statement is
the claim the question names (for all n, the induction claim, the
non-existence claim) with the asked value beside it, its `u` pins the value,
and the kernel checked every admitted draw (W-C36 gate file, N4). 34.21 was
first probed with `decide +kernel` on the `SimpleGraph` statement, which has
no `Decidable` instance (`failed to synthesize Decidable ¬∃ G x, ∀ (i : Fin 5),
G.degree i = ![3, 0, 3, 1, 2] i`, `ignored/spec03/w-c36/lean/evidence_34_21_decide.out`);
the adjacency-indicator proof of §5.9 passes.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 34.16 --seeds 1` (working tree on `4a2e379`).

```text
===== seed 1  generator 0 induction_weak_closed_form_34_16  lane induction_weak_closed_form  tokens 477  answer '130'
$S(1)=4$, $S(k+1)=S(k)+(4+2*k)$ for $k\ge1$, and $C(n)=4*n+2*n*(n-1)/2$. Certify $C=S$ by weak induction and report $S(10)$.
<|S|>
<|0|> given: S(1)=4; S(k+1)=S(k)+(4+2·k); C(n)=4·n+2·n(n−1)/2
<|1|> goal: S(10)
<|2|> route: weak_induction→eval
<|3|> induct_on: var=n; base=1; step_var=k; hyp=weak
<|4|> base_case: C(1)=4·1+2·1·0/2=4=S(1) ✓
<|5|> ind_hyp: range=k; S(k)=4·k+2·k(k−1)/2
<|6|> rw: C(k+1)−C(k)=4(k+1)−4·k+2[(k+1)k−k(k−1)]/2
<|7|> eval: 4(k+1)−4·k=4
<|8|> eval: (k+1)k−k(k−1)=2·k
<|9|> eval: 4+2·2·k/2=4+2·k
<|0|> ind_step: C(k+1)=C(k)+(4+2·k)=S(k+1) ✓
<|1|> prove_leaf: L_ind induction_skeleton closed_form=4*n+2*n*(n-1)/2; var=n; base=1; base_value=4; step_var=k; step_increment=4+2*k
<|2|> check: induction leaf=L_ind ✓
<|3|> eval: C(10)=4·10+2·10·(10−1)/2=40+90=130
<|4|> answer: 130
<|/S|>
<|A|>
130
<|/A|>
```

## 4. Instance and IR

- 34.13 and 34.14 write P as a math span `$P(n)=…$`; the lanes declare
  `functions=P`, so the span reads as the definition of a function of n. The
  statement writes the polynomial as the question writes it, `1 * n ^ 2`
  included (a step the question writes stays, DESIGN-GUIDE N-45, N-58).
- The other stages write their objects in spans the transcriber keeps as
  residue (`\operatorname{ord}`, `v_{3}(N)`, `[1,0,4,0,2]`: a list or a
  vector) or in spans whose structure the op does not need. Their ops take
  question numbers (`nN`) and check that every number is the one the
  stage's object writes at its place (34.16: `[1, a, 1, a, d, 1, a, d, 1, 2, N]`).
- Answer typing: 34.13 `set` into `Set ℤ`; 34.14 `record` into three `ℤ`
  coefficients (one `read:` line per answer form, the omitted term 0);
  34.15 `record` into `ℕ ; ℕ`; 34.16 `int` into `ℚ` (C has `/2`); 34.17,
  34.20 `int` into `ℕ`; 34.19 `set` into `Finset ℕ` (the 18.6 op); 34.21
  `int` into `ℤ`.

## 5. Tool records

Records: seeds are the first admitted seed of each lane and the seed of the
lane's largest admitted record.

### 5.1 34.13

The image of P mod m over ℤ as a set equality. One direction splits n by its
residue mod m (`residue_cases`, the recipe of the band-16 residue ops); the
other gives a witness below m for each value.

Largest admitted record of seeds 1-400: seed 48, 377 tokens.

```lane
stage: 34.13
lane: forall_residue_image
tool: lean
kind: value
type: set
hole-type: Set ℤ
declare: functions=P
op: poly_residue_image(m3, n1)
```

```record
stage: 34.13
lane: forall_residue_image
seed: 1
source: sampler
tool: lean
kind: value
tokens: 284
---
Take $n$ to be an arbitrary integer and consider it mod $4$. For $P(n)=1*n^2+3*n+1$, report every possible value of $P(n)\bmod 4$, true for all integers $n$.
<|tool|>lean
import Mathlib
theorem t : {r : ℤ | ∃ n : ℤ, (1 * n ^ 2 + 3 * n + 1) % 4 = r} = {1, 3} := by
  ext r
  constructor
  · rintro ⟨n, rfl⟩
    have h1 : 0 ≤ n % 4 := Int.emod_nonneg n (by norm_num)
    have h2 : n % 4 < 4 := Int.emod_lt_of_pos n (by norm_num)
    interval_cases h3 : n % 4 <;> simp [pow_succ, Int.add_emod, Int.mul_emod, h3]
  · rintro (rfl | rfl)
    · exact ⟨0, by norm_num⟩
    · exact ⟨2, by norm_num⟩
<|/tool|>
<|A|>{1,3}<|/A|><|endoftext|>
```

```record
stage: 34.13
lane: forall_residue_image
seed: 48
source: sampler
tool: lean
kind: value
tokens: 377
---
For an arbitrary fixed integer $n$, case-split on its residue mod $6$. With $P(n)=3*n^2+2*n+8$, find the complete image of $P(n)\bmod 6$ over all integers $n$.
<|tool|>lean
import Mathlib
theorem t : {r : ℤ | ∃ n : ℤ, (3 * n ^ 2 + 2 * n + 8) % 6 = r} = {0, 1, 2, 3, 4, 5} := by
  ext r
  constructor
  · rintro ⟨n, rfl⟩
    have h1 : 0 ≤ n % 6 := Int.emod_nonneg n (by norm_num)
    have h2 : n % 6 < 6 := Int.emod_lt_of_pos n (by norm_num)
    interval_cases h3 : n % 6 <;> simp [pow_succ, Int.add_emod, Int.mul_emod, h3]
  · rintro (rfl | rfl | rfl | rfl | rfl | rfl)
    · exact ⟨2, by norm_num⟩
    · exact ⟨1, by norm_num⟩
    · exact ⟨0, by norm_num⟩
    · exact ⟨5, by norm_num⟩
    · exact ⟨4, by norm_num⟩
    · exact ⟨3, by norm_num⟩
<|/tool|>
<|A|>{0,1,2,3,4,5}<|/A|><|endoftext|>
```

### 5.2 34.14

The forward difference as an identity for every integer n with the three
coefficients as holes. `u` evaluates the identity at n = 0, 1 and −1 under
the question's own P, which fixes the three coefficients. A term the answer
omits (`6n²-4n`, 22 of 400; `9n²`, 1 of 400) is the coefficient 0. The
template that writes `$P(n+1)-P(n)$` before P has P at m3.

Largest admitted record of seeds 1-400: seed 180, 192 tokens.

```lane
stage: 34.14
lane: forall_forward_difference
tool: lean
kind: value
type: record
read: $0n²+$1n+$2 => ($0, $1, $2)
read: $0n²+$1n-$2 => ($0, $1, -$2)
read: $0n²-$1n+$2 => ($0, -$1, $2)
read: $0n²-$1n-$2 => ($0, -$1, -$2)
read: $0n²+$1n => ($0, $1, 0)
read: $0n²-$1n => ($0, -$1, 0)
read: $0n²+$1 => ($0, 0, $1)
read: $0n²-$1 => ($0, 0, -$1)
read: $0n² => ($0, 0, 0)
hole-type: ℤ ; ℤ ; ℤ
declare: functions=P
op: search('^Take', q) => forward_difference(m3)
op: forward_difference(m2)
```

```record
stage: 34.14
lane: forall_forward_difference
seed: 1
source: sampler
tool: lean
kind: value
tokens: 188
---
Fix an arbitrary integer $n$ and expand. For $P(n)=1*n^3+9*n^2-7*n-1$, give the forward difference $P(n+1)-P(n)$ as an expanded polynomial in $n$.
<|tool|>lean
import Mathlib
theorem t (P : ℤ → ℤ) (h1 : ∀ n : ℤ, P n = 1 * n ^ 3 + 9 * n ^ 2 - 7 * n - 1) : ∀ n : ℤ, P (n + 1) - P n = 3 * n ^ 2 + 21 * n + 3 := by
  intro n
  rw [h1, h1]
  ring
<|/tool|>
<|A|>3n²+21n+3<|/A|><|endoftext|>
```

```record
stage: 34.14
lane: forall_forward_difference
seed: 180
source: sampler
tool: lean
kind: value
tokens: 192
---
Fix an arbitrary integer $n$ and expand. For $P(n)=1*n^3-7*n^2-9*n-1$, give the forward difference $P(n+1)-P(n)$ as an expanded polynomial in $n$.
<|tool|>lean
import Mathlib
theorem t (P : ℤ → ℤ) (h1 : ∀ n : ℤ, P n = 1 * n ^ 3 - 7 * n ^ 2 - 9 * n - 1) : ∀ n : ℤ, P (n + 1) - P n = 3 * n ^ 2 + (-11) * n + (-15) := by
  intro n
  rw [h1, h1]
  ring
<|/tool|>
<|A|>3n²−11n−15<|/A|><|endoftext|>
```

### 5.3 34.15

In every group with `orderOf g = k`, `orderOf (g ^ d)` and the gcd that
`orderOf_pow'` divides by. `u` pins both values at the generator 1 of
`Multiplicative (ZMod k)`.

Largest admitted record of seeds 1-400: seed 3, 165 tokens.

```lane
stage: 34.15
lane: forall_order_of_power
tool: lean
kind: value
type: record
read: ord=$0;gcd=$1 => ($0, $1)
hole-type: ℕ ; ℕ
op: order_of_power(n1, n2)
```

```record
stage: 34.15
lane: forall_order_of_power
seed: 1
source: sampler
tool: lean
kind: value
tokens: 163
---
Fix an arbitrary group $G$ and an arbitrary $g\in G$ with $\operatorname{ord}(g)=21$. By reducing the divisibility condition, report $\operatorname{ord}(g^{14})$ and the $\gcd$ used.
<|tool|>lean
import Mathlib
theorem t (G : Type) [Group G] (g : G) (h1 : orderOf g = 21) : orderOf (g ^ 14) = 3 ∧ Nat.gcd 21 14 = 7 := by
  rw [orderOf_pow' g (by norm_num), h1]
  norm_num
<|/tool|>
<|A|>ord=3;gcd=7<|/A|><|endoftext|>
```

```record
stage: 34.15
lane: forall_order_of_power
seed: 3
source: sampler
tool: lean
kind: value
tokens: 165
---
Fix an arbitrary group $G$ and an arbitrary $g\in G$ with $\operatorname{ord}(g)=26$. By reducing the divisibility condition, report $\operatorname{ord}(g^{20})$ and the $\gcd$ used.
<|tool|>lean
import Mathlib
theorem t (G : Type) [Group G] (g : G) (h1 : orderOf g = 26) : orderOf (g ^ 20) = 13 ∧ Nat.gcd 26 20 = 2 := by
  rw [orderOf_pow' g (by norm_num), h1]
  norm_num
<|/tool|>
<|A|>ord=13;gcd=2<|/A|><|endoftext|>
```

### 5.4 34.16

The two hypotheses the question states, the closed form for every n ≥ 1 by
`Nat.le_induction`, and S(N). S is ℚ-valued because C writes `/2`.

Largest admitted record of seeds 1-400: seed 7, 337 tokens.

```lane
stage: 34.16
lane: induction_weak_closed_form
tool: lean
kind: value
type: int
hole-type: ℚ
op: weak_induction_closed_form(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11)
```

```record
stage: 34.16
lane: induction_weak_closed_form
seed: 1
source: sampler
tool: lean
kind: value
tokens: 332
---
$S(1)=4$, $S(k+1)=S(k)+(4+2*k)$ for $k\ge1$, and $C(n)=4*n+2*n*(n-1)/2$. Certify $C=S$ by weak induction and report $S(10)$.
<|tool|>lean
import Mathlib
theorem t (S : ℕ → ℚ) (h1 : S 1 = 4) (h2 : ∀ k : ℕ, 1 ≤ k → S (k + 1) = S k + (4 + 2 * k)) : (∀ n : ℕ, 1 ≤ n → S n = 4 * n + 2 * n * (n - 1) / 2) ∧ S 10 = 130 := by
  have h3 : ∀ n : ℕ, 1 ≤ n → S n = 4 * n + 2 * n * (n - 1) / 2 := by
    intro n h4
    induction n, h4 using Nat.le_induction with
    | base =>
      rw [h1]
      norm_num
    | succ k h5 h6 =>
      rw [h2 k h5, h6]
      push_cast
      ring
  exact ⟨h3, by norm_num [h3 10 (by norm_num)]⟩
<|/tool|>
<|A|>130<|/A|><|endoftext|>
```

```record
stage: 34.16
lane: induction_weak_closed_form
seed: 7
source: sampler
tool: lean
kind: value
tokens: 337
---
The sequence obeys $S(1)=7$, $S(k+1)=S(k)+(7+3*k)$ for $k\ge1$. Certify $C(n)=7*n+3*n*(n-1)/2$ equals $S(n)$ by weak induction and find $S(12)$.
<|tool|>lean
import Mathlib
theorem t (S : ℕ → ℚ) (h1 : S 1 = 7) (h2 : ∀ k : ℕ, 1 ≤ k → S (k + 1) = S k + (7 + 3 * k)) : (∀ n : ℕ, 1 ≤ n → S n = 7 * n + 3 * n * (n - 1) / 2) ∧ S 12 = 282 := by
  have h3 : ∀ n : ℕ, 1 ≤ n → S n = 7 * n + 3 * n * (n - 1) / 2 := by
    intro n h4
    induction n, h4 using Nat.le_induction with
    | base =>
      rw [h1]
      norm_num
    | succ k h5 h6 =>
      rw [h2 k h5, h6]
      push_cast
      ring
  exact ⟨h3, by norm_num [h3 12 (by norm_num)]⟩
<|/tool|>
<|A|>282<|/A|><|endoftext|>
```

### 5.5 34.17

The split recurrence for every 1 ≤ j < m, the closed form for every n ≥ 1
by `Nat.strong_induction_on` (the split at j = 1 uses the hypothesis at
n − 1), and T(N). The template that states the recurrence before T(1)
(`$T(m)=…$ …, $T(1)=6$`) keeps that order in the hypotheses, so its op line
names the numbers in another order.

Largest admitted record of seeds 1-400: seed 5, 409 tokens.

```lane
stage: 34.17
lane: induction_strong_split_recurrence
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('^[$]T[(]m[)]', q) => strong_induction_split(n3, n4, n1, n2, n5, n6, n7)
op: strong_induction_split(n1, n2, n3, n4, n5, n6, n7)
```

```record
stage: 34.17
lane: induction_strong_split_recurrence
seed: 1
source: sampler
tool: lean
kind: value
tokens: 403
---
Given $T(1)=3$ and $T(m)=T(j)+T(m-j)+6*j*(m-j)$ for every $1\le j<m$: certify $C(n)=3*n^2$ by strong induction, evaluate $T(6)$.
<|tool|>lean
import Mathlib
theorem t (T : ℕ → ℕ) (h1 : T 1 = 3) (h2 : ∀ m j : ℕ, 1 ≤ j → j < m → T m = T j + T (m - j) + 6 * j * (m - j)) : (∀ n : ℕ, 1 ≤ n → T n = 3 * n ^ 2) ∧ T 6 = 108 := by
  have h3 : ∀ n : ℕ, 1 ≤ n → T n = 3 * n ^ 2 := by
    intro n
    induction n using Nat.strong_induction_on with
    | _ n h4 =>
      intro h5
      rcases Nat.eq_or_lt_of_le h5 with h6 | h6
      · norm_num [← h6, h1]
      · obtain ⟨k, rfl⟩ : ∃ k : ℕ, n = k + 1 := ⟨n - 1, by omega⟩
        rw [h2 (k + 1) 1 (le_refl 1) h6, h1, Nat.add_sub_cancel, h4 k (by omega) (by omega)]
        ring
  exact ⟨h3, by norm_num [h3 6 (by norm_num)]⟩
<|/tool|>
<|A|>108<|/A|><|endoftext|>
```

```record
stage: 34.17
lane: induction_strong_split_recurrence
seed: 5
source: sampler
tool: lean
kind: value
tokens: 409
---
$T(m)=T(j)+T(m-j)+12*j*(m-j)$ for every $1\le j<m$, $T(1)=6$. Prove $C(n)=6*n^2$ by strong induction over all $j\le k$, find $T(8)$.
<|tool|>lean
import Mathlib
theorem t (T : ℕ → ℕ) (h1 : ∀ m j : ℕ, 1 ≤ j → j < m → T m = T j + T (m - j) + 12 * j * (m - j)) (h2 : T 1 = 6) : (∀ n : ℕ, 1 ≤ n → T n = 6 * n ^ 2) ∧ T 8 = 384 := by
  have h3 : ∀ n : ℕ, 1 ≤ n → T n = 6 * n ^ 2 := by
    intro n
    induction n using Nat.strong_induction_on with
    | _ n h4 =>
      intro h5
      rcases Nat.eq_or_lt_of_le h5 with h6 | h6
      · norm_num [← h6, h2]
      · obtain ⟨k, rfl⟩ : ∃ k : ℕ, n = k + 1 := ⟨n - 1, by omega⟩
        rw [h1 (k + 1) 1 (le_refl 1) h6, h2, Nat.add_sub_cancel, h4 k (by omega) (by omega)]
        ring
  exact ⟨h3, by norm_num [h3 8 (by norm_num)]⟩
<|/tool|>
<|A|>384<|/A|><|endoftext|>
```

### 5.6 34.19

The 18.6 statement: the square-residue table as the image of `Finset.range m`
and the non-residue t refuted in `ZMod m`, both decided.

Largest admitted record of seeds 1-400: seed 214, 175 tokens.

```lane
stage: 34.19
lane: contradiction_qr_table
tool: lean
kind: value
type: set
hole-type: Finset ℕ
op: square_residue_obstruction(n3, n4)
```

```record
stage: 34.19
lane: contradiction_qr_table
seed: 1
source: sampler
tool: lean
kind: value
tokens: 143
---
Using contradiction via the residue table mod $5$: show that $x^2\equiv2\pmod{5}$ has no integer solution, then report the table of square residues mod $5$.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 5).image (fun n : ℕ => n ^ 2 % 5) = {0, 1, 4} ∧ ∀ x : ZMod 5, x ^ 2 ≠ 2 := by
  exact ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>{0,1,4}<|/A|><|endoftext|>
```

```record
stage: 34.19
lane: contradiction_qr_table
seed: 214
source: sampler
tool: lean
kind: value
tokens: 175
---
Using contradiction via the residue table mod $13$: show that $x^2\equiv11\pmod{13}$ has no integer solution, then report the table of square residues mod $13$.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 13).image (fun n : ℕ => n ^ 2 % 13) = {0, 1, 3, 4, 9, 10, 12} ∧ ∀ x : ZMod 13, x ^ 2 ≠ 11 := by
  exact ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>{0,1,3,4,9,10,12}<|/A|><|endoftext|>
```

### 5.7 34.20

`¬ IsSquare N` and `padicValNat p N`. The proof computes the valuation from
N = p^v · m (`padicValNat.mul`, `padicValNat.prime_pow`), then a square
r · r has the valuation 2 v_p(r), which `omega` refutes against the odd v.

Largest admitted record of seeds 1-400: seed 19, 331 tokens.

```lane
stage: 34.20
lane: contradiction_valuation_parity
tool: lean
kind: value
type: int
hole-type: ℕ
op: valuation_parity_nonsquare(n1, n2)
```

```record
stage: 34.20
lane: contradiction_valuation_parity
seed: 1
source: sampler
tool: lean
kind: value
tokens: 325
---
Route: contradiction via $3$-adic valuation parity. Show $N=902691$ is not a perfect square; report $v_{3}(N)$.
<|tool|>lean
import Mathlib
theorem t : ¬ IsSquare (902691 : ℕ) ∧ padicValNat 3 902691 = 3 := by
  have h1 : Fact (Nat.Prime 3) := ⟨by norm_num⟩
  have h2 : padicValNat 3 902691 = 3 := by
    rw [show (902691 : ℕ) = 3 ^ 3 * 33433 by norm_num, padicValNat.mul (by norm_num) (by norm_num),
      padicValNat.prime_pow, padicValNat.eq_zero_of_not_dvd (by norm_num)]
  refine ⟨fun ⟨r, h3⟩ => ?_, h2⟩
  have h4 : r ≠ 0 := by
    rintro rfl
    norm_num at h3
  have h5 := congrArg (padicValNat 3) h3
  rw [padicValNat.mul h4 h4, h2] at h5
  omega
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 34.20
lane: contradiction_valuation_parity
seed: 19
source: sampler
tool: lean
kind: value
tokens: 331
---
Route: contradiction via $2$-adic valuation parity. Show $N=1072680$ is not a perfect square; report $v_{2}(N)$.
<|tool|>lean
import Mathlib
theorem t : ¬ IsSquare (1072680 : ℕ) ∧ padicValNat 2 1072680 = 3 := by
  have h1 : Fact (Nat.Prime 2) := ⟨by norm_num⟩
  have h2 : padicValNat 2 1072680 = 3 := by
    rw [show (1072680 : ℕ) = 2 ^ 3 * 134085 by norm_num, padicValNat.mul (by norm_num) (by norm_num),
      padicValNat.prime_pow, padicValNat.eq_zero_of_not_dvd (by norm_num)]
  refine ⟨fun ⟨r, h3⟩ => ?_, h2⟩
  have h4 : r ≠ 0 := by
    rintro rfl
    norm_num at h3
  have h5 := congrArg (padicValNat 2) h3
  rw [padicValNat.mul h4 h4, h2] at h5
  omega
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

### 5.8 34.21

No simple graph on `Fin 5` has the five degrees, and the Erdős–Gallai
deficit at k = 2 of the sorted sequence. Each degree is the sum of the
adjacency indicators of its vertex; with symmetry, no loops and each
indicator at most 1, `omega` refutes the degree equations (the inequality
at k = 2 is what it finds). The deficit conjunct writes the sorted sequence:
L is the two largest degrees, R = k(k − 1) + Σ min(dᵢ, k) over the rest.

Largest admitted record of seeds 1-400: seed 1, 704 tokens.

```lane
stage: 34.21
lane: contradiction_erdos_gallai
tool: lean
kind: value
type: int
hole-type: ℤ
op: erdos_gallai_deficit(n1, n2, n3, n4, n5, n6)
```

```record
stage: 34.21
lane: contradiction_erdos_gallai
seed: 1
source: sampler
tool: lean
kind: value
tokens: 704
---
Route: contradiction via the Erdos-Gallai bound at $k=2$. Show no simple graph has degree sequence $[1,0,4,0,2]$; report the deficit $L-R$ at $k=2$.
<|tool|>lean
import Mathlib
theorem t : (¬ ∃ G : SimpleGraph (Fin 5), ∃ _ : DecidableRel G.Adj, G.degree 0 = 1 ∧ G.degree 1 = 0 ∧ G.degree 2 = 4 ∧ G.degree 3 = 0 ∧ G.degree 4 = 2) ∧ (4 + 2 : ℤ) - (2 * (2 - 1) + (min 1 2 + min 0 2 + min 0 2)) = 3 := by
  refine ⟨?_, by norm_num⟩
  rintro ⟨G, h1, h2, h3, h4, h5, h6⟩
  have h7 : ∀ i j : Fin 5, (if G.Adj i j then 1 else 0 : ℕ) = if G.Adj j i then 1 else 0 := fun (i j : Fin 5) => by
    simp only [G.adj_comm i j]
  have h8 : ∀ i j : Fin 5, (if G.Adj i j then 1 else 0 : ℕ) ≤ 1 := fun (i j : Fin 5) => by
    split_ifs <;> norm_num
  have h9 : ∀ i : Fin 5, G.degree i = ∑ j : Fin 5, if G.Adj i j then 1 else 0 := fun (i : Fin 5) => by
    rw [← G.card_neighborFinset_eq_degree, G.neighborFinset_eq_filter, Finset.card_filter]
  simp only [h9, Fin.sum_univ_five, SimpleGraph.irrefl, if_false] at h2 h3 h4 h5 h6
  simp only [h7 1 0, h7 2 0, h7 3 0, h7 4 0, h7 2 1, h7 3 1, h7 4 1, h7 3 2, h7 4 2, h7 4 3] at h2 h3 h4 h5 h6
  have h10 := h8 0 1
  have h11 := h8 0 2
  have h12 := h8 0 3
  have h13 := h8 0 4
  have h14 := h8 1 2
  have h15 := h8 1 3
  have h16 := h8 1 4
  have h17 := h8 2 3
  have h18 := h8 2 4
  have h19 := h8 3 4
  omega
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

## 6. Contract check

Each lane has one op; 34.14 and 34.17 have one more op line for the template
that writes its objects in another order, and the predicate reads that order
from the question. Each op writes one proof text for every instance, so the
proof shape is a function of the question.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | 34.18 writes the tree as `$t_0=node(leaf,node(...))$` and the base case as `$h(\mathrm{leaf})=b$`: the transcriber keeps both spans as residue (`subscript`, `text-group`), so no op can read the tree. The sibling writes the tree as a structure the transcriber reads (or states its leaf count L(t₀)), and the leaf with no `\mathrm`. | `ignored/spec03/w-c36/tools/tr_probe.py` on seeds 1-2 (W-C36 gate file N2) | blocks |
| B-2 | 34.17 draws a in 2..6 and N in 6..9 (`_b_34_17`), so the lane has 20 instances in 400 draws (the census). A lane of 20 instances is small but not at the D-83 limit (2-6). The sibling draws a and N from wider ranges once the 512-token DSL ceiling allows. | census seeds 1-400 | does not block |
| B-3 | 34.15 answers `ord=k/g;gcd=g`; when d divides k the gcd is the question's d (`ord(g)=8`, `g^{4}` → `gcd=4`; 164/400 draws). The ord part still needs k/g. | census seeds 1-400 (`evidence_defects.txt`) | does not block |
| B-4 | 34.21 draws degree sequences with an odd degree sum (218/400 draws; seed 1, `[1,0,4,0,2]`), which the handshake lemma already refutes; the question still names Erdős–Gallai at k = 2, and the deficit is well defined. | census seeds 1-400 (`evidence_defects.txt`) | does not block |
| B-5 | 34.13 draws P with a ≥ 1 and writes a coefficient 1 as `1*n` (157/400 draws); the image is the same over ℕ residues and over ℤ, and the statement is over ℤ, as the question says ("over all integers n"). | census seeds 1-400 | does not block |

## 9. Conventions

- `wording:` is not used: every question number reaches the statement.
- 34.21's proof is long because the statement is the real claim ("no simple
  graph realizes the sequence"), not the arithmetic of the deficit alone,
  which would be an arithmetic shadow (STYLE §6.1). Every instance has the
  same proof text up to the five degrees, so the length is one skeleton.
- 34.16 states S as ℚ-valued: the question's C writes `/2`, which on ℤ or ℕ
  is a floor division.

## 10. Open questions for the maintainer

- 34.21: is a proof of the non-existence claim by linear arithmetic over the
  adjacency indicators (no `Erdős–Gallai` lemma in Mathlib) the record we
  want, or should the lane keep the deficit only as a Python record?

## 11. Not verified

- `lint_records.py` on this file: see the W-C36 gate file EVIDENCE N5.
- Lean: admission kernel-checked every admitted draw's record and its `u`/`ht` on the 3070 (gate N4).
- Review-only rules of STYLE §10: that `Tree`-free 34.18 has no faithful op is a reader finding, not a Lean probe.
