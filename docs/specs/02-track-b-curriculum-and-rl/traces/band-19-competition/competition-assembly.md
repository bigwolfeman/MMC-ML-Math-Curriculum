# Trace family: `competition_assembly` (band 19)

Status: new family (Spec 03 stage building, W-P19, 2026-10-08), STYLE.md v3.0 op lanes. Lint: SUMMARY PASS, 0 violations, with Lean (§11).

Lean op lanes: every lane block below states `op:` lines (`tool_records/ops/lean_competition.py`, and the reused ops `affine_value`, `origin_distance_sq`, `square_gap_square`, `cyclic_opposite_angle` of `lean_meta.py`, `crt_system` of `lean_numtheory.py` and `triangle_area2` of `lean.py`). No lane is raw.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md), [Spec 03](../../../03-tool-program-compiler.md). Contract: [STYLE.md](../STYLE.md). Author: W-P19. Measured at 94d1225 plus this change, seeds 1-400, difficulty 1.0, SmolLM2-135M tokenizer for trained tokens. Lean `v4.31.0` with Mathlib on the 3070 through `scripts/trace_design/lean_check.sh` and the admission runner.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. Every record in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

**Result.** Band 19 is 18 substages from two generator modules,
`mixed_assembly.py` (19.1-19.9, 35 lanes) and `olympiad_capstone.py`
(19.10-19.18, 22 lanes). The questions are AIME-style values (an affine
value, a CRT class, a squared distance, a subset count, a square gap, an
opposite angle) and short assembly verdicts. Of the 57 lanes, 32 are
`record` lanes, 15 are `beside` and 10 are `none`. The `none` lanes are the
capstone stages whose question does not name its target (19.11, 19.13,
19.16) or whose answer copies the question (19.12, 19.15). The `beside` lanes
are 19.3 `large_offset_distance_assembly`, 19.5 and 19.17 (the points read as
one number, or A is not stated) and 19.8 (every draw answers `unreachable`).

## 1. Substages covered

| id | generator | lanes | what the record states |
|---|---|---|---|
| 19.1 | `aime_algebra_19_1` | 4 | f(k) of the question's affine f (`affine_value`) |
| 19.2 | `aime_number_theory_19_2` | 4 | the merged CRT class, `(∀ x, system ↔ x % M = R) ∧ R < M` (`crt_system`) |
| 19.3 | `aime_geometry_19_3` | 4 (1 beside) | `dist (0, 0) (x, y) ^ 2` (`origin_distance_sq`) |
| 19.4 | `aime_combinatorics_19_4` | 4 | the subsets of an n-element set that hold a given element, `2ⁿ⁻¹` |
| 19.5 | `mixed_two_domain_19_5` | 4 (beside) | AB² + (x mod M) for a CRT class |
| 19.6 | `proof_olympiad_algebra_19_6` | 3 | the square gap `((a : ℤ) - b) ^ 2` (`square_gap_square`) |
| 19.7 | `proof_olympiad_number_theory_19_7` | 4 | the verdict `∃ x : ZMod m, x ^ 2 = t` or its negation |
| 19.8 | `proof_olympiad_combinatorics_19_8` | 4 (beside) | the verdict `Relation.ReflTransGen` of even moves, or its negation |
| 19.9 | `proof_olympiad_geometry_19_9` | 4 | ∠C of a cyclic quadrilateral from ∠A (`cyclic_opposite_angle`) |
| 19.10 | `algebra_multi_leaf_assembly_19_10` | `core`, `edge` | f(k) of an affine f the question writes as data |
| 19.11 | `inequality_short_proof_assembly_19_11` | `core`, `edge` | none: no target named |
| 19.12 | `fe_short_proof_assembly_19_12` | `core`, `edge` | none: the answer copies the codomain |
| 19.13 | `geometry_short_proof_assembly_19_13` | `core`, `edge` | none: no target named |
| 19.14 | `domain_handoff_assembly_19_14` | `core`, `edge` | the merged CRT class (`crt_system`) |
| 19.15 | `combinatorics_short_proof_assembly_19_15` | `core`, `edge` | none: the answer is the range of the stated m |
| 19.16 | `nt_short_proof_assembly_19_16` | `core`, `edge` | none: no target named, an unused premise |
| 19.17 | `distractor_repair_19_17` | 6 (beside) | twice a triangle's area (`triangle_area2`) |
| 19.18 | `long_numeric_trace_19_18` | `core`, `edge` | f(k) of an affine f the question writes as data |

The lanes of each substage share every question template of their substage
(one template group per substage), so each substage has one lane block (L53).
In 19.17 four templates name their lane in the question (`lane=core`); they
are in the same group.

