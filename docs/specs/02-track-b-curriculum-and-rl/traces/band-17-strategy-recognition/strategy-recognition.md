# Trace family: `strategy_recognition` (band 17)

Status: new family (Spec 03 stage building, W-M17, 2026-10-08), STYLE.md v3.0 op lanes. Lint: SUMMARY PASS, 0 violations, with Lean (§11).

Lean op lanes: every lane block below states `op:` lines (`tool_records/ops/lean_meta.py`, and `linear_congruence_set` and `monomer_domino_tilings` of the band-16 and band-15 modules). No lane is raw.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md), [Spec 03](../../../03-tool-program-compiler.md). Contract: [STYLE.md](../STYLE.md). Author: W-M17. Measured at a5a25a8 plus this change, seeds 1-400, difficulty 1.0, SmolLM2-135M tokenizer for trained tokens. Lean `v4.31.0` with Mathlib on the 3070 through `scripts/trace_design/lean_check.sh` and the admission runner.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. Every record in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

**Result.** Band 17 is 15 substages from two generator modules,
`strategy_recognition.py` (17.1-17.7, 17 lanes) and `olympiad_capstone.py`
(17.8-17.15, 48 lanes). Each question asks the route ("exact solve or
bound?", "Jensen or AM-GM?") and then the value the route reaches. The route
name is never the DSL answer: every lane answers a value. So 63 of the 65 lanes are
`record` lanes whose Lean statement is the object the question asks about (a
least value, a count, a residue, a solution set, an angle, a length), and 2
are `beside` (17.1 `exact_solve`, 17.7 `ptolemy`: the answer is a copy of the
question). No lane is `none`. The route the question names is not in the
statement: it is the question's wording, and choosing a route is RL's job
(root CLAUDE.md, the pretraining contract).

## 1. Substages covered

| id | generator | lanes | what the record states |
|---|---|---|---|
| 17.1 | `algebra_vs_inequality_17_1` | `bound`, `exact_solve` | `IsLeast (Set.range q)` for the named quadratic q |
| 17.2 | `geometry_vs_algebraization_17_2` | `coordinate_intersection`, `synthetic_cyclic` | the number of points of a line and a circle; the opposite angle of a cyclic quadrilateral |
| 17.3 | `counting_vs_recurrence_17_3` | `direct_count_subsets`, `recurrence_tiling` | `S.powerset.card`; the monomer-domino tilings as cut sets |
| 17.4 | `number_theory_vs_bounding_17_4` | `crt`, `finite_bound_divisors`, `modular_table` | the least CRT solution; divisor pairs; square roots mod m |
| 17.5 | `invariant_recognition_17_5` | `residue_mixed`, `residue_mod3`, `residue_mod5` | the residue every reachable value keeps |
| 17.6 | `substitution_recognition_17_6` | `inner_substitution`, `symmetric_substitution` | a solution set; x² + 1/x² from x + 1/x |
| 17.7 | `theorem_recognition_mixed_17_7` | `am_gm`, `crt`, `ptolemy` | k/x + x minimum; the least CRT solution; Ptolemy (beside) |
| 17.8 | `inequality_first_move_distractors_17_8` | six lanes | the minimum of k/x + x on x > 0 |
| 17.9 | `algebra_degeneracy_first_move_17_9` | six lanes | the solution set of (a − k)x = d, or `none` |
| 17.10 | `nt_theorem_choice_17_10` | six lanes | the solutions of a·x ≡ b (mod m) |
| 17.11 | `counting_method_choice_17_11` | six lanes | subsets or tilings |
| 17.12 | `functional_equation_first_substitution_17_12` | six lanes | f(k) from f(x + 1) = f(x) + d and f(0) |
| 17.13 | `geometry_precondition_choice_17_13` | six lanes | power of a point, PD |
| 17.14 | `geometry_auxiliary_vs_coordinate_17_14` | six lanes | the distance AB, or the opposite cyclic angle |
| 17.15 | `two_move_plan_recognition_17_15` | six lanes | the minimum of two completed squares |

The six lanes of 17.8-17.15 are `core`, `distractor`, `domain`, `edge`,
`handoff` and `repair`. They share every question template of their
substage, so each substage is one template group with one lane block (STYLE
§5.3, L53). The census of every lane (draws, templates, three questions,
answer forms, distinct answers, modal share, template groups) is
`ignored/spec03/w-m17/census.md` (12,400 draws of bands 17 and 18).

Coverage (every lane of both modules over seeds 1-400). "degenerate" and
"excluded" name the lane block's `degenerate:` and `exclude:` predicates
(STYLE §6.4); "modal" is the most frequent admitted answer and its count.

```coverage
module: strategy_recognition.py
stage | lane | tool | status | note
17.1 | bound | lean | record | 191/191 admitted, 9 distinct answers, modal `100` 28/191; the lane declares `functions=q`, and the statement is `IsLeast (Set.range q)` of the question's q
17.1 | exact_solve | lean | beside | the question writes (x − r)² = 0, and the answer is r, the binomial's constant with its sign flipped, in 209/209 draws: a copy (§8 B-1); the beside records write the square expanded
17.2 | coordinate_intersection | lean | record | 209/209 admitted, 3 distinct answers, modal `2` 114/209; a count in {0, 1, 2} (§8 B-3)
17.2 | synthetic_cyclic | lean | record | degenerate: ∠A = 90° answers ∠C = 90°, a copy of the given, 9/191 (§8 B-4); 182/191 admitted, 16 distinct answers, modal `36` 17/182; every draw gives ∠A and asks ∠C (§4); over 512: up to 1087 trained tokens: Mathlib's one inscribed-angle theorem is oriented (`Cospherical.two_zsmul_oangle_eq`), and the unoriented angle the question asks needs its sign bookkeeping; no shorter proof states the question (§9)
17.3 | direct_count_subsets | lean | record | 209/209 admitted, 12 distinct answers, modal `8,192` 27/209
17.3 | direct_count_subsets | python | record | dual lane (W-API2, maintainer ruling 6): `subset_count(n1)`; 209 draws, 12 answers, 12 instances (n = 2..13), modal 13%
17.3 | recurrence_tiling | lean | record | 129/191 admitted, 9 distinct answers, modal `13` 20/129; excluded: board length > 11, 62/191: `decide` over the 2^(n+1) cut sets exceeds the kernel budget (length 16: the kernel stops at the recursion limit after 132 s; band 15 excludes the same lengths in 15.4) (§8 B-5)
17.3 | recurrence_tiling | python | record | dual lane (W-API2, maintainer ruling 6): band 15's `tilings_1_2`; 191 draws, 14 answers, 37 instances, modal 11%; no length bound (the Lean kernel bound is the Lean block's)
17.4 | crt | lean | record | degenerate: equal residues, so the least x copies the residue, 15/149 (§8 B-8); 134/149 admitted, 74 distinct answers, modal `25` 6/134; `wording: 0` (the bound x ≥ 0 that ℕ states, §9)
17.4 | finite_bound_divisors | lean | record | 131/131 admitted, 6 distinct answers, modal `5` 42/131; `wording: 0` (the bound 0 < x of a divisor, §9)
17.4 | modular_table | lean | record | 120/120 admitted, 5 distinct answers, modal `0` 59/120 (a count 0 when t is no square, §8 B-11); the range {0, …, m − 1} the question writes is the statement's `Finset.Icc 0 (m − 1)`
17.5 | residue_mixed | lean | record | 120/120 admitted, 19 distinct answers, modal `0 (mod 4)` 14/120; one template group with residue_mod3 and residue_mod5 (one block)
17.5 | residue_mod3 | lean | record | 149/149 admitted, 3 distinct answers, modal `1 (mod 3)` 63/149; same block
17.5 | residue_mod5 | lean | record | 131/131 admitted, 5 distinct answers, modal `0 (mod 5)` 61/131; same block
17.6 | inner_substitution | lean | record | 191/191 admitted, 120 distinct answers, modal `4, 5` 5/191; the answer lists both roots, read as one `Set ℝ` hole
17.6 | symmetric_substitution | lean | record | 209/209 admitted, 9 distinct answers, modal `119` 35/209
17.7 | am_gm | lean | record | 131/131 admitted, 9 distinct answers, modal `10` 19/131
17.7 | crt | lean | record | degenerate: equal residues, 13/120 (§8 B-8); 107/120 admitted, 65 distinct answers, modal `22` 5/107; `wording: 0` (§9)
17.7 | ptolemy | lean | beside | every quadrilateral is a rectangle (AB = CD and BC = DA in 149/149 draws), so BD = AC, a copy of the stated diagonal in 149/149 (§8 B-2); the beside records draw a cyclic quadrilateral from lattice points of a circle, which gives `u` its configuration
```

```coverage
module: olympiad_capstone.py
stages: 17.8 17.9 17.10 17.11 17.12 17.13 17.14 17.15
stage | lane | tool | status | note
17.8 | core | lean | record | 79/79 admitted, 9 distinct answers, modal `12` 15/79; one template group of six lanes (one block)
17.8 | distractor | lean | record | 66/66 admitted, 9 distinct answers, modal `20` 10/66; one template group of six lanes (one block)
17.8 | domain | lean | record | 65/65 admitted, 9 distinct answers, modal `40` 9/65; one template group of six lanes (one block)
17.8 | edge | lean | record | 70/70 admitted, 2 distinct answers, modal `2` 37/70; one template group of six lanes (one block)
17.8 | handoff | lean | record | 47/47 admitted, 9 distinct answers, modal `24` 8/47; one template group of six lanes (one block)
17.8 | repair | lean | record | 73/73 admitted, 9 distinct answers, modal `20` 12/73; one template group of six lanes (one block)
17.9 | core | lean | record | 79/79 admitted, 5 distinct answers, modal `-3` 21/79; one `value verdict` block: the value, or the label `none` when a = k and d ≠ 0
17.9 | distractor | lean | record | 66/66 admitted, 5 distinct answers, modal `-1` 19/66; one `value verdict` block: the value, or the label `none` when a = k and d ≠ 0
17.9 | domain | lean | record | 65/65 admitted, 5 distinct answers, modal `2` 18/65; one `value verdict` block: the value, or the label `none` when a = k and d ≠ 0
17.9 | edge | lean | record | 70/70 admitted, 6 distinct answers, modal `2` 20/70; one `value verdict` block: the value, or the label `none` when a = k and d ≠ 0
17.9 | handoff | lean | record | 47/47 admitted, 5 distinct answers, modal `2` 12/47; one `value verdict` block: the value, or the label `none` when a = k and d ≠ 0
17.9 | repair | lean | record | 73/73 admitted, 5 distinct answers, modal `7` 19/73; one `value verdict` block: the value, or the label `none` when a = k and d ≠ 0
17.10 | core | lean | record | degenerate: a·x ≡ 0 with gcd(a, m) = 1, so x = 0 copies the residue 0, 9/79 (§8 B-9); 70/79 admitted, 12 distinct answers, modal `1` 14/70; one block
17.10 | distractor | lean | record | degenerate: a·x ≡ 0 with gcd(a, m) = 1, so x = 0 copies the residue 0, 10/66 (§8 B-9); 56/66 admitted, 10 distinct answers, modal `3` 10/56; one block
17.10 | domain | lean | record | degenerate: a·x ≡ 0 with gcd(a, m) = 1, so x = 0 copies the residue 0, 6/65 (§8 B-9); 59/65 admitted, 12 distinct answers, modal `1` 13/59; one block
17.10 | edge | lean | record | degenerate: a·x ≡ 0 with gcd(a, m) = 1, so x = 0 copies the residue 0, 9/70 (§8 B-9); 61/70 admitted, 12 distinct answers, modal `3` 15/61; one block
17.10 | handoff | lean | record | degenerate: a·x ≡ 0 with gcd(a, m) = 1, so x = 0 copies the residue 0, 6/47 (§8 B-9); 41/47 admitted, 11 distinct answers, modal `6` 7/41; one block
17.10 | repair | lean | record | degenerate: a·x ≡ 0 with gcd(a, m) = 1, so x = 0 copies the residue 0, 9/73 (§8 B-9); 64/73 admitted, 9 distinct answers, modal `1` 18/64; one block
17.11 | core | lean | record | 66/79 admitted, 19 distinct answers, modal `8,192` 7/66; one block, subsets and tilings; excluded: board length > 11, 13/79: `decide` over the 2^(n+1) cut sets exceeds the kernel budget (length 16: the kernel stops at the recursion limit after 132 s; band 15 excludes the same lengths in 15.4) (§8 B-5)
17.11 | distractor | lean | record | 56/66 admitted, 20 distinct answers, modal `5` 6/56; one block, subsets and tilings; excluded: board length > 11, 10/66: `decide` over the 2^(n+1) cut sets exceeds the kernel budget (length 16: the kernel stops at the recursion limit after 132 s; band 15 excludes the same lengths in 15.4) (§8 B-5)
17.11 | domain | lean | record | 49/65 admitted, 18 distinct answers, modal `32` 6/49; one block, subsets and tilings; excluded: board length > 11, 16/65: `decide` over the 2^(n+1) cut sets exceeds the kernel budget (length 16: the kernel stops at the recursion limit after 132 s; band 15 excludes the same lengths in 15.4) (§8 B-5)
17.11 | edge | lean | record | 48/70 admitted, 3 distinct answers, modal `8,192` 25/48; one block, subsets and tilings; excluded: board length > 11, 22/70: `decide` over the 2^(n+1) cut sets exceeds the kernel budget (length 16: the kernel stops at the recursion limit after 132 s; band 15 excludes the same lengths in 15.4) (§8 B-5)
17.11 | handoff | lean | record | 35/47 admitted, 16 distinct answers, modal `64` 4/35; one block, subsets and tilings; excluded: board length > 11, 12/47: `decide` over the 2^(n+1) cut sets exceeds the kernel budget (length 16: the kernel stops at the recursion limit after 132 s; band 15 excludes the same lengths in 15.4) (§8 B-5)
17.11 | repair | lean | record | 60/73 admitted, 18 distinct answers, modal `8` 6/60; one block, subsets and tilings; excluded: board length > 11, 13/73: `decide` over the 2^(n+1) cut sets exceeds the kernel budget (length 16: the kernel stops at the recursion limit after 132 s; band 15 excludes the same lengths in 15.4) (§8 B-5)
17.12 | core | lean | record | degenerate: f(0) = 0 with the step 1 or f(1) asked, so the value copies k or d, 4/79 (§8 B-10); 75/79 admitted, 48 distinct answers, modal `40` 4/75; one block
17.12 | distractor | lean | record | degenerate: f(0) = 0 with the step 1 or f(1) asked, so the value copies k or d, 3/66 (§8 B-10); 63/66 admitted, 38 distinct answers, modal `15` 6/63; one block
17.12 | domain | lean | record | degenerate: f(0) = 0 with the step 1 or f(1) asked, so the value copies k or d, 1/65 (§8 B-10); 64/65 admitted, 40 distinct answers, modal `12` 6/64; one block
17.12 | edge | lean | record | degenerate: f(0) = 0 with the step 1 or f(1) asked, so the value copies k or d, 8/70 (§8 B-10); 62/70 admitted, 30 distinct answers, modal `110` 5/62; one block
17.12 | handoff | lean | record | degenerate: f(0) = 0 with the step 1 or f(1) asked, so the value copies k or d, 3/47 (§8 B-10); 44/47 admitted, 32 distinct answers, modal `65` 4/44; one block
17.12 | repair | lean | record | degenerate: f(0) = 0 with the step 1 or f(1) asked, so the value copies k or d, 2/73 (§8 B-10); 71/73 admitted, 43 distinct answers, modal `11` 5/71; one block
17.13 | core | lean | record | degenerate: PA = PB (a tangent, so `A ≠ B` fails), PA·PB = PC² (D = C, PD copies PC), or PC = PA or PB (PD copies the other length), 36/79 together (§8 B-6); 43/79 admitted, 6 distinct answers, modal `9` 10/43; one block
17.13 | distractor | lean | record | degenerate: PA = PB (a tangent, so `A ≠ B` fails), PA·PB = PC² (D = C, PD copies PC), or PC = PA or PB (PD copies the other length), 24/66 together (§8 B-6); 42/66 admitted, 6 distinct answers, modal `12` 10/42; one block
17.13 | domain | lean | record | degenerate: PA = PB (a tangent, so `A ≠ B` fails), PA·PB = PC² (D = C, PD copies PC), or PC = PA or PB (PD copies the other length), 31/65 together (§8 B-6); 34/65 admitted, 6 distinct answers, modal `9` 9/34; one block
17.13 | edge | lean | record | degenerate: PA = PB (a tangent, so `A ≠ B` fails), PA·PB = PC² (D = C, PD copies PC), or PC = PA or PB (PD copies the other length), 26/70 together (§8 B-6); 44/70 admitted, 2 distinct answers, modal `20` 30/44; one block
17.13 | handoff | lean | record | degenerate: PA = PB (a tangent, so `A ≠ B` fails), PA·PB = PC² (D = C, PD copies PC), or PC = PA or PB (PD copies the other length), 23/47 together (§8 B-6); 24/47 admitted, 6 distinct answers, modal `6` 8/24; one block
17.13 | repair | lean | record | degenerate: PA = PB (a tangent, so `A ≠ B` fails), PA·PB = PC² (D = C, PD copies PC), or PC = PA or PB (PD copies the other length), 32/73 together (§8 B-6); 41/73 admitted, 6 distinct answers, modal `9` 11/41; one block
17.14 | core | lean | record | 76/79 admitted, 23 distinct answers, modal `30` 9/76; one block, a distance or a cyclic angle by template; excluded: a point written with no space after its comma, `(35,120)`, reads as the number 35,120, so the question's numbers are not the point's coordinates, 3/79 (§8 B-7); over 512: up to 1081 trained tokens on the cyclic templates (17.2 `synthetic_cyclic`, §9)
17.14 | distractor | lean | record | 65/66 admitted, 21 distinct answers, modal `150` 8/65; one block, a distance or a cyclic angle by template; excluded: a point written with no space after its comma, `(35,120)`, reads as the number 35,120, so the question's numbers are not the point's coordinates, 1/66 (§8 B-7); over 512: up to 1081 trained tokens on the cyclic templates (17.2 `synthetic_cyclic`, §9)
17.14 | domain | lean | record | 62/65 admitted, 22 distinct answers, modal `60` 5/62; one block, a distance or a cyclic angle by template; excluded: a point written with no space after its comma, `(35,120)`, reads as the number 35,120, so the question's numbers are not the point's coordinates, 3/65 (§8 B-7); over 512: up to 1081 trained tokens on the cyclic templates (17.2 `synthetic_cyclic`, §9)
17.14 | edge | lean | record | 63/70 admitted, 11 distinct answers, modal `20` 22/63; one block, a distance or a cyclic angle by template; excluded: a point written with no space after its comma, `(35,120)`, reads as the number 35,120, so the question's numbers are not the point's coordinates, 7/70 (§8 B-7); over 512: up to 1081 trained tokens on the cyclic templates (17.2 `synthetic_cyclic`, §9)
17.14 | handoff | lean | record | 46/47 admitted, 18 distinct answers, modal `30` 6/46; one block, a distance or a cyclic angle by template; excluded: a point written with no space after its comma, `(35,120)`, reads as the number 35,120, so the question's numbers are not the point's coordinates, 1/47 (§8 B-7); over 512: up to 1081 trained tokens on the cyclic templates (17.2 `synthetic_cyclic`, §9)
17.14 | repair | lean | record | 69/73 admitted, 20 distinct answers, modal `30` 9/69; one block, a distance or a cyclic angle by template; excluded: a point written with no space after its comma, `(35,120)`, reads as the number 35,120, so the question's numbers are not the point's coordinates, 4/73 (§8 B-7); over 512: up to 1081 trained tokens on the cyclic templates (17.2 `synthetic_cyclic`, §9)
17.15 | core | lean | record | 79/79 admitted, 15 distinct answers, modal `5` 11/79; one block; the op is picked by the signs the question writes
17.15 | distractor | lean | record | 66/66 admitted, 15 distinct answers, modal `1` 10/66; one block; the op is picked by the signs the question writes
17.15 | domain | lean | record | 65/65 admitted, 15 distinct answers, modal `1` 8/65; one block; the op is picked by the signs the question writes
17.15 | edge | lean | record | 70/70 admitted, 15 distinct answers, modal `1` 10/70; one block; the op is picked by the signs the question writes
17.15 | handoff | lean | record | 47/47 admitted, 15 distinct answers, modal `1` 8/47; one block; the op is picked by the signs the question writes
17.15 | repair | lean | record | 73/73 admitted, 15 distinct answers, modal `1` 8/73; one block; the op is picked by the signs the question writes
```

No template group mixes a `record` lane with a `beside` or `none` lane (M-9):
17.1 `exact_solve` and 17.7 `ptolemy` have their own templates.

## 2. Tool

`lean` for every lane (STYLE §6.1: bands 9-30). The statements are what a
Mathlib user writes for the question: `IsLeast` for a least value, `Set.ncard`
or `Finset.card` for a count, a set equality for a solution set, `dist` and
`∠` over `EuclideanSpace ℝ (Fin 2)` for geometry, and
`Relation.ReflTransGen` for the values a counter reaches.

Why the ops read numbers. Most questions write their data in forms the
transcriber does not read: `\min\,(36/x+x)`, `\min_{x>0}(…)`,
`x\equiv 2\ (\bmod\ 5)`, `x\in\{0,…,8\}`, `\angle A=78°` (residue
`unknown-command`, `subscript`, `ellipsis`). A question number `nN` is read in
every template, so the op takes numbers and the op line's predicate picks the
numbers each template writes. Each op checks the numbers are an instance of
its statement and computes the value; it refuses a guess that names another
value (`value_disagrees`), so a misread number is a reject, never a false
record. A binary minus is not part of a number (`x^2 − 10x` reads 10), so
17.15 has one op per sign pattern (`two_square_min_pp`, `_pm`, `_mp`, `_mm`),
picked by a predicate on the question.

## 3. Current DSL record

`./.venv/bin/python scripts/trace_design/sample_stage.py 17.8 --seeds 2`, 139
tokens:

```text
For $x>0$, minimize $4/x+x$. Jensen needs a convexity check you have not done — carry out the legal opening.
<|S|>
<|0|> given: x>0; f=4/x+x
<|1|> goal: min 4/x+x
<|2|> route: am_gm
<|3|> gate: convexity unchecked ✗ jensen
<|4|> use: am_gm: 4/x+x ≥ 2√4
<|5|> eval: 2√4=2·2=4
<|6|> check: 4/2+2=4
<|7|> answer: 4
<|/S|>
<|A|>
4
<|/A|>
```

The DSL trace names the route (`route: am_gm`) and the gate it rejects. The
tool record does not: the statement is the minimum, and the proof is the
AM-GM square (`nlinarith [sq_nonneg (x - 2)]`).

## 4. Instance and IR

No generator of band 17 carries a structured instance (`cert_payload` is
`None`); every number of a record comes from the question.

- 17.2, 17.14: every draw gives ∠A and asks ∠C (794 of 794 angle draws over 17.2,
  17.14 and 18.9; 80 of the 17.14 ones name ∠C first: "Compute ∠C in cyclic
  ABCD with ∠A=10°"). The op reads
  the degree number, since the transcriber does not read `\angle`
  (`unknown-command`), and the statement names ∠ D A B and ∠ B C D. A
  generator that drew ∠B would make this statement wrong; §8 B-4 states the
  requirement.
- 17.4, 17.7 `crt`: the statement is `IsLeast {x : ℕ | x % m₁ = r₁ ∧ x % m₂ = r₂}`;
  the op merges the two congruences (`lean_numtheory.crt_system`) and refuses a
  system with no solution.
- 17.5: the moves +a and −b are multiples of m in every draw, so the residue
  of the start is invariant; the op refuses moves that m does not divide.
- 17.13: the op refuses PA = PB (a tangent) and PA·PB = PC² (D = C).
- 17.7 `ptolemy` (beside): `u` needs a cyclic quadrilateral with the five
  lengths. The op searches the lattice points of x² + y² = R² (R ≤ 130) and
  writes `u` at the configuration it finds; a quadrilateral with no lattice
  configuration has no `u` and is refused (the 149 rectangles of the old lane
  have none, for example 8 × 15).

## 5. Tool records

Every sampler record is the first admitted seed of its lane, rendered by
`make_record.py` from the lane block. The beside records carry the corrected
question of §8.

### 5.1 17.1

```lane
stage: 17.1
lane: bound
tool: lean
kind: value
type: int
hole-type: ℝ
declare: functions=q
op: quadratic_function_min(m1)
```

```lane
stage: 17.1
lane: exact_solve
tool: lean
kind: value
type: set
read: $0 => {$0}
hole-type: Set ℝ
op: quadratic_roots(m1)
```

```record
stage: 17.1
lane: bound
seed: 5
source: sampler
tool: lean
kind: value
tokens: 191
---
Solve or bound? Carry out the legal opening for $q(x)=x^2 + 200x + 10,000$ and give $\min q$.
<|tool|>lean
import Mathlib
theorem t (q : ℝ → ℝ) (h1 : ∀ x : ℝ, q x = x ^ 2 + 200 * x + 10000) : IsLeast (Set.range q) 0 := by
  refine ⟨⟨(-100), by rw [h1]; norm_num⟩, ?_⟩
  rintro v ⟨x, rfl⟩
  rw [h1]
  nlinarith [sq_nonneg (2 * x + 200)]
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 17.1
lane: exact_solve
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-1: the square is written expanded, so x is computed from the coefficients; the old question wrote (x − 1)^2=0, which prints the root
tokens: 182
---
Decide the opening — exact solve or completing-square bound — for $x^2 − 2x + 1=0$, and carry it out: give $x$.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | x ^ 2 - 2 * x + 1 = 0} = {1} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x - 1) * (x - 1) = 0 := by linear_combination h1
    rcases mul_eq_zero.1 h2 with h3 | h3 <;> linarith
  · rintro rfl
    norm_num
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 17.1
lane: exact_solve
seed: 2
source: beside
tool: lean
kind: value
note: §8 B-1: the square is written expanded; the old question wrote (x + 10)^2=0
tokens: 183
---
Open $x^2 + 20x + 100=0$ with the right route and give the solution $x$.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | x ^ 2 + 20 * x + 100 = 0} = {-10} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x + 10) * (x + 10) = 0 := by linear_combination h1
    rcases mul_eq_zero.1 h2 with h3 | h3 <;> linarith
  · rintro rfl
    norm_num
<|/tool|>
<|A|>−10<|/A|><|endoftext|>
```

### 5.2 17.2

```lane
stage: 17.2
lane: coordinate_intersection
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('^Line', q) => line_circle_count(n4, n1)
op: line_circle_count(n3, n4)
```

```lane
stage: 17.2
lane: synthetic_cyclic
tool: lean
kind: value
type: int
hole-type: ℝ
op: cyclic_opposite_angle(n1)
degenerate: n[0] == 90
```

```record
stage: 17.2
lane: coordinate_intersection
seed: 1
source: sampler
tool: lean
kind: value
tokens: 366
---
For circle $x^2+y^2=169$ and $y=0$, open with the right route and give the intersection count.
<|tool|>lean
import Mathlib
theorem t : {p : ℝ × ℝ | p.1 ^ 2 + p.2 ^ 2 = 169 ∧ p.2 = 0}.ncard = 2 := by
  have h1 : {p : ℝ × ℝ | p.1 ^ 2 + p.2 ^ 2 = 169 ∧ p.2 = 0} = {(13, 0), (-13, 0)} := by
    ext ⟨x, y⟩
    simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff, Prod.mk.injEq]
    constructor
    · rintro ⟨h2, rfl⟩
      have h3 : (x - 13) * (x + 13) = 0 := by nlinarith
      rcases mul_eq_zero.1 h3 with h4 | h4
      · left; exact ⟨by linarith, rfl⟩
      · right; exact ⟨by linarith, rfl⟩
    · rintro (⟨rfl, rfl⟩ | ⟨rfl, rfl⟩) <;> constructor <;> norm_num
  rw [h1, Set.ncard_pair (by norm_num)]
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 17.2
lane: synthetic_cyclic
seed: 5
source: sampler
tool: lean
kind: value
tokens: 1060
---
Cyclic quadrilateral $ABCD$ with $\angle A=160°$. Choose the synthetic or coordinate opening and carry it out: find $\angle C$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 160 * π / 180) : ∠ B C D = 20 * π / 180 := by
  have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
  have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
  have h7 : A ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_right] at h4
    nlinarith [Real.pi_pos]
  have h8 : A ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_left] at h4
    nlinarith [Real.pi_pos]
  have h9 : (∡ B A D).sign ≠ 0 := by
    rw [Real.Angle.sign_ne_zero_iff, EuclideanGeometry.oangle_ne_zero_and_ne_pi_iff_affineIndependent]
    exact (h1.subset (by intro x; simp; tauto)).affineIndependent_of_ne h7.symm h3.left_ne_right h8
  have h10 := h2.oangle_sign_eq_of_sbtw h3
  have h11 := h2.symm.oangle_sign_eq_of_sbtw h3
  have h12 : C ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_right, Real.Angle.sign_zero, EuclideanGeometry.oangle_rotate_sign] at h10
    exact h9 h10
  have h13 : C ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_left, Real.Angle.sign_zero, EuclideanGeometry.oangle_rev, Real.Angle.sign_neg] at h11
    revert h9 h11
    cases (∡ B A C).sign <;> decide +kernel
  have h14 : (2 : ℤ) • ∡ B C D = (2 : ℤ) • ∡ B A D :=
    (h1.subset (by intro x; simp; tauto) : EuclideanGeometry.Cospherical {B, C, A, D}).two_zsmul_oangle_eq h12 h13 h7 h8
  have h15 : (∡ B C D).sign = -(∡ B A D).sign := by
    rw [← EuclideanGeometry.oangle_rotate_sign B C D, h11, ← EuclideanGeometry.oangle_rotate_sign C A B,
      ← EuclideanGeometry.oangle_rotate_sign A B C, EuclideanGeometry.oangle_rev A C B, Real.Angle.sign_neg, ← h10,
      EuclideanGeometry.oangle_rotate_sign B A D]
  have h16 := EuclideanGeometry.cos_oangle_eq_cos_angle h12.symm h13.symm
  rw [Real.Angle.eq_add_pi_of_two_zsmul_eq_of_sign_eq_neg _ _ h14 h15 h9, Real.Angle.cos_add_pi,
    EuclideanGeometry.cos_oangle_eq_cos_angle h7.symm h8.symm, EuclideanGeometry.angle_comm, h4, ← Real.cos_pi_sub] at h16
  have h17 := Real.injOn_cos ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨EuclideanGeometry.angle_nonneg B C D, EuclideanGeometry.angle_le_pi B C D⟩ h16
  linarith
<|/tool|>
<|A|>20<|/A|><|endoftext|>
```

### 5.3 17.3

```lane
stage: 17.3
lane: direct_count_subsets
tool: lean
kind: value
type: int
hole-type: ℕ
op: subset_count(n1)
```

```lane
stage: 17.3
lane: recurrence_tiling
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('1×', q) => monomer_domino_tilings(n2)
op: monomer_domino_tilings(n1)
exclude: search('(length-|1×)(1[2-9]|[2-9][0-9])', q)
```

```record
stage: 17.3
lane: direct_count_subsets
seed: 78
source: sampler
tool: lean
kind: value
tokens: 98
---
A set has 6 elements. Choose the opening and report its number of subsets.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (α : Type) (S : Finset α) (h1 : S.card = 6) : S.powerset.card = 64 := by
  rw [Finset.card_powerset, h1]
  norm_num
<|/tool|>
<|A|>64<|/A|><|endoftext|>
```

```record
stage: 17.3
lane: recurrence_tiling
seed: 132
source: sampler
tool: lean
kind: value
tokens: 133
---
Tilings of a length-9 board by monomers and dominoes: choose direct counting or a recurrence and carry it out.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ((Finset.Icc 0 9).powerset.filter (fun s : Finset ℕ => 0 ∈ s ∧ 9 ∈ s ∧ ∀ n ∈ s, n < 9 → n + 1 ∈ s ∨ n + 2 ∈ s)).card = 55 := by
  decide +kernel
<|/tool|>
<|A|>55<|/A|><|endoftext|>
```

W-API2 (maintainer ruling 6, 2026-11-06) makes both 17.3 lanes dual. The Python half counts the objects the question names; it does not run the route the question asks the solver to choose. `subset_count` (`ops/counting_b.py`) prints the sum of `math.comb(n, k)` or of `sympy.binomial(n, k)` over k (the counting calls), or `len(list(sympy.subsets(range(n))))`. That last one is the lane's one enumeration variant (W-LIBFIRST, 2026-11-07): the question offers "direct counting", and 17.3 is the one host of `sympy.subsets` that ruling 6 names. The second enumeration, the length of `itertools.product(range(2), repeat=n)`, is gone: it listed 2^n tuples where a counting call exists. The tiling lane reuses band 15's `tilings_1_2` (`ops/arith.py`): `sympy.fibonacci(n + 1)`, the sum over the domino count k of `math.comb(n − k, k)`, or the sequences of 1s and 2s that sum to n (n ≤ 18). The `1` and `2` of `$1×n$` and `tiles of size 1 and 2` are the board's height and the tile sizes (`wording: 1 2`). The Lean block's kernel bound (length ≤ 11) does not apply to Python.

```lane
stage: 17.3
lane: direct_count_subsets
tool: python
type: int
op: subset_count(n1)
```

```record
stage: 17.3
lane: direct_count_subsets
seed: 1
source: sampler
tool: python
kind: value
tokens: 64
---
How many subsets does a 6-element set have? Choose direct counting or a recurrence and carry it out.
Use Python.
<|tool|>python
import math
print(sum(math.comb(6, k) for k in range(6 + 1)))
<|/tool|>
<|A|>64<|/A|><|endoftext|>
```

```record
stage: 17.3
lane: direct_count_subsets
seed: 18
source: sampler
tool: python
kind: value
tokens: 65
---
Open with the right route and give the subset count of a 12-element set.
Use Python.
<|tool|>python
import math
print(sum(math.comb(12, k) for k in range(12 + 1)))
<|/tool|>
<|A|>4,096<|/A|><|endoftext|>
```

```lane
stage: 17.3
lane: recurrence_tiling
tool: python
type: int
wording: 1 2
op: search('1×', q) => tilings_1_2(n2)
op: tilings_1_2(n1)
```

```record
stage: 17.3
lane: recurrence_tiling
seed: 7
source: sampler
tool: python
kind: value
tokens: 86
---
Tilings of a length-9 board by monomers and dominoes: choose direct counting or a recurrence and carry it out.
Use Python.
<|tool|>python
import itertools
print(sum(1 for k in range(9 + 1) for s in itertools.product((1, 2), repeat=k) if sum(s) == 9))
<|/tool|>
<|A|>55<|/A|><|endoftext|>
```

```record
stage: 17.3
lane: recurrence_tiling
seed: 148
source: sampler
tool: python
kind: value
tokens: 62
---
Open with the right route and report the number of monomer/domino tilings of a length-16 board.
Use Python.
<|tool|>python
import sympy
print(sympy.fibonacci(16 + 1))
<|/tool|>
<|A|>1,597<|/A|><|endoftext|>
```

### 5.4 17.4

```lane
stage: 17.4
lane: crt
tool: lean
kind: value
type: int
hole-type: ℕ
wording: 0
op: search('^(Find|Open)', q) => crt_least(n2, n3, n4, n5)
op: crt_least(n1, n2, n3, n4)
degenerate: (search('^(Find|Open)', q) and n[1] == n[3]) or (not search('^(Find|Open)', q) and n[0] == n[2])
```

```lane
stage: 17.4
lane: finite_bound_divisors
tool: lean
kind: value
type: int
hole-type: ℕ
wording: 0
op: divisor_pair_count(n1)
```

```lane
stage: 17.4
lane: modular_table
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('^(For|Which)', q) => square_root_count(n4, n5, n2, n3)
op: square_root_count(n1, n2, n4, n5)
```

```record
stage: 17.4
lane: crt
seed: 1
source: sampler
tool: lean
kind: value
tokens: 138
---
Open with the right number-theory route and give the least $x\ge 0$ solving $x\equiv 0\pmod 5$, $x\equiv 7\pmod 9$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {x : ℕ | x % 5 = 0 ∧ x % 9 = 7} 25 := by
  refine ⟨by norm_num, ?_⟩
  intro x h1
  simp only [Set.mem_setOf_eq] at h1
  omega
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

```record
stage: 17.4
lane: finite_bound_divisors
seed: 7
source: sampler
tool: lean
kind: value
tokens: 92
---
How many pairs of positive integers $x\le y$ have $xy=48$? Pick the opening and carry it out.
<|tool|>lean
import Mathlib
theorem t : ((Nat.divisorsAntidiagonal 48).filter (fun p : ℕ × ℕ => p.1 ≤ p.2)).card = 5 := by
  decide +kernel
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```record
stage: 17.4
lane: modular_table
seed: 5
source: sampler
tool: lean
kind: value
tokens: 100
---
Report the number of $x\in\{0,…,2\}$ with $x^2\equiv 1\pmod 3$ after picking the opening.
<|tool|>lean
import Mathlib
theorem t : ((Finset.Icc 0 2).filter (fun x : ℕ => x ^ 2 % 3 = 1)).card = 2 := by
  decide +kernel
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

### 5.5 17.5

```lane
stage: 17.5
lane: residue_mixed residue_mod3 residue_mod5
tool: lean
kind: value
type: int
read: $0 (mod 3) => $0
read: $0 (mod 4) => $0
read: $0 (mod 5) => $0
read: $0 (mod 6) => $0
read: $0 (mod 7) => $0
read: $0 (mod 9) => $0
hole-type: ℤ
op: search('^What residue', q) => move_residue(n2, n3, n4, n1)
op: move_residue(n1, n2, n3, n4)
```

```record
stage: 17.5
lane: residue_mixed
seed: 5
source: sampler
tool: lean
kind: value
tokens: 143
---
What residue mod 7 does a counter starting at 20 keep under moves +7 or −14?
<|tool|>lean
import Mathlib
theorem t : ∀ n : ℤ, Relation.ReflTransGen (fun a b : ℤ => b = a + 7 ∨ b = a - 14) 20 n → n % 7 = 6 := by
  intro n h1
  induction h1 with
  | refl => norm_num
  | tail _ h2 h3 => rcases h2 with rfl | rfl <;> omega
<|/tool|>
<|A|>6 (mod 7)<|/A|><|endoftext|>
```

```record
stage: 17.5
lane: residue_mod3
seed: 1
source: sampler
tool: lean
kind: value
tokens: 152
---
A counter starts at 13; each move may +3 or −6. Which residue modulo 3 is invariant, and what is its value?
<|tool|>lean
import Mathlib
theorem t : ∀ n : ℤ, Relation.ReflTransGen (fun a b : ℤ => b = a + 3 ∨ b = a - 6) 13 n → n % 3 = 1 := by
  intro n h1
  induction h1 with
  | refl => norm_num
  | tail _ h2 h3 => rcases h2 with rfl | rfl <;> omega
<|/tool|>
<|A|>1 (mod 3)<|/A|><|endoftext|>
```

```record
stage: 17.5
lane: residue_mod5
seed: 7
source: sampler
tool: lean
kind: value
tokens: 154
---
A counter starts at 45; each move may +5 or −10. Which residue modulo 5 is invariant, and what is its value?
<|tool|>lean
import Mathlib
theorem t : ∀ n : ℤ, Relation.ReflTransGen (fun a b : ℤ => b = a + 5 ∨ b = a - 10) 45 n → n % 5 = 0 := by
  intro n h1
  induction h1 with
  | refl => norm_num
  | tail _ h2 h3 => rcases h2 with rfl | rfl <;> omega
<|/tool|>
<|A|>0 (mod 5)<|/A|><|endoftext|>
```

### 5.6 17.6

```lane
stage: 17.6
lane: symmetric_substitution
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^Compute', q) => reciprocal_square_sum(n5)
op: reciprocal_square_sum(n2)
```

```lane
stage: 17.6
lane: inner_substitution
tool: lean
kind: value
type: set
read: $0, $1 => {$0, $1}
hole-type: Set ℝ
op: search('^List', q) => quadratic_roots(m2)
op: quadratic_roots(m1)
```

```record
stage: 17.6
lane: inner_substitution
seed: 5
source: sampler
tool: lean
kind: value
tokens: 244
---
Solve $(x − 100)^2 − 22(x − 100) + 120=0$ — pick the substitution route and list every $x$.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | (x - 100) ^ 2 - 22 * (x - 100) + 120 = 0} = {110, 112} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x - 110) * (x - 112) = 0 := by linear_combination h1
    rcases mul_eq_zero.1 h2 with h3 | h3
    · left; linarith
    · right; linarith
  · rintro (rfl | rfl) <;> norm_num
