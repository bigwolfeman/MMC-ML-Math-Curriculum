# Trace family: `proof_assembly` (band 28)

Status: new family (Spec 03 stage building, W-P28, 2026-10-08), STYLE.md v3.0 op lanes. Lint: see §11.

Op lanes: migrated (Spec 03 STYLE §8.5, W-P28, 2026-10-08). Every lane block states `op:` lines (`tool_records/ops/lean_assembly.py`; `square_gap_square`, `origin_distance_sq` and `cyclic_opposite_angle` of `ops/lean_meta.py`; `crt_system` of the band-16 module; `affine_value_data` of `ops/lean_competition.py` (28.1) and `triangle_area2` of `ops/lean.py` (28.13), one statement form per concept, STYLE §5.6, W-DUP 2026-10-16); there is no raw lane.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md), [Spec 03](../../../03-tool-program-compiler.md). Contract: [STYLE.md](../STYLE.md). Author: W-P28. Measured at 94d1225 plus this change, seeds 1-400, difficulty 1.0, SmolLM2-135M tokenizer for trained tokens. Lean `v4.31.0` with Mathlib on the 3070 through `scripts/trace_design/lean_check.sh` and the admission runner.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. Every record in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

**Result.** Band 28 is 15 substages of one generator module,
`olympiad_capstone.py`, all built by `_assembly_builder`. Each question asks to
"assemble" a proof from checked leaves and then reports one value that one leaf
computes. The record states that leaf as the object the question names, with the
value in the statement, and proves it. Of the 81 lanes, 30 are `record` (28.1,
28.4, 28.9, 28.12, 28.13), 42 are `beside` (28.2, 28.5-28.8, 28.10, 28.11) and
9 are `none` (28.3, 28.14, 28.15), each with its evidence in the row.

## 1. Substages covered

| id | generator | lanes | what the record states |
|---|---|---|---|
| 28.1 | `algebra_proof_assembly_28_1` | six lanes | f(t) of f(x) = ax + b on ℤ |
| 28.2 | `inequality_proof_assembly_28_2` | six lanes | beside: the gap (a − b)², asked alone |
| 28.3 | `fe_proof_assembly_28_3` | six lanes | none: the answer copies the stated codomain |
| 28.4 | `nt_proof_assembly_28_4` | six lanes | the merged CRT class (band-16 T-CRT) |
| 28.5 | `geometry_proof_assembly_28_5` | six lanes | beside: `dist (0, 0) (x, y) ^ 2` |
| 28.6 | `combinatorics_proof_assembly_28_6` | six lanes | beside: the edge count of a d-regular simple graph |
| 28.7 | `two_domain_proof_assembly_28_7` | six lanes | beside: as 28.5 |
| 28.8 | `three_domain_proof_assembly_28_8` | six lanes | beside: as 28.5 |
| 28.9 | `case_split_heavy_proof_28_9` | six lanes | the least common period of two residue case splits (`IsLeast`) |
| 28.10 | `contradiction_heavy_proof_28_10` | six lanes | beside: the number of values of x² mod M, and that t is none of them |
| 28.11 | `construction_heavy_proof_28_11` | six lanes | beside: the radius of the image of a line under an inversion |
| 28.12 | `theorem_distractor_rejection_proof_28_12` | six lanes | the opposite angle of a cyclic quadrilateral |
| 28.13 | `proof_repair_missing_lemma_28_13` | six lanes | twice the area of the triangle A B C, `|det(B − A, C − A)|`, and its nondegeneracy (`triangle_area2`, as 24.16) |
| 28.14 | `formalization_ready_proof_state_28_14` | `core`, `edge` | none: two fixed targets, a kernel-status label |
| 28.15 | `imo_lite_full_trace_28_15` | `formal` | none: as 28.14 |

The six lanes are `case`, `contradiction`, `core`, `edge`, `formal`, `repair`.
In 28.1-28.13 every lane draws the same question templates and the same instance
distribution, except `edge`, which draws its own number set; so each substage is
one template group with one lane block (STYLE §5.3, L53). The census of every
lane (draws, templates, three questions, answer form, distinct answers and
instances, modal share) is `ignored/spec03/w-p28/census.md`; the deciding
measurements are `ignored/spec03/w-p28/logs/measure.txt` (`tools/measure.py`).

Coverage (every lane of the module over seeds 1-400). "excluded" names the lane
block's `exclude:` predicate and "degenerate" its `degenerate:` predicate (STYLE
§6.4); "modal" is the most frequent admitted answer and its count. Every
predicate reads the question only and rejects fewer than half of a lane's draws
(L66 counts per predicate and lane; the largest is 28.13 `edge`: the frames
reject 28/70 and the `(a,bbb)` predicate 23/70).

