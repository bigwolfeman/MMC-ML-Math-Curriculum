# Trace family: linear algebra I, exact value operations (band 32)

Status: migrated to [STYLE.md](../STYLE.md) v2.2 (2026-09-26, S22 migration and hand fixes W-LA); `lint_records.py` on the three band-32 files prints `SUMMARY FAIL` with one violation, the 32.8 L66 count that needs a maintainer ruling (REVIEW-2 M-14; §11 gives the run).

Op lanes: migrated (W-LA, Spec 03 T-607, 2026-10-01). Every lane block below states `op:` lines (STYLE §8.5; Lean value ops in `ops/lean_analysis.py`, Lean verdict ops in `ops/lean_analysis_verdict.py`) or `why-raw:` naming the op it misses, except a `beside` lane (§6.3: not admissible data). A statement, proof or program quoted in the prose below describes the template lane the op lane replaced; the records are re-rendered from the op lanes.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Pilot author: Design-11-linear-algebra (2026-09-25). Standardized by: Std-32 (2026-09-26, v1). Migrated to v2 by: G7 (2026-09-26); to v2.1 by: W2E (2026-09-26). Measured at `3aecfb7`, SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file.

Band 32 is one module with three record shapes, so it has three files:

| File | Substages | Tool |
|---|---|---|
| this file | 32.1, 32.2, 32.3, 32.7, 32.10 | lean, every lane |
| [linear-algebra-1-decision-lanes.md](linear-algebra-1-decision-lanes.md) | 32.4, 32.5, 32.8, 32.11 | python (32.4), lean (32.5, 32.8), beside (32.11, lean exemplars) |
| [linear-algebra-1-rank.md](linear-algebra-1-rank.md) | 32.6, 32.9, 32.12 | python (32.6), lean (32.9, 32.12) |

This file also owns the band-wide material: the probe result for all 24 lanes
(§2), the band-wide beside-stage requirements (§8: B-1 to B-5, B-12, B-13) and
the band-wide conventions (§9). The other two files link here and add only what
is specific to them.

## 1. Substages covered

All twelve generators live in `src/olympiad_data/generators/linear_algebra.py`.
Each class is built at runtime by `_register` (`:1498-1506`) from the `_SPECS`
table (`:1467-1495`). Every builder returns `(q_core, surface, answer, data,
steps_fn)`. `generate` (`:1433-1464`) draws the lane (`edge` with probability
0.15), spins the question with `_spin` (`:135-152`) and puts `data` into
`cert_payload`. The module also registers band 33, which is a different family,
so the coverage blocks of all three band-32 files use `stages:` only.

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 32.1 | Vector Addition and Scalar Multiplication | `stage32_vector_operations_32_1` (`_b_vector_ops`, `:159`) | answer `v+c·w` for v, w in ℤ³, c scalar |
| 32.2 | Dot Product and Norm Squared | `stage32_dot_norm_32_2` (`_b_dot_norm`, `:175`) | scalar answer `v·w+|v|²` |
| 32.3 | Matrix Addition and Scalar Multiplication | `stage32_matrix_affine_32_3` (`_b_matrix_affine`, `:203`) | 2×2 answer `A+c·B` |
| 32.7 | Determinants | `stage32_determinant_32_7` (`_b_determinant`, `:422`) | scalar; A is 2×2 or 3×3 with probability 1/2 each |
| 32.10 | Linear Transformation Images | `stage32_linear_image_32_10` (`_b_linear_image`, `:622`) | vector answer `Ax`, A 2×2, x in ℤ² |

Each substage has two lanes, `X` and `X_edge`. In these five the edge lane draws
the same data as the standard lane; only the question wording changes (B-2).
Every answer is an integer object, so every statement is over ℤ and closes with
`decide +kernel`.

Admission predicates (STYLE.md §6.4) and their counts over seeds 1-400
(`lint_records.py` prints the same counts in its notes):

| lane | draws | `exclude:` Solve-this template (B-1) | `degenerate:` c = 0 (B-12) | admitted |
|---|---|---|---|---|
| 32.1 standard | 325 | 43 | 23 | 259 |
| 32.1 edge | 75 | 6 | 5 | 64 |
| 32.2 standard | 325 | 40 | none declared | 285 |
| 32.2 edge | 75 | 7 | none declared | 68 |
| 32.3 standard | 325 | 40 | 38 | 247 |
| 32.3 edge | 75 | 11 | 5 | 59 |
| 32.7, 32.10 (all four lanes) | 400 per substage | none declared | none declared | all |

The c = 0 counts are those left after the template exclusion; with the excluded
template included they are REVIEW-1's 29 (32.1) and 48 (32.3).

```coverage
stages: 32.1 32.2 32.3 32.7 32.10
stage | lane | tool | status | note
32.1 | stage32_vector_operations | lean | record | excluded: `Solve this {subject}. Values:` template (§8 B-1); degenerate: c = 0, answer = v as printed (§8 B-12)
32.1 | stage32_vector_operations_edge | lean | record | excluded: `Solve this {subject}. Values:` template (§8 B-1); degenerate: c = 0, answer = v as printed (§8 B-12)
32.2 | stage32_dot_norm | lean | record | excluded: `Solve this {subject}. Values:` template (§8 B-1)
32.2 | stage32_dot_norm_edge | lean | record | excluded: `Solve this {subject}. Values:` template (§8 B-1)
32.3 | stage32_matrix_affine | lean | record | excluded: `Solve this {subject}. Values:` template (§8 B-1); degenerate: c = 0, answer = A as printed (§8 B-12)
32.3 | stage32_matrix_affine_edge | lean | record | excluded: `Solve this {subject}. Values:` template (§8 B-1); degenerate: c = 0, answer = A as printed (§8 B-12)
32.7 | stage32_determinant | lean | record |
32.7 | stage32_determinant_edge | lean | record |
32.10 | stage32_linear_image | lean | record |
32.10 | stage32_linear_image_edge | lean | record |
```

Other band-32 substages:

- 32.4 (matrix product), 32.5 (2×2 system), 32.8 (2×2 inverse), 32.11 (span
  membership) have a lane whose answer is a verdict. See
  [decision lanes](linear-algebra-1-decision-lanes.md).
- 32.6 (rref), 32.9 (rank and nullity), 32.12 (det and rank) need rank or rref.
  See [rank](linear-algebra-1-rank.md).

## 2. Tool

Band 32 is in bands 31-84, so the tool is chosen per lane by the probe of
STYLE.md §6.1: `lean` when the lane's template states the question's property,
its uniqueness theorem `u` checks (§5.4), it kernel-checks and it stays inside
the kernel budget; else `python`. The standard and edge lanes of one substage
share their question templates (after the exclusions of §8), so they are one
template group and take one tool.