<|/tool|>
<|A|>110, 112<|/A|><|endoftext|>
```

```record
stage: 17.6
lane: symmetric_substitution
seed: 1
source: sampler
tool: lean
kind: value
tokens: 170
---
$x+1/x=7$. Choose the substitution opening and carry it out: find $x^2+1/x^2$.
<|tool|>lean
import Mathlib
theorem t (x : ℝ) (h1 : x + 1 / x = 7) : x ^ 2 + 1 / x ^ 2 = 47 := by
  have h2 : x ≠ 0 := by
    rintro rfl
    norm_num at h1
  have h3 : x ^ 2 + 1 / x ^ 2 = (x + 1 / x) ^ 2 - 2 := by
    field_simp
    ring
  rw [h3, h1]
  norm_num
<|/tool|>
<|A|>47<|/A|><|endoftext|>
```

### 5.7 17.7

```lane
stage: 17.7
lane: am_gm
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^Recognize', q) => reciprocal_sum_min(n1)
op: reciprocal_sum_min(n2)
```

```lane
stage: 17.7
lane: crt
tool: lean
kind: value
type: int
hole-type: ℕ
wording: 0
op: search('^Which', q) => crt_least(n1, n2, n3, n4)
op: crt_least(n2, n3, n4, n5)
degenerate: (search('^Which', q) and n[0] == n[2]) or (not search('^Which', q) and n[1] == n[3])
```

```lane
stage: 17.7
lane: ptolemy
tool: lean
kind: value
type: int
hole-type: ℝ
op: ptolemy_diagonal(m2, m3, m4, m5, m6)
```

```record
stage: 17.7
lane: am_gm
seed: 7
source: sampler
tool: lean
kind: value
tokens: 147
---
$x>0$. Recognize the theorem and compute $\min\,(144/x+x)$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = 144 / x + x} 24 := by
  refine ⟨⟨12, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - 12)]