```coverage
module: mixed_assembly.py
stage | lane | tool | status | note
19.1 | affine_value_assembly | lean | record | degenerate: f(x) = 1x + 0 (the value copies the point) or + 0 at the point 1 (it copies the slope), 1/109 (§8 B-6); 108/109 admitted, 92 distinct answers, modal `110` 3/108, 107 distinct instances (the question's number tuples); one block of four lanes; the lane declares `functions=f`; the `1x` and `+ 0` the question writes stay in the statement (DESIGN-GUIDE N-58)
19.1 | boundary_affine_assembly | lean | record | degenerate: f(x) = 1x + 0 (the value copies the point) or + 0 at the point 1 (it copies the slope), 1/100 (§8 B-6); 99/100 admitted, 85 distinct answers, modal `703` 2/99, 98 distinct instances (the question's number tuples); one block of four lanes; the lane declares `functions=f`; the `1x` and `+ 0` the question writes stay in the statement (DESIGN-GUIDE N-58)
19.1 | large_target_affine_assembly | lean | record | degenerate: f(x) = 1x + 0 (the value copies the point) or + 0 at the point 1 (it copies the slope), 1/94 (§8 B-6); 93/94 admitted, 81 distinct answers, modal `799` 2/93, 87 distinct instances (the question's number tuples); one block of four lanes; the lane declares `functions=f`; the `1x` and `+ 0` the question writes stay in the statement (DESIGN-GUIDE N-58)
19.1 | positive_slope_assembly | lean | record | degenerate: f(x) = 1x + 0 (the value copies the point) or + 0 at the point 1 (it copies the slope), 1/97 (§8 B-6); 96/97 admitted, 81 distinct answers, modal `50` 3/96, 95 distinct instances (the question's number tuples); one block of four lanes; the lane declares `functions=f`; the `1x` and `+ 0` the question writes stay in the statement (DESIGN-GUIDE N-58)
19.2 | crt_answer_assembly | lean | record | degenerate: equal residues, so the class's residue copies the stated one, 4/109 (§8 B-3); 105/109 admitted, 103 distinct answers, modal `63 mod 100` 2/105, 105 distinct instances (the question's number tuples); one `value verdict` block, `crt_system`; the answer's modulus M is the M the question states, so the M hole is a copy and the R hole is computed (§10)
19.2 | large_modulus_crt_assembly | lean | record | degenerate: equal residues, so the class's residue copies the stated one, 2/97 (§8 B-3); 95/97 admitted, 95 distinct answers, modal `688 mod 9,900` 1/95, 95 distinct instances (the question's number tuples); one `value verdict` block, `crt_system`; the answer's modulus M is the M the question states, so the M hole is a copy and the R hole is computed (§10)
19.2 | residue_boundary_crt_assembly | lean | record | degenerate: equal residues, so the class's residue copies the stated one, 17/94 (§8 B-3); 77/94 admitted, 57 distinct answers, modal `11 mod 33` 4/77, 68 distinct instances (the question's number tuples); one `value verdict` block, `crt_system`; the answer's modulus M is the M the question states, so the M hole is a copy and the R hole is computed (§10)
19.2 | small_modulus_crt_assembly | lean | record | degenerate: equal residues, so the class's residue copies the stated one, 8/100 (§8 B-3); 92/100 admitted, 86 distinct answers, modal `15 mod 44` 2/92, 91 distinct instances (the question's number tuples); one `value verdict` block, `crt_system`; the answer's modulus M is the M the question states, so the M hole is a copy and the R hole is computed (§10)
19.3 | axis_distance_assembly | lean | record | excluded: a point whose comma is followed by three digits, `(10,100)`, reads as one number, so the question's numbers are not the point's coordinates, 5/100 (§8 B-1); degenerate: B = (1, 0), whose AB² = 1 copies the coordinate, 4/100; 91/100 admitted, 13 distinct answers, modal `121` 10/91, 50 distinct instances (the question's number tuples); one block of four lanes; A is the origin in 400/400 draws
19.3 | diagonal_distance_assembly | lean | record | excluded: a point whose comma is followed by three digits, `(10,100)`, reads as one number, so the question's numbers are not the point's coordinates, 19/94 (§8 B-1); degenerate: B = (1, 0), whose AB² = 1 copies the coordinate, 0/94; 75/94 admitted, 18 distinct answers, modal `9,802` 8/75, 60 distinct instances (the question's number tuples); one block of four lanes; A is the origin in 400/400 draws
19.3 | distance_answer_assembly | lean | record | excluded: a point whose comma is followed by three digits, `(10,100)`, reads as one number, so the question's numbers are not the point's coordinates, 34/109 (§8 B-1); degenerate: B = (1, 0), whose AB² = 1 copies the coordinate, 0/109; 75/109 admitted, 46 distinct answers, modal `221` 4/75, 70 distinct instances (the question's number tuples); one block of four lanes; A is the origin in 400/400 draws
19.3 | large_offset_distance_assembly | lean | beside | a point whose comma is followed by three digits reads as one number in 71/97 draws (`B=(101,999)` reads 101,999), more than half (§8 B-1); the beside records write `B=(101, 999)`
19.4 | boundary_set_subset_assembly | lean | record | degenerate: n = 2, whose count 2 copies n, 12/94 (§8 B-7); 82/94 admitted, 8 distinct answers, modal `158,456,325,028,528,675,187,087,900,672` 12/82, 15 distinct instances (the question's number tuples); one block of four lanes: the element-1 templates state `1 ∈ S` for S ⊆ ℕ, the marked-element templates an element a of a set of any type
19.4 | large_set_subset_assembly | lean | record | degenerate: n = 2, whose count 2 copies n, 0/97 (§8 B-7); 97/97 admitted, 14 distinct answers, modal `562,949,953,421,312` 10/97, 28 distinct instances (the question's number tuples); one block of four lanes: the element-1 templates state `1 ∈ S` for S ⊆ ℕ, the marked-element templates an element a of a set of any type
19.4 | small_set_subset_assembly | lean | record | degenerate: n = 2, whose count 2 copies n, 5/100 (§8 B-7); 95/100 admitted, 13 distinct answers, modal `256` 10/95, 26 distinct instances (the question's number tuples); one block of four lanes: the element-1 templates state `1 ∈ S` for S ⊆ ℕ, the marked-element templates an element a of a set of any type
19.4 | subsets_containing_marked_element | lean | record | degenerate: n = 2, whose count 2 copies n, 3/109 (§8 B-7); 106/109 admitted, 26 distinct answers, modal `128` 10/106, 46 distinct instances (the question's number tuples); one block of four lanes: the element-1 templates state `1 ∈ S` for S ⊆ ℕ, the marked-element templates an element a of a set of any type
19.5 | boundary_metric_crt_handoff | lean | beside | 2 of 4 templates state no A and 1 asks for 'their sum modulo nothing (exact)'; with the points written `(10,100)` (one number), 68/94 draws are unreadable, more than half (§8 B-2); the beside records state A=(0, 0), write `B=(10, 4)` and ask AB²+(x mod M)
19.5 | geometry_crt_handoff | lean | beside | 2 of 4 templates state no A and 1 asks for 'their sum modulo nothing (exact)'; with the points written `(10,100)` (one number), 62/100 draws are unreadable, more than half (§8 B-2); the beside records state A=(0, 0), write `B=(10, 4)` and ask AB²+(x mod M)
19.5 | large_metric_crt_handoff | lean | beside | 2 of 4 templates state no A and 1 asks for 'their sum modulo nothing (exact)'; with the points written `(10,100)` (one number), 81/97 draws are unreadable, more than half (§8 B-2); the beside records state A=(0, 0), write `B=(10, 4)` and ask AB²+(x mod M)
19.5 | modular_count_handoff | lean | beside | 2 of 4 templates state no A and 1 asks for 'their sum modulo nothing (exact)'; with the points written `(10,100)` (one number), 69/109 draws are unreadable, more than half (§8 B-2); the beside records state A=(0, 0), write `B=(10, 4)` and ask AB²+(x mod M)
19.6 | domain_ledger_square_proof | lean | record | 120/120 admitted, 36 distinct answers, modal `0` 20/120, 103 distinct instances (the question's number tuples); one block of three lanes; a = b answers 0 (the square of 0), not a number the question states
19.6 | large_gap_square_proof | lean | record | 131/131 admitted, 11 distinct answers, modal `998,001` 21/131, 51 distinct instances (the question's number tuples); one block of three lanes; a = b answers 0 (the square of 0), not a number the question states
19.6 | square_nonnegative_proof | lean | record | 149/149 admitted, 42 distinct answers, modal `0` 28/149, 126 distinct instances (the question's number tuples); one block of three lanes; a = b answers 0 (the square of 0), not a number the question states
19.7 | mod3_residue_contradiction | lean | record | 100/100 admitted, 2 distinct answers, modal `solvable assembled` 54/100, 6 distinct instances (the question's number tuples); one `verdict` block of four lanes; the statement is over `ZMod m` with the question's letter; the labels are the band's `solvable assembled` and `contradiction assembled`; the lane draws only m = 3 or m = 4, so it has 3 or 4 instances (§8 B-9)
19.7 | mod4_residue_contradiction | lean | record | 97/97 admitted, 2 distinct answers, modal `solvable assembled` 50/97, 8 distinct instances (the question's number tuples); one `verdict` block of four lanes; the statement is over `ZMod m` with the question's letter; the labels are the band's `solvable assembled` and `contradiction assembled`; the lane draws only m = 3 or m = 4, so it has 3 or 4 instances (§8 B-9)
19.7 | mod8_residue_contradiction | lean | record | 94/94 admitted, 2 distinct answers, modal `solvable assembled` 49/94, 14 distinct instances (the question's number tuples); one `verdict` block of four lanes; the statement is over `ZMod m` with the question's letter; the labels are the band's `solvable assembled` and `contradiction assembled`
19.7 | square_residue_contradiction_proof | lean | record | 109/109 admitted, 2 distinct answers, modal `contradiction assembled` 61/109, 27 distinct instances (the question's number tuples); one `verdict` block of four lanes; the statement is over `ZMod m` with the question's letter; the labels are the band's `solvable assembled` and `contradiction assembled`
19.8 | boundary_state_parity_invariant | lean | beside | the target − start is odd and the answer is `unreachable` in 94/94 draws: a constant verdict (§8 B-4); the beside records draw both verdicts
19.8 | large_state_parity_invariant | lean | beside | the target − start is odd and the answer is `unreachable` in 97/97 draws: a constant verdict (§8 B-4); the beside records draw both verdicts
19.8 | parity_invariant_proof | lean | beside | the target − start is odd and the answer is `unreachable` in 109/109 draws: a constant verdict (§8 B-4); the beside records draw both verdicts
19.8 | small_state_parity_invariant | lean | beside | the target − start is odd and the answer is `unreachable` in 100/100 draws: a constant verdict (§8 B-4); the beside records draw both verdicts
19.9 | acute_angle_cyclic_proof | lean | record | degenerate: ∠A = 90° answers ∠C = 90°, a copy of the given, 0/100 (§8 B-8); 100/100 admitted, 17 distinct answers, modal `155` 9/100, 17 distinct instances (the question's number tuples); one block; every draw gives ∠A and asks ∠C (400/400); over 512: up to 1076 trained tokens, as 17.2 `synthetic_cyclic` (§9)
19.9 | boundary_angle_cyclic_proof | lean | record | degenerate: ∠A = 90° answers ∠C = 90°, a copy of the given, 0/94 (§8 B-8); 94/94 admitted, 8 distinct answers, modal `170` 15/94, 8 distinct instances (the question's number tuples); one block; every draw gives ∠A and asks ∠C (400/400); over 512: up to 1077 trained tokens, as 17.2 `synthetic_cyclic` (§9)
19.9 | cyclic_angle_proof | lean | record | degenerate: ∠A = 90° answers ∠C = 90°, a copy of the given, 2/109 (§8 B-8); 107/109 admitted, 29 distinct answers, modal `20` 10/107, 29 distinct instances (the question's number tuples); one block; every draw gives ∠A and asks ∠C (400/400); over 512: up to 1077 trained tokens, as 17.2 `synthetic_cyclic` (§9)
19.9 | obtuse_angle_cyclic_proof | lean | record | degenerate: ∠A = 90° answers ∠C = 90°, a copy of the given, 0/97 (§8 B-8); 97/97 admitted, 13 distinct answers, modal `40` 11/97, 13 distinct instances (the question's number tuples); one block; every draw gives ∠A and asks ∠C (400/400); over 512: up to 1077 trained tokens, as 17.2 `synthetic_cyclic` (§9)
```

