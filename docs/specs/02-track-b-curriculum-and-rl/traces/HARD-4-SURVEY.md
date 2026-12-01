# H4 survey: 14.3, 34.3, 38.3, 74.5 (G1)

Author: H4, 2026-09-29. Draws: `tool_records.draw.Drawer(1.0)`, every
generator of each stage (`Drawer.generator_names`), seeds 1-400, the training
path (`draw_sample`). The 1,600 raw draws and the survey scripts lived in the
2026-09-29 session scratch directory and are not kept; every count here is
reproducible from `Drawer(1.0).draw(stage, seed, generator)` over seeds 1-400.
Scope scan for carry-over: seeds 1-20 of every generator of every substage
(1305 substages, 27,140 draws, 8 draw errors), `<scratch>/h4/scope.json`.

"Templates" below is the count of distinct `template` strings with every
digit run masked; "frames" also masks the instance data (formulas, tables,
edge lists).

Defects are FILED, not fixed (run-first policy; R1). The ids H4-1.. are
local; the orchestrator assigns D-39+ (D-38 is the form-reject id).

## 14.3 injective / surjective / bijective (functional equations)

- Generator: 1, `injective_surjective_14_3` (`InjectiveSurjectiveGenerator`),
  `src/olympiad_data/generators/algebra/functional_equation_strategy.py`
  lines 357-438. 80 templates over 400 draws.

| lane | draws | answers | distinct | modal | templates / surfaces |
|---|---:|---|---:|---|---|
| injective_collapse | 149 | x, a rational (`-1/2`, `0`, `3`) | 90 | `0`, 11 (7.4%) | the question states `$f(L)=f(R)$`, L and R from 7 side classes; 34 side-shape pairs drawn; 12 of the 23 reachable (L-class, R-class) pairs drawn (10 more by seed 4477, the last none by seed 20000) |
| surjective_missing_preimage | 131 | one integer of the carrier | 3 | `1`, 50 (38.2%) | 4 templates; "Complete the finite onto table …" (32 draws) states no domain and no codomain |
| bijective_inverse_lookup | 120 | one integer of the carrier | 3 | `2`, 44 (36.7%) | 4 templates; 3 of them (95 draws) state no carrier |

Answer leak scan (answer as a whole token in the question): injective 9 of
149, all hand-read, all coincidences (seed 140 answers 8 for
`f(-9x-1)=f(-8x-9)`: the 8 is a coefficient, not a copy). Surjective 131/131
and bijective 120/120 flag because the answer is an element of the carrier
the question lists: the 26.1 false-positive class, not a copy. The bijective
answer is still read off the table: "the unique input mapped to 2 by
f(0)=1, f(1)=2, f(2)=0" is answered by the pair `f(1)=2` the question
states (H4-3).

Filed:

| id | lane | defect | class | evidence |
|---|---|---|---|---|
| H4-1 | surjective | "Complete the finite onto table" states no codomain, so "onto" does not fix the missing value | ungrounded data | 32/131 draws; the lane block excludes the template |
| H4-2 | surjective | 3 answers, modal 38.2% | guessable answer | seeds 1-400 |
| H4-3 | bijective | the answer is a lookup of a pair the question states; the bijection is never used | answer leak (lookup) | 120/120 draws |
| H4-4 | bijective | 3 of 4 templates state no carrier ("bijection" of what onto what) | ungrounded data | 95/120 draws |
| H4-5 | bijective | 3 answers, modal 36.7% | guessable answer | seeds 1-400 |

## 34.3 implication variants (propositional logic)

- Generator: 1, `boolean_logic_34_3` (`ImplicationVariantsGenerator`),
  `src/olympiad_data/generators/boolean_logic.py` (`_b_equiv_implication`,
  lines 158-229). One lane, `implication_variants`, 400 draws. 398 templates
  (the formulas vary), 39 frames with the formulas masked.
- Question: "Is ψ the V of φ, and is it equivalent (φ≡ψ)? … φ=…, ψ=… (V)."
  with V in converse (103), inverse (93), contrapositive (111), material (93).
  Formulas over P and Q only, connectives `! & | ^ ->` (`<->` not drawn).
  357 distinct pairs of formula shapes over 400 draws.
- Answers: `equivalent,trues=N` 216, `not_equivalent,mismatches=M,wit=P=p,Q=q`
  184. 15 distinct answers; modal `equivalent,trues=3`, 78 (19.5%). The
  answer never appears in the question.

Filed:

