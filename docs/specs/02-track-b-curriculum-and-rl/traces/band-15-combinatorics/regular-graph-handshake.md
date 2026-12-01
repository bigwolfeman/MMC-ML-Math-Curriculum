# Trace family: combinatorics.regular_graph_handshake

Status: new half-drop sibling family (STYLE.md v2.2, 2026-09-27); the lint result is in §11.

Lean op lanes: migrated (Spec 03 T-608, W-VD, 2026-10-01). The three lane blocks are op lanes
(`regular_graph_edges`, `regular_graph_vertices`, `regular_graph_degree`,
`tool_records/ops/lean_counting.py`) that write the template's statements and proofs.
Lint after the Lean migration (W-VD, 2026-10-02, HEAD 4a5ff38 plus W-LA's verdict routing; the four band-15
files with the five band-24-27 files): SUMMARY PASS (v2 rules), admissible records 326 (lean 269/269),
controls 24/24, violations 0.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: HD-A. Date: 2026-09-27.

This family is the half-drop sibling of 15.2 `regular_graph_edges` (maintainer
ruling 2026-09-27: "seed better shaped problems that are not just copying but
convey the same information"; the old stage is not edited, ruling R1). The old
lane drew 31 (v, d) pairs, and 77 of its 149 draws in seeds 1-400 had degree 0
(answer 0) or degree 2 (answer v, the printed vertex count), so its
`degenerate:` predicate dropped more than half of the lane
([strategy.md §8 B-10](strategy.md#8-beside-stage-requirements), lint L66,
REVIEW-2 M-14). The sibling keeps the mathematics, the handshake lemma
Σ deg = 2E on a d-regular simple graph, and removes the cause by
construction: the degree is at least 3, so no answer equals a number the
question prints, and the lemma is asked in all three directions (the edges from
v and d, the vertices from d and E, the degree from v and E). No admission
predicate drops a draw.

## 1. Substages covered

| id | name | generator | beside_of | lanes |
|---|---|---|---|---|
| 15.20 | Regular Graph Handshake, Three Directions | `regular_graph_handshake_15_20` (`generators/beside_siblings/halfdrop_hd_a.py`) | 15.2 | `regular_edges`, `regular_vertices`, `regular_degree` |

Instance pool: every (v, d) with 4 ≤ v ≤ 30, 3 ≤ d ≤ v − 1 and v·d even (287
pairs; each has a d-regular simple graph, the circulant of strategy.md §9 F-6,
and the tests build it). Each draw picks a lane, then a pair, uniformly. No
two lanes share a question template.

```coverage
module: beside_siblings/halfdrop_hd_a.py
stages: 15.20
stage | lane | tool | status | note
15.20 | regular_edges | lean | record | forced-value form, `u` builds the circulant d-regular graph (strategy.md §9 F-6); no admission predicate
15.20 | regular_vertices | lean | record | forced-value form over the vertex count n, `u` builds the circulant on ?1 vertices and reads its edge count from the handshake lemma; no admission predicate
15.20 | regular_degree | lean | record | forced-value form over the common degree n, `u` builds the circulant of degree ?1; no admission predicate
```

## 2. Tool

`lean` (band 15 is in 9-30, STYLE.md §6.1). Each lane states the question's
own configuration, a simple graph on `Fin v` with every degree given, and pins
the asked quantity by the handshake lemma
`SimpleGraph.sum_degrees_eq_twice_card_edges`, the same proof the parent lane
uses.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 15.20 --seeds 1 5 7`,
SmolLM2 token counts as printed.

```text
===== seed 1  tokens 157  answer '54'
Every vertex of a simple graph has degree 9, and the graph has 12 vertices. How many edges are there?
<|S|>
<|0|> given: simple graph, 12 vertices, each degree 9
<|1|> goal: E
<|2|> route: handshake
<|3|> gate: 9≤12−1 ✓; 12·9=108 even ✓
<|4|> use: handshake: Σdeg=2E → 108=2E
<|5|> eval: E=108÷2=54
<|6|> check: 2·54=108=12·9 ✓
<|7|> answer: 54
<|/S|>
<|A|>
54
<|/A|>
```

```text
===== seed 5  tokens 149  answer '7'
A regular simple graph has 77 edges on 22 vertices. What is the degree of each vertex?
<|S|>
<|0|> given: simple graph, 22 vertices, 77 edges, degrees equal
<|1|> goal: deg
<|2|> route: handshake
<|3|> use: handshake: Σdeg=2E=2·77=154
<|4|> eval: 22·deg=154 → deg=154÷22=7
<|5|> check: 7≤22−1 ✓; 22·7=154=2·77 ✓
<|6|> answer: 7
<|/S|>
<|A|>
7
<|/A|>
```

```text
===== seed 7  tokens 140  answer '18'
How many vertices does a simple graph with 27 edges have if each vertex has degree 3?
<|S|>
<|0|> given: simple graph, 27 edges, each degree 3
<|1|> goal: v
<|2|> route: handshake
<|3|> use: handshake: Σdeg=2E=2·27=54
<|4|> eval: v·3=54 → v=54÷3=18
<|5|> check: 3≤18−1 ✓; 18·3=54=2·27 ✓
<|6|> answer: 18
<|/S|>
<|A|>
18
<|/A|>
```

## 4. Instance and IR

- `v, d : ℕ`, `E := v·d/2`; the lane decides which two of (v, d, E) the
  question states and which one it asks.
- `answer_type`: integer; comparator `type: int`.
- `cert_payload` carries `v`, `d`, `e`, the lane and the template order; the
  oracle (`certification/oracles/beside_families_hd_a.py`) builds the circulant
  d-regular graph on v vertices, counts its edges, and solves n·d = 2E or
  v·n = 2E by search for the inverse lanes.

## 5. Tool records

### 5.1 `regular_edges`

The parent lane's statement and proof. Largest admitted record of seeds 1-400: seed 284, 170 tokens.

```lane
stage: 15.20
lane: regular_edges
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('^Every', q) => regular_graph_edges(n2, n1)
op: regular_graph_edges(n1, n2)
```

```record
stage: 15.20
lane: regular_edges
seed: 1
source: sampler
tool: lean
kind: value
tokens: 166
---
Every vertex of a simple graph has degree 9, and the graph has 12 vertices. How many edges are there?
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 12)) [DecidableRel G.Adj] (h1 : ∀ i : Fin 12, G.degree i = 9) : G.edgeFinset.card = 54 := by
  have h2 := G.sum_degrees_eq_twice_card_edges
  simp only [h1, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h2
  omega
<|/tool|>
<|A|>54<|/A|><|endoftext|>
```

```record
stage: 15.20
lane: regular_edges
seed: 3
source: sampler
tool: lean
kind: value
tokens: 167
---
Find the number of edges of a simple graph on 30 vertices in which each vertex has degree 21.
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 30)) [DecidableRel G.Adj] (h1 : ∀ i : Fin 30, G.degree i = 21) : G.edgeFinset.card = 315 := by
  have h2 := G.sum_degrees_eq_twice_card_edges
  simp only [h1, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h2
  omega
<|/tool|>
<|A|>315<|/A|><|endoftext|>
```

```record
stage: 15.20
lane: regular_edges
seed: 284
source: sampler
tool: lean
kind: value
tokens: 170
---
Every vertex of a simple graph has degree 19, and the graph has 22 vertices. How many edges are there?
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 22)) [DecidableRel G.Adj] (h1 : ∀ i : Fin 22, G.degree i = 19) : G.edgeFinset.card = 209 := by
  have h2 := G.sum_degrees_eq_twice_card_edges
  simp only [h1, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h2
  omega
<|/tool|>
<|A|>209<|/A|><|endoftext|>
```

### 5.2 `regular_vertices`

The vertex count is the binder `n` (the first free name of STYLE.md §5.2's
list; no template names it). The degree and the edge count are the two
hypotheses, in that order in every record. Largest admitted record of seeds 1-400: seed 13, 186 tokens.

```lane
stage: 15.20
lane: regular_vertices
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('^A simple graph has|^How many', q) => regular_graph_vertices(n2, n1)
op: regular_graph_vertices(n1, n2)
```

```record
stage: 15.20
lane: regular_vertices
seed: 7
source: sampler
tool: lean
kind: value
tokens: 177
---
How many vertices does a simple graph with 27 edges have if each vertex has degree 3?
<|tool|>lean
import Mathlib
theorem t (n : ℕ) (G : SimpleGraph (Fin n)) [DecidableRel G.Adj] (h1 : ∀ i : Fin n, G.degree i = 3) (h2 : G.edgeFinset.card = 27) : n = 18 := by
  have h3 := G.sum_degrees_eq_twice_card_edges
  simp only [h1, h2, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
  omega
<|/tool|>
<|A|>18<|/A|><|endoftext|>
```

```record
stage: 15.20
lane: regular_vertices
seed: 9
source: sampler
tool: lean
kind: value
tokens: 178
---
A simple graph is 7-regular and has 91 edges. How many vertices does it have?
<|tool|>lean
import Mathlib
theorem t (n : ℕ) (G : SimpleGraph (Fin n)) [DecidableRel G.Adj] (h1 : ∀ i : Fin n, G.degree i = 7) (h2 : G.edgeFinset.card = 91) : n = 26 := by
  have h3 := G.sum_degrees_eq_twice_card_edges
  simp only [h1, h2, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
  omega
<|/tool|>
<|A|>26<|/A|><|endoftext|>
```

```record
stage: 15.20
lane: regular_vertices
seed: 205
source: sampler
tool: lean
kind: value
tokens: 184
---
A simple graph has 378 edges, and every vertex has degree 27. How many vertices does it have?
<|tool|>lean
import Mathlib
theorem t (n : ℕ) (G : SimpleGraph (Fin n)) [DecidableRel G.Adj] (h1 : ∀ i : Fin n, G.degree i = 27) (h2 : G.edgeFinset.card = 378) : n = 28 := by
  have h3 := G.sum_degrees_eq_twice_card_edges
  simp only [h1, h2, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
  omega
<|/tool|>
<|A|>28<|/A|><|endoftext|>
```

```record
stage: 15.20
lane: regular_vertices
seed: 13
source: sampler
tool: lean
kind: value
tokens: 186
---
Every vertex of a simple graph has degree 10, and the graph has 115 edges. Find the number of vertices.
<|tool|>lean
import Mathlib
theorem t (n : ℕ) (G : SimpleGraph (Fin n)) [DecidableRel G.Adj] (h1 : ∀ i : Fin n, G.degree i = 10) (h2 : G.edgeFinset.card = 115) : n = 23 := by
  have h3 := G.sum_degrees_eq_twice_card_edges
  simp only [h1, h2, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
  omega
<|/tool|>
<|A|>23<|/A|><|endoftext|>
```

### 5.3 `regular_degree`

The common degree is the binder `n`. Largest admitted record of seeds 1-400: seed 34, 189 tokens.

```lane
stage: 15.20
lane: regular_degree
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('^A regular|^Find the common', q) => regular_graph_degree(n2, n1)
op: regular_graph_degree(n1, n2)
```

```record
stage: 15.20
lane: regular_degree
seed: 5
source: sampler
tool: lean
kind: value
tokens: 180
---
A regular simple graph has 77 edges on 22 vertices. What is the degree of each vertex?
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 22)) [DecidableRel G.Adj] (n : ℕ) (h1 : ∀ i : Fin 22, G.degree i = n) (h2 : G.edgeFinset.card = 77) : n = 7 := by
  have h3 := G.sum_degrees_eq_twice_card_edges
  simp only [h1, h2, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
  omega
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

```record
stage: 15.20
lane: regular_degree
seed: 6
source: sampler
tool: lean
kind: value
tokens: 180
---
Find the common degree of the vertices of a regular simple graph with 28 edges and 14 vertices.
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 14)) [DecidableRel G.Adj] (n : ℕ) (h1 : ∀ i : Fin 14, G.degree i = n) (h2 : G.edgeFinset.card = 28) : n = 4 := by
  have h3 := G.sum_degrees_eq_twice_card_edges
  simp only [h1, h2, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
  omega
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 15.20
lane: regular_degree
seed: 34
source: sampler
tool: lean
kind: value
tokens: 189
---
A simple graph has 25 vertices and 200 edges, and all its vertices have the same degree. What is that degree?
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 25)) [DecidableRel G.Adj] (n : ℕ) (h1 : ∀ i : Fin 25, G.degree i = n) (h2 : G.edgeFinset.card = 200) : n = 16 := by
  have h3 := G.sum_degrees_eq_twice_card_edges
  simp only [h1, h2, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
  omega
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

## 6. Contract check

Each lane has its own four question templates, and the question it asks (the
edges, the vertices or the degree) names the lane, so no draw hides its lane.
The trace shape is a function of the lane: the edges lane gates the existence
(d ≤ v − 1, v·d even) first and then halves Σ deg; the inverse lanes compute
2E, divide, and check the existence conditions last. The degree is at least 3
and at most v − 1, so E = v·d/2 is never v (d = 2), never d (v = 2) and never
0; the inverse lanes answer v or d, which differ from the two printed numbers
for the same reasons. The tests check that no answer is a question number on
all 400 draws. A template that writes the degree before the vertex count
(`Every vertex ...`, `A simple graph has E edges ...`, `How many vertices ...`) selects its own bind line.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

This family is itself the sibling of strategy.md §8 B-10 for 15.2
`regular_graph_edges`. It has no defect that needs a further sibling.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|

## 9. Conventions

- The unknown of an inverse lane is the binder `n`: no template names it, so
  it takes the first free natural name of STYLE.md §5.2, the same name in both
  inverse lanes.

## 10. Open questions for the maintainer

None.

## 11. Not verified

Lint (HD-A, 2026-09-27, STYLE v2.2 linter, Lean on the 3070): `lint_records.py --jobs 2` over the four HD-A sibling files (band-15-combinatorics/regular-graph-handshake.md, band-16-23-number-theory/zero-term-square.md, band-32-linear-algebra/inverse-or-singular.md, band-24-27-proof-machinery/halfdrop-siblings-hd-a.md) printed `SUMMARY PASS (v2 rules): admissible records 28 (28 pass, 0 fail; python 0/0, lean 28/28)`, violations 0, exit 0. The L86 probes kernel-checked one emitted record per (outcome, bind line, question template) that no exemplar covers (50 in the run).

With strategy.md in the same run (the parent lane now `beside`): `SUMMARY PASS`, admissible records 94 (lean 94/94), beside exemplars 4/4, controls 24/24, violations 0, exit 0.

Admission: `admission admit --bands 15-32 --stages 15.20,16.25,32.14,25.21,25.22 --seeds 1-400 --tools lean --workers 2 --lean-jobs 2`: 2,000 draws, 2,000 admitted, 0 rejects, exemplars 28 match; 15.20: `regular_edges` 149/149, `regular_vertices` 131/131, `regular_degree` 120/120 admitted, drop share 0% in every lane.

Gates (`scripts/trace_design/sibling_gates.py 15.20 --seeds 400`, the training path, difficulty 1.0): 326 distinct instances (287 pairs × 3 lanes in the pool), 119 distinct answers, modal answer 4.5% (`30`), a numeric answer in the question 0/400, exact-question collisions 0 (answer) and 0 (trace), one op sequence per question template (12 templates), DSL record at most 166 SmolLM2 and 160 StarCoder2 tokens (also the maximum over seeds 1-4000).

Tests: `pytest tests/generators/test_halfdrop_siblings_hd_a.py` 46 passed; seven mutations of the generator and oracle (scratch copy) were each caught by a failing test.

Not verified:

- The inverse lanes' `u` builds the circulant at the hole's size (up to 30 vertices); its `decide +kernel` degree check passed on every lint probe and on all 400 admitted draws; its time per body was not measured.
- The review-only rules of STYLE.md §10 (shortest faithful form) are not machine-checked.
- Learnability: no model was trained on this stage; the gates measure the data, not what a model learns from it.
- The stage is not in any schedule (configs/curriculum/*); `tests/curriculum/test_schedule_compose.py` and `tests/training/test_hydra_stage1_runtime.py` fail until the orchestrator wires the new-data schedule.
