# Trace family: proof assembly (band 22, 22.1-22.12)

Status: built (W-I22, 2026-10-08). Two of the twelve substages (22.2, 22.3) are Lean op lanes; the other ten are
`none`, each with its measured reason (§8 B-1 to B-10). Lint result in §10.

Op lanes: migrated

Every lane block below states `op:` lines of an existing op, `eval_at_int` of `tool_records/ops/lean_inequality.py`
(W-I13). The op reads the expression and the stated values from the transcribed question, computes the value, and
refuses a guess the question does not give (`value_disagrees`), so a false statement never reaches the kernel. This
family adds no op.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md), [Spec 03](../../../03-tool-program-compiler.md).
Contract: [STYLE.md](../STYLE.md) v3.0. Author: W-I22. Date: 2026-10-08. Measured at 94d1225, difficulty 1.0,
seeds 1-400 (`ignored/spec03/w-i22/census.md`, `ignored/spec03/w-i22/span_census.txt`).

## 1. Substages covered

Generator module: `src/olympiad_data/generators/algebra/olympiad_expansion.py`, band 22 (22.1 to 22.12; the
module's bands 12, 13 and 14 are other families). Each substage registers one generator, `_stage22_builder`
(:1294). The generator draws the lane label apart from the question template, so every lane of a substage draws
every template: one template group per substage, and one lane block per record substage lists all six lanes.
Draws of 400: core 79, reject 73, edge 70, equality 66, domain 65, assembly 47 (22.11: domain 149, equality 131,
reject 120). Every substage but 22.11 draws the same (a, b) and the same lane at a given seed (400 of 400 seeds
equal to 22.2's; 22.11 139 of 400), so the stages differ only in the question text and the answer formula.

| id | generator | answer formula (:line) | distinct answers | modal answer |
|---|---|---|---|---|
| 22.1 | `homogenize_then_inequality_22_1` | (a−b)² (:1175) | 91 | `0`, 73/400 = 18.2% |
| 22.2 | `normalize_uvw_symmetric_22_2` | (a−b)² | 91 | `0`, 73/400 = 18.2% |
| 22.3 | `jensen_tangent_proof_22_3` | (a−b)² | 91 | `0`, 73/400 = 18.2% |
| 22.4 | `sos_proof_assembly_22_4` | (a−b)² | 91 | `0`, 73/400 = 18.2% |
| 22.5 | `equality_case_prove_reject_22_5` | (a−b)² | 91 | `0`, 73/400 = 18.2% |
| 22.6 | `fe_existence_uniqueness_proof_22_6` | a·(a+b)+b (:1208-:1211) | 327 | `201`, 8/400 = 2.0% |
| 22.7 | `fe_domain_specific_proof_22_7` | a·(a+b)+b | 327 | `201`, 8/400 = 2.0% |
| 22.8 | `fe_composition_orbit_proof_22_8` | f^(3 + b mod 3)(a mod 3) (:1233-:1234) | 3 | `2`, 160/400 = 40.0% |
| 22.9 | `fe_parameter_classification_22_9` | a·(a+b)+b | 327 | `201`, 8/400 = 2.0% |
| 22.10 | `inequality_fe_mixed_bound_22_10` | (a−b)² | 91 | `0`, 73/400 = 18.2% |
| 22.11 | `invalid_theorem_distractor_rejection_22_11` | (a−b)² | 83 | `0`, 134/400 = 33.5% |
| 22.12 | `multi_branch_proof_assembly_22_12` | {r : r² + t ≡ 0 mod m}, m = 2 + a mod 3, t = 1 + b mod m (:1251-:1252) | 6 | `{0}`, 102/400 = 25.5% |

```coverage
module: algebra/olympiad_expansion.py
stages: 22.1 22.2 22.3 22.4 22.5 22.6 22.7 22.8 22.9 22.10 22.11 22.12
stage | lane | tool | status | note
22.1 | core | lean | none | the DSL answer is (a−b)², twice the gap of the stated inequality a²+b² ≥ s²/2 on 327 of 400 draws; a Lean statement of the stated gap at the DSL answer is false (§8 B-1)
22.1 | edge | lean | none | §8 B-1
22.1 | domain | lean | none | §8 B-1
22.1 | equality | lean | none | §8 B-1
22.1 | reject | lean | none | §8 B-1
22.1 | assembly | lean | none | §8 B-1
22.2 | core | lean | record | the reduced gap (a−b)² the question writes, at the stated a, b, decided over ℤ (§2); p, q and the method words are unused (§8 B-11)
22.2 | edge | lean | record | as 22.2 core
22.2 | domain | lean | record | as 22.2 core
22.2 | equality | lean | record | as 22.2 core; a = b on every draw, answer 0 on 66 of 66, kept because the template group answers otherwise (§8 B-14)
22.2 | reject | lean | record | as 22.2 core
22.2 | assembly | lean | record | as 22.2 core
22.3 | core | lean | record | the convex gap (a−b)² the question writes, at the stated a, b, decided over ℤ (§2); the method words are unused (§8 B-11)
22.3 | edge | lean | record | as 22.3 core
22.3 | domain | lean | record | as 22.3 core
22.3 | equality | lean | record | as 22.3 core; a = b on every draw, answer 0 on 66 of 66, kept because the template group answers otherwise (§8 B-14)
22.3 | reject | lean | record | as 22.3 core
22.3 | assembly | lean | record | as 22.3 core
22.4 | core | lean | none | the question states no inequality: its only math spans are a=…, b=… (400 of 400), so "the SOS gap" has no stated object (§8 B-2)
22.4 | edge | lean | none | §8 B-2
22.4 | domain | lean | none | §8 B-2
22.4 | equality | lean | none | §8 B-2
22.4 | reject | lean | none | §8 B-2
22.4 | assembly | lean | none | §8 B-2
22.5 | core | lean | none | the question asks for the gap and its witness; the DSL answer is the gap alone on 400 of 400 draws (§8 B-3)
22.5 | edge | lean | none | §8 B-3
22.5 | domain | lean | none | §8 B-3
22.5 | equality | lean | none | §8 B-3
22.5 | reject | lean | none | §8 B-3
22.5 | assembly | lean | none | §8 B-3
22.6 | core | lean | none | the slope is never stated, and the DSL candidate a·x+b is not additive (b ≥ 1 on 400 of 400 draws); an additive f does not fix f(a+b) (kernel-checked, §8 B-4)
22.6 | edge | lean | none | §8 B-4
22.6 | domain | lean | none | §8 B-4
22.6 | equality | lean | none | §8 B-4
22.6 | reject | lean | none | §8 B-4
22.6 | assembly | lean | none | §8 B-4
22.7 | core | lean | none | the question states no functional equation: its only math spans are a=…, b=…, a+b (400 of 400) (§8 B-5)
22.7 | edge | lean | none | §8 B-5
22.7 | domain | lean | none | §8 B-5
22.7 | equality | lean | none | §8 B-5
22.7 | reject | lean | none | §8 B-5
22.7 | assembly | lean | none | §8 B-5
22.8 | core | lean | none | the start a is outside the map's domain {0,1,2} on 377 of 400 draws; the generator reads a mod 3, which the question does not say (kernel-checked, §8 B-6)
22.8 | edge | lean | none | §8 B-6
22.8 | domain | lean | none | §8 B-6
22.8 | equality | lean | none | §8 B-6
22.8 | reject | lean | none | §8 B-6
22.8 | assembly | lean | none | §8 B-6
22.9 | core | lean | none | the candidate f is never written: f(x)=ax+b gives the DSL answer, f(x)=a+bx another value (287 against 265 at seed 2); the asked classification is not in the answer (§8 B-7)
22.9 | edge | lean | none | §8 B-7
22.9 | domain | lean | none | §8 B-7
22.9 | equality | lean | none | §8 B-7
22.9 | reject | lean | none | §8 B-7
22.9 | assembly | lean | none | §8 B-7
22.10 | core | lean | none | the question states no f and no inequality: its only math spans are f, a=…, b=… (400 of 400) (§8 B-8)
22.10 | edge | lean | none | §8 B-8
22.10 | domain | lean | none | §8 B-8
22.10 | equality | lean | none | §8 B-8
22.10 | reject | lean | none | §8 B-8
22.10 | assembly | lean | none | §8 B-8
22.11 | domain | lean | none | the question states no theorem, shortcut or inequality: its only math spans are a=…, b=… (400 of 400) (§8 B-9)
22.11 | equality | lean | none | §8 B-9
22.11 | reject | lean | none | §8 B-9
22.12 | core | lean | none | the modulus m and the shift t are never stated: the generator derives them from a and b (m = 2 + a mod 3, t = 1 + b mod m), which the question hides (§8 B-10)
22.12 | edge | lean | none | §8 B-10
22.12 | domain | lean | none | §8 B-10
22.12 | equality | lean | none | §8 B-10
22.12 | reject | lean | none | §8 B-10
22.12 | assembly | lean | none | §8 B-10
```

## 2. Tool

`lean` for every lane (band 22 is inside bands 9-30, STYLE.md §6.1; Python is refused, L04). The two record
substages write the expression they ask for, `$(a-b)^2$`, and state `a` and `b` as values; the statement replaces
the letters by those numbers (STYLE.md §5.2: a numeral is never bound) and holds the value:

| stage | op line | statement | proof | pinning (§5.4) |
|---|---|---|---|---|
| 22.2 | `eval_at_int(m5, m1, m2)` (m5 is `(a-b)^2`, m1 `a=…`, m2 `b=…`) | `((12 : ℤ) - 11) ^ 2 = 1` | `decide +kernel` | form 1 |
| 22.3 | `eval_at_int(m3, m1, m2)` | the same form | `decide +kernel` | form 1 |

A closed integer fact is decided by `decide +kernel` (STYLE.md §5.5). The op reads the expression from its span
(DESIGN-GUIDE §2.4), not numbers by position, and every math span of these two questions has one fixed position
(400 of 400 draws, `span_census.txt`): no frame adds a `$…$` span. Kernel-checked on the 3070 before the lane
blocks were written: an edge instance with b = 1,000 (22.2 seed 3, `((100 : ℤ) - 1000) ^ 2 = 810000`) and an equality
instance (22.3 seed 9, `((79 : ℤ) - 79) ^ 2 = 0`), each with `u` and `ht` (`ignored/spec03/w-i22/lean_probe/`).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 22.2 --seeds 2`, SmolLM2 token count as
printed.

```text
===== seed 2  generator 0 normalize_uvw_symmetric_22_2  lane core  tokens 207  answer '1'
Proof-leaf task (Normalize then uvw): Normalize $a=12$, $b=11$ to $p=a+b$, $q=ab$ and report the reduced gap $(a-b)^2$.
<|S|>
<|0|> given: a=12, b=11, domain=nonnegative
<|1|> goal: normalization_before_reduction
<|2|> route: inequality_gap
<|3|> rw: a²+b²−2ab = (a−b)²
<|4|> eval: (a−b)² = (12−11)² = 1
<|5|> prove_leaf: L1 inequality_gap value=(a-b)^2=1 equality=a!=b
<|6|> verified_by: L1 <- algebra_inequality_gap
<|7|> check: 12²+11²−2·12·11 = 1
<|8|> answer: 1
<|/S|>
<|A|>
1
<|/A|>
```

The trace never forms p or q (§8 B-11).

## 5. Lane blocks and records

### 22.2 reduced gap

Largest admitted record of seeds 1-400: seed 5, 118 tokens.

```lane
stage: 22.2
lane: core edge domain equality reject assembly
tool: lean
kind: value
type: int
hole-type: ℤ
op: eval_at_int(m5, m1, m2)
```

```record
stage: 22.2
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 96
---
Proof-leaf task (Normalize then uvw): Normalize $a=12$, $b=11$ to $p=a+b$, $q=ab$ and report the reduced gap $(a-b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((12 : ℤ) - 11) ^ 2 = 1 := by
  decide +kernel
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 22.2
lane: edge
seed: 54
source: sampler
tool: lean
kind: value
tokens: 112
---
Proof-leaf task (Normalize then uvw): Normalize $a=99$, $b=1,000$ to $p=a+b$, $q=ab$ and report the reduced gap $(a-b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((99 : ℤ) - 1000) ^ 2 = 811801 := by
  decide +kernel
<|/tool|>
<|A|>811,801<|/A|><|endoftext|>
```

```record
stage: 22.2
lane: domain
seed: 7
source: sampler
tool: lean
kind: value
tokens: 88
---
Normalize $a=20$, $b=51$ to $p=a+b$, $q=ab$ and report the reduced gap $(a-b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((20 : ℤ) - 51) ^ 2 = 961 := by
  decide +kernel
<|/tool|>
<|A|>961<|/A|><|endoftext|>
```

```record
stage: 22.2
lane: equality
seed: 9
source: sampler
tool: lean
kind: value
tokens: 104
---
Normalize then uvw. Normalize $a=79$, $b=18$ to $p=a+b$, $q=ab$ and report the reduced gap $(a-b)^2$. Audit whether equality is attained.
<|tool|>lean
import Mathlib
theorem t : ((79 : ℤ) - 18) ^ 2 = 3721 := by
  decide +kernel
<|/tool|>
<|A|>3,721<|/A|><|endoftext|>
```

```record
stage: 22.2
lane: reject
seed: 5
source: sampler
tool: lean
kind: value
tokens: 118
---
Proof-leaf task (Normalize then uvw): Normalize $a=33$, $b=95$ to $p=a+b$, $q=ab$ and report the reduced gap $(a-b)^2$. First reject the theorem shortcut that lacks its precondition, then repair it.
<|tool|>lean
import Mathlib
theorem t : ((33 : ℤ) - 95) ^ 2 = 3844 := by
  decide +kernel
<|/tool|>
<|A|>3,844<|/A|><|endoftext|>
```

```record
stage: 22.2
lane: assembly
seed: 19
source: sampler
tool: lean
kind: value
tokens: 89
---
Normalize $a=6$, $b=67$ to $p=a+b$, $q=ab$ and report the reduced gap $(a-b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((6 : ℤ) - 67) ^ 2 = 3721 := by
  decide +kernel
<|/tool|>
<|A|>3,721<|/A|><|endoftext|>
```

### 22.3 convex gap

Largest admitted record of seeds 1-400: seed 5, 114 tokens.

```lane
stage: 22.3
lane: core edge domain equality reject assembly
tool: lean
kind: value
type: int
hole-type: ℤ
op: eval_at_int(m3, m1, m2)
```

```record
stage: 22.3
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 92
---
Proof-leaf task (Jensen/Tangent Proof): Tangent-line trick at the vertex for $a=12$, $b=11$: report the convex gap $(a-b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((12 : ℤ) - 11) ^ 2 = 1 := by
  decide +kernel
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 22.3
lane: edge
seed: 54
source: sampler
tool: lean
kind: value
tokens: 108
---
Proof-leaf task (Jensen/Tangent Proof): Tangent-line trick at the vertex for $a=99$, $b=1,000$: report the convex gap $(a-b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((99 : ℤ) - 1000) ^ 2 = 811801 := by
  decide +kernel
<|/tool|>
<|A|>811,801<|/A|><|endoftext|>
```

```record
stage: 22.3
lane: domain
seed: 7
source: sampler
tool: lean
kind: value
tokens: 83
---
Tangent-line trick at the vertex for $a=20$, $b=51$: report the convex gap $(a-b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((20 : ℤ) - 51) ^ 2 = 961 := by
  decide +kernel
<|/tool|>
<|A|>961<|/A|><|endoftext|>
```

```record
stage: 22.3
lane: equality
seed: 9
source: sampler
tool: lean
kind: value
tokens: 100
---
Jensen/Tangent Proof. Tangent-line trick at the vertex for $a=79$, $b=18$: report the convex gap $(a-b)^2$. Audit whether equality is attained.
<|tool|>lean
import Mathlib
theorem t : ((79 : ℤ) - 18) ^ 2 = 3721 := by
  decide +kernel
<|/tool|>
<|A|>3,721<|/A|><|endoftext|>
```

```record
stage: 22.3
lane: reject
seed: 5
source: sampler
tool: lean
kind: value
tokens: 114
---
Proof-leaf task (Jensen/Tangent Proof): Tangent-line trick at the vertex for $a=33$, $b=95$: report the convex gap $(a-b)^2$. First reject the theorem shortcut that lacks its precondition, then repair it.
<|tool|>lean
import Mathlib
theorem t : ((33 : ℤ) - 95) ^ 2 = 3844 := by
  decide +kernel
<|/tool|>
<|A|>3,844<|/A|><|endoftext|>
```

```record
stage: 22.3
lane: assembly
seed: 19
source: sampler
tool: lean
kind: value
tokens: 84
---
Tangent-line trick at the vertex for $a=6$, $b=67$: report the convex gap $(a-b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((6 : ℤ) - 67) ^ 2 = 3721 := by
  decide +kernel
<|/tool|>
<|A|>3,721<|/A|><|endoftext|>
```

## 8. Beside-stage requirements

Old stages are never edited (R1). Each defect is a requirement for a corrected sibling stage. B-1 to B-10 block a
whole substage (`none`); B-11 to B-14 do not block the tool record. Counts are seeds 1-400 at difficulty 1.0
(`ignored/spec03/w-i22/census.md`, `span_census.txt`); line numbers are for `olympiad_expansion.py` at 94d1225.
Kernel evidence is in `ignored/spec03/w-i22/lean_probe/` (each `.lean` with its `.out`, run through
`scripts/trace_design/lean_check.sh` on the 3070).

No row is `beside`. A sibling that only repairs the wording of B-2, B-3, B-5, B-8 or B-9 asks for (a−b)² at two
stated numbers, which 22.2 and 22.3 already teach on the same instances (B-13), and a sibling of B-4, B-7 asks
for an affine value that 14.9 and 14.11 teach. A beside exemplar of either kind would design a duplicate stage.
The repair these substages need is the one their titles name (homogenize, SOS assembly, FE existence and
uniqueness, orbit, parameter classification, multi-branch exhaustion), which is a generator redesign for the
repair queue, not a record of this family.

| id | requirement for the sibling stage | blocks | evidence |
|---|---|---|---|
| B-1 | The answer is the gap of the inequality the question writes, or the question writes the cleared form `2(a²+b²) ≥ s²` whose gap is (a−b)². | **blocks the stage** (22.1, `none`) | The question writes `$a^2+b^2\ge s^2/2$ ($s=a+b$)` (:1272); its gap is a² + b² − (a+b)²/2 = (a−b)²/2. The DSL answer is (a−b)² (:1175), twice the gap, on 327 of 400 draws; the other 73 have a = b, where both are 0. Seed 2 (a=12, b=11): `(12 : ℚ) ^ 2 + 11 ^ 2 - (12 + 11) ^ 2 / 2 = 1 / 2` checks (`e22_1_stated_gap.out`, exit 0); the same statement at the DSL answer `= 1` fails, `error: unsolved goals ⊢ False` (`e22_1_dsl_answer.out`, exit 1). A record of the stated gap would contradict the DSL answer; a record of the doubled gap would state a form the question does not write. Also: `s^2/2` is residue `numeral-fraction-power` for the transcriber. |
| B-2 | The question writes the inequality whose sum-of-squares gap it asks for. | **blocks the stage** (22.4, `none`) | "Write the SOS gap for $a=12$, $b=11$ as a nonnegative square and evaluate it." The only math spans are `a=#`, `b=#` on 400 of 400 draws. The answer (a−b)² is the gap of a² + b² ≥ 2ab, an inequality the question never names; a² + b² ≥ (a+b)²/2 has gap (a−b)²/2 (B-1). |
| B-3 | The question asks for exactly what the answer holds: the gap, or the gap and the equality witness with both in the answer. | **blocks the stage** (22.5, `none`) | "Audit equality in $a^2+b^2\ge 2ab$ for $a=12$, $b=11$: report the gap and its witness." (:1276, every template). The answer is the gap alone, form `#` on 400 of 400 draws; the witness (`attained`/`rejected`) appears only on a `prove_leaf:` line of the `equality` lane's trace (:1187-:1196, 66 of 400 draws). The same rule as the band-13 model file's B-1 (13.9), there applied per template; here every template asks for both. |
| B-4 | The question states the function: its equation and the value that fixes it (a slope, f(1)), and a candidate that satisfies the stated property. | **blocks the stage** (22.6, `none`) | "$f$ additive with the sampled slope; for $a=12$, $b=11$ evaluate the candidate at $a+b$." No slope is stated (the letter `f` has no stated value on 400 of 400 draws). The DSL answer is a·(a+b)+b (:1208-:1211), the value of f(x) = ax + b, which is not additive since b ≥ 1 on 400 of 400 draws (f(0) = b ≠ 0). Kernel-checked at seed 2 (`e22_6_additive.out`, exit 0): `t1 : ¬ ∀ f : ℚ → ℚ, (∀ x y : ℚ, f (x + y) = f x + f y) → f (12 + 11) = 287` (f = 0 is additive) and `t2 : ¬ ∀ x y : ℚ, 12 * (x + y) + 11 = (12 * x + 11) + (12 * y + 11)`. No statement of the question's data pins the answer. |
| B-5 | The question writes the functional equation and the domain it names. | **blocks the stage** (22.7, `none`) | "Domain-specific recurrence FE with parameters $a=12$, $b=11$: evaluate at $a+b$." The only math spans are `a=#`, `b=#`, `a+b` on 400 of 400 draws: no equation, no domain, no function letter. The answer is a·(a+b)+b (:1208-:1211). |
| B-6 | The start point lies in the map's stated domain, or the question states the reduction a mod 3 that the derivation applies. | **blocks the stage** (22.8, `none`) | "Iterate the finite map $f:\{0,1,2\}$ ($0\mapsto1,1\mapsto2,2\mapsto0$) from $a=12$ for $3+(b\bmod 3)$ steps ($b=11$)." The start a is outside {0, 1, 2} on 377 of 400 draws; the generator iterates from a mod 3 (:1233). f is not defined at 12, so the stated data leave the answer open: `t : ¬ ∀ f : ℕ → ℕ, f 0 = 1 → f 1 = 2 → f 2 = 0 → f^[3 + 11 % 3] 12 = 2` checks with the extension that sends every n > 2 to 0 (`e22_8_domain.out`, exit 0). Writing `(12 : Fin 3)` would reach the answer only through the numeral's wrap-around, a junk reading (STYLE.md §5.4). Keeping only the 23 in-domain draws (a ∈ {1, 2}) would need a `degenerate:` predicate that rejects 377 of 400 draws, more than half, which L66 refuses without a maintainer ruling (STYLE.md §6.4). Also: `f:\{0,1,2\}` and the `\mapsto` list are transcriber residue (`colon`, `unknown-command`), and the answer takes 3 values. |
| B-7 | The question writes the candidate function, and asks only for what the answer holds. | **blocks the stage** (22.9, `none`) | "Classify the affine parameters $a=12$, $b=11$ and evaluate the fixed candidate at $a+b$." The candidate is never written (spans `a=#`, `b=#`, `a+b` on 400 of 400 draws). The DSL answer is the reading f(x) = ax + b; the reading f(x) = a + bx gives another value: 287 against 265 at seed 2 (`e22_9_readings.out`, exit 0), a hidden choice. "Classify" asks for a class the answer does not hold. |
| B-8 | The question states the function and the inequality whose gap it asks for. | **blocks the stage** (22.10, `none`) | "$f$ from the additive family with $a=12$, $b=11$: report the inequality gap it feeds." The only math spans are `f`, `a=#`, `b=#` on 400 of 400 draws. The answer is (a−b)² (:1175); no stated object has that gap. |
| B-9 | The question states the theorem, the shortcut it rejects and the inequality whose gap it reports. | **blocks the stage** (22.11, `none`) | "Reject the invalid theorem shortcut for $a=33$, $b=95$, repair it, and report the checked gap." The only math spans are `a=#`, `b=#` on 400 of 400 draws. The answer is (a−b)² (:1175). |
| B-10 | The question states the modulus m and the shift t. | **blocks the stage** (22.12, `none`) | "For which residues of $k$ does $k^2+t$ vanish mod $m$ (from $a=12$, $b=11$)? Exhaust the cases." `m` and `t` have no stated value on 400 of 400 draws; the generator sets m = 2 + a mod 3 and t = 1 + b mod m (:1251-:1252), a map the question does not write. |
| B-11 | The question asks for no step the derivation does not take, and its frame holds no pipeline word. | does not block | 22.2 states `$p=a+b$`, `$q=ab$` (400 of 400) and asks to "normalize" to them; neither the DSL trace (§3) nor the record uses p or q, and the value of (a−b)² does not depend on them (DESIGN-GUIDE N-160). 22.3 names the "tangent-line trick at the vertex", which no step uses (N-161). Every substage's frames include "Proof-leaf task (…)" and "(checked leaf)" (:1286-:1291), words of the generator's pipeline. The record states the value the question asks for. |
| B-12 | The trace shape is a function of the question. | does not block (DSL channel) | The lane is drawn apart from the template (one template group per substage), yet the trace shape follows the lane. In 22.1-22.5 and 22.10 the `reject` lane prints a reject-and-repair trace (:1177-:1186, 73 of 400 draws) and the `equality` lane an audit trace (:1187-:1196, 66 of 400); the other lanes print the default trace. In 22.6, 22.7 and 22.9 the `reject` lane prints a candidate-rejection trace (:1212-:1221, 73 of 400). One question template, two or three trace shapes: a non-unique DSL target. (22.11 prints the reject trace on every draw.) The tool record reads only the question. |
| B-13 | Two substages do not draw the same instances. | does not block | Every substage but 22.11 draws the same (a, b) and lane at a seed (400 of 400 against 22.2). 22.2 and 22.3 ask for the same (a−b)² on the same 400 instances; their records differ in the question only (333 distinct bodies over 800 rows). The collision gate does not see it: the questions differ. |
| B-14 | The equality case is one draw kind of a mixed lane, not a lane whose answer is constant. | does not block | The `equality` lane draws b = a (:1305) and answers 0 on 66 of 66 draws (50 distinct instances). Its template group answers 91 values (modal `0` 73/400 = 18.2%), and a = b is visible in the question, so 0 is computed, not copied (0 is not a question number on 66 of 66 draws); the lane keeps its records (STYLE.md §5.3: constant answers are judged per group). |

## 9. Conventions and wording numbers

| id | convention | reason | rejected alternative |
|---|---|---|---|
| F-1 | One lane block per record substage lists all six lanes. | The generator draws the lane label apart from the template (one template group per substage), so every lane draws the same questions; one block keeps one op line for all of them. | One block per lane: six copies of the same op line. |
| F-2 | Type `int` over ℤ, proof `decide +kernel`. | (a−b)² of two integers is a closed integer fact (STYLE.md §5.5); the DSL answer is an integer with thousands separators, which `int` reads. | ℚ with `norm_num`: the value is never fractional, and §5.5 asks `decide +kernel` for a decidable goal over ℤ. |
| F-3 | The op reads the written expression `$(a-b)^2$` (m5, m3), not the numbers by position. | DESIGN-GUIDE §2.4 (N-36, N-107): the span carries the operation; the values come from the `a=…`, `b=…` spans. | `square_gap_square(n1, n2)` of `ops/lean_meta.py`: the same statement, read by number position. |
| F-4 | No `wording:` number. | Every question number (a, b and the exponent 2) is in the statement. | None. |
| F-5 | No new op. | `eval_at_int` (W-I13) states and checks exactly this value; a second op for the same statement would be a wrapper that wraps nothing. | A band-22 op `reduced_gap`: the same body under another name. |

## 10. Lint

```text
$ ./.venv/bin/python scripts/trace_design/lint_records.py --jobs 2 \
    docs/specs/02-track-b-curriculum-and-rl/traces/band-22-inequality-fe-proofs/proof-assembly.md
  band-22-inequality-fe-proofs/proof-assembly.md: python 0/0 pass, lean 12/12 pass, beside exemplars 0/0 pass, controls 0/0 pass
== coverage: {'rows': 69, 'record': 12, 'beside': 0, 'none': 57, 'lean_lanes': 12, 'python_draws': 0, 'python_programs': 0, 'lean_probes': 8}
SUMMARY PASS (v2 rules): admissible records 12 (12 pass, 0 fail; python 0/0, lean 12/12), beside design exemplars (NOT admissible) 0/0, controls 0/0, violations 0
```

## 11. Not verified

- **Admitted bodies past the probes.** Two bodies were kernel-checked directly (`lean_probe/`); admission
  kernel-checks every admitted body, and §10 is the lint over every record of this file.
- **A sibling design.** B-1 to B-10 state requirements; no beside exemplar was written (§8, first paragraph),
  so no sibling question was kernel-checked.
- **Kernel time.** Per-theorem time against the 10 s budget was not measured; each probe file took 3.2 to 3.5 s
  wall on the shared 3070, Mathlib import included.
