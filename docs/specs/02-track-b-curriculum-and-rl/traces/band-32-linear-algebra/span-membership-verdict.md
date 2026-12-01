# Trace family: linear_algebra.span_membership_verdict

Status: new sibling family, migrated to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, W-SIB); the lint result is in §11.

Op lanes: migrated (W-LA, Spec 03 T-607, 2026-10-01). Every lane block below states `op:` lines (STYLE §8.5; Lean value ops in `ops/lean_analysis.py`, Lean verdict ops in `ops/lean_analysis_verdict.py`) or `why-raw:` naming the op it misses, except a `beside` lane (§6.3: not admissible data). A statement, proof or program quoted in the prose below describes the template lane the op lane replaced; the records are re-rendered from the op lanes.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: SIB-BESIDE. Date: 2026-09-26.

This family is the corrected sibling of 32.11 `stage32_span_membership`
(maintainer ruling R1: the old stage is not edited). It meets
[linear-algebra-1-decision-lanes.md §8 B-11](linear-algebra-1-decision-lanes.md#8-beside-stage-requirements),
option (a): the question asks yes or no only, so the answer is unique on every
draw, and the dependent-column "yes" draws that 32.11 drops at admission are
kept. That closes the shortcut [M9-COST-V2](../M9-COST-V2.md) §5 measured on
32.11 (on dependent columns, `yes` is 35% of DSL answers and 1.9% after a
Python phrase), for this stage: no draw of 32.13 is dropped.

## 1. Substages covered

| id | name | generator | beside_of | lanes |
|---|---|---|---|---|
| 32.13 | Span Membership Verdict | `span_membership_verdict_32_13` (`generators/beside_siblings/linear_algebra_32.py`) | 32.11 | `span_membership_verdict` |

Draw mix: a quarter independent columns (always `yes`), a quarter dependent
columns with the target on the line (`yes`), half dependent columns with the
target off the line (`no`). Entries of c1, c2 are in [−6, 6] (c2 = k·c1 with
k in [−3, 3] ∖ {0} when dependent), the target in [−9, 9] (or m·c1 on the
line). c1 is never the zero vector.

```coverage
module: beside_siblings/linear_algebra_32.py
stage | lane | tool | status | note
32.13 | span_membership_verdict | lean | record | verdict table P / ¬ P; `yes` by the DSL witness, `no` by the two coordinate equations and `linarith`
```

## 2. Tool

`lean`. Band 32 is in 31-84, where a lane is Lean when it passes the probe
(STYLE.md §6.1). 32.11 went to Python because its answer had two shapes with
different hole counts (`yes,c=(s,u)` and `no,det_t=e`). The sibling's answer
is a verdict, and both verdicts have a statement: `∃ s u : ℚ, s • c1 + u • c2
= target` and its negation, a `P` / `¬ P` table with no hypotheses. The `yes`
proof supplies the witness the DSL trace computes (Cramer's rule, or the
multiplier m with u = 0); the `no` proof reads the two coordinate equations and
closes by `linarith`.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 32.13 --seeds 1 2 4 --payload`
(cert_payload lines omitted), SmolLM2 token counts as printed.

```text
===== seed 1  tokens 237  answer 'no'
Given c1 = [6, 6], c2 = [−18, −18], target = [−1, −6], is target = s·c1 + u·c2 for some rational s and u? Answer yes or no.
<|S|>
<|0|> given: c1=[6, 6], c2=[−18, −18], target=[−1, −6]
<|1|> goal: ∃ s,u∈ℚ: s·c1+u·c2=target?
<|2|> route: span
<|3|> eval: det[c1|c2]=6·(−18)−6·(−18)=0
<|4|> gate: det=0 → span=line(c1)
<|5|> eval: det[c1|target]=6·(−6)−6·(−1)=−30
<|6|> eq_iff: target∈span ↔ det[c1|target]=0
<|7|> check: −30≠0 → no ✓
<|8|> answer: no
<|/S|>
<|A|>
no
<|/A|>
```

```text
===== seed 2  tokens 270  answer 'yes'
With c1 = [−1, −4] and c2 = [5, 6], can target = [0, −1] be written as s·c1 + u·c2 with s, u rational?
<|S|>
<|0|> given: c1=[−1, −4], c2=[5, 6], target=[0, −1]
<|1|> goal: ∃ s,u∈ℚ: s·c1+u·c2=target?
<|2|> route: span
<|3|> eval: det[c1|c2]=(−1)·6−(−4)·5=14
<|4|> gate: det=14≠0 → unique (s,u)
<|5|> eval: s=(0·6−(−1)·5)÷14=5÷14=5/14
<|6|> eval: u=((−1)·(−1)−(−4)·0)÷14=1÷14=1/14
<|7|> check: (5/14)·c1+(1/14)·c2=[0, −1]=target ✓
<|8|> answer: yes
<|/S|>
<|A|>
yes
<|/A|>
```

```text
===== seed 4  tokens 255  answer 'yes'
Are there rational numbers s and u with s·c1 + u·c2 = target? Data: c1 = [5, 0], c2 = [−10, 0], target = [−15, 0].
<|S|>
<|0|> given: c1=[5, 0], c2=[−10, 0], target=[−15, 0]
<|1|> goal: ∃ s,u∈ℚ: s·c1+u·c2=target?
<|2|> route: span
<|3|> eval: det[c1|c2]=5·0−0·(−10)=0
<|4|> gate: det=0 → span=line(c1)
<|5|> eval: det[c1|target]=5·0−0·(−15)=0
<|6|> eq_iff: target∈span ↔ det[c1|target]=0
<|7|> eval: m=(−15)÷5=−3
<|8|> check: (−3)·c1+0·c2=[−15, 0]=target ✓
<|9|> answer: yes
<|/S|>
<|A|>
yes
<|/A|>
```

## 4. Instance and IR

- `c1, c2, target : ℚ²` (integer entries).
- `det := det[c1|c2]`; when `det ≠ 0`: `s := det[target|c2] / det`,
  `u := det[c1|target] / det`, `ans := yes`; when `det = 0`:
  `e := det[c1|target]`, `ans := yes` if `e = 0` (witness `(m, 0)`, m the
  ratio of the first nonzero component of c1), else `no`.
- `answer_type`: label; comparator `type: label`.
- `cert_payload` carries `c1`, `c2`, `target`, `witness` and `branch`
  (`det≠0`, `det=0,on`, `det=0,off`); the oracle
  (`certification/oracles/beside_siblings.py::_span_membership_verdict`)
  decides membership by row reduction (rank of [c1|c2] against [c1|c2|target])
  and checks the witness.

## 5. Tool records

```lane
stage: 32.13
lane: span_membership_verdict
tool: lean
kind: verdict
type: yes => label
type: no => label
op: search('for c', q) => span_membership(d2, d3, d1)
op: span_membership(d1, d2, d3)
```

```record
stage: 32.13
lane: span_membership_verdict
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 178
---
Given c1 = [6, 6], c2 = [−18, −18], target = [−1, −6], is target = s·c1 + u·c2 for some rational s and u? Answer yes or no.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ s u : ℚ, s • (![6, 6] : Fin 2 → ℚ) + u • ![-18, -18] = ![-1, -6] := by
  rintro ⟨s, u, h1⟩
  have h2 := congrFun h1 0
  have h3 := congrFun h1 1
  dsimp at h2 h3
  linarith
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

```record
stage: 32.13
lane: span_membership_verdict
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 141
---
With c1 = [−1, −4] and c2 = [5, 6], can target = [0, −1] be written as s·c1 + u·c2 with s, u rational?
<|tool|>lean
import Mathlib
theorem t : ∃ s u : ℚ, s • (![-1, -4] : Fin 2 → ℚ) + u • ![5, 6] = ![0, -1] := by
  exact ⟨5 / 14, 1 / 14, by norm_num⟩
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 32.13
lane: span_membership_verdict
seed: 4
source: sampler
tool: lean
kind: verdict
tokens: 139
---
Are there rational numbers s and u with s·c1 + u·c2 = target? Data: c1 = [5, 0], c2 = [−10, 0], target = [−15, 0].
<|tool|>lean
import Mathlib
theorem t : ∃ s u : ℚ, s • (![5, 0] : Fin 2 → ℚ) + u • ![-10, 0] = ![-15, 0] := by
  exact ⟨-3, 0, by norm_num⟩
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 32.13
lane: span_membership_verdict
seed: 196
source: sampler
tool: lean
kind: verdict
tokens: 186
---
Decide whether target = [1, −7] lies in span(c1, c2) for c1 = [−3, 6], c2 = [−6, 12]: are there rationals s, u with s·c1 + u·c2 = target?
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ s u : ℚ, s • (![-3, 6] : Fin 2 → ℚ) + u • ![-6, 12] = ![1, -7] := by
  rintro ⟨s, u, h1⟩
  have h2 := congrFun h1 0
  have h3 := congrFun h1 1
  dsimp at h2 h3
  linarith
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

## 6. Contract check

The question gives c1, c2 and target and asks whether rationals s, u exist.
The trace's shape is fixed by the data: det[c1|c2] is always computed; its
sign of zero decides the branch; on det ≠ 0 the trace solves for (s, u); on
det = 0 it computes det[c1|target], and its zero decides the last lines. The
multiplier m uses the first nonzero component of c1, a fixed rule. The answer
is a verdict with no certificate, so no draw has two correct answers (the
32.11 defect, B-11).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

This family is itself the sibling of decision-lanes §8 B-11. It has no defect
that needs a further sibling.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|

## 9. Conventions

- The question names the coefficients s and u, so the Lean statement's bound
  variables take the question's names (STYLE.md §5.2).

## 10. Open questions for the maintainer

None.

## 11. Not verified

**Admission fix (W-FIX, 2026-09-27).** EMT's full admission (seeds 1-400, Lean) rejected 26 `no` draws: where c1 and c2 are both 0 in one coordinate and the target is not (`c1 = [0, 4]`, `c2 = [0, −12]`, `target = [−7, 8]`), `norm_num at h2 h3` turned that coordinate equation into `False`, closed the goal, and the next tactic failed with "No goals". The `no` proof now unfolds the two coordinate equations with `dsimp at h2 h3`, which unfolds the vector entries by definition and does not evaluate the arithmetic (on seed 7 it leaves `h2 : s * 0 + u * 0 = -7` open, checked with `trace_state` on the 3070), and `linarith` closes every `no` draw. Same token count. Admission 32.13, seeds 1-400, Lean: 400 of 400 admitted (before: 374, 26 lean_rejected).

**v2.2 migration (W-SIB, 2026-09-27).** `lint_records.py --jobs 2` with the other files of W-SIB's set (seven sibling files and band-09-geometry/beside-claims.md), STYLE v2.2 linter, Lean on the 3070: this file lean 4/4 pass, and all 6 L86 probes pass. Hand fix: the `yes` witness `(s, u)` is two computed slots, Cramer's rule when `det[c1|c2] ≠ 0`, else `(m, 0)` with `m` the ratio of the first nonzero component of c1, the rule the DSL trace uses; the signature binds the six entries one by one (`#1`-`#6`) so the computed slots can read them. The older lint notes below refer to the v2.1 file and are kept as history.

Lint: `lint_records.py band-15-combinatorics/domino-region-tiling.md band-32-linear-algebra/span-membership-verdict.md --jobs 1`,
run with the v2.1 linter of HEAD `d231276` (the working tree's linter is
mid-migration to v2.2 by S22), printed `SUMMARY PASS (v2 rules): admissible
records 8 (8 pass, 0 fail; python 0/0, lean 8/8)`. This file is written in
v2.1 and still needs S22's v2.2 migration (`bind:`, `proof:`, `type:`); the
`yes` proof carries the witness the DSL trace computes, which a v2.2
`proof:` template needs as computed slots.

Not verified:
- Only the four records here were kernel-checked; the `yes` witness of every
  draw is checked in Python by the oracle and the tests, not in Lean.
- The review-only rules of STYLE.md §10 (shortest faithful form).
