# Trace family: geometry.euclidea_triangles (Euclidea sibling, band 9)

Status: migrated to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, W-SIB); the `lint_records.py` result is in §11.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Design: [GEOMETRY-VARIANTS-1](../GEOMETRY-VARIANTS-1.md) family G5. Author: SIB-GEO. Date: 2026-09-26.

Op lanes: migrated

9.17 is a Lean op lane (Spec 03 T-604, W-GEO, 2026-10-01): the figure op
`sixty_degree_opposite_side` of `ops/lean_geometry.py` reads AB, AC and the
60° angle from the question (it refuses another angle) and writes the
template lane's record for every draw of seeds 1-400.

One new sibling stage (new material, not a repair). It states a triangle with
a 60° angle and two enclosing sides as hypotheses and the opposite side as the
conclusion; the proof applies Mathlib's law of cosines.

## 1. Substages covered

| id | name | generator | beside_of | lanes |
|---|---|---|---|---|
| 9.17 | law of cosines at 60° (G5) | `law_of_cosines_sixty_9_17` (`LawOfCosinesSixtyGenerator`) | none (new; placed after 9.7) | `sixty_degree_opposite_side` |

```coverage
module: geometry/euclidea_triangles.py
stage | lane | tool | status | note
9.17 | sixty_degree_opposite_side | lean | record |
```

## 2. Tool

`lean` (bands 9-30, STYLE.md §6.1). The statement uses `∠ B A C` (`EuclideanGeometry.angle`) and `dist` in `EuclideanSpace ℝ (Fin 2)`.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 9.17 --seeds 1 2` (working tree on `37151f2`).

```text
stage 9.17  generator law_of_cosines_sixty_9_17  class olympiad_data.generators.geometry.euclidea_triangles.LawOfCosinesSixtyGenerator

===== seed 1  tokens 222  answer '67'
The sides $AB=32$ and $AC=77$ of $△ABC$ enclose the angle $∠BAC=60°$. How long is $BC$?
<|S|>
<|0|> given: △ABC, ∠BAC=60°, AB=32, AC=77
<|1|> goal: BC
<|2|> use: law_of_cosines_sixty
<|3|> fact: BC^2=AB^2+AC^2−2·AB·AC·cos∠BAC, cos60°=1/2
<|4|> $BC^2=32^2+77^2−2·32·77·(1/2)$
<|5|> $BC^2=1,024+5,929−2,464$
<|6|> $BC^2=4,489$
<|7|> $BC=√4,489$
<|8|> $BC=67$
<|/S|>
<|A|>
67
<|/A|>