```coverage
module: olympiad_capstone.py
stages: 19.10 19.11 19.12 19.13 19.14 19.15 19.16 19.17 19.18
stage | lane | tool | status | note
19.10 | core | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Close … once the leaf legality is explicit`, `Finish … from the certified leaf ledger`, `Record the final assembly move for …`, `Use the compact certificate for … to finish`), 77/209 (§8 B-11, as W-P28's band 28); 132/209 admitted, 129 distinct answers, modal `3,255` 2/132, 131 distinct instances (the question's number tuples); one block; the definition f(x)=ax+b is prose, so the op reads its three numbers; the `+0` and `1x` the question writes stay in the statement (DESIGN-GUIDE N-58); the target is the slope + 1 in 209/209 draws (§8 B-10)
19.10 | edge | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Close … once the leaf legality is explicit`, `Finish … from the certified leaf ledger`, `Record the final assembly move for …`, `Use the compact certificate for … to finish`), 63/191 (§8 B-11, as W-P28's band 28); 128/191 admitted, 56 distinct answers, modal `10,001` 7/128, 58 distinct instances (the question's number tuples); one block; the definition f(x)=ax+b is prose, so the op reads its three numbers; the `+0` and `1x` the question writes stay in the statement (DESIGN-GUIDE N-58); the target is the slope + 1 in 172/191 draws (§8 B-10)
19.11 | core | lean | none | the question names no gap: 'assemble the checked gap leaf' with a=…, b=…, domain=positive and no (a−b)², no a²+b² ≥ 2ab (0/209 draws name one), so the target is not in the question; the answer is (a − b)² in every draw (§8 B-12)
19.11 | edge | lean | none | the question names no gap: 'assemble the checked gap leaf' with a=…, b=…, domain=positive and no (a−b)², no a²+b² ≥ 2ab (0/191 draws name one), so the target is not in the question; the answer is (a − b)² in every draw (§8 B-12)
19.12 | core | lean | none | the answer is the stated codomain in its stated order, `[1,5,9]` for codomain={1,5,9}, in 209/209 draws: a copy; the question states no f (§8 B-12); 20 distinct instances
19.12 | edge | lean | none | the answer is the stated codomain in its stated order, `[1,5,9]` for codomain={1,5,9}, in 191/191 draws: a copy; the question states no f (§8 B-12); 4 distinct instances
19.13 | core | lean | none | the question never names the asked angle ('assemble the checked cyclic-angle leaf', ABCD cyclic, angle_A=…; 0/209 draws name ∠C), and the lane draws 6 angles (30, 45, 60, 90, 99, 100; ∠A = 90° copies in 40/209), a memorizable set (§8 B-12)
19.13 | edge | lean | none | the question never names the asked angle ('assemble the checked cyclic-angle leaf', ABCD cyclic, angle_A=…; 0/191 draws name ∠C), and the lane draws 5 angles (100, 120, 135, 150, 170), a memorizable set (§8 B-12)
19.14 | core | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Close … once the leaf legality is explicit`, `Finish … from the certified leaf ledger`, `Record the final assembly move for …`, `Use the compact certificate for … to finish`), 72/209 (§8 B-11, as W-P28's band 28); 137/209 admitted, 100 distinct answers, modal `6 mod 24` 4/137, 107 distinct instances (the question's number tuples); one `value verdict` block, `crt_system`; equal residues (60/209 draws) are kept: the R hole then copies the stated residue and the M hole (the lcm) is computed, a partial copy as 19.2's M (§8 B-3, §10)
19.14 | edge | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Close … once the leaf legality is explicit`, `Finish … from the certified leaf ledger`, `Record the final assembly move for …`, `Use the compact certificate for … to finish`), 68/191 (§8 B-11, as W-P28's band 28); 123/191 admitted, 97 distinct answers, modal `4 mod 36` 3/123, 98 distinct instances (the question's number tuples); one `value verdict` block, `crt_system`; equal residues (42/191 draws) are kept: the R hole then copies the stated residue and the M hole (the lcm) is computed, a partial copy as 19.2's M (§8 B-3, §10)
19.15 | core | lean | none | the answer is {0, …, m − 1} for the one number m the question states, in 209/209 draws (m ∈ {2, 3, 4, 6}); a Lean statement exists and checks (`ignored/spec03/w-p19/lean/none_ok.lean`: the residues of the integers mod 4 are {0, 1, 2, 3}), but its value is the range of the stated m (§8 B-12), as 18.10
19.15 | edge | lean | none | the answer is {0, …, m − 1} for the one number m the question states, in 191/191 draws (m ∈ {4, 6}); a Lean statement exists and checks (`ignored/spec03/w-p19/lean/none_ok.lean`: the residues of the integers mod 4 are {0, 1, 2, 3}), but its value is the range of the stated m (§8 B-12), as 18.10
19.16 | core | lean | none | the question never names the target ('join checked metric and CRT leaves'; 0/209 draws name AB² or a sum), and the stated CRT pair `x==2 mod 6, x==8 mod 9` is the same in every draw and is not in the answer (AB² alone in 209/209); 19.5's same words ask AB² + (x mod M) (§8 B-12)
19.16 | edge | lean | none | the question never names the target ('join checked metric and CRT leaves'; 0/191 draws name AB² or a sum), and the stated CRT pair `x==2 mod 6, x==8 mod 9` is the same in every draw and is not in the answer (AB² alone in 191/191); 19.5's same words ask AB² + (x mod M) (§8 B-12)
19.17 | core | lean | beside | 52/79 draws state no A, have a coordinate 1 (area2 then copies the other coordinate) or a point that reads as one number (`C=(0,100)` reads 100), more than half; 4 of 8 templates state no A, 4 print the lane name (`lane=core`), and area2 is not defined (§8 B-5); the beside records state A=(0, 0) and define area2 as the absolute determinant of B − A and C − A, the form of the existing sibling 24.16
19.17 | dependency | lean | beside | 41/66 draws state no A, have a coordinate 1 (area2 then copies the other coordinate) or a point that reads as one number (`C=(0,100)` reads 100), more than half; 4 of 8 templates state no A, 4 print the lane name (`lane=core`), and area2 is not defined (§8 B-5); the beside records state A=(0, 0) and define area2 as the absolute determinant of B − A and C − A, the form of the existing sibling 24.16
19.17 | domain | lean | beside | 43/65 draws state no A, have a coordinate 1 (area2 then copies the other coordinate) or a point that reads as one number (`C=(0,100)` reads 100), more than half; 4 of 8 templates state no A, 4 print the lane name (`lane=core`), and area2 is not defined (§8 B-5); the beside records state A=(0, 0) and define area2 as the absolute determinant of B − A and C − A, the form of the existing sibling 24.16
19.17 | edge | lean | beside | 43/70 draws state no A, have a coordinate 1 (area2 then copies the other coordinate) or a point that reads as one number (`C=(0,100)` reads 100), more than half; 4 of 8 templates state no A, 4 print the lane name (`lane=core`), and area2 is not defined (§8 B-5); the beside records state A=(0, 0) and define area2 as the absolute determinant of B − A and C − A, the form of the existing sibling 24.16
19.17 | repair | lean | beside | 31/47 draws state no A, have a coordinate 1 (area2 then copies the other coordinate) or a point that reads as one number (`C=(0,100)` reads 100), more than half; 4 of 8 templates state no A, 4 print the lane name (`lane=core`), and area2 is not defined (§8 B-5); the beside records state A=(0, 0) and define area2 as the absolute determinant of B − A and C − A, the form of the existing sibling 24.16
19.17 | witness | lean | beside | 44/73 draws state no A, have a coordinate 1 (area2 then copies the other coordinate) or a point that reads as one number (`C=(0,100)` reads 100), more than half; 4 of 8 templates state no A, 4 print the lane name (`lane=core`), and area2 is not defined (§8 B-5); the beside records state A=(0, 0) and define area2 as the absolute determinant of B − A and C − A, the form of the existing sibling 24.16
19.18 | core | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Close … once the leaf legality is explicit`, `Finish … from the certified leaf ledger`, `Record the final assembly move for …`, `Use the compact certificate for … to finish`), 77/209 (§8 B-11, as W-P28's band 28); 132/209 admitted, 132 distinct answers, modal `1,139,897` 1/132, 132 distinct instances (the question's number tuples); one block; the definition f(x)=ax+b is prose, so the op reads its three numbers; the `+0` and `1x` the question writes stay in the statement (DESIGN-GUIDE N-58)
19.18 | edge | lean | record | excluded: the five frames that name no operation (`Complete the target proof state for …`, `Close … once the leaf legality is explicit`, `Finish … from the certified leaf ledger`, `Record the final assembly move for …`, `Use the compact certificate for … to finish`), 70/191 (§8 B-11, as W-P28's band 28); 121/191 admitted, 58 distinct answers, modal `1,000,000` 9/121, 68 distinct instances (the question's number tuples); one block; the definition f(x)=ax+b is prose, so the op reads its three numbers; the `+0` and `1x` the question writes stay in the statement (DESIGN-GUIDE N-58)
```

## 2. Tool

`lean` for every lane (STYLE §6.1: bands 9-30). The statements are what a
Mathlib user writes for the question: an equation `f k = v` under the
definition `∀ x : ℤ, f x = a * x + b`, the T-CRT characterization of a
residue class, `dist` over `EuclideanSpace ℝ (Fin 2)`, `Finset.card` of a
powerset filter, a `ZMod m` existence, and `Relation.ReflTransGen` for the
values a counter reaches.

Why the ops read numbers. Most questions write their data where the
transcriber does not read a math span: the capstone stages write it as prose
(`Data: f(x)=74x+10; target=75`, `x==3 mod 8`), and `\angle A=20°` and
`x\equiv 2` (with no modulus inside the span) are residue. A question number
`nN` is read in every template, so the op takes numbers and the op line's
predicate picks the numbers each template writes. Each op checks the numbers
are an instance of its statement and computes the value or the verdict; it
refuses a guess that names another value (`value_disagrees`) or the other
label (`verdict_disagrees`), so a misread number is a reject, never a false
record.

New ops (`lean_competition.py`):

- `affine_value_data(a, b, k)`: 19.10 and 19.18 write `f(x)=ax+b` in prose.
  The statement is `affine_value`'s, `(f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = a * x + b) : f k = v`,
  and keeps the `1x` and `+0` the question writes (DESIGN-GUIDE N-58).
  It is the one number-reading op of the affine value (STYLE §5.6, W-DUP):
  28.1 writes its data the same way and uses it too. The band-28 op
  `affine_value_at_target` that folded `+ 0` away is retired.
- `subsets_with_element_one(n, 1)` and `subsets_with_marked_element(n)`: the
  count `2ⁿ⁻¹` for n up to 101. The proof splits the powerset by membership
  (`Finset.card_filter_add_card_filter_not`) and maps the other half to the
  powerset of `S.erase a` (`Finset.subset_erase`). `decide` on the concrete
  set `Finset.Icc 1 101` is infeasible: `norm_num` reached the recursion limit
  and the kernel timed out after 137 s (`ignored/spec03/w-p19/lean/sub1.lean`).
  A template that names element 1 states `1 ∈ S` for `S : Finset ℕ`; a
  template that names "a given element" states `a ∈ S` for a set of any type.
- `square_residue_assembled(x, t, m)`: a verdict op with the band's own
  labels, `solvable assembled` and `contradiction assembled`. The statement
  uses the question's letter (`x` or `n`) and `decide +kernel` over `ZMod m`.
  The existing `square_mod_verdict` has other labels.
- `distance_crt_sum(a₁, a₂, b₁, b₂, r₁, m₁, r₂, m₂, M)` (19.5 beside) and
  `even_step_reachability(s, t)` (19.8 beside).

## 3. Current DSL record

`./.venv/bin/python scripts/trace_design/sample_stage.py 19.4 --seeds 1`, 150
tokens:

```text
How many subsets of an 11-element set contain element 1?
<|S|>
<|0|> given: set_size=11, forced_elements=1
<|1|> goal: subset count
<|2|> route: complement_free_choice
<|3|> rw: count=2^(11−1)
<|4|> eval: 2^10=1,024
<|5|> lemma: L_count subset|forced: 2^(11−1)=1,024
<|6|> check: 1,024·2=2,048=2^11
<|7|> answer: 1,024
<|/S|>
<|A|>
1,024
<|/A|>
```

The DSL trace computes `2^(11−1)` and checks it against `2^11`. The tool
record states the count for the abstract set and proves it by the same
complement split.

## 4. Instance and IR

No generator of band 19 carries a structured instance that the ops read;
every number of a record comes from the question.

- 19.3: A is the origin in 400/400 draws ("A=(0,0)", "A is the origin", "from
  (0,0)"), so the op reads B only.
- 19.9: every draw gives ∠A and asks ∠C (400/400), as 17.2 and 18.9.
- 19.10: the target is the slope + 1 in 209/209 `core` draws and 172/191
  `edge` draws (§8 B-10). The value is still computed, but the instance has
  two free numbers, not three.
- 19.7: the lanes `mod3_residue_contradiction` and `mod4_residue_contradiction`
  draw only m = 3 and m = 4: 3 and 4 distinct instances (§8 B-9).
- Measurements behind every `none`, `beside` and `degenerate:` decision:
  `ignored/spec03/w-p19/tools/measure.py` over the census draws
  (`ignored/spec03/w-p19/draws.jsonl`), output `logs/measure.txt`.

## 5. Tool records

Every sampler record is the first admitted seed of its lane, rendered by
`make_record.py` from the lane block. The beside records carry the corrected
question of §8.

### 5.1 19.1

```lane
stage: 19.1
lane: affine_value_assembly boundary_affine_assembly large_target_affine_assembly positive_slope_assembly
tool: lean
kind: value
type: int
hole-type: ℤ
declare: functions=f
op: search('^(What is|Compute|Recompute)', q) => affine_value(m2, m1)
op: affine_value(m1, m2)
degenerate: search('=1x\\+0\\$', q) or (search('x\\+0\\$', q) and search('x=1(?![\\d,])|f\\(1\\)', q))
```

```record
stage: 19.1
lane: affine_value_assembly
seed: 2
source: sampler
tool: lean
kind: value
tokens: 94
---
Evaluate the affine map $f(x)=2x+2$ at $x=9$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 2 * x + 2) : f 9 = 20 := by
  norm_num [h1]
