# Trace family: number_theory.theorem_families, arithmetic functions and 2-adic valuations

Status: migrated to [STYLE.md](../STYLE.md) v2.1 (2026-09-26, W2C). The lint result is in §11.

Lean op lanes (Spec 03 T-608, W-L2, 2026-10-05): every Lean lane block below states `op:` lines (`tool_records/ops/lean_numtheory.py`), the `beside` lanes too (their records are design exemplars; the lint checks each one against its op lane). Each op reads its numbers from the question (`nN`, the template's `#k = sN` slots, one op line per bind line) and writes the template's statement and proof; for every admitted draw of seeds 1-400 the body, the theorems checked beside `t` and the answer marks are the template lane's. A verdict op decides the outcome from the question's numbers and refuses a guess that names another; a value op refuses a guess the numbers do not give. A proof quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Pilot author: Design-09-nt-theorems (2026-09-25). Standardized by: Std-16b (v1), G4 (v2), W2C (v2.1), 2026-09-26. DSL records measured at `451bb92`; tool records at `3aecfb7`; SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record,
program and proof in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py --jobs 2 <the four band
16-23 files>` (L77 checks the module split only when the run holds all four);
a file is done only when that run prints `SUMMARY PASS`.

This file is one of four that split the module
`number_theory/theorem_families.py`. The substage map and the congruence family
are in [theorem-families.md](theorem-families.md).

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 16.12 | multiplicative functions | `multiplicative_functions_16_12` | lanes `phi_tau_sigma`, `coprime_product`, `noncoprime_product_gate`, `n_equals_one`; the answer is the triple φ, τ, σ of `n` or of a product `a·b` |
| 23.4 | same as 16.12 | `multiplicative_functions_proofs_23_4` | a 5-line subclass of 16.12 that overrides only `stage`; the draws are byte-identical |
| 16.17 | p-adic edge cases | `padic_edge_cases_16_17` | lanes `p2_lte` (a value), `p2_odd_exponent_invalid`, `lte_invalid`, `zero_reject` (verdicts) |
| 23.6 | same as 16.17 | `lte_padic_proofs_23_6` | a 5-line subclass of 16.17; byte-identical draws |

The two generators share a file because both answers are "a computed value of a
number-theoretic function". 23.12's `lte_then_residue` lane reuses T-V2 from
this file; its record is in [recognition-descent-assembly.md](recognition-descent-assembly.md).

Coverage (every lane of these substages over seeds 1-400; lane counts are out of 400 draws):

```coverage
module: number_theory/theorem_families.py
stages: 16.12 16.17 23.4 23.6
stage | lane | tool | status | note
16.12 | phi_tau_sigma | lean | record | template group with n_equals_one (none): 6 shared templates, M-9 ruling P2 pending (§5.5); W-B3 (2026-10-08): no Python half until P2 is ruled, since the group's tool choice waits on it (§1)
16.12 | coprime_product | lean | record |
16.12 | noncoprime_product_gate | lean | record |
16.12 | n_equals_one | lean | none | fold into phi_tau_sigma (§8 B-A1); shares all 6 templates with phi_tau_sigma (M-9, P2 pending)
16.12 | coprime_product | python | record | dual lane (W-B3, the API map's 16.12 host): `phi_tau_sigma_product`, the triple of n = a b by `sympy.totient`, `divisor_count`, `divisor_sigma`, by the divisor list, or by the definitions; 97 draws, 5 instances (7 surface forms), modal answer 24.7%
16.12 | noncoprime_product_gate | python | record | dual lane (W-B3): the same op; 94 draws, 4 instances, modal answer 27.7%
16.17 | p2_lte | lean | record | template group with p2_odd_exponent_invalid (beside): 8 shared templates, the one real M-9 gap of NONE-LANES-1 §4.2; ruling P2 pending (§5.2)
16.17 | p2_odd_exponent_invalid | lean | beside | constant verdict LTE invalid in 94/94 draws, and wrong for the template that asks for the finite valuation (§8 B-A3); shares all 8 templates with p2_lte (M-9, P2 pending)
16.17 | lte_invalid | lean | beside | constant verdict odd-prime branch invalid in 97/97 draws; the sibling draws both outcomes of the branch hypotheses, labels LTE applies / LTE invalid (ruling P3, §8 B-A2)
16.17 | zero_reject | lean | beside | constant answer undefined in 100/100 draws; the sibling mixes zero and nonzero values in one value lane, emultiplicity p v = k with ⊤ at zero (§8 B-A6)
23.4 | phi_tau_sigma | lean | record | template group with n_equals_one (none), as 16.12 (M-9, P2 pending)
23.4 | coprime_product | lean | record |
23.4 | noncoprime_product_gate | lean | record |
23.4 | n_equals_one | lean | none | fold into phi_tau_sigma (§8 B-A1); shares all 6 templates with phi_tau_sigma (M-9, P2 pending)
23.6 | p2_lte | lean | record | template group with p2_odd_exponent_invalid (beside), as 16.17 (M-9, P2 pending)
23.6 | p2_odd_exponent_invalid | lean | beside | as 16.17 p2_odd_exponent_invalid (§8 B-A3)
23.6 | lte_invalid | lean | beside | as 16.17 lte_invalid (§8 B-A2)
23.6 | zero_reject | lean | beside | as 16.17 zero_reject (§8 B-A6)
```

Status changes from v2: none (v2.1 changes the kind of the `zero_reject`
exemplars from verdict to value, §5.4, and the `lte_invalid` labels, §5.3).
Status changes from v1 (NONE-LANES-1 §3.2 and §5): `lte_invalid` goes from
`none` to `beside`. Its v1 reason ("the branch-applies outcome has no DSL answer
to pin") is a label question, not a Lean limit: the branch hypotheses are a
statement for both outcomes (§5.3). `zero_reject` goes from `none` to `beside`.
Its v1 reason ("the only value-bearing Lean form states the junk value
`padicValNat p 0 = 0`") was false: `emultiplicity p 0 = ⊤` states it (§5.4).
`n_equals_one` stays `none` (fold), as NONE-LANES-1 confirmed.

Template groups (STYLE.md §6.1, REVIEW-1 M-9, ruling P2 pending). Two groups
of this file mix a Lean lane with a lane that has no admissible record:
`n_equals_one` with `phi_tau_sigma` (6 templates) and
`p2_odd_exponent_invalid` with `p2_lte` (8 templates). Only the second carries
answer information (NONE-LANES-1 §4.2); both are named in the rows. No tool
choice changes until the maintainer rules. `lte_invalid` and `zero_reject` have private
templates.

## 2. Tool

`lean` for every lane. Bands 16 and 23 are in bands 9-30, where STYLE.md §6.1
fixes Lean and gives a lane that Lean cannot state faithfully no tool variant.
Every lane of this file has a Lean statement: three lanes per band are
`record`, three are `beside`, and `n_equals_one` folds into `phi_tau_sigma`.
None of them gets Python.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2 3 --payload` at `451bb92`. 23.4 and 23.6 print the same bytes after the header line (`diff` over seeds 1-3), so they are not repeated.

16.12:

```text
stage 16.12  generator multiplicative_functions_16_12  class olympiad_data.generators.number_theory.theorem_families.MultiplicativeFunctionsGenerator
===== seed 1  tokens 143  answer 'phi=1, tau=1, sigma=1'
Evaluate the arithmetic-function triple attached to n=1.
<|S|>
<|0|> given: n=1
<|1|> goal: φ,τ,σ of 1
<|2|> route: multiplicative
<|3|> gate: n>0, factorization=1
<|4|> eval: φ(1)=1, τ(1)=1, σ(1)=1
<|5|> construct: phi=1, tau=1, sigma=1
<|6|> check: φ=1, τ=1, σ=1 ✓
<|7|> answer: phi=1, tau=1, sigma=1
<|/S|>
<|A|>
phi=1, tau=1, sigma=1
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'phi=1, tau=1, sigma=1'
===== seed 2  tokens 157  answer 'phi=20, tau=3, sigma=31'
Compute phi, tau, and sigma for n=25.
<|S|>
<|0|> given: n=25
<|1|> goal: φ,τ,σ of 25
<|2|> route: multiplicative
<|3|> gate: n>0, factorization=5^2
<|4|> eval: p=5^2: φ=20, τ=3, σ=31
<|5|> construct: phi=20, tau=3, sigma=31
<|6|> check: φ=20, τ=3, σ=31 ✓
<|7|> answer: phi=20, tau=3, sigma=31
<|/S|>
<|A|>
phi=20, tau=3, sigma=31
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'phi=20, tau=3, sigma=31'
```

16.17:

```text
stage 16.17  generator padic_edge_cases_16_17  class olympiad_data.generators.number_theory.theorem_families.PadicEdgeCasesGenerator
===== seed 1  tokens 117  answer 'undefined'
Audit the valuation preconditions before resolving prime=5, value=0.
<|S|>
<|0|> given: prime=5, value=0
<|1|> goal: finite valuation ∨ none
<|2|> route: valuation
<|3|> gate: prime=5 valid, input=0
<|4|> valuation: 0 ≡ 0 (mod 5^k) ∀k → unbounded
<|5|> reject: finite valuation = undefined
<|6|> check: no maximal k: 5^k ∣ 0
<|7|> answer: undefined
<|/S|>
<|A|>
undefined
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'undefined'
===== seed 2  tokens 147  answer '3'
Test whether the LTE branch is valid before computing prime=2, base=3, exponent=2.
<|S|>
<|0|> given: prime=2, base=3, exponent=2
<|1|> goal: v_2(3^2−1)
<|2|> route: valuation
<|3|> gate: base=3 odd, exponent=2 even
<|4|> eval: v_2(3−1)=1, v_2(3+1)=2, v_2(2)=1; 1+2+1−1=3
<|5|> valuation: result=3
<|6|> check: v_2 = 3 ✓
<|7|> answer: 3
<|/S|>
<|A|>
3
<|/A|>
--- cert_payload: None
--- numeric_answer: 3.0  symbolic_answer: '3'
```

The two lanes that §8 discusses most, seen in seeds 1-400 (question, DSL answer):

| lane | seed | question | DSL answer |
|---|---|---|---|
| p2_odd_exponent_invalid | 9 | Resolve the valuation gate attached to prime=2, base=25, exponent=5. | LTE invalid |
| p2_odd_exponent_invalid | 11 | Compute or reject the finite valuation request prime=2, base=25, exponent=9. | LTE invalid |
| lte_invalid | 5 | Audit whether the $p\mid a-1$ LTE branch applies to prime=7, base=10, exponent=2. | odd-prime branch invalid |
| lte_invalid | 13 | Decide the branch legality, not the finite valuation, for prime=5, base=4, exponent=3. | odd-prime branch invalid |

## 4. Instance and IR

| lane | facts | relations | answer_type | comparator type |
|---|---|---|---|---|
| 16.12 `phi_tau_sigma` | `n` | `phi := φ(n)`, `tau := τ(n)`, `sigma := σ(n)` | tuple | `record`, `read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)` |
| 16.12 `coprime_product`, `noncoprime_product_gate` | `a`, `b` | `n := a·b`, then as above | tuple | as above |
| 16.17 `p2_lte` | `b`, `e` (p = 2, e even) | `v := v₂(b^e − 1)` | int | `int` |
| 16.17 `p2_odd_exponent_invalid` (beside) | `b`, `e` (e odd) | `v := v₂(b^e − 1)` | int | `int` |
| 16.17 `lte_invalid` (beside) | `p`, `b`, `e` | verdict: the branch hypotheses `p` odd prime, `p ∣ b − 1`, `p ∤ b`, `e ≠ 0` | label `LTE applies` / `LTE invalid` | `label` (verdict table) |
| 16.17 `zero_reject` (beside) | `p`, `value` | `emultiplicity p value` (`⊤` at 0) | label `undefined` at 0, int otherwise | `label` with `read: undefined => oo` at 0, `int` otherwise |

Migration note. 16.12 (`theorem_families.py:608-700`) must expose `n`, and for
the product lanes `a`, `b` and whether the question wrote `a*b`, `gcd(a,b)` or
`a=…, b=…`; the compiler binds `n` to `a * b` (`(h1 : n = a * b)`) whenever the question gives a
pair, and writes a single number in place. 16.17 (`:1199-1263`) must expose `prime`, `base`, `exponent` and the lane.

## 5. Tool records

Every record below is rendered by `scripts/trace_design/make_record.py` from
the live draw (a beside record: from the corrected question and the sibling's
answer) and checked by `scripts/trace_design/lint_records.py`. Each lane has
one ` ```lane ` block above its first record (STYLE.md §8.4); the linter builds
the uniqueness theorem `u` for every value record and kernel-checks it on the
3070 with the record's body. There are no wrong-value controls: STYLE.md v2
makes them optional, and `u` is the evidence that the statement pins its
values.

Seeds. Each record lane of 16.12 and 16.17 has a small seed and the seed of
its largest record (the largest SmolLM2 token count over the lane's admitted
draws in seeds 1-400, STYLE.md §9). 23.4 and 23.6 repeat their parent at every
seed, so each of their lanes carries its largest record only.

**Probe (2026-09-26).** Every distinct v2 body of the record lanes in seeds
1-400 (T-MF: 18 values of `n` or `a * b`; T-V2: 31 pairs `(b, e)`), each with
its theorem `u`, was kernel-checked on the 3070 in one file per template. All
exit 0, with no error and only the three standard axioms. The probe script is
scratch (`/tmp/claude-1000/phaseB/G4/probe.py`), not part of the repo. The
v2.1 `phi_tau_sigma` bodies (the number in place, 9 distinct values) were
re-probed with their `u` by W2C (the probe paragraph of theorem-families.md
§5): exit 0, no error, no warning.

### 5.1 T-MF: φ, τ, σ (16.12 and 23.4, three lanes)

```text
Nat.totient N = ?phi ∧ (Nat.divisors N).card = ?tau ∧ ∑ d ∈ Nat.divisors N, d = ?sigma            (N a number: 25, 1000)
(n : ℕ) (h1 : n = a * b) : Nat.totient n = ?phi ∧ (Nat.divisors n).card = ?tau ∧ ∑ d ∈ Nat.divisors n, d = ?sigma   (a product)
proof: decide +kernel; the product form: subst h1 / decide +kernel
```

`N` is the question's number (`25`, `1000`) or its product (`25 * 36` for
`25*36`, `gcd(49,100)` and `a=49, b=100` alike). The three holes are the
answer's three values in the answer's order (STYLE A.2 V-4); `read:` maps
`phi=240, tau=27, sigma=2,821` to `(240, 27, 2821)`.

**Names (STYLE.md §4.3, §5.2, v2.1).** A numeral is never bound: the number
of `phi_tau_sigma` is written in place at each of its three uses. v2 bound it
as `(n : ℕ) (h1 : n = 25)` with `subst h1`; the numeral clause of v2.1
removes that (16.12/2: 119 → 104 tokens; the largest record, 16.12/266 with
`1000`: 145 → 134). A product of two numerals is an expression, not a
numeral, and it is used three times, so it stays bound once
(`(h1 : n = 49 * 100)`, 4 tokens shorter than writing `(49 * 100)` three
times, STYLE.md §4.3). The factors `a`, `b` of a product are used once each,
so they are written in place. Each lane has one question shape (a number for
`phi_tau_sigma`, a pair for the two product lanes), so each has one template.

The uniqueness proof compares the three conjuncts; for the product form it
first applies the statement to `a * b` through `rfl`.

```lane
stage: 16.12
lane: phi_tau_sigma
tool: lean
kind: value
type: record
read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)
hole-type: ℕ ; ℕ ; ℕ
op: phi_tau_sigma(n1)
```

```record
stage: 16.12
lane: phi_tau_sigma
seed: 2
source: sampler
tool: lean
kind: value
tokens: 98
---
Compute phi, tau, and sigma for n=25.
<|tool|>lean
import Mathlib
theorem t : Nat.totient 25 = 20 ∧ (Nat.divisors 25).card = 3 ∧ ∑ d ∈ Nat.divisors 25, d = 31 := by
  decide +kernel
<|/tool|>
<|A|>phi=20, tau=3, sigma=31<|/A|><|endoftext|>
```

```record
stage: 16.12
lane: phi_tau_sigma
seed: 266
source: sampler
tool: lean
kind: value
tokens: 127
---
Derive phi(n), tau(n), sigma(n) from the factorization of n=1,000.
<|tool|>lean
import Mathlib
theorem t : Nat.totient 1000 = 400 ∧ (Nat.divisors 1000).card = 16 ∧ ∑ d ∈ Nat.divisors 1000, d = 2340 := by
  decide +kernel
<|/tool|>
<|A|>phi=400, tau=16, sigma=2,340<|/A|><|endoftext|>
```

```lane
stage: 16.12
lane: coprime_product
tool: lean
kind: value
type: record
read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)
hole-type: ℕ ; ℕ ; ℕ
op: phi_tau_sigma_product(n1, n2)
```

```record
stage: 16.12
lane: coprime_product
seed: 5
source: sampler
tool: lean
kind: value
tokens: 139
---
Use coprime multiplicativity to compute phi, tau, sigma for 25*36.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (n : ℕ) (h1 : n = 25 * 36) : Nat.totient n = 240 ∧ (Nat.divisors n).card = 27 ∧ ∑ d ∈ Nat.divisors n, d = 2821 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>phi=240, tau=27, sigma=2,821<|/A|><|endoftext|>
```

```record
stage: 16.12
lane: coprime_product
seed: 295
source: sampler
tool: lean
kind: value
tokens: 151
---
Find phi(ab), tau(ab), sigma(ab) for coprime a=49, b=100.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (n : ℕ) (h1 : n = 49 * 100) : Nat.totient n = 1680 ∧ (Nat.divisors n).card = 27 ∧ ∑ d ∈ Nat.divisors n, d = 12369 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>phi=1,680, tau=27, sigma=12,369<|/A|><|endoftext|>
```

W-B3 (2026-10-08, the API map's 16.12 host for `sympy.totient`,
`divisor_count`, `divisor_sigma`) makes this lane dual. The Python op
`phi_tau_sigma_product(a, b)` binds `n = a * b` once (it is read at least
twice) and prints the triple of `n`: by the library's three functions, by the
totient and the divisor list `d` (`len(d)`, `sum(d)`), or by the definitions
(the units counted by `math.gcd`). It never splits `n` into `a` and `b`: the
multiplicativity the question names is the method, and the program checks the
definition (STYLE §4.3). The reference oracle multiplies the prime-power
formulas over `sympy.factorint`, another route.

```lane
stage: 16.12
lane: coprime_product
tool: python
type: record
read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)
op: phi_tau_sigma_product(n1, n2)
```

```record
stage: 16.12
lane: coprime_product
seed: 7
source: sampler
tool: python
kind: value
tokens: 96
---
Multiply local arithmetic-function values for the coprime product 16*27.
Use Python.
<|tool|>python
import sympy
n = 16 * 27
d = sympy.divisors(n)
print((sympy.totient(n), len(d), sum(d)))
<|/tool|>
<|A|>phi=144, tau=20, sigma=1,240<|/A|><|endoftext|>
```

```record
stage: 16.12
lane: coprime_product
seed: 13
source: sampler
tool: python
kind: value
tokens: 93
---
Check gcd(25,36) before evaluating arithmetic functions of their product.
Use Python.
<|tool|>python
import sympy
n = 25 * 36
d = sympy.divisors(n)
print((sympy.totient(n), len(d), sum(d)))
<|/tool|>
<|A|>phi=240, tau=27, sigma=2,821<|/A|><|endoftext|>
```

```lane
stage: 16.12
lane: noncoprime_product_gate
tool: lean
kind: value
type: record
read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)
hole-type: ℕ ; ℕ ; ℕ
op: phi_tau_sigma_product(n1, n2)
```

```record
stage: 16.12
lane: noncoprime_product_gate
seed: 24
source: sampler
tool: lean
kind: value
tokens: 135
---
Compute arithmetic functions of 16*24 after rejecting the coprime shortcut.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (n : ℕ) (h1 : n = 16 * 24) : Nat.totient n = 128 ∧ (Nat.divisors n).card = 16 ∧ ∑ d ∈ Nat.divisors n, d = 1020 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>phi=128, tau=16, sigma=1,020<|/A|><|endoftext|>
```

```record
stage: 16.12
lane: noncoprime_product_gate
seed: 41
source: sampler
tool: lean
kind: value
tokens: 140
---
Compute arithmetic functions of 25*100 after rejecting the coprime shortcut.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (n : ℕ) (h1 : n = 25 * 100) : Nat.totient n = 1000 ∧ (Nat.divisors n).card = 15 ∧ ∑ d ∈ Nat.divisors n, d = 5467 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>phi=1,000, tau=15, sigma=5,467<|/A|><|endoftext|>
```

W-B3: the same Python op as `coprime_product`; a shared prime factor changes nothing in
the program, which never splits `n`.

```lane
stage: 16.12
lane: noncoprime_product_gate
tool: python
type: record
read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)
op: phi_tau_sigma_product(n1, n2)
```

```record
stage: 16.12
lane: noncoprime_product_gate
seed: 11
source: sampler
tool: python
kind: value
tokens: 118
---
Merge prime exponents for the non-coprime product 36*72.
Use Python.
<|tool|>python
import math
import sympy
n = 36 * 72
d = sympy.divisors(n)
print((sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1), len(d), sum(d)))
<|/tool|>
<|A|>phi=864, tau=30, sigma=7,623<|/A|><|endoftext|>
```

```record
stage: 16.12
lane: noncoprime_product_gate
seed: 227
source: sampler
tool: python
kind: value
tokens: 100
---
Audit non-coprime multiplicativity for a=25, b=100.
Use Python.
<|tool|>python
import sympy
n = 25 * 100
d = sympy.divisors(n)
print((sympy.totient(n), len(d), sum(d)))
<|/tool|>
<|A|>phi=1,000, tau=15, sigma=5,467<|/A|><|endoftext|>
```

```lane
stage: 23.4
lane: phi_tau_sigma
tool: lean
kind: value
type: record
read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)
hole-type: ℕ ; ℕ ; ℕ
op: phi_tau_sigma(n1)
```

```record
stage: 23.4
lane: phi_tau_sigma
seed: 266
source: sampler
tool: lean
kind: value
tokens: 127
---
Derive phi(n), tau(n), sigma(n) from the factorization of n=1,000.
<|tool|>lean
import Mathlib
theorem t : Nat.totient 1000 = 400 ∧ (Nat.divisors 1000).card = 16 ∧ ∑ d ∈ Nat.divisors 1000, d = 2340 := by
  decide +kernel