<|/tool|>
<|A|>24<|/A|><|endoftext|>
```

```record
stage: 17.7
lane: crt
seed: 5
source: sampler
tool: lean
kind: value
tokens: 133
---
Name the theorem and find the least $x\ge 0$ with $x\equiv 0\pmod 8$, $x\equiv 7\pmod 9$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {x : ℕ | x % 8 = 0 ∧ x % 9 = 7} 16 := by
  refine ⟨by norm_num, ?_⟩
  intro x h1
  simp only [Set.mem_setOf_eq] at h1
  omega
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

```record
stage: 17.7
lane: ptolemy
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-2: the numbers changed (the instance distribution is the requirement): the old draw is the rectangle 8 × 15, where BD = AC; this quadrilateral is the lattice points (−24, −7), (0, −25), (24, −7), (24, 7) of x² + y² = 625
tokens: 282
---
Recognize the theorem for cyclic $ABCD$ ($AB=30$, $CD=14$, $BC=30$, $DA=50$, $AC=48$) and compute $BD$.
<|tool|>lean
import Mathlib
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : dist A B = 30) (h5 : dist C D = 14) (h6 : dist B C = 30) (h7 : dist D A = 50) (h8 : dist A C = 48) : dist B D = 40 := by
  have h9 := EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical h1 h2.angle₁₂₃_eq_pi h3.angle₁₂₃_eq_pi
  rw [h4, h5, h6, h7, h8] at h9
  linarith
<|/tool|>
<|A|>40<|/A|><|endoftext|>
```