<|/tool|>
<|A|>20<|/A|><|endoftext|>
```

```record
stage: 19.1
lane: boundary_affine_assembly
seed: 1
source: sampler
tool: lean
kind: value
tokens: 92
---
For $f(x)=2x+11$, find $f(2)$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 2 * x + 11) : f 2 = 15 := by
  norm_num [h1]
<|/tool|>
<|A|>15<|/A|><|endoftext|>
```

```record
stage: 19.1
lane: large_target_affine_assembly
seed: 9
source: sampler
tool: lean
kind: value
tokens: 102
---
Evaluate the affine map $f(x)=9x+11$ at $x=100$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 9 * x + 11) : f 100 = 911 := by
  norm_num [h1]
<|/tool|>
<|A|>911<|/A|><|endoftext|>
```

```record
stage: 19.1
lane: positive_slope_assembly
seed: 5
source: sampler
tool: lean
kind: value
tokens: 99
---
For $f(x)=9x+0$, find $f(999)$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 9 * x + 0) : f 999 = 8991 := by
  norm_num [h1]
<|/tool|>
<|A|>8,991<|/A|><|endoftext|>
```

### 5.2 19.2

```lane
stage: 19.2
lane: crt_answer_assembly large_modulus_crt_assembly residue_boundary_crt_assembly small_modulus_crt_assembly
tool: lean
kind: value verdict
type: record
read: $0 mod $1 => ($0, $1)
hole-type: ℕ ; ℕ
type: no solution => label
op: search('^(Find the residue|What is)', q) => crt_system(n2, n3, n4, n5)
op: crt_system(n1, n2, n3, n4)
degenerate: (search('^(Find the residue|What is)', q) and n[1] == n[3]) or (not search('^(Find the residue|What is)', q) and n[0] == n[2])
```

```record
stage: 19.2
lane: crt_answer_assembly
seed: 2
source: sampler
tool: lean
kind: value
tokens: 127
---
Find the residue $x \bmod 20$ with $x\equiv 2\ (\mathrm{mod}\ 4)$ and $x\equiv 1\ (\mathrm{mod}\ 5)$.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 4 = 2 ∧ x % 5 = 1 ↔ x % 20 = 6) ∧ 6 < 20 := by
  constructor <;> omega
<|/tool|>
<|A|>6 mod 20<|/A|><|endoftext|>
```

```record
stage: 19.2
lane: large_modulus_crt_assembly
seed: 5
source: sampler
tool: lean
kind: value
tokens: 152
---
What is $x \bmod 9,900$ if $x\equiv 88\ (\mathrm{mod}\ 100)$ and $x\equiv 94\ (\mathrm{mod}\ 99)$?
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 100 = 88 ∧ x % 99 = 94 ↔ x % 9900 = 688) ∧ 688 < 9900 := by
  constructor <;> omega
