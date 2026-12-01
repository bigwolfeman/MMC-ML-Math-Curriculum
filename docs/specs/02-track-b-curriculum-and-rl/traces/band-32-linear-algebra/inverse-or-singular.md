# Trace family: linear_algebra.inverse_or_singular

Status: new half-drop sibling family (STYLE.md v2.2, 2026-09-27); the lint result is in §11.

Op lanes: migrated (W-LA, Spec 03 T-607, 2026-10-01). Every lane block below states `op:` lines (STYLE §8.5; Lean value ops in `ops/lean_analysis.py`, Lean verdict ops in `ops/lean_analysis_verdict.py`) or `why-raw:` naming the op it misses, except a `beside` lane (§6.3: not admissible data). A statement, proof or program quoted in the prose below describes the template lane the op lane replaced; the records are re-rendered from the op lanes.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: HD-A. Date: 2026-09-27.

This family is the half-drop sibling of 32.8 `stage32_inverse` and
`stage32_inverse_edge` (maintainer ruling 2026-09-27; the old stage is not edited,
ruling R1). In 32.8 the invertible lane says `Compute the inverse A⁻¹ of the
2×2 matrix.` and the singular lane `Compute the inverse A⁻¹.`, so every
template that carries this `q_core` tells the verdict before any arithmetic;
the lanes' `exclude:` predicate dropped those 352 of 400 draws
([linear-algebra-1-decision-lanes.md §8 B-7](linear-algebra-1-decision-lanes.md#8-beside-stage-requirements),
lint L66, REVIEW-2 M-14), and the 48 it kept were 36 invertible and 12
singular. The sibling asks one question for both outcomes, from one bank of
five templates, each of which names both answer forms (the inverse, or
`singular`), and draws the two outcomes half and half. The mathematics is the
parent's: det A decides invertibility, and A⁻¹ = adj(A)/det A. No admission
predicate drops a draw.

## 1. Substages covered

| id | name | generator | beside_of | lanes |
|---|---|---|---|---|
| 32.14 | Inverse or Singular, One Wording | `inverse_or_singular_32_14` (`generators/beside_siblings/halfdrop_hd_a.py`) | 32.8 | `inverse_or_singular` |

Draw mix: half invertible (entries uniform in [−9, 9], det ≠ 0), half singular
(rows s·(p, q) and t·(p, q) with entries in [−9, 9], not the zero matrix; a
zero first row happens when s = 0).

```coverage
module: beside_siblings/halfdrop_hd_a.py
stages: 32.14
stage | lane | tool | status | note
32.14 | inverse_or_singular | lean | record | one `value verdict` block: `A * ?1 = 1` or `¬ IsUnit A` (STYLE.md §5.6), the same forms as 32.8; no admission predicate
```

## 2. Tool

`lean`. Band 32 is in 31-84, where a lane is Lean when it passes the probe
(STYLE.md §6.1). The lane is one template group with two outcomes, and both
have a pinning statement: the inverse as the hole of `A * v = 1` (a one-sided
inverse over a field is the inverse, STYLE.md §5.6), and the label `singular`
as `¬ IsUnit A`. `A⁻¹ = v` is not used: at a singular A it holds for the junk
value 0 (STYLE.md §5.4).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 32.14 --seeds 1 2`,
SmolLM2 token counts as printed.

```text
===== seed 1  tokens 358  answer '[[−1/8, −1/48], [−1/8, 7/48]]'
Is A = [[−7, −1], [−6, 6]] invertible? Give its inverse, or singular if it has none.
<|S|>
<|0|> given: A=[[−7, −1], [−6, 6]]
<|1|> goal: A⁻¹ or singular
<|2|> route: inverse
<|3|> eval: det=(−7)·6−(−1)·(−6)=−42−6=−48
<|4|> gate: det=−48≠0 → invertible
<|5|> rw: adj(A)=[[6, −(−1)], [−(−6), −7]]=[[6, 1], [6, −7]]
<|6|> eval: A⁻¹ row 1=[6÷(−48), 1÷(−48)]=[−1/8, −1/48]
<|7|> eval: A⁻¹ row 2=[6÷(−48), −7÷(−48)]=[−1/8, 7/48]
<|8|> check: A·A⁻¹ diag=[(−7)·(−1/8)+(−1)·(−1/8), (−6)·(−1/48)+6·(7/48)]=[1, 1] ✓
<|9|> answer: [[−1/8, −1/48], [−1/8, 7/48]]
<|/S|>
<|A|>
[[−1/8, −1/48], [−1/8, 7/48]]
<|/A|>
```

```text
===== seed 2  tokens 168  answer 'singular'
Let A = [[−3, −8], [−3, −8]]. Give A⁻¹, or singular if A is not invertible.
<|S|>
<|0|> given: A=[[−3, −8], [−3, −8]]
<|1|> goal: A⁻¹ or singular
<|2|> route: inverse
<|3|> eval: det=(−3)·(−8)−(−8)·(−3)=24−24=0
<|4|> gate: det=0 → singular
<|5|> eval: k=(−3)÷(−3)=1
<|6|> check: R2=1·R1=[−3, −8]=[−3, −8] ✓
<|7|> answer: singular
<|/S|>
<|A|>
singular
<|/A|>
```

## 4. Instance and IR

- `A : ℚ^{2×2}` with integer entries; `det := a₁₁a₂₂ − a₁₂a₂₁`.
- `ans := adj(A)/det` when `det ≠ 0`, else `singular`.
- `answer_type`: matrix or label; comparator `type: matrix`, label `singular`.
- `cert_payload` carries `a`; the oracle
  (`certification/oracles/beside_families_hd_a.py`) row-reduces [A | I].

## 5. Tool records

A is written in place (used once, over ℚ). The value proof evaluates the
product with `Matrix.mul_fin_two` and folds the identity back with
`← Matrix.one_fin_two`; the label proof reduces `IsUnit` to the determinant.
At a value record the linter refutes `singular` with the record's det; at a
label record it refutes every `A * v = 1` by taking det of both sides. These
are the 32.8 forms, kernel-checked there on its admitted draws. Largest admitted record of seeds 1-400: seed 261, 170 tokens.

```lane
stage: 32.14
lane: inverse_or_singular
tool: lean
kind: value verdict
type: matrix
hole-type: Matrix (Fin 2) (Fin 2) ℚ
type: singular => label
op: inverse_or_singular(d1)
```

```record
stage: 32.14
lane: inverse_or_singular
seed: 1
source: sampler
tool: lean
kind: value
tokens: 161
---
Is A = [[−7, −1], [−6, 6]] invertible? Give its inverse, or singular if it has none.
<|tool|>lean
import Mathlib
theorem t : (!![-7, -1; -6, 6] : Matrix (Fin 2) (Fin 2) ℚ) * !![-1 / 8, -1 / 48; -1 / 8, 7 / 48] = 1 := by
  norm_num [Matrix.mul_fin_two, ← Matrix.one_fin_two]
<|/tool|>
<|A|>[[−1/8, −1/48], [−1/8, 7/48]]<|/A|><|endoftext|>
```

```record
stage: 32.14
lane: inverse_or_singular
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 117
---
Let A = [[−3, −8], [−3, −8]]. Give A⁻¹, or singular if A is not invertible.
<|tool|>lean
import Mathlib
theorem t : ¬ IsUnit (!![-3, -8; -3, -8] : Matrix (Fin 2) (Fin 2) ℚ) := by
  norm_num [Matrix.isUnit_iff_isUnit_det, Matrix.det_fin_two_of]
<|/tool|>
<|A|>singular<|/A|><|endoftext|>
```

```record
stage: 32.14
lane: inverse_or_singular
seed: 38
source: sampler
tool: lean
kind: verdict
tokens: 114
---
Is A = [[0, 0], [−6, −7]] invertible? Give its inverse, or singular if it has none.
<|tool|>lean
import Mathlib
theorem t : ¬ IsUnit (!![0, 0; -6, -7] : Matrix (Fin 2) (Fin 2) ℚ) := by
  norm_num [Matrix.isUnit_iff_isUnit_det, Matrix.det_fin_two_of]
<|/tool|>
<|A|>singular<|/A|><|endoftext|>
```

```record
stage: 32.14
lane: inverse_or_singular
seed: 261
source: sampler
tool: lean
kind: value
tokens: 170
---
Invert A = [[−9, −4], [−8, 8]] over ℚ. If A has no inverse, the answer is singular.
<|tool|>lean
import Mathlib
theorem t : (!![-9, -4; -8, 8] : Matrix (Fin 2) (Fin 2) ℚ) * !![-1 / 13, -1 / 26; -1 / 13, 9 / 104] = 1 := by
  norm_num [Matrix.mul_fin_two, ← Matrix.one_fin_two]
<|/tool|>
<|A|>[[−1/13, −1/26], [−1/13, 9/104]]<|/A|><|endoftext|>
```

```record
stage: 32.14
lane: inverse_or_singular
seed: 289
source: sampler
tool: lean
kind: value
tokens: 167
---
Find the inverse of A = [[−4, −7], [5, −9]] over the rationals, or answer singular if A has no inverse.
<|tool|>lean
import Mathlib
theorem t : (!![-4, -7; 5, -9] : Matrix (Fin 2) (Fin 2) ℚ) * !![-9 / 71, 7 / 71; -5 / 71, -4 / 71] = 1 := by
  norm_num [Matrix.mul_fin_two, ← Matrix.one_fin_two]
<|/tool|>
<|A|>[[−9/71, 7/71], [−5/71, −4/71]]<|/A|><|endoftext|>
```

## 6. Contract check

The question gives A and asks for A⁻¹ or `singular`, with the same five
templates for both outcomes (the tests check that the masked template sets of
the two outcomes are equal). The trace computes det A first; det = 0 leads to
`singular` with the row relation R2 = k·R1 (k the ratio of the first nonzero
entry of R1) or R1 = 0, and det ≠ 0 leads to adj(A), the two rows of
adj(A)/det, and the diagonal of A·A⁻¹. Each branch is a function of the
entries. No draw prints its answer: the label is in every question, which is
what makes it a choice and not a tell.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

This family is itself the sibling of decision-lanes §8 B-7 for 32.8. It has
no defect that needs a further sibling.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|

## 9. Conventions

- The label is `singular` (STYLE.md §3.1 sibling notation has no fixed label
  for a non-invertible matrix; 32.8's `rejected:singular_matrix` is DSL
  notation of the old stage).

## 10. Open questions for the maintainer

None.

## 11. Not verified

Lint (HD-A, 2026-09-27, STYLE v2.2 linter, Lean on the 3070): `lint_records.py --jobs 2` over the four HD-A sibling files (band-15-combinatorics/regular-graph-handshake.md, band-16-23-number-theory/zero-term-square.md, band-32-linear-algebra/inverse-or-singular.md, band-24-27-proof-machinery/halfdrop-siblings-hd-a.md) printed `SUMMARY PASS (v2 rules): admissible records 28 (28 pass, 0 fail; python 0/0, lean 28/28)`, violations 0, exit 0. The L86 probes kernel-checked one emitted record per (outcome, bind line, question template) that no exemplar covers (50 in the run).

With linear-algebra-1.md, linear-algebra-1-decision-lanes.md and linear-algebra-1-rank.md in the same run (the parent lanes now `beside`): `SUMMARY PASS`, admissible records 86 (python 12/12, lean 74/74), beside exemplars 12/12, violations 0, exit 0.

Admission: `admission admit --bands 15-32 --stages 15.20,16.25,32.14,25.21,25.22 --seeds 1-400 --tools lean --workers 2 --lean-jobs 2`: 2,000 draws, 2,000 admitted, 0 rejects, exemplars 28 match; 32.14: `inverse_or_singular` 400/400 admitted (186 inverses, 214 `singular`), drop share 0%.

Gates (`sibling_gates.py 32.14 --seeds 400`): 384 distinct instances, 187 distinct answers, modal answer 53.5% (`singular`; drawn with probability 1/2), a numeric answer in the question 0/186, the label in the question 214/214 (every template names it), collisions 0 and 0, one op sequence per (template, branch) with the branches `det≠0`, `det=0`, `det=0,R1=0`, DSL record at most 380 SmolLM2 and 418 StarCoder2 tokens (392 and 430 over seeds 1-4000).

Tests: `pytest tests/generators/test_halfdrop_siblings_hd_a.py` 46 passed; seven mutations of the generator and oracle (scratch copy) were each caught by a failing test.

Not verified:

- The linear-algebra-1-decision-lanes.md status line still names the 32.8 L66 violation; this change moved the lanes to `beside` and did not edit that line (only the two lanes' rows and their §5.3 subsection).
- The review-only rules of STYLE.md §10 (shortest faithful form) are not machine-checked.
- Learnability: no model was trained on this stage; the gates measure the data, not what a model learns from it.
- The stage is not in any schedule (configs/curriculum/*); `tests/curriculum/test_schedule_compose.py` and `tests/training/test_hydra_stage1_runtime.py` fail until the orchestrator wires the new-data schedule.