<|/tool|>
<|A|>phi=400, tau=16, sigma=2,340<|/A|><|endoftext|>
```

```lane
stage: 23.4
lane: coprime_product
tool: lean
kind: value
type: record
read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)
hole-type: ℕ ; ℕ ; ℕ
op: phi_tau_sigma_product(n1, n2)
```

```record
stage: 23.4
lane: coprime_product
seed: 295
source: sampler
tool: lean
kind: value
tokens: 147
---
Find phi(ab), tau(ab), sigma(ab) for coprime a=49, b=100.
<|tool|>lean
import Mathlib
theorem t (n : ℕ) (h1 : n = 49 * 100) : Nat.totient n = 1680 ∧ (Nat.divisors n).card = 27 ∧ ∑ d ∈ Nat.divisors n, d = 12369 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>phi=1,680, tau=27, sigma=12,369<|/A|><|endoftext|>
```

```lane
stage: 23.4
lane: noncoprime_product_gate
tool: lean
kind: value
type: record
read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)
hole-type: ℕ ; ℕ ; ℕ
op: phi_tau_sigma_product(n1, n2)
```

```record
stage: 23.4
lane: noncoprime_product_gate
seed: 227
source: sampler
tool: lean
kind: value
tokens: 139
---
Audit non-coprime multiplicativity for a=25, b=100.
<|tool|>lean
import Mathlib
theorem t (n : ℕ) (h1 : n = 25 * 100) : Nat.totient n = 1000 ∧ (Nat.divisors n).card = 15 ∧ ∑ d ∈ Nat.divisors n, d = 5467 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>phi=1,000, tau=15, sigma=5,467<|/A|><|endoftext|>
```

### 5.2 T-V2: v₂(bᵉ − 1) with the parity gate (16.17 and 23.6)

```text
Odd b ∧ Even e ∧ padicValNat 2 (b ^ e - 1) = ?v      (e even: lane p2_lte)
Odd b ∧ Odd e ∧ padicValNat 2 (b ^ e - 1) = ?v       (e odd: the beside-stage of p2_odd_exponent_invalid)
proof: decide +kernel
```

The gate conjuncts come first (STYLE A.2 S-4): the question's `base` and
`exponent` fix them, and the value follows. `b ^ e - 1` is never 0 here
(`b ≥ 3`), so the statement is not about a junk value. The prime `2` is the
question's `prime=2`, a slot of the template, not a lane constant. `padicValNat`
needs `decide +kernel`; `norm_num` leaves `padicValNat 2 8 = 3` unsolved
(pilot probe). The uniqueness proof reads the third conjunct.

```lane
stage: 16.17
lane: p2_lte
tool: lean
kind: value
type: int
hole-type: ℕ
op: len(n) == 4 => p2_lte_valuation(n2, n3, n4)
op: p2_lte_valuation(n1, n2, n3)
```

```record
stage: 16.17
lane: p2_lte
seed: 2
source: sampler
tool: lean
kind: value
tokens: 77
---
Test whether the LTE branch is valid before computing prime=2, base=3, exponent=2.
<|tool|>lean
import Mathlib
theorem t : Odd 3 ∧ Even 2 ∧ padicValNat 2 (3 ^ 2 - 1) = 3 := by
  decide +kernel
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 16.17
lane: p2_lte
seed: 72
source: sampler
tool: lean
kind: value
tokens: 89
---
Decide whether the p-adic branch is legal, then finish prime=2, base=25, exponent=100.
<|tool|>lean
import Mathlib
theorem t : Odd 25 ∧ Even 100 ∧ padicValNat 2 (25 ^ 100 - 1) = 5 := by
  decide +kernel
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```lane
stage: 23.6
lane: p2_lte
tool: lean
kind: value
type: int
hole-type: ℕ
op: len(n) == 4 => p2_lte_valuation(n2, n3, n4)
op: p2_lte_valuation(n1, n2, n3)
```