<|/tool|>
<|A|>688 mod 9,900<|/A|><|endoftext|>
```

```record
stage: 19.2
lane: residue_boundary_crt_assembly
seed: 12
source: sampler
tool: lean
kind: value
tokens: 141
---
Find the residue $x \bmod 909$ with $x\equiv 8\ (\mathrm{mod}\ 9)$ and $x\equiv 0\ (\mathrm{mod}\ 101)$.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 9 = 8 ∧ x % 101 = 0 ↔ x % 909 = 404) ∧ 404 < 909 := by
  constructor <;> omega
<|/tool|>
<|A|>404 mod 909<|/A|><|endoftext|>
```

```record
stage: 19.2
lane: small_modulus_crt_assembly
seed: 1
source: sampler
tool: lean
kind: value
tokens: 127
---
Apply CRT to $x\equiv 4\ (\mathrm{mod}\ 9)$, $x\equiv 0\ (\mathrm{mod}\ 4)$ and report $x \bmod 36$.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 9 = 4 ∧ x % 4 = 0 ↔ x % 36 = 4) ∧ 4 < 36 := by
  constructor <;> omega
<|/tool|>
<|A|>4 mod 36<|/A|><|endoftext|>
```

### 5.3 19.3

```lane
stage: 19.3
lane: axis_distance_assembly diagonal_distance_assembly distance_answer_assembly large_offset_distance_assembly
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^Point', q) => origin_distance_sq(n1, n2)
op: search('^Compute', q) => origin_distance_sq(n4, n5)
op: search('^Find', q) => origin_distance_sq(n2, n3)
op: origin_distance_sq(n3, n4)
exclude: search('\\((?![^)]*, )[^)]*,\\d{3}(?!\\d)', q)
degenerate: search('B=\\(1,0\\)|to \\$\\(1,0\\)', q)
```

```record
stage: 19.3
lane: axis_distance_assembly
seed: 1
source: sampler
tool: lean
kind: value
tokens: 122
---
Compute $AB^2$ for $A=(0,0)$, $B=(25,0)$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[25, 0] ^ 2 = 625 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>625<|/A|><|endoftext|>
```

```record
stage: 19.3
lane: diagonal_distance_assembly
seed: 9
source: sampler
tool: lean
kind: value
tokens: 125
---
Compute $AB^2$ for $A=(0,0)$, $B=(99,9)$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[99, 9] ^ 2 = 9882 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>9,882<|/A|><|endoftext|>
```

```record
stage: 19.3
lane: distance_answer_assembly
seed: 2
source: sampler
tool: lean
kind: value
tokens: 116
---
Compute $AB^2$ for $A=(0,0)$, $B=(2,1)$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[2, 1] ^ 2 = 5 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```record
stage: 19.3
lane: large_offset_distance_assembly
seed: 5
source: beside
tool: lean
kind: value
note: §8 B-1: a space after the point's comma; the old question wrote B=(101,999), which reads as the one number 101,999
tokens: 140
---
Find $|AB|^2$ where $A$ is the origin and $B=(101, 999)$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[101, 999] ^ 2 = 1008202 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>1,008,202<|/A|><|endoftext|>
```

```record
stage: 19.3
lane: large_offset_distance_assembly
seed: 30
source: beside
tool: lean
kind: value
note: §8 B-1: a space after the point's comma; the old question wrote B=(1,000,99), which reads as the one number 1,000,99
tokens: 141
---
Find $|AB|^2$ where $A$ is the origin and $B=(1,000, 99)$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[1000, 99] ^ 2 = 1009801 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>1,009,801<|/A|><|endoftext|>
```

### 5.4 19.4

```lane
stage: 19.4
lane: boundary_set_subset_assembly large_set_subset_assembly small_set_subset_assembly subsets_containing_marked_element
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('element 1(?![\\d,])', q) => subsets_with_element_one(n1, n2)
op: subsets_with_marked_element(n1)
degenerate: n[0] == 2
```

```record
stage: 19.4
lane: boundary_set_subset_assembly
seed: 9
source: sampler
tool: lean
kind: value
tokens: 345
---
A subset of an 98-element set must contain element 1. How many are there?
<|tool|>lean
import Mathlib
theorem t (S : Finset ℕ) (h1 : S.card = 98) (h2 : 1 ∈ S) : (S.powerset.filter (fun T : Finset ℕ => 1 ∈ T)).card = 158456325028528675187087900672 := by
  have h3 := Finset.card_filter_add_card_filter_not (s := S.powerset) (fun T : Finset ℕ => 1 ∈ T)
  have h4 : S.powerset.filter (fun T : Finset ℕ => 1 ∉ T) = (S.erase 1).powerset := by
    ext T
    simp only [Finset.mem_filter, Finset.mem_powerset, Finset.subset_erase]
  rw [h4, Finset.card_powerset, Finset.card_powerset, Finset.card_erase_of_mem h2, h1] at h3
  norm_num at h3
  omega
<|/tool|>
<|A|>158,456,325,028,528,675,187,087,900,672<|/A|><|endoftext|>
```

```record
stage: 19.4
lane: large_set_subset_assembly
seed: 5
source: sampler
tool: lean
kind: value
tokens: 343
---
A subset of an 96-element set must contain element 1. How many are there?
<|tool|>lean
import Mathlib
theorem t (S : Finset ℕ) (h1 : S.card = 96) (h2 : 1 ∈ S) : (S.powerset.filter (fun T : Finset ℕ => 1 ∈ T)).card = 39614081257132168796771975168 := by
  have h3 := Finset.card_filter_add_card_filter_not (s := S.powerset) (fun T : Finset ℕ => 1 ∈ T)
  have h4 : S.powerset.filter (fun T : Finset ℕ => 1 ∉ T) = (S.erase 1).powerset := by
    ext T
    simp only [Finset.mem_filter, Finset.mem_powerset, Finset.subset_erase]
  rw [h4, Finset.card_powerset, Finset.card_powerset, Finset.card_erase_of_mem h2, h1] at h3
  norm_num at h3
  omega
<|/tool|>
<|A|>39,614,081,257,132,168,796,771,975,168<|/A|><|endoftext|>
```

```record
stage: 19.4
lane: small_set_subset_assembly
seed: 1
source: sampler
tool: lean
kind: value
tokens: 280
---
How many subsets of an 11-element set contain element 1?
<|tool|>lean
import Mathlib
theorem t (S : Finset ℕ) (h1 : S.card = 11) (h2 : 1 ∈ S) : (S.powerset.filter (fun T : Finset ℕ => 1 ∈ T)).card = 1024 := by
  have h3 := Finset.card_filter_add_card_filter_not (s := S.powerset) (fun T : Finset ℕ => 1 ∈ T)
  have h4 : S.powerset.filter (fun T : Finset ℕ => 1 ∉ T) = (S.erase 1).powerset := by
    ext T
    simp only [Finset.mem_filter, Finset.mem_powerset, Finset.subset_erase]
  rw [h4, Finset.card_powerset, Finset.card_powerset, Finset.card_erase_of_mem h2, h1] at h3
  norm_num at h3
  omega
<|/tool|>
<|A|>1,024<|/A|><|endoftext|>
```