```coverage
module: olympiad_capstone.py
stages: 28.1 28.2 28.3 28.4 28.5 28.6 28.7 28.8 28.9 28.10 28.11 28.12 28.13 28.14 28.15
stage | lane | tool | status | note
28.1 | case | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 26/65 (§8 B-1); 39/65 admitted, 39 distinct answers, modal `1,585` 1/39; one block of six lanes; the slope is written `1 * x` where the question writes `1x`; the target is f(1) = a + b in 393/400 draws (§8 B-2)
28.1 | contradiction | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 15/66 (§8 B-1); 51/66 admitted, 51 distinct answers, modal `10,369` 1/51; same block; the slope is written `1 * x` where the question writes `1x`
28.1 | core | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 25/79 (§8 B-1); 54/79 admitted, 54 distinct answers, modal `337` 1/54; same block; the slope is written `1 * x` where the question writes `1x`
28.1 | edge | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 29/70 (§8 B-1); 41/70 admitted, 31 distinct answers, modal `20,001` 4/41; same block; the slope is written `1 * x` where the question writes `1x`
28.1 | formal | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 14/47 (§8 B-1); 33/47 admitted, 33 distinct answers, modal `593` 1/33; same block; the slope is written `1 * x` where the question writes `1x`
28.1 | repair | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 23/73 (§8 B-1); 50/73 admitted, 50 distinct answers, modal `2,801` 1/50; same block; the slope is written `1 * x` where the question writes `1x`
28.2 | case | lean | beside | the question names no expression (`recompute the checked gap-and-equality leaf`) and asks a gap-and-equality leaf, two targets; the answer is (a − b)² in 400/400 draws, and a = b in 10/400 (§8 B-3); the beside record names `(a-b)^2` and asks it alone
28.2 | contradiction | lean | beside | the question names no expression (`recompute the checked gap-and-equality leaf`) and asks a gap-and-equality leaf, two targets; the answer is (a − b)² in 400/400 draws, and a = b in 10/400 (§8 B-3); the beside record names `(a-b)^2` and asks it alone
28.2 | core | lean | beside | the question names no expression (`recompute the checked gap-and-equality leaf`) and asks a gap-and-equality leaf, two targets; the answer is (a − b)² in 400/400 draws, and a = b in 10/400 (§8 B-3); the beside record names `(a-b)^2` and asks it alone
28.2 | edge | lean | beside | the question names no expression (`recompute the checked gap-and-equality leaf`) and asks a gap-and-equality leaf, two targets; the answer is (a − b)² in 400/400 draws, and a = b in 10/400 (§8 B-3); the beside record names `(a-b)^2` and asks it alone
28.2 | formal | lean | beside | the question names no expression (`recompute the checked gap-and-equality leaf`) and asks a gap-and-equality leaf, two targets; the answer is (a − b)² in 400/400 draws, and a = b in 10/400 (§8 B-3); the beside record names `(a-b)^2` and asks it alone
28.2 | repair | lean | beside | the question names no expression (`recompute the checked gap-and-equality leaf`) and asks a gap-and-equality leaf, two targets; the answer is (a − b)² in 400/400 draws, and a = b in 10/400 (§8 B-3); the beside record names `(a-b)^2` and asks it alone
28.3 | case | lean | none | the answer is the stated codomain written as a list (`codomain={10,16,22}` → `[10,16,22]`) in 400/400 draws, a copy; 18 distinct instances in the lane; the Lean statement (the image of an injective f on the domain is the codomain) checks (§4) and its value is the given (§8 B-4)
28.3 | contradiction | lean | none | the answer is the stated codomain written as a list (`codomain={10,16,22}` → `[10,16,22]`) in 400/400 draws, a copy; 20 distinct instances in the lane; the Lean statement (the image of an injective f on the domain is the codomain) checks (§4) and its value is the given (§8 B-4)
28.3 | core | lean | none | the answer is the stated codomain written as a list (`codomain={10,16,22}` → `[10,16,22]`) in 400/400 draws, a copy; 19 distinct instances in the lane; the Lean statement (the image of an injective f on the domain is the codomain) checks (§4) and its value is the given (§8 B-4)
28.3 | edge | lean | none | the answer is the stated codomain written as a list (`codomain={10,16,22}` → `[10,16,22]`) in 400/400 draws, a copy; 4 distinct instances in the lane; the Lean statement (the image of an injective f on the domain is the codomain) checks (§4) and its value is the given (§8 B-4)
28.3 | formal | lean | none | the answer is the stated codomain written as a list (`codomain={10,16,22}` → `[10,16,22]`) in 400/400 draws, a copy; 18 distinct instances in the lane; the Lean statement (the image of an injective f on the domain is the codomain) checks (§4) and its value is the given (§8 B-4)
28.3 | repair | lean | none | the answer is the stated codomain written as a list (`codomain={10,16,22}` → `[10,16,22]`) in 400/400 draws, a copy; 20 distinct instances in the lane; the Lean statement (the image of an injective f on the domain is the codomain) checks (§4) and its value is the given (§8 B-4)
28.4 | case | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 30/65 (§8 B-1); 35/65 admitted, 32 distinct answers, modal `4 mod 24` 2/35; one block of six lanes, the band-16 T-CRT op `crt_system`; the answer's residue is a stated residue in 96/245 admitted rows (63 of them state one residue twice), and its modulus is stated in 0/245 (§6)
28.4 | contradiction | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 25/66 (§8 B-1); 41/66 admitted, 40 distinct answers, modal `6 mod 18` 2/41; same block, the band-16 T-CRT op `crt_system`
28.4 | core | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 32/79 (§8 B-1); 47/79 admitted, 43 distinct answers, modal `4 mod 30` 2/47; same block, the band-16 T-CRT op `crt_system`
28.4 | edge | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 28/70 (§8 B-1); 42/70 admitted, 38 distinct answers, modal `6 mod 24` 3/42; same block, the band-16 T-CRT op `crt_system`
28.4 | formal | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 16/47 (§8 B-1); 31/47 admitted, 30 distinct answers, modal `6 mod 24` 2/31; same block, the band-16 T-CRT op `crt_system`
28.4 | repair | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 24/73 (§8 B-1); 49/73 admitted, 41 distinct answers, modal `0 mod 24` 3/49; same block, the band-16 T-CRT op `crt_system`
28.5 | case | lean | beside | the question names no quantity (`recompute the checked coordinate leaf`, 0/400 draws name AB, a distance or a square); the answer is AB² in 400/400; B=(a,bbb) reads as one number in 33/400 (§8 B-5)
28.5 | contradiction | lean | beside | the question names no quantity (`recompute the checked coordinate leaf`, 0/400 draws name AB, a distance or a square); the answer is AB² in 400/400; B=(a,bbb) reads as one number in 33/400 (§8 B-5)
28.5 | core | lean | beside | the question names no quantity (`recompute the checked coordinate leaf`, 0/400 draws name AB, a distance or a square); the answer is AB² in 400/400; B=(a,bbb) reads as one number in 33/400 (§8 B-5)
28.5 | edge | lean | beside | the question names no quantity (`recompute the checked coordinate leaf`, 0/400 draws name AB, a distance or a square); the answer is AB² in 400/400; B=(a,bbb) reads as one number in 33/400 (§8 B-5)
28.5 | formal | lean | beside | the question names no quantity (`recompute the checked coordinate leaf`, 0/400 draws name AB, a distance or a square); the answer is AB² in 400/400; B=(a,bbb) reads as one number in 33/400 (§8 B-5)
28.5 | repair | lean | beside | the question names no quantity (`recompute the checked coordinate leaf`, 0/400 draws name AB, a distance or a square); the answer is AB² in 400/400; B=(a,bbb) reads as one number in 33/400 (§8 B-5)
28.6 | case | lean | beside | the question names no quantity (`recompute the checked graph-count leaf`; 0/400 name edges, 0/400 name a regular graph); the answer is Vd/2 in 400/400 and copies V or d in 174/400 (d = 2) (§8 B-7)
28.6 | contradiction | lean | beside | the question names no quantity (`recompute the checked graph-count leaf`; 0/400 name edges, 0/400 name a regular graph); the answer is Vd/2 in 400/400 and copies V or d in 174/400 (d = 2) (§8 B-7)
28.6 | core | lean | beside | the question names no quantity (`recompute the checked graph-count leaf`; 0/400 name edges, 0/400 name a regular graph); the answer is Vd/2 in 400/400 and copies V or d in 174/400 (d = 2) (§8 B-7)
28.6 | edge | lean | beside | the question names no quantity (`recompute the checked graph-count leaf`; 0/400 name edges, 0/400 name a regular graph); the answer is Vd/2 in 400/400 and copies V or d in 174/400 (d = 2) (§8 B-7)
28.6 | formal | lean | beside | the question names no quantity (`recompute the checked graph-count leaf`; 0/400 name edges, 0/400 name a regular graph); the answer is Vd/2 in 400/400 and copies V or d in 174/400 (d = 2) (§8 B-7)
28.6 | repair | lean | beside | the question names no quantity (`recompute the checked graph-count leaf`; 0/400 name edges, 0/400 name a regular graph); the answer is Vd/2 in 400/400 and copies V or d in 174/400 (d = 2) (§8 B-7)
28.7 | case | lean | beside | as 28.5: no quantity named, the answer is AB² in 400/400; the CRT pair `x==2 mod 6, x==8 mod 9` is the same in 400/400 draws and the answer never reads it (§8 B-6)
28.7 | contradiction | lean | beside | as 28.5: no quantity named, the answer is AB² in 400/400; the CRT pair `x==2 mod 6, x==8 mod 9` is the same in 400/400 draws and the answer never reads it (§8 B-6)
28.7 | core | lean | beside | as 28.5: no quantity named, the answer is AB² in 400/400; the CRT pair `x==2 mod 6, x==8 mod 9` is the same in 400/400 draws and the answer never reads it (§8 B-6)
28.7 | edge | lean | beside | as 28.5: no quantity named, the answer is AB² in 400/400; the CRT pair `x==2 mod 6, x==8 mod 9` is the same in 400/400 draws and the answer never reads it (§8 B-6)
28.7 | formal | lean | beside | as 28.5: no quantity named, the answer is AB² in 400/400; the CRT pair `x==2 mod 6, x==8 mod 9` is the same in 400/400 draws and the answer never reads it (§8 B-6)
28.7 | repair | lean | beside | as 28.5: no quantity named, the answer is AB² in 400/400; the CRT pair `x==2 mod 6, x==8 mod 9` is the same in 400/400 draws and the answer never reads it (§8 B-6)
28.8 | case | lean | beside | as 28.7 (§8 B-6)
28.8 | contradiction | lean | beside | as 28.7 (§8 B-6)
28.8 | core | lean | beside | as 28.7 (§8 B-6)
28.8 | edge | lean | beside | as 28.7 (§8 B-6)
28.8 | formal | lean | beside | as 28.7 (§8 B-6)
28.8 | repair | lean | beside | as 28.7 (§8 B-6)
28.9 | case | lean | record | 65/65 admitted, 6 distinct answers, modal `15` 13/65; one block of six lanes; 12 distinct instances: 6 unordered pairs of moduli from {2, 3, 5, 7} in both orders (§6, D-83); `lane=<name>` is printed in 96/400 questions (§8 B-8)
28.9 | contradiction | lean | record | 66/66 admitted, 6 distinct answers, modal `14` 14/66; same block; 12 distinct instances: 6 unordered pairs of moduli from {2, 3, 5, 7} in both orders (§6, D-83)
28.9 | core | lean | record | 79/79 admitted, 6 distinct answers, modal `10` 18/79; same block; 12 distinct instances: 6 unordered pairs of moduli from {2, 3, 5, 7} in both orders (§6, D-83)
28.9 | edge | lean | record | 70/70 admitted, 6 distinct answers, modal `10` 16/70; same block; 12 distinct instances: 6 unordered pairs of moduli from {2, 3, 5, 7} in both orders (§6, D-83)
28.9 | formal | lean | record | 47/47 admitted, 6 distinct answers, modal `10` 14/47; same block; 12 distinct instances: 6 unordered pairs of moduli from {2, 3, 5, 7} in both orders (§6, D-83)
28.9 | repair | lean | record | 73/73 admitted, 6 distinct answers, modal `10` 17/73; same block; 12 distinct instances: 6 unordered pairs of moduli from {2, 3, 5, 7} in both orders (§6, D-83)
28.10 | case | lean | beside | the answer counts the values of x² mod M with 0 included (3 for M = 5), in 400/400 draws; the question asks `the quadratic residues`, which by the usual definition exclude 0 (2 for M = 5): the DSL answer is wrong under the word it uses; and it is a function of M alone, 4 values (§8 B-9)
28.10 | contradiction | lean | beside | the answer counts the values of x² mod M with 0 included (3 for M = 5), in 400/400 draws; the question asks `the quadratic residues`, which by the usual definition exclude 0 (2 for M = 5): the DSL answer is wrong under the word it uses; and it is a function of M alone, 4 values (§8 B-9)
28.10 | core | lean | beside | the answer counts the values of x² mod M with 0 included (3 for M = 5), in 400/400 draws; the question asks `the quadratic residues`, which by the usual definition exclude 0 (2 for M = 5): the DSL answer is wrong under the word it uses; and it is a function of M alone, 4 values (§8 B-9)
28.10 | edge | lean | beside | the answer counts the values of x² mod M with 0 included (3 for M = 5), in 400/400 draws; the question asks `the quadratic residues`, which by the usual definition exclude 0 (2 for M = 5): the DSL answer is wrong under the word it uses; and it is a function of M alone, 4 values (§8 B-9)
28.10 | formal | lean | beside | the answer counts the values of x² mod M with 0 included (3 for M = 5), in 400/400 draws; the question asks `the quadratic residues`, which by the usual definition exclude 0 (2 for M = 5): the DSL answer is wrong under the word it uses; and it is a function of M alone, 4 values (§8 B-9)
28.10 | repair | lean | beside | the answer counts the values of x² mod M with 0 included (3 for M = 5), in 400/400 draws; the question asks `the quadratic residues`, which by the usual definition exclude 0 (2 for M = 5): the DSL answer is wrong under the word it uses; and it is a function of M alone, 4 values (§8 B-9)
28.11 | case | lean | beside | the question names no quantity (`recompute the checked inversion leaf`, 0/400 name a radius, a circle or an image) and places no line; the answer is R²/(2d) in 400/400 and copies R or d in 155/400; 12 distinct (R, d) (§8 B-10)
28.11 | contradiction | lean | beside | the question names no quantity (`recompute the checked inversion leaf`, 0/400 name a radius, a circle or an image) and places no line; the answer is R²/(2d) in 400/400 and copies R or d in 155/400; 12 distinct (R, d) (§8 B-10)
28.11 | core | lean | beside | the question names no quantity (`recompute the checked inversion leaf`, 0/400 name a radius, a circle or an image) and places no line; the answer is R²/(2d) in 400/400 and copies R or d in 155/400; 12 distinct (R, d) (§8 B-10)
28.11 | edge | lean | beside | the question names no quantity (`recompute the checked inversion leaf`, 0/400 name a radius, a circle or an image) and places no line; the answer is R²/(2d) in 400/400 and copies R or d in 155/400; 12 distinct (R, d) (§8 B-10)
28.11 | formal | lean | beside | the question names no quantity (`recompute the checked inversion leaf`, 0/400 name a radius, a circle or an image) and places no line; the answer is R²/(2d) in 400/400 and copies R or d in 155/400; 12 distinct (R, d) (§8 B-10)
28.11 | repair | lean | beside | the question names no quantity (`recompute the checked inversion leaf`, 0/400 name a radius, a circle or an image) and places no line; the answer is R²/(2d) in 400/400 and copies R or d in 155/400; 12 distinct (R, d) (§8 B-10)
28.12 | case | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 20/65 (§8 B-1); 45/65 admitted, 10 distinct answers, modal `120` 8/45; one block of six lanes; every draw gives ∠A and asks ∠C; over 512: up to 1103 trained tokens, the cyclic-angle proof of 17.2 `synthetic_cyclic` and 18.9 (§9)
28.12 | contradiction | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 22/66 (§8 B-1); 44/66 admitted, 10 distinct answers, modal `135` 7/44; same block; every draw gives ∠A and asks ∠C; over 512: up to 1103 trained tokens, the cyclic-angle proof of 17.2 `synthetic_cyclic` and 18.9 (§9)
28.12 | core | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 29/79 (§8 B-1); 50/79 admitted, 10 distinct answers, modal `81` 7/50; same block; every draw gives ∠A and asks ∠C; over 512: up to 1103 trained tokens, the cyclic-angle proof of 17.2 `synthetic_cyclic` and 18.9 (§9)
28.12 | edge | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 17/70 (§8 B-1); 53/70 admitted, 2 distinct answers, modal `15` 30/53; same block; every draw gives ∠A and asks ∠C; over 512: up to 1103 trained tokens, the cyclic-angle proof of 17.2 `synthetic_cyclic` and 18.9 (§9); the lane draws ∠A ∈ {15°, 165°} only, 2 instances (§6, D-83)
28.12 | formal | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 21/47 (§8 B-1); 26/47 admitted, 10 distinct answers, modal `144` 5/26; same block; every draw gives ∠A and asks ∠C; over 512: up to 1103 trained tokens, the cyclic-angle proof of 17.2 `synthetic_cyclic` and 18.9 (§9)
28.12 | repair | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 26/73 (§8 B-1); 47/73 admitted, 10 distinct answers, modal `72` 7/47; same block; every draw gives ∠A and asks ∠C; over 512: up to 1103 trained tokens, the cyclic-angle proof of 17.2 `synthetic_cyclic` and 18.9 (§9)
28.13 | case | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 26/65 (§8 B-1); excluded: a point written `(a,bbb)` reads as one number, 0/65 (§8 B-11); degenerate: a coordinate 1, so the witness copies the other coordinate, 4/65 (§8 B-12); 35/65 admitted, 23 distinct answers, modal `16` 3/35; one block of six lanes; A is (0, 0), B on the x-axis and C on the y-axis in 400/400 draws
28.13 | contradiction | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 23/66 (§8 B-1); excluded: a point written `(a,bbb)` reads as one number, 0/66 (§8 B-11); degenerate: a coordinate 1, so the witness copies the other coordinate, 8/66 (§8 B-12); 35/66 admitted, 21 distinct answers, modal `36` 4/35; same block; A is (0, 0), B on the x-axis and C on the y-axis in 400/400 draws
28.13 | core | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 30/79 (§8 B-1); excluded: a point written `(a,bbb)` reads as one number, 0/79 (§8 B-11); degenerate: a coordinate 1, so the witness copies the other coordinate, 9/79 (§8 B-12); 40/79 admitted, 20 distinct answers, modal `21` 5/40; same block; A is (0, 0), B on the x-axis and C on the y-axis in 400/400 draws
28.13 | edge | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 28/70 (§8 B-1); excluded: a point written `(a,bbb)` reads as one number, 15/70 (§8 B-11); degenerate: a coordinate 1, so the witness copies the other coordinate, 0/70 (§8 B-12); 27/70 admitted, 5 distinct answers, modal `10000` 12/27; same block; A is (0, 0), B on the x-axis and C on the y-axis in 400/400 draws; after the exclusion the lane has 6 instances (§6, D-83)
28.13 | formal | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 17/47 (§8 B-1); excluded: a point written `(a,bbb)` reads as one number, 0/47 (§8 B-11); degenerate: a coordinate 1, so the witness copies the other coordinate, 6/47 (§8 B-12); 24/47 admitted, 16 distinct answers, modal `12` 4/24; same block; A is (0, 0), B on the x-axis and C on the y-axis in 400/400 draws
28.13 | repair | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`), 24/73 (§8 B-1); excluded: a point written `(a,bbb)` reads as one number, 0/73 (§8 B-11); degenerate: a coordinate 1, so the witness copies the other coordinate, 14/73 (§8 B-12); 35/73 admitted, 18 distinct answers, modal `10` 4/35; same block; A is (0, 0), B on the x-axis and C on the y-axis in 400/400 draws
28.14 | core | lean | none | the question states one of two fixed targets, `n+0=n` (213/400) or `n+0=n+1` (187/400), and the answer is the Lean kernel's status label for it (`kernel checked`, `kernel rejected`): 2 instances in the stage, modal share 54.5% (core) and 51.8% (edge); a verdict statement exists for both (§4) but 400 records of 2 bodies teach no computation (§8 B-13)
28.14 | edge | lean | none | the question states one of two fixed targets, `n+0=n` (213/400) or `n+0=n+1` (187/400), and the answer is the Lean kernel's status label for it (`kernel checked`, `kernel rejected`): 2 instances in the stage, modal share 54.5% (core) and 51.8% (edge); a verdict statement exists for both (§4) but 400 records of 2 bodies teach no computation (§8 B-13)
28.15 | formal | lean | none | as 28.14: the targets `a+0=c*1` (200/400) and `a+0=c*2` (200/400) under a = b = c, and a kernel-status label; 2 instances (§8 B-13)
```

No template group mixes a `record` lane with a `beside` or `none` lane (M-9):
each substage is one group, and its six (or two, or one) lanes share one status.

## 2. Tool

`lean` for every lane (STYLE §6.1: bands 9-30). The "proof assembly" words
(`L1`, `verified_by:`, `assemble:`, `dependency ledger`) are DSL wording and are
not in any statement; the record is the leaf the question names, stated as a
Mathlib user writes it, with its proof.

- 28.1: `f : ℤ → ℤ` with the hypothesis `∀ x : ℤ, f x = a * x + b`, and the
  value `f t`. `norm_num [h1]` proves it. The op is band 19's
  `affine_value_data` (19.10 and 19.18 write their data the same way): one
  statement form per concept (STYLE §5.6, W-DUP). The definition is written as
  the question writes it, `1 * x` and `+ 0` included (DESIGN-GUIDE N-58); no
  28.1 draw of seeds 1-400 writes a `+0`, so no 28.1 body changed.
- 28.4: the band-16 T-CRT form (STYLE §5.6) through `crt_system`; no draw of seeds
  1-400 has an incompatible system, so the label `no solution` is in the lane
  block and never admitted.
- 28.9: `IsLeast {v : ℕ | 0 < v ∧ ∀ n : ℕ, (n + v) % m₁ = n % m₁ ∧ (n + v) % m₂ = n % m₂} p`:
  the least shift that keeps both residues of every n, which is what "the
  combined period" and "the coverage period" of the two case splits name. Some
  templates write `report lcm(2,5)`; the least common period IS that lcm, and one
  statement serves the group.
- 28.12: as 18.9 (`cyclic_opposite_angle`).
- 28.13: the question's three points are A = (0, 0), B = (b, 0), C = (0, c) in
  400/400 draws, and the answer is "the area2 nondegeneracy witness",
  b·c. The statement is 24.16's (`triangle_area2`, STYLE §5.6, W-DUP): the
  three points in `EuclideanSpace ℝ (Fin 2)` as the question states them, and
  `|(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = v ∧ … ≠ 0`, twice
  the area and the nondegeneracy the question names. b, c > 0 in every draw,
  so the absolute value is b·c, the answer. The W-P28 form
  `Matrix.det !![(b : ℤ), 0; 0, c] = v` dropped A's coordinates and the
  nondegeneracy, and stated the concept a second way; it is retired.

Lanes with no tool variant (STYLE §6.2) are listed with their reasons in the
coverage rows: 28.3 (a copy), 28.14 and 28.15 (two fixed targets and a status
label).

## 3. Current DSL record

`./.venv/bin/python scripts/trace_design/sample_stage.py 28.1 --seeds 1`, 257
tokens:

```text
Verify the declared dependencies (f(x)=100,000x+1; target=100,001), then recompute the checked affine-value leaf.
<|S|>
<|0|> given: affine candidate f(x)=100,000x+1; target=100,001
<|1|> goal: recompute the exact affine-value leaf
<|2|> route: proof_assembly
<|3|> claim: P0 f(x)=100,000x+1; target=100,001
<|4|> prove_leaf: L1 affine_value f(x)=100,000x+1 target=100,001 value=10,000,100,001
<|5|> verified_by: L1 <- algebra_affine_value
<|6|> check: final value=10,000,100,001
<|7|> answer: 10,000,100,001
<|/S|>
<|A|>
10,000,100,001
<|/A|>
```

The DSL trace states the value in `prove_leaf:` with no step that computes it
(a magic jump, §10). The tool record computes it: `norm_num [h1]` evaluates
`100000 * 100001 + 1`.

## 4. Instance and IR

`_assembly_builder` carries no structured instance for band 28; every number of
a record comes from the question.

Evidence for the `none` rows and for the `beside` row 28.10, kernel-checked on
the 3070 (`ignored/spec03/w-p28/lean/none_ok.lean`, output
`ignored/spec03/w-p28/logs/lean_none_ok.txt`, every theorem checks):

```text
theorem copy283 (f : ℕ → ℕ) (h1 : ∀ x ∈ ({0, 1, 2} : Finset ℕ), f x ∈ ({10, 16, 22} : Finset ℕ))
    (h2 : Set.InjOn f ({0, 1, 2} : Finset ℕ)) : ({0, 1, 2} : Finset ℕ).image f = {10, 16, 22} := by …
theorem k1 : ∀ n : ℕ, n + 0 = n := fun n => rfl
theorem k2 : ¬ ∀ n : ℕ, n + 0 = n + 1 := fun h => by simpa using h 0
theorem k3 (a b c : ℕ) (h1 : a = b) (h2 : b = c) : a + 0 = c * 1 := by omega
theorem k4 : ¬ ∀ a b c : ℕ, a = b → b = c → a + 0 = c * 2 := fun h => by simpa using h 1 1 1 rfl rfl
```

So Lean can state 28.3, 28.14 and 28.15. 28.3's value is the stated codomain,
and 28.14 and 28.15 have two instances each; the rows say why that teaches no
computation.

- 28.10: the generator's answer is `|{x² mod M : x}|` with 0 counted, in 400/400
  draws (3 for M = 5: {0, 1, 4}); the nonzero quadratic residues, the meaning of
  the question's words, are 2 for M = 5 and match the answer in 0/400 draws.
- 28.11: the answer is R²/(2d) in 400/400 draws: the inversion about O of
  radius R maps the line at distance d onto the circle through O of diameter
  R²/d. The beside op proves it for every point of the line
  (`EuclideanGeometry.inversion`), and `u` pins the radius by the image of the
  foot of the perpendicular.

## 5. Tool records

Every sampler record is the first admitted seed of its lane, rendered by
`make_record.py` from the lane block. The beside records carry the corrected
question of §8 and the generator's answer for the same numbers; each is the
first seed of its lane whose answer is not a number the corrected question
states (and, for 28.6, whose degree is not 2, §8 B-7).

### 5.1 28.1

```lane
stage: 28.1
lane: case contradiction core edge formal repair
tool: lean
kind: value
type: int
hole-type: ℤ
op: affine_value_data(n1, n2, n3)
exclude: search('once the leaf legality is explicit|from the certified leaf ledger|Record the final assembly move for|Use the compact certificate for|Complete the target proof state for', q)
```

```record
stage: 28.1
lane: case
seed: 7
source: sampler
tool: lean
kind: value
tokens: 113
---
Recompute the checked affine-value leaf, completing Algebra Proof Leaf. Data: f(x)=21x+52; target=73.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 21 * x + 52) : f 73 = 1585 := by
  norm_num [h1]