```record
stage: 23.6
lane: p2_lte
seed: 72
source: sampler
tool: lean
kind: value
tokens: 89
---
Decide whether the p-adic branch is legal, then finish prime=2, base=25, exponent=100.
<|tool|>lean
import Mathlib
theorem t : Odd 25 ∧ Even 100 ∧ padicValNat 2 (25 ^ 100 - 1) = 5 := by
  decide +kernel
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

The beside records below carry the corrected question of §8 B-A3 and B-A4 on
the draw of seed 11 (the old question is "Compute or reject the finite
valuation request prime=2, base=25, exponent=9.", DSL answer `LTE invalid`).
v₂(25⁹ − 1) = v₂(24) = 3 because the exponent is odd.

**Template group (REVIEW-1 M-9, ruling P2 pending).** `p2_odd_exponent_invalid`
shares all 8 of its question templates with `p2_lte`. In the DSL channel 94 of
the 203 draws on those templates (46%) are odd exponents; in the Lean channel
there are none, because this lane has no admissible record. So a Lean phrase
on those templates predicts "the exponent is even, skip the parity gate". This
is the one real M-9 gap in this file (NONE-LANES-1 §4.2). This file does not
change a tool choice for it: STYLE.md §6.1 leaves the decision to the maintainer
(options A, B, B'). The sibling of §8 B-A3 removes the gap in the sibling
stage, because there every exponent has a value record.

```lane
stage: 16.17
lane: p2_odd_exponent_invalid
tool: lean
kind: value
type: int
hole-type: ℕ
op: p2_odd_exponent_valuation(n1, n2, n3)
```

```record
stage: 16.17
lane: p2_odd_exponent_invalid
seed: 11
source: beside
tool: lean
kind: value
note: §8 B-A3: the sibling asks for v_2(b^e-1) at every exponent parity, and the question writes that expression (§8 B-A4)
tokens: 86
---
Compute the finite valuation v_2(25^9-1) for prime=2, base=25, exponent=9.
<|tool|>lean
import Mathlib
theorem t : Odd 25 ∧ Odd 9 ∧ padicValNat 2 (25 ^ 9 - 1) = 3 := by
  decide +kernel
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```lane
stage: 23.6
lane: p2_odd_exponent_invalid
tool: lean
kind: value
type: int
hole-type: ℕ
op: p2_odd_exponent_valuation(n1, n2, n3)
```

