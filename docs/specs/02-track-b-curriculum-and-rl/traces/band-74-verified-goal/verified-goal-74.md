# Trace family: verified_goal_breadth, band 74 (algorithms on graphs and sequences)

Status: PILOT (2026-09-29, H4). No lane of this unit carries a tool record.
The pilot stage is 74.5 (minimum spanning tree weight); its question asks
nothing, and the corrected sibling 74.15 already exists (§0). The other nine
substages are `none` until a later pass reads them. Lint result in §10.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract:
[STYLE.md](../STYLE.md) v2.7. Author: H4 (2026-09-29). Measured at the
working tree, SmolLM2-135M tokenizer, difficulty 1.0.

A **trace family** is a set of substages whose tool record has the same
shape up to parameters. One family, one file.

## 1. Substages covered

Generator module: `src/olympiad_data/generators/verified_goal_breadth.py`.
The module also builds bands 71-73 and 75-84; those go to other files, so the
coverage block lists the band-74 substages with `stages:` and no `module:`
line. Every substage registers one generator (`verified_goal_74_N`) with one
lane of the same name. The question class of each is from
[QUESTIONS-71-84.md](../QUESTIONS-71-84.md).

| id | goal | question class |
|---|---|---|
| 74.1 | recurrence term | LABEL-ONLY |
| 74.2 | reachable vertex count | GENERIC |
| 74.3 | topological order | GENERIC |
| 74.4 | shortest distance | GENERIC (sibling 74.14) |
| 74.5 | minimum spanning tree weight | GENERIC (sibling 74.15) |
| 74.6 | edit distance | LABEL-ONLY |
| 74.7 | DP lanes (LCS, coins, knapsack, grid paths) | GENERIC and LABEL-ONLY |
| 74.8 | second iterate | GENERIC |
| 74.9 | big-O witness | GENERIC |
| 74.10 | shortest distance | GENERIC |

## 0. Status and the tool decision

74.5, seed 1: "Resolve the gate mst cut/cycle lite object for
edges=2-3:9;3-4:17;0-1:19;1-2:3;0-3:20." The answer is `mst=48`. Every
question of seeds 1-400 names the topic label "mst cut/cycle lite"; none of
the 400 (320 distinct frames with the numbers and the edge list masked) holds
the words weight, minimum, spanning or tree, and none says that `u-v:w` is an
edge u-v of weight w. A program that
computes the MST weight answers a question the record does not show. The
lane is `none`, not `record` (REVIEW-1 M-12: the lane convention does not
fix the target), and not `beside`, because the corrected sibling exists:
74.15 (`verified_goal_siblings_74_76.py`, `verified_goal_sibling_74_15`)
asks "A weighted graph has edges=… (edge is u-v:weight). Find the total
weight of a minimum spanning tree." A tool record belongs on 74.15.

**The program is designed, the binding is not.** The honest program for the
MST weight is a search over spanning trees:

```text
import itertools
E = {(2, 3): 9, (3, 4): 17, (0, 1): 19, (1, 2): 3, (0, 3): 20}
V = {v for e in E for v in e}
print(min(sum(E[e] for e in T) for T in itertools.combinations(E, len(V) - 1) if all(any((u in S) != (w in S) for u, w in T) for r in range(1, len(V)) for S in itertools.combinations(V, r))))
```

It prints 48 for seed 1. The edge list `u-v:w;…` has no slot. The structure
slot `&k` (v2.6) reads bracket structures only, and the number slots read
the list as one flat run of numbers (2, 3, 9, 3, 4, 17, …) with the grouping
lost. The glued edge format appears in four stages of the
curriculum (74.4, 74.5, 74.14, 74.15; scan of 27,140 draws of all 1305
substages), so an edge reader is not worth a contract rule. The proposal is
a sibling requirement instead (§8 B-2): the sibling states the edges as a
bracket structure, `E=[(2,3,9),(3,4,17),…]`, which `&1=d1:list` binds
today. Rejected: a flat run slot `##1` over all the numbers, regrouped in
the program by slicing (a contrived program, B2 review class "convoluted
tour"), and Lean (spanning-tree minimality over a finite graph is a large
decidable statement that the kernel budget L52 does not hold, and the list
still has no slot).

## 2. Tool

No tool lane in this unit (§0).