<|/tool|>
<|A|>1,585<|/A|><|endoftext|>
```

```record
stage: 28.1
lane: contradiction
seed: 9
source: sampler
tool: lean
kind: value
tokens: 119
---
Verify the declared dependencies (f(x)=80x+49; target=129), then recompute the checked affine-value leaf.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 80 * x + 49) : f 129 = 10369 := by
  norm_num [h1]
<|/tool|>
<|A|>10,369<|/A|><|endoftext|>
```

```record
stage: 28.1
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 115
---
Check the proof-state handoff (f(x)=13x+12; target=25) before you recompute the checked affine-value leaf.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 13 * x + 12) : f 25 = 337 := by
  norm_num [h1]
<|/tool|>
<|A|>337<|/A|><|endoftext|>
```

```record
stage: 28.1
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 147
---
Verify the declared dependencies (f(x)=100,000x+1; target=100,001), then recompute the checked affine-value leaf.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 100000 * x + 1) : f 100001 = 10000100001 := by
  norm_num [h1]
<|/tool|>
<|A|>10,000,100,001<|/A|><|endoftext|>
```

```record
stage: 28.1
lane: formal
seed: 19
source: sampler
tool: lean
kind: value
tokens: 110
---
Complete Algebra Proof Leaf by recompute the checked affine-value leaf. Data: f(x)=7x+68; target=75.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 7 * x + 68) : f 75 = 593 := by
  norm_num [h1]
