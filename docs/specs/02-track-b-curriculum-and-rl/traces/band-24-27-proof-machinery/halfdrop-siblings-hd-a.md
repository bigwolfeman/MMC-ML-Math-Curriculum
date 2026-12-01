# Trace family: proof_machinery.halfdrop_siblings_hd_a

Status: new half-drop sibling family (STYLE.md v2.2, 2026-09-27); the lint result is in §11.

Lean op lanes (Spec 03 T-606, S3-LQ, 2026-10-01): every value and claim lane block below states `op:` lines (`tool_records/ops/lean.py`); a verdict lane keeps its template until a Lean op lane can declare its labels (`ignored/spec03/s3-lq/needs/`). A proof quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: HD-A. Date: 2026-09-27.

Two half-drop siblings of band 25 (maintainer ruling 2026-09-27; the old stages
are not edited, ruling R1). Each old lane's admission predicate dropped more
than half of its draws (lint L66, REVIEW-2 M-14):

- **25.12 `second_root_descent` → 25.21.** Four of the eight 25.12 templates do
  not state the equation (a² + b²)/(ab + 1) = k ("Certify the extremal
  contradiction from a=418, b=112, k=4: flip the quadratic root in a and show
  the measure drops."), so the question does not say which quadratic is
  flipped; `exclude: not search('\\(ab\\+1\\)', q)` dropped 210 of 400 draws
  ([proof-machinery.md §8 B-2](proof-machinery.md#8-beside-stage-requirements)).
  The old pool also had 8 instances. The sibling states the equation in every
  template, names the variable whose root is flipped, flips in a or in b, and
  draws every chain pair below 10⁹.
- **25.14 `core` → 25.22.** Three of the four 25.14 templates print N, the
  answer ("Certify the Euclid witness N=2*3*7*11+1=463 against the finite prime
  list {2,3,7,11}."); `exclude: search('N=', q)` dropped 303 of 400 draws
  ([proof-machinery.md §8 B-12](proof-machinery.md#8-beside-stage-requirements)).
  The sibling never prints N, draws 2-4 distinct primes below 50 in the order
  drawn, and multiplies them one factor per line.

No admission predicate drops a draw of either sibling.

## 1. Substages covered

| id | name | generator | beside_of | lanes |
|---|---|---|---|---|
| 25.21 | Vieta Root Flip, Equation Stated | `vieta_root_flip_25_21` (`generators/beside_siblings/halfdrop_hd_a.py`) | 25.12 | `vieta_root_flip` |
| 25.22 | Euclid Witness, N Not Printed | `euclid_witness_25_22` (`generators/beside_siblings/halfdrop_hd_a.py`) | 25.14 | `euclid_witness` |

**25.21 instance space is small by nature.** By IMO 1988/6, the positive
solutions of (a² + b²)/(ab + 1) = k have k = r² and are consecutive terms of
the chain s₀ = 0, s₁ = r, s_{n+1} = r²·s_n − s_{n−1}. With the flipped value
at depth 4 or more (so the other root is not s₁ = r = √k, a value the printed
k gives away; the parent's rule) and a < 10⁹ there are 46 pairs, and the flip
in a or in b makes 92 instances. The bound 10⁹ keeps the DSL record at most
459 SmolLM2 tokens over all 368 (instance, template) combinations.

```coverage
module: beside_siblings/halfdrop_hd_a.py
stages: 25.21 25.22
stage | lane | tool | status | note
25.21 | vieta_root_flip | lean | record | the 25.12 form: the solution set of the quadratic in the flipped variable minus the known root is `{?1}`; surfaces flip in a and flip in b; no admission predicate
25.22 | euclid_witness | lean | record | the 25.14 form: `p1 * … * pk + 1 = ?1 ∧ ∀ p ∈ {…}, ?1 % p = 1`; surfaces by list length 2, 3, 4; no admission predicate
```

## 2. Tool

`lean` for both (band 25 is in 9-30, STYLE.md §6.1). The statements are the
parents' statements, which kernel-checked on their admitted draws; the
siblings add the flip-in-b surface (25.21) and random list order (25.22).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 25.21 --seeds 2 6`
and `sample_stage.py 25.22 --seeds 2 4`, SmolLM2 token counts as printed.

```text
===== seed 2  tokens 325  answer '5,822'
Vieta jumping on (a^2+b^2)/(ab+1)=4: from the solution a=81,090, b=21,728, replace a by the other root in a. What is it?
<|S|>
<|0|> given: (a²+b²)/(ab+1)=4, a=81,090, b=21,728
<|1|> goal: other root a'≠81,090 in a
<|2|> route: vieta_jumping
<|3|> rw: a²−(4·b)a+(b²−4)=0
<|4|> eval: 4·21,728=86,912; 21,728²−4=472,105,984−4=472,105,980
<|5|> use: vieta: a+a'=86,912 → a'=86,912−81,090=5,822
<|6|> check: 81,090·5,822=472,105,980=21,728²−4 ✓
<|7|> check: a'=5,822<81,090=a ✓
<|8|> answer: 5,822
<|/S|>
<|A|>
5,822
<|/A|>
```

```text
===== seed 6  tokens 356  answer '512'
(a, b) = (32,760, 2,096,128) solves (a^2+b^2)/(ab+1)=64. Fix a and find the other root in b of the quadratic in b.
<|S|>
<|0|> given: (a²+b²)/(ab+1)=64, a=32,760, b=2,096,128
<|1|> goal: other root b'≠2,096,128 in b
<|2|> route: vieta_jumping
<|3|> rw: b²−(64·a)b+(a²−64)=0
<|4|> eval: 64·32,760=2,096,640; 32,760²−64=1,073,217,600−64=1,073,217,536
<|5|> use: vieta: b+b'=2,096,640 → b'=2,096,640−2,096,128=512
<|6|> check: 2,096,128·512=1,073,217,536=32,760²−64 ✓
<|7|> check: b'=512<2,096,128=b ✓
<|8|> answer: 512
<|/S|>
<|A|>
512
<|/A|>
```

```text
===== seed 2  tokens 176  answer '40'
Euclid's argument for the prime list [3, 13]: compute N = (their product) + 1 and show that N mod p = 1 for every p in the list.
<|S|>
<|0|> given: primes=[3, 13]; assume complete
<|1|> goal: N=3·13+1; N \bmod p=1
<|2|> route: euclid
<|3|> eval: 3·13=39
<|4|> eval: N=39+1=40
<|5|> check: 3∣39 → 40 \bmod 3=1 ✓
<|6|> check: 13∣39 → 40 \bmod 13=1 ✓
<|7|> answer: 40
<|/S|>
<|A|>
40
<|/A|>
```

```text
===== seed 4  tokens 259  answer '1,888'
Assume the only primes are [3, 37, 17]. What is N = (product of the list) + 1? Show that each listed prime leaves remainder 1 on N.
<|S|>
<|0|> given: primes=[3, 37, 17]; assume complete
<|1|> goal: N=3·37·17+1; N \bmod p=1
<|2|> route: euclid
<|3|> eval: 3·37=111
<|4|> eval: 111·17=1,887
<|5|> eval: N=1,887+1=1,888
<|6|> check: 3∣1,887 → 1,888 \bmod 3=1 ✓
<|7|> check: 37∣1,887 → 1,888 \bmod 37=1 ✓
<|8|> check: 17∣1,887 → 1,888 \bmod 17=1 ✓
<|9|> answer: 1,888
<|/S|>
<|A|>
1,888
<|/A|>
```

## 4. Instance and IR

25.21:
- `k := r²`, `(a, b)` a chain pair, `v ∈ {a, b}` the flipped variable (the
  larger one), `w` the other.
- `a' := k·w − v` (Vieta: the two roots of `t² − (k·w)·t + (w² − k) = 0` sum to
  `k·w`), `ans := a'`; the trace checks the product of the roots
  `v·a' = w² − k` and `a' < v`.
- `cert_payload` carries `a`, `b`, `k`, `var`; the oracle solves the quadratic
  by its discriminant and takes the root that is not v.

25.22:
- `primes`: 2-4 distinct primes below 50 in question order;
  `N := ∏ p + 1`, `ans := N`; the trace checks `p ∣ ∏` hence `N mod p = 1`.
- `cert_payload` carries `primes`; the oracle multiplies and divides.

## 5. Tool records

### 5.1 25.21 `vieta_root_flip`

The 25.12 statement for the flip in a; the flip in b is its mirror. The proof
factors the quadratic as `(v − a') (v − v₀) = 0` with `linear_combination`,
which is the Vieta step. Largest admitted record of seeds 1-400: seed 88, 303 tokens.

```lane
stage: 25.21
lane: vieta_root_flip
tool: lean
kind: value
type: int
hole-type: ℤ
op: search('^\\(a, b\\)|^Assume', q) and search('root in a', q) => vieta_flip_a(n1, n2, n6)
op: search('^\\(a, b\\)|^Assume', q) => vieta_flip_b(n1, n2, n6)
op: search('root in a', q) => vieta_flip_a(n5, n6, n4)
op: vieta_flip_b(n5, n6, n4)
```

```record
stage: 25.21
lane: vieta_root_flip
seed: 2
source: sampler
tool: lean
kind: value
tokens: 259
---
Vieta jumping on (a^2+b^2)/(ab+1)=4: from the solution a=81,090, b=21,728, replace a by the other root in a. What is it?
<|tool|>lean
import Mathlib
theorem t : {a : ℤ | a ≠ 81090 ∧ a ^ 2 + 21728 ^ 2 = 4 * (a * 21728 + 1)} = {5822} := by
  ext a
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : (a - 5822) * (a - 81090) = 0 := by linear_combination h2
    rcases mul_eq_zero.1 h3 with h4 | h4
    · linarith
    · exact absurd (by linarith) h1
  · rintro rfl
    decide +kernel
<|/tool|>
<|A|>5,822<|/A|><|endoftext|>
```

```record
stage: 25.21
lane: vieta_root_flip
seed: 6
source: sampler
tool: lean
kind: value
tokens: 263
---
(a, b) = (32,760, 2,096,128) solves (a^2+b^2)/(ab+1)=64. Fix a and find the other root in b of the quadratic in b.
<|tool|>lean
import Mathlib
theorem t : {b : ℤ | b ≠ 2096128 ∧ 32760 ^ 2 + b ^ 2 = 64 * (32760 * b + 1)} = {512} := by
  ext b
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : (b - 512) * (b - 2096128) = 0 := by linear_combination h2
    rcases mul_eq_zero.1 h3 with h4 | h4
    · linarith
    · exact absurd (by linarith) h1
  · rintro rfl
    decide +kernel
<|/tool|>
<|A|>512<|/A|><|endoftext|>
```

```record
stage: 25.21
lane: vieta_root_flip
seed: 88
source: sampler
tool: lean
kind: value
tokens: 303
---
Assume (a, b) = (219,105,150, 817,711,552) is the least-sum solution of (a^2+b^2)/(ab+1)=4. Flip the root in b: which smaller b gives another solution?
<|tool|>lean
import Mathlib
theorem t : {b : ℤ | b ≠ 817711552 ∧ 219105150 ^ 2 + b ^ 2 = 4 * (219105150 * b + 1)} = {58709048} := by
  ext b
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : (b - 58709048) * (b - 817711552) = 0 := by linear_combination h2
    rcases mul_eq_zero.1 h3 with h4 | h4
    · linarith
    · exact absurd (by linarith) h1
  · rintro rfl
    decide +kernel
<|/tool|>
<|A|>58,709,048<|/A|><|endoftext|>
```

```record
stage: 25.21
lane: vieta_root_flip
seed: 310
source: sampler
tool: lean
kind: value
tokens: 303
---
Assume (a, b) = (219,105,150, 817,711,552) is the least-sum solution of (a^2+b^2)/(ab+1)=4. Flip the root in b: which smaller b gives another solution?
<|tool|>lean
import Mathlib
theorem t : {b : ℤ | b ≠ 817711552 ∧ 219105150 ^ 2 + b ^ 2 = 4 * (219105150 * b + 1)} = {58709048} := by
  ext b
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : (b - 58709048) * (b - 817711552) = 0 := by linear_combination h2
    rcases mul_eq_zero.1 h3 with h4 | h4
    · linarith
    · exact absurd (by linarith) h1
  · rintro rfl
    decide +kernel
<|/tool|>
<|A|>58,709,048<|/A|><|endoftext|>
```

### 5.2 25.22 `euclid_witness`

The 25.14 statement, one surface per list length, the primes in question
order. Largest admitted record of seeds 1-400: seed 37, 158 tokens.

```lane
stage: 25.22
lane: euclid_witness
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('\\[\\d+, \\d+\\]', q) => euclid_witness(n1, n2)
op: search('\\[\\d+, \\d+, \\d+\\]', q) => euclid_witness(n1, n2, n3)
op: euclid_witness(n1, n2, n3, n4)
```

```record
stage: 25.22
lane: euclid_witness
seed: 2
source: sampler
tool: lean
kind: value
tokens: 112
---
Euclid's argument for the prime list [3, 13]: compute N = (their product) + 1 and show that N mod p = 1 for every p in the list.
<|tool|>lean
import Mathlib
theorem t : 3 * 13 + 1 = 40 ∧ ∀ p ∈ ({3, 13} : Finset ℕ), 40 % p = 1 := by
  decide +kernel
<|/tool|>
<|A|>40<|/A|><|endoftext|>
```

```record
stage: 25.22
lane: euclid_witness
seed: 4
source: sampler
tool: lean
kind: value
tokens: 129
---
Assume the only primes are [3, 37, 17]. What is N = (product of the list) + 1? Show that each listed prime leaves remainder 1 on N.
<|tool|>lean
import Mathlib
theorem t : 3 * 37 * 17 + 1 = 1888 ∧ ∀ p ∈ ({3, 37, 17} : Finset ℕ), 1888 % p = 1 := by
  decide +kernel
<|/tool|>
<|A|>1,888<|/A|><|endoftext|>
```

```record
stage: 25.22
lane: euclid_witness
seed: 1
source: sampler
tool: lean
kind: value
tokens: 145
---
For the primes [43, 41, 47, 3], give the Euclid witness N = product + 1, and certify that N leaves remainder 1 modulo each listed prime.
<|tool|>lean
import Mathlib
theorem t : 43 * 41 * 47 * 3 + 1 = 248584 ∧ ∀ p ∈ ({43, 41, 47, 3} : Finset ℕ), 248584 % p = 1 := by
  decide +kernel
<|/tool|>
<|A|>248,584<|/A|><|endoftext|>
```

```record
stage: 25.22
lane: euclid_witness
seed: 37
source: sampler
tool: lean
kind: value
tokens: 158
---
Suppose the primes [31, 43, 37, 47] were all the primes. Find Euclid's number N, their product plus 1, and check that each of them leaves remainder 1 when dividing N.
<|tool|>lean
import Mathlib
theorem t : 31 * 43 * 37 * 47 + 1 = 2318088 ∧ ∀ p ∈ ({31, 43, 37, 47} : Finset ℕ), 2318088 % p = 1 := by
  decide +kernel
<|/tool|>
<|A|>2,318,088<|/A|><|endoftext|>
```

## 6. Contract check

25.21: every template states the equation, the pair and k, and names the
variable whose root is flipped (`root in a` or `root in b`); the flipped
variable is always the larger one, so the other root is the smaller solution
the descent needs. The trace is: the quadratic in that variable, its two
coefficients, the Vieta sum, the root product check and the descent check. A
question states no choice the trace makes.

25.22: every template names the list and defines N as the product plus 1, and
none prints N. The trace multiplies in the question's order, one factor per
line, then adds 1, then checks each listed prime in order. The Lean statement
multiplies in the same order.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

This family is itself the sibling of proof-machinery.md §8 B-2 (25.12) and
§8 B-12 (25.14). It has no defect that needs a further sibling.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|

## 9. Conventions

- 25.22 writes the prime list `[p1, p2, …]` in the order drawn: the product
  is a list operation in the trace, and the order is visible in the question.

## 10. Open questions for the maintainer

None.

## 11. Not verified

Lint (HD-A, 2026-09-27, STYLE v2.2 linter, Lean on the 3070): `lint_records.py --jobs 2` over the four HD-A sibling files (band-15-combinatorics/regular-graph-handshake.md, band-16-23-number-theory/zero-term-square.md, band-32-linear-algebra/inverse-or-singular.md, band-24-27-proof-machinery/halfdrop-siblings-hd-a.md) printed `SUMMARY PASS (v2 rules): admissible records 28 (28 pass, 0 fail; python 0/0, lean 28/28)`, violations 0, exit 0. The L86 probes kernel-checked one emitted record per (outcome, bind line, question template) that no exemplar covers (50 in the run).

With proof-machinery.md in the same run (25.12 and 25.14 now `beside`; the file also holds HD-B's band 24/26 edits in progress at that time): `SUMMARY PASS`, admissible records 98 (lean 98/98), beside exemplars 34/34, violations 0, exit 0.

Admission: `admission admit --bands 15-32 --stages 15.20,16.25,32.14,25.21,25.22 --seeds 1-400 --tools lean --workers 2 --lean-jobs 2`: 2,000 draws, 2,000 admitted, 0 rejects, exemplars 28 match; 25.21: `vieta_root_flip` 400/400 and 25.22: `euclid_witness` 400/400 admitted, drop share 0%.

Gates (`sibling_gates.py 25.21 25.22 --seeds 400`): 25.21 92 distinct instances (the whole pool, §1), 46 distinct answers, modal answer 4.0%, a numeric answer in the question 0/400, collisions 0 and 0, one op sequence per (template, branch), DSL record at most 459 tokens under both tokenizers (the same over seeds 1-4000, which draw all 368 questions); 25.22 363 distinct instances, 319 distinct answers, modal 1.0%, a numeric answer in the question 0/400, collisions 0 and 0, DSL record at most 389 SmolLM2 and 387 StarCoder2 tokens.

Tests: `pytest tests/generators/test_halfdrop_siblings_hd_a.py` 46 passed; seven mutations of the generator and oracle (scratch copy) were each caught by a failing test.

Not verified:

- 25.21 has 92 instances. The model can memorize them; the family relies on the equation, the flip and the check lines, which are the same for every instance, to teach the step instead.
- The review-only rules of STYLE.md §10 (shortest faithful form) are not machine-checked.
- Learnability: no model was trained on this stage; the gates measure the data, not what a model learns from it.
- The stage is not in any schedule (configs/curriculum/*); `tests/curriculum/test_schedule_compose.py` and `tests/training/test_hydra_stage1_runtime.py` fail until the orchestrator wires the new-data schedule.