```record
stage: 17.7
lane: ptolemy
seed: 2
source: beside
tool: lean
kind: value
note: §8 B-2: the numbers changed: the old draw is the rectangle 9 × 12; this quadrilateral is the lattice points (−63, −16), (−33, −56), (33, −56), (63, 16) of x² + y² = 4,225
tokens: 287
---
In cyclic $ABCD$ with $AB=50$, $CD=78$, $BC=66$, $DA=130$, $AC=104$, name the theorem and find $BD$.
<|tool|>lean
import Mathlib
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : dist A B = 50) (h5 : dist C D = 78) (h6 : dist B C = 66) (h7 : dist D A = 130) (h8 : dist A C = 104) : dist B D = 120 := by
  have h9 := EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical h1 h2.angle₁₂₃_eq_pi h3.angle₁₂₃_eq_pi
  rw [h4, h5, h6, h7, h8] at h9
  linarith
<|/tool|>
<|A|>120<|/A|><|endoftext|>
```

### 5.8 17.8

```lane
stage: 17.8
lane: core distractor domain edge handoff repair
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^(Open|Minimize)', q) => reciprocal_sum_min(n1)
op: reciprocal_sum_min(n2)
```

```record
stage: 17.8
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 149
---
For $x>0$, minimize $4/x+x$. Jensen needs a convexity check you have not done — carry out the legal opening.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = 4 / x + x} 4 := by
  refine ⟨⟨2, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - 2)]
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 17.8
lane: distractor
seed: 9
source: sampler
tool: lean
kind: value
tokens: 153
---
Minimize $100/x+x$ over $x>0$ using the theorem whose preconditions hold; give the value.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = 100 / x + x} 20 := by
  refine ⟨⟨10, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - 10)]
<|/tool|>
<|A|>20<|/A|><|endoftext|>
```