```record
stage: 23.6
lane: p2_odd_exponent_invalid
seed: 11
source: beside
tool: lean
kind: value
note: §8 B-A3: the sibling asks for v_2(b^e-1) at every exponent parity, and the question writes that expression (§8 B-A4)
tokens: 86
---
Compute the finite valuation v_2(25^9-1) for prime=2, base=25, exponent=9.
<|tool|>lean
import Mathlib
theorem t : Odd 25 ∧ Odd 9 ∧ padicValNat 2 (25 ^ 9 - 1) = 3 := by
  decide +kernel
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

### 5.3 T-LTE: the odd-prime LTE branch (16.17 and 23.6 `lte_invalid`, beside)

```text
Nat.Prime p ∧ Odd p ∧ p ∣ b - 1 ∧ ¬ p ∣ b ∧ e ≠ 0          (label: LTE applies)
¬ (Nat.Prime p ∧ Odd p ∧ p ∣ b - 1 ∧ ¬ p ∣ b ∧ e ≠ 0)      (label: LTE invalid)
proof: decide +kernel
```

The question asks whether the `p ∣ a − 1` branch of the lifting-the-exponent
lemma applies. The statement is that branch's hypotheses as Mathlib's
`padicValNat.pow_sub_pow` takes them for `x = b`, `y = 1`: `p` an odd prime,
`p ∣ b − 1`, `p ∤ b`, and `e ≠ 0`. So every given (prime, base, exponent) is
in the statement, and the verdict is its truth. v1 said that no statement
exists for the applies outcome; NONE-LANES-1 §3.2 showed the blocker is the
label, not Lean. Its warning holds here too: the formula-value form
(`padicValNat p (b ^ e - 1) = padicValNat p (b - 1) + padicValNat p e`) is not
the verdict; it still holds numerically on 33 of 97 invalid draws (A3's count, NONE-LANES-1 §3.2).

**Labels (maintainer ruling P3, 2026-09-26, option a).** The sibling is a verdict
lane with the two labels `LTE applies` and `LTE invalid` (STYLE.md §0, §6.3).
The old DSL label `odd-prime branch invalid` is not a sibling label. The old
lane draws only the invalid outcome (97 of 97), so the applies exemplar is
seed 5 with the base changed from 10 to 8 (STYLE.md §6.3: the sibling
requirement is about the instance distribution). The invalid exemplar is
seed 16 on its own numbers (`5 ∤ 10 − 1`), with the sibling's label. The
table is `P` and `¬ P`, and the statements carry no hypothesis, so each
record's own proof refutes the other label and no `witness:` is needed.

```lane
stage: 16.17
lane: lte_invalid
tool: lean
kind: verdict
type: LTE applies => label
type: LTE invalid => label
op: lte_odd_branch(n2, n3, n4)
```

```record
stage: 16.17
lane: lte_invalid
seed: 5
source: beside
tool: lean
kind: verdict
note: §8 B-A2: base changed from 10 to 8 so that 7 ∣ 8 − 1, because the old lane never draws the branch-applies outcome; labels LTE applies / LTE invalid by ruling P3
tokens: 96
---
Audit whether the $p\mid a-1$ LTE branch applies to prime=7, base=8, exponent=2.
<|tool|>lean
import Mathlib
theorem t : Nat.Prime 7 ∧ Odd 7 ∧ 7 ∣ 8 - 1 ∧ ¬ 7 ∣ 8 ∧ 2 ≠ 0 := by
  decide +kernel
