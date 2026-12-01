# Trace family: number_theory.zero_term_square

Status: new half-drop sibling family (STYLE.md v2.2, 2026-09-27); the lint result is in §11.

Lean op lanes (Spec 03 T-608, W-L2, 2026-10-05): every Lean lane block below states `op:` lines (`tool_records/ops/lean_numtheory.py`), the `beside` lanes too (their records are design exemplars; the lint checks each one against its op lane). Each op reads its numbers from the question (`nN`, the template's `#k = sN` slots, one op line per bind line) and writes the template's statement and proof; for every admitted draw of seeds 1-400 the body, the theorems checked beside `t` and the answer marks are the template lane's, except F-9 (lean-recipes.md): the proof no longer restates `h1` in a `have`; the `intro` names the membership's meaning (`intro (h1 : x ^ 2 + 0 ^ 2 = N)`). A verdict op decides the outcome from the question's numbers and refuses a guess that names another; a value op refuses a guess the numbers do not give. A proof quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: HD-A. Date: 2026-09-27.

This family is the half-drop sibling of 16.15 `zero_construct` (maintainer ruling
2026-09-27; the old stage is not edited, ruling R1). The old lane had two
defects. Three of its four templates did not say which term is zero ("Find a
zero-term square-sum witness for 100.", "Represent square n=4 as a sum of two
squares with one zero term.", "Check the boundary square-sum representation
for n=100."), so one question had two traces, `(10, 0)` and `(0, 10)`; the
lane's `exclude:` predicate dropped those 85 of 126 draws
([diophantine.md §8 B-E2](diophantine.md#8-beside-stage-requirements), lint
L66, REVIEW-2 M-14). And n was one of five squares (0, 1, 4, 9, 100), so the
one clean template had five instances. The sibling states the domain and names
the zero term in every template, draws the zero term (x or y) and the verdict
(n a square or not) half and half, and draws n = r² or a non-square strictly
between r² and (r + 1)², r from 1 to 300, so the size of n says nothing about
the verdict. The mathematics is the parent's: with one term zero,
x² + y² = n is solvable in naturals exactly when n is a square, and then the
other term is √n. The all-pairs question of 16.15 `construct` is 16.24's; this
family keeps the one-zero-term question. No admission predicate drops a draw.

## 1. Substages covered

| id | name | generator | beside_of | lanes |
|---|---|---|---|---|
| 16.25 | One Zero Term: Square or Not | `zero_term_square_16_25` (`generators/beside_siblings/halfdrop_hd_a.py`) | 16.15 | `zero_term_square` |

```coverage
module: beside_siblings/halfdrop_hd_a.py
stages: 16.25
stage | lane | tool | status | note
16.25 | zero_term_square | lean | record | find-all set form over the non-zero term (STYLE.md §5.6), `= {r}` or `= ∅`; two surfaces, `y=0` and `x=0`; no admission predicate
16.25 | zero_term_square | python | record | dual lane (W-B3 pass 3, 2026-10-08; the API map's integer square root): `zero_term_square_x` / `_y`, `(r, 0)` or `(0, r)` when r = isqrt(n) squares back to n (or `sympy.integer_nthroot(n, 2)` is exact), else `no solution`; 400 draws, modal `no solution` 46.5%
```

## 2. Tool

`lean` (band 16 is in 9-30, STYLE.md §6.1). The statement is the solution
set of the question's equation with the named term set to 0. Both verdicts
are values of one hole type `Set ℕ` (STYLE.md §5.6 "all solutions": the
empty set is a value, not a label), so one statement shape serves every draw
and the uniqueness theorem is `h.symm.trans t`.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 16.25 --seeds 1 2`,
SmolLM2 token counts as printed.

```text
===== seed 1  tokens 203  answer 'no solution'
Is x^2+y^2=17,222 solvable in natural numbers with y=0? Answer (x, y), or no solution.
<|S|>
<|0|> given: x²+y²=17,222, y=0, x,y∈ℕ
<|1|> goal: x∈ℕ: x²+0²=17,222
<|2|> route: two_squares
<|3|> sub: y=0 → x²=17,222−0²=17,222
<|4|> eval: ⌊√17,222⌋=131
<|5|> check: 131²=17,161<17,222<17,424=(131+1)² → no square ✓
<|6|> answer: no solution
<|/S|>
<|A|>
no solution
<|/A|>
```

```text
===== seed 2  tokens 188  answer '(0, 87)'
In x^2+y^2=7,569, set x=0. Which natural number y solves it? Answer (x, y), or no solution.
<|S|>
<|0|> given: x²+y²=7,569, x=0, x,y∈ℕ
<|1|> goal: y∈ℕ: 0²+y²=7,569
<|2|> route: two_squares
<|3|> sub: x=0 → y²=7,569−0²=7,569
<|4|> eval: ⌊√7,569⌋=87
<|5|> check: 87²=7,569 ✓ → y=87
<|6|> answer: (0, 87)
<|/S|>
<|A|>
(0, 87)
<|/A|>
```

## 4. Instance and IR

- `n : ℕ`, `z ∈ {x, y}` the zero term; `r := ⌊√n⌋`.
- `ans := (r, 0)` or `(0, r)` when `r² = n`, else `no solution`.
- `answer_type`: a pair or the empty-set label; comparator `type: set` with
  `read:` lines that map `(r, 0)` and `(0, r)` to `{r}` and `no solution` to
  `∅` (STYLE.md §7, several `read:` lines).
- `cert_payload` carries `n` and `zero`; the oracle
  (`certification/oracles/beside_families_hd_a.py`) scans x from 0 while
  x² ≤ n.

## 5. Tool records

The proof bounds the non-zero term from both sides by `nlinarith` against
the stated equation: `x ≤ ⌊√n⌋` and `⌊√(n − 1)⌋ + 1 ≤ x`. When n is a square
the two bounds meet at √n, and when it is not they cross, so `omega` closes
both outcomes after `simp` unfolds the membership. One proof text per surface
serves both verdicts. Largest admitted record of seeds 1-400: seed 49, 181 tokens.

```lane
stage: 16.25
lane: zero_term_square
tool: lean
kind: value
type: set
read: no solution => set()
read: ($0, 0) => {$0}
read: (0, $0) => {$0}
hole-type: Set ℕ
op: search('y=0', q) => zero_term_square_x(n3)
op: zero_term_square_y(n3)
```

```record
stage: 16.25
lane: zero_term_square
seed: 2
source: sampler
tool: lean
kind: value
tokens: 172
---
In x^2+y^2=7,569, set x=0. Which natural number y solves it? Answer (x, y), or no solution.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : {y : ℕ | 0 ^ 2 + y ^ 2 = 7569} = {87} := by
  ext y
  constructor
  · intro (h1 : 0 ^ 2 + y ^ 2 = 7569)
    have h2 : y ≤ 87 := by nlinarith
    have h3 : 87 ≤ y := by nlinarith
    simp
    omega
  · intro h4
    simp_all
<|/tool|>
<|A|>(0, 87)<|/A|><|endoftext|>
```

```record
stage: 16.25
lane: zero_term_square
seed: 3
source: sampler
tool: lean
kind: value
tokens: 167
---
Is x^2+y^2=36,410 solvable in natural numbers with y=0? Answer (x, y), or no solution.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : {x : ℕ | x ^ 2 + 0 ^ 2 = 36410} = ∅ := by
  ext x
  constructor
  · intro (h1 : x ^ 2 + 0 ^ 2 = 36410)
    have h2 : x ≤ 190 := by nlinarith
    have h3 : 191 ≤ x := by nlinarith
    simp
    omega
  · intro h4
    simp_all
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.25
lane: zero_term_square
seed: 7
source: sampler
tool: lean
kind: value
tokens: 163
---
Find natural numbers x and y with x^2+y^2=630 and x=0. Answer (x, y), or no solution if there are none.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : {y : ℕ | 0 ^ 2 + y ^ 2 = 630} = ∅ := by
  ext y
  constructor
  · intro (h1 : 0 ^ 2 + y ^ 2 = 630)
    have h2 : y ≤ 25 := by nlinarith
    have h3 : 26 ≤ y := by nlinarith
    simp
    omega
  · intro h4
    simp_all
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.25
lane: zero_term_square
seed: 20
source: sampler
tool: lean
kind: value
tokens: 178
---
Solve x^2+y^2=28,224 in natural numbers x, y with y=0; give (x, y) or no solution.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : {x : ℕ | x ^ 2 + 0 ^ 2 = 28224} = {168} := by
  ext x
  constructor
  · intro (h1 : x ^ 2 + 0 ^ 2 = 28224)
    have h2 : x ≤ 168 := by nlinarith
    have h3 : 168 ≤ x := by nlinarith
    simp
    omega
  · intro h4
    simp_all
<|/tool|>
<|A|>(168, 0)<|/A|><|endoftext|>
```

```record
stage: 16.25
lane: zero_term_square
seed: 49
source: sampler
tool: lean
kind: value
tokens: 181
---
Find natural numbers x and y with x^2+y^2=27,556 and y=0. Answer (x, y), or no solution if there are none.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : {x : ℕ | x ^ 2 + 0 ^ 2 = 27556} = {166} := by
  ext x
  constructor
  · intro (h1 : x ^ 2 + 0 ^ 2 = 27556)
    have h2 : x ≤ 166 := by nlinarith
    have h3 : 166 ≤ x := by nlinarith
    simp
    omega
  · intro h4
    simp_all
<|/tool|>
<|A|>(166, 0)<|/A|><|endoftext|>
```

W-B3 pass 3 (2026-10-08) makes the lane dual (T-012). The Python ops
`zero_term_square_x(n)` and `zero_term_square_y(n)` (ops/numtheory.py) bind
the integer square root once and print the pair the question asks for, or
the label: `r = math.isqrt(n)` with `(r, 0) if r ** 2 == n else 'no
solution'`, or `r, exact = sympy.integer_nthroot(n, 2)` with `(r, 0) if exact
else 'no solution'`. The pair is the DSL answer itself, so the block reads
no value: `type: tuple`, and `no solution` is a label.

```lane
stage: 16.25
lane: zero_term_square
tool: python
type: tuple
type: no solution => label
op: search('y=0', q) => zero_term_square_x(n3)
op: zero_term_square_y(n3)
```

```record
stage: 16.25
lane: zero_term_square
seed: 1
source: sampler
tool: python
kind: value
tokens: 93
---
Is x^2+y^2=17,222 solvable in natural numbers with y=0? Answer (x, y), or no solution.
Use Python.
<|tool|>python
import math
r = math.isqrt(17222)
print((r, 0) if r ** 2 == 17222 else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.25
lane: zero_term_square
seed: 10
source: sampler
tool: python
kind: value
tokens: 98
---
Is x^2+y^2=11,236 solvable in natural numbers with y=0? Answer (x, y), or no solution.
Use Python.
<|tool|>python
import sympy
r, exact = sympy.integer_nthroot(11236, 2)
print((r, 0) if exact else 'no solution')
<|/tool|>
<|A|>(106, 0)<|/A|><|endoftext|>
```

```record
stage: 16.25
lane: zero_term_square
seed: 27
source: sampler
tool: python
kind: value
tokens: 97
---
Find natural numbers x and y with x^2+y^2=10,220 and x=0. Answer (x, y), or no solution if there are none.
Use Python.
<|tool|>python
import math
r = math.isqrt(10220)
print((0, r) if r ** 2 == 10220 else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.25
lane: zero_term_square
seed: 36
source: sampler
tool: python
kind: value
tokens: 103
---
Find natural numbers x and y with x^2+y^2=21,316 and y=0. Answer (x, y), or no solution if there are none.
Use Python.
<|tool|>python
import sympy
r, exact = sympy.integer_nthroot(21316, 2)
print((r, 0) if exact else 'no solution')
<|/tool|>
<|A|>(146, 0)<|/A|><|endoftext|>
```

## 6. Contract check

Every template writes the equation `x^2+y^2=n` first, states that x and y are
natural numbers, names the zero term (`y=0` or `x=0`), and names both answer
forms (`(x, y)` or `no solution`). So the question fixes the trace: substitute
the named zero, take ⌊√n⌋, and compare its square with n. The verdict is
computed, not worded: both verdicts draw from the same four templates, and a
non-square n lies between the same squares a square n is drawn from. The
answer `(r, 0)` is never printed in the question (the tests check it on all
400 draws).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

This family is itself the sibling of diophantine.md §8 B-E2 for 16.15
`zero_construct`. It has no defect that needs a further sibling.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|

## 9. Conventions

- `0 ^ 2` stays in the statement: it is the question's own term with the named
  zero substituted, and it grounds the question's `0` (L31).

## 10. Open questions for the maintainer

None.

## 11. Not verified

Lint (HD-A, 2026-09-27, STYLE v2.2 linter, Lean on the 3070): `lint_records.py --jobs 2` over the four HD-A sibling files (band-15-combinatorics/regular-graph-handshake.md, band-16-23-number-theory/zero-term-square.md, band-32-linear-algebra/inverse-or-singular.md, band-24-27-proof-machinery/halfdrop-siblings-hd-a.md) printed `SUMMARY PASS (v2 rules): admissible records 28 (28 pass, 0 fail; python 0/0, lean 28/28)`, violations 0, exit 0. The L86 probes kernel-checked one emitted record per (outcome, bind line, question template) that no exemplar covers (50 in the run).

With theorem-families.md, arithmetic-functions.md, diophantine.md and recognition-descent-assembly.md in the same run (the parent lane now `beside`): `SUMMARY PASS`, admissible records 70 (lean 70/70), beside exemplars 53/53, controls 6/6, violations 0, exit 0.

Admission: `admission admit --bands 15-32 --stages 15.20,16.25,32.14,25.21,25.22 --seeds 1-400 --tools lean --workers 2 --lean-jobs 2`: 2,000 draws, 2,000 admitted, 0 rejects, exemplars 28 match; 16.25: `zero_term_square` 400/400 admitted, drop share 0%.

Gates (`sibling_gates.py 16.25 --seeds 400`): 373 distinct instances, 189 distinct answers, modal answer 46.5% (`no solution`, the verdict half by design), a numeric answer in the question 0/214, the label `no solution` in the question 186/186 (every template names both answer forms), collisions 0 and 0, one op sequence per (template, branch), DSL record at most 209 SmolLM2 and 208 StarCoder2 tokens (also over seeds 1-4000).

Tests: `pytest tests/generators/test_halfdrop_siblings_hd_a.py` 46 passed; seven mutations of the generator and oracle (scratch copy) were each caught by a failing test.

Not verified:

- The two `nlinarith` bounds were kernel-checked on the 400 admitted draws (n up to 90,600); larger n were not tried.
- The review-only rules of STYLE.md §10 (shortest faithful form) are not machine-checked.
- Learnability: no model was trained on this stage; the gates measure the data, not what a model learns from it.
- The stage is not in any schedule (configs/curriculum/*); `tests/curriculum/test_schedule_compose.py` and `tests/training/test_hydra_stage1_runtime.py` fail until the orchestrator wires the new-data schedule.