<|/tool|>
<|A|>593<|/A|><|endoftext|>
```

```record
stage: 28.1
lane: repair
seed: 5
source: sampler
tool: lean
kind: value
tokens: 115
---
Algebra Proof Leaf: recompute the checked affine-value leaf. Data: f(x)=34x+47; target=81.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 34 * x + 47) : f 81 = 2801 := by
  norm_num [h1]
<|/tool|>
<|A|>2,801<|/A|><|endoftext|>
```

### 5.2 28.2

```lane
stage: 28.2
lane: case contradiction core edge formal repair
tool: lean
kind: value
type: int
hole-type: ℤ
op: square_gap_square(n1, n2)
```

```record
stage: 28.2
lane: case
seed: 7
source: beside
tool: lean
kind: value
note: §8 B-3: the gap is named as (a−b)² and asked alone; the old question asks a gap-and-equality leaf and names no expression
tokens: 79
---
Inequality Proof Leaf: for a=22, b=53 (domain positive), compute the gap $(a-b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((22 : ℤ) - 53) ^ 2 = 961 := by
  norm_num
<|/tool|>
<|A|>961<|/A|><|endoftext|>
```

```record
stage: 28.2
lane: contradiction
seed: 9
source: beside
tool: lean
kind: value
note: §8 B-3: the gap is named as (a−b)² and asked alone; the old question asks a gap-and-equality leaf and names no expression
tokens: 79
---
Inequality Proof Leaf: for a=81, b=50 (domain positive), compute the gap $(a-b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((81 : ℤ) - 50) ^ 2 = 961 := by
  norm_num
<|/tool|>
<|A|>961<|/A|><|endoftext|>
```

```record
stage: 28.2
lane: core
seed: 2
source: beside
tool: lean
kind: value
note: §8 B-3: the gap is named as (a−b)² and asked alone; the old question asks a gap-and-equality leaf and names no expression
tokens: 75
---
Inequality Proof Leaf: for a=14, b=13 (domain positive), compute the gap $(a-b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((14 : ℤ) - 13) ^ 2 = 1 := by
  norm_num
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 28.2
lane: edge
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-3: the gap is named as (a−b)² and asked alone; the old question asks a gap-and-equality leaf and names no expression
tokens: 103
---
Inequality Proof Leaf: for a=100,001, b=2 (domain positive), compute the gap $(a-b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((100001 : ℤ) - 2) ^ 2 = 9999800001 := by
  norm_num
<|/tool|>
<|A|>9,999,800,001<|/A|><|endoftext|>
```

```record
stage: 28.2
lane: formal
seed: 19
source: beside
tool: lean
kind: value
note: §8 B-3: the gap is named as (a−b)² and asked alone; the old question asks a gap-and-equality leaf and names no expression
tokens: 80
---
Inequality Proof Leaf: for a=8, b=69 (domain positive), compute the gap $(a-b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((8 : ℤ) - 69) ^ 2 = 3721 := by
  norm_num
<|/tool|>
<|A|>3,721<|/A|><|endoftext|>
```

```record
stage: 28.2
lane: repair
seed: 5
source: beside
tool: lean
kind: value
note: §8 B-3: the gap is named as (a−b)² and asked alone; the old question asks a gap-and-equality leaf and names no expression
tokens: 79
---
Inequality Proof Leaf: for a=35, b=48 (domain positive), compute the gap $(a-b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((35 : ℤ) - 48) ^ 2 = 169 := by
  norm_num
<|/tool|>
<|A|>169<|/A|><|endoftext|>
```

### 5.3 28.4

```lane
stage: 28.4
lane: case contradiction core edge formal repair
tool: lean
kind: value verdict
type: record
read: $0 mod $1 => ($0, $1)
hole-type: ℕ ; ℕ
type: no solution => label
op: crt_system(n1, n2, n3, n4)
exclude: search('once the leaf legality is explicit|from the certified leaf ledger|Record the final assembly move for|Use the compact certificate for|Complete the target proof state for', q)
```

```record
stage: 28.4
lane: case
seed: 7
source: sampler
tool: lean
kind: value
tokens: 107
---
Complete Number Theory Proof Leaf by recompute the checked CRT leaf. Data: x==2 mod 6, x==2 mod 9.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 6 = 2 ∧ x % 9 = 2 ↔ x % 18 = 2) ∧ 2 < 18 := by
  constructor <;> omega
<|/tool|>
<|A|>2 mod 18<|/A|><|endoftext|>
```

```record
stage: 28.4
lane: contradiction
seed: 9
source: sampler
tool: lean
kind: value
tokens: 107
---
Recompute the checked CRT leaf after the dependency ledger is checked. Data: x==4 mod 8, x==4 mod 12.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 8 = 4 ∧ x % 12 = 4 ↔ x % 24 = 4) ∧ 4 < 24 := by
  constructor <;> omega
<|/tool|>
<|A|>4 mod 24<|/A|><|endoftext|>
```

```record
stage: 28.4
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 114
---
Recompute the checked CRT leaf after the dependency ledger is checked. Data: x==6 mod 10, x==11 mod 15.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 10 = 6 ∧ x % 15 = 11 ↔ x % 30 = 26) ∧ 26 < 30 := by
  constructor <;> omega
<|/tool|>
<|A|>26 mod 30<|/A|><|endoftext|>
```

```record
stage: 28.4
lane: edge
seed: 4
source: sampler
tool: lean
kind: value
tokens: 112
---
Audit Number Theory Proof Leaf (x==3 mod 6, x==5 mod 10), then recompute the checked CRT leaf.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 6 = 3 ∧ x % 10 = 5 ↔ x % 30 = 15) ∧ 15 < 30 := by
  constructor <;> omega
<|/tool|>
<|A|>15 mod 30<|/A|><|endoftext|>
```

```record
stage: 28.4
lane: formal
seed: 19
source: sampler
tool: lean
kind: value
tokens: 106
---
Use the checked proof state (x==0 mod 4, x==2 mod 6) to recompute the checked CRT leaf.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 4 = 0 ∧ x % 6 = 2 ↔ x % 12 = 8) ∧ 8 < 12 := by
  constructor <;> omega
<|/tool|>
<|A|>8 mod 12<|/A|><|endoftext|>
```

```record
stage: 28.4
lane: repair
seed: 5
source: sampler
tool: lean
kind: value
tokens: 108
---
Confirm the validator leaf (x==1 mod 9, x==1 mod 15), then recompute the checked CRT leaf.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 9 = 1 ∧ x % 15 = 1 ↔ x % 45 = 1) ∧ 1 < 45 := by
  constructor <;> omega