| id | defect | class | evidence |
|---|---|---|---|
| H4-6 | the witness is the first mismatching row in the order PQ=00, 01, 10, 11; the question does not say so | hidden choice | 138 of 184 `not_equivalent` draws have 2 or more mismatching rows |
| H4-7 | the question asks one bit ("is it equivalent"); the answer also holds `trues=N` or `mismatches=M` and a witness | answer asks more than the question | every template |
| H4-8 | "Decide this implication variants. Values: …" asks nothing | ungrounded question | 54/400 draws; the lane block excludes it |
| H4-9 | the variant name decides the verdict: contrapositive and material always equivalent, converse equivalent 7/103, inverse 5/93 | guessable answer (verdict), claim-echo | 388/400 (97%) guessed from the name the question states |
| H4-10 | "Is ψ the V of φ" is answered by the `(V)` label the question states, and the answer does not hold it | claim-echo | every template |

Known, not new: 34.2, 34.4, 34.5 and 34.10 draw one shared
`_equivalence_lane` (root CLAUDE.md "wrapper that wraps nothing").

## 38.3 group axiom audit

- Generator: 1, `abstract_group_38_3`,
  `src/olympiad_data/generators/abstract_algebra/groups.py`
  (`_b_axiom_audit` lines 204-298, `_audit` line 105). Two lanes:
  `abstract_group_38_3` 325, `abstract_group_38_3_edge` 75. 28 templates;
  24 per lane, 20 shared, so the lanes form one template group.
- Question: "Does the table T define a group on the stated carrier? … Z_n,
  T=[[…],…]" with n in 3, 4, 5.
- Answers: `group;n=N` 250, `fails:assoc@(a,b,c)` 90, `fails:inverse@x` 33,
  `fails:closure@(a,b)` 27; `fails:identity` never drawn. 24 distinct
  answers; modal `group;n=5`, 88 (22%). The answer never appears in the
  question.

Filed:

| id | defect | class | evidence |
|---|---|---|---|
| H4-11 | the reported axiom is the first failure in the order closure, identity, inverse, associativity, which the question does not state | hidden choice | every one of the 33 `fails:inverse` draws also fails associativity |
| H4-12 | the witness is the lexicographically least one, unstated | hidden choice | 90 `fails:assoc` draws have 4 to 14 failing triples; 30 of 33 `fails:inverse` draws have 2 elements without an inverse |
| H4-13 | every `group` draw is the addition table of Z_n (3 distinct tables); the verdict is guessable at 62.5% and decided by "T equals the addition table" | guessable answer | `groups.py:236` |
| H4-14 | the question asks one bit; the answer holds the axiom, the witness and `n=` (a copy of `Z_n`) | answer asks more than the question | every template |

## 74.5 minimum spanning tree weight

- Generator: 1, `verified_goal_74_5` (`VerifiedGoal7405Generator`),
  `src/olympiad_data/generators/verified_goal_breadth.py` (74.5 builder at
  lines 339-360). One lane, 400 draws, 367 templates, 320 frames.
- Question: a topic label and a glued edge list, e.g. "Resolve the gate mst
  cut/cycle lite object for edges=2-3:9;3-4:17;0-1:19;1-2:3;0-3:20."
- Answers: `mst=N`, N from 13 to 93, 69 distinct, modal `mst=57`, 17 (4.3%).
  The answer never appears in the question.
- Existing corrected sibling: 74.15, `verified_goal_sibling_74_15`
  (`verified_goal_siblings_74_76.py`, line 209): "A weighted graph has
  edges=… (edge is u-v:weight). Find the total weight of a minimum spanning
  tree." (coverage-2 READY-PY).

Filed:

| id | defect | class | evidence |
|---|---|---|---|
| H4-15 | no question asks for the MST weight or says `u-v:w` is an edge of weight w (the words weight, minimum, spanning, tree occur in 0 of 400) | ungrounded question (GENERIC) | 320 frames; QUESTIONS-71-84 row 74.5; fixed by sibling 74.15 |
| H4-16 | the sibling's edge list is glued (`u-v:w;`), which no slot binds; a bracket structure (`E=[(2,3,9),…]`) would bind with `&1=d1:list` | tool-record blocker for the sibling | 74.15 seed 1: no structure read; numbers read flat |

## Carry-over scope (for the design)

- Formula reader (v2.7): formulas in 34.1-34.7 and 34.10-34.12 (all 20
  draws each), nothing in the other 26 stages that give a Greek letter a
  value.
- Glued edge list `\d+-\d+:\d+;`: 74.4, 74.5, 74.14, 74.15 only.
- The 38.3 builder `_b_axiom_audit` also draws 38.2, 38.4, 38.5, 38.6 (same
  question, same answer format).
- 14.3 is the one stage of `functional_equation_strategy.py` with this
  builder; 14.1-14.8 each ask a different question.

Added after the G7 hand read:

| id | stage | defect | class | evidence |
|---|---|---|---|---|
| H4-17 | 34.3 | φ is a tautology or a contradiction on 147 of 400 draws (`(!Q&Q)`, `(!Q^!Q)`, `(P&!P)` subformulas), φ and ψ both on 79; the verdict then follows without the truth table | guessable answer (degenerate instance) | `core.boolean_expr.truth_vector`, seeds 1-400 |