```record
stage: 19.4
lane: subsets_containing_marked_element
seed: 2
source: sampler
tool: lean
kind: value
tokens: 271
---
How many subsets of an 4-element set contain element 1?
<|tool|>lean
import Mathlib
theorem t (S : Finset ℕ) (h1 : S.card = 4) (h2 : 1 ∈ S) : (S.powerset.filter (fun T : Finset ℕ => 1 ∈ T)).card = 8 := by
  have h3 := Finset.card_filter_add_card_filter_not (s := S.powerset) (fun T : Finset ℕ => 1 ∈ T)
  have h4 : S.powerset.filter (fun T : Finset ℕ => 1 ∉ T) = (S.erase 1).powerset := by
    ext T
    simp only [Finset.mem_filter, Finset.mem_powerset, Finset.subset_erase]
  rw [h4, Finset.card_powerset, Finset.card_powerset, Finset.card_erase_of_mem h2, h1] at h3
  norm_num at h3
  omega
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

### 5.5 19.5

```lane
stage: 19.5
lane: boundary_metric_crt_handoff geometry_crt_handoff large_metric_crt_handoff modular_count_handoff
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^(Combine|Assemble)', q) => distance_crt_sum(n2, n3, n4, n5, n6, n7, n8, n9, n11)
op: distance_crt_sum(n1, n2, n3, n4, n5, n6, n7, n8, n10)
```

```record
stage: 19.5
lane: geometry_crt_handoff
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-2: the question states A, writes the points with a space after the comma and names the sum AB²+(x mod M); the old question gave no A and asked for 'their sum modulo nothing (exact)'
tokens: 237
---
Assemble $AB^2$ from $A=(0, 0)$, $B=(10, 4)$ and the merged residue of $x\equiv 3$ (mod 5), $x\equiv 1$ (mod 3); report $AB^2+(x\bmod 15)$.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x % 5 = 3 ∧ x % 3 = 1 → dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[10, 4] ^ 2 + ((x % 15 : ℕ) : ℝ) = 129 := by
  intro x h1
  have h2 : x % 15 = 13 := by omega
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity), h2]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>129<|/A|><|endoftext|>
```

```record
stage: 19.5
lane: modular_count_handoff
seed: 2
source: beside
tool: lean
kind: value
note: §8 B-2: the question states A; the residues changed: the old draw x≡2 (mod 5), x≡2 (mod 4) gives x mod 20 = 2, a copy of the residue (§8 B-3)
tokens: 236
---
Combine the metric leaf $AB^2$ for $A=(0, 0)$, $B=(3, 4)$ with the CRT class of $x\equiv 2$ (mod 5), $x\equiv 1$ (mod 4); give $AB^2+(x\bmod 20)$.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x % 5 = 2 ∧ x % 4 = 1 → dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[3, 4] ^ 2 + ((x % 20 : ℕ) : ℝ) = 42 := by
  intro x h1
  have h2 : x % 20 = 17 := by omega
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity), h2]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>42<|/A|><|endoftext|>
```

```record
stage: 19.5
lane: large_metric_crt_handoff
seed: 5
source: beside
tool: lean
kind: value
note: §8 B-2: the question states A and writes B=(100, 99); the old question wrote B=(100,99), which reads as the one number 100,99
tokens: 249
---
Combine the metric leaf $AB^2$ for $A=(0, 0)$, $B=(100, 99)$ with the CRT class of $x\equiv 5$ (mod 7), $x\equiv 0$ (mod 4); give $AB^2+(x\bmod 28)$.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x % 7 = 5 ∧ x % 4 = 0 → dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[100, 99] ^ 2 + ((x % 28 : ℕ) : ℝ) = 19813 := by
  intro x h1
  have h2 : x % 28 = 12 := by omega
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity), h2]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>19,813<|/A|><|endoftext|>
```

```record
stage: 19.5
lane: boundary_metric_crt_handoff
seed: 9
source: beside
tool: lean
kind: value
note: §8 B-2: the question states A, writes B=(99, 100) and names the sum; the old question gave no A, wrote B=(99,100) and asked for 'their sum modulo nothing (exact)'
tokens: 246
---
Assemble $AB^2$ from $A=(0, 0)$, $B=(99, 100)$ and the merged residue of $x\equiv 0$ (mod 4), $x\equiv 2$ (mod 5); report $AB^2+(x\bmod 20)$.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x % 4 = 0 ∧ x % 5 = 2 → dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[99, 100] ^ 2 + ((x % 20 : ℕ) : ℝ) = 19813 := by
  intro x h1
  have h2 : x % 20 = 12 := by omega
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity), h2]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>19,813<|/A|><|endoftext|>
```

### 5.6 19.6

```lane
stage: 19.6
lane: domain_ledger_square_proof large_gap_square_proof square_nonnegative_proof
tool: lean
kind: value
type: int
hole-type: ℤ
op: search('^Prove', q) => square_gap_square(n4, n5)
op: search('^Certify', q) => square_gap_square(n2, n3)
op: search('^For', q) => square_gap_square(n1, n2)
op: square_gap_square(n5, n6)
```

```record
stage: 19.6
lane: domain_ledger_square_proof
seed: 5
source: sampler
tool: lean
kind: value
tokens: 93
---
Give the gap $(a-b)^2$ that proves $a^2+b^2\ge 2ab$ at $a=12$, $b=100$.
<|tool|>lean
import Mathlib
theorem t : ((12 : ℤ) - 100) ^ 2 = 7744 := by
  norm_num
<|/tool|>
<|A|>7,744<|/A|><|endoftext|>
```

```record
stage: 19.6
lane: large_gap_square_proof
seed: 7
source: sampler
tool: lean
kind: value
tokens: 94
---
Give the gap $(a-b)^2$ that proves $a^2+b^2\ge 2ab$ at $a=1,001$, $b=1,001$.
<|tool|>lean
import Mathlib
theorem t : ((1001 : ℤ) - 1001) ^ 2 = 0 := by
  norm_num
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 19.6
lane: square_nonnegative_proof
seed: 1
source: sampler
tool: lean
kind: value
tokens: 69
---
Certify the nonnegative square gap $(a-b)^2$ for positive $a=3$, $b=3$.
<|tool|>lean
import Mathlib
theorem t : ((3 : ℤ) - 3) ^ 2 = 0 := by
  norm_num
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

### 5.7 19.7

```lane
stage: 19.7
lane: mod3_residue_contradiction mod4_residue_contradiction mod8_residue_contradiction square_residue_contradiction_proof
tool: lean
kind: verdict
type: solvable assembled => label
type: contradiction assembled => label
op: search('^Using', q) => square_residue_assembled(v1, n3, n1)
op: square_residue_assembled(v1, n2, n3)
```

```record
stage: 19.7
lane: mod3_residue_contradiction
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 69
---
Using residues mod 3, determine whether $x^2\equiv 2$ is solvable.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ x : ZMod 3, x ^ 2 = 2 := by
  decide +kernel
<|/tool|>
<|A|>contradiction assembled<|/A|><|endoftext|>
```

```record
stage: 19.7
lane: mod4_residue_contradiction
seed: 5
source: sampler
tool: lean
kind: verdict
tokens: 79
---
Decide the solvability of $x^2\equiv 2\ (\mathrm{mod}\ 4)$: witness or contradiction.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ x : ZMod 4, x ^ 2 = 2 := by
  decide +kernel
<|/tool|>
<|A|>contradiction assembled<|/A|><|endoftext|>
```

```record
stage: 19.7
lane: mod8_residue_contradiction
seed: 9
source: sampler
tool: lean
kind: verdict
tokens: 82
---
Is $n^2\equiv 5\ (\mathrm{mod}\ 8)$ solvable? Give a witness $n$, or prove impossibility.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ n : ZMod 8, n ^ 2 = 5 := by
  decide +kernel
<|/tool|>
<|A|>contradiction assembled<|/A|><|endoftext|>
```

```record
stage: 19.7
lane: square_residue_contradiction_proof
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 66
---
Using residues mod 3, determine whether $x^2\equiv 0$ is solvable.
<|tool|>lean
import Mathlib
theorem t : ∃ x : ZMod 3, x ^ 2 = 0 := by
  decide +kernel
<|/tool|>
<|A|>solvable assembled<|/A|><|endoftext|>
```

### 5.8 19.8

```lane
stage: 19.8
lane: boundary_state_parity_invariant large_state_parity_invariant parity_invariant_proof small_state_parity_invariant
tool: lean
kind: verdict
type: reachable => label
type: unreachable => label
op: search('^Decide reachability', q) => even_step_reachability(n2, n1)
op: even_step_reachability(n1, n2)
```

```record
stage: 19.8
lane: small_state_parity_invariant
seed: 1
source: beside
tool: lean
kind: verdict
note: §8 B-4: the target changed from 6 to 7, so the verdict is reachable; every old draw answers unreachable
tokens: 95
---
Moves change a counter by even amounts. From 1, is 7 reachable? Decide from parity.
<|tool|>lean
import Mathlib
theorem t : Relation.ReflTransGen (fun n m : ℤ => Even (m - n)) 1 7 := by
  exact Relation.ReflTransGen.single ⟨3, by norm_num⟩
<|/tool|>
<|A|>reachable<|/A|><|endoftext|>
```

```record
stage: 19.8
lane: parity_invariant_proof
seed: 2
source: beside
tool: lean
kind: verdict
note: §8 B-4: the old question; the answer is the label alone (the old answer appended the parities, unreachable: 0≠1)
tokens: 185
---
Every step changes the value by an even amount. Starting at 2, is 3 attainable?
<|tool|>lean
import Mathlib
theorem t : ¬ Relation.ReflTransGen (fun n m : ℤ => Even (m - n)) 2 3 := by
  intro h1
  have h2 : ∀ n : ℤ, Relation.ReflTransGen (fun n m : ℤ => Even (m - n)) 2 n → n % 2 = 0 := by
    intro n h3
    induction h3 with
    | refl => norm_num
    | tail _ h4 h5 =>
      obtain ⟨k, h6⟩ := h4
      omega
  exact absurd (h2 3 h1) (by norm_num)
<|/tool|>
<|A|>unreachable<|/A|><|endoftext|>
```