```record
stage: 17.8
lane: domain
seed: 7
source: sampler
tool: lean
kind: value
tokens: 144
---
Open $\min\,(9/x+x)$ ($x>0$) with the legal inequality and report the minimum.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = 9 / x + x} 6 := by
  refine ⟨⟨3, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - 3)]
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

```record
stage: 17.8
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 145
---
Minimize $1/x+x$ over $x>0$ using the theorem whose preconditions hold; give the value.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = 1 / x + x} 2 := by
  refine ⟨⟨1, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - 1)]
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 17.8
lane: handoff
seed: 19
source: sampler
tool: lean
kind: value
tokens: 142
---
Compute $\min_{x>0}(1/x+x)$ after rejecting the theorem with an unchecked precondition.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = 1 / x + x} 2 := by
  refine ⟨⟨1, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - 1)]
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 17.8
lane: repair
seed: 5
source: sampler
tool: lean
kind: value
tokens: 149
---
Minimize $36/x+x$ over $x>0$ using the theorem whose preconditions hold; give the value.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = 36 / x + x} 12 := by
  refine ⟨⟨6, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  field_simp
  nlinarith [sq_nonneg (x - 6)]
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

### 5.9 17.9

```lane
stage: 17.9
lane: core distractor domain edge handoff repair
tool: lean
kind: value verdict
type: int
hole-type: ℝ
type: none => label
op: search('^(For|Given)', q) => degenerate_linear(n2, n3, n1)
op: degenerate_linear(n1, n2, n3)
```

```record
stage: 17.9
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 114
---
For $a=1$, solve $(a-2)x=-2$ and give $x$ (or `none` when degenerate).
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | (1 - 2) * x = -2} = {2} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor <;> intro h1 <;> linarith
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 17.9
lane: distractor
seed: 9
source: sampler
tool: lean
kind: value
tokens: 116
---
For $a=8$, solve $(a-10)x=-4$ and give $x$ (or `none` when degenerate).
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | (8 - 10) * x = -4} = {2} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor <;> intro h1 <;> linarith
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 17.9
lane: domain
seed: 7
source: sampler
tool: lean
kind: value
tokens: 119
---
Solve $(a-3)x=-24$ for $a=11$; state the degenerate $a$ if it fails.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | (11 - 3) * x = -24} = {-3} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor <;> intro h1 <;> linarith
<|/tool|>
<|A|>−3<|/A|><|endoftext|>
```

```record
stage: 17.9
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 117
---
Solve $(a-10)x=-20$ for $a=0$; state the degenerate $a$ if it fails.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | (0 - 10) * x = -20} = {2} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor <;> intro h1 <;> linarith
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 17.9
lane: handoff
seed: 19
source: sampler
tool: lean
kind: value
tokens: 118
---
Given $a=50$, carry out the legal opening for $(a-2)x=-144$ and give $x$.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | (50 - 2) * x = -144} = {-3} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor <;> intro h1 <;> linarith
<|/tool|>
<|A|>−3<|/A|><|endoftext|>
```

```record
stage: 17.9
lane: repair
seed: 5
source: sampler
tool: lean
kind: value
tokens: 117
---
Solve $(a-5)x=42$ for $a=11$; state the degenerate $a$ if it fails.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | (11 - 5) * x = 42} = {7} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor <;> intro h1 <;> linarith
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

### 5.10 17.10

```lane
stage: 17.10
lane: core distractor domain edge handoff repair
tool: lean
kind: value
type: set
read: $0 => {$0}
hole-type: Finset ℕ
op: search('^Compute', q) => linear_congruence_range(n1, n2, n3, n4, n5)
op: linear_congruence_set(n1, n2, n3)
degenerate: (search('^Compute', q) and n[3] == 0 and gcd(n[2], n[4]) == 1) or (not search('^Compute', q) and n[1] == 0 and gcd(n[0], n[2]) == 1)
```

```record
stage: 17.10
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 90
---
For $2x\equiv 2\pmod 7$, run the legal opening (single modulus) and report $x$.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 7).filter (fun x : ℕ => 2 * x % 7 = 2 % 7) = {1} := by
  decide +kernel
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 17.10
lane: distractor
seed: 9
source: sampler
tool: lean
kind: value
tokens: 90
---
For $3x\equiv 2\pmod 5$, run the legal opening (single modulus) and report $x$.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 5).filter (fun x : ℕ => 3 * x % 5 = 2 % 5) = {4} := by
  decide +kernel
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 17.10
lane: domain
seed: 13
source: sampler
tool: lean
kind: value
tokens: 96
---
For $4x\equiv 10\pmod 11$, run the legal opening (single modulus) and report $x$.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 11).filter (fun x : ℕ => 4 * x % 11 = 10 % 11) = {8} := by
  decide +kernel
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