<|/tool|>
<|A|>LTE applies<|/A|><|endoftext|>
```

```record
stage: 16.17
lane: lte_invalid
seed: 16
source: beside
tool: lean
kind: verdict
note: §8 B-A2: the sibling's invalid label is LTE invalid (ruling P3); the instance is the draw's own (5 does not divide 10 − 1)
tokens: 106
---
Audit whether the $p\mid a-1$ LTE branch applies to prime=5, base=10, exponent=10.
<|tool|>lean
import Mathlib
theorem t : ¬ (Nat.Prime 5 ∧ Odd 5 ∧ 5 ∣ 10 - 1 ∧ ¬ 5 ∣ 10 ∧ 10 ≠ 0) := by
  decide +kernel
<|/tool|>
<|A|>LTE invalid<|/A|><|endoftext|>
```

```lane
stage: 23.6
lane: lte_invalid
tool: lean
kind: verdict
type: LTE applies => label
type: LTE invalid => label
op: lte_odd_branch(n2, n3, n4)
```

```record
stage: 23.6
lane: lte_invalid
seed: 5
source: beside
tool: lean
kind: verdict
note: §8 B-A2: base changed from 10 to 8 so that 7 ∣ 8 − 1, because the old lane never draws the branch-applies outcome; labels LTE applies / LTE invalid by ruling P3
tokens: 96
---
Audit whether the $p\mid a-1$ LTE branch applies to prime=7, base=8, exponent=2.
<|tool|>lean
import Mathlib
theorem t : Nat.Prime 7 ∧ Odd 7 ∧ 7 ∣ 8 - 1 ∧ ¬ 7 ∣ 8 ∧ 2 ≠ 0 := by
  decide +kernel
