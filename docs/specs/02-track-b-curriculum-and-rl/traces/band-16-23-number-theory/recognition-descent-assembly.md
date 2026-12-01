# Trace family: number_theory.theorem_families, recognition, descent and assembly

Status: migrated to [STYLE.md](../STYLE.md) v2.1 (2026-09-26, W2C); every record below passes `lint_records.py` (the four band 16-23 files linted together, §11).

Lean op lanes (Spec 03 T-608, W-L2, 2026-10-05): every Lean lane block below states `op:` lines (`tool_records/ops/lean_numtheory.py`), the `beside` lanes too (their records are design exemplars; the lint checks each one against its op lane). Each op reads its numbers from the question (`nN`, the template's `#k = sN` slots, one op line per bind line) and writes the template's statement and proof; for every admitted draw of seeds 1-400 the body, the theorems checked beside `t` and the answer marks are the template lane's; the `beside` 23.12 `pell_then_modular` follows lean-recipes.md F-2 (the Pell search names `k`). A verdict op decides the outcome from the question's numbers and refuses a guess that names another; a value op refuses a guess the numbers do not give. A proof quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Pilot author: Design-09-nt-theorems (2026-09-25). Standardized by: Std-16b (v1, 2026-09-26); migrated to v2 by G5, to v2.1 by W2C (2026-09-26). Draws measured at `3aecfb7`, SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record,
program and proof in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py --jobs 2 <the four band
16-23 files>` (L77 checks the module split only when the run holds all four);
a file is done only when that run prints `SUMMARY PASS`.

This file is one of four that split the module
`number_theory/theorem_families.py`; the substage map is in
[theorem-families.md](theorem-families.md). It collects the three substages
that fit none of the other three files. Two of them get no tool variant. The
third reuses templates from the other files (STYLE A.2 recognition C-2).

## 1. Substages covered

| id | name | generator | verdict |
|---|---|---|---|
| 16.18 | NT recognition with distractors | `nt_recognition_distractors_16_18` | no variant: the answer is a route name picked by the question's `task=` field |
| 23.7 | infinite descent II | `infinite_descent_ii_23_7` | no variant: every Lean statement of the answer has an unsatisfiable premise |
| 23.12 | NT multi-lemma assembly | `nt_multi_lemma_assembly_23_12` | reuse: T-CRT and T-POW ([theorem-families.md](theorem-families.md)), T-V2 ([arithmetic-functions.md](arithmetic-functions.md)), T-PF ([diophantine.md](diophantine.md)) |

Coverage (every lane of these substages over seeds 1-400):

```coverage
module: number_theory/theorem_families.py
stages: 16.18 23.7 23.12
stage | lane | tool | status | note
16.18 | choose_valuation | lean | none | the answer is a route name (p=2 LTE branch) fixed by task=valuation in 100/100 draws; no statement pins a route name (§5.1, §8 B-R1)
16.18 | choose_crt | lean | none | route name non-coprime CRT compatibility fixed by task=crt_pair in 109/109 draws (§8 B-R1)
16.18 | choose_residue | lean | none | route name square residue table fixed by task=residue in 97/97 draws (§8 B-R1)
16.18 | choose_inverse | lean | none | route name gcd invertibility gate fixed by task=inverse in 94/94 draws (§8 B-R1)
23.7 | even_descent | lean | none | x^2=p*y^2 has no positive solution, so every statement of y' has a false premise and proves for any value (§5.2, §8 B-R2)
23.7 | squarefree_descent | lean | none | vacuous premise, as even_descent (§8 B-R2)
23.7 | coprime_descent | lean | none | vacuous premise, as even_descent (§8 B-R2)
23.7 | residue_descent | lean | none | vacuous premise, as even_descent (§8 B-R2)
23.12 | crt_then_euler | lean | record | D-73 (2026-10-06): the least x of the drawn CRT pair, then x^e mod M, the CRT residue is the base of the power (`least_crt_power`, §5.3, §8 B-R7)
23.12 | lte_then_residue | lean | beside | every template asks for a target residue mod 4 and the answer is v_2(b^e-1), which is 3, 4, 5 or 6 in seeds 1-400 (§8 B-R4)
23.12 | pell_then_modular | lean | beside | every template names a y-parity target and the answer is the fundamental solution (§8 B-R5)
23.12 | residue_then_descent | lean | beside | constant verdict no positive-integer solutions in 100/100 draws; a find-all sibling that also draws square multipliers pins both outcomes as sets (§8 B-R6)
```

Template groups (STYLE §6.1). With the numbers masked, 23.7's four lanes share
5 question templates (all four `none`); no question template of 16.18 or
23.12 is shared by two lanes (seeds 1-400, 2026-09-26). No group mixes a tool
lane with a `none` or `beside` lane.

## 2. Tool

`lean` (bands 9-30, STYLE.md §6.1). For 16.18 and 23.7 Lean does not work, and
the reason is the answer, not Lean: a route name is not a proposition, and a
descent from a solution that does not exist proves every value. Python has the
same problem (`print(10 // 2)` for 23.7 is the division, not the descent), so
neither gets a Python fallback.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2 3 --payload` at `451bb92`.

16.18:

```text
stage 16.18  generator nt_recognition_distractors_16_18  class olympiad_data.generators.number_theory.theorem_families.NtRecognitionDistractorsGenerator
===== seed 1  tokens 150  answer 'p=2 LTE branch'
Reject the theorem whose preconditions do not match the givens task=valuation; prime=2, base=11, exponent=2.
<|S|>
<|0|> given: task=valuation; prime=2, base=11, exponent=2
<|1|> goal: first legal move + reject distractor
<|2|> route: p2_lte
<|3|> reject: crt ✗: single congruence, no modulus pair
<|4|> check: nt_theorem_choice choice:p2_lte rejected=crt; prime=2; base=11; exponent=2
<|5|> answer: p=2 LTE branch
<|/S|>
<|A|>
p=2 LTE branch
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'p=2 LTE branch'
===== seed 2  tokens 160  answer 'non-coprime CRT compatibility'
Identify which theorem family fits the givens and which one fails (task=crt_pair; congruences=((0, 6), (5, 9))).
<|S|>
<|0|> given: task=crt_pair; congruences=((0, 6), (5, 9))
<|1|> goal: first legal move + reject distractor
<|2|> route: crt_merge
<|3|> reject: euler ✗: gcd(6,9)=3≠1
<|4|> check: nt_theorem_choice choice:crt rejected=euler; gcd=3; residue_gap=5
<|5|> answer: non-coprime CRT compatibility
<|/S|>
<|A|>
non-coprime CRT compatibility
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'non-coprime CRT compatibility'
===== seed 3  tokens 153  answer 'p=2 LTE branch'
Identify which theorem family fits the givens and which one fails (task=valuation; prime=2, base=11, exponent=24).
<|S|>
<|0|> given: task=valuation; prime=2, base=11, exponent=24
<|1|> goal: first legal move + reject distractor
<|2|> route: p2_lte
<|3|> reject: crt ✗: single congruence, no modulus pair
<|4|> check: nt_theorem_choice choice:p2_lte rejected=crt; prime=2; base=11; exponent=24
<|5|> answer: p=2 LTE branch
<|/S|>
<|A|>
p=2 LTE branch
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'p=2 LTE branch'
```

23.7:

```text
stage 23.7  generator infinite_descent_ii_23_7  class olympiad_data.generators.number_theory.theorem_families.InfiniteDescentIiGenerator
===== seed 1  tokens 140  answer '5'
Apply the even descent descent gate to y=10 (multiplier 2) and give the smaller y'.
<|S|>
<|0|> given: positive integers x,y satisfy x^2=2y^2, assume minimal y=10
<|1|> goal: smaller descended y'
<|2|> route: descent
<|3|> case: x even from x^2 even
<|4|> descent_step: x=2z forces y even
<|5|> descent_step: measure_before=10; measure_after=5
<|6|> check: (z,y/2) smaller, y'=y/2=5
<|7|> answer: 5
<|/S|>
<|A|>
5
<|/A|>
--- cert_payload: None
--- numeric_answer: 5.0  symbolic_answer: '5'
===== seed 2  tokens 136  answer '5'
Use the checked divisor gate to descend from y=10 for multiplier 2.
<|S|>
<|0|> given: positive integers x,y satisfy x^2=2y^2, assume minimal y=10
<|1|> goal: smaller descended y'
<|2|> route: descent
<|3|> descent_step: 2|x then x=2z
<|4|> descent_step: equation forces 2|y
<|5|> descent_step: measure_before=10; measure_after=5
<|6|> check: (x/2,y/2) smaller, y'=5
<|7|> answer: 5
<|/S|>
<|A|>
5
<|/A|>
--- cert_payload: None
--- numeric_answer: 5.0  symbolic_answer: '5'
===== seed 3  tokens 135  answer '8'
Use the checked divisor gate to descend from y=16 for multiplier 2.
<|S|>
<|0|> given: positive integers x,y satisfy x^2=2y^2, assume minimal y=16
<|1|> goal: smaller descended y'
<|2|> route: descent
<|3|> case: x even from x^2 even
<|4|> descent_step: x=2z forces y even
<|5|> descent_step: measure_before=16; measure_after=8
<|6|> check: (z,y/2) smaller, y'=y/2=8
<|7|> answer: 8
<|/S|>
<|A|>
8
<|/A|>
--- cert_payload: None
--- numeric_answer: 8.0  symbolic_answer: '8'
```

23.12, re-sampled after the D-73 fix (W-GEN, 2026-10-06, the same command on base `a72d90e` plus the fix):

```text
stage 23.12  generator 0 nt_multi_lemma_assembly_23_12  class olympiad_data.generators.number_theory.theorem_families.NtMultiLemmaAssemblyGenerator

===== seed 1  generator 0 nt_multi_lemma_assembly_23_12  lane residue_then_descent  tokens 207  answer 'no positive-integer solutions'
Build the theorem-family proof ledger for lane residue then descent, data positive integers x,y satisfy x^2=3y^2.
<|S|>
<|0|> given: positive integers x,y satisfy x^2=3y^2
<|1|> goal: assemble target proof
<|2|> route: proof_assembly
<|3|> lemma: L1 prime_divides_square -> 3|x
<|4|> verified_by: L1 <- nt_prime_square_descent
<|5|> lemma: L2 substituting x=3z forces 3|y
<|6|> depends_on: L2 <- {L1}
<|7|> verified_by: L2 <- nt_prime_square_descent
<|8|> assemble: target <- {L1,L2}
<|9|> check: infinite_descent scale_factor=3; deps={L1,L2}
<|0|> answer: no positive-integer solutions
<|/S|>
<|A|>
no positive-integer solutions
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'no positive-integer solutions'

===== seed 2  generator 0 nt_multi_lemma_assembly_23_12  lane crt_then_euler  tokens 269  answer '1'
Build the theorem-family proof ledger for lane crt then euler, data the least x with x==2 mod 3, x==10 mod 11, compute x^178 mod 33.
<|S|>
<|0|> given: the least x with x==2 mod 3, x==10 mod 11, compute x^178 mod 33
<|1|> goal: assemble target proof
<|2|> route: proof_assembly
<|3|> claim: P0: CRT + coprime-power target
<|4|> lemma: L_crt CRT gives x==32 mod 33
<|5|> verified_by: L_crt <- nt_crt_pair
<|6|> lemma: L_euler gcd(32, 33)=1 and phi=20, exponent mod phi=178 mod 20=18
<|7|> verified_by: L_euler <- nt_euler_power
<|8|> assemble: target <- {L_crt,L_euler}
<|9|> check: 32^18 mod 33=1; deps={L_crt,L_euler}
<|0|> answer: 1
<|/S|>
<|A|>
1
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '1'

===== seed 3  generator 0 nt_multi_lemma_assembly_23_12  lane residue_then_descent  tokens 201  answer 'no positive-integer solutions'
Assemble the residue and descent leaves for positive integers x,y satisfy x^2=3y^2.
<|S|>
<|0|> given: positive integers x,y satisfy x^2=3y^2
<|1|> goal: assemble target proof
<|2|> route: proof_assembly
<|3|> lemma: L1 prime_divides_square -> 3|x
<|4|> verified_by: L1 <- nt_prime_square_descent
<|5|> lemma: L2 substituting x=3z forces 3|y
<|6|> depends_on: L2 <- {L1}
<|7|> verified_by: L2 <- nt_prime_square_descent
<|8|> assemble: target <- {L1,L2}
<|9|> check: infinite_descent scale_factor=3; deps={L1,L2}
<|0|> answer: no positive-integer solutions
<|/S|>
<|A|>
no positive-integer solutions
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'no positive-integer solutions'
```

## 4. Instance and IR

| substage | facts | relations | answer_type | comparator type |
|---|---|---|---|---|
| 16.18 | `task`, lane data | `route := table[task]` | label | (no variant) |
| 23.7 | `p`, `y_min = p·d` | `d := y_min / p` | int | (no variant) |
| 23.12 `crt_then_euler` | CRT pair `(a₁, m₁), (a₂, m₂)` (drawn, D-73), `e`, `M = m₁·m₂` | `R :=` least x of the class (CRT merge), `r := R^e mod M` | int | `int` |
| 23.12 `lte_then_residue` (beside) | `b`, `e` | `v := v₂(b^e − 1)` | int | `int` |
| 23.12 `pell_then_modular` (beside) | `D` | `(x, y) :=` fundamental solution | tuple | `tuple` |
| 23.12 `residue_then_descent` (beside) | `p ∈ {3, 7}` | `S = ∅` | label | `set`, `read: no solution => set()` |

Migration note. 23.12 (`theorem_families.py`, `NtMultiLemmaAssemblyGenerator`) must expose the CRT pair and
its merge, `exponent`, `modulus`, `d`, `x`, `y`, `prime` and the lane. 16.18 and 23.7 need no IR for the tool channel.

## 5. Tool records

Every record below is rendered by `scripts/trace_design/make_record.py` from the
live draw and checked by `scripts/trace_design/lint_records.py`, with the
lane's uniqueness theorem `u` (STYLE §5.4) built from the record and
kernel-checked beside it. Beside records carry the corrected question of §8 on
the same draw. Each lane's record with the most tokens over its admitted draws
in seeds 1-400 is included (STYLE §9).

### 5.1 16.18: no variant

The answer names a proof route (`p=2 LTE branch`). It is not a proposition and
has no value that a theorem can state. The question's `task=` field
(`task=valuation`, `task=crt_pair`, …) selects the answer through a fixed table
(`:1309-1348`), so every lane has one answer in all its draws. Choosing a
method for a broader question is RL's job under the pretraining contract.

### 5.2 23.7: no variant, and why

Seed 1 asks "Apply the even descent descent gate to y=10 (multiplier 2) and
give the smaller y'.", and its DSL `given:` line is "positive integers x,y
satisfy x^2=2y^2, assume minimal y=10". No positive solution of `x² = p·y²`
exists, so any statement "from a solution with `y = 10`, produce one with
`y' = V`" has a false premise and is true for every `V`. Checked for this
family on 2026-09-26: the statement
`∀ x : ℕ, x ^ 2 = 2 * 10 ^ 2 → ∃ z : ℕ, x = 2 * z ∧ z ^ 2 = 2 * V ^ 2`,
proved by `exfalso`, a bound `x < 15` and `interval_cases x <;> omega`,
kernel-checks with `V = 5` (the DSL answer) and with `V = 999`
(`lean_check.sh` exit 0 for both; axioms `propext, Classical.choice,
Quot.sound`). A Lean `ok` therefore says nothing about the value. The only
non-vacuous statement with the right value is the division `10 / 2 = 5`, which
is arithmetic dressed as descent (STYLE §6.2, first case).

### 5.3 23.12 `crt_then_euler`: the least x of the CRT pair, then its power

```text
∃ x : ℕ, IsLeast {x : ℕ | x % m₁ = a₁ ∧ x % m₂ = a₂} x ∧ x ^ e % M = ?r
proof: exact ⟨R, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
```

**D-73 (maintainer go-ahead 2026-10-06).** Until 2026-10-06 every question stated
the fixed pair `x==2 mod 5, x==3 mod 7` and then asked for `b^e mod 35` of an
unrelated base `b`, so the CRT premise was decoration: the DSL's `L_crt` leaf
fed nothing, and the lane had 9 instances (§8 B-R7). The generator now draws
the pair (coprime moduli, both at least 3, product 15 to 72) and asks for
`x^e mod M` of the least x in the class, for example (seed 113) "Join the crt
then euler number-theory leaves after checking dependencies: the least x with
x==1 mod 3, x==4 mod 5, compute x^187 mod 15." The DSL trace assembles the two
leaves: `lemma: L_crt CRT gives x==4 mod 15`, then `lemma: L_euler gcd(4,
15)=1 and phi=8, exponent mod phi=187 mod 8=3`, then `check: 4^3 mod 15=4`.
The CRT residue is the base of the power,
so the CRT step feeds the answer. The shared surface "Assemble valuation,
residue, descent, or CRT leaves" named four techniques for lanes that use two;
each lane's surface now names its own two.

The statement is the question's claim, the same op as 23.14 `crt_then_euler`
(`least_crt_power`, band-23-siblings.md §5.2): the least x sits under `∃`, so
the merged residue `R` is a value of the proof, not a number of the statement.
It replaces the v2.1 conjunction of the T-CRT leaf and a gated residue of an
unrelated base, whose merged residue `17` was a lane constant.

```lane
stage: 23.12
lane: crt_then_euler
tool: lean
kind: value
type: int
hole-type: ℕ
op: least_crt_power(n1, n2, n3, n4, n5, n6)
```

```record
stage: 23.12
lane: crt_then_euler
seed: 113
source: sampler
tool: lean
kind: value
tokens: 173
---
Join the crt then euler number-theory leaves after checking dependencies: the least x with x==1 mod 3, x==4 mod 5, compute x^187 mod 15.
<|tool|>lean
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 3 = 1 ∧ x % 5 = 4} x ∧ x ^ 187 % 15 = 4 := by
  exact ⟨4, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 23.12
lane: crt_then_euler
seed: 2
source: sampler
tool: lean
kind: value
tokens: 179
---
Build the theorem-family proof ledger for lane crt then euler, data the least x with x==2 mod 3, x==10 mod 11, compute x^178 mod 33.
<|tool|>lean
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 3 = 2 ∧ x % 11 = 10} x ∧ x ^ 178 % 33 = 1 := by
  exact ⟨32, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```control
of: 23.12/2/sampler
wrong: 2
---
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 3 = 2 ∧ x % 11 = 10} x ∧ x ^ 178 % 33 = 2 := by
  exact ⟨32, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
```

### 5.4 23.12 `lte_then_residue` (beside): T-V2

The corrected question replaces "target residue mod 4" by the value the answer
is, `v_2(b^e-1)` (§8 B-R4). Template T-V2 of
[arithmetic-functions.md](arithmetic-functions.md) §5.2. The largest record is
seed 288 (`25 ^ 24 - 1`, old question "Verify the lte then residue proof graph
before the final assembly step (prime=2, base=25, exponent=24, target residue
mod 4).", DSL answer `6`).

```lane
stage: 23.12
lane: lte_then_residue
tool: lean
kind: value
type: int
hole-type: ℕ
op: p2_lte_valuation_c(n1, n2, n3, n7)
```

```record
stage: 23.12
lane: lte_then_residue
seed: 288
source: beside
tool: lean
kind: value
note: §8 B-R4: the question names the value it asks for, v_2(b^e-1), not a residue mod 4
tokens: 101
---
Verify the lte then residue proof graph before the final assembly step (prime=2, base=25, exponent=24, target v_2(25^24-1)).
<|tool|>lean
import Mathlib
theorem t : Odd 25 ∧ Even 24 ∧ padicValNat 2 (25 ^ 24 - 1) = 6 := by
  decide +kernel
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

### 5.5 23.12 `pell_then_modular` (beside): T-PF

The corrected question replaces "y-parity target" by the value the answer is,
the fundamental solution (§8 B-R5). Template T-PF of
[diophantine.md](diophantine.md) §5.1. Seed 204 is the largest record (`D = 2`,
the longest question wording); seed 9 (`D = 5`, old question "Build the
theorem-family proof ledger for lane pell then modular, data x^2-5y^2=1,
y-parity target.", DSL answer `(9, 4)`) carries the control `(161, 72)`, the
next solution, which is in the set but not least.

```lane
stage: 23.12
lane: pell_then_modular
tool: lean
kind: value
type: tuple
read: ($0, $1) => ($0, $1)
hole-type: ℕ ; ℕ
op: pell_fundamental_solution(n2)
```

```record
stage: 23.12
lane: pell_then_modular
seed: 204
source: beside
tool: lean
kind: value
note: §8 B-R5: the question names the value it asks for, the fundamental solution, not a y-parity target
tokens: 245
---
Join the pell then modular number-theory leaves after checking dependencies: x^2-2y^2=1, target the fundamental (smallest positive) solution.
<|tool|>lean
import Mathlib
theorem t : IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 2 * y ^ 2 + 1} (3, 2) := by
  refine ⟨by norm_num, ?_⟩
  rintro ⟨x, y⟩ ⟨h1, h2⟩
  have h3 : ∀ k < 2, 0 < k → ¬ IsSquare (2 * k ^ 2 + 1) := by decide +kernel
  have h4 : 2 ≤ y := not_lt.1 fun h5 => h3 y h5 h1 ⟨x, h2.symm.trans (sq x)⟩
  exact ⟨by nlinarith, h4⟩
<|/tool|>
<|A|>(3, 2)<|/A|><|endoftext|>
```

```record
stage: 23.12
lane: pell_then_modular
seed: 9
source: beside
tool: lean
kind: value
note: §8 B-R5: the question names the value it asks for, the fundamental solution, not a y-parity target
tokens: 246
---
Build the theorem-family proof ledger for lane pell then modular, data x^2-5y^2=1, target the fundamental (smallest positive) solution.
<|tool|>lean
import Mathlib
theorem t : IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 5 * y ^ 2 + 1} (9, 4) := by
  refine ⟨by norm_num, ?_⟩
  rintro ⟨x, y⟩ ⟨h1, h2⟩
  have h3 : ∀ k < 4, 0 < k → ¬ IsSquare (5 * k ^ 2 + 1) := by decide +kernel
  have h4 : 4 ≤ y := not_lt.1 fun h5 => h3 y h5 h1 ⟨x, h2.symm.trans (sq x)⟩
  exact ⟨by nlinarith, h4⟩
<|/tool|>
<|A|>(9, 4)<|/A|><|endoftext|>
```

```control
of: 23.12/9/beside
wrong: 161 ; 72
---
import Mathlib
theorem t : IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 5 * y ^ 2 + 1} (161, 72) := by
  refine ⟨by norm_num, ?_⟩
  rintro ⟨x, y⟩ ⟨h1, h2⟩
  have h3 : ∀ k < 4, 0 < k → ¬ IsSquare (5 * k ^ 2 + 1) := by decide +kernel
  have h4 : 4 ≤ y := not_lt.1 fun h5 => h3 y h5 h1 ⟨x, h2.symm.trans (sq x)⟩
  exact ⟨by nlinarith, h4⟩
```

### 5.6 23.12 `residue_then_descent` (beside)

The answer is `no positive-integer solutions` in all 100 draws (`p ∈ {3, 7}`).
The sibling asks "Find all positive integers x, y with x^2=py^2." and also draws
square multipliers, so both outcomes occur (STYLE §6.3). Both have a pinning
set statement: for prime `p` the set is `∅`; for `p = 4` it is
`{(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 4 * y ^ 2} = {(x, y) : ℕ × ℕ | 0 < y ∧ x = 2 * y}`
(form 1; kernel-checked in scratch by the v1 author, proof by
`Nat.pow_left_injective`). The empty outcome answers `no solution`, the one
empty-solution label of STYLE §3.1 (v1 wrote the old DSL label). The records
keep each draw's `p`; only the question changes. The proof: a solution gives
`√p = x / y` with `x / y` rational, against `Nat.Prime.irrational_sqrt`
(v1's form, shortened by 3 lines: no `exfalso`, and `Real.sqrt_sq` rewrites
the goal directly). Seed 120 (`p = 3`) is the largest record; seed 4 is
`p = 7`.

```lane
stage: 23.12
lane: residue_then_descent
tool: lean
kind: value
type: set
read: no solution => set()
hole-type: Set (ℕ × ℕ)
op: prime_multiplier_set(n2)
```

```record
stage: 23.12
lane: residue_then_descent
seed: 120
source: beside
tool: lean
kind: value
note: §8 B-R6: the instance is asked as find-all, and the sibling also draws square multipliers
tokens: 236
---
Find all positive integers x, y with x^2=3y^2.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 3 * y ^ 2} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    apply Nat.Prime.irrational_sqrt (by norm_num : Nat.Prime 3) ⟨(x : ℚ) / y, ?_⟩
    have h3 : (x : ℝ) ^ 2 = 3 * (y : ℝ) ^ 2 := by exact_mod_cast h2
    push_cast
    rw [← Real.sqrt_sq (by positivity : (0 : ℝ) ≤ x / y), div_pow, h3]
    field_simp
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.12
lane: residue_then_descent
seed: 4
source: beside
tool: lean
kind: value
note: §8 B-R6: the instance is asked as find-all, and the sibling also draws square multipliers
tokens: 236
---
Find all positive integers x, y with x^2=7y^2.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 7 * y ^ 2} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    apply Nat.Prime.irrational_sqrt (by norm_num : Nat.Prime 7) ⟨(x : ℚ) / y, ?_⟩
    have h3 : (x : ℝ) ^ 2 = 7 * (y : ℝ) ^ 2 := by exact_mod_cast h2
    push_cast
    rw [← Real.sqrt_sq (by positivity : (0 : ℝ) ≤ x / y), div_pow, h3]
    field_simp
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

## 6. Contract check

- **16.18.** The question fixes the answer through `task=`: no hidden choice,
  and nothing computed. A tool record would be the same copy.
- **23.7.** The answer is `y_min / p`, and both numbers are in the question.
  The premise is false, so no statement pins the value (§5.2).
- **23.12.** Each lane's question names its data, and the template is fixed
  by the lane. `crt_then_euler` states every given, and its target is named
  ("compute x^e mod M" of the least x of the pair, D-73), so it is `record`. The other three questions state a
  target that is not the answer, or a constant verdict, so their records are
  beside (§8 B-R4, B-R5, B-R6).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies unchanged. It asks for one Lean
proof and names no method, so the v1 exclusions ("Assemble the lemmas in
Lean.", "Prove each lemma in Lean.") are not in it.

## 8. Beside-stage requirements

Old stages are never edited (R1). Each row is a requirement on the corrected
sibling stage.

| id | lanes | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|---|
| B-R1 | 16.18, all lanes | No pretraining stage whose answer is a method name chosen by a field of the question; method selection moves to RL. | Every lane has one answer in all its draws (100, 109, 97, 94); the `task=` field selects it (`:1309-1348`) | **blocks**: status `none` |
| B-R2 | 23.7, all lanes | A descent stage asks for a value that exists: for example the descended pair of an equation that has solutions, or the proof that none exist as a whole. | Every lane's premise `x² = p·y²` with `y > 0` is unsatisfiable; `V = 999` proves as well as `V = 5` (§5.2) | **blocks**: status `none` |
| B-R3 | 23.7 | The question does not print the lane name, and a word is not doubled. | "Apply the even descent descent gate to y=10 (multiplier 2) and give the smaller y'." (seed 1) | does not block (the lane is `none` for B-R2) |
| B-R4 | 23.12 `lte_then_residue` | The question names the value it asks for, `v_2(b^e-1)`. | Every template ends "target residue mod 4"; the answers are `3`, `4`, `5`, `6` (seeds 23, 5, 7, 16); 4, 5 and 6 are not residues mod 4, and 3 is one only by accident | **blocks**: status `beside` (§5.4) |
| B-R5 | 23.12 `pell_then_modular` | The question names the value it asks for (the fundamental solution), not a target the answer ignores. | Every template names a "y-parity target" and answers the pair `(9, 4)` (seed 9) | **blocks**: status `beside` (§5.5) |
| B-R6 | 23.12 `residue_then_descent` | The question asks for every positive solution of `x^2=py^2`, and the sibling draws square `p` (solutions `x = √p·y`) as well as primes. | 100/100 `no positive-integer solutions`; every template prints the lane name ("… for lane residue then descent …") | **blocks**: status `beside` (§5.6) |
| B-R7 | 23.12 `crt_then_euler` | The sibling draws the CRT pair (coprime moduli whose product is the target modulus) and the base, so the CRT leaf is not a constant; the merged residue becomes a computed value of the statement. The question also stops printing the lane name ("… for lane crt then euler …"). | Before D-73: the pair `x==2 mod 5, x==3 mod 7` was a fixed literal: 1 pair in 109/109 draws, 9 distinct `(b, e)` targets, 5 distinct answers (`1` in 35/109). A lane with 9 instances is learned by memory (REVIEW-1 m-12). D-73 (maintainer go-ahead 2026-10-06) fixed the pair in the old generator: it draws the pair and the power's base is the least x of the class (§5.3). Three of the eight templates still print the lane name | does not block |

## 9. Conventions

The pilot's C-1 (no variant when nothing pins the answer) and C-2 (reuse,
don't fork) are adopted by [STYLE.md Appendix A.2](../STYLE.md#a2-lean-bands-9-30)
and §6.2. Family-specific:

- **An assembly question is stated as one claim over its data.** 23.12
  `crt_then_euler` (D-73): the least x of the CRT pair and its power residue,
  one `∃ x, IsLeast … ∧ x ^ e % M = r` statement, the 23.14 form. Until D-73
  the statement was the conjunction of the T-CRT leaf and a gated residue of an
  unrelated base, because the question's power did not use the pair. Rejected
  then: dropping the pair (v1; REVIEW-1 m-1), and declaring the pair
  `wording:`.
- **The find-all `∅` form** of §5.6 is diophantine.md §5.7's form; the empty
  outcome's label is `no solution` (STYLE §3.1).
- Every 23.12 record uses a statement template of another file unchanged:
  `crt_then_euler` uses 23.14's `least_crt_power` (band-23-siblings.md §5.2).

## 10. Open questions for the maintainer

1. B-R2: is a sibling of 23.7 wanted at all? The honest descent statement is
   the non-existence theorem itself, which is 23.12's `residue_then_descent`,
   and that one is a constant verdict.

## 11. Not verified

- No `compile()` exists; the bodies are built by a scratch script from the
  question's numbers (`/tmp/claude-1000/phaseB/G5/compile.py`), not by the
  Spec 02 compiler.
- `crt_then_euler` uses 23.14's `least_crt_power` (D-73, 2026-10-06; until then
  the gated-residue form of theorem-families.md §5.3 and T-CRT with its v2.1
  guard); `lte_then_residue` uses T-V2 of
  arithmetic-functions.md §5.2; `pell_then_modular` uses T-PF of
  diophantine.md §5.1 with its v2.1 `¬ IsSquare` kernel check. A change to
  any of those forms changes the records here.
- A probe (2026-09-26, `/tmp/claude-1000/phaseB/G5/probe/`) kernel-checked the
  record template on every distinct admitted instance of seeds 1-400:
  `crt_then_euler` 9, `lte_then_residue` 16, `pell_then_modular` 4,
  `residue_then_descent` 2. All exit 0 with no warning. The probe checked `t`
  only; `u` is checked on the records here. The v2.1 `crt_then_euler` body
  (the guard added) was re-probed on its 9 instances with `u` by W2C, and
  the v2.1 T-PF body on every `D` of 16.14 (theorem-families.md §5, probe
  paragraph): exit 0, no error, no warning. `pell_then_modular`'s values of
  `D` in seeds 1-400, {2, 3, 5, 6}, are among 16.14's {2, 3, 5, 6, 7, 10,
  11, 13}, and its body is T-PF's, so the probe covers it.
- The square-multiplier outcome of §5.6 is checked only for `p = 4`, by the v1
  author, not re-run in this migration.
- Records here count 111-265 SmolLM2 tokens; none is over 512.
- Lint (W2C, 2026-09-26): `lint_records.py --jobs 2` over the four band
  16-23 files together prints `SUMMARY PASS`, exit 0: 66 admissible records
  (66 pass), 49 beside exemplars (49 pass), 6 controls (6 pass), 0
  violations; L77 passes. Lean ran on the 3070; no `--no-lean` run is counted.