```coverage
stages: 74.1 74.2 74.3 74.4 74.5 74.6 74.7 74.8 74.9 74.10
stage | lane | tool | status | note
74.1 | verified_goal_74_1 | python | none | not built in the H4 pilot; QUESTIONS-71-84 class LABEL-ONLY
74.2 | verified_goal_74_2 | python | none | not built in the H4 pilot; QUESTIONS-71-84 class GENERIC
74.3 | verified_goal_74_3 | python | none | not built in the H4 pilot; QUESTIONS-71-84 class GENERIC
74.4 | verified_goal_74_4 | python | none | not built in the H4 pilot; QUESTIONS-71-84 class GENERIC; the corrected sibling is 74.14
74.5 | verified_goal_74_5 | python | none | no template asks for the MST weight or defines `u-v:w` (§0); the corrected sibling 74.15 exists, and its record needs an edge list the slots can bind (§8 B-2)
74.6 | verified_goal_74_6 | python | none | not built in the H4 pilot; QUESTIONS-71-84 class LABEL-ONLY
74.7 | verified_goal_74_7 | python | none | not built in the H4 pilot; QUESTIONS-71-84 class GENERIC and LABEL-ONLY
74.8 | verified_goal_74_8 | python | none | not built in the H4 pilot; QUESTIONS-71-84 class GENERIC
74.9 | verified_goal_74_9 | python | none | not built in the H4 pilot; QUESTIONS-71-84 class GENERIC
74.10 | verified_goal_74_10 | python | none | not built in the H4 pilot; QUESTIONS-71-84 class GENERIC
```

Counts: 10 rows; 0 `record`, 0 `beside`, 10 `none`.

## 3. Current DSL record

74.5, seed 1 (`sample_stage.py`, the training path):

```text
Resolve the gate mst cut/cycle lite object for edges=2-3:9;3-4:17;0-1:19;1-2:3;0-3:20.
<|S|>
<|0|> given: edges=2-3:9;3-4:17;0-1:19;1-2:3;0-3:20
<|1|> goal: w(MST)
<|2|> route: mst_weight
<|3|> eval: +(1,2):3, w=3
<|4|> eval: +(2,3):9, w=12
<|5|> eval: +(3,4):17, w=29
<|6|> eval: +(0,1):19, w=48
<|7|> gate: 0~3, (0,3):20∉T
<|8|> eval: |T|=4=5−1, w(T)=3+9+17+19=48
<|9|> gate: C=0→1→2→3→0, max w(C)=20, w(0,3)=20≥20
<|0|> check: recompute
<|1|> answer: mst=48
<|/S|>
<|A|>
mst=48
<|/A|>
```

The goal `w(MST)` appears first in the trace, not in the question.

## 8. Beside-stage requirements

Filed for the orchestrator's repair queue (run-first policy); none is fixed
here.

| id | lane | requirement for the sibling stage | blocks? | evidence |
|---|---|---|---|---|
| B-1 | 74.5 | The question asks for the MST weight and defines the edge notation. Met by the existing sibling 74.15. | yes | seeds 1-400: 320 distinct frames, none asks; QUESTIONS-71-84 row 74.5 (GENERIC) |
| B-2 | 74.15 | The edge list is a bracket structure (`E=[(2,3,9),(3,4,17),…]`), so `&1=d1:list` binds it and the program of §0 reads it with `E = {(u, v): w for u, v, w in &1}`. Under the number slots the glued `u-v:w;` list is one flat run with its grouping lost. | yes, for a 74.15 tool record | 74.15 seed 1: `lane_spec.question_structures` finds no structure; `question_numbers` reads 2, 3, 9, 3, 4, 17, …; `E=[(2,3,9),(3,4,17)]` reads as one structure, filled `[(2, 3, 9), (3, 4, 17)]` |

## 9. Wording numbers

None; no lane is built.

## 10. Lint

`OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= PYTHONPATH=src flock /tmp/olympiad-phaseB-local.lock ./.venv/bin/python scripts/trace_design/lint_records.py --jobs 2 docs/specs/02-track-b-curriculum-and-rl/traces/band-74-verified-goal/verified-goal-74.md` (2026-09-29, H4):

```text
== coverage: {'rows': 10, 'record': 0, 'beside': 0, 'none': 10, 'lean_lanes': 0, 'python_draws': 0, 'python_programs': 0, 'lean_probes': 0}
SUMMARY PASS (v2 rules): admissible records 0 (0 pass, 0 fail; python 0/0, lean 0/0), beside design exemplars (NOT admissible) 0/0, controls 0/0, violations 0
```

Admission over seeds 1-400 of 74.5: 400 `status_none`.

## 11. Not verified

- The MST program of §0 ran on seed 1 only (prints 48, the DSL answer). It
  is not in a lane block and no linter or admission run checked it.
- No 74.15 lane block exists; the bracket edge list of §8 B-2 is a proposal.
- The other nine band-74 rows are `none` without a per-stage read beyond
  the QUESTIONS-71-84 class.