<|/tool|>
<|A|>1 mod 45<|/A|><|endoftext|>
```

### 5.4 28.5

```lane
stage: 28.5
lane: case contradiction core edge formal repair
tool: lean
kind: value
type: int
hole-type: ℝ
op: origin_distance_sq(n3, n4)
```

```record
stage: 28.5
lane: case
seed: 7
source: beside
tool: lean
kind: value
note: §8 B-5: AB² is named and B has a space after its comma; the old question names no quantity
tokens: 119
---
Geometry Proof Leaf: for A=(0,0), B=(3, 4), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[3, 4] ^ 2 = 25 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

```record
stage: 28.5
lane: contradiction
seed: 9
source: beside
tool: lean
kind: value
note: §8 B-5: AB² is named and B has a space after its comma; the old question names no quantity
tokens: 123
---
Geometry Proof Leaf: for A=(0,0), B=(7, 24), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[7, 24] ^ 2 = 625 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>625<|/A|><|endoftext|>
```

```record
stage: 28.5
lane: core
seed: 2
source: beside
tool: lean
kind: value
note: §8 B-5: AB² is named and B has a space after its comma; the old question names no quantity
tokens: 123
---
Geometry Proof Leaf: for A=(0,0), B=(9, 12), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[9, 12] ^ 2 = 225 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>225<|/A|><|endoftext|>
```

```record
stage: 28.5
lane: edge
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-5: AB² is named and B has a space after its comma; the old question names no quantity
tokens: 132
---
Geometry Proof Leaf: for A=(0,0), B=(99, 100), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[99, 100] ^ 2 = 19801 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>19,801<|/A|><|endoftext|>
```

```record
stage: 28.5
lane: formal
seed: 19
source: beside
tool: lean
kind: value
note: §8 B-5: AB² is named and B has a space after its comma; the old question names no quantity
tokens: 123
---
Geometry Proof Leaf: for A=(0,0), B=(5, 12), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[5, 12] ^ 2 = 169 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>169<|/A|><|endoftext|>
```

```record
stage: 28.5
lane: repair
seed: 5
source: beside
tool: lean
kind: value
note: §8 B-5: AB² is named and B has a space after its comma; the old question names no quantity
tokens: 119
---
Geometry Proof Leaf: for A=(0,0), B=(4, 7), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[4, 7] ^ 2 = 65 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>65<|/A|><|endoftext|>
```

### 5.5 28.6

```lane
stage: 28.6
lane: case contradiction core edge formal repair
tool: lean
kind: value
type: int
hole-type: ℕ
op: regular_graph_edge_count(n1, n2)
```

```record
stage: 28.6
lane: case
seed: 16
source: beside
tool: lean
kind: value
note: §8 B-7: the graph is named regular and the edge count is asked; the old question names neither
tokens: 156
---
Combinatorics Proof Leaf: a simple 4-regular graph has 7 vertices; how many edges does it have?
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 7)) [DecidableRel G.Adj] (h1 : G.IsRegularOfDegree 4) : G.edgeFinset.card = 14 := by
  have h2 := G.sum_degrees_eq_twice_card_edges
  rw [Finset.sum_congr rfl fun (x : Fin 7) _ => h1.degree_eq x] at h2
  simp at h2
  omega
<|/tool|>
<|A|>14<|/A|><|endoftext|>
```

```record
stage: 28.6
lane: contradiction
seed: 11
source: beside
tool: lean
kind: value
note: §8 B-7: the graph is named regular and the edge count is asked; the old question names neither
tokens: 156
---
Combinatorics Proof Leaf: a simple 4-regular graph has 8 vertices; how many edges does it have?
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 8)) [DecidableRel G.Adj] (h1 : G.IsRegularOfDegree 4) : G.edgeFinset.card = 16 := by
  have h2 := G.sum_degrees_eq_twice_card_edges
  rw [Finset.sum_congr rfl fun (x : Fin 8) _ => h1.degree_eq x] at h2
  simp at h2
  omega
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

```record
stage: 28.6
lane: core
seed: 14
source: beside
tool: lean
kind: value
note: §8 B-7: the graph is named regular and the edge count is asked; the old question names neither
tokens: 154
---
Combinatorics Proof Leaf: a simple 3-regular graph has 6 vertices; how many edges does it have?
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 6)) [DecidableRel G.Adj] (h1 : G.IsRegularOfDegree 3) : G.edgeFinset.card = 9 := by
  have h2 := G.sum_degrees_eq_twice_card_edges
  rw [Finset.sum_congr rfl fun (x : Fin 6) _ => h1.degree_eq x] at h2
  simp at h2
  omega
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 28.6
lane: edge
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-7: the graph is named regular and the edge count is asked; the old question names neither
tokens: 159
---
Combinatorics Proof Leaf: a simple 4-regular graph has 10 vertices; how many edges does it have?
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 10)) [DecidableRel G.Adj] (h1 : G.IsRegularOfDegree 4) : G.edgeFinset.card = 20 := by
  have h2 := G.sum_degrees_eq_twice_card_edges
  rw [Finset.sum_congr rfl fun (x : Fin 10) _ => h1.degree_eq x] at h2
  simp at h2
  omega
<|/tool|>
<|A|>20<|/A|><|endoftext|>
```

```record
stage: 28.6
lane: formal
seed: 20
source: beside
tool: lean
kind: value
note: §8 B-7: the graph is named regular and the edge count is asked; the old question names neither
tokens: 159
---
Combinatorics Proof Leaf: a simple 4-regular graph has 10 vertices; how many edges does it have?
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 10)) [DecidableRel G.Adj] (h1 : G.IsRegularOfDegree 4) : G.edgeFinset.card = 20 := by
  have h2 := G.sum_degrees_eq_twice_card_edges
  rw [Finset.sum_congr rfl fun (x : Fin 10) _ => h1.degree_eq x] at h2
  simp at h2
  omega
<|/tool|>
<|A|>20<|/A|><|endoftext|>
```

```record
stage: 28.6
lane: repair
seed: 5
source: beside
tool: lean
kind: value
note: §8 B-7: the graph is named regular and the edge count is asked; the old question names neither
tokens: 159
---
Combinatorics Proof Leaf: a simple 4-regular graph has 12 vertices; how many edges does it have?
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 12)) [DecidableRel G.Adj] (h1 : G.IsRegularOfDegree 4) : G.edgeFinset.card = 24 := by
  have h2 := G.sum_degrees_eq_twice_card_edges
  rw [Finset.sum_congr rfl fun (x : Fin 12) _ => h1.degree_eq x] at h2
  simp at h2
  omega
<|/tool|>
<|A|>24<|/A|><|endoftext|>
```

### 5.6 28.7

```lane
stage: 28.7
lane: case contradiction core edge formal repair
tool: lean
kind: value
type: int
hole-type: ℝ
op: origin_distance_sq(n3, n4)
```

```record
stage: 28.7
lane: case
seed: 7
source: beside
tool: lean
kind: value
note: §8 B-6: AB² is named, B has a space after its comma, and the constant CRT pair the answer never reads is dropped
tokens: 121
---
Two-Domain Proof Assembly: for A=(0,0), B=(3, 4), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[3, 4] ^ 2 = 25 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

```record
stage: 28.7
lane: contradiction
seed: 9
source: beside
tool: lean
kind: value
note: §8 B-6: AB² is named, B has a space after its comma, and the constant CRT pair the answer never reads is dropped
tokens: 125
---
Two-Domain Proof Assembly: for A=(0,0), B=(7, 24), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[7, 24] ^ 2 = 625 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>625<|/A|><|endoftext|>
```

```record
stage: 28.7
lane: core
seed: 2
source: beside
tool: lean
kind: value
note: §8 B-6: AB² is named, B has a space after its comma, and the constant CRT pair the answer never reads is dropped
tokens: 125
---
Two-Domain Proof Assembly: for A=(0,0), B=(9, 12), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[9, 12] ^ 2 = 225 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>225<|/A|><|endoftext|>
```

```record
stage: 28.7
lane: edge
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-6: AB² is named, B has a space after its comma, and the constant CRT pair the answer never reads is dropped
tokens: 134
---
Two-Domain Proof Assembly: for A=(0,0), B=(99, 100), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[99, 100] ^ 2 = 19801 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>19,801<|/A|><|endoftext|>
```

```record
stage: 28.7
lane: formal
seed: 19
source: beside
tool: lean
kind: value
note: §8 B-6: AB² is named, B has a space after its comma, and the constant CRT pair the answer never reads is dropped
tokens: 125
---
Two-Domain Proof Assembly: for A=(0,0), B=(5, 12), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[5, 12] ^ 2 = 169 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>169<|/A|><|endoftext|>
```

```record
stage: 28.7
lane: repair
seed: 5
source: beside
tool: lean
kind: value
note: §8 B-6: AB² is named, B has a space after its comma, and the constant CRT pair the answer never reads is dropped
tokens: 121
---
Two-Domain Proof Assembly: for A=(0,0), B=(4, 7), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[4, 7] ^ 2 = 65 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>65<|/A|><|endoftext|>
```

### 5.7 28.8

```lane
stage: 28.8
lane: case contradiction core edge formal repair
tool: lean
kind: value
type: int
hole-type: ℝ
op: origin_distance_sq(n3, n4)
```

