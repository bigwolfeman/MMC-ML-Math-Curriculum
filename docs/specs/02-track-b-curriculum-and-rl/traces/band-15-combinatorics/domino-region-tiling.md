# Trace family: combinatorics.domino_region_tiling

Status: new sibling family, migrated to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, W-SIB); the lint result is in §11.

Lean op lanes: migrated (Spec 03 T-608, W-VD, 2026-10-01). The lane block is an op lane
(`domino_region_tiling`, `tool_records/ops/lean_counting.py`) that writes the template's statements and
proofs. It decides the label from the question by an exact tiling search and refuses a draw whose guess
names the other label, and it needs W-LA's verdict routing in `ops/lean.py`.

Smaller records (W-15, 2026-10-06, maintainer 2026-10-05 "make it smaller"): every record was over 512 trained
tokens (`not possible` 1,022-1,027, `possible` 531-534 at every board size, measured on the admitted rows of
seeds 1-400), because both proofs had a fixed length: the instance size did not move them. The op now
writes `possible` as the scan's domino list (its length grows with the board) and `not possible` as the
±1 colour sum (one per-domino fact instead of two counts), and the generator draws boards of 8 to 20
squares (was 30). Longest records over seeds 1-400: `possible` 396, `not possible` 484 trained tokens (admitted rows: 345-396 and 481-484).
Lint after the Lean migration (W-VD, 2026-10-02, HEAD 4a5ff38 plus W-LA's verdict routing; the four band-15
files with the five band-24-27 files): SUMMARY PASS (v2 rules), admissible records 326 (lean 269/269),
controls 24/24, violations 0.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: SIB-BESIDE. Date: 2026-09-26.