===== seed 2  tokens 203  answer '19'
In $△ABC$, $∠BAC=60°$, $AB=16$ and $AC=21$. Find $BC$.
<|S|>
<|0|> given: △ABC, ∠BAC=60°, AB=16, AC=21
<|1|> goal: BC
<|2|> use: law_of_cosines_sixty
<|3|> fact: BC^2=AB^2+AC^2−2·AB·AC·cos∠BAC, cos60°=1/2
<|4|> $BC^2=16^2+21^2−2·16·21·(1/2)$
<|5|> $BC^2=256+441−336$
<|6|> $BC^2=361$
<|7|> $BC=√361$
<|8|> $BC=19$
<|/S|>
<|A|>
19
<|/A|>
```

The checker `traces/geometry_euclidea.py` (key `law_of_cosines_sixty`) recomputes `BC` from the `given:` line and substitutes `AB`, `AC`, `BC` into every equation line.

## 4. Instance and IR

- `(AB, AC, BC)` an integer triangle with `∠BAC = 60°` (an Eisenstein triple, `BC² = AB² + AC² − AB·AC`), sides ≤ 200, both orders of `AB, AC`. `BC = 60` is dropped, because the question states `60`. `answer_type` int.
- Only the side opposite the angle is asked. Asking for `AC` from `AB`, `BC` and the angle has two roots (`AB = 8, BC = 7` gives `AC = 3` or `5`), a hidden choice (GEOMETRY-VARIANTS-1 §4.2).
- The angle is 60° only: 120° needs another rewrite in the Lean proof and would put two proof texts under one question template.

## 5. Tool records

Measured over seeds 1-80 at difficulty 1.0 (make_record.py on every seed): 220-241 tokens. The lane shows seed 1 and its largest record.

`u` places `B = (AB, 0)`, `A = 0` and `C = AC·(cos 60°, sin 60°)`, proves the angle by `Real.arccos_cos`, and applies both `t` and the hypothesis to that triangle.

```lane
stage: 9.17
lane: sixty_degree_opposite_side
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^In ', q) => sixty_degree_opposite_side(n2, n3, n1)
op: sixty_degree_opposite_side(n1, n2, n3)
```

```record
stage: 9.17
lane: sixty_degree_opposite_side
seed: 1
source: sampler
tool: lean
kind: value
tokens: 227
---
The sides $AB=32$ and $AC=77$ of $△ABC$ enclose the angle $∠BAC=60°$. How long is $BC$?
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 60 * π / 180) (h2 : dist A B = 32) (h3 : dist A C = 77) : dist B C = 67 := by
  have h4 := EuclideanGeometry.law_cos B A C
  rw [h1, show 60 * π / 180 = π / 3 by ring, Real.cos_pi_div_three, dist_comm B A, dist_comm C A, h2, h3] at h4
  nlinarith [dist_nonneg (x := B) (y := C)]
<|/tool|>
<|A|>67<|/A|><|endoftext|>
```

```record
stage: 9.17
lane: sixty_degree_opposite_side
seed: 37
source: sampler
tool: lean
kind: value
tokens: 231
---
The sides $AB=200$ and $AC=75$ of $△ABC$ enclose the angle $∠BAC=60°$. How long is $BC$?
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 60 * π / 180) (h2 : dist A B = 200) (h3 : dist A C = 75) : dist B C = 175 := by
  have h4 := EuclideanGeometry.law_cos B A C
  rw [h1, show 60 * π / 180 = π / 3 by ring, Real.cos_pi_div_three, dist_comm B A, dist_comm C A, h2, h3] at h4
  nlinarith [dist_nonneg (x := B) (y := C)]
<|/tool|>
<|A|>175<|/A|><|endoftext|>
```

## 6. Contract check

- Three wordings (`spin_question`), each stating `AB`, `AC` and `∠BAC=60°`; the trace and the Lean statement are functions of the numbers only. Measured: 1 trace shape per question template (seeds 1-400, numbers masked).
- The answer is not in the question: 0 of 400 draws state `BC` as a number (label stripped).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

None: a new stage.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|

## 9. Conventions

- `60 * π / 180` is the degree form of the question's `60°`; the record rewrites it to `π / 3` before `Real.cos_pi_div_three`.

## 10. Open questions for the maintainer

None.

## 11. Not verified

**v2.2 migration (W-SIB, 2026-09-27).** `lint_records.py --jobs 2` with the other files of W-SIB's set (seven sibling files and band-09-geometry/beside-claims.md), STYLE v2.2 linter, Lean on the 3070: this file lean 2/2 pass. Hand fix: a bind line for the template "In $△ABC$, $∠BAC=60°$, $AB=…$ and $AC=…$", which states the angle first (138 draws had no fitting binding). The older lint notes below refer to the v2.1 file and are kept as history.

Linted 2026-09-26 with the STYLE v2.1 linter (the `lint_records.py` of HEAD `d231276`; the working-tree linter is S22's v2.2 draft), all three Euclidea files in one run, `--jobs 2`, Lean on the 3070:

```text
SUMMARY PASS (v2 rules): admissible records 32 (32 pass, 0 fail; python 0/0, lean 32/32), beside design exemplars (NOT admissible) 0/0, controls 0/0, violations 0
```

This file: lean 2/2 pass. Not verified: the STYLE v2.2 migration of this file (S22 owns it); the tool_records emitter on this lane; kernel time under a loaded 3070.