```record
stage: 28.8
lane: case
seed: 7
source: beside
tool: lean
kind: value
note: §8 B-6: AB² is named, B has a space after its comma, and the constant CRT pair the answer never reads is dropped
tokens: 121
---
Three-Domain Proof Assembly: for A=(0,0), B=(3, 4), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[3, 4] ^ 2 = 25 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

```record
stage: 28.8
lane: contradiction
seed: 9
source: beside
tool: lean
kind: value
note: §8 B-6: AB² is named, B has a space after its comma, and the constant CRT pair the answer never reads is dropped
tokens: 125
---
Three-Domain Proof Assembly: for A=(0,0), B=(7, 24), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[7, 24] ^ 2 = 625 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>625<|/A|><|endoftext|>
```

```record
stage: 28.8
lane: core
seed: 2
source: beside
tool: lean
kind: value
note: §8 B-6: AB² is named, B has a space after its comma, and the constant CRT pair the answer never reads is dropped
tokens: 125
---
Three-Domain Proof Assembly: for A=(0,0), B=(9, 12), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[9, 12] ^ 2 = 225 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>225<|/A|><|endoftext|>
```

```record
stage: 28.8
lane: edge
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-6: AB² is named, B has a space after its comma, and the constant CRT pair the answer never reads is dropped
tokens: 134
---
Three-Domain Proof Assembly: for A=(0,0), B=(99, 100), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[99, 100] ^ 2 = 19801 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>19,801<|/A|><|endoftext|>
```

```record
stage: 28.8
lane: formal
seed: 19
source: beside
tool: lean
kind: value
note: §8 B-6: AB² is named, B has a space after its comma, and the constant CRT pair the answer never reads is dropped
tokens: 125
---
Three-Domain Proof Assembly: for A=(0,0), B=(5, 12), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[5, 12] ^ 2 = 169 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>169<|/A|><|endoftext|>
```

```record
stage: 28.8
lane: repair
seed: 5
source: beside
tool: lean
kind: value
note: §8 B-6: AB² is named, B has a space after its comma, and the constant CRT pair the answer never reads is dropped
tokens: 121
---
Three-Domain Proof Assembly: for A=(0,0), B=(4, 7), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[4, 7] ^ 2 = 65 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>65<|/A|><|endoftext|>
```

### 5.8 28.9

```lane
stage: 28.9
lane: case contradiction core edge formal repair
tool: lean
kind: value
type: int
hole-type: ℕ
op: joint_residue_period(n1, n2)
```

```record
stage: 28.9
lane: case
seed: 7
source: sampler
tool: lean
kind: value
tokens: 180
---
Assemble the branch-coverage leaves for Case Split Heavy Proof (mod 2, mod 7) and report lcm(2,7).
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | 0 < v ∧ ∀ n : ℕ, (n + v) % 2 = n % 2 ∧ (n + v) % 7 = n % 7} 14 := by
  refine ⟨⟨by norm_num, fun (n : ℕ) => by omega⟩, fun (v : ℕ) h1 => ?_⟩
  obtain ⟨h2, h3⟩ := h1
  have h4 := h3 0
  omega
<|/tool|>
<|A|>14<|/A|><|endoftext|>
```

```record
stage: 28.9
lane: contradiction
seed: 9
source: sampler
tool: lean
kind: value
tokens: 172
---
Check that the case split over mod 2 and mod 5 covers every integer; give the coverage period.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | 0 < v ∧ ∀ n : ℕ, (n + v) % 2 = n % 2 ∧ (n + v) % 5 = n % 5} 10 := by
  refine ⟨⟨by norm_num, fun (n : ℕ) => by omega⟩, fun (v : ℕ) h1 => ?_⟩
  obtain ⟨h2, h3⟩ := h1
  have h4 := h3 0
  omega
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 28.9
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 173
---
Verify the lane=core residue partitions (mod 2, mod 5) and give the combined period.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | 0 < v ∧ ∀ n : ℕ, (n + v) % 2 = n % 2 ∧ (n + v) % 5 = n % 5} 10 := by
  refine ⟨⟨by norm_num, fun (n : ℕ) => by omega⟩, fun (v : ℕ) h1 => ?_⟩
  obtain ⟨h2, h3⟩ := h1
  have h4 := h3 0
  omega
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 28.9
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 178
---
Record the exhaustive-case proof state for lane=edge over mod 2, mod 5; report lcm(2,5).
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | 0 < v ∧ ∀ n : ℕ, (n + v) % 2 = n % 2 ∧ (n + v) % 5 = n % 5} 10 := by
  refine ⟨⟨by norm_num, fun (n : ℕ) => by omega⟩, fun (v : ℕ) h1 => ?_⟩
  obtain ⟨h2, h3⟩ := h1
  have h4 := h3 0
  omega
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 28.9
lane: formal
seed: 19
source: sampler
tool: lean
kind: value
tokens: 177
---
Close Case Split Heavy Proof after the mod-2 and mod-5 ledgers are checked; report lcm(2,5).
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | 0 < v ∧ ∀ n : ℕ, (n + v) % 2 = n % 2 ∧ (n + v) % 5 = n % 5} 10 := by
  refine ⟨⟨by norm_num, fun (n : ℕ) => by omega⟩, fun (v : ℕ) h1 => ?_⟩
  obtain ⟨h2, h3⟩ := h1
  have h4 := h3 0
  omega
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 28.9
lane: repair
seed: 5
source: sampler
tool: lean
kind: value
tokens: 175
---
Close Case Split Heavy Proof after the mod-2 and mod-3 ledgers are checked; report lcm(2,3).
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | 0 < v ∧ ∀ n : ℕ, (n + v) % 2 = n % 2 ∧ (n + v) % 3 = n % 3} 6 := by
  refine ⟨⟨by norm_num, fun (n : ℕ) => by omega⟩, fun (v : ℕ) h1 => ?_⟩
  obtain ⟨h2, h3⟩ := h1
  have h4 := h3 0
  omega
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

### 5.9 28.10

```lane
stage: 28.10
lane: case contradiction core edge formal repair
tool: lean
kind: value
type: int
hole-type: ℕ
op: square_value_count_refutation(n1, n2, n3)
```

```record
stage: 28.10
lane: case
seed: 7
source: beside
tool: lean
kind: value
note: §8 B-9: the count says what it counts (every value of x² mod M, 0 included); the old question says quadratic residues, which exclude 0
tokens: 132
---
Contradiction Heavy Proof: x is an integer. Refute $x^2\equiv 2\pmod{5}$ and count the distinct values of $x^2$ modulo 5.
<|tool|>lean
import Mathlib
theorem t : ((Finset.range 5).image (fun n : ℕ => n ^ 2 % 5)).card = 3 ∧ ∀ x : ZMod 5, x ^ 2 ≠ 2 := by
  exact ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 28.10
lane: contradiction
seed: 11
source: beside
tool: lean
kind: value
note: §8 B-9: the count says what it counts (every value of x² mod M, 0 included); the old question says quadratic residues, which exclude 0
tokens: 137
---
Contradiction Heavy Proof: x is an integer. Refute $x^2\equiv 8\pmod{13}$ and count the distinct values of $x^2$ modulo 13.
<|tool|>lean
import Mathlib
theorem t : ((Finset.range 13).image (fun n : ℕ => n ^ 2 % 13)).card = 7 ∧ ∀ x : ZMod 13, x ^ 2 ≠ 8 := by
  exact ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

```record
stage: 28.10
lane: core
seed: 14
source: beside
tool: lean
kind: value
note: §8 B-9: the count says what it counts (every value of x² mod M, 0 included); the old question says quadratic residues, which exclude 0
tokens: 132
---
Contradiction Heavy Proof: x is an integer. Refute $x^2\equiv 5\pmod{7}$ and count the distinct values of $x^2$ modulo 7.
<|tool|>lean
import Mathlib
theorem t : ((Finset.range 7).image (fun n : ℕ => n ^ 2 % 7)).card = 4 ∧ ∀ x : ZMod 7, x ^ 2 ≠ 5 := by
  exact ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 28.10
lane: edge
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-9: the count says what it counts (every value of x² mod M, 0 included); the old question says quadratic residues, which exclude 0
tokens: 137
---
Contradiction Heavy Proof: x is an integer. Refute $x^2\equiv 2\pmod{13}$ and count the distinct values of $x^2$ modulo 13.
<|tool|>lean
import Mathlib
theorem t : ((Finset.range 13).image (fun n : ℕ => n ^ 2 % 13)).card = 7 ∧ ∀ x : ZMod 13, x ^ 2 ≠ 2 := by
  exact ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

```record
stage: 28.10
lane: formal
seed: 19
source: beside
tool: lean
kind: value
note: §8 B-9: the count says what it counts (every value of x² mod M, 0 included); the old question says quadratic residues, which exclude 0
tokens: 132
---
Contradiction Heavy Proof: x is an integer. Refute $x^2\equiv 2\pmod{5}$ and count the distinct values of $x^2$ modulo 5.
<|tool|>lean
import Mathlib
theorem t : ((Finset.range 5).image (fun n : ℕ => n ^ 2 % 5)).card = 3 ∧ ∀ x : ZMod 5, x ^ 2 ≠ 2 := by
  exact ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 28.10
lane: repair
seed: 6
source: beside
tool: lean
kind: value
note: §8 B-9: the count says what it counts (every value of x² mod M, 0 included); the old question says quadratic residues, which exclude 0
tokens: 137
---
Contradiction Heavy Proof: x is an integer. Refute $x^2\equiv 2\pmod{11}$ and count the distinct values of $x^2$ modulo 11.
<|tool|>lean
import Mathlib
theorem t : ((Finset.range 11).image (fun n : ℕ => n ^ 2 % 11)).card = 6 ∧ ∀ x : ZMod 11, x ^ 2 ≠ 2 := by
  exact ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

### 5.10 28.11

```lane
stage: 28.11
lane: case contradiction core edge formal repair
tool: lean
kind: value
type: int
hole-type: ℝ
op: line_inversion_radius(n1, n2, n3, n4)
```

```record
stage: 28.11
lane: case
seed: 16
source: beside
tool: lean
kind: value
note: §8 B-10: the line is placed (x = d) and the image circle's radius is asked; the old question names no quantity
tokens: 359
---
Construction Proof Leaf: the inversion with centre O=(0, 0) and radius R=8 maps the line l: x=1, at distance 1 from O, onto a circle through O; give its radius.
<|tool|>lean
import Mathlib
theorem t : ∀ p : EuclideanSpace ℝ (Fin 2), p 0 = 1 → dist (EuclideanGeometry.inversion 0 8 p) !₂[32, 0] = 32 := by
  intro p h1
  have h2 : ‖p‖ ^ 2 = 1 + p 1 ^ 2 := by
    rw [EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity), Fin.sum_univ_two, h1]
    norm_num
  have h3 : 0 < ‖p‖ ^ 2 := by rw [h2]; positivity
  rw [EuclideanGeometry.inversion, dist_zero_right, EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq (by positivity) (by norm_num), Fin.sum_univ_two]
  simp only [vsub_eq_sub, sub_zero, vadd_eq_add, add_zero, PiLp.smul_apply, smul_eq_mul, Real.dist_eq, sq_abs, h1, div_pow]
  simp only [Matrix.cons_val_zero, Matrix.cons_val_one, h2]
  field_simp
  ring