```record
stage: 19.8
lane: large_state_parity_invariant
seed: 5
source: beside
tool: lean
kind: verdict
note: §8 B-4: the target changed from 200 to 201, so the verdict is reachable
tokens: 97
---
Decide reachability of 201 from 101 when all moves are even.
<|tool|>lean
import Mathlib
theorem t : Relation.ReflTransGen (fun n m : ℤ => Even (m - n)) 101 201 := by
  exact Relation.ReflTransGen.single ⟨50, by norm_num⟩
<|/tool|>
<|A|>reachable<|/A|><|endoftext|>
```

```record
stage: 19.8
lane: boundary_state_parity_invariant
seed: 9
source: beside
tool: lean
kind: verdict
note: §8 B-4: the old question; the answer is the label alone
tokens: 201
---
A token starts at 999; each move adds an even number. Can it reach 1,004?
<|tool|>lean
import Mathlib
theorem t : ¬ Relation.ReflTransGen (fun n m : ℤ => Even (m - n)) 999 1004 := by
  intro h1
  have h2 : ∀ n : ℤ, Relation.ReflTransGen (fun n m : ℤ => Even (m - n)) 999 n → n % 2 = 1 := by
    intro n h3
    induction h3 with
    | refl => norm_num
    | tail _ h4 h5 =>
      obtain ⟨k, h6⟩ := h4
      omega
  exact absurd (h2 1004 h1) (by norm_num)
<|/tool|>
<|A|>unreachable<|/A|><|endoftext|>
```

### 5.9 19.9

```lane
stage: 19.9
lane: acute_angle_cyclic_proof boundary_angle_cyclic_proof cyclic_angle_proof obtuse_angle_cyclic_proof
tool: lean
kind: value
type: int
hole-type: ℝ
op: cyclic_opposite_angle(n1)
degenerate: n[0] == 90
```

```record
stage: 19.9
lane: acute_angle_cyclic_proof
seed: 1
source: sampler
tool: lean
kind: value
tokens: 1049
---
In cyclic $ABCD$, $\angle A=20°$; determine the opposite angle $\angle C$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 20 * π / 180) : ∠ B C D = 160 * π / 180 := by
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
<|A|>160<|/A|><|endoftext|>
```

```record
stage: 19.9
lane: boundary_angle_cyclic_proof
seed: 9
source: sampler
tool: lean
kind: value
tokens: 1049
---
In cyclic $ABCD$, $\angle A=155°$; determine the opposite angle $\angle C$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 155 * π / 180) : ∠ B C D = 25 * π / 180 := by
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
<|A|>25<|/A|><|endoftext|>
```

```record
stage: 19.9
lane: cyclic_angle_proof
seed: 2
source: sampler
tool: lean
kind: value
tokens: 1046
---
$ABCD$ is cyclic with $\angle A=20°$. Find $\angle C$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 20 * π / 180) : ∠ B C D = 160 * π / 180 := by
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
<|A|>160<|/A|><|endoftext|>
```

```record
stage: 19.9
lane: obtuse_angle_cyclic_proof
seed: 5
source: sampler
tool: lean
kind: value
tokens: 1049
---
In cyclic $ABCD$, $\angle A=150°$; determine the opposite angle $\angle C$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 150 * π / 180) : ∠ B C D = 30 * π / 180 := by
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
<|A|>30<|/A|><|endoftext|>
```

### 5.10 19.10

```lane
stage: 19.10
lane: core edge
tool: lean
kind: value
type: int
hole-type: ℤ
op: affine_value_data(n1, n2, n3)
exclude: search('once the leaf legality is explicit|from the certified leaf ledger|Record the final assembly move for|Use the compact certificate for|Complete the target proof state for', q)
```

```record
stage: 19.10
lane: core
seed: 1
source: sampler
tool: lean
kind: value
tokens: 110
---
Verify the declared dependencies (f(x)=74x+10; target=75), then assemble the checked affine leaf.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 74 * x + 10) : f 75 = 5560 := by
  norm_num [h1]
<|/tool|>
<|A|>5,560<|/A|><|endoftext|>
```

```record
stage: 19.10
lane: edge
seed: 5
source: sampler
tool: lean
kind: value
tokens: 126
---
Multi-Lemma Algebra Assembly: assemble the checked affine leaf. Data: f(x)=100x+10,000; target=101.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 100 * x + 10000) : f 101 = 20100 := by
  norm_num [h1]
<|/tool|>
<|A|>20,100<|/A|><|endoftext|>
```

### 5.11 19.14

```lane
stage: 19.14
lane: core edge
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
stage: 19.14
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
stage: 19.14
lane: edge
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

### 5.12 19.17

```lane
stage: 19.17
lane: core dependency domain edge repair witness
tool: lean
kind: value
type: int
hole-type: ℝ
op: triangle_area2(n1, n2, n3, n4, n5, n6)
```

```record
stage: 19.17
lane: edge
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-5: the points have a space after the comma and area2 is defined; the old question gave area2 no definition
tokens: 240
---
Complete the precondition repair for the cyclic angle target on A=(0, 0), B=(100, 0), C=(0, 10); give area2=|det(B−A, C−A)|.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : B = !₂[100, 0]) (h3 : C = !₂[0, 10]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = 1000 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
  subst h1 h2 h3
  norm_num
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

```record
stage: 19.17
lane: core
seed: 2
source: beside
tool: lean
kind: value
note: §8 B-5: area2 is defined and the points have a space after the comma
tokens: 231
---
Patch the proof state so the theorem is legal for A=(0, 0), B=(6, 0), C=(0, 3); report the area2=|det(B−A, C−A)| witness.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : B = !₂[6, 0]) (h3 : C = !₂[0, 3]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = 18 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
  subst h1 h2 h3
  norm_num
<|/tool|>
<|A|>18<|/A|><|endoftext|>
```

```record
stage: 19.17
lane: witness
seed: 5
source: beside
tool: lean
kind: value
note: §8 B-5: C changed from (0,1) to (0, 4): with a coordinate 1 the area2 copies the other coordinate (the old answer 9 copied B=(9,0))
tokens: 229
---
Complete the precondition repair for the cyclic angle target on A=(0, 0), B=(9, 0), C=(0, 4); give area2=|det(B−A, C−A)|.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : B = !₂[9, 0]) (h3 : C = !₂[0, 4]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = 36 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
  subst h1 h2 h3
  norm_num
<|/tool|>
<|A|>36<|/A|><|endoftext|>
```

```record
stage: 19.17
lane: domain
seed: 13
source: beside
tool: lean
kind: value
note: §8 B-5: the question states A; the old question gave only B and C
tokens: 230
---
Repair the missing nondegeneracy precondition for A=(0, 0), B=(4, 0), C=(0, 3) and give area2=|det(B−A, C−A)|.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : B = !₂[4, 0]) (h3 : C = !₂[0, 3]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = 12 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
  subst h1 h2 h3
  norm_num
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```record
stage: 19.17
lane: dependency
seed: 9
source: beside
tool: lean
kind: value
note: §8 B-5: the lane name is not in the question; the old question printed 'the lane=dependency repair path'
tokens: 224
---
Audit the repair path for A=(0, 0), B=(5, 0), C=(0, 3); report area2=|det(B−A, C−A)|.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : B = !₂[5, 0]) (h3 : C = !₂[0, 3]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = 15 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
  subst h1 h2 h3
  norm_num
<|/tool|>
<|A|>15<|/A|><|endoftext|>
```

```record
stage: 19.17
lane: repair
seed: 19
source: beside
tool: lean
kind: value
note: §8 B-5: the question states A; the old question gave only B and C
tokens: 230
---
Repair the missing nondegeneracy precondition for A=(0, 0), B=(2, 0), C=(0, 9) and give area2=|det(B−A, C−A)|.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : B = !₂[2, 0]) (h3 : C = !₂[0, 9]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = 18 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
  subst h1 h2 h3
  norm_num
<|/tool|>
<|A|>18<|/A|><|endoftext|>
```

### 5.13 19.18

```lane
stage: 19.18
lane: core edge
tool: lean
kind: value
type: int
hole-type: ℤ
op: affine_value_data(n1, n2, n3)
exclude: search('once the leaf legality is explicit|from the certified leaf ledger|Record the final assembly move for|Use the compact certificate for|Complete the target proof state for', q)
```

```record
stage: 19.18
lane: core
seed: 1
source: sampler
tool: lean
kind: value
tokens: 126
---
Confirm the validator leaf (f(x)=5,179x+517; target=220), then assemble the checked large arithmetic leaf.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 5179 * x + 517) : f 220 = 1139897 := by
  norm_num [h1]