```record
stage: 17.10
lane: edge
seed: 3
source: sampler
tool: lean
kind: value
tokens: 89
---
One congruence $3x\equiv 4\pmod 5$: pick inverse over CRT and compute $x$.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 5).filter (fun x : ℕ => 3 * x % 5 = 4 % 5) = {3} := by
  decide +kernel
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 17.10
lane: handoff
seed: 20
source: sampler
tool: lean
kind: value
tokens: 87
---
Give $x$ with $5x\equiv 1\pmod 9$ after the gcd gate.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 9).filter (fun x : ℕ => 5 * x % 9 = 1 % 9) = {2} := by
  decide +kernel
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 17.10
lane: repair
seed: 5
source: sampler
tool: lean
kind: value
tokens: 97
---
Compute $x\in\{0,…,10\}$ with $7x\equiv 10\pmod 11$.
<|tool|>lean
import Mathlib
theorem t : (Finset.Icc 0 10).filter (fun x : ℕ => 7 * x % 11 = 10) = {3} := by
  decide +kernel
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

### 5.11 17.11

```lane
stage: 17.11
lane: core distractor domain edge handoff repair
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('1×', q) => monomer_domino_tilings(n2)
op: search('[Tt]ilings', q) => monomer_domino_tilings(n1)
op: subset_count(n1)
exclude: search('(length-|1×)(1[2-9]|[2-9][0-9])', q)
```

```record
stage: 17.11
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 93
---
A 3-element set: run the legal counting opening and report #subsets.
<|tool|>lean
import Mathlib
theorem t (α : Type) (S : Finset α) (h1 : S.card = 3) : S.powerset.card = 8 := by
  rw [Finset.card_powerset, h1]
  norm_num
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

```record
stage: 17.11
lane: distractor
seed: 9
source: sampler
tool: lean
kind: value
tokens: 130
---
Count monomer/domino tilings of a $1×7$ board; choose a recurrence over direct counting and give the total.
<|tool|>lean
import Mathlib
theorem t : ((Finset.Icc 0 7).powerset.filter (fun s : Finset ℕ => 0 ∈ s ∧ 7 ∈ s ∧ ∀ n ∈ s, n < 7 → n + 1 ∈ s ∨ n + 2 ∈ s)).card = 21 := by
  decide +kernel
<|/tool|>
<|A|>21<|/A|><|endoftext|>
```

```record
stage: 17.11
lane: domain
seed: 7
source: sampler
tool: lean
kind: value
tokens: 101
---
How many subsets does a 8-element set have? Independent choices — pick the method and execute it.
<|tool|>lean
import Mathlib
theorem t (α : Type) (S : Finset α) (h1 : S.card = 8) : S.powerset.card = 256 := by
  rw [Finset.card_powerset, h1]
  norm_num
<|/tool|>
<|A|>256<|/A|><|endoftext|>
```

```record
stage: 17.11
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 106
---
How many subsets does a 13-element set have? Independent choices — pick the method and execute it.
<|tool|>lean
import Mathlib
theorem t (α : Type) (S : Finset α) (h1 : S.card = 13) : S.powerset.card = 8192 := by
  rw [Finset.card_powerset, h1]
  norm_num
<|/tool|>
<|A|>8,192<|/A|><|endoftext|>
```

```record
stage: 17.11
lane: handoff
seed: 19
source: sampler
tool: lean
kind: value
tokens: 106
---
How many subsets does a 10-element set have? Independent choices — pick the method and execute it.
<|tool|>lean
import Mathlib
theorem t (α : Type) (S : Finset α) (h1 : S.card = 10) : S.powerset.card = 1024 := by
  rw [Finset.card_powerset, h1]
  norm_num
<|/tool|>
<|A|>1,024<|/A|><|endoftext|>
```

```record
stage: 17.11
lane: repair
seed: 6
source: sampler
tool: lean
kind: value
tokens: 97
---
A 9-element set: run the legal counting opening and report #subsets.
<|tool|>lean
import Mathlib
theorem t (α : Type) (S : Finset α) (h1 : S.card = 9) : S.powerset.card = 512 := by
  rw [Finset.card_powerset, h1]
  norm_num
<|/tool|>
<|A|>512<|/A|><|endoftext|>
```

### 5.12 17.12

```lane
stage: 17.12
lane: core distractor domain edge handoff repair
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^(Report|Compute)', q) => step_recurrence_value(n3, n5, n1)
op: search('^\\$f\\(0\\)', q) => step_recurrence_value(n4, n2, n5)
op: step_recurrence_value(n2, n4, n5)
degenerate: any((t[1] == 0 and (t[0] == 1 or t[2] == 1)) or t[0] == 0 or t[2] == 0 for t in [[[n[1], n[3], n[4]], [n[2], n[4], n[0]], [n[3], n[1], n[4]]][search('^(Report|Compute)', q) + 2 * search('^\\$f\\(0\\)', q)]])
```

```record
stage: 17.12
lane: core
seed: 14
source: sampler
tool: lean
kind: value
tokens: 198
---
Report $f(10)$ when $f(x+1)=f(x)+10$ and $f(0)=10$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x : ℝ, f (x + 1) = f x + 10) (h2 : f 0 = 10) : f 10 = 110 := by
  have h3 : ∀ n : ℕ, f n = 10 + 10 * n := by
    intro n
    induction n with
    | zero => simpa using h2
    | succ n ih => push_cast; linear_combination h1 n + ih
  have h4 := h3 10
  push_cast at h4
  linarith
<|/tool|>
<|A|>110<|/A|><|endoftext|>
```

```record
stage: 17.12
lane: distractor
seed: 9
source: sampler
tool: lean
kind: value
tokens: 196
---
Given $f(x+1)=f(x)+3$ and $f(0)=10$, run the chain substitution and give $f(3)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x : ℝ, f (x + 1) = f x + 3) (h2 : f 0 = 10) : f 3 = 19 := by
  have h3 : ∀ n : ℕ, f n = 10 + 3 * n := by
    intro n
    induction n with
    | zero => simpa using h2
    | succ n ih => push_cast; linear_combination h1 n + ih
  have h4 := h3 3
  push_cast at h4
  linarith
<|/tool|>
<|A|>19<|/A|><|endoftext|>
```

```record
stage: 17.12
lane: domain
seed: 7
source: sampler
tool: lean
kind: value
tokens: 195
---
$f(x+1)=f(x)+5$, $f(0)=1$; find $f(6)$ — which first substitution? Carry it out.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x : ℝ, f (x + 1) = f x + 5) (h2 : f 0 = 1) : f 6 = 31 := by
  have h3 : ∀ n : ℕ, f n = 1 + 5 * n := by
    intro n
    induction n with
    | zero => simpa using h2
    | succ n ih => push_cast; linear_combination h1 n + ih
  have h4 := h3 6
  push_cast at h4
  linarith
<|/tool|>
<|A|>31<|/A|><|endoftext|>
```

```record
stage: 17.12
lane: edge
seed: 3
source: sampler
tool: lean
kind: value
tokens: 192
---
$f(0)=0$, $f(x+1)=f(x)+3$: choose the chain over an inner substitution and give $f(5)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x : ℝ, f (x + 1) = f x + 3) (h2 : f 0 = 0) : f 5 = 15 := by
  have h3 : ∀ n : ℕ, f n = 3 * n := by
    intro n
    induction n with
    | zero => simpa using h2
    | succ n ih => push_cast; linear_combination h1 n + ih
  have h4 := h3 5
  push_cast at h4
  linarith
<|/tool|>
<|A|>15<|/A|><|endoftext|>
```

```record
stage: 17.12
lane: handoff
seed: 20
source: sampler
tool: lean
kind: value
tokens: 200
---
$f(x+1)=f(x)+2$, $f(0)=99$; find $f(3)$ — which first substitution? Carry it out.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x : ℝ, f (x + 1) = f x + 2) (h2 : f 0 = 99) : f 3 = 105 := by
  have h3 : ∀ n : ℕ, f n = 99 + 2 * n := by
    intro n
    induction n with
    | zero => simpa using h2
    | succ n ih => push_cast; linear_combination h1 n + ih
  have h4 := h3 3
  push_cast at h4
  linarith
<|/tool|>
<|A|>105<|/A|><|endoftext|>
```

```record
stage: 17.12
lane: repair
seed: 5
source: sampler
tool: lean
kind: value
tokens: 190
---
Report $f(3)$ when $f(x+1)=f(x)+10$ and $f(0)=2$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x : ℝ, f (x + 1) = f x + 10) (h2 : f 0 = 2) : f 3 = 32 := by
  have h3 : ∀ n : ℕ, f n = 2 + 10 * n := by
    intro n
    induction n with
    | zero => simpa using h2
    | succ n ih => push_cast; linear_combination h1 n + ih
  have h4 := h3 3
  push_cast at h4
  linarith
<|/tool|>
<|A|>32<|/A|><|endoftext|>
```

### 5.13 17.13

```lane
stage: 17.13
lane: core distractor domain edge handoff repair
tool: lean
kind: value
type: int
hole-type: ℝ
op: secant_power(n1, n2, n3)
degenerate: n[0] == n[1] or n[0] * n[1] == n[2] * n[2]
degenerate: n[2] == n[0] or n[2] == n[1]
```

```record
stage: 17.13
lane: core
seed: 14
source: sampler
tool: lean
kind: value
tokens: 245
---
From $P$ outside, $PA·PB=PC·PD$ with $PA=2$, $PB=36$, $PC=8$; give $PD$.
<|tool|>lean
import Mathlib
open EuclideanGeometry
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : A ≠ B) (h3 : C ≠ D) (h4 : ∠ A P B = 0) (h5 : ∠ C P D = 0) (h6 : dist A P = 2) (h7 : dist B P = 36) (h8 : dist C P = 8) : dist D P = 9 := by
  have h9 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_zero h1 h2 h3 h4 h5
  rw [h6, h7, h8] at h9
  linarith
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 17.13
lane: distractor
seed: 9
source: sampler
tool: lean
kind: value
tokens: 237
---
Power of a point at external $P$: $PA=3$, $PB=12$, $PC=4$. Compute $PD$.
<|tool|>lean
import Mathlib
open EuclideanGeometry
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : A ≠ B) (h3 : C ≠ D) (h4 : ∠ A P B = 0) (h5 : ∠ C P D = 0) (h6 : dist A P = 3) (h7 : dist B P = 12) (h8 : dist C P = 4) : dist D P = 9 := by
  have h9 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_zero h1 h2 h3 h4 h5
  rw [h6, h7, h8] at h9
  linarith
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 17.13
lane: domain
seed: 47
source: sampler
tool: lean
kind: value
tokens: 242
---
$P$ outside a circle, $PA=3$, $PB=4$, $PC=6$: run power-of-a-point and report $PD$.
<|tool|>lean
import Mathlib
open EuclideanGeometry
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : A ≠ B) (h3 : C ≠ D) (h4 : ∠ A P B = 0) (h5 : ∠ C P D = 0) (h6 : dist A P = 3) (h7 : dist B P = 4) (h8 : dist C P = 6) : dist D P = 2 := by
  have h9 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_zero h1 h2 h3 h4 h5
  rw [h6, h7, h8] at h9
  linarith
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 17.13
lane: edge
seed: 4
source: sampler
tool: lean
kind: value
tokens: 244
---
$P$ outside a circle, $PA=5$, $PB=8$, $PC=2$: run power-of-a-point and report $PD$.
<|tool|>lean
import Mathlib
open EuclideanGeometry
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : A ≠ B) (h3 : C ≠ D) (h4 : ∠ A P B = 0) (h5 : ∠ C P D = 0) (h6 : dist A P = 5) (h7 : dist B P = 8) (h8 : dist C P = 2) : dist D P = 20 := by
  have h9 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_zero h1 h2 h3 h4 h5
  rw [h6, h7, h8] at h9
  linarith
<|/tool|>
<|A|>20<|/A|><|endoftext|>
```