<|/tool|>
<|A|>32<|/A|><|endoftext|>
```

```record
stage: 28.11
lane: contradiction
seed: 9
source: beside
tool: lean
kind: value
note: §8 B-10: the line is placed (x = d) and the image circle's radius is asked; the old question names no quantity
tokens: 359
---
Construction Proof Leaf: the inversion with centre O=(0, 0) and radius R=8 maps the line l: x=1, at distance 1 from O, onto a circle through O; give its radius.
<|tool|>lean
import Mathlib
theorem t : ∀ p : EuclideanSpace ℝ (Fin 2), p 0 = 1 → dist (EuclideanGeometry.inversion 0 8 p) !₂[32, 0] = 32 := by
  intro p h1
  have h2 : ‖p‖ ^ 2 = 1 + p 1 ^ 2 := by
    rw [EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity), Fin.sum_univ_two, h1]
    norm_num
  have h3 : 0 < ‖p‖ ^ 2 := by rw [h2]; positivity
  rw [EuclideanGeometry.inversion, dist_zero_right, EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq (by positivity) (by norm_num), Fin.sum_univ_two]
  simp only [vsub_eq_sub, sub_zero, vadd_eq_add, add_zero, PiLp.smul_apply, smul_eq_mul, Real.dist_eq, sq_abs, h1, div_pow]
  simp only [Matrix.cons_val_zero, Matrix.cons_val_one, h2]
  field_simp
  ring
<|/tool|>
<|A|>32<|/A|><|endoftext|>
```

```record
stage: 28.11
lane: core
seed: 2
source: beside
tool: lean
kind: value
note: §8 B-10: the line is placed (x = d) and the image circle's radius is asked; the old question names no quantity
tokens: 359
---
Construction Proof Leaf: the inversion with centre O=(0, 0) and radius R=8 maps the line l: x=2, at distance 2 from O, onto a circle through O; give its radius.
<|tool|>lean
import Mathlib
theorem t : ∀ p : EuclideanSpace ℝ (Fin 2), p 0 = 2 → dist (EuclideanGeometry.inversion 0 8 p) !₂[16, 0] = 16 := by
  intro p h1
  have h2 : ‖p‖ ^ 2 = 4 + p 1 ^ 2 := by
    rw [EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity), Fin.sum_univ_two, h1]
    norm_num
  have h3 : 0 < ‖p‖ ^ 2 := by rw [h2]; positivity
  rw [EuclideanGeometry.inversion, dist_zero_right, EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq (by positivity) (by norm_num), Fin.sum_univ_two]
  simp only [vsub_eq_sub, sub_zero, vadd_eq_add, add_zero, PiLp.smul_apply, smul_eq_mul, Real.dist_eq, sq_abs, h1, div_pow]
  simp only [Matrix.cons_val_zero, Matrix.cons_val_one, h2]
  field_simp
  ring
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

```record
stage: 28.11
lane: edge
seed: 3
source: beside
tool: lean
kind: value
note: §8 B-10: the line is placed (x = d) and the image circle's radius is asked; the old question names no quantity
tokens: 361
---
Construction Proof Leaf: the inversion with centre O=(0, 0) and radius R=10 maps the line l: x=1, at distance 1 from O, onto a circle through O; give its radius.
<|tool|>lean
import Mathlib
theorem t : ∀ p : EuclideanSpace ℝ (Fin 2), p 0 = 1 → dist (EuclideanGeometry.inversion 0 10 p) !₂[50, 0] = 50 := by
  intro p h1
  have h2 : ‖p‖ ^ 2 = 1 + p 1 ^ 2 := by
    rw [EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity), Fin.sum_univ_two, h1]
    norm_num
  have h3 : 0 < ‖p‖ ^ 2 := by rw [h2]; positivity
  rw [EuclideanGeometry.inversion, dist_zero_right, EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq (by positivity) (by norm_num), Fin.sum_univ_two]
  simp only [vsub_eq_sub, sub_zero, vadd_eq_add, add_zero, PiLp.smul_apply, smul_eq_mul, Real.dist_eq, sq_abs, h1, div_pow]
  simp only [Matrix.cons_val_zero, Matrix.cons_val_one, h2]
  field_simp
  ring
<|/tool|>
<|A|>50<|/A|><|endoftext|>
```

```record
stage: 28.11
lane: formal
seed: 19
source: beside
tool: lean
kind: value
note: §8 B-10: the line is placed (x = d) and the image circle's radius is asked; the old question names no quantity
tokens: 359
---
Construction Proof Leaf: the inversion with centre O=(0, 0) and radius R=6 maps the line l: x=1, at distance 1 from O, onto a circle through O; give its radius.
<|tool|>lean
import Mathlib
theorem t : ∀ p : EuclideanSpace ℝ (Fin 2), p 0 = 1 → dist (EuclideanGeometry.inversion 0 6 p) !₂[18, 0] = 18 := by
  intro p h1
  have h2 : ‖p‖ ^ 2 = 1 + p 1 ^ 2 := by
    rw [EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity), Fin.sum_univ_two, h1]
    norm_num
  have h3 : 0 < ‖p‖ ^ 2 := by rw [h2]; positivity
  rw [EuclideanGeometry.inversion, dist_zero_right, EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq (by positivity) (by norm_num), Fin.sum_univ_two]
  simp only [vsub_eq_sub, sub_zero, vadd_eq_add, add_zero, PiLp.smul_apply, smul_eq_mul, Real.dist_eq, sq_abs, h1, div_pow]
  simp only [Matrix.cons_val_zero, Matrix.cons_val_one, h2]
  field_simp
  ring
<|/tool|>
<|A|>18<|/A|><|endoftext|>
```