This family is the corrected sibling of 15.5 `domino_coloring_obstruction`
(maintainer ruling R1: the old stage is not edited). It meets
[strategy.md §8 B-1 and B-3](strategy.md#8-beside-stage-requirements): the
question states the region, the answer `possible` is given only with a tiling,
`not possible` only with unequal colour classes, and the two verdicts are drawn
50/50. Its lane block and statement templates are the L14 design of
[strategy.md §5](strategy.md), now emitted by a generator.

## 1. Substages covered

| id | name | generator | beside_of | lanes |
|---|---|---|---|---|
| 15.19 | Domino Tiling of a Stated Region | `domino_region_tiling_15_19` (`generators/beside_siblings/combinatorics_15.py`) | 15.5 | `domino_region_tiling` |

The board is the lattice squares (x, y) with 0 ≤ x ≤ a, 0 ≤ y ≤ b,
1 ≤ a, b ≤ 5 and 8 to 20 squares (30 until W-15), minus two squares. The generator labels a
draw by one of two rules and rejects every other draw (§6).

```coverage
module: beside_siblings/combinatorics_15.py
stage | lane | tool | status | note
15.19 | domino_region_tiling | lean | record | verdict table P / ¬ P; `possible` by the canonical scan's domino list (strategy.md §9 F-10), `not possible` by the ±1 colour sum; within 512 since W-15 (longest of seeds 1-400: 484 trained tokens)
```

## 2. Tool

`lean` (band 15; STYLE.md §6.1 bands 9-30). Both verdicts have a statement:
the existence of a domino set that is pairwise disjoint and covers the region,
and its negation. The table is `P` / `¬ P`, so each record's own proof refutes
the other label, and the signature carries no hypothesis, so no `witness:` is
needed.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 15.19 --seeds 1 2 --payload`
(cert_payload lines omitted), SmolLM2 token counts as printed.

```text
===== seed 1  tokens 297  answer 'not possible'
Take the squares (x, y) with 0 ≤ x ≤ 1 and 0 ≤ y ≤ 3, and delete (0, 1) and (0, 3). Decide whether dominoes can tile what is left: possible or not possible?
<|S|>
<|0|> given: R=[0,1]×[0,3]∖{(0,1),(0,3)}
<|1|> goal: domino tiling of R?
<|2|> route: coloring_invariant
<|3|> inv: c(x,y)=(x+y) \bmod 2; |D∩{c=0}|=|D∩{c=1}|=1 ∀ domino D
<|4|> eval: N=(1+1)·(3+1)=8
<|5|> eval: c=0: ⌈8/2⌉=4; c=1: 8−4=4
<|6|> eval: c(0,1)=(0+1) \bmod 2=1; c(0,3)=(0+3) \bmod 2=1
<|7|> eval: c=0: 4−0=4; c=1: 4−2=2
<|8|> check: 4≠2 → not possible ✓
<|9|> answer: not possible
<|/S|>
<|A|>
not possible
<|/A|>
```

```text
===== seed 2  tokens 366  answer 'possible'
Take the squares (x, y) with 0 ≤ x ≤ 1 and 0 ≤ y ≤ 5, and delete (0, 2) and (1, 4). Decide whether dominoes can tile what is left: possible or not possible?
<|S|>
<|0|> given: R=[0,1]×[0,5]∖{(0,2),(1,4)}
<|1|> goal: domino tiling of R?
<|2|> route: coloring_invariant
<|3|> inv: c(x,y)=(x+y) \bmod 2; |D∩{c=0}|=|D∩{c=1}|=1 ∀ domino D
<|4|> eval: N=(1+1)·(5+1)=12
<|5|> eval: c=0: ⌈12/2⌉=6; c=1: 12−6=6
<|6|> eval: c(0,2)=(0+2) \bmod 2=0; c(1,4)=(1+4) \bmod 2=1
<|7|> eval: c=0: 6−1=5; c=1: 6−1=5
<|8|> gate: 5=5 → canonical scan
<|9|> wit: x=0: (0,0)↑, (0,3)↑, (0,5)→
<|0|> wit: x=1: (1,0)↑, (1,2)↑
<|1|> check: 5·2=10=12−2 ✓
<|2|> answer: possible
<|/S|>
<|A|>
possible
<|/A|>
```

## 4. Instance and IR

- `a, b : ℕ` (the board sides), `r1, r2 : ℤ × ℤ` (the removed squares, in
  lexicographic order), `R := ([0, a] × [0, b]) ∖ {r1, r2}`.
- `even := |{(x, y) ∈ R : (x + y) mod 2 = 0}|`, `odd := |R| − even`.
- `ans := not possible` when `even ≠ odd`; `ans := possible` when
  `even = odd` and the scan of strategy.md §9 F-10 covers R; no draw otherwise.
- `answer_type`: label; comparator `type: label`.
- The generator puts `a`, `b`, `removed`, `tiling` (the scan's dominoes, anchor
  and direction) and `branch` (`<label>:cols=<a+1>`) on `cert_payload`; the
  oracle (`certification/oracles/beside_siblings.py::_domino_region_tiling`)
  recounts the colours and checks the tiling is an exact disjoint cover.

## 5. Tool records

The lane block is strategy.md L14 with the stage and lane of the sibling. A
domino is an anchor square and a direction (`true` = to the right, `false` =
upward).

`possible` (W-15) is proved by the canonical scan's tiling, written as the
set of its dominoes in scan order, and `decide +kernel` checks that they are
pairwise disjoint and cover the region. The list grows with the board: 20
squares give at most 9 dominoes. History: v2.1 wrote this list; v2.2 (W-SIB)
replaced it by one `List.foldl` that ran the scan inside Lean, because a
`proof:` template line could not emit a list of varying length. The fold had
one length for every board, so every `possible` record was 531 to 534 trained
tokens. The op writes the list again, since an op is not a template.

`not possible` (W-15) is proved by the colour sum: weigh each square +1 when
x + y is even and −1 when it is odd. Over the region the sum is the sum over
the dominoes (`Finset.sum_biUnion` with the disjointness hypothesis), each
domino sums to 0 (one square of each colour: `simp`, `split_ifs`, `omega`
over the two directions), and `decide +kernel` evaluates the region's sum,
which is not 0. The earlier proof stated two per-domino colour counts and the
two region counts (1,022 to 1,027 trained tokens at every board size).

Bind lines: the template "Remove the squares ... from the board" states the
two removed squares first, so it binds them from `s1`-`s4` and the board from
`s5`-`s8`; every other template states the board first.

```lane
stage: 15.19
lane: domino_region_tiling
tool: lean
kind: verdict
type: possible => label
type: not possible => label
op: search('from the board', q) => domino_region_tiling(n5, n6, n7, n8, n1, n2, n3, n4)
op: domino_region_tiling(n1, n2, n3, n4, n5, n6, n7, n8)
```

```record
stage: 15.19
lane: domino_region_tiling
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 455
---
Take the squares (x, y) with 0 ≤ x ≤ 1 and 0 ≤ y ≤ 3, and delete (0, 1) and (0, 3). Decide whether dominoes can tile what is left: possible or not possible?
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ D : Finset ((ℤ × ℤ) × Bool), (∀ d ∈ D, ∀ e ∈ D, d ≠ e → Disjoint ({d.1, d.1 + if d.2 then (1, 0) else (0, 1)} : Finset (ℤ × ℤ)) {e.1, e.1 + if e.2 then (1, 0) else (0, 1)}) ∧ D.biUnion (fun d : (ℤ × ℤ) × Bool => {d.1, d.1 + if d.2 then (1, 0) else (0, 1)}) = (Finset.Icc 0 1 ×ˢ Finset.Icc 0 3) \ {(0, 1), (0, 3)} := by
  rintro ⟨D, h1, h2⟩
  have h3 := congrArg (fun s : Finset (ℤ × ℤ) => ∑ c ∈ s, if (c.1 + c.2) % 2 = 0 then (1 : ℤ) else -1) h2
  rw [Finset.sum_biUnion h1, Finset.sum_eq_zero fun (d : (ℤ × ℤ) × Bool) _ => ?_] at h3
  · exact absurd h3 (by decide +kernel)
  rcases d with ⟨⟨x, y⟩, _ | _⟩ <;> simp <;> split_ifs <;> omega
<|/tool|>
<|A|>not possible<|/A|><|endoftext|>
```

```record
stage: 15.19
lane: domino_region_tiling
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 334
---
Take the squares (x, y) with 0 ≤ x ≤ 1 and 0 ≤ y ≤ 5, and delete (0, 2) and (1, 4). Decide whether dominoes can tile what is left: possible or not possible?
<|tool|>lean
import Mathlib
theorem t : ∃ D : Finset ((ℤ × ℤ) × Bool), (∀ d ∈ D, ∀ e ∈ D, d ≠ e → Disjoint ({d.1, d.1 + if d.2 then (1, 0) else (0, 1)} : Finset (ℤ × ℤ)) {e.1, e.1 + if e.2 then (1, 0) else (0, 1)}) ∧ D.biUnion (fun d : (ℤ × ℤ) × Bool => {d.1, d.1 + if d.2 then (1, 0) else (0, 1)}) = (Finset.Icc 0 1 ×ˢ Finset.Icc 0 5) \ {(0, 2), (1, 4)} := by
  exact ⟨{((0, 0), false), ((0, 3), false), ((0, 5), true), ((1, 0), false), ((1, 2), false)}, by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>possible<|/A|><|endoftext|>
```

```record
stage: 15.19
lane: domino_region_tiling
seed: 4
source: sampler
tool: lean
kind: verdict
tokens: 333
---
Remove the squares (0, 1) and (1, 1) from the board of squares (x, y) with 0 ≤ x ≤ 3, 0 ≤ y ≤ 2. Is it possible to tile the rest with dominoes?
<|tool|>lean
import Mathlib
theorem t : ∃ D : Finset ((ℤ × ℤ) × Bool), (∀ d ∈ D, ∀ e ∈ D, d ≠ e → Disjoint ({d.1, d.1 + if d.2 then (1, 0) else (0, 1)} : Finset (ℤ × ℤ)) {e.1, e.1 + if e.2 then (1, 0) else (0, 1)}) ∧ D.biUnion (fun d : (ℤ × ℤ) × Bool => {d.1, d.1 + if d.2 then (1, 0) else (0, 1)}) = (Finset.Icc 0 3 ×ˢ Finset.Icc 0 2) \ {(0, 1), (1, 1)} := by
  exact ⟨{((0, 0), true), ((0, 2), true), ((2, 0), false), ((2, 2), true), ((3, 0), false)}, by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>possible<|/A|><|endoftext|>
```

```record
stage: 15.19
lane: domino_region_tiling
seed: 288
source: sampler
tool: lean
kind: verdict
tokens: 457
---
A board has the squares (x, y) with 0 ≤ x ≤ 1 and 0 ≤ y ≤ 5. The squares (1, 0) and (1, 4) are removed. Is a domino tiling of the remaining squares possible?
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ D : Finset ((ℤ × ℤ) × Bool), (∀ d ∈ D, ∀ e ∈ D, d ≠ e → Disjoint ({d.1, d.1 + if d.2 then (1, 0) else (0, 1)} : Finset (ℤ × ℤ)) {e.1, e.1 + if e.2 then (1, 0) else (0, 1)}) ∧ D.biUnion (fun d : (ℤ × ℤ) × Bool => {d.1, d.1 + if d.2 then (1, 0) else (0, 1)}) = (Finset.Icc 0 1 ×ˢ Finset.Icc 0 5) \ {(1, 0), (1, 4)} := by
  rintro ⟨D, h1, h2⟩
  have h3 := congrArg (fun s : Finset (ℤ × ℤ) => ∑ c ∈ s, if (c.1 + c.2) % 2 = 0 then (1 : ℤ) else -1) h2
  rw [Finset.sum_biUnion h1, Finset.sum_eq_zero fun (d : (ℤ × ℤ) × Bool) _ => ?_] at h3
  · exact absurd h3 (by decide +kernel)
  rcases d with ⟨⟨x, y⟩, _ | _⟩ <;> simp <;> split_ifs <;> omega
<|/tool|>
<|A|>not possible<|/A|><|endoftext|>
```

## 6. Contract check

The question states the board (both sides) and the two removed squares, so
the region is fixed. The trace's shape is fixed by the region: the colour
count lines always appear; the branch (`≠` or `=`) is computed from the
counts; on `=` the scan is a deterministic function of the region (lexicographic
order, upward before rightward), and the trace writes one `wit:` line per
column x = 0..a, so the line count is a function of `a`. No hidden choice.

Rejected draws: a region with equal colour classes where the scan gets stuck.
Such a region is often tileable, but the scan does not find the tiling, so no
canonical witness exists and the draw is redrawn (strategy.md §8 B-1).

The labels `possible` / `not possible` are asked by every template ("Is ...
possible?").

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

This family is itself the sibling of strategy.md §8 B-1 and B-3. It has no
defect that needs a further sibling.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|

## 9. Conventions

None beyond strategy.md §9 F-10 (the canonical scan) and the L14 statement.

## 10. Open questions for the maintainer

None.

## 11. Not verified

**W-15 (2026-10-06).** Admission of band 15 (`--tools lean,python`, seeds 1-400) before and after on HEAD 80bfe30: 400 = 400 admitted 15.19 rows, every body changed (the two proofs), 144 questions changed (the smaller boards), 0 answers changed, 0 non-empty responses, rows over 512 trained tokens 400 -> 0 (`possible` 345-396, `not possible` 481-484). Lint of the four band-15 files: SUMMARY PASS. Not verified: boards over 20 squares are no longer drawn, so the proofs are kernel-checked only up to 20 squares (the 30-square explicit list was checked once by hand, 0.6 s of kernel time).

**v2.2 migration (W-SIB, 2026-09-27).** `lint_records.py --jobs 2` with the other files of W-SIB's set (seven sibling files and band-09-geometry/beside-claims.md), STYLE v2.2 linter, Lean on the 3070: this file lean 4/4 pass, and all 8 L86 probes pass (both labels on every question template). Hand fixes: §5 (the fold, the computed counts, the bind line for "Remove the squares ..."). Not verified: Lean on every admitted draw; the fold on the largest board of every template (the 30-square seed 4 record is checked). The older lint notes below refer to the v2.1 file and are kept as history.

Lint: `lint_records.py band-15-combinatorics/domino-region-tiling.md band-32-linear-algebra/span-membership-verdict.md --jobs 1`,
run with the v2.1 linter of HEAD `d231276` (the working tree's linter is
mid-migration to v2.2 by S22), printed `SUMMARY PASS (v2 rules): admissible
records 8 (8 pass, 0 fail; python 0/0, lean 8/8)`. This file is written in
v2.1 and still needs S22's v2.2 migration (`bind:`, `proof:`, `type:`); the
`possible` proof carries a variable-length domino list, which a v2.2 `proof:`
template with `#k`/`?k` slots cannot express, so that migration may need a
new slot kind.

Not verified:
- Kernel time was measured on the largest boards only (6 × 6 before the
  30-square cap: 4.1 s wall for `possible`, 8.8 s wall for `not possible`,
  import floor about 3.7 s); the lint run checks the four records here.
- Every draw of seeds 1-400 was rendered as a record (token counts: max
  1,008, 186 over 512, all `not possible`), but only these four records were
  kernel-checked.
- The review-only rules of STYLE.md §10: one proof text per verdict (the
  `not possible` text changes only in the region numbers and the two counts),
  shortest faithful form (the colour-count proof is strategy.md L14's).