<|/tool|>
<|A|>LTE applies<|/A|><|endoftext|>
```

### 5.4 T-ZERO: the valuation of 0 (16.17 and 23.6 `zero_reject`, beside)

```text
emultiplicity p (v : ℕ) = ?k        (?k = ⊤ at v = 0, label undefined; a natural number otherwise)
proof: exact emultiplicity_zero p          (v = 0)
       exact emultiplicity_eq_coe.2 ⟨by decide +kernel, by decide +kernel⟩   (v ≠ 0)
```

v1 said the only value-bearing Lean form is Mathlib's junk value
`padicValNat p 0 = 0`. That is false (NONE-LANES-1 §3.2): `emultiplicity` is
the valuation with values in `ℕ∞`, and `emultiplicity p 0 = ⊤` is its real
value at 0, not a junk value. `⊤` sits in pinning position 1 (`e = v`, `e`
closed). Avoid `multiplicity p 0`: its junk value is 1.

v2.1 makes this the value lane that §8 B-A6 asked for (STYLE.md v2.1 item 1:
the linter reads `⊤` as ∞, and `read: undefined => oo` maps the guess
`undefined` onto it). v2 wrote it as a one-label verdict lane only because the
linter could not read `⊤`. The sibling mixes zero and nonzero values, so the
lane has two exemplars: the zero outcome (seed 1, `v_5(0)`, guess
`undefined`) and a finite one (seed 3 with the value changed from 0 to 200,
`v_5(200) = 2`). The two proof texts differ, and the question's value decides
which: `value=0` is written in the question. v2.2 states this in the block:
the two surfaces have the same signature template, and the bind line
`n[1] == 0` (the question's value is 0) selects surface 1, whose proof line is
`emultiplicity_zero`; every other question selects surface 2. The typing is
`type: expr`, because the value is ∞ or a natural number (`int` does not read
∞). The exemplar questions write the
valuation they ask for (§8 B-A6, the zero-lane form of B-A4), and drop nothing
else.

```lane
stage: 16.17
lane: zero_reject
tool: lean
kind: value
type: expr
read: undefined => oo
hole-type: ℕ∞
op: multiplicity(n1, n2)
```

```record
stage: 16.17
lane: zero_reject
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-A6: the sibling writes the valuation it asks for, v_5(0), and mixes zero and nonzero values
tokens: 71
---
Compute or reject the finite valuation v_5(0) for prime=5, value=0.
<|tool|>lean
import Mathlib
theorem t : emultiplicity 5 (0 : ℕ) = ⊤ := by
  exact emultiplicity_zero 5