```record
stage: 28.11
lane: repair
seed: 5
source: beside
tool: lean
kind: value
note: §8 B-10: the line is placed (x = d) and the image circle's radius is asked; the old question names no quantity
tokens: 356
---
Construction Proof Leaf: the inversion with centre O=(0, 0) and radius R=6 maps the line l: x=2, at distance 2 from O, onto a circle through O; give its radius.
<|tool|>lean
import Mathlib
theorem t : ∀ p : EuclideanSpace ℝ (Fin 2), p 0 = 2 → dist (EuclideanGeometry.inversion 0 6 p) !₂[9, 0] = 9 := by
  intro p h1
  have h2 : ‖p‖ ^ 2 = 4 + p 1 ^ 2 := by
    rw [EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity), Fin.sum_univ_two, h1]
    norm_num
  have h3 : 0 < ‖p‖ ^ 2 := by rw [h2]; positivity
  rw [EuclideanGeometry.inversion, dist_zero_right, EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq (by positivity) (by norm_num), Fin.sum_univ_two]
  simp only [vsub_eq_sub, sub_zero, vadd_eq_add, add_zero, PiLp.smul_apply, smul_eq_mul, Real.dist_eq, sq_abs, h1, div_pow]
  simp only [Matrix.cons_val_zero, Matrix.cons_val_one, h2]
  field_simp
  ring
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

### 5.11 28.12

```lane
stage: 28.12
lane: case contradiction core edge formal repair
tool: lean
kind: value
type: int
hole-type: ℝ
op: cyclic_opposite_angle(n1)
exclude: search('once the leaf legality is explicit|from the certified leaf ledger|Record the final assembly move for|Use the compact certificate for|Complete the target proof state for', q)
```

```record
stage: 28.12
lane: case
seed: 7
source: sampler
tool: lean
kind: value
tokens: 1074
---
For Theorem-Distractor Rejection Leaf (cyclic=true; nondegenerate=true; side_lengths=false; angle_A=30), reject the side-length distractor and give angle_C.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 30 * π / 180) : ∠ B C D = 150 * π / 180 := by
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
<|A|>150<|/A|><|endoftext|>
```

```record
stage: 28.12
lane: contradiction
seed: 9
source: sampler
tool: lean
kind: value
tokens: 1076
---
Audit Theorem-Distractor Rejection Leaf (cyclic=true; nondegenerate=true; side_lengths=false; angle_A=60), then reject the side-length distractor and give angle_C.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 60 * π / 180) : ∠ B C D = 120 * π / 180 := by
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
<|A|>120<|/A|><|endoftext|>
```

```record
stage: 28.12
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 1072
---
Reject the side-length distractor and give angle_C after the dependency ledger is checked. Data: cyclic=true; nondegenerate=true; side_lengths=false; angle_A=72.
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
stage: 28.12
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 1075
---
Complete Theorem-Distractor Rejection Leaf by reject the side-length distractor and give angle_C. Data: cyclic=true; nondegenerate=true; side_lengths=false; angle_A=165.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 165 * π / 180) : ∠ B C D = 15 * π / 180 := by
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
<|A|>15<|/A|><|endoftext|>
```

```record
stage: 28.12
lane: formal
seed: 19
source: sampler
tool: lean
kind: value
tokens: 1071
---
Use the checked proof state (cyclic=true; nondegenerate=true; side_lengths=false; angle_A=36) to reject the side-length distractor and give angle_C.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 36 * π / 180) : ∠ B C D = 144 * π / 180 := by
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
<|A|>144<|/A|><|endoftext|>
```

```record
stage: 28.12
lane: repair
seed: 5
source: sampler
tool: lean
kind: value
tokens: 1076
---
Theorem-Distractor Rejection Leaf: reject the side-length distractor and give angle_C. Data: cyclic=true; nondegenerate=true; side_lengths=false; angle_A=108.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 108 * π / 180) : ∠ B C D = 72 * π / 180 := by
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
<|A|>72<|/A|><|endoftext|>
```

### 5.12 28.13

```lane
stage: 28.13
lane: case contradiction core edge formal repair
tool: lean
kind: value
type: int
hole-type: ℝ
op: triangle_area2(n1, n2, n3, n4, n5, n6)
exclude: search('once the leaf legality is explicit|from the certified leaf ledger|Record the final assembly move for|Use the compact certificate for|Complete the target proof state for', q)
exclude: search('\\(\\d+,\\d{3}\\)', q)
degenerate: any(x == 1 for x in n)
```

```record
stage: 28.13
lane: case
seed: 23
source: sampler
tool: lean
kind: value
tokens: 225
---
Give the area2 nondegeneracy witness that repairs the theorem with every referenced leaf already declared. Data: cyclic=true; A=(0,0), B=(5,0), C=(0,7).
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : B = !₂[5, 0]) (h3 : C = !₂[0, 7]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = 35 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
  subst h1 h2 h3
  norm_num
<|/tool|>
<|A|>35<|/A|><|endoftext|>
```

```record
stage: 28.13
lane: contradiction
seed: 9
source: sampler
tool: lean
kind: value
tokens: 225
---
Give the area2 nondegeneracy witness that repairs the theorem after the dependency ledger is checked. Data: cyclic=true; A=(0,0), B=(5,0), C=(0,3).
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : B = !₂[5, 0]) (h3 : C = !₂[0, 3]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = 15 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
  subst h1 h2 h3
  norm_num
<|/tool|>
<|A|>15<|/A|><|endoftext|>
```

```record
stage: 28.13
lane: core
seed: 14
source: sampler
tool: lean
kind: value
tokens: 225
---
Verify the declared dependencies (cyclic=true; A=(0,0), B=(4,0), C=(0,5)), then give the area2 nondegeneracy witness that repairs the theorem.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : B = !₂[4, 0]) (h3 : C = !₂[0, 5]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = 20 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
  subst h1 h2 h3
  norm_num
<|/tool|>
<|A|>20<|/A|><|endoftext|>
```

```record
stage: 28.13
lane: edge
seed: 8
source: sampler
tool: lean
kind: value
tokens: 234
---
Give the area2 nondegeneracy witness that repairs the theorem, completing Proof Repair / Missing Lemma Leaf. Data: cyclic=true; A=(0,0), B=(10,0), C=(0,10).
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : B = !₂[10, 0]) (h3 : C = !₂[0, 10]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = 100 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
  subst h1 h2 h3
  norm_num
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 28.13
lane: formal
seed: 19
source: sampler
tool: lean
kind: value
tokens: 225
---
Use the checked proof state (cyclic=true; A=(0,0), B=(2,0), C=(0,9)) to give the area2 nondegeneracy witness that repairs the theorem.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : B = !₂[2, 0]) (h3 : C = !₂[0, 9]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = 18 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
  subst h1 h2 h3
  norm_num
<|/tool|>
<|A|>18<|/A|><|endoftext|>
```

```record
stage: 28.13
lane: repair
seed: 17
source: sampler
tool: lean
kind: value
tokens: 225
---
Give the area2 nondegeneracy witness that repairs the theorem after the dependency ledger is checked. Data: cyclic=true; A=(0,0), B=(6,0), C=(0,5).
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : B = !₂[6, 0]) (h3 : C = !₂[0, 5]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = 30 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
  subst h1 h2 h3
  norm_num
<|/tool|>
<|A|>30<|/A|><|endoftext|>
```

## 6. Contract check

- The question fixes the trace shape: each substage is one template group with
  one lane block and one op line, and the op writes one statement form and one
  proof form.
- The answer is not copyable in a record lane: in the admitted rows of 28.1,
  28.9, 28.12 and 28.13 no answer equals a number the question states (tool
  `stats.py`, `leak 0/0` on every lane). In 28.4 the answer's residue is a
  stated residue in 96/245 rows (63 of them state one residue twice, so the
  class keeps it), and the answer's modulus, the lcm, is stated in 0/245.
- Lanes with few instances or a high modal share (STYLE §6.3, D-83). Kept as
  `record` because each lane's template group answers otherwise; listed for
  The maintainer's decision (§10):
  - 28.9, every lane: 12 instances (6 unordered pairs of moduli from
    {2, 3, 5, 7}, both orders), 6 distinct answers; modal share 20-30%.
  - 28.12 `edge`: ∠A ∈ {15°, 165°}, 2 instances, modal `15` 30/53 (56.6%).
  - 28.13 `edge`: 6 instances after the exclusion, 5 distinct answers, modal
    `10000` 12/27 (44%).
- Answer weight: every admitted row has `answer_rule` `value_hole` (28.4:
  `value_diff`, the CRT pair), and a Lean response that is empty (0 non-empty).

## 7. Phrase classes

None: the question is the draw's question (STYLE v2.8 §2.1, R-10).

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | 28.1-28.13: name the computation in every frame; drop the five frames that name no operation (`Complete the target proof state for …`, `Use the compact certificate for … to finish`, `Record the final assembly move for …`, `Close … once the leaf legality is explicit`, `Finish … from the certified leaf ledger`) | 132/400 (28.1) to 155/400 (28.4) draws; the record lanes exclude them (`exclude:`) | no |
| B-2 | 28.1: draw the target independently of a and b | target = a + b = f(1) in 393/400 draws, so f(t) = f(f(1)) | no |
| B-3 | 28.2: name the gap, `(a-b)^2`, and ask it alone | the question asks `the checked gap-and-equality leaf` and names no expression; the answer is (a − b)² only, in 400/400 | yes |
| B-4 | 28.3: ask a value the finite-domain check computes (for example the codomain of a stated rule on the domain), not the codomain the question states | the answer is the stated codomain as a list in 400/400 draws | yes |
| B-5 | 28.5: name the quantity, AB², and write B with a space after its comma | 0/400 questions name AB, a distance or a square; `B=(35,120)` reads as the number 35,120 in 33/400 | yes |
| B-6 | 28.7, 28.8: as B-5; and drop the CRT pair the answer never reads, or ask a value of it too (DESIGN-GUIDE N-160) | `x==2 mod 6, x==8 mod 9` in 400/400 draws of each stage; the answer is AB² | yes |
| B-7 | 28.6: name a simple d-regular graph on V vertices and ask its edge count; draw d ≥ 3 | 0/400 questions name edges or a regular graph; d = 2 gives V edges, a copy, in 174/400 | yes |
| B-8 | 28.9: do not print `lane=<name>` in the question; draw more moduli than {2, 3, 5, 7} | `lane=edge` and the like in 96/400 questions; 6 pairs, 12 instances | no |
| B-9 | 28.10: say what is counted: "the values of x² mod M" (0 included, the generator's answer), or "the nonzero quadratic residues" with the answer (M − 1)/2 | the answer counts 0 in 400/400 draws; "quadratic residues" usually excludes 0; the answer is a function of M alone (4 values) | yes |
| B-10 | 28.11: place the line (x = d), name the image circle and ask its radius; draw R ≠ 2d | 0/400 name a radius, a circle or an image; the answer R²/(2d) copies R or d in 155/400; 12 distinct (R, d) | yes |
| B-11 | 28.13: write a point with a space after its comma | `C=(0,100)` reads as the number 100 in 23/70 `edge` draws (15 of them outside the B-1 frames); the lane block excludes them | no |
| B-12 | 28.13: draw coordinates ≥ 2 | a coordinate 1 in 70/400 draws, so the witness copies the other coordinate; the lane block marks them degenerate | no |
| B-13 | 28.14, 28.15: ask a verdict on a drawn claim (many instances), not one of two fixed targets, and answer it with a truth value, not a kernel-status label | 2 instances per stage (`n+0=n`, `n+0=n+1`; `a+0=c*1`, `a+0=c*2`) | yes |

The beside records of 28.2, 28.5-28.8, 28.10 and 28.11 are these siblings'
records (§5); their ops are in `lean_assembly.py` (28.6, 28.10, 28.11) and
`lean_meta.py` (28.2, 28.5, 28.7, 28.8).

## 9. Conventions

- Over 512 trained tokens: 28.12, the cyclic-angle proof of 17.2
  `synthetic_cyclic` and 18.9: Mathlib's one inscribed-angle theorem is oriented
  (`Cospherical.two_zsmul_oangle_eq`), and the unoriented angle the question
  asks needs its sign bookkeeping; no shorter proof states the question.
- 28.1 states f on ℤ: every 28.1 number is a natural number and every answer an
  integer (400/400); the question names no domain.

## 10. Open questions for the maintainer

- D-83: 28.9 (12 instances, 6 answers, every lane), 28.12 `edge` (2 instances)
  and 28.13 `edge` (6 instances) are `record`, as 18.9 `edge` and 18.13 `edge`
  are. If a lane of 6 or fewer instances is to be `none` on its own, these
  three go too.
- 28.14 and 28.15 are `none` by judgement: Lean states both targets (§4), but
  400 records of 2 bodies teach no computation.
- 28.10's beside question counts the values with 0 included, so the sibling
  keeps the generator's answers. The other reading (nonzero residues, answer
  (M − 1)/2) needs a generator change either way.
- The DSL traces of band 28 state the value in `prove_leaf:` with no step that
  computes it (§3); that is a DSL repair item, not a tool-record one.

## 11. Not verified

- Lint: `lint_records.py --jobs 2` with Lean on proof-assembly.md and
  formal-artifacts.md together gives SUMMARY PASS (v2 rules), 0 violations, 30
  of 30 admissible records and 42 of 42 beside exemplars
  (`ignored/spec03/w-p28/logs/c2-lint.log`).
- Lean: `leanprover/lean4:v4.31.0`, Mathlib `fabf563a7c95a166b8d7b6efca11c8b4dc9d911f`
  (`lean_check.sh --env`). The admission run of bands 28 and 29 (seeds 1-400)
  kernel-checked every distinct admitted body with its `u`. The lint run
  checked every record of §5 with Lean, the beside records included. Seeds past
  400 were not drawn.
- 28.4's label `no solution` has a refutation proof in the band-16 op
  (`crt_system`), but no draw of seeds 1-400 selects it, so no row of this band
  checked it.
- The beside ops (`regular_graph_edge_count`, `square_value_count_refutation`,
  `line_inversion_radius`) are kernel-checked on the 18 beside records only;
  `tests/tool_records/ops/test_lean_assembly_ops.py` checks their values on
  wider ranges by other routes, without the kernel. `regular_graph_edge_count`
  refuses V > 30 because its `u` decides regularity of a circulant graph by
  `decide`; the kernel time of V = 30 was not measured (the records have V ≤ 12).
- The beside records' questions are designs. No sibling generator exists.