Probe, band-wide. The v1 probe compiled a Lean body for every clean-template
draw of seeds 1-400 and checked it with `scripts/trace_design/lean_check.sh`
(3,523 of 3,523 theorems clean, v1 forms). v2 changes the Lean forms (the
names rule of STYLE.md §4.3/§5.2 inlines every object used once, §5 below),
so the v2 evidence is the lint run of §11: every record of the three files,
its `u` theorem, and for verdict records the `refute:` theorems, kernel-checked
on the 3070. The v2 forms were not re-run on every draw of seeds 1-400 (§11).

| substage | Lean statement (v2) | pins (§5.4) | tool | reason |
|---|---|---|---|---|
| 32.1 | `(![v] : Fin 3 → ℤ) + (c : ℤ) • ![w] = ?` | `e = v`, `u` checks | **lean** | |
| 32.2 | `v ⬝ᵥ ![w] + v ⬝ᵥ v = ?` (v bound: used twice) | `e = v`, `u` checks | **lean** | |
| 32.3 | `(!![A] : Matrix …) + (c : ℤ) • !![B] = ?` | `e = v`, `u` checks | **lean** | |
| 32.4 | standard `A * B = ?`; edge none (a 2×3 by 2×2 product does not typecheck) | n/a | **python** | group rule |
| 32.5 | `S = {?}`, `S = line`, `S = ∅` in one `value verdict` block with `refute:` for every outcome | `u` and `refute:` check | **lean** | |
| 32.6 | none: Mathlib has no rref | n/a | **python** | STYLE.md §6.2 |
| 32.7 | `(!![A] : Matrix …).det = ?` | `e = v`, `u` checks | **lean** | |
| 32.8 | `A * ? = 1` and `¬ IsUnit A` in one `value verdict` block | `e = v`, `u` and `refute:` check | **lean** | v2 had Python (one-label L56); v2.1 judges a constant answer per template group, see [decision lanes §2](linear-algebra-1-decision-lanes.md#2-tool) |
| 32.9 | `A.rank = r ∧ finrank ker = ?`, one pattern outcome per rank r (v2.2) | `e = v`, `u` and `refute:` check | **lean** | [rank §5.2](linear-algebra-1-rank.md#52-329-lean) |
| 32.10 | `(!![A] : Matrix …).mulVec ![x] = ?` | `e = v`, `u` checks | **lean** | |
| 32.11 | old lanes: a dependent "yes" certificate is not unique, and the only admission filter read the answer (REVIEW-2 B-1) | n/a | **beside** | sibling 32.13 (lean verdict); [decision lanes §5.4](linear-algebra-1-decision-lanes.md#54-3211-beside-lean) |
| 32.12 | `A.det = ? ∧ A.rank = r`, one pattern outcome per rank r (v2.2) | `e = v`, `u` and `refute:` check | **lean** | |

For this file's five substages the tool is **lean** in all ten lanes.

Kernel time. The linter measures each body's kernel time (wall minus the
import floor, STYLE.md §5.5) and fails a body over 10,000 ms (L52). Every
`decide +kernel` body of this file is far inside the budget (§11 gives the
lint run). The Spec 02 §11 prediction that Mathlib is thin on concrete
computation past band 31 is wrong for band 32. The limits are elsewhere: an
undefined product has no Lean statement (32.4), rref has no Mathlib definition
(32.6), and a certificate the question does not fix has no admissible record
(32.11, beside).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2 3 --payload`
(32.7 seed 4 from `--seeds 4`); the `--- cert_payload` lines are omitted. The
token count is the one the tool printed. Re-drawn at `451bb92`: every record
below is byte-identical to the pilot's.

32.1, seed 2, 176 tokens:

```text
Compute v+c·w componentwise. Here v=[−8,−7,−7], w=[2,−4,0], c=−1.
<|S|>
<|0|> given: v=[−8,−7,−7], w=[2,−4,0], c=−1
<|1|> goal: v+c·w
<|2|> route: vector_affine
<|3|> eval: −8+−1·2=−10, −7+−1·−4=−3, −7+−1·0=−7
<|4|> check: v+c·w=[−10,−3,−7] ✓
<|5|> answer: [−10,−3,−7]
<|/S|>
<|A|>
[−10,−3,−7]
<|/A|>
```

32.2, seed 1, 237 tokens:

```text
Compute v·w+|v|². Use the stated data: v=[−7,−1,−6], w=[6,5,6].
<|S|>
<|0|> given: v=[−7,−1,−6], w=[6,5,6]
<|1|> goal: v·w+|v|²
<|2|> route: dot_norm
<|3|> eval: v·w=−7·6+−1·5+−6·6=−42+−5+−36
<|4|> eval: v·w=−42+−5+−36=−83
<|5|> eval: |v|²=−7·−7+−1·−1+−6·−6=49+1+36
<|6|> eval: |v|²=49+1+36=86
<|7|> rw: v·w+|v|²=−83+86=3
<|8|> check: −83+86=3 ✓
<|9|> answer: 3
<|/S|>
<|A|>
3
<|/A|>
```

32.3, seed 1, 234 tokens:

```text
Compute exactly. Compute A+c·B entrywise. Inputs: A=[[−7,−1],[−6,6]], B=[[5,6],[3,−3]], c=−3.
<|S|>
<|0|> given: A=[[−7,−1],[−6,6]], B=[[5,6],[3,−3]], c=−3
<|1|> goal: A+c·B
<|2|> route: matrix_affine
<|3|> eval: r1=[−7+−3·5,−1+−3·6]=[−22,−19]
<|4|> eval: r2=[−6+−3·3,6+−3·−3]=[−15,15]
<|5|> check: A+c·B=[[−22,−19],[−15,15]] ✓
<|6|> answer: [[−22,−19],[−15,15]]
<|/S|>
<|A|>
[[−22,−19],[−15,15]]
<|/A|>
```

32.7, seed 1 (3×3), 263 tokens:

```text
Compute exactly. Compute det(A) by cofactor expansion. Inputs: A=[[−7,−1,−6],[6,5,6],[3,−3,−6]].
<|S|>
<|0|> given: A=[[−7,−1,−6],[6,5,6],[3,−3,−6]]
<|1|> goal: det(A)
<|2|> route: cofactor
<|3|> eval: M11=5·−6−6·−3=−12
<|4|> eval: M12=6·−6−6·3=−54
<|5|> eval: M13=6·−3−5·3=−33
<|6|> eval: c1=−7·−12=84
<|7|> eval: c2=−−1·−54=−54
<|8|> eval: c3=−6·−33=198
<|9|> rw: det=84−54=30
<|0|> rw: det=30+198=228
<|1|> check: det=228 ✓
<|2|> answer: 228
<|/S|>
<|A|>
228
<|/A|>
```

32.7, seed 4 (2×2), 97 tokens:

```text
Determinants. Compute det(A). Given A=[[3,6],[−5,−7]].
<|S|>
<|0|> given: A=[[3,6],[−5,−7]]
<|1|> goal: det(A)
<|2|> route: determinant
<|3|> eval: det=3·−7−6·−5=9
<|4|> check: det=9 ✓
<|5|> answer: 9
<|/S|>
<|A|>
9
<|/A|>
```

32.10, seed 3, 149 tokens:

```text
Compute the image Ax. Data: A=[[8,−5],[2,6]], x=[9,−7].
<|S|>
<|0|> given: A=[[8,−5],[2,6]], x=[9,−7]
<|1|> goal: Ax
<|2|> route: matvec
<|3|> eval: Ax[0]=8·9+−5·−7=107
<|4|> eval: Ax[1]=2·9+6·−7=−24
<|5|> check: Ax=[107,−24] ✓
<|6|> answer: [107,−24]
<|/S|>
<|A|>
[107,−24]
<|/A|>
```

DSL token range over seeds 1-20 (pilot measurement): 32.1 162-188, 32.2
219-249, 32.3 196-234, 32.7 97-281, 32.10 140-161.

## 4. Instance and IR

All inputs are integers in [−9, 9] (c in [−5, 6] for 32.1, [−4, 5] for 32.3).
Relations in `olympiad.ir.2` terms. Vector and matrix values are `sym`
relations, because the `arith` grammar has no vector type.

| id | facts | relations | query | `answer_type` |
|---|---|---|---|---|
| 32.1 | `v: vec3`, `w: vec3`, `c: int` | `r := sym.vec_affine(v, c, w)` (= v + c·w) | `r` | `vector` |
| 32.2 | `v, w: vec3` | `r := sym.dot(v, w) + sym.dot(v, v)` | `r` | `int` |
| 32.3 | `A, B: mat2x2`, `c: int` | `R := sym.mat_affine(A, c, B)` | `R` | `matrix` |
| 32.7 | `A: mat2x2 or mat3x3` | `r := sym.det(A)` | `r` | `int` |
| 32.10 | `A: mat2x2`, `x: vec2` | `r := sym.mat_vec(A, x)` | `r` | `vector` |

The `answer_type` column uses the comparator types of STYLE.md §7 (`vector`,
`matrix`), which answer the pilot's open question about vector and matrix types.

What the compiler emits from the IR (Lean, this file), by the one names rule
of STYLE.md §4.3 and §5.2: a named object fact that the statement uses once
(`w` in 32.2; `v`, `w` in 32.1; `A`, `B` in 32.3; `A` in 32.7; `A`, `x` in 32.10;
the scalar `c` everywhere) is its literal, written in place; a named object the
statement uses twice (`v` in 32.2) is a binder with a defining hypothesis and
the proof starts with `subst`. The literal that no binder types carries the
ascription (`(![…] : Fin 3 → ℤ)`, `(c : ℤ)`). The one relation is the
statement's left side and its value is the hole.

Migration note. The values already exist in structured form: each builder puts
the inputs, as decimal strings, into `data` (`:166`, `:183`, `:210`,
`:428`/`:442`, `:628`), and `generate` writes `data` plus `answer` into
`cert_payload` (`:1453`). The IR record is a pure function of that dict: the
records of this file were rendered from `cert_payload` alone, and the linter
checks each against the live question and answer. The compiler needs five `sym`
table entries (`vec_affine`, `dot`, `mat_affine`, `det`, `mat_vec`); the Spec
§6.3 parity test for each compares the generator's `int` arithmetic with the
Lean evaluation, which the full sweep of §2 already did for seeds 1-400.

## 5. Tool records

Every record is rendered by `scripts/trace_design/make_record.py` from the live
draw and checked by `scripts/trace_design/lint_records.py`, which kernel-checks
every body, and for every value record the uniqueness theorem `u` built from
the record and its lane's proof (STYLE.md §5.4), on the 3070.

Each lane block (STYLE.md §8.4) is the contract of one template group: the
standard and edge lanes of a substage share their question templates, so one
block covers both (`lane: X X_edge`, STYLE.md §5.3, L53; v2 had one block per
lane with the same text). Its signature template
uses `##k` for a vector or matrix body the question states, `#k` for the
scalar c, and `?1` for the hole. Every statement puts the hole in pinning form
1 of §5.4 (`e = v`, `e` closed), so the lane proof of `u` is one line: from a
statement true at `v1`, `h.symm.trans t` (or `(h _ rfl).symm.trans (t _ rfl)`
when the signature has a binder) gives `v1 = hole`.

Records per lane: the v1 seeds that are still admitted, the first draw of each
size (32.7: 2×2 and 3×3), and the admitted draw with the largest record token
count in seeds 1-400 (STYLE.md §9). One v1 record was dropped: 32.3 seed 3
(`c=0`, the answer is A as printed; it matches the lane's `degenerate:`
predicate, B-12). No controls: v2 makes them optional (STYLE.md §5.4), `u`
carries R8, and every v1 control body changed with the names rule, so none
could pass L61 as written.

Tokens per lane, worst case over the admitted draws of seeds 1-400 (the whole
record, question and phrase included; "before" is the v1 body form on the same
draw with the same v2 phrase):

| lane | before | after | largest seed |
|---|---|---|---|
| 32.1 standard / edge | 166 / 165 | 143 / 143 | 42 / 180 |
| 32.2 standard / edge | 150 / 148 | 140 / 138 | 204 / 43 |
| 32.3 standard / edge | 193 / 191 | 171 / 168 | 368 / 200 |
| 32.7 standard / edge | 147 / 147 | 134 / 133 | 36 / 113 |
| 32.10 standard / edge | 159 / 158 | 125 / 124 | 58 / 89 |

The saving is the names rule: no binder, hypothesis or `subst` for an object
used once. No record of this file comes near 512.

### 5.1 32.1

```lane
stage: 32.1
lane: stage32_vector_operations stage32_vector_operations_edge
tool: lean
kind: value
type: vector
hole-type: Fin 3 → ℤ
op: vector_add_scaled(d1, d2, n7)
exclude: search('^Solve this', q)
degenerate: n[-1] == 0
```

```record
stage: 32.1
lane: stage32_vector_operations
seed: 2
source: sampler
tool: lean
kind: value
tokens: 122
---
Compute v+c·w componentwise. Here v=[−8,−7,−7], w=[2,−4,0], c=−1.
<|tool|>lean
import Mathlib
theorem t : (![-8, -7, -7] : Fin 3 → ℤ) + (-1 : ℤ) • ![2, -4, 0] = ![-10, -3, -7] := by
  decide +kernel
<|/tool|>
<|A|>[−10,−3,−7]<|/A|><|endoftext|>
```

```record
stage: 32.1
lane: stage32_vector_operations
seed: 3
source: sampler
tool: lean
kind: value
tokens: 121
---
Compute v+c·w componentwise. Data: v=[8,−5,2], w=[6,9,−7], c=4.
<|tool|>lean
import Mathlib
theorem t : (![8, -5, 2] : Fin 3 → ℤ) + (4 : ℤ) • ![6, 9, -7] = ![32, 31, -26] := by
  decide +kernel
<|/tool|>
<|A|>[32,31,−26]<|/A|><|endoftext|>
```

```record
stage: 32.1
lane: stage32_vector_operations
seed: 22
source: sampler
tool: lean
kind: value
tokens: 136
---
Task (vector Addition and Scalar Multiplication): Compute v+c·w componentwise. Setup: v=[−5,−2,−9], w=[5,−4,−6], c=6.
<|tool|>lean
import Mathlib
theorem t : (![-5, -2, -9] : Fin 3 → ℤ) + (6 : ℤ) • ![5, -4, -6] = ![25, -26, -45] := by
  decide +kernel
<|/tool|>
<|A|>[25,−26,−45]<|/A|><|endoftext|>
```

```record
stage: 32.1
lane: stage32_vector_operations
seed: 42
source: sampler
tool: lean
kind: value
tokens: 135
---
Vector Addition and Scalar Multiplication. Compute v+c·w componentwise. Given v=[−9,−1,−2], w=[−2,−5,−6], c=5.
<|tool|>lean
import Mathlib
theorem t : (![-9, -1, -2] : Fin 3 → ℤ) + (5 : ℤ) • ![-2, -5, -6] = ![-19, -26, -32] := by
  decide +kernel
<|/tool|>
<|A|>[−19,−26,−32]<|/A|><|endoftext|>
```

```record
stage: 32.1
lane: stage32_vector_operations_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 125
---
Compute v+c·w componentwise. Use the stated data: v=[−7,−1,−6], w=[6,5,6], c=5.
<|tool|>lean
import Mathlib
theorem t : (![-7, -1, -6] : Fin 3 → ℤ) + (5 : ℤ) • ![6, 5, 6] = ![23, 24, 24] := by
  decide +kernel
<|/tool|>
<|A|>[23,24,24]<|/A|><|endoftext|>
```

```record
stage: 32.1
lane: stage32_vector_operations_edge
seed: 149
source: sampler
tool: lean
kind: value
tokens: 136
---
Degenerate vector Addition and Scalar Multiplication: Compute v+c·w componentwise. Data: v=[−1,3,−5], w=[−5,−8,−9], c=−3.
<|tool|>lean
import Mathlib
theorem t : (![-1, 3, -5] : Fin 3 → ℤ) + (-3 : ℤ) • ![-5, -8, -9] = ![14, 27, 22] := by
  decide +kernel
<|/tool|>
<|A|>[14,27,22]<|/A|><|endoftext|>
```

```record
stage: 32.1
lane: stage32_vector_operations_edge
seed: 180
source: sampler
tool: lean
kind: value
tokens: 137
---
Degenerate vector Addition and Scalar Multiplication: Compute v+c·w componentwise. Data: v=[−9,−1,−6], w=[9,7,5], c=−2.
<|tool|>lean
import Mathlib
theorem t : (![-9, -1, -6] : Fin 3 → ℤ) + (-2 : ℤ) • ![9, 7, 5] = ![-27, -15, -16] := by
  decide +kernel
<|/tool|>
<|A|>[−27,−15,−16]<|/A|><|endoftext|>
```

### 5.2 32.2

`v` appears twice in `v·w+|v|²`, so it is a binder with `h1` and the proof
starts with `subst h1`; `w` appears once and is inline.

```lane
stage: 32.2
lane: stage32_dot_norm stage32_dot_norm_edge
tool: lean
kind: value
type: int
hole-type: ℤ
op: dot_plus_square_norm(d1, d2)
exclude: search('^Solve this', q)
```

```record
stage: 32.2
lane: stage32_dot_norm
seed: 2
source: sampler
tool: lean
kind: value
tokens: 127
---
Work the exact case. Compute v·w+|v|². Data: v=[−8,−7,−7], w=[2,−4,0].
<|tool|>lean
import Mathlib
theorem t (v : Fin 3 → ℤ) (h1 : v = ![-8, -7, -7]) : v ⬝ᵥ ![2, -4, 0] + v ⬝ᵥ v = 174 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>174<|/A|><|endoftext|>
```

```record
stage: 32.2
lane: stage32_dot_norm
seed: 3
source: sampler
tool: lean
kind: value
tokens: 118
---
Compute v·w+|v|². Data: v=[8,−5,2], w=[6,9,−7].
<|tool|>lean
import Mathlib
theorem t (v : Fin 3 → ℤ) (h1 : v = ![8, -5, 2]) : v ⬝ᵥ ![6, 9, -7] + v ⬝ᵥ v = 82 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>82<|/A|><|endoftext|>
```

```record
stage: 32.2
lane: stage32_dot_norm
seed: 22
source: sampler
tool: lean
kind: value
tokens: 132
---
Task (dot Product and Norm Squared): Compute v·w+|v|². Setup: v=[−5,−2,−9], w=[5,−4,−6].
<|tool|>lean
import Mathlib
theorem t (v : Fin 3 → ℤ) (h1 : v = ![-5, -2, -9]) : v ⬝ᵥ ![5, -4, -6] + v ⬝ᵥ v = 147 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>147<|/A|><|endoftext|>
```

```record
stage: 32.2
lane: stage32_dot_norm
seed: 204
source: sampler
tool: lean
kind: value
tokens: 130
---
Task (dot Product and Norm Squared): Compute v·w+|v|². Setup: v=[−7,9,−3], w=[−5,4,6].
<|tool|>lean
import Mathlib
theorem t (v : Fin 3 → ℤ) (h1 : v = ![-7, 9, -3]) : v ⬝ᵥ ![-5, 4, 6] + v ⬝ᵥ v = 192 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>192<|/A|><|endoftext|>
```

```record
stage: 32.2
lane: stage32_dot_norm_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 120
---
Compute v·w+|v|². Use the stated data: v=[−7,−1,−6], w=[6,5,6].
<|tool|>lean
import Mathlib
theorem t (v : Fin 3 → ℤ) (h1 : v = ![-7, -1, -6]) : v ⬝ᵥ ![6, 5, 6] + v ⬝ᵥ v = 3 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 32.2
lane: stage32_dot_norm_edge
seed: 43
source: sampler
tool: lean
kind: value
tokens: 130
---
Degenerate dot Product and Norm Squared: Compute v·w+|v|². Data: v=[−5,5,2], w=[−6,5,6].
<|tool|>lean
import Mathlib
theorem t (v : Fin 3 → ℤ) (h1 : v = ![-5, 5, 2]) : v ⬝ᵥ ![-6, 5, 6] + v ⬝ᵥ v = 121 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>121<|/A|><|endoftext|>
```

```record
stage: 32.2
lane: stage32_dot_norm_edge
seed: 382
source: sampler
tool: lean
kind: value
tokens: 130
---
Degenerate dot Product and Norm Squared: Compute v·w+|v|². Data: v=[−5,1,−2], w=[7,−8,1].
<|tool|>lean
import Mathlib
theorem t (v : Fin 3 → ℤ) (h1 : v = ![-5, 1, -2]) : v ⬝ᵥ ![7, -8, 1] + v ⬝ᵥ v = -15 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>−15<|/A|><|endoftext|>
```

### 5.3 32.3

```lane
stage: 32.3
lane: stage32_matrix_affine stage32_matrix_affine_edge
tool: lean
kind: value
type: matrix
hole-type: Matrix (Fin 2) (Fin 2) ℤ
op: matrix_add_scaled(d1, d2, n9)
exclude: search('^Solve this', q)
degenerate: n[-1] == 0
```

```record
stage: 32.3
lane: stage32_matrix_affine
seed: 2
source: sampler
tool: lean
kind: value
tokens: 155
---
Compute A+c·B entrywise. Data: A=[[−8,−7],[−7,2]], B=[[−4,0],[−1,−3]], c=5.
<|tool|>lean
import Mathlib
theorem t : (!![-8, -7; -7, 2] : Matrix (Fin 2) (Fin 2) ℤ) + (5 : ℤ) • !![-4, 0; -1, -3] = !![-28, -7; -12, -13] := by
  decide +kernel
<|/tool|>
<|A|>[[−28,−7],[−12,−13]]<|/A|><|endoftext|>
```

```record
stage: 32.3
lane: stage32_matrix_affine
seed: 152
source: sampler
tool: lean
kind: value
tokens: 163
---
Task (matrix Addition and Scalar Multiplication): Compute A+c·B entrywise. Setup: A=[[3,−5],[3,−3]], B=[[−7,−9],[−6,−6]], c=−4.
<|tool|>lean
import Mathlib
theorem t : (!![3, -5; 3, -3] : Matrix (Fin 2) (Fin 2) ℤ) + (-4 : ℤ) • !![-7, -9; -6, -6] = !![31, 31; 27, 21] := by
  decide +kernel
<|/tool|>
<|A|>[[31,31],[27,21]]<|/A|><|endoftext|>
```

```record
stage: 32.3
lane: stage32_matrix_affine
seed: 368
source: sampler
tool: lean
kind: value
tokens: 163
---
Task (matrix Addition and Scalar Multiplication): Compute A+c·B entrywise. Setup: A=[[9,−8],[−8,−3]], B=[[−6,6],[8,−1]], c=−2.
<|tool|>lean
import Mathlib
theorem t : (!![9, -8; -8, -3] : Matrix (Fin 2) (Fin 2) ℤ) + (-2 : ℤ) • !![-6, 6; 8, -1] = !![21, -20; -24, -1] := by
  decide +kernel
<|/tool|>
<|A|>[[21,−20],[−24,−1]]<|/A|><|endoftext|>
```

```record
stage: 32.3
lane: stage32_matrix_affine_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 158
---
Compute exactly. Compute A+c·B entrywise. Inputs: A=[[−7,−1],[−6,6]], B=[[5,6],[3,−3]], c=−3.
<|tool|>lean
import Mathlib
theorem t : (!![-7, -1; -6, 6] : Matrix (Fin 2) (Fin 2) ℤ) + (-3 : ℤ) • !![5, 6; 3, -3] = !![-22, -19; -15, 15] := by
  decide +kernel
<|/tool|>
<|A|>[[−22,−19],[−15,15]]<|/A|><|endoftext|>
```

```record
stage: 32.3
lane: stage32_matrix_affine_edge
seed: 200
source: sampler
tool: lean
kind: value
tokens: 160
---
Work the exact case. Compute A+c·B entrywise. Data: A=[[−3,−9],[−5,−1]], B=[[−9,5],[−4,−9]], c=3.
<|tool|>lean
import Mathlib
theorem t : (!![-3, -9; -5, -1] : Matrix (Fin 2) (Fin 2) ℤ) + (3 : ℤ) • !![-9, 5; -4, -9] = !![-30, 6; -17, -28] := by
  decide +kernel
<|/tool|>
<|A|>[[−30,6],[−17,−28]]<|/A|><|endoftext|>
```

```record
stage: 32.3
lane: stage32_matrix_affine_edge
seed: 274
source: sampler
tool: lean
kind: value
tokens: 157
---
Task (matrix Addition and Scalar Multiplication): Compute A+c·B entrywise. Setup: A=[[2,4],[−8,−3]], B=[[−9,−1],[−3,−3]], c=−4.
<|tool|>lean
import Mathlib
theorem t : (!![2, 4; -8, -3] : Matrix (Fin 2) (Fin 2) ℤ) + (-4 : ℤ) • !![-9, -1; -3, -3] = !![38, 8; 4, 9] := by
  decide +kernel
<|/tool|>
<|A|>[[38,8],[4,9]]<|/A|><|endoftext|>
```

### 5.4 32.7

Two signature templates, one per size. The size is visible in the question (the
number of rows of A), so the choice is not hidden.

```lane
stage: 32.7
lane: stage32_determinant stage32_determinant_edge
tool: lean
kind: value
type: int
hole-type: ℤ
op: matrix_det(d1)
```

```record
stage: 32.7
lane: stage32_determinant
seed: 2
source: sampler
tool: lean
kind: value
tokens: 116
---
Solve this determinants. Values: A=[[−8,−7,−7],[2,−4,0],[−1,−3,−8]].
<|tool|>lean
import Mathlib
theorem t : (!![-8, -7, -7; 2, -4, 0; -1, -3, -8] : Matrix (Fin 3) (Fin 3) ℤ).det = -298 := by
  decide +kernel
<|/tool|>
<|A|>−298<|/A|><|endoftext|>
```

```record
stage: 32.7
lane: stage32_determinant
seed: 3
source: sampler
tool: lean
kind: value
tokens: 117
---
Compute det(A) by cofactor expansion. Here A=[[2,6,9],[−7,−9,6],[−1,8,−2]].
<|tool|>lean
import Mathlib
theorem t : (!![2, 6, 9; -7, -9, 6; -1, 8, -2] : Matrix (Fin 3) (Fin 3) ℤ).det = -765 := by
  decide +kernel
<|/tool|>
<|A|>−765<|/A|><|endoftext|>
```

```record
stage: 32.7
lane: stage32_determinant
seed: 4
source: sampler
tool: lean
kind: value
tokens: 84
---
Determinants. Compute det(A). Given A=[[3,6],[−5,−7]].
<|tool|>lean
import Mathlib
theorem t : (!![3, 6; -5, -7] : Matrix (Fin 2) (Fin 2) ℤ).det = 9 := by
  decide +kernel
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 32.7
lane: stage32_determinant
seed: 13
source: sampler
tool: lean
kind: value
tokens: 125
---
Work the exact case. Compute det(A) by cofactor expansion. Data: A=[[−4,−2,−5],[−2,−4,−5],[−7,8,−3]].
<|tool|>lean
import Mathlib
theorem t : (!![-4, -2, -5; -2, -4, -5; -7, 8, -3] : Matrix (Fin 3) (Fin 3) ℤ).det = -46 := by
  decide +kernel
<|/tool|>
<|A|>−46<|/A|><|endoftext|>
```

```record
stage: 32.7
lane: stage32_determinant
seed: 36
source: sampler
tool: lean
kind: value
tokens: 124
---
Work the exact case. Compute det(A) by cofactor expansion. Data: A=[[0,−7,−9],[7,−4,−2],[−1,4,2]].
<|tool|>lean
import Mathlib
theorem t : (!![0, -7, -9; 7, -4, -2; -1, 4, 2] : Matrix (Fin 3) (Fin 3) ℤ).det = -132 := by
  decide +kernel
<|/tool|>
<|A|>−132<|/A|><|endoftext|>
```

```record
stage: 32.7
lane: stage32_determinant_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 122
---
Compute exactly. Compute det(A) by cofactor expansion. Inputs: A=[[−7,−1,−6],[6,5,6],[3,−3,−6]].
<|tool|>lean
import Mathlib
theorem t : (!![-7, -1, -6; 6, 5, 6; 3, -3, -6] : Matrix (Fin 3) (Fin 3) ℤ).det = 228 := by
  decide +kernel
<|/tool|>
<|A|>228<|/A|><|endoftext|>
```

```record
stage: 32.7
lane: stage32_determinant_edge
seed: 28
source: sampler
tool: lean
kind: value
tokens: 88
---
Compute det(A). Use the stated data: A=[[−4,−2],[−5,5]].
<|tool|>lean
import Mathlib
theorem t : (!![-4, -2; -5, 5] : Matrix (Fin 2) (Fin 2) ℤ).det = -30 := by
  decide +kernel
<|/tool|>
<|A|>−30<|/A|><|endoftext|>
```

```record
stage: 32.7
lane: stage32_determinant_edge
seed: 113
source: sampler
tool: lean
kind: value
tokens: 124
---
Work the exact case. Compute det(A) by cofactor expansion. Data: A=[[−1,−9,6],[8,2,−2],[4,−9,−7]].
<|tool|>lean
import Mathlib
theorem t : (!![-1, -9, 6; 8, 2, -2; 4, -9, -7] : Matrix (Fin 3) (Fin 3) ℤ).det = -880 := by
  decide +kernel
<|/tool|>
<|A|>−880<|/A|><|endoftext|>
```

```record
stage: 32.7
lane: stage32_determinant_edge
seed: 259
source: sampler
tool: lean
kind: value
tokens: 123
---
Degenerate determinants: Compute det(A) by cofactor expansion. Data: A=[[4,6,−2],[−7,−8,7],[2,−7,−3]].
<|tool|>lean
import Mathlib
theorem t : (!![4, 6, -2; -7, -8, 7; 2, -7, -3] : Matrix (Fin 3) (Fin 3) ℤ).det = 120 := by
  decide +kernel
<|/tool|>
<|A|>120<|/A|><|endoftext|>
```

### 5.5 32.10

```lane
stage: 32.10
lane: stage32_linear_image stage32_linear_image_edge
tool: lean
kind: value
type: vector
hole-type: Fin 2 → ℤ
op: matrix_mul_vec(d1, d2)
```

```record
stage: 32.10
lane: stage32_linear_image
seed: 2
source: sampler
tool: lean
kind: value
tokens: 114
---
Work the exact case. Compute the image Ax. Data: A=[[−8,−7],[−7,2]], x=[−4,0].
<|tool|>lean
import Mathlib
theorem t : (!![-8, -7; -7, 2] : Matrix (Fin 2) (Fin 2) ℤ).mulVec ![-4, 0] = ![32, 28] := by
  decide +kernel
<|/tool|>
<|A|>[32,28]<|/A|><|endoftext|>
```

```record
stage: 32.10
lane: stage32_linear_image
seed: 3
source: sampler
tool: lean
kind: value
tokens: 110
---
Compute the image Ax. Data: A=[[8,−5],[2,6]], x=[9,−7].
<|tool|>lean
import Mathlib
theorem t : (!![8, -5; 2, 6] : Matrix (Fin 2) (Fin 2) ℤ).mulVec ![9, -7] = ![107, -24] := by
  decide +kernel
<|/tool|>
<|A|>[107,−24]<|/A|><|endoftext|>
```

```record
stage: 32.10
lane: stage32_linear_image
seed: 22
source: sampler
tool: lean
kind: value
tokens: 114
---
Task (linear Transformation Images): Compute the image Ax. Setup: A=[[−5,−2],[−9,5]], x=[−4,−6].
<|tool|>lean
import Mathlib
theorem t : (!![-5, -2; -9, 5] : Matrix (Fin 2) (Fin 2) ℤ).mulVec ![-4, -6] = ![32, 6] := by
  decide +kernel
<|/tool|>
<|A|>[32,6]<|/A|><|endoftext|>
```

```record
stage: 32.10
lane: stage32_linear_image
seed: 58
source: sampler
tool: lean
kind: value
tokens: 117
---
Task (linear Transformation Images): Compute the image Ax. Setup: A=[[−3,−3],[−8,−3]], x=[5,3].
<|tool|>lean
import Mathlib
theorem t : (!![-3, -3; -8, -3] : Matrix (Fin 2) (Fin 2) ℤ).mulVec ![5, 3] = ![-24, -49] := by
  decide +kernel
<|/tool|>
<|A|>[−24,−49]<|/A|><|endoftext|>
```

```record
stage: 32.10
lane: stage32_linear_image_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 110
---
Compute the image Ax. Use the stated data: A=[[−7,−1],[−6,6]], x=[5,6].
<|tool|>lean
import Mathlib
theorem t : (!![-7, -1; -6, 6] : Matrix (Fin 2) (Fin 2) ℤ).mulVec ![5, 6] = ![-41, 6] := by
  decide +kernel
<|/tool|>
<|A|>[−41,6]<|/A|><|endoftext|>
```

```record
stage: 32.10
lane: stage32_linear_image_edge
seed: 89
source: sampler
tool: lean
kind: value
tokens: 117
---
Task (linear Transformation Images): Compute the image Ax. Setup: A=[[−1,−5],[2,−7]], x=[−5,4].
<|tool|>lean
import Mathlib
theorem t : (!![-1, -5; 2, -7] : Matrix (Fin 2) (Fin 2) ℤ).mulVec ![-5, 4] = ![-15, -38] := by
  decide +kernel
<|/tool|>
<|A|>[−15,−38]<|/A|><|endoftext|>
```

```record
stage: 32.10
lane: stage32_linear_image_edge
seed: 382
source: sampler
tool: lean
kind: value
tokens: 115
---
Degenerate linear Transformation Images: Compute the image Ax. Data: A=[[−5,1],[−2,7]], x=[−8,1].
<|tool|>lean
import Mathlib
theorem t : (!![-5, 1; -2, 7] : Matrix (Fin 2) (Fin 2) ℤ).mulVec ![-8, 1] = ![41, 23] := by
  decide +kernel
<|/tool|>
<|A|>[41,23]<|/A|><|endoftext|>
```

## 6. Contract check

**Lean.** Each object the question names is written where the statement uses
it, as its literal, unless the statement uses it twice (only `v` in 32.2), in
which case it is a binder `(v : Fin 3 → ℤ)` with `h1 : v = ![…]`. The literal
that no binder types carries the type ascription (§5.2 of STYLE.md: leftmost
literal), and the scalar c is always `(c : ℤ)` (F-3). The statement is the
question's expression in question order. The ring is ℤ for all five substages
(a per-substage rule, not a per-instance choice). The proof is `decide +kernel`
(after `subst h1` in 32.2). The question fixes all of it.

Hidden choices found:

1. The `Solve this {subject}. Values: {surface}.` template (B-1) drops
   `q_core`. For 32.1 the question then does not say whether the target is
   `v+c·w` or `c·v+w`; for 32.3, `A+c·B` or `c·A+B`; for 32.2, which norm. The
   statement would commit to a choice the question does not show. The lane
   blocks of 32.1, 32.2 and 32.3 carry `exclude: search('^Solve this', q)`. In
   32.7 (`Solve this determinants.`) and 32.10 (`Solve this linear
   Transformation Images.`) the subject names the target, so the template
   stays.
2. 32.1 and 32.3 draw c = 0 (B-12). The answer is then v (or A) as the question
   prints it: a copy, not a computation. The lane blocks carry
   `degenerate: n[-1] == 0` (c is the last number of every template's surface,
   `_spin` puts the surface last).
3. 32.7's question sometimes says "by cofactor expansion". The tool record
   states `det = v` and closes it by evaluation, not by a cofactor expansion.
   This is not a non-unique target: the record is fixed per question.
4. None in the answer format: the guess is the DSL answer (STYLE.md §3).

Rejected forms, each a second valid body for the same question or a longer
one: `A *ᵥ x` (scoped notation, not in the §5.1 open table), `Matrix.det A`,
`norm_num` or `ext i; fin_cases i <;> rfl` instead of `decide +kernel`, a
binder with a hypothesis for an object used once (v1; 7 to 34 tokens more per
record, §5 table), `-1 • w` without the scalar ascription (it elaborates, but a
positive c then elaborates as a ℕ action and a negative c as a ℤ action: two
scalar types for one lane).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies (45 Python, 42 Lean phrases). No
phrase in it names a tactic or a method, so none selects another record here.
If the bank grows, exclude phrases that name a tactic or a method the canonical
record does not use: "using `norm_num`", "by `simp`", "without `decide`", "by
cofactor expansion in Lean", and for Python "using NumPy", "without
libraries", "write your own matrix multiplication".

## 8. Beside-stage requirements

Band-wide requirements (the other two band-32 files link here). None blocks
every template of a lane, so no lane of the band is `beside`. Where a
requirement blocks some templates or some instances, the lane block drops them
at admission with an `exclude:` or `degenerate:` predicate (STYLE.md §6.4) and
the coverage note says so. The old stages are not edited (R1).

| id | requirement for the sibling stage | blocks the tool record? | evidence |
|---|---|---|---|
| B-1 | Every question template states `q_core` (the target). `_spin` (`:140`) emits `Solve this {subject}. Values: {surface}.`, which does not; the subject is also mis-cased (`subject = title[:1].lower() + title[1:]`, `:136`: `Solve this matrix Inverses.`). | Yes where the subject does not name the target: `exclude:` in 32.1, 32.2, 32.3, 32.4, 32.6, 32.12. No in 32.5, 32.7, 32.8, 32.9, 32.10, 32.11 (the subject names it). | Seeds 1-400: 43/325 and 6/75 draws of 32.1, 41/325 and 6/75 of 32.4, 36/325 and 5/75 of 32.12. 32.12 seed 2: `Solve this computational Linear Algebra Assembly. Values: A=[[−6,−5],[−5,−1]].` must be answered `det=−19,rank=2`. |
| B-2 | The edge lane uses the same templates as the standard lane. `Edge case — …` and `Degenerate {subject}: …` (`:147-151`) are drawn only in the edge lane. | Yes in 32.4 and 32.5, where the edge lane is exactly the reject lane (the words decide the verdict): `exclude:` there; in 32.8 the templates are already excluded by B-7. No elsewhere: in 32.1-32.3, 32.6, 32.7, 32.9-32.12 the edge lane draws ordinary data, so the words are false ("Degenerate vector addition") but do not carry the answer (32.9 edge: rank 2 in 7/12 `Degenerate` draws, 30/57 clean ones). | Seeds 1-400, edge lane: 14/75 (32.4), 12/75 (32.5), 12/75 (32.8) draws carry the words, and every one of them is a rejection. |
| B-3 | 32.12 never draws the zero matrix, or answers it. See [rank file](linear-algebra-1-rank.md) §8. | No | code |
| B-4 | Resolved, kept for the record: `normalize_answer` deleted every comma, so `[1,23,4]` and `[12,3,4]` graded equal. | No | Fixed by `451bb92` (folds thousands separators only). Re-measured at `451bb92`: `normalize_answer('[1,23,4]') == normalize_answer('[12,3,4]')` is `False`, and the same for `(1,23)`/`(12,3)` and `[−1,23]`/`[−12,3]`. |
| B-5 | DSL traces bracket signed operands (`_par`), as 32.5, 32.6, 32.8 and 32.9 already do. 32.1, 32.2, 32.3, 32.7 and 32.10 fuse signs: `−8+−1·2=−10`, `c2=−−1·−54=−54`. | No (DSL trace only) | §3 records |
| B-12 | 32.1 and 32.3 never draw c = 0. With c = 0 the answer of `v+c·w` is v and the answer of `A+c·B` is A, as the question prints them, so the answer is a copy (REVIEW-1 M-2). | Yes on those draws only: `degenerate: n[-1] == 0` in the four lanes. | Seeds 1-400, all templates: 32.1 24/325 standard and 5/75 edge (29), 32.3 43/325 and 5/75 (48). After the B-1 exclusion: 23 + 5 and 38 + 5 draws are dropped. 32.3 seed 3: `A=[[8,−5],[2,6]], …, c=0` answers `[[8,−5],[2,6]]`. |
| B-13 | Every sibling of a band-32 stage writes its DSL answer, and so its guess, in the canonical notation of STYLE.md §3.1: element separator `, ` (comma and space), vectors `[a, b]`, matrices `[[a, b], [c, d]]`, tuples `(a, b)`, labelled fields `rank = 2, nullity = 1` only if the sibling keeps labels. Today the elements are joined by a bare comma, which is the thousands separator of bands 2-8 (REVIEW-1 M-5). | No: old stages keep the DSL answer as the guess (R3), and the typed comparator reads a comma inside `[ ]` as an element separator (STYLE.md §7). | Seeds 1-400: 6/400 draws of 32.4 and 6/400 of 32.10 have an element after a comma that is three digits long, so the answer reads as a thousands group. 32.4 seed 46: `[[34,−51],[−63,144]]`, where `−63,144` reads as −63144 in bands 2-8. |

B-6 to B-11 are in the [decision lanes file](linear-algebra-1-decision-lanes.md#8-beside-stage-requirements)
and B-3, B-8 to B-10 in the [rank file](linear-algebra-1-rank.md#8-beside-stage-requirements).

## 9. Conventions

The pilot's band-wide conventions C-1 to C-13 are resolved in
[STYLE.md Appendix A.3](../STYLE.md#a3-bands-31) (adopted: C-1, C-3, C-5, C-6,
C-7, C-9, C-10, C-11, C-12; amended: C-2, C-4, C-8, C-13). Family-specific
conventions beyond STYLE.md, band-wide:

- **F-1. Carrier per substage.** ℤ for 32.1, 32.2, 32.3, 32.7, 32.10 (every
  value an integer; `decide +kernel`); ℚ for 32.5, 32.9, 32.12 (`norm_num`,
  `linarith`). Reason: `decide` works on ℤ and fails on ℚ; rank needs a field
  (over ℤ, `IsUnit` of a det-18 matrix is false). Rejected: ℚ everywhere (`decide`
  stops at `instDecidableEqRat … did not reduce`; pilot C-11).
- **F-2. Names (v2: the one names rule, REVIEW-1 M-7).** An object the question
  names by a letter and the statement or program uses once is its literal,
  written in place. An object used two or more times is bound once: in Lean a
  binder `(v : Fin 3 → ℤ)` with `h1 : v = ![…]` and `subst h1` as the first
  tactic; in Python `A = sympy.Matrix(…)`. Consecutive bound objects of one type
  share a binder (`(A B : …)` in v1; no v2 record binds two objects in Lean).
  Where it applies: Lean binds `v` in 32.2 and `A` in 32.9 and 32.12; Python
  binds `A`, `B` (32.4) and nothing in 32.6 (32.8 is Lean since v2.1, and
  32.11 has no Python record since v2.2). Rejected: v1's "every named object is a binder", which bound
  30 objects per file that the statement used once (L68).
- **F-3. The scalar c is `(c : ℤ)`, inline.** c appears once in `v+c·w` and in
  `A+c·B`, so the names rule writes it in place, the same rule as Python (v1
  said "inline in Lean" while the pilot's Python bound it; REVIEW-1 M-7 L68).
  The ascription stays because without it the scalar's type follows the
  literal: `4 • w` elaborates as a ℕ action and `-1 • w` as a ℤ action (both
  checked on the 3070), which is two scalar types for one lane. Rejected: the
  pilot's `(c : ℤ) (hc : c = -1)` binder.
- **F-4. One tactic per line.** `subst h1` and `decide +kernel` are two
  lines, never `subst h1; decide +kernel`. Reason: a `;` join is a second
  layout of the same proof.

Wording numbers (STYLE.md §8.4.1), band-wide. Each is exempt from L30/L31 in
its lane block only. v2 also declared `1 2` for 32.11 (the digits of the names
`c1`, `c2`); v2.1 reads no digit inside a name as a number (STYLE.md §4.3), so
that declaration is gone:

| lane | `wording:` | reason |
|---|---|---|
| 32.5 both lanes | `2` | the `2×2` of `Solve the 2×2 linear system` is the size of the system, which the statement states by having two equations and two variables |

## 10. Open questions for the maintainer

1. **Admitted volume after B-1 and B-12.** Excluding the `Solve this` template
   removes 12-13% of 32.1-32.4, 32.6 and 32.12 draws from the tool channel, and
   c = 0 removes a further 7% of 32.1 and 13% of 32.3. Nothing to decide unless
   the tool channel is short of data.
2. **Admission code.** The `exclude:` and `degenerate:` predicates are the
   contract; the admission code that applies them is not written (STYLE.md
   §6.4). Until it exists, a lane with a predicate has correct records and a
   data path that does not yet drop the bad draws.

## 11. Not verified

- Lint run, v2.2, 2026-09-26 (W-LA), with Lean on the 3070:
  `OMP_NUM_THREADS=1 flock /tmp/olympiad-phaseB-local.lock ./.venv/bin/python scripts/trace_design/lint_records.py band-32-linear-algebra/linear-algebra-1.md band-32-linear-algebra/linear-algebra-1-rank.md band-32-linear-algebra/linear-algebra-1-decision-lanes.md --jobs 1`
  printed `SUMMARY FAIL (v2 rules): admissible records 87 (87 pass, 0 fail;
  python 12/12, lean 75/75), beside design exemplars (NOT admissible) 10/10,
  controls 0/0, violations 1`, exit 1. It kernel-checked 186 Lean bodies with
  their `u`, exclusivity and hole-type theorems, and 719 L86 probes (one
  emitted record per outcome, bind line and question template). The one
  violation is L66 on 32.8: `exclude: search('Compute the inverse', q)`
  rejects 352/400 draws, and REVIEW-2 M-14 needs a maintainer ruling in STYLE §0
  for that. None exists; S22 escalates it (decision-lanes §10 item 1). The
  v2.1 runs below are history.
- Lint run, the gate for the three band-32 files, v2.1, 2026-09-26 (W2E):
  `OMP_NUM_THREADS=1 flock /tmp/olympiad-phaseB-local.lock ./.venv/bin/python scripts/trace_design/lint_records.py --jobs 2 --no-cache`
  on the three files together printed `SUMMARY PASS (v2 rules): admissible
  records 95 (95 pass, 0 fail; python 20/20, lean 75/75), beside design
  exemplars (NOT admissible) 0/0, controls 0/0, violations 0`, exit 0. The run
  kernel-checks every Lean body, every `u` theorem and every `refute:` theorem
  on the 3070, and runs every program twice. What it proves is the records; it
  does not prove the claims marked unverified below.
- v2.1 changed no record of this file: it merged each substage's two lane
  blocks into one (L53) and dropped 32.11's `wording: 1 2` (band-wide table).
  The worst-case token counts of §5 were re-measured over the admitted draws
  of seeds 1-400 with W2E's compiler and are unchanged.
- The v2 Lean forms were checked on the records of §5 only (36 records, every
  lane, both sizes of 32.7), not on every admitted draw of seeds 1-400 as the
  v1 probe was. The forms differ from v1 only in inlining literals, and
  `decide +kernel` closes the same closed terms, so a failure on another draw
  is unlikely, but it was not run.
- The predicate counts are over seeds 1-400 at difficulty 1.0 only.
- Kernel time is the linter's measurement (wall minus the import floor), not a
  profiler trace.
- No `compile()` exists. The bodies were rendered from the question by a
  script for this migration, not by the Spec 02 compiler.
- No model was trained or evaluated on any of these records.