<|/tool|>
<|A|>undefined<|/A|><|endoftext|>
```

```record
stage: 16.17
lane: zero_reject
seed: 3
source: beside
tool: lean
kind: value
note: §8 B-A6: value changed from 0 to 200, because the old lane draws only value=0 and the sibling mixes zero and nonzero values
tokens: 92
---
Compute or reject the finite valuation v_5(200) for prime=5, value=200.
<|tool|>lean
import Mathlib
theorem t : emultiplicity 5 (200 : ℕ) = 2 := by
  exact emultiplicity_eq_coe.2 ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```lane
stage: 23.6
lane: zero_reject
tool: lean
kind: value
type: expr
read: undefined => oo
hole-type: ℕ∞
op: multiplicity(n1, n2)
```

```record
stage: 23.6
lane: zero_reject
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-A6: the sibling writes the valuation it asks for, v_5(0), and mixes zero and nonzero values
tokens: 71
---
Compute or reject the finite valuation v_5(0) for prime=5, value=0.
<|tool|>lean
import Mathlib
theorem t : emultiplicity 5 (0 : ℕ) = ⊤ := by
  exact emultiplicity_zero 5
<|/tool|>
<|A|>undefined<|/A|><|endoftext|>
```

### 5.5 `n_equals_one`: folded into `phi_tau_sigma`

Every template states `n=1`, and the answer is `phi=1, tau=1, sigma=1` in all
100 draws, so a record of this lane teaches a copy. Its 6 templates are
exactly `phi_tau_sigma`'s (§1), so `n = 1` is one more value of that lane's
question shape, and T-MF states it unchanged (NONE-LANES-1 §3.2 checked the
template at `n = 1`). The row is `fold into phi_tau_sigma` (STYLE.md §6.3,
§8 B-A1). Until the fold, the template group mixes a `none` lane with a Lean
lane (M-9, ruling P2 pending): a Lean question on those 6 templates never has
`n = 1`. The old DSL trace also needs an `n = 1` line in the
`phi_tau_sigma` shape (NONE-LANES-1 §3.2).

## 6. Contract check

- **T-MF.** One statement for the three record lanes, up to `N`: a number
  written in place (`phi_tau_sigma`), or a product bound once as `n` (the
  two product lanes). The question gives `n` or the pair `a, b`, so it fixes
  the shape; the template transcribes it (STYLE A.2 S-6). φ, τ and σ are independent functions of `n`.
  No hidden choice.
- **T-V2.** The gate conjunct (`Even e` or `Odd e`) is fixed by the question's
  exponent. The value is `v₂(b^e − 1)`. Every p2_lte question of the 8
  templates asks about the valuation of `b^e − 1` without writing that
  expression (§8 B-A4); the lane uses it in all 109 draws, so the target is
  unique, but the question does not state it.
- **T-LTE.** The statement is the branch's hypothesis list in Mathlib's order,
  and the verdict (`LTE applies` or `LTE invalid`, ruling P3) is its truth;
  the question's three numbers fill it. The
  verdict token `¬ (` comes first on the invalid outcome. That is the `P` /
  `¬ P` table of STYLE.md §5.3, the same shape as T-SQE in
  theorem-families.md.
- **The DSL "undefined" and Mathlib.** A model that writes
  `padicValNat 5 0 = 0` proves a true Lean statement whose value contradicts
  the DSL answer. T-ZERO uses `emultiplicity`, whose value at 0 is `⊤`, so
  the statement and the answer agree. The zero and nonzero outcomes have two
  proof texts; the question's `value=` decides which, so it is not a hidden
  choice.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies unchanged. v1 asked the
production bank to leave out "Prove it with the lifting-the-exponent lemma in
Lean." and "Use multiplicativity in Lean." (they name a method the body does
not use); the production bank has neither.

## 8. Beside-stage requirements

Old stages are never edited (R1). Each row is a requirement on the corrected
sibling stage.