<|/tool|>
<|A|>1,139,897<|/A|><|endoftext|>
```

```record
stage: 19.18
lane: edge
seed: 7
source: sampler
tool: lean
kind: value
tokens: 129
---
Complete Long High-SNR Numeric Trace by assemble the checked large arithmetic leaf. Data: f(x)=100,000x+0; target=99.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 100000 * x + 0) : f 99 = 9900000 := by
  norm_num [h1]
<|/tool|>
<|A|>9,900,000<|/A|><|endoftext|>
```

## 6. Contract check

- The question fixes the trace shape: each template maps to one op line (a
  predicate on the question's wording), and the op writes one statement form
  and one proof form for it. No op reads the answer to pick a form.
- The answer is not copyable in a record lane. A draw whose answer is a
  stated number by an identity is dropped by a `degenerate:` predicate:
  `1x + 0` or `+ 0` at the point 1 (19.1, §8 B-6), equal CRT residues in
  19.2, where the question also states M (§8 B-3), B = (1, 0) (19.3), n = 2
  (19.4, §8 B-7), ∠A = 90° (19.9, §8 B-8).
- After them, 10 of the 3,357 admitted rows have an answer equal to a number
  the question states (signs kept, commas folded): 2 in 19.3, 8 in 19.6. I
  read them per template and number position
  (`ignored/spec03/w-p19/tools/leakpos.py`): no position equals the answer in
  more than 3 of a template's rows (13%, 19.6 `domain_ledger_square_proof`,
  `a=4, b=2` gives (a − b)² = 4 = a). They are small-number coincidences, not
  copies.
- Lanes with a high modal share or few instances: the 19.7 lanes answer one of
  two labels (49-61% modal), and `mod3_residue_contradiction` and
  `mod4_residue_contradiction` have 3 and 4 distinct (m, t) instances (§8
  B-9); 19.9 `boundary_angle_cyclic_proof` has 8 instances; 19.4
  `boundary_set_subset_assembly` has 8 distinct answers (n ∈ {3, 4, 5, 97, …,
  101}).
- Two partial copies stay (§10): the 19.2 answer `R mod M` writes the M the
  question states (`x \bmod 36`), so the M hole is a copy and R is computed;
  and a 19.14 draw with equal residues (`x==3 mod 8, x==3 mod 12`, 60/209 and
  42/191 draws) has R equal to the stated residue while M (the lcm) is
  computed. A `degenerate:` line drops a draw only when the whole answer is a
  copy.

## 7. Phrase classes

None: the question is the draw's question (STYLE v2.8 §2.1, R-10).

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | 19.3, 19.5, 19.17: write a point with a space after the comma, `B=(101, 999)` | `B=(101,999)` reads as the one number 101,999; 71/97 draws of 19.3 `large_offset_distance_assembly`, and 5/100, 19/94, 34/109 of the other 19.3 lanes, which their lane block excludes | yes (19.3 `large_offset_distance_assembly`) |
| B-2 | 19.5: state A=(0, 0) in every template, write points as in B-1, and ask AB²+(x mod M) by name | A is not stated in 46/94, 52/100, 57/97, 54/109 draws; one template asks for "their sum modulo nothing (exact)"; with B-1, 68/94, 62/100, 81/97, 69/109 draws are unreadable | yes |
| B-3 | 19.2, 19.5, 19.14: draw two different residues | the class's residue then copies the stated residue: 19.2 4/109, 2/97, 17/94, 8/100; 19.5 7/94, 7/100, 8/97, 16/109; 19.14 60/209, 42/191 | no |
| B-4 | 19.8: draw a reachable target (target − start even) in about half the draws, always target > start, and answer the label alone (`reachable`, `unreachable`) | target − start is odd and the answer `unreachable: 1≠0` in 400/400 draws | yes |
| B-5 | 19.17: state A=(0, 0) in every template, write points as in B-1, define area2=\|det(B−A, C−A)\|, do not print the lane name, draw coordinates ≥ 2 | A is not stated in 4 of 8 templates (43/79, 33/66, 37/65, 31/70, 30/47, 35/73 draws); `lane=core` is printed in 29/79 … 23/47; a coordinate 1 in 16/79, 13/66, 11/65, 10/47, 20/73 (area2 then copies the other coordinate); the existing sibling 24.16 (`proof-machinery-siblings.md`) already has this form | yes |
| B-6 | 19.1: do not draw f(x) = 1x + 0, or + 0 with the point 1 | 1/109, 1/100, 1/94, 1/97 draws; f(k) then copies k or the slope | no |
| B-7 | 19.4: draw n ≥ 3 | n = 2 in 12/94, 0/97, 5/100, 3/109 draws; the count 2 copies n | no |
| B-8 | 19.9: never draw ∠A = 90° | 2/109 draws of `cyclic_angle_proof`; ∠C = 90° copies it | no |
| B-9 | 19.7: draw more moduli in `mod3_residue_contradiction` and `mod4_residue_contradiction` | the two lanes have 3 and 4 distinct instances (m, t); 400 rows of 7 bodies are memorizable (D-83) | no |
| B-10 | 19.10: draw the target apart from the slope | target = slope + 1 in 209/209 `core` and 172/191 `edge` draws | no |
| B-11 | 19.10, 19.14, 19.18: name the computation in every frame, and drop the five frames that name no operation (`Complete the target proof state for …`, `Close … once the leaf legality is explicit`, `Finish … from the certified leaf ledger`, `Record the final assembly move for …`, `Use the compact certificate for … to finish`); in 19.10 and 19.18 say that the target is the point where f is evaluated ("give f(75)") | the five frames are 77/209, 63/191 (19.10), 72/209, 68/191 (19.14), 77/209, 70/191 (19.18) draws, which the lane blocks exclude; the other frames say "assemble the checked affine leaf" with `target=75`, and the answer is f(75) in 400/400 draws of each stage | no |
| B-12 | 19.11: define the gap ((a − b)²); 19.12: state f and ask its values; 19.13: name ∠C; 19.15: ask a computed value, not the residue range; 19.16: name AB² and use or drop the constant CRT pair | the `none` rows of §1 (0/400 name the target in 19.11, 19.13, 19.16; 400/400 copies in 19.12, 19.15) | no (`none` lanes) |

## 9. Conventions

- Over 512 trained tokens: the cyclic-angle records (19.9), as 17.2
  `synthetic_cyclic` and 18.9. Mathlib's one inscribed-angle theorem is
  oriented, and the unoriented ∠C needs its sign bookkeeping.
- The 19.4 counts for n up to 101 are exact naturals (2¹⁰⁰ has 31 digits);
  the DSL writes them with thousands commas, which type `int` folds.
- 19.7 writes the statement with the question's letter, `∃ n : ZMod 3, n ^ 2 = 1`
  when the question writes `n^2`.

## 10. Open questions for the maintainer

- Partial copies in a CRT answer `R mod M`. 19.2 states M (`give x \bmod 36`),
  so the M hole copies it; 19.14 draws equal residues in 60/209 and 42/191
  draws, so the R hole copies the residue. The lane reads both as holes
  (`read: $0 mod $1 => ($0, $1)`), so the answer weight also lands on the
  copied part. A `read:` line cannot drop a capture (L88), and one `read:`
  line per modulus (17.5) does not scale to the moduli of 19.2 (up to 9,900).
  This file admits both and drops a draw only when the whole answer is a copy
  (19.2 with equal residues). Accept the partial copies, or rule that a CRT
  answer drops the part the question states?

## 11. Not verified

- Lint: `lint_records.py` with Lean on this file gives SUMMARY PASS, 0
  violations (2026-10-08, log `ignored/spec03/w-p19/logs/b-lint.log`).
- Lean: `leanprover/lean4:v4.31.0` with the pinned Mathlib on the 3070. The
  admission run of band 19 (seeds 1-400) kernel-checked every distinct
  admitted body with its `u` and `ht` (1,543 bodies in 39 batches, 0 failed).
  The lint run checked every record of §5 with Lean, the beside records
  included. Seeds past 400 were not drawn.
- The beside records' questions are designs. No sibling generator exists for
  19.3 `large_offset_distance_assembly`, 19.5, 19.8 or 19.17 (24.16 has the
  19.17 form but other instances).
- The 19.4 element-1 statement assumes the set the question names holds the
  element 1 (`1 ∈ S`); the question says "an 11-element set" and "element
  1", which I read as a set of numbers that contains 1. The marked-element
  templates use an abstract type and need no such reading.
- 19.10 and 19.18 read `target=k` as "evaluate f at k". The DSL answer is
  f(k) in every draw, so the reading agrees with the generator, but the
  question does not say it (§8 B-11).
- No question was checked against its DSL trace beyond the answer: each op
  computes the value or the verdict from the question and refuses a
  disagreeing DSL answer, and the admission run has 0 `value_disagrees` and 0
  `verdict_disagrees` rejects.