```record
stage: 17.13
lane: handoff
seed: 19
source: sampler
tool: lean
kind: value
tokens: 234
---
Use the external point relation ($PA=1$, $PB=16$, $PC=8$) to find $PD$.
<|tool|>lean
import Mathlib
open EuclideanGeometry
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : A ≠ B) (h3 : C ≠ D) (h4 : ∠ A P B = 0) (h5 : ∠ C P D = 0) (h6 : dist A P = 1) (h7 : dist B P = 16) (h8 : dist C P = 8) : dist D P = 2 := by
  have h9 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_zero h1 h2 h3 h4 h5
  rw [h6, h7, h8] at h9
  linarith
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 17.13
lane: repair
seed: 17
source: sampler
tool: lean
kind: value
tokens: 243
---
From $P$ outside, $PA·PB=PC·PD$ with $PA=3$, $PB=8$, $PC=4$; give $PD$.
<|tool|>lean
import Mathlib
open EuclideanGeometry
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : A ≠ B) (h3 : C ≠ D) (h4 : ∠ A P B = 0) (h5 : ∠ C P D = 0) (h6 : dist A P = 3) (h7 : dist B P = 8) (h8 : dist C P = 4) : dist D P = 6 := by
  have h9 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_zero h1 h2 h3 h4 h5
  rw [h6, h7, h8] at h9
  linarith
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

### 5.14 17.14

```lane
stage: 17.14
lane: core distractor domain edge handoff repair
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('[Cc]yclic', q) => cyclic_opposite_angle(n1)
op: origin_distance(n3, n4)
exclude: search('\\(−?\\d+,−?\\d{3}\\)', q)
```

```record
stage: 17.14
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 133
---
Find $AB$ for $A=(0,0)$, $B=(9,12)$ using the coordinate opening.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[9, 12] = 15 := by
  rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>15<|/A|><|endoftext|>
```

```record
stage: 17.14
lane: distractor
seed: 9
source: sampler
tool: lean
kind: value
tokens: 1051
---
For cyclic $ABCD$ with $\angle A=72°$, run the synthetic opening and give $\angle C$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 72 * π / 180) : ∠ B C D = 108 * π / 180 := by
  have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
  have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
  have h7 : A ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_right] at h4
    nlinarith [Real.pi_pos]
  have h8 : A ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_left] at h4
    nlinarith [Real.pi_pos]
  have h9 : (∡ B A D).sign ≠ 0 := by
    rw [Real.Angle.sign_ne_zero_iff, EuclideanGeometry.oangle_ne_zero_and_ne_pi_iff_affineIndependent]
    exact (h1.subset (by intro x; simp; tauto)).affineIndependent_of_ne h7.symm h3.left_ne_right h8
  have h10 := h2.oangle_sign_eq_of_sbtw h3
  have h11 := h2.symm.oangle_sign_eq_of_sbtw h3
  have h12 : C ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_right, Real.Angle.sign_zero, EuclideanGeometry.oangle_rotate_sign] at h10
    exact h9 h10
  have h13 : C ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_left, Real.Angle.sign_zero, EuclideanGeometry.oangle_rev, Real.Angle.sign_neg] at h11
    revert h9 h11
    cases (∡ B A C).sign <;> decide +kernel
  have h14 : (2 : ℤ) • ∡ B C D = (2 : ℤ) • ∡ B A D :=
    (h1.subset (by intro x; simp; tauto) : EuclideanGeometry.Cospherical {B, C, A, D}).two_zsmul_oangle_eq h12 h13 h7 h8
  have h15 : (∡ B C D).sign = -(∡ B A D).sign := by
    rw [← EuclideanGeometry.oangle_rotate_sign B C D, h11, ← EuclideanGeometry.oangle_rotate_sign C A B,
      ← EuclideanGeometry.oangle_rotate_sign A B C, EuclideanGeometry.oangle_rev A C B, Real.Angle.sign_neg, ← h10,
      EuclideanGeometry.oangle_rotate_sign B A D]
  have h16 := EuclideanGeometry.cos_oangle_eq_cos_angle h12.symm h13.symm
  rw [Real.Angle.eq_add_pi_of_two_zsmul_eq_of_sign_eq_neg _ _ h14 h15 h9, Real.Angle.cos_add_pi,
    EuclideanGeometry.cos_oangle_eq_cos_angle h7.symm h8.symm, EuclideanGeometry.angle_comm, h4, ← Real.cos_pi_sub] at h16
  have h17 := Real.injOn_cos ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨EuclideanGeometry.angle_nonneg B C D, EuclideanGeometry.angle_le_pi B C D⟩ h16
  linarith
<|/tool|>
<|A|>108<|/A|><|endoftext|>
```

```record
stage: 17.14
lane: domain
seed: 7
source: sampler
tool: lean
kind: value
tokens: 135
---
$A=(0,0)$, $B=(7,24)$: metric target — coordinate or synthetic? Compute $AB$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[7, 24] = 25 := by
  rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

```record
stage: 17.14
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 131
---
Compute the distance $AB$ where $A=(0,0)$, $B=(8,15)$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[8, 15] = 17 := by
  rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>17<|/A|><|endoftext|>
```

```record
stage: 17.14
lane: handoff
seed: 19
source: sampler
tool: lean
kind: value
tokens: 132
---
Report $|AB|$ for $A=(0,0)$, $B=(6,8)$ after choosing coordinates.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[6, 8] = 10 := by
  rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 17.14
lane: repair
seed: 5
source: sampler
tool: lean
kind: value
tokens: 1048
---
Give the opposite angle $\angle C$ for cyclic $ABCD$, $\angle A=80°$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 80 * π / 180) : ∠ B C D = 100 * π / 180 := by
  have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
  have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
  have h7 : A ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_right] at h4
    nlinarith [Real.pi_pos]
  have h8 : A ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_left] at h4
    nlinarith [Real.pi_pos]
  have h9 : (∡ B A D).sign ≠ 0 := by
    rw [Real.Angle.sign_ne_zero_iff, EuclideanGeometry.oangle_ne_zero_and_ne_pi_iff_affineIndependent]
    exact (h1.subset (by intro x; simp; tauto)).affineIndependent_of_ne h7.symm h3.left_ne_right h8
  have h10 := h2.oangle_sign_eq_of_sbtw h3
  have h11 := h2.symm.oangle_sign_eq_of_sbtw h3
  have h12 : C ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_right, Real.Angle.sign_zero, EuclideanGeometry.oangle_rotate_sign] at h10
    exact h9 h10
  have h13 : C ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_left, Real.Angle.sign_zero, EuclideanGeometry.oangle_rev, Real.Angle.sign_neg] at h11
    revert h9 h11
    cases (∡ B A C).sign <;> decide +kernel
  have h14 : (2 : ℤ) • ∡ B C D = (2 : ℤ) • ∡ B A D :=
    (h1.subset (by intro x; simp; tauto) : EuclideanGeometry.Cospherical {B, C, A, D}).two_zsmul_oangle_eq h12 h13 h7 h8
  have h15 : (∡ B C D).sign = -(∡ B A D).sign := by
    rw [← EuclideanGeometry.oangle_rotate_sign B C D, h11, ← EuclideanGeometry.oangle_rotate_sign C A B,
      ← EuclideanGeometry.oangle_rotate_sign A B C, EuclideanGeometry.oangle_rev A C B, Real.Angle.sign_neg, ← h10,
      EuclideanGeometry.oangle_rotate_sign B A D]
  have h16 := EuclideanGeometry.cos_oangle_eq_cos_angle h12.symm h13.symm
  rw [Real.Angle.eq_add_pi_of_two_zsmul_eq_of_sign_eq_neg _ _ h14 h15 h9, Real.Angle.cos_add_pi,
    EuclideanGeometry.cos_oangle_eq_cos_angle h7.symm h8.symm, EuclideanGeometry.angle_comm, h4, ← Real.cos_pi_sub] at h16
  have h17 := Real.injOn_cos ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨EuclideanGeometry.angle_nonneg B C D, EuclideanGeometry.angle_le_pi B C D⟩ h16
  linarith
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

### 5.15 17.15

```lane
stage: 17.15
lane: core distractor domain edge handoff repair
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('x\\^2 \\+', q) and search('y\\^2 \\+', q) => two_square_min_pp(n2, n3, n5, n6)
op: search('x\\^2 \\+', q) => two_square_min_pm(n2, n3, n5, n6)
op: search('y\\^2 \\+', q) => two_square_min_mp(n2, n3, n5, n6)
op: two_square_min_mm(n2, n3, n5, n6)
```

```record
stage: 17.15
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 191
---
Two-move plan: minimize $(x^2 − 10x + 29)+(y^2 − 10y + 26)$ and report the value.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, v = (x ^ 2 - 10 * x + 29) + (y ^ 2 - 10 * y + 26)} 5 := by
  refine ⟨⟨5, 5, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, rfl⟩
  nlinarith [sq_nonneg (2 * x - 10), sq_nonneg (2 * y - 10)]
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```record
stage: 17.15
lane: distractor
seed: 9
source: sampler
tool: lean
kind: value
tokens: 187
---
Find $\min\,[(x^2 + 6x + 13)+(y^2 − 2y + 2)]$ by completing both squares and bounding each.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, v = (x ^ 2 + 6 * x + 13) + (y ^ 2 - 2 * y + 2)} 5 := by
  refine ⟨⟨(-3), 1, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, rfl⟩
  nlinarith [sq_nonneg (2 * x + 6), sq_nonneg (2 * y - 2)]
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```record
stage: 17.15
lane: domain
seed: 7
source: sampler
tool: lean
kind: value
tokens: 183
---
Give $\min\,[(x^2 − 6x + 9)+(y^2 + 2y + 1)]$ after the two-square opening.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, v = (x ^ 2 - 6 * x + 9) + (y ^ 2 + 2 * y + 1)} 0 := by
  refine ⟨⟨3, (-1), by norm_num⟩, ?_⟩
  rintro v ⟨x, y, rfl⟩
  nlinarith [sq_nonneg (2 * x - 6), sq_nonneg (2 * y + 2)]
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 17.15
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 213
---
Compute the minimum of $(x^2 − 100x + 2,500)+(y^2 + 100y + 2,531)$ over the reals via completing both squares.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, v = (x ^ 2 - 100 * x + 2500) + (y ^ 2 + 100 * y + 2531)} 31 := by
  refine ⟨⟨50, (-50), by norm_num⟩, ?_⟩
  rintro v ⟨x, y, rfl⟩
  nlinarith [sq_nonneg (2 * x - 100), sq_nonneg (2 * y + 100)]