| id | lanes | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|---|
| B-A1 | 16.12, 23.4 `n_equals_one` | No lane whose only instance is `n = 1`: `n = 1` is drawn as one value of the `phi_tau_sigma` pool, in its wording, and the DSL trace gets an `n = 1` line in the `phi_tau_sigma` shape. | 100/100 draws answer `phi=1, tau=1, sigma=1`; its 6 templates are exactly `phi_tau_sigma`'s | **blocks**: status `none`, fold into `phi_tau_sigma` |
| B-A2 | 16.17, 23.6 `lte_invalid` | The lane draws instances of both outcomes, `p ∣ b − 1` (with `p ∤ b`) and not, so the answer is a function of the data. The two labels are `LTE applies` and `LTE invalid` (maintainer ruling P3, option a). The template "Decide the branch legality, not the finite valuation" stays, since the answer is a verdict. | 97/97 `odd-prime branch invalid`; every draw has `p ∤ b − 1` (NONE-LANES-1 §3.2) | **blocks**: status `beside` (§5.3) |
| B-A3 | 16.17, 23.6 `p2_odd_exponent_invalid` | The question asks for `v_2(b^e-1)` for odd and even exponents alike, and the answer is the value (for odd `e` it is `v₂(b − 1)`). | 94/94 answer `LTE invalid`. Seed 11 asks "Compute or reject the finite valuation request prime=2, base=25, exponent=9." The valuation is finite: `v₂(25⁹ − 1) = v₂(24) = 3`. The verdict is about the even-exponent formula, not the request | **blocks**: status `beside` (§5.2) |
| B-A4 | 16.17, 23.6 `p2_lte` (and B-A3's sibling) | The question writes the expression whose valuation it asks for, `v_2(b^e-1)`. | Seed 6: "Check the p-adic edge case for prime=2, base=9, exponent=6." → `4`. The lane answers `v₂(b^e − 1)` in all 109 draws, so the convention is fixed but unstated | does not block |
| B-A5 | 23.4, 23.6 | A band-23 stage has content that its band-16 parent does not; a 5-line subclass that overrides only `stage` is a duplicate. | `theorem_families.py:1327+`; draws byte-identical for seeds 1-3 | does not block |
| B-A6 | 16.17, 23.6 `zero_reject` | The lane draws zero and nonzero values, so `undefined` is one outcome among finite valuations. The question writes the valuation it asks for (`v_5(0)`, the zero-lane form of B-A4), and drops the template "Handle the zero or p=2 exception …", which names the case. The tool statement is `emultiplicity p (v : ℕ) = ⊤` at zero and `= k` otherwise, a value lane (`hole-type: ℕ∞`, `read: undefined => oo`; the comparator reads `⊤` since STYLE.md v2.1). | 100/100 `undefined`, p ∈ {2, 3, 5}. `emultiplicity 5 (0 : ℕ) = ⊤` and `emultiplicity 5 (200 : ℕ) = 2` both kernel-check (NONE-LANES-1 §3.2; both are exemplars in §5.4, checked by the linter) | **blocks**: status `beside` (§5.4) |

## 9. Conventions

The pilot's conventions S-9, S-10 and V-4 are resolved in
[STYLE.md Appendix A.2](../STYLE.md#a2-lean-bands-9-30): S-9 is amended to
qualified names (`Nat.totient n`, never `φ n`), S-10 and V-4 are adopted.
Family-specific, beyond STYLE.md:

- **The divisor-sum variable is `d`.** `∑ d ∈ Nat.divisors n, d`. Reason: the
  sum is over divisors, and `d` is the standard name; STYLE's fallback names
  (`n m k`) collide with the bound `n`. Rejected: `∑ k ∈ …`.
- **A single number is written in place; a product is bound once as `n`**
  (v2.1, STYLE.md §4.3 and §5.2). A numeral is never bound: `Nat.totient 25`,
  three times. A product (`25*36`, `gcd(25,36)`, `a=25, b=36`) is an
  expression used three times, so it is `(n : ℕ) (h1 : n = a * b)` with
  `subst h1`. Reason: the question's factors are the givens; multiplying
  them out is a hidden computation (STYLE A.2 S-6), and the bound product is
  4 tokens shorter than `(49 * 100)` written three times. Rejected: `900`;
  v1's inline `(25 * 36)` three times; v2's `(n : ℕ) (h1 : n = 25)` for a
  single number (15 tokens longer).
- **The parity gate uses `Odd e` in the slot of `Even e`** for the odd-exponent
  beside records. Reason: one template, whose gate token is read from the
  question's exponent. Rejected: dropping the gate for odd `e` (two shapes).
- **A valuation of 0 is `emultiplicity`, never `padicValNat` or
  `multiplicity`.** Reason: both of those return a junk value at 0 (0 and 1).

## 10. Open questions for the maintainer

None open in this file. Resolved in v2.1: ruling P3 fixed the `lte_invalid`
labels (§5.3); the linter reads `⊤` (STYLE.md v2.1 item 1), so `zero_reject`
is a value lane (§5.4); the numeral clause of STYLE.md §4.3 answers the
binding cost this file reported for T-MF (§5.1).

## 11. Not verified

- No `compile()` exists; the bodies are built by a scratch script from the
  question's numbers, not by the Spec 02 compiler.
- The beside records are designs for sibling stages that do not exist. The
  `lte_invalid` applies exemplar changes the base (10 → 8); the
  `zero_reject` finite exemplar changes the value (0 → 200). Each is checked
  by the linter, not emitted by a generator.
- The v2 probes (§5) cover every distinct admitted body of the record lanes in
  seeds 1-400 at difficulty 1.0. Seeds above 400 and other difficulties are
  not probed.
- The template-group counts (6 and 8 shared templates) are from a template
  scan with numbers masked, over seeds 1-400.
- Lint (W2C, 2026-09-26): `lint_records.py --jobs 2` over the four band
  16-23 files together prints `SUMMARY PASS`, exit 0: 66 admissible records
  (66 pass), 49 beside exemplars (49 pass), 6 controls (6 pass), 0
  violations; L77 passes. Lean ran on the 3070; no `--no-lean` run is counted.