<|/tool|>
<|A|>31<|/A|><|endoftext|>
```

```record
stage: 17.15
lane: handoff
seed: 19
source: sampler
tool: lean
kind: value
tokens: 190
---
Compute the minimum of $(x^2 − 10x + 25)+(y^2 + 6y + 10)$ over the reals via completing both squares.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, v = (x ^ 2 - 10 * x + 25) + (y ^ 2 + 6 * y + 10)} 1 := by
  refine ⟨⟨5, (-3), by norm_num⟩, ?_⟩
  rintro v ⟨x, y, rfl⟩
  nlinarith [sq_nonneg (2 * x - 10), sq_nonneg (2 * y + 6)]
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 17.15
lane: repair
seed: 5
source: sampler
tool: lean
kind: value
tokens: 188
---
Compute the minimum of $(x^2 − 2x + 5)+(y^2 + 10y + 25)$ over the reals via completing both squares.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, v = (x ^ 2 - 2 * x + 5) + (y ^ 2 + 10 * y + 25)} 4 := by
  refine ⟨⟨1, (-5), by norm_num⟩, ?_⟩
  rintro v ⟨x, y, rfl⟩
  nlinarith [sq_nonneg (2 * x - 2), sq_nonneg (2 * y + 10)]
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

## 6. Contract check

- The question fixes the trace shape: each template maps to one op line (a
  predicate on the question's wording), and the op writes one statement form
  and one proof form for it. No op reads the answer to pick a form.
- The answer is not copyable in a record lane. A draw whose answer is a
  stated number by an identity is dropped by a `degenerate:` predicate: equal
  CRT residues (§8 B-8), a·x ≡ 0 with gcd(a, m) = 1 (§8 B-9), f(0) = 0 with
  step 1 or f(1) asked (§8 B-10), PC = PA or PB (§8 B-6), ∠A = 90° (§8 B-4).
  After them, 546 of the 5,196 admitted rows have an answer equal to some
  number the question states (signs kept, commas folded). I read the matches
  per template and number position (`ignored/spec03/w-m17/tools/leakpos.py`).
  In every template with 10 or more admitted rows, no number position equals
  the answer in more than 62% of the rows, and the top positions are not data:
  the exponent 2 of x² against the count 2 (17.2, 25/40 rows of one template)
  and the range bound 0 against the count 0 (17.4 `modular_table`, 11/19).
  Other matches are small-number coincidences: min(4/x + x) = 4 at k = 4
  (17.7, 17.8); 3 tilings of a board of length 3 (17.3, 17.11).
- Lanes with a high modal share: 17.2 `coordinate_intersection` answers 2 in
  114/209 rows (a count in {0, 1, 2}, §8 B-3); 17.4 `modular_table` answers 0
  in 59/120 (§8 B-11). 17.8 `edge`, 17.11 `edge` and 17.13 `edge` draw 2 or 3
  answers, and their template groups answer otherwise (STYLE §5.3).

## 7. Phrase classes

None: the question is the draw's question (STYLE v2.8 §2.1, R-10).

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | 17.1 `exact_solve`: write the equation expanded, x² − 2rx + r² = 0, so x = r is computed, not read off (x − r)² = 0 | the answer equals the binomial's constant with its sign flipped in 209/209 draws (`tools/measure_none.py`) | yes |
| B-2 | 17.7 `ptolemy`: draw cyclic quadrilaterals that are not isosceles trapezoids (AC ≠ BD), from lattice points of a circle x² + y² = R² (R ≤ 130), so that BD is computed and `u` has a configuration | every draw is a rectangle (AB = CD, BC = DA, 149/149), so BD = AC, the stated diagonal, in 149/149 | yes |
| B-3 | 17.2 `coordinate_intersection`: draw the line distance below, at and above the radius in equal shares | the count 2 is 114/209 of the answers | no |
| B-4 | 17.2 `synthetic_cyclic`, 17.14, 18.9: never draw ∠A = 90° (the answer copies it); if a sibling draws other angle letters, the op must read them (the transcriber reads no `\angle`) | ∠A = 90° in 9/191 draws of 17.2; every draw of the three stages gives ∠A and asks ∠C (794/794 angle draws) | no |
| B-5 | 17.3 `recurrence_tiling`, 17.11: keep the board length at 11 or less for the Lean channel, as band 15 does for 15.4 | length > 11 in 62/191 draws of 17.3; the kernel stops at length 16 after 132 s (`ignored/spec03/w-m17/logs/lean_til.txt`) | no |
| B-6 | 17.13: draw PA ≠ PB, PA·PB ≠ PC², and PC equal to neither PA nor PB | PA = PB in 41/400 draws, PA·PB = PC² in 48/400; PC = PA or PB in 113 of the 341 other draws, where PD copies the other length (`PA=2, PB=6, PC=6` gives PD = 2) | no |
| B-7 | 17.14, 18.5, 18.13: write a point with a space after the comma, `B=(35, 120)` | `B=(35,120)` reads as the number 35,120 (a thousands group); the lane blocks exclude these draws: 19/400 of 17.14 | no |
| B-8 | 17.4 `crt`, 17.7 `crt`: draw two different residues | equal residues in 15/149 (17.4) and 13/120 (17.7) draws; the least x is then the residue the question states twice (`x ≡ 3 (mod 5)`, `x ≡ 3 (mod 7)` gives 3) | no |
| B-9 | 17.10: when gcd(a, m) = 1, draw a residue b ≠ 0 | a·x ≡ 0 with gcd(a, m) = 1 in 49/400 draws; x = 0 copies the 0 the question states | no |
| B-10 | 17.12: do not draw f(0) = 0 with the step 1, or f(1) with f(0) = 0 | 21/400 draws; f(k) then copies k or the step d (`f(x+1)=f(x)+7`, `f(0)=0`, f(1) gives 7) | no |
| B-11 | 17.4 `modular_table`: draw t a square modulo m in about half the draws, and a non-square that is not always the largest residue | the count 0 is 59/120 of the answers | no |

## 9. Conventions

- `wording: 0` in the 17.4 and 17.7 `crt` blocks: the 0 of "least x ≥ 0",
  which the carrier ℕ states. A residue 0 (x ≡ 0 (mod 5)) is still in the
  statement, `x % 5 = 0`, but the linter does not check it there.
- `wording: 0` in the 17.4 `finite_bound_divisors` block: the 0 of `0<x\le y`,
  which `Nat.divisorsAntidiagonal` states (its pairs are positive).
- Over 512 trained tokens: the cyclic-angle records (17.2 `synthetic_cyclic`,
  the cyclic templates of 17.14). Mathlib's one inscribed-angle theorem is
  oriented, `EuclideanGeometry.Cospherical.two_zsmul_oangle_eq`; the question
  asks the unoriented ∠C, and the proof turns one into the other with the sign
  of the oriented angles (the diagonals cross, `Sbtw`). The longest pool row
  before this change is 1,003 trained tokens (9.16), under SmolLM2's 8,192
  context.

## 10. Open questions for the maintainer

- 17.5's three lanes answer a residue with its modulus, `1 (mod 3)`. The lane
  reads it with one `read:` line per modulus (3, 4, 5, 6, 7, 9; the answer's
  modulus is the question's in 400/400 draws), since `derive_holes` does not
  read `$0 (mod $1) => $0`.

## 11. Not verified

- Lint: `lint_records.py` with Lean on strategy-recognition.md and
  proof-ledgers.md together gives SUMMARY PASS (v2 rules), 0 violations, 105
  of 105 admissible records and 6 of 6 beside exemplars (2026-10-08).
- Lean: `leanprover/lean4:v4.31.0`, Mathlib `fabf563a7c95a166b8d7b6efca11c8b4dc9d911f`
  (`lean_check.sh --env`). The admission run of bands 17 and 18 (seeds 1-400)
  kernel-checked every distinct admitted body with its `u` (0 Lean rejects, 0
  `uniqueness_failed`). The lint run checked every record of §5 with Lean.
  Seeds past 400 were not drawn.
- The beside records' questions are designs. No sibling generator exists. The
  17.7 `ptolemy` configurations come from `ptolemy_configuration`, which
  searches the lattice points of one circle; a cyclic quadrilateral with no
  lattice configuration of radius 130 or less has no `u`, and the op refuses
  it.
- The angle letters of 17.2 and 17.14 (§4) were read from the draws, not from
  the generator code's contract. A change of letters in the generator would
  keep the op's statement and change the question.
- The `exclude:` lengths of 17.3 and 17.11 come from one kernel run at length
  16 (132 s, recursion limit) and the band-15 limit; lengths 12 to 15 were not
  run.
- No question was checked against its DSL trace's reading beyond the answer:
  the op computes the value from the question and refuses a disagreeing DSL
  answer, so a draw whose DSL answer is wrong is rejected (`value_disagrees`),
  never admitted.
