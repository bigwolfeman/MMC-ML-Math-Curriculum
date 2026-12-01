# Trace family: `proof_machinery` (bands 24-27)

Status: migrated to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, W-PM, after `migrate_v22.py`). Every record below passes `lint_records.py` with Lean, and every L86 probe checks. The file does not print `SUMMARY PASS`: 10 lanes fail L66 (an `exclude:` rejects more than half of the draws and no maintainer ruling names the lane, REVIEW-2 M-14). The 26.1/26.7 thousands-group gap is closed (§9 F-18).

Lean op lanes (Spec 03 T-606, S3-LQ and W-VD, 2026-10-01): the value and claim lane blocks below with sampler records state `op:` lines (`tool_records/ops/lean.py`), and so does every verdict lane block with sampler records (W-VD: `tool_records/ops/lean_proof.py`). 26.1 and 26.7 (W-L2, maintainer ruling dN, 2026-10-05) read their set as one structure reference `d1` (`least_of_set`, `greatest_of_set`; `lean.structure_terms` reads the 4 to 7 elements the question lists, in its order), so the claimed `y0` of a 26.7 question is never read as an element; each op refuses a guess that is not the set's extremum. The `beside` value and claim lanes keep their templates (no record of them is trained), except 24.1 and 24.3, whose blocks are their siblings' form (24.17, 24.18): they use the siblings' ops, so they follow F-1 (W-F1, maintainer ruling 2026-10-05: the statement states the evaluated target, `121 ∣ n ^ 2`, and no `have` parks the value). A verdict op lane declares its labels `type: <label> => label`; its op decides the label from the question's numbers and refuses a draw whose answer names another one. For every admitted draw of seeds 1-400 the body, the theorems checked beside `t` and the answer marks are the template lane's. Two template binds read a number from the wrong place and agree with the question only because of the draws: 25.6 read the moduli of the `\gcd(a,b)` surface from the gcd's arguments, and 27.14 bound q's second coordinate to p's (every line of seeds 1-400 was horizontal); each op reads its own number. D-72 (W-F1, maintainer go-ahead 2026-10-05, R1 lifted for these generators only): 27.14 now draws lines in 16 directions, and the 27.2 `on_line`/`between` and 27.3 `perpendicular`/`parallel` questions name both relations they decide between (the old titles named none, a hidden choice); the coordinates still decide the label. The `beside` lanes 27.2 `on_circle`, `foot` and `midpoint` use the 27.16 ops (their binds read `#5=s3` and `#4=q2`, which their beside records satisfy only because the numbers coincide there); the `beside` verdict lane 26.13 keeps its template (no record of it is trained, and its verdict is constant, §8 B-22). A proof quoted in the prose below describes the template the op lane replaced. Lint after the verdict migration (W-VD, 2026-10-02, HEAD 4a5ff38 plus W-LA's verdict routing; these five files with the four band-15 files): SUMMARY PASS (v2 rules), admissible records 326 (lean 269/269), controls 24/24, violations 0.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Pilot author: Design-10-proof-machinery (2026-09-25). Standardized by: Std-24 (v1, 2026-09-26), G6 (v2, 2026-09-26), W2D (v2.1, 2026-09-26). Measured at `3aecfb7` (v2) and `40499c6` (v2.1, working tree), SmolLM2-135M tokenizer. Lean `v4.31.0` with Mathlib on the 3070 through `scripts/trace_design/lean_check.sh`.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record,
program and proof in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`; a file is
done only when that command prints `SUMMARY PASS`.

**Result.** The module is five generator files with 57 substages and 71 lanes
(seeds 1-400). 43 lanes have sampler records under 39 lane blocks (§5): 14
lanes of kind `claim`, 15 `value`, 13 `verdict`, and 25.6, whose block holds
a value outcome and the label `no solution` (`value verdict`). Four template
groups (25.13, 26.9, 27.2 `on_line`/`between`, 27.3
`perpendicular`/`parallel`) share one verdict block each (STYLE §5.3, L53). 13 lanes are `beside` (14 design
records): no question template of the old lane admits a record, and §8 states
what the corrected sibling must do. 15 lanes have no tool variant (§2). 19
record lanes drop part of their draws at admission, by template (`exclude:`) or by instance
(`degenerate:`), and each coverage note names the predicate and its §8 row.
Every value lane carries a real uniqueness proof `u`, every verdict lane
whose labels are not `P` / `¬ P` carries a refutation for each other label,
and every claim lane whose signature carries a hypothesis carries a `witness:`
that the hypothesis is satisfiable (24.1, 24.3, 24.5, 24.13); the linter
kernel-checks all of them beside every record. No record exceeds 512
tokens. The largest is 27.15 seed 173 (437 tokens; the v1 file reported 492 for the same seed).

The pilot covered 15 substages (the file `proof_machinery.py`). This version
covers the whole module fragment `generators/proof_machinery`, which also
matches `proof_machinery_atoms_refute.py`, `proof_machinery_b3a.py`,
`proof_machinery_b3b.py` and `proof_machinery_descent_geo.py`.

## 1. Substages covered

Each substage is one generator. Lanes are the `problem_type` values seen in
seeds 1-400. The answer column is the seed-1 DSL answer of the first lane.

| id | generator | file | lanes | seed-1 answer |
|---|---|---|---|---|
| 24.1 | `atoms_normalize_24_1` | `proof_machinery.py` | `core` | `n^2 mod 121==0` |
| 24.2 | `atoms_claim_extraction_24_2` | `proof_machinery.py` | `core` | `1480>=456` |
| 24.3 | `atoms_dependency_edges_24_3` | `proof_machinery.py` | `core` | `n^2=121*m^2` |
| 24.4 | `atoms_rewrite_chain_24_4` | `proof_machinery_atoms_refute.py` | `core` | `4*11*a*b` |
| 24.5 | `atoms_goal_stack_24_5` | `proof_machinery_atoms_refute.py` | `core` | `n^2>=121, n^3>=1331` |
| 24.6 | `atoms_disjunction_cases_24_6` | `proof_machinery.py` | `core` | `n^3 mod 9 in {0,1,8}` |
| 24.7 | `atoms_forall_intro_24_7` | `proof_machinery_atoms_refute.py` | `core` | `n^4=(n^2)^2>=0` |
| 24.8 | `atoms_exists_witness_24_8` | `proof_machinery_atoms_refute.py` | `core` | `1520` |
| 24.9 | `atoms_contradiction_intro_24_9` | `proof_machinery_atoms_refute.py` | `core` | `n^2 mod 121!=0` |
| 24.10 | `atoms_unfold_fold_24_10` | `proof_machinery_atoms_refute.py` | `core` | `3+4+x+4` |
| 24.11 | `atoms_lemma_precondition_24_11` | `proof_machinery.py` | `core` | `346>=330` |
| 24.12 | `atoms_precondition_repair_24_12` | `proof_machinery.py` | `core` | `area2=20` |
| 24.13 | `atoms_suffices_backward_24_13` | `proof_machinery_atoms_refute.py` | `core` | `n=11*m` |
| 24.14 | `atoms_micro_assembly_24_14` | `proof_machinery.py` | `core` | `6 | (n+2)(n+3)(n+4)` |
| 24.15 | `atoms_lean_normal_24_15` | `proof_machinery_b3a.py` | `core` | `16*x==-9` |
| 25.1 | `refute_proof_negation_25_1` | `proof_machinery_b3a.py` | `core` | `n^2+1!=0 mod 11` |
| 25.2 | `refute_ex_falso_25_2` | `proof_machinery_b3a.py` | `core` | `(H3,H4): n mod 12==1` |
| 25.3 | `refute_classical_raa_25_3` | `proof_machinery.py` | `core` | `x^2!=2 mod 3` |
| 25.4 | `refute_quantifier_nnf_25_4` | `proof_machinery_b3a.py` | `core` | `exists n:Int, n^2<38` |
| 25.5 | `refute_witness_25_5` | `proof_machinery_atoms_refute.py` | `core` | `refuted by n=38` |
| 25.6 | `refute_incompatible_congruences_25_6` | `proof_machinery_b3a.py` | `core` | `no solution` |
| 25.7 | `refute_parity_contradiction_25_7` | `proof_machinery_b3a.py` | `core` | `2 | n(n+3)` |
| 25.8 | `refute_qr_25_8` | `proof_machinery.py` | `core` | `x^2!=3 mod 4` |
| 25.9 | `refute_qr_mod89_25_9` | `proof_machinery_b3a.py` | `core` | `x^2!=5 mod 8` |
| 25.10 | `refute_pigeonhole_25_10` | `proof_machinery_b3a.py` | `some_box_at_least` | `1` |
| 25.11 | `refute_min_counterexample_25_11` | `proof_machinery.py` | `core` | `11 | 44` |
| 25.12 | `refute_extremal_vieta_25_12` | `proof_machinery_atoms_refute.py` | `second_root_descent` | `30` |
| 25.13 | `refute_coprime_descent_25_13` | `proof_machinery.py` | `coprime_descent`, `square_multiplier_reject` | `∄ ℤ⁺ solution` |
| 25.14 | `refute_euclid_witness_25_14` | `proof_machinery_atoms_refute.py` | `core` | `463` |
| 25.15 | `refute_mixed_multi_hypothesis_25_15` | `proof_machinery_b3a.py` | `core` | `x^2!=2 mod 3, 2|x(x+3)` |
| 26.1 | `descent_least_26_1` | `proof_machinery_descent_geo.py` | `core` | `-30` |
| 26.2 | `descent_weak_induction_26_2` | `proof_machinery_descent_geo.py` | `core` | `S(n)=2*n+2*n*(n-1)/2` |
| 26.3 | `descent_strong_induction_26_3` | `proof_machinery_descent_geo.py` | `core` | `S(n)=2*n^2` |
| 26.4 | `descent_structural_induction_26_4` | `proof_machinery_b3a.py` | `core` | `cover(ternary_string)={empty}∪{append0,append1,append2}` |
| 26.5 | `descent_monovariant_26_5` | `proof_machinery.py` | `core` | `terminates in 7 moves` |
| 26.6 | `descent_invariant_26_6` | `proof_machinery_descent_geo.py` | `core` | `phi_end=-2` |
| 26.7 | `descent_extremal_26_7` | `proof_machinery_descent_geo.py` | `core` | `max(S)=195` |
| 26.8 | `descent_minimal_counterexample_26_8` | `proof_machinery_descent_geo.py` | `core` | `3 | 30` |
| 26.9 | `descent_even_26_9` | `proof_machinery.py` | `even_descent`, `square_multiplier_reject` | `∄ ℤ⁺ solution` |
| 26.10 | `descent_fermat_worked_26_10` | `proof_machinery_descent_geo.py` | `coprime_descent`, `zero_measure_reject`, `square_multiplier_reject` | `∄ ℤ⁺ solution` |
| 26.11 | `descent_vieta_formulas_26_11` | `proof_machinery_descent_geo.py` | `integral_root_gate` | `6 and 38` |
| 26.12 | `descent_vieta_jump_flip_26_12` | `proof_machinery_descent_geo.py` | `core` | `(6,0) with measure 222->6` |
| 26.13 | `descent_vieta_jump_extremal_26_13` | `proof_machinery_descent_geo.py` | `core` | `(7770,216) is not minimal` |
| 26.14 | `descent_composite_capstone_26_14` | `proof_machinery_descent_geo.py` | `core` | `54->2` |
| 27.1 | `geo_declaration_27_1` | `proof_machinery_b3b.py` | `core` | `nondeg: A∉line(BC) ∧ B≠C ∧ D∈circle(O,r²)` |
| 27.2 | `geo_incidence_27_2` | `proof_machinery_b3b.py` | `on_circle`, `on_line`, `foot`, `midpoint`, `between` | `on_circle(P,O)` |
| 27.3 | `geo_parallel_perp_27_3` | `proof_machinery_b3b.py` | `perpendicular`, `angle_invariance`, `parallel` | `u⟂v` |
| 27.4 | `geo_directed_angle_27_4` | `proof_machinery.py` | `core` | `129` |
| 27.5 | `geo_concyclic_27_5` | `proof_machinery_descent_geo.py` | `core` | `concyclic(A,B,C,D)` |
| 27.6 | `geo_cyclic_char_27_6` | `proof_machinery_b3b.py` | `core` | `not_cyclic(ABCD)` |
| 27.7 | `geo_congruence_similarity_27_7` | `proof_machinery_b3b.py` | `similar_reflect`, `similar_direct`, `congruent_direct`, `congruent_reflect` | `sim(ABC,A2B2C2,refl)` |
| 27.8 | `geo_power_of_point_27_8` | `proof_machinery.py` | `core` | `80` |
| 27.9 | `geo_length_relations_27_9` | `proof_machinery_b3b.py` | `ptolemy`, `stewart` | `AC·BD=AB·CD+BC·DA` |
| 27.10 | `geo_ceva_menelaus_27_10` | `proof_machinery_descent_geo.py` | `core` | `signed ratio product = -1` |
| 27.13 | `geo_cross_ratio_27_13` | `proof_machinery_descent_geo.py` | `core` | `(t1,t2;t3,t4)=-7/65` |
| 27.14 | `geo_tangent_27_14` | `proof_machinery_descent_geo.py` | `core` | `tangent` |
| 27.15 | `geo_full_configuration_27_15` | `proof_machinery_b3b.py` | `core` | `cyclic(ABCD) ∧ ¬tangent(A,⊙O)` |

No substage of the module goes to another family. The sibling modules of bands
24-27 are other families.

Coverage (every lane of the module over seeds 1-400). In a note, "claim-echo"
means the answer restates the claim the question states (§6); "T3" names the
third question template of the lane in the generator's list order;
"excluded" names an `exclude:` predicate and "degenerate" a `degenerate:`
predicate of the lane block (STYLE §6.4). "Arithmetic shadow" means the
statement is the computed quantity the DSL checks, not the named geometric or
descent fact (STYLE A.2).

```coverage
module: generators/proof_machinery
stage | lane | tool | status | note
24.1 | core | lean | beside | half drop (maintainer ruling 2026-09-27): the templates T2/T4/T5/T7 forbid the proof the tool channel gives, and the kept four print k², so their answer copies the question (B-28), 215/400 dropped (§8 B-1); the corrected sibling is 24.17 in core-wide-siblings.md, and this lane emits no tool record
24.2 | core | lean | beside | half drop (maintainer ruling 2026-09-27): the templates T1/T2/T3/T5/T6/T8 forbid the proof or name no claim to prove, 307/400 dropped (§8 B-1); the corrected sibling is 24.22 in halfdrop-siblings-hd-b.md, and this lane emits no tool record
24.3 | core | lean | beside | half drop (maintainer ruling 2026-09-27): the templates T2-T8 do not state the hypothesis k∣n, and the kept T1 prints k² (B-28), 351/400 dropped (§8 B-2); the corrected sibling is 24.18 in core-wide-siblings.md, and this lane emits no tool record
24.4 | core | lean | record | the hole is the coefficient 4 * k, written as the question's k times the constant 4
24.5 | core | lean | record | excluded: T4, which does not state the two bounds (§8 B-2)
24.6 | core | lean | record | claim-echo: the answer restates the question's claim
24.7 | core | lean | record | every template states the domain ℤ and the answer is the derived square form v^e=(v^(e/2))^2>=0, not the claim (generator 2026-11-06, W-DSLB; B-2 met)
24.8 | core | lean | beside | half drop (maintainer ruling 2026-09-27): seven of eight templates do not fix the witness, and every n ≡ 0, −1 (mod k) works, so the question does not fix the trace; the kept T2 always uses n = k, 344/400 dropped (§8 B-10); the corrected sibling is 24.23 in halfdrop-siblings-hd-b.md, and this lane emits no tool record
24.9 | core | lean | none | the answer is the negated target n^2 mod k²!=0, a false statement under the question's own hypothesis; T1 prints it and T2-T8 state no claim, so no statement pins it (§6.2, §8 B-11)
24.10 | core | lean | record | excluded: T4/T8, which do not state the body n+k (§8 B-2)
24.11 | core | lean | record |
24.12 | core | lean | beside | §8 B-3: the question never states A=(0,0)
24.13 | core | lean | beside | §8 B-4: no template states the hypothesis k∣n
24.14 | core | lean | record | claim-echo: the answer restates the question's claim
24.15 | core | lean | beside | half drop (maintainer ruling 2026-09-27): the templates T2/T3/T4 do not define the normal form, 316/400 dropped (§8 B-2); the corrected sibling is 24.24 in halfdrop-siblings-hd-b.md, and this lane emits no tool record
25.1 | core | lean | record | claim-echo
25.2 | core | lean | none | the question lists 3-5 hypotheses in any order with per-draw variable names: 281 signature shapes in 400 draws, and the answer is the position of the clashing pair, so no lane template states it (§8 B-33)
25.3 | core | lean | record | claim-echo
25.4 | core | lean | none | the answer is a proposition in negation-normal form; the question's proposition is closed, so `raw ↔ P` proves for every P with the same truth value and nothing pins the spelling (§6.2, §8 B-26)
25.5 | core | lean | beside | §8 B-5: no template fixes which witness to give
25.6 | core | lean | record | one `value verdict` block: a solvable system is a T-CRT value, an incompatible one the label `no solution` (193/400 draws); both outcomes are admitted
25.7 | core | lean | record | claim-echo
25.8 | core | lean | record | claim-echo
25.9 | core | lean | record | claim-echo
25.10 | some_box_at_least | lean | record |
25.11 | core | lean | none | the answer (a divides m) is copied: every template prints m=a*b or names the witness a (§6.2, §8 B-12)
25.12 | second_root_descent | lean | beside | half drop, maintainer ruling 2026-09-27 (REVIEW-2 M-14): 210/400 draws came from T3/T5/T7/T8, which do not state the equation (a^2+b^2)/(ab+1)=k, and the lane had 8 instances; the corrected sibling is 25.21 in halfdrop-siblings-hd-a.md (§8 B-2)
25.13 | coprime_descent | lean | record | excluded: T7/T8, which do not state positivity and coprimality (§8 B-2); one verdict block with square_multiplier_reject (template group)
25.13 | square_multiplier_reject | lean | record | excluded: T7/T8, which do not state positivity and coprimality (§8 B-2); one verdict block with coprime_descent (template group)
25.14 | core | lean | beside | half drop, maintainer ruling 2026-09-27 (REVIEW-2 M-14): 303/400 draws came from T1/T2/T3, which print N, the answer; the corrected sibling is 25.22 in halfdrop-siblings-hd-a.md (§8 B-12)
25.15 | core | lean | record | claim-echo
26.1 | core | lean | record |
26.2 | core | lean | beside | half drop (maintainer ruling 2026-09-27): the templates T2/T3/T5-T8 do not say what S sums, and the kept T1/T4 print the closed form, so the answer is a copy, 302/400 dropped (§8 B-2); the corrected sibling is 26.19 in halfdrop-siblings-hd-b.md, and this lane emits no tool record
26.3 | core | lean | beside | half drop (maintainer ruling 2026-09-27): all templates but T2/T8 do not say what S sums, and the kept two print the closed form, 287/400 dropped (§8 B-2); the corrected sibling is 26.17 in core-wide-siblings.md, and this lane emits no tool record
26.4 | core | lean | none | the answer (the constructor cover of the named structure) is fixed by the structure word in the question (§6.2)
26.5 | core | lean | beside | half drop (maintainer ruling 2026-09-27): the templates T2/T4-T8 leave lpd undefined or do not state the process, 309/400 dropped (§8 B-2); the corrected sibling is 26.20 in halfdrop-siblings-hd-b.md, and this lane emits no tool record
26.6 | core | lean | none | the answer phi_end=−k is −(removed cells), copied from the question; the board and the colour sign are not stated (§6.2, §8 B-13)
26.7 | core | lean | record | excluded: T2/T7/T8, which print z (§8 B-12)
26.8 | core | lean | none | the answer (a divides m) is copied from m=a*b in every template (§6.2, §8 B-12)
26.9 | even_descent | lean | record | excluded: T5, which does not state positivity (§8 B-2); D-1 random descent depth does not reach the record (C-11); one verdict block with square_multiplier_reject (template group)
26.9 | square_multiplier_reject | lean | record | excluded: T5, which does not state positivity (§8 B-2); one verdict block with even_descent (template group)
26.10 | coprime_descent | lean | beside | §8 B-6: each lane has its own template bank, so the wording names the verdict
26.10 | zero_measure_reject | lean | beside | §8 B-6: each lane has its own template bank, so the wording names the verdict
26.10 | square_multiplier_reject | lean | beside | §8 B-6: each lane has its own template bank, so the wording names the verdict
26.11 | integral_root_gate | lean | beside | §8 B-7: every template states the roots or asks for a sum and product it states
26.12 | core | lean | beside | §8 B-8: the measure is not named and the pair order is a hidden choice
26.13 | core | lean | beside | §8 B-22: constant verdict (not minimal) in every draw; a sibling that mixes verdicts under one template pins both outcomes by a bounded search, so the constant-lane test gives beside
26.14 | core | lean | beside | §8 B-9: every template states the smallest prime factor
27.1 | core | lean | record | verdict: three labels, each stated as the full three-check classification (determinant, B≠C, D on the declared circle), refuted pairwise; arithmetic shadow: collinearity is the determinant of the DSL
27.2 | on_circle | lean | beside | §8 B-30: the label is fixed by the point names (O, r², P); the sibling asks whether P is on the circle, both verdicts statable (NONE-LANES-1); own template, not in the on_line/between group
27.2 | on_line | lean | record | one verdict block with between (template group), labels refuted pairwise; arithmetic shadow: the cross and dot products of the DSL
27.2 | foot | lean | beside | §8 B-31: the label is fixed by the point names (A, B, Q, F); the sibling asks whether F is the foot, both verdicts statable (NONE-LANES-1); own template
27.2 | midpoint | lean | beside | §8 B-32: the label is fixed by the point name M; the sibling asks whether M is the midpoint, both verdicts statable (NONE-LANES-1); own template, not merged with between (a midpoint is also between)
27.2 | between | lean | record | one verdict block with on_line (template group); arithmetic shadow: the cross and dot products of the DSL
27.3 | perpendicular | lean | record | one verdict block with parallel (template group), labels refuted pairwise; arithmetic shadow: the dot product
27.3 | angle_invariance | lean | none | the label is fixed by the extra vectors u2, v2 (§6.2, §8 B-24); a sibling can state the positive verdict (`oangle`, 390 tokens, with a `[Fact (Module.finrank ℝ ℂ = 2)]` binder) but not the negative one in general (NONE-LANES-1: H), so no sibling pins both outcomes
27.3 | parallel | lean | record | one verdict block with perpendicular (template group); arithmetic shadow: the cross product
27.4 | core | lean | record | arithmetic shadow: the record states (a ± b) mod 180, not a directed-angle fact
27.5 | core | lean | record | verdict P / ¬P: concyclicity is stated as the existence of a common circle, ∃ Q equidistant from all four points, with the circumcentre as witness; no shadow
27.6 | core | lean | record | verdict P / ¬P on the declared circle (O, r²); arithmetic shadow: not_cyclic states "not all four on ⊙(O, r²)", which equals "no common circle" on every draw because three vertices are on ⊙(O, r²) (§8 B-35)
27.7 | similar_reflect | lean | none | the kind and the orientation are words of the template (§6.2)
27.7 | similar_direct | lean | none | the kind and the orientation are words of the template (§6.2)
27.7 | congruent_direct | lean | none | the kind and the orientation are words of the template (§6.2)
27.7 | congruent_reflect | lean | none | the kind and the orientation are words of the template (§6.2)
27.8 | core | lean | record | degenerate: a secant length 1 prints the power PA·PB in the question (114/400, REVIEW-1 M-2, §8 B-36); arithmetic shadow: the record states PA·PB = PC·PD, not concyclicity
27.9 | ptolemy | lean | none | the answer is a route name (which length theorem applies), not a value or a proposition (§6.2, §10 Q-4)
27.9 | stewart | lean | none | the answer is a route name (which length theorem applies), not a value or a proposition (§6.2, §10 Q-4)
27.10 | core | lean | none | the theorem name in the question (Ceva or Menelaus) fixes the sign of the product (§6.2)
27.13 | core | lean | record |
27.14 | core | lean | record | verdict: tangent, secant, disjoint, refuted pairwise by linarith; arithmetic shadow: the sign of Δ = cross(q−p, c−p)² − r²·dist(q, p)², the DSL's discriminant, not Mathlib tangency
27.15 | core | lean | record | verdict: four labels, refuted pairwise by tauto; concyclicity is the existence of a common circle (faithful); arithmetic shadow: tangency at A is the sign of the Δ of 27.14
```

Worst-case tokens per record lane over its admitted draws of seeds 1-400 (SmolLM2 count of the whole record, EOS included). "v1" is the Std-24 builder body of the same draw with the v2 question (for 27.15 that builder predates Shortener-1, whose v1 file reported 492 at seed 173); "v2" is the G6 file; "v2.1" is this file. For every lane whose body changed in v2.1, one script built every admitted draw's body from the lane template, old and new; its old maxima equal the G6 column.

| lane | admitted draws | v1 max (seed) | v2 max (seed) | v2.1 max (seed) |
|---|---:|---:|---:|---:|
| 24.1 core | 0/400 (beside, 2026-09-27) | 158 (289) | 158 (289) | 119 (289) |
| 24.2 core | 0/400 (beside, 2026-09-27) | 249 (121) | 152 (121) | 152 (121) |
| 24.3 core | 0/400 (beside, 2026-09-27) | 158 (37) | 158 (37) | 158 (37) |
| 24.4 core | 400/400 | 115 (37) | 115 (37) | 115 (37) |
| 24.5 core | 350/400 | 173 (37) | 173 (37) | 173 (37) |
| 24.6 core | 400/400 | 247 (37) | 247 (37) | 247 (37) |
| 24.7 core | 302/400 | 122 (205) | 122 (205) | 122 (205) |
| 24.8 core | 0/400 (beside, 2026-09-27) | 208 (205) | 208 (205) | 208 (205) |
| 24.10 core | 293/400 | 163 (29) | 159 (29) | 159 (29) |
| 24.11 core | 400/400 | 333 (389) | 186 (389) | 186 (389) |
| 24.14 core | 400/400 | 331 (37) | 331 (37) | 331 (37) |
| 24.15 core | 0/400 (beside, 2026-09-27) | 182 (288) | 184 (288) | 184 (288) |
| 25.1 core | 400/400 | 388 (37) | 383 (160) | 383 (160) |
| 25.3 core | 400/400 | 290 (288) | 290 (288) | 290 (288) |
| 25.6 core | 400/400 (v2: 207/400) | 113 (56) | 113 (56) | 142 (56) value; 115 (28) `no solution` |
| 25.7 core | 400/400 | 157 (372) | 157 (372) | 157 (372) |
| 25.8 core | 400/400 | 349 (285) | 349 (285) | 349 (285) |
| 25.9 core | 400/400 | 277 (57) | 277 (57) | 277 (57) |
| 25.10 some_box_at_least | 400/400 | 273 (112) | 273 (112) | 273 (112) |
| 25.12 second_root_descent | 190/400 | 258 (174) | 258 (174) | 258 (174) |
| 25.13 coprime_descent | 139/209 | 334 (373) | 329 (373) | 311 (373) |
| 25.13 square_multiplier_reject | 138/191 | 124 (205) | 126 (205) | 126 (205) |
| 25.14 core | 97/400 | 132 (295) | 132 (295) | 132 (295) |
| 25.15 core | 400/400 | 310 (205) | 310 (205) | 310 (205) |
| 26.1 core | 400/400 | 197 (75) | 125 (75) | 125 (75) |
| 26.2 core | 0/400 (beside, 2026-09-27) | 299 (197) | 299 (197) | 193 (197) |
| 26.3 core | 0/400 (beside, 2026-09-27) | 261 (205) | 261 (205) | 174 (205) |
| 26.5 core | 0/400 (beside, 2026-09-27) | 147 (34) | 147 (34) | 147 (34) |
| 26.7 core | 255/400 | 293 (288) | 146 (288) | 146 (288) |
| 26.9 even_descent | 177/209 | 278 (143) | 278 (143) | 238 (143) |
| 26.9 square_multiplier_reject | 164/191 | 119 (289) | 119 (289) | 119 (289) |
| 27.1 core | 400/400 | 486 (34) | 325 (55) | 325 (55) |
| 27.2 on_line | 89/89 | 473 (57) | 308 (57) | 308 (57) |
| 27.2 between | 79/79 | 473 (145) | 307 (145) | 307 (145) |
| 27.3 perpendicular | 149/149 | 196 (370) | 136 (43) | 136 (43) |
| 27.3 parallel | 131/131 | 194 (315) | 134 (315) | 134 (315) |
| 27.4 core | 400/400 | 110 (56) | 110 (56) | 110 (56) |
| 27.5 core | 400/400 | 361 (202) | 269 (202) | 269 (202) |
| 27.6 core | 400/400 | 340 (67) | 209 (15) | 209 (15) |
| 27.8 core | 286/400 | 115 (288) | 115 (288) | 115 (288) |
| 27.13 core | 400/400 | 125 (196) | 125 (196) | 125 (196) |
| 27.14 core | 400/400 | 366 (37) | 252 (204) | 252 (204) |
| 27.15 core | 400/400 | 563 (173) | 437 (173) | 437 (173) |

## 2. Tool

`lean` for every lane. Bands 24-27 sit inside 9-30, where STYLE §6.1 fixes
Lean with no Python fallback.

Lanes with no tool variant, grouped by the reason (STYLE §6.2):

| reason | lanes |
|---|---|
| no statement pins the answer | 24.9 (the answer is a false assumption), 25.4 (the answer is a proposition; any equivalent one also proves), 27.9 (the answer names a theorem, a route name) |
| the answer is a copy of the wording | 25.11, 26.8 (m=a·b printed), 26.6 (−k), 26.4 (the structure word), 27.10 (the theorem name fixes the sign) |
| the label is fixed by the question's shape, and no sibling pins both outcomes | 27.3 `angle_invariance` (the extra vectors; the negative verdict has no general statement), 27.7 all four lanes (kind and orientation are template words) |
| no lane template can state the question | 25.2 (a hypothesis list of variable length, order and names; §8 B-33) |

**Template groups (STYLE v2.1 §5.3, L53).** 27.2 `on_line`/`between` share
one question template, as do 27.3 `perpendicular`/`parallel`, 25.13
`coprime_descent`/`square_multiplier_reject` and 26.9
`even_descent`/`square_multiplier_reject`. The question cannot tell the lanes
of a group apart, so each group has one lane block, whose verdict table holds
both labels. v2 wrote each member as a one-label `claim` lane because v2 judged
L56 per lane; v2.1 judges it per group, so the members are `verdict` records
again. The record bytes do not change (the kind is a header field), and the
table adds a check v2 did not make: at every record the linter proves the
other label false (25.13 and 26.9 are `P` / `¬ P`; 27.2 and 27.3 refute the
other label by specializing it at the instance). 25.6 draws solvable and
incompatible systems under one template: one `value verdict` block, a T-CRT
value or the label `no solution` (§9 F-13). In v2 the no-solution draws were
`degenerate`, a predicate that read the answer; v2.1 admits them. The 27.2
lanes `on_circle`, `foot`, `midpoint` and the 27.3 lane `angle_invariance`
have their own templates (their point names differ), so no group mixes a
`record` lane with a `none` or `beside` lane (M-9 does not apply here).

**Arithmetic shadows (REVIEW-1 m-8).** 26.5, 27.1, 27.2 (`on_line`,
`between`), 27.3 (`perpendicular`, `parallel`), 27.4, 27.6, 27.8, 27.14 and
the tangency half of 27.15 state the computed quantity the DSL checks (a
determinant, a dot or cross product, a discriminant, a declared circle, a
product of lengths, a move count) and not the named fact. Each row note names
its shadow. 27.5 and the concyclicity half of 27.15 are not shadows: they
state the existence of a common circle.

## 3. Current DSL record

From the lane dump `/tmp/claude-1000/standardizer/lanes/b24.json`, which draws
through the same training path as
`./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2 3 --payload`.
One record per record shape; the token count is the SmolLM2 count of the DSL
record. `cert_payload` is `None` for bands 24-26 and for 27.4/27.8; the 27.x
geometry generators in `b3b.py` and `descent_geo.py` carry a base64 JSON
payload with the coordinates and the checks.

24.6 `core`, seed 1, 453 tokens:

```text
Prove by exhaustive residue cases mod 9 that n^3 mod 9 in {0,1,8} for every integer n.
<|S|>
<|0|> given: preconditions={P0}; P0: n integer; target=n^3 mod 9 in {0,1,8}
<|1|> goal: cover(mod 9); close(target)
<|2|> recognize: strategy=case_proof_skeleton
<|3|> claim: P0 : n ∈ ℤ
<|4|> branch: n mod 9 in {0,1,2,3,4,5,6,7,8}
<|5|> case: n==0 mod 9 -> n^3==0^3==0==0 mod 9
<|6|> case: n==1 mod 9 -> n^3==1^3==1==1 mod 9
<|7|> case: n==2 mod 9 -> n^3==2^3==8==8 mod 9
<|8|> case: n==3 mod 9 -> n^3==3^3==27==0 mod 9
<|9|> case: n==4 mod 9 -> n^3==4^3==64==1 mod 9
<|0|> case: n==5 mod 9 -> n^3==5^3==125==8 mod 9
<|1|> case: n==6 mod 9 -> n^3==6^3==216==0 mod 9
<|2|> case: n==7 mod 9 -> n^3==7^3==343==1 mod 9
<|3|> case: n==8 mod 9 -> n^3==8^3==512==8 mod 9
<|4|> branch_exhaustive: modulus=9; residues={0,1,2,3,4,5,6,7,8}
<|5|> check: cover(mod 9); branches_exhaustive=single
<|6|> answer: n^3 mod 9 in {0,1,8}
<|/S|>
<|A|>
n^3 mod 9 in {0,1,8}
<|/A|>
```

24.11 `core`, seed 1, 267 tokens:

```text
Apply AM-GM to a=121, b=225 after checking nonnegativity of both operands.
<|S|>
<|0|> given: preconditions={P0}; a=121, b=225; a>=0, b>=0; target=a+b>=2*sqrt(ab)
<|1|> goal: use(am_gm_two_vars); preconditions:discharged
<|2|> recognize: strategy=theorem_recognition_mixed
<|3|> claim: P0 : a≥0 ∧ b≥0
<|4|> precondition_check: id=PC1 theorem=am_gm_two_vars required={nonneg_a,nonneg_b} known={nonneg_a,nonneg_b}
<|5|> apply_theorem: theorem=am_gm_two_vars check=PC1
<|6|> derive_property: equation=121+225=346; 2*sqrt(27225)=330; 346>=330
<|7|> check: final am_gm_holds=true
<|8|> answer: 346>=330
<|/S|>
<|A|>
346>=330
<|/A|>
```

25.13 `coprime_descent`, seed 1, 212 tokens:

```text
Does x^2=97y^2 admit a positive integer solution with gcd(x,y)=1? Certify your verdict.
<|S|>
<|0|> given: x,y positive integers; gcd(x,y)=1; x^2=97y^2
<|1|> goal: contradiction ⟵ primitive_solution
<|2|> recognize: strategy=infinite_descent
<|3|> claim: H_sol assume a primitive positive solution (x,y)
<|4|> descent_step: 97|x^2 forces 97|x; x=97z gives 97z^2=y^2 forces 97|y
<|5|> check: 97|x and 97|y contradict gcd(x,y)=1
<|6|> check: contradiction_type=proof_of_negation; discharges=H_sol
<|7|> answer: ∄ ℤ⁺ solution
<|/S|>
<|A|>
∄ ℤ⁺ solution
<|/A|>
```

26.5 `core`, seed 1, 370 tokens:

```text
Certify termination of n -> n - lpd(n) starting at n=42.
<|S|>
<|0|> given: move n -> n - lpd(n), lpd = largest proper divisor; start=42; halt when n=1
<|1|> goal: wf(μ) strict ↓ : ℕ
<|2|> recognize: strategy=invariant_strategy
<|3|> claim: M0 = μ(n)=n : ℕ
<|4|> descent_step: parent=42; child=21; mu=value; measure_before=42; measure_after=21
<|5|> descent_step: parent=21; child=14; mu=value; measure_before=21; measure_after=14
<|6|> descent_step: parent=14; child=7; mu=value; measure_before=14; measure_after=7
<|7|> descent_step: parent=7; child=6; mu=value; measure_before=7; measure_after=6
<|8|> descent_step: parent=6; child=3; mu=value; measure_before=6; measure_after=3
<|9|> descent_step: parent=3; child=2; mu=value; measure_before=3; measure_after=2
<|0|> descent_step: parent=2; child=1; mu=value; measure_before=2; measure_after=1
<|1|> check: wf mu=value; codomain=Nat; strict_decrease=true
<|2|> check: halt state n=1 reached in 7 moves
<|3|> answer: terminates in 7 moves
<|/S|>
<|A|>
terminates in 7 moves
<|/A|>
```

27.14 `core`, seed 1, 220 tokens (D-72 fix, W-F1 2026-10-05: lines take 16 directions; seed 1 draws a horizontal one):

```text
Discharge the line-circle position leaf for p=[8, -6], q=[11, -6], center=[8, -8], r²=4.
<|S|>
<|0|> given: p=[8, -6], q=[11, -6], center=[8, -8], r²=4
<|1|> goal: decide the line-circle position (tangent/secant/disjoint) via Δ=cross²−r²|dir|²
<|2|> recognize: strategy=geometry_leaf_verification
<|3|> claim: P0 = coords ∈ ℤ²
<|4|> prove_leaf: L_tan
<|5|> check: recompute L_tan
<|6|> eval: cross(q−p,O−p)²=36; r²·|q−p|²=36
<|7|> eval: Δ=lhs−rhs=0; =0 tangent, <0 secant, >0 disjoint
<|8|> answer: tangent
<|/S|>
<|A|>
tangent
<|/A|>
```

The pilot's §3 findings stay true and are now §8 requirements: the 26.9
unroll depth and hypothesis name were drawn without being disclosed (B-14, met by the
generator on 2026-11-06: depth 1, `H_sol`), and
24.14 and 25.3 sit within 61 tokens of 512 in the DSL channel.

## 4. Instance and IR

None of the 57 generators emits `olympiad.ir.2`. Bands 24-26 and 27.4/27.8
emit no `cert_payload`; the other band-27 generators emit a
`verified_geometry_predicates` payload whose `checks` list is already the IR
in all but name (op, points, expected verdict). Every value a Lean template
needs is a local variable of one builder function, so the migration is
mechanical: return the values as facts instead of formatting them into the
question and the trace.

| lanes | facts | relations | `answer_type` / comparator `type` | what the generator must expose |
|---|---|---|---|---|
| 24.1, 24.3, 24.13 | k | `k2 := k × k` | `expr` / `record` (read the k² or k) | k, k2 |
| 24.2, 24.11 | a, b (24.11: a=p², b=q²) | `s := a + b`, `r := 2 × p × q` (24.2: `r := 2 × a × b`) | `tuple` rendered `s>=r` / `record` | a, b, s, r |
| 24.4 | k | `c := 4 × k` | `expr` / `expr` | k |
| 24.5 | k | `k2 := k^2`, `k3 := k^3` | `tuple` / `record` | k, k2, k3 |
| 24.6, 24.14 | pool entry | `pred`: claim over ℤ checked mod m | `expr` / `label` | the pool family and its parameters, not the claim string (pilot §4) |
| 24.7 | v, e | none | `expr` / `label` | v, e |
| 24.8 | k | `v := k^2 + 2k` (witness n=k) | `int` / `int` | k, v |
| 24.10 | name, k | `rhs := 3 + k + x + k` | `expr` / `expr` | name, k |
| 24.15 | raw lhs, raw rhs | `k := a1 − a2`, `m := b2 − b1`, reduced by gcd, sign fixed | `expr` / `record` | the four coefficients, k, m |
| 25.1, 25.3, 25.8, 25.9, 25.15 | m, t (25.15: c) | `qr := {v^2 mod m : v < m}` | `expr` / `label` | m, t, qr (c) |
| 25.2 | hypothesis list | the clashing pair (i, j) and its atom | `expr` / `label` | the hypotheses as data, i, j |
| 25.6 | m1, a, m2, b | `l := lcm(m1, m2)`, `c := CRT(a, b)` or none | `expr` / `record` or verdict | the congruences, l, c |
| 25.7 | c | none | `expr` / `label` | c |
| 25.10 | N, B | `load := ⌈N / B⌉` | `int` / `int` | N, B, load |
| 25.12, 26.12 | a, b, k | `a' := k·b − a`; 26.12 also `m0 := a + b`, `m1 := b + a'` | `int` / `int`; `tuple` / `record` | a, b, k, a', m0, m1 |
| 25.13, 26.9, 26.10 | lane, D | prime lane: `pred prime(D)`; square lane: `root := isqrt(D)` | verdict / `label` | lane, D, root |
| 25.14 | prime list | `N := ∏ p + 1` | `int` / `int` | primes, N |
| 26.1, 26.7 | S (26.7: y0) | `min S`, `max S` | `int` / `int`, `record` | S, y0, the extremum |
| 26.2, 26.3 | a, d or c | the closed form | `expr` / `label` | a, d (c) |
| 26.5 | n0 | `moves := orbit_length(n0)` under `n ↦ n − n / spf(n)` | `int` / `record` | n0, the orbit, moves |
| 26.11 | s, p | the roots r1 < r2 | `set` / `set` | s, p, r1, r2 |
| 26.14 | m | `p := spf(m)` | `expr` / `record` | m, p |
| 27.1, 27.2, 27.3, 27.5, 27.6, 27.14, 27.15 | points (integer coordinates), r² | det, cross, dot, squared distances as in the payload `checks` | verdict / `label` | already in `cert_payload`; add the computed values, not only `expected` |
| 27.4 | a, b, op | `x := (a op b) mod 180` | `int` / `int` | a, b, op, x |
| 27.8 | pa, pb, pc, pd | `power := pa × pb` | `int` / `int` | the four lengths, power |
| 27.13 | t1..t4 | `(t1−t3)(t2−t4) / ((t1−t4)(t2−t3))` | `rational` / `record` | t1..t4, the value |

The claim and verdict lanes need **structured claims**: today the claim
exists only as a pre-rendered string (`entry["claim"]` in the 24.6 and 24.14
pools, the hypothesis strings of 25.2). The compiler must not parse prose back
into Lean, so the generator must carry the claim as data.

## 5. Tool records

Records are rendered by `scripts/trace_design/make_record.py` from real draws.
Each lane starts with its ```lane block (STYLE §8.4): the signature templates
or the verdict table, the uniqueness proof of a value lane after `---`, the
refutations of a verdict lane whose labels are not `P` / `¬ P`, and the
admission predicates. The records follow: for each signature template and
each verdict label the first admitted seed, and the record with the most
tokens over the lane's admitted draws of seeds 1-400 (STYLE §9, note
`largest`). Controls are gone (STYLE §12 step 4: polarity controls are
retired, and a value lane's `u` is the pinning check).

Proof texts are fixed per lane (§9). The hypothesis names follow STYLE §5.2:
`h1, h2, ...` in order of introduction, signature binders first.

### 5.1 24.1 (claim; beside)

**Status `beside` (maintainer ruling 2026-09-27, half drop).** The v2.2 `exclude:` predicate of this lane rejected 215/400 draws: the templates T2/T4/T5/T7 forbid the proof the tool channel gives, and the kept four print k², so their answer copies the question (B-28) (§8 B-1). The corrected stage is the sibling 24.17 ([core-wide-siblings.md](core-wide-siblings.md)), whose every question template states what the statement needs and prints no answer, so its tool lane drops no draw. The lane block below is the sibling's form. The beside records keep the origin seed, its numbers and its phrase, ask the sibling's question and answer in the sibling's notation (STYLE.md §6.3); they never enter a shard.

```lane
stage: 24.1
lane: core
tool: lean
kind: claim
type: record
read: $0 ∣ n^2 => $0
hole-type: ℤ
op: square_divides(n1)
```

```record
stage: 24.1
lane: core
seed: 3
source: beside
tool: lean
kind: claim
note: §8 B-1: half drop (maintainer ruling 2026-09-27); the question and answer of the sibling 24.17 (core-wide-siblings.md) at this seed's numbers
tokens: 140
---
Let n be an integer divisible by 11. Squaring the hypothesis gives the target 11^2 ∣ n^2. Evaluate 11^2 and state the target.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) (h1 : 11 ∣ n) : 121 ∣ n ^ 2 := by
  rw [show (121 : ℤ) = 11 ^ 2 by norm_num]
  exact pow_dvd_pow_of_dvd h1 2
<|/tool|>
<|A|>121 ∣ n^2<|/A|><|endoftext|>
```

```record
stage: 24.1
lane: core
seed: 289
source: beside
tool: lean
kind: claim
note: §8 B-1: half drop (maintainer ruling 2026-09-27); the question and answer of the sibling 24.17 (core-wide-siblings.md) at this seed's numbers
tokens: 141
---
Hypothesis: 12 ∣ n for an integer n. Target: 12^2 ∣ n^2. Rewrite the target with 12^2 as a number.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) (h1 : 12 ∣ n) : 144 ∣ n ^ 2 := by
  rw [show (144 : ℤ) = 12 ^ 2 by norm_num]
  exact pow_dvd_pow_of_dvd h1 2
<|/tool|>
<|A|>144 ∣ n^2<|/A|><|endoftext|>
```

### 5.2 24.2 (value; beside)

**Status `beside` (maintainer ruling 2026-09-27, half drop).** The v2.2 `exclude:` predicate of this lane rejected 307/400 draws: the templates T1/T2/T3/T5/T6/T8 forbid the proof or name no claim to prove (§8 B-1). The corrected stage is the sibling 24.22 ([halfdrop-siblings-hd-b.md](halfdrop-siblings-hd-b.md)), whose every question template states what the statement needs and prints no answer, so its tool lane drops no draw. The lane block below is the sibling's form. The beside records keep the origin seed, its numbers and its phrase, ask the sibling's question and answer in the sibling's notation (STYLE.md §6.3); they never enter a shard.

```lane
stage: 24.2
lane: core
tool: lean
kind: value
type: record
read: $0 ≥ $1 => ($0, $1)
hole-type: ℝ ; ℝ
wording: 0
signature: theorem t : (#q1 : ℝ) ^ 2 + #q2 ^ 2 = ?1 ∧ (2 : ℝ) * #q1 * #q2 = ?2 ∧ (2 : ℝ) * #q1 * #q2 ≤ #q1 ^ 2 + #q2 ^ 2 := by
proof: (value) => norm_num
---
  intro v1 v2 h
  exact ⟨h.1.symm.trans t.1, h.2.1.symm.trans t.2.1⟩
```

```record
stage: 24.2
lane: core
seed: 4
source: beside
tool: lean
kind: value
note: §8 B-1: half drop (maintainer ruling 2026-09-27); the question and answer of the sibling 24.22 (halfdrop-siblings-hd-b.md) at this seed's numbers
tokens: 148
---
Let a = 21 and b = 8. From (a − b)^2 ≥ 0, derive a^2 + b^2 ≥ 2ab and state it with both sides evaluated.
<|tool|>lean
import Mathlib
theorem t : (21 : ℝ) ^ 2 + 8 ^ 2 = 505 ∧ (2 : ℝ) * 21 * 8 = 336 ∧ (2 : ℝ) * 21 * 8 ≤ 21 ^ 2 + 8 ^ 2 := by
  norm_num
<|/tool|>
<|A|>505 ≥ 336<|/A|><|endoftext|>
```

```record
stage: 24.2
lane: core
seed: 121
source: beside
tool: lean
kind: value
note: §8 B-1: half drop (maintainer ruling 2026-09-27); the question and answer of the sibling 24.22 (halfdrop-siblings-hd-b.md) at this seed's numbers
tokens: 159
---
Take a = 15 and b = 39. Evaluate a^2 + b^2 and 2ab, and state the inequality between them that (a − b)^2 ≥ 0 proves.
<|tool|>lean
import Mathlib
theorem t : (15 : ℝ) ^ 2 + 39 ^ 2 = 1746 ∧ (2 : ℝ) * 15 * 39 = 1170 ∧ (2 : ℝ) * 15 * 39 ≤ 15 ^ 2 + 39 ^ 2 := by
  norm_num
<|/tool|>
<|A|>1,746 ≥ 1,170<|/A|><|endoftext|>
```

### 5.3 24.3 (claim; beside)

**Status `beside` (maintainer ruling 2026-09-27, half drop).** The v2.2 `exclude:` predicate of this lane rejected 351/400 draws: the templates T2-T8 do not state the hypothesis k∣n, and the kept T1 prints k² (B-28) (§8 B-2). The corrected stage is the sibling 24.18 ([core-wide-siblings.md](core-wide-siblings.md)), whose every question template states what the statement needs and prints no answer, so its tool lane drops no draw. The lane block below is the sibling's form. The beside records keep the origin seed, its numbers and its phrase, ask the sibling's question and answer in the sibling's notation (STYLE.md §6.3); they never enter a shard.

```lane
stage: 24.3
lane: core
tool: lean
kind: claim
type: record
read: n^2 = $0·m^2 => $0
hole-type: ℤ
op: square_divides_lemma(n1)
```

```record
stage: 24.3
lane: core
seed: 5
source: beside
tool: lean
kind: claim
note: §8 B-2: half drop (maintainer ruling 2026-09-27); the question and answer of the sibling 24.18 (core-wide-siblings.md) at this seed's numbers
tokens: 172
---
Let n be an integer with 7 ∣ n, and write n = 7m with m an integer. Give the lemma L1 that writes n^2 as a number times m^2; the target 7^2 ∣ n^2 depends on it.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) (h1 : 7 ∣ n) : ∃ m : ℤ, n = 7 * m ∧ n ^ 2 = 49 * m ^ 2 := by
  obtain ⟨m, h2⟩ := h1
  exact ⟨m, h2, by rw [h2]; ring⟩
<|/tool|>
<|A|>n^2 = 49·m^2<|/A|><|endoftext|>
```

```record
stage: 24.3
lane: core
seed: 37
source: beside
tool: lean
kind: claim
note: §8 B-2: half drop (maintainer ruling 2026-09-27); the question and answer of the sibling 24.18 (core-wide-siblings.md) at this seed's numbers
tokens: 167
---
An integer n equals 11m for an integer m. Which equation n^2 = c·m^2 is the lemma the target 11^2 ∣ n^2 depends on? Give it with c evaluated.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) (h1 : 11 ∣ n) : ∃ m : ℤ, n = 11 * m ∧ n ^ 2 = 121 * m ^ 2 := by
  obtain ⟨m, h2⟩ := h1
  exact ⟨m, h2, by rw [h2]; ring⟩
<|/tool|>
<|A|>n^2 = 121·m^2<|/A|><|endoftext|>
```

### 5.4 24.4 (value)

```lane
stage: 24.4
lane: core
tool: lean
kind: value
type: record
read: $0*a*b => $0
hole-type: ℤ
op: square_difference_coefficient(n1)
```

```record
stage: 24.4
lane: core
seed: 1
source: sampler
tool: lean
kind: value
tokens: 102
---
Assemble the forward rewrite chain that expands (a+11b)^2-(a-11b)^2 to a single monomial.
<|tool|>lean
import Mathlib
theorem t (a b : ℤ) : (a + 11 * b) ^ 2 - (a - 11 * b) ^ 2 = 44 * a * b := by
  ring
<|/tool|>
<|A|>4*11*a*b<|/A|><|endoftext|>
```

```record
stage: 24.4
lane: core
seed: 37
source: sampler
tool: lean
kind: value
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 102
---
Certify each rewrite edge in the expansion of (a+11b)^2-(a-11b)^2 as a polynomial identity.
<|tool|>lean
import Mathlib
theorem t (a b : ℤ) : (a + 11 * b) ^ 2 - (a - 11 * b) ^ 2 = 44 * a * b := by
  ring
<|/tool|>
<|A|>4*11*a*b<|/A|><|endoftext|>
```

### 5.5 24.5 (claim)

```lane
stage: 24.5
lane: core
tool: lean
kind: claim
type: record
read: n^2>=$0, n^3>=$1 => ($0, $1)
op: search('close each', q) => power_bounds(n5, n2, n4)
op: power_bounds(n1, n3, n5)
exclude: search('Spawn and close', q)
```

```record
stage: 24.5
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 159
---
Assemble the goal-stack for n>=11 implies n^2>=121 and n^3>=1331 via conjunction split.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) (h1 : n ≥ 11) : n ^ 2 ≥ 121 ∧ n ^ 3 ≥ 1331 := by
  have h2 : n ^ 2 ≥ 121 := by nlinarith
  have h3 : n ^ 3 ≥ 1331 := by nlinarith
  exact ⟨h2, h3⟩
<|/tool|>
<|A|>n^2>=121, n^3>=1331<|/A|><|endoftext|>
```

```record
stage: 24.5
lane: core
seed: 37
source: sampler
tool: lean
kind: claim
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 163
---
Split the conjunction target n^2>=121 and n^3>=1331 (given n>=11) into subgoals and close each once.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) (h1 : n ≥ 11) : n ^ 2 ≥ 121 ∧ n ^ 3 ≥ 1331 := by
  have h2 : n ^ 2 ≥ 121 := by nlinarith
  have h3 : n ^ 3 ≥ 1331 := by nlinarith
  exact ⟨h2, h3⟩
<|/tool|>
<|A|>n^2>=121, n^3>=1331<|/A|><|endoftext|>
```

### 5.6 24.6 (claim)

```lane
stage: 24.6
lane: core
tool: lean
kind: claim
type: label
op: search('==n mod', q) and search('mod \\d+ that|mod-\\d+ case', q) => power_residue_fixed(n2, n3)
op: search('==n mod', q) => power_residue_fixed(n1, n2)
op: search(' in \\{\\d+,\\d+\\} ', q) and search('mod \\d+ that|mod-\\d+ case', q) => power_residue_set(n2, n3, n4, n5)
op: search(' in \\{\\d+,\\d+\\} ', q) => power_residue_set(n1, n2, n3, n4)
op: search(' in \\{\\d+,\\d+,\\d+\\} ', q) and search('mod \\d+ that|mod-\\d+ case', q) => power_residue_set(n2, n3, n4, n5, n6)
op: search(' in \\{\\d+,\\d+,\\d+\\} ', q) => power_residue_set(n1, n2, n3, n4, n5)
op: search('\\)\\(n\\+', q) and search('mod \\d+ that|mod-\\d+ case', q) => divides_shifted_product(n2, n3, n4)
op: search('\\)\\(n\\+', q) => divides_shifted_product(n1, n2, n3)
op: search('mod \\d+ that|mod-\\d+ case', q) => divides_shifted_product(n2, n3)
op: divides_shifted_product(n1, n2)
```

```record
stage: 24.6
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 186
---
Prove by exhaustive residue cases mod 9 that n^3 mod 9 in {0,1,8} for every integer n.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : n ^ 3 % 9 ∈ ({0, 1, 8} : Finset ℤ) := by
  have h1 : 0 ≤ n % 9 := Int.emod_nonneg n (by norm_num)
  have h2 : n % 9 < 9 := Int.emod_lt_of_pos n (by norm_num)
  interval_cases h3 : n % 9 <;> simp [pow_succ, Int.mul_emod, h3]
<|/tool|>
<|A|>n^3 mod 9 in {0,1,8}<|/A|><|endoftext|>
```

```record
stage: 24.6
lane: core
seed: 2
source: sampler
tool: lean
kind: claim
tokens: 160
---
Prove by exhaustive residue cases mod 3 that n^3==n mod 3 for every integer n.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : n ^ 3 % 3 = n % 3 := by
  have h1 : 0 ≤ n % 3 := Int.emod_nonneg n (by norm_num)
  have h2 : n % 3 < 3 := Int.emod_lt_of_pos n (by norm_num)
  interval_cases h3 : n % 3 <;> simp [pow_succ, Int.mul_emod, h3]
<|/tool|>
<|A|>n^3==n mod 3<|/A|><|endoftext|>
```

```record
stage: 24.6
lane: core
seed: 4
source: sampler
tool: lean
kind: claim
tokens: 179
---
Prove by exhaustive residue cases mod 3 that n^2 mod 3 in {0,1} for every integer n.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : n ^ 2 % 3 ∈ ({0, 1} : Finset ℤ) := by
  have h1 : 0 ≤ n % 3 := Int.emod_nonneg n (by norm_num)
  have h2 : n % 3 < 3 := Int.emod_lt_of_pos n (by norm_num)
  interval_cases h3 : n % 3 <;> simp [pow_succ, Int.mul_emod, h3]
<|/tool|>
<|A|>n^2 mod 3 in {0,1}<|/A|><|endoftext|>
```

```record
stage: 24.6
lane: core
seed: 11
source: sampler
tool: lean
kind: claim
tokens: 190
---
Close the disjunction case proof that 6 | n(n+1)(n+2) for every integer n.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : 6 ∣ n * (n + 1) * (n + 2) := by
  have h1 : 0 ≤ n % 6 := Int.emod_nonneg n (by norm_num)
  have h2 : n % 6 < 6 := Int.emod_lt_of_pos n (by norm_num)
  interval_cases h3 : n % 6 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h3]
<|/tool|>
<|A|>6 | n(n+1)(n+2)<|/A|><|endoftext|>
```

```record
stage: 24.6
lane: core
seed: 17
source: sampler
tool: lean
kind: claim
tokens: 176
---
Certify 2 | n(n+1) via a residue case split covering all of mod 2.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : 2 ∣ n * (n + 1) := by
  have h1 : 0 ≤ n % 2 := Int.emod_nonneg n (by norm_num)
  have h2 : n % 2 < 2 := Int.emod_lt_of_pos n (by norm_num)
  interval_cases h3 : n % 2 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h3]
<|/tool|>
<|A|>2 | n(n+1)<|/A|><|endoftext|>
```

```record
stage: 24.6
lane: core
seed: 37
source: sampler
tool: lean
kind: claim
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 186
---
Prove by exhaustive residue cases mod 9 that n^3 mod 9 in {0,1,8} for every integer n.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : n ^ 3 % 9 ∈ ({0, 1, 8} : Finset ℤ) := by
  have h1 : 0 ≤ n % 9 := Int.emod_nonneg n (by norm_num)
  have h2 : n % 9 < 9 := Int.emod_lt_of_pos n (by norm_num)
  interval_cases h3 : n % 9 <;> simp [pow_succ, Int.mul_emod, h3]
<|/tool|>
<|A|>n^3 mod 9 in {0,1,8}<|/A|><|endoftext|>
```

### 5.7 24.7 (claim)

```lane
stage: 24.7
lane: core
tool: lean
kind: claim
type: label
op: search('(?<![a-z])n\\^', q) => even_power_square_n(n1, n2)
op: search('(?<![a-z])m\\^', q) => even_power_square_m(n1, n2)
op: search('(?<![a-z])x\\^', q) => even_power_square_x(n1, n2)
op: even_power_square_t(n1, n2)
```

```record
stage: 24.7
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 128
---
Introduce the binder of forall n:Int, n^6>=0 with a fresh eigenvariable and close the goal as a square. State n^6 as that square.
<|tool|>lean
import Mathlib
theorem t : ∀ n : ℤ, n ^ 6 ≥ 0 := by
  intro n
  have h1 : n ^ 6 = (n ^ 3) ^ 2 := by ring
  rw [h1]
  exact sq_nonneg (n ^ 3)
<|/tool|>
<|A|>n^6=(n^3)^2>=0<|/A|><|endoftext|>
```

```record
stage: 24.7
lane: core
seed: 3
source: sampler
tool: lean
kind: claim
tokens: 130
---
For forall m:Int, m^6>=0, open the goal with a fresh eigenvariable and close it by rewriting m^6 as a square. Report the square form.
<|tool|>lean
import Mathlib
theorem t : ∀ m : ℤ, m ^ 6 ≥ 0 := by
  intro m
  have h1 : m ^ 6 = (m ^ 3) ^ 2 := by ring
  rw [h1]
  exact sq_nonneg (m ^ 3)
<|/tool|>
<|A|>m^6=(m^3)^2>=0<|/A|><|endoftext|>
```

```record
stage: 24.7
lane: core
seed: 4
source: sampler
tool: lean
kind: claim
tokens: 122
---
For forall x:Int, x^2>=0, open the goal with a fresh eigenvariable and close it by rewriting x^2 as a square. Report the square form.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℤ, x ^ 2 ≥ 0 := by
  intro x
  have h1 : x ^ 2 = (x) ^ 2 := by ring
  rw [h1]
  exact sq_nonneg (x)
<|/tool|>
<|A|>x^2=(x)^2>=0<|/A|><|endoftext|>
```

```record
stage: 24.7
lane: core
seed: 6
source: sampler
tool: lean
kind: claim
tokens: 128
---
Introduce the binder of forall t:Int, t^6>=0 with a fresh eigenvariable and close the goal as a square. State t^6 as that square.
<|tool|>lean
import Mathlib
theorem t : ∀ t : ℤ, t ^ 6 ≥ 0 := by
  intro t
  have h1 : t ^ 6 = (t ^ 3) ^ 2 := by ring
  rw [h1]
  exact sq_nonneg (t ^ 3)
<|/tool|>
<|A|>t^6=(t^3)^2>=0<|/A|><|endoftext|>
```

```record
stage: 24.7
lane: core
seed: 205
source: sampler
tool: lean
kind: claim
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 133
---
Introduce the binder of forall t:Int, t^12>=0 with a fresh eigenvariable and close the goal as a square. State t^12 as that square.
<|tool|>lean
import Mathlib
theorem t : ∀ t : ℤ, t ^ 12 ≥ 0 := by
  intro t
  have h1 : t ^ 12 = (t ^ 6) ^ 2 := by ring
  rw [h1]
  exact sq_nonneg (t ^ 6)
<|/tool|>
<|A|>t^12=(t^6)^2>=0<|/A|><|endoftext|>
```

### 5.8 24.8 (value; beside)

**Status `beside` (maintainer ruling 2026-09-27, half drop).** The v2.2 `exclude:` predicate of this lane rejected 344/400 draws: seven of eight templates do not fix the witness, and every n ≡ 0, −1 (mod k) works, so the question does not fix the trace; the kept T2 always uses n = k (§8 B-10). The corrected stage is the sibling 24.23 ([halfdrop-siblings-hd-b.md](halfdrop-siblings-hd-b.md)), whose every question template states what the statement needs and prints no answer, so its tool lane drops no draw. The lane block below is the sibling's form. The beside records keep the origin seed, its numbers and its phrase, ask the sibling's question and answer in the sibling's notation (STYLE.md §6.3); they never enter a shard.

```lane
stage: 24.8
lane: core
tool: lean
kind: value
type: int
hole-type: ℕ
signature: theorem t : #q3 ^ 2 + #q3 + #q2 = ?1 ∧ ∃ n : ℕ, 1 < n ^ 2 + n + #q2 ∧ ¬ Nat.Prime (n ^ 2 + n + #q2) := by
proof: (value) => refine ⟨by decide +kernel, #q3, by decide +kernel, ?_⟩
proof: (value) => have h1 : #q3 ^ 2 + #q3 + #q2 = #q2 * {= (#q3 * #q3 + #q3 + #q2) // #q2} := by decide +kernel
proof: (value) => rw [h1]
proof: (value) => exact Nat.not_prime_mul (by decide +kernel) (by decide +kernel)
---
  intro v1 h
  exact h.1.symm.trans t.1
```

```record
stage: 24.8
lane: core
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-10: half drop (maintainer ruling 2026-09-27); the question and answer of the sibling 24.23 (halfdrop-siblings-hd-b.md) at this seed's numbers
tokens: 210
---
Prove that n^2 + n + 38 is composite for some natural n, using the witness n = 38. Give its value at n = 38.
<|tool|>lean
import Mathlib
theorem t : 38 ^ 2 + 38 + 38 = 1520 ∧ ∃ n : ℕ, 1 < n ^ 2 + n + 38 ∧ ¬ Nat.Prime (n ^ 2 + n + 38) := by
  refine ⟨by decide +kernel, 38, by decide +kernel, ?_⟩
  have h1 : 38 ^ 2 + 38 + 38 = 38 * 40 := by decide +kernel
  rw [h1]
  exact Nat.not_prime_mul (by decide +kernel) (by decide +kernel)
<|/tool|>
<|A|>1,520<|/A|><|endoftext|>
```

```record
stage: 24.8
lane: core
seed: 205
source: beside
tool: lean
kind: value
note: §8 B-10: half drop (maintainer ruling 2026-09-27); the question and answer of the sibling 24.23 (halfdrop-siblings-hd-b.md) at this seed's numbers
tokens: 211
---
For f(n) = n^2 + n + 32, compute f(32) and factor it to prove that f(n) is composite for some natural n.
<|tool|>lean
import Mathlib
theorem t : 32 ^ 2 + 32 + 32 = 1088 ∧ ∃ n : ℕ, 1 < n ^ 2 + n + 32 ∧ ¬ Nat.Prime (n ^ 2 + n + 32) := by
  refine ⟨by decide +kernel, 32, by decide +kernel, ?_⟩
  have h1 : 32 ^ 2 + 32 + 32 = 32 * 34 := by decide +kernel
  rw [h1]
  exact Nat.not_prime_mul (by decide +kernel) (by decide +kernel)
<|/tool|>
<|A|>1,088<|/A|><|endoftext|>
```

### 5.9 24.10 (value)

```lane
stage: 24.10
lane: core
tool: lean
kind: value
type: record
read: 3+$0+x+$0 => $0
hole-type: ℤ
op: search(':=n\\+\\d+.*\\(3\\)', q) => unfold_add(n1, n2)
op: unfold_add(n2, n1)
exclude: not search(':=|with body', q)
```

```record
stage: 24.10
lane: core
seed: 1
source: sampler
tool: lean
kind: value
tokens: 137
---
Given add4(n):=n+4, replace each call in add4(3)+add4(x) with its body, one line at a time.
<|tool|>lean
import Mathlib
theorem t (add4 : ℤ → ℤ) (h1 : ∀ n : ℤ, add4 n = n + 4) (x : ℤ) : add4 3 + add4 x = 3 + 4 + x + 4 := by
  rw [h1 3, h1 x]
  ring
<|/tool|>
<|A|>3+4+x+4<|/A|><|endoftext|>
```

```record
stage: 24.10
lane: core
seed: 29
source: sampler
tool: lean
kind: value
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 150
---
Given add13(n):=n+13, replace each call in add13(3)+add13(x) with its body, one line at a time.
<|tool|>lean
import Mathlib
theorem t (add13 : ℤ → ℤ) (h1 : ∀ n : ℤ, add13 n = n + 13) (x : ℤ) : add13 3 + add13 x = 3 + 13 + x + 13 := by
  rw [h1 3, h1 x]
  ring
<|/tool|>
<|A|>3+13+x+13<|/A|><|endoftext|>
```

### 5.10 24.11 (value)

```lane
stage: 24.11
lane: core
tool: lean
kind: value
type: record
read: $0>=$1 => ($0, $1)
hole-type: ℝ ; ℝ
op: search('with a', q) => amgm_square_pair(n2, n3)
op: amgm_square_pair(n1, n2)
```

```record
stage: 24.11
lane: core
seed: 1
source: sampler
tool: lean
kind: value
tokens: 169
---
Apply AM-GM to a=121, b=225 after checking nonnegativity of both operands.
<|tool|>lean
import Mathlib
theorem t : (121 : ℝ) + 225 = 346 ∧ 2 * √(121 * 225) = 330 ∧ 2 * √(121 * 225) ≤ 121 + 225 := by
  rw [show (121 : ℝ) * 225 = 165 ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]
  norm_num
<|/tool|>
<|A|>346>=330<|/A|><|endoftext|>
```

```record
stage: 24.11
lane: core
seed: 389
source: sampler
tool: lean
kind: value
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 179
---
Confirm a+b>=2*sqrt(ab) for a=121, b=196 by invoking AM-GM with a discharged precondition ledger.
<|tool|>lean
import Mathlib
theorem t : (121 : ℝ) + 196 = 317 ∧ 2 * √(121 * 196) = 308 ∧ 2 * √(121 * 196) ≤ 121 + 196 := by
  rw [show (121 : ℝ) * 196 = 154 ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]
  norm_num
<|/tool|>
<|A|>317>=308<|/A|><|endoftext|>
```

### 5.11 24.12 (value; beside)

```lane
stage: 24.12
lane: core
tool: lean
kind: value
type: record
read: area2=$0 => $0
hole-type: ℝ
bind: #1=s1 #2=s1 #3=s3 #4=s1 #5=s1 #6=s6
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[#1, #2]) (h2 : B = !₂[#3, #4]) (h3 : C = !₂[#5, #6]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = ?1 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
proof: (value) => subst h1 h2 h3
proof: (value) => norm_num
---
  intro v1 h
  exact (h _ _ _ rfl rfl rfl).1.symm.trans (t _ _ _ rfl rfl rfl).1
```

```record
stage: 24.12
lane: core
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-3: the question states A
tokens: 240
---
Given A=(0,0), B=(10,0), C=(0,2), derive the nondegeneracy leaf area2=|det(B-A,C-A)| that cyclic_opposite_angles needs, and give area2.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : B = !₂[10, 0]) (h3 : C = !₂[0, 2]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = 20 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
  subst h1 h2 h3
  norm_num
<|/tool|>
<|A|>area2=20<|/A|><|endoftext|>
```

### 5.12 24.13 (claim; beside)

```lane
stage: 24.13
lane: core
tool: lean
kind: claim
type: record
read: n=$0*m => $0
bind: #1=s1 #2=s4
signature: theorem t (n : ℤ) (h1 : #1 ∣ n) : n ^ 2 % #2 = 0 := by
proof: (claim) => obtain ⟨m, h2⟩ : ∃ m : ℤ, n = #1 * m := h1
proof: (claim) => have h3 : n ^ 2 = #2 * m ^ 2 := by rw [h2]; ring
proof: (claim) => simp [h3]
witness: exact ⟨0, dvd_zero #1⟩
```

```record
stage: 24.13
lane: core
seed: 2
source: beside
tool: lean
kind: claim
note: §8 B-4: the question states k|n
tokens: 151
---
Given 3|n, reduce n^2==0 mod 9 to a sufficient subgoal of the form n=k*m and close both goals in order.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) (h1 : 3 ∣ n) : n ^ 2 % 9 = 0 := by
  obtain ⟨m, h2⟩ : ∃ m : ℤ, n = 3 * m := h1
  have h3 : n ^ 2 = 9 * m ^ 2 := by rw [h2]; ring
  simp [h3]
<|/tool|>
<|A|>n=3*m<|/A|><|endoftext|>
```

### 5.13 24.14 (claim)

```lane
stage: 24.14
lane: core
tool: lean
kind: claim
type: label
wording: 3
op: search('residue leaves', q) and search('\\(n\\+\\d+\\)\\(n\\+\\d+\\)\\(n\\+\\d+\\)', q) => six_divides_shifted(n2, n3, n4, n5)
op: search('micro-proof', q) and search('\\(n\\+\\d+\\)\\(n\\+\\d+\\)\\(n\\+\\d+\\)', q) => six_divides_shifted(n4, n1, n2, n3)
op: search('\\(n\\+\\d+\\)\\(n\\+\\d+\\)\\(n\\+\\d+\\)', q) => six_divides_shifted(n1, n2, n3, n4)
op: search('residue leaves', q) and search('\\(n[-−]\\d+\\)\\(n[-−]\\d+\\)n', q) => six_divides_lower(n2, n3, n4)
op: search('micro-proof', q) and search('\\(n[-−]\\d+\\)\\(n[-−]\\d+\\)n', q) => six_divides_lower(n3, n1, n2)
op: search('\\(n[-−]\\d+\\)\\(n[-−]\\d+\\)n', q) => six_divides_lower(n1, n2, n3)
op: search('residue leaves', q) and search('(?<![\\d)])n\\(n\\+\\d+\\)\\(n\\+\\d+\\)', q) => six_divides_upper(n2, n3, n4)
op: search('micro-proof', q) and search('(?<![\\d)])n\\(n\\+\\d+\\)\\(n\\+\\d+\\)', q) => six_divides_upper(n3, n1, n2)
op: search('(?<![\\d)])n\\(n\\+\\d+\\)\\(n\\+\\d+\\)', q) => six_divides_upper(n1, n2, n3)
op: search('residue leaves', q) and search('n\\(n\\+\\d+\\)\\(\\d+n\\+\\d+\\)', q) => six_divides_linear(n2, n3, n4, n5)
op: search('micro-proof', q) and search('n\\(n\\+\\d+\\)\\(\\d+n\\+\\d+\\)', q) => six_divides_linear(n4, n1, n2, n3)
op: search('n\\(n\\+\\d+\\)\\(\\d+n\\+\\d+\\)', q) => six_divides_linear(n1, n2, n3, n4)
op: search('residue leaves', q) and search('\\(n[-−]\\d+\\)n\\(n\\+\\d+\\)', q) => six_divides_centered(n2, n3, n4)
op: search('micro-proof', q) and search('\\(n[-−]\\d+\\)n\\(n\\+\\d+\\)', q) => six_divides_centered(n3, n1, n2)
op: search('\\(n[-−]\\d+\\)n\\(n\\+\\d+\\)', q) => six_divides_centered(n1, n2, n3)
```

```record
stage: 24.14
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 321
---
Prove 6 divides (n+2)(n+3)(n+4) for every integer n by assembling a parity leaf and a mod-3 leaf.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : 6 ∣ (n + 2) * (n + 3) * (n + 4) := by
  have h1 : 2 ∣ (n + 2) * (n + 3) * (n + 4) := by
    have h2 : n % 2 = 0 ∨ n % 2 = 1 := by omega
    rcases h2 with h3 | h3 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h3]
  have h4 : 3 ∣ (n + 2) * (n + 3) * (n + 4) := by
    have h5 : n % 3 = 0 ∨ n % 3 = 1 ∨ n % 3 = 2 := by omega
    rcases h5 with h6 | h6 | h6 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h6]
  omega
<|/tool|>
<|A|>6 | (n+2)(n+3)(n+4)<|/A|><|endoftext|>
```

```record
stage: 24.14
lane: core
seed: 2
source: sampler
tool: lean
kind: claim
tokens: 300
---
Prove 6 divides (n-2)(n-1)n for every integer n by assembling a parity leaf and a mod-3 leaf.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : 6 ∣ (n - 2) * (n - 1) * n := by
  have h1 : 2 ∣ (n - 2) * (n - 1) * n := by
    have h2 : n % 2 = 0 ∨ n % 2 = 1 := by omega
    rcases h2 with h3 | h3 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.sub_emod, h3]
  have h4 : 3 ∣ (n - 2) * (n - 1) * n := by
    have h5 : n % 3 = 0 ∨ n % 3 = 1 ∨ n % 3 = 2 := by omega
    rcases h5 with h6 | h6 | h6 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.sub_emod, h6]
  omega
<|/tool|>
<|A|>6 | (n−2)(n−1)n<|/A|><|endoftext|>
```

```record
stage: 24.14
lane: core
seed: 4
source: sampler
tool: lean
kind: claim
tokens: 300
---
Prove 6 divides n(n+1)(n+2) for every integer n by assembling a parity leaf and a mod-3 leaf.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : 6 ∣ n * (n + 1) * (n + 2) := by
  have h1 : 2 ∣ n * (n + 1) * (n + 2) := by
    have h2 : n % 2 = 0 ∨ n % 2 = 1 := by omega
    rcases h2 with h3 | h3 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h3]
  have h4 : 3 ∣ n * (n + 1) * (n + 2) := by
    have h5 : n % 3 = 0 ∨ n % 3 = 1 ∨ n % 3 = 2 := by omega
    rcases h5 with h6 | h6 | h6 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h6]
  omega
<|/tool|>
<|A|>6 | n(n+1)(n+2)<|/A|><|endoftext|>
```

```record
stage: 24.14
lane: core
seed: 5
source: sampler
tool: lean
kind: claim
tokens: 300
---
Close the micro-proof that n(n+1)(2n+1) is always divisible by 6.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : 6 ∣ n * (n + 1) * (2 * n + 1) := by
  have h1 : 2 ∣ n * (n + 1) * (2 * n + 1) := by
    have h2 : n % 2 = 0 ∨ n % 2 = 1 := by omega
    rcases h2 with h3 | h3 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h3]
  have h4 : 3 ∣ n * (n + 1) * (2 * n + 1) := by
    have h5 : n % 3 = 0 ∨ n % 3 = 1 ∨ n % 3 = 2 := by omega
    rcases h5 with h6 | h6 | h6 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h6]
  omega
<|/tool|>
<|A|>6 | n(n+1)(2n+1)<|/A|><|endoftext|>
```

```record
stage: 24.14
lane: core
seed: 7
source: sampler
tool: lean
kind: claim
tokens: 312
---
Audit and assemble the two coprime-modulus leaves proving 6 | (n-1)n(n+1).
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : 6 ∣ (n - 1) * n * (n + 1) := by
  have h1 : 2 ∣ (n - 1) * n * (n + 1) := by
    have h2 : n % 2 = 0 ∨ n % 2 = 1 := by omega
    rcases h2 with h3 | h3 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, Int.sub_emod, h3]
  have h4 : 3 ∣ (n - 1) * n * (n + 1) := by
    have h5 : n % 3 = 0 ∨ n % 3 = 1 ∨ n % 3 = 2 := by omega
    rcases h5 with h6 | h6 | h6 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, Int.sub_emod, h6]
  omega
<|/tool|>
<|A|>6 | (n−1)n(n+1)<|/A|><|endoftext|>
```

```record
stage: 24.14
lane: core
seed: 37
source: sampler
tool: lean
kind: claim
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 321
---
Prove 6 divides (n+2)(n+3)(n+4) for every integer n by assembling a parity leaf and a mod-3 leaf.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : 6 ∣ (n + 2) * (n + 3) * (n + 4) := by
  have h1 : 2 ∣ (n + 2) * (n + 3) * (n + 4) := by
    have h2 : n % 2 = 0 ∨ n % 2 = 1 := by omega
    rcases h2 with h3 | h3 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h3]
  have h4 : 3 ∣ (n + 2) * (n + 3) * (n + 4) := by
    have h5 : n % 3 = 0 ∨ n % 3 = 1 ∨ n % 3 = 2 := by omega
    rcases h5 with h6 | h6 | h6 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h6]
  omega
<|/tool|>
<|A|>6 | (n+2)(n+3)(n+4)<|/A|><|endoftext|>
```

### 5.14 24.15 (value; beside)

**Status `beside` (maintainer ruling 2026-09-27, half drop).** The v2.2 `exclude:` predicate of this lane rejected 316/400 draws: the templates T2/T3/T4 do not define the normal form (§8 B-2). The corrected stage is the sibling 24.24 ([halfdrop-siblings-hd-b.md](halfdrop-siblings-hd-b.md)), whose every question template states what the statement needs and prints no answer, so its tool lane drops no draw. The lane block below is the sibling's form. The beside records keep the origin seed, its numbers and its phrase, ask the sibling's question and answer in the sibling's notation (STYLE.md §6.3); they never enter a shard.

```lane
stage: 24.15
lane: core
tool: lean
kind: value
type: record
read: x = $0 => (1, $0)
read: $0x = $1 => ($0, $1)
hole-type: ℤ ; ℤ
bind: @1=o1 @2=o3
signature: theorem t : (∀ x : ℚ, #q1 * x @1 #q2 = #q3 * x @2 #q4 ↔ (?1 : ℤ) * x = (?2 : ℤ)) ∧ (?2 : ℤ).gcd ?1 = 1 ∧ (0 : ℤ) < ?1 := by
proof: (value) => refine ⟨fun x : ℚ => ⟨fun h1 => by push_cast; linarith, fun h1 => by push_cast at h1; linarith⟩, by decide +kernel, by decide +kernel⟩
---
  intro v1 v2 h
  have h1 := (h.1 (?2 / ?1)).1 ((t.1 _).2 (by norm_num))
  have h2 : v1 * ?2 = v2 * ?1 := by
    field_simp at h1
    exact_mod_cast (by linarith : (v1 : ℚ) * ?2 = v2 * ?1)
  have h3 : v1 ∣ ?1 := Int.dvd_of_dvd_mul_right_of_gcd_one (h2 ▸ dvd_mul_right v1 (?2)) ((Int.gcd_comm _ _).trans h.2.1)
  have h4 : (?1 : ℤ) ∣ v1 := Int.dvd_of_dvd_mul_left_of_gcd_one (h2.symm ▸ dvd_mul_left ?1 v2) (by decide +kernel)
  have h5 : v1 = ?1 := Int.dvd_antisymm (by omega) (by norm_num) h3 h4
  subst h5
  omega
```

```record
stage: 24.15
lane: core
seed: 7
source: beside
tool: lean
kind: value
note: §8 B-2: half drop (maintainer ruling 2026-09-27); the question and answer of the sibling 24.24 (halfdrop-siblings-hd-b.md) at this seed's numbers
tokens: 201
---
Rewrite $−5x − 17 = 3x − 16$ in the form kx = m with integers k > 0 and gcd(k, m) = 1.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℚ, -5 * x - 17 = 3 * x - 16 ↔ (8 : ℤ) * x = (-1 : ℤ)) ∧ (-1 : ℤ).gcd 8 = 1 ∧ (0 : ℤ) < 8 := by
  refine ⟨fun x : ℚ => ⟨fun h1 => by push_cast; linarith, fun h1 => by push_cast at h1; linarith⟩, by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>8x = −1<|/A|><|endoftext|>
```

```record
stage: 24.15
lane: core
seed: 288
source: beside
tool: lean
kind: value
note: §8 B-2: half drop (maintainer ruling 2026-09-27); the question and answer of the sibling 24.24 (halfdrop-siblings-hd-b.md) at this seed's numbers
tokens: 208
---
Bring $6x + 12 = −8x + 7$ to the normal form kx = m: one x-term on the left, a constant on the right, no common factor, and a positive coefficient k.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℚ, 6 * x + 12 = -8 * x + 7 ↔ (14 : ℤ) * x = (-5 : ℤ)) ∧ (-5 : ℤ).gcd 14 = 1 ∧ (0 : ℤ) < 14 := by
  refine ⟨fun x : ℚ => ⟨fun h1 => by push_cast; linarith, fun h1 => by push_cast at h1; linarith⟩, by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>14x = −5<|/A|><|endoftext|>
```

### 5.15 25.1 (claim)

```lane
stage: 25.1
lane: core
tool: lean
kind: claim
type: label
op: search('Reduce to|reducing to', q) => square_plus_one_with_residue(n4, n6)
op: search('not a square residue', q) => square_plus_one_with_residue(n4, n5)
op: search('non-residue mod \\d+, so', q) => square_plus_one_reduction(n2)
op: square_plus_one_reduction(n4)
```

```record
stage: 25.1
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 208
---
Assume n^2+1==0 mod 11 and derive a contradiction: -1 is a quadratic non-residue mod 11.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : (n ^ 2 + 1) % 11 ≠ 0 := by
  intro h1
  have h2 : n ^ 2 % 11 = 10 := by omega
  have h3 : 0 ≤ n % 11 := Int.emod_nonneg n (by norm_num)
  have h4 : n % 11 < 11 := Int.emod_lt_of_pos n (by norm_num)
  interval_cases h5 : n % 11 <;> simp [pow_succ, Int.mul_emod, h5] at h2
<|/tool|>
<|A|>n^2+1!=0 mod 11<|/A|><|endoftext|>
```

```record
stage: 25.1
lane: core
seed: 6
source: sampler
tool: lean
kind: claim
tokens: 224
---
Why can no integer n solve n^2+1==0 mod 7? Reduce to n^2==6 and exhaust the square residues.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : (n ^ 2 + 1) % 7 ≠ 0 ∧ n ^ 2 % 7 ≠ 6 := by
  have h1 : n ^ 2 % 7 ≠ 6 := by
    intro h2
    have h3 : 0 ≤ n % 7 := Int.emod_nonneg n (by norm_num)
    have h4 : n % 7 < 7 := Int.emod_lt_of_pos n (by norm_num)
    interval_cases h5 : n % 7 <;> simp [pow_succ, Int.mul_emod, h5] at h2
  exact ⟨by omega, h1⟩
<|/tool|>
<|A|>n^2+1!=0 mod 7<|/A|><|endoftext|>
```

```record
stage: 25.1
lane: core
seed: 160
source: sampler
tool: lean
kind: claim
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 211
---
Refute n^2+1==0 mod 11 directly, with no double-negation step, using the square-residue table mod 11.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : (n ^ 2 + 1) % 11 ≠ 0 := by
  intro h1
  have h2 : n ^ 2 % 11 = 10 := by omega
  have h3 : 0 ≤ n % 11 := Int.emod_nonneg n (by norm_num)
  have h4 : n % 11 < 11 := Int.emod_lt_of_pos n (by norm_num)
  interval_cases h5 : n % 11 <;> simp [pow_succ, Int.mul_emod, h5] at h2
<|/tool|>
<|A|>n^2+1!=0 mod 11<|/A|><|endoftext|>
```

### 5.16 25.3 (claim)

```lane
stage: 25.3
lane: core
tool: lean
kind: claim
type: label
op: search('non-residue', q) => square_nonresidue(n2, n1)
op: square_nonresidue(n3, n2)
```

```record
stage: 25.3
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 158
---
Assume x^2==2 mod 3 and derive a contradiction.
<|tool|>lean
import Mathlib
theorem t (x : ℤ) : x ^ 2 % 3 ≠ 2 := by
  intro h1
  have h2 : 0 ≤ x % 3 := Int.emod_nonneg x (by norm_num)
  have h3 : x % 3 < 3 := Int.emod_lt_of_pos x (by norm_num)
  interval_cases h4 : x % 3 <;> simp [pow_succ, Int.mul_emod, h4] at h1
<|/tool|>
<|A|>x^2!=2 mod 3<|/A|><|endoftext|>
```

```record
stage: 25.3
lane: core
seed: 288
source: sampler
tool: lean
kind: claim
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 170
---
Show 6 is a non-residue mod 7, so x^2==6 mod 7 is unsolvable.
<|tool|>lean
import Mathlib
theorem t (x : ℤ) : x ^ 2 % 7 ≠ 6 := by
  intro h1
  have h2 : 0 ≤ x % 7 := Int.emod_nonneg x (by norm_num)
  have h3 : x % 7 < 7 := Int.emod_lt_of_pos x (by norm_num)
  interval_cases h4 : x % 7 <;> simp [pow_succ, Int.mul_emod, h4] at h1
<|/tool|>
<|A|>x^2!=6 mod 7<|/A|><|endoftext|>
```

### 5.17 25.5 (value; beside)

```lane
stage: 25.5
lane: core
tool: lean
kind: value
type: record
read: refuted by n=$0 => $0
hole-type: ℕ
bind: #1=s2
signature: theorem t : IsLeast {n : ℕ | ¬ Nat.Prime (n ^ 2 + n + #1)} ?1 := by
proof: (value) => constructor
proof: (value) => · decide +kernel
proof: (value) => · intro n h1
proof: (value) =>   by_contra h2
proof: (value) =>   rw [not_le] at h2
proof: (value) =>   interval_cases n <;> exact absurd h1 (by decide +kernel)
---
  intro v1 h
  exact h.unique t
```

```record
stage: 25.5
lane: core
seed: 7
source: beside
tool: lean
kind: value
note: §8 B-5: the question asks for the least witness
tokens: 143
---
Find the least natural n for which n^2+n+11 is composite, refuting that n^2+n+11 is prime for every natural n.
<|tool|>lean
import Mathlib
theorem t : IsLeast {n : ℕ | ¬ Nat.Prime (n ^ 2 + n + 11)} 10 := by
  constructor
  · decide +kernel
  · intro n h1
    by_contra h2
    rw [not_le] at h2
    interval_cases n <;> exact absurd h1 (by decide +kernel)
<|/tool|>
<|A|>refuted by n=10<|/A|><|endoftext|>
```

### 5.18 25.6 (value verdict)

```lane
stage: 25.6
lane: core
tool: lean
kind: value verdict
type: record
read: $0 mod $1 => ($0, $1)
hole-type: ℕ ; ℕ
type: no solution => label
op: search('gcd\\(', q) => crt_merge_or_refute(n3, n4, n5, n6)
op: crt_merge_or_refute(n1, n2, n3, n4)
```

```record
stage: 25.6
lane: core
seed: 3
source: sampler
tool: lean
kind: value
tokens: 131
---
Decide if the system x==7 mod 8, x==11 mod 12 is solvable, and if so merge it into one class.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 8 = 7 ∧ x % 12 = 11 ↔ x % 24 = 23) ∧ 23 < 24 := by
  refine ⟨fun x : ℕ => ?_, by norm_num⟩
  omega
<|/tool|>
<|A|>23 mod 24<|/A|><|endoftext|>
```

```record
stage: 25.6
lane: core
seed: 56
source: sampler
tool: lean
kind: value
note: the largest value record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 135
---
Using \gcd(6,12), decide whether x==4 mod 6, x==10 mod 12 admits a common solution and produce it or reject.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 6 = 4 ∧ x % 12 = 10 ↔ x % 12 = 10) ∧ 10 < 12 := by
  refine ⟨fun x : ℕ => ?_, by norm_num⟩
  omega
<|/tool|>
<|A|>10 mod 12<|/A|><|endoftext|>
```

```record
stage: 25.6
lane: core
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 99
---
Decide if the system x==2 mod 8, x==3 mod 12 is solvable, and if so merge it into one class.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x % 8 = 2 ∧ x % 12 = 3 ↔ False := by
  intro x
  exact iff_false_intro (by omega)
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 25.6
lane: core
seed: 28
source: sampler
tool: lean
kind: verdict
note: the largest `no solution` record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 106
---
Using \gcd(12,10), decide whether x==2 mod 12, x==3 mod 10 admits a common solution and produce it or reject.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x % 12 = 2 ∧ x % 10 = 3 ↔ False := by
  intro x
  exact iff_false_intro (by omega)
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

### 5.19 25.7 (claim)

```lane
stage: 25.7
lane: core
tool: lean
kind: claim
type: label
wording: 1
op: search('Split on', q) => parity_product(n2)
op: parity_product(n1)
```

```record
stage: 25.7
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 138
---
Why must n*(n+3) always be even, regardless of n's parity?
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : 2 ∣ n * (n + 3) := by
  have h1 : n % 2 = 0 ∨ n % 2 = 1 := by omega
  rcases h1 with h2 | h2 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h2]
<|/tool|>
<|A|>2 | n(n+3)<|/A|><|endoftext|>
```

```record
stage: 25.7
lane: core
seed: 372
source: sampler
tool: lean
kind: claim
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 147
---
Discharge the assumed odd-parity hypothesis for n*(n+11) via the mod-2 case split.
<|tool|>lean
import Mathlib
theorem t (n : ℤ) : 2 ∣ n * (n + 11) := by
  have h1 : n % 2 = 0 ∨ n % 2 = 1 := by omega
  rcases h1 with h2 | h2 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h2]
<|/tool|>
<|A|>2 | n(n+11)<|/A|><|endoftext|>
```

### 5.20 25.8 (claim)

```lane
stage: 25.8
lane: core
tool: lean
kind: claim
type: label
op: search('unreachable', q) => square_nonresidue(n2, n1)
op: search('table mod', q) => square_nonresidue(n1, n3)
op: square_nonresidue(n3, n2)
```

```record
stage: 25.8
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 164
---
Assemble the residue-table contradiction proving x^2!=3 mod 4 for every integer x.
<|tool|>lean
import Mathlib
theorem t (x : ℤ) : x ^ 2 % 4 ≠ 3 := by
  intro h1
  have h2 : 0 ≤ x % 4 := Int.emod_nonneg x (by norm_num)
  have h3 : x % 4 < 4 := Int.emod_lt_of_pos x (by norm_num)
  interval_cases h4 : x % 4 <;> simp [pow_succ, Int.mul_emod, h4] at h1
<|/tool|>
<|A|>x^2!=3 mod 4<|/A|><|endoftext|>
```

```record
stage: 25.8
lane: core
seed: 285
source: sampler
tool: lean
kind: claim
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 176
---
Derive the impossibility of x^2==10 mod 11 from the checked quadratic-residue leaves.
<|tool|>lean
import Mathlib
theorem t (x : ℤ) : x ^ 2 % 11 ≠ 10 := by
  intro h1
  have h2 : 0 ≤ x % 11 := Int.emod_nonneg x (by norm_num)
  have h3 : x % 11 < 11 := Int.emod_lt_of_pos x (by norm_num)
  interval_cases h4 : x % 11 <;> simp [pow_succ, Int.mul_emod, h4] at h1
<|/tool|>
<|A|>x^2!=10 mod 11<|/A|><|endoftext|>
```

### 5.21 25.9 (claim)

```lane
stage: 25.9
lane: core
tool: lean
kind: claim
type: label
op: search('square land|non-residue', q) => square_nonresidue(n2, n1)
op: search('larger modulus', q) => square_nonresidue(n1, n3)
op: square_nonresidue(n3, n2)
```

```record
stage: 25.9
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 164
---
Assemble the residue-table contradiction proving x^2!=5 mod 8 for every integer x.
<|tool|>lean
import Mathlib
theorem t (x : ℤ) : x ^ 2 % 8 ≠ 5 := by
  intro h1
  have h2 : 0 ≤ x % 8 := Int.emod_nonneg x (by norm_num)
  have h3 : x % 8 < 8 := Int.emod_lt_of_pos x (by norm_num)
  interval_cases h4 : x % 8 <;> simp [pow_succ, Int.mul_emod, h4] at h1
<|/tool|>
<|A|>x^2!=5 mod 8<|/A|><|endoftext|>
```

```record
stage: 25.9
lane: core
seed: 57
source: sampler
tool: lean
kind: claim
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 166
---
Show no integer x satisfies x^2==8 (mod 9), assembling the contradiction from checked residue leaves.
<|tool|>lean
import Mathlib
theorem t (x : ℤ) : x ^ 2 % 9 ≠ 8 := by
  intro h1
  have h2 : 0 ≤ x % 9 := Int.emod_nonneg x (by norm_num)
  have h3 : x % 9 < 9 := Int.emod_lt_of_pos x (by norm_num)
  interval_cases h4 : x % 9 <;> simp [pow_succ, Int.mul_emod, h4] at h1
<|/tool|>
<|A|>x^2!=8 mod 9<|/A|><|endoftext|>
```

### 5.22 25.10 (value)

```lane
stage: 25.10
lane: some_box_at_least
tool: lean
kind: value
type: int
hole-type: ℕ
wording: 1
op: pigeonhole_least_load(n1, n2)
```

```record
stage: 25.10
lane: some_box_at_least
seed: 1
source: sampler
tool: lean
kind: value
tokens: 253
---
By pigeonhole, what is the minimum over distributions of the maximum box load for 17 objects in 39 boxes?
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∃ f : Fin 17 → Fin 39, ∀ j : Fin 39, (Finset.univ.filter (fun i : Fin 17 => f i = j)).card ≤ v} 1 := by
  constructor
  · refine ⟨fun i : Fin 17 => ⟨i.val % 39, Nat.mod_lt _ (by decide +kernel)⟩, ?_⟩
    decide +kernel
  · rintro v ⟨f, h1⟩
    by_contra h2
    rw [not_le] at h2
    obtain ⟨j, h3⟩ := Fintype.exists_lt_card_fiber_of_mul_lt_card f (n := v) (by simp; omega)
    exact absurd (h1 j) (by omega)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 25.10
lane: some_box_at_least
seed: 112
source: sampler
tool: lean
kind: value
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 264
---
Is a collision forced among 180 objects in 40 boxes? Give ⌈180/40⌉ as the guaranteed load.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∃ f : Fin 180 → Fin 40, ∀ j : Fin 40, (Finset.univ.filter (fun i : Fin 180 => f i = j)).card ≤ v} 5 := by
  constructor
  · refine ⟨fun i : Fin 180 => ⟨i.val % 40, Nat.mod_lt _ (by decide +kernel)⟩, ?_⟩
    decide +kernel
  · rintro v ⟨f, h1⟩
    by_contra h2
    rw [not_le] at h2
    obtain ⟨j, h3⟩ := Fintype.exists_lt_card_fiber_of_mul_lt_card f (n := v) (by simp; omega)
    exact absurd (h1 j) (by omega)
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

### 5.23 25.12 (beside, value)

`beside` (a half drop, maintainer ruling 2026-09-27, REVIEW-2 M-14). Four of the eight templates do not state the equation (a^2+b^2)/(ab+1)=k (§8 B-2), and the `exclude:` predicate that dropped those 210 of 400 draws rejected more than half of the lane; the lane also had 8 instances. The corrected sibling is 25.21 ([halfdrop-siblings-hd-a.md](halfdrop-siblings-hd-a.md)): every template states the equation and names the flipped variable, the flip is in a or in b, and every chain pair below 10^9 is drawn. The block below is the sibling's block keyed on this lane; the beside records are origin draws in the sibling's wording.

```lane
stage: 25.12
lane: second_root_descent
tool: lean
kind: value
type: int
hole-type: ℤ
op: search('^Given the extremal pair|^Derive a pair|^Contradict|^Certify the extremal', q) => vieta_flip_a(n1, n2, n3)
op: search('^Assuming|^Why can|^Refute the minimality', q) => vieta_flip_a(n1, n2, n6)
op: search('^For \\(a\\^2', q) => vieta_flip_a(n4, n5, n6)
op: search('^\\(a, b\\)|^Assume', q) and search('root in a', q) => vieta_flip_a(n1, n2, n6)
op: search('^\\(a, b\\)|^Assume', q) => vieta_flip_b(n1, n2, n6)
op: search('^Vieta jumping on', q) and search('root in a', q) => vieta_flip_a(n5, n6, n4)
op: search('^Vieta jumping on', q) => vieta_flip_b(n5, n6, n4)
```

```record
stage: 25.12
lane: second_root_descent
seed: 2
source: beside
tool: lean
kind: value
note: §8 B-2: the sibling 25.21 states the equation and names the flipped variable in every template; the origin draw in the sibling's wording
tokens: 244
---
Assume (a, b) = (418, 112) is the least-sum solution of (a^2+b^2)/(ab+1)=4. Flip the root in a: which smaller a gives another solution?
<|tool|>lean
import Mathlib
theorem t : {a : ℤ | a ≠ 418 ∧ a ^ 2 + 112 ^ 2 = 4 * (a * 112 + 1)} = {30} := by
  ext a
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : (a - 30) * (a - 418) = 0 := by linear_combination h2
    rcases mul_eq_zero.1 h3 with h4 | h4
    · linarith
    · exact absurd (by linarith) h1
  · rintro rfl
    decide +kernel
<|/tool|>
<|A|>30<|/A|><|endoftext|>
```

```record
stage: 25.12
lane: second_root_descent
seed: 174
source: beside
tool: lean
kind: value
note: §8 B-2: the sibling 25.21 states the equation and names the flipped variable in every template; the origin draw in the sibling's wording
tokens: 254
---
Vieta jumping on (a^2+b^2)/(ab+1)=25: from the solution a=77,875, b=3,120, replace a by the other root in a. What is it?
<|tool|>lean
import Mathlib
theorem t : {a : ℤ | a ≠ 77875 ∧ a ^ 2 + 3120 ^ 2 = 25 * (a * 3120 + 1)} = {125} := by
  ext a
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : (a - 125) * (a - 77875) = 0 := by linear_combination h2
    rcases mul_eq_zero.1 h3 with h4 | h4
    · linarith
    · exact absurd (by linarith) h1
  · rintro rfl
    decide +kernel
<|/tool|>
<|A|>125<|/A|><|endoftext|>
```

### 5.24 25.13 (verdict)

```lane
stage: 25.13
lane: coprime_descent square_multiplier_reject
tool: lean
kind: verdict
type: ∄ ℤ⁺ solution => label
type: descent invalid => label
op: search('multiplier', q) => coprime_square_descent(n1)
op: coprime_square_descent(n2)
exclude: not search('coprime|gcd|primitive', q)
```

```record
stage: 25.13
lane: coprime_descent
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 301
---
Does x^2=97y^2 admit a positive integer solution with gcd(x,y)=1? Certify your verdict.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ Nat.gcd x y = 1 ∧ x ^ 2 = 97 * y ^ 2 := by
  rintro ⟨x, y, h1, h2, h3, h4⟩
  have h5 : Nat.Prime 97 := by decide +kernel
  obtain ⟨z, rfl⟩ := h5.dvd_of_dvd_pow (h4 ▸ dvd_mul_right 97 (y ^ 2))
  have h6 : y ^ 2 = 97 * z ^ 2 := by nlinarith
  have h7 : 97 ∣ y := h5.dvd_of_dvd_pow (h6 ▸ dvd_mul_right 97 (z ^ 2))
  exact absurd (Nat.eq_one_of_dvd_coprimes h3 (dvd_mul_right 97 z) h7) (by norm_num)
<|/tool|>
<|A|>∄ ℤ⁺ solution<|/A|><|endoftext|>
```

```record
stage: 25.13
lane: coprime_descent
seed: 373
source: sampler
tool: lean
kind: verdict
note: the largest `∄ ℤ⁺ solution` record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 301
---
Does x^2=23y^2 admit a positive integer solution with gcd(x,y)=1? Certify your verdict.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ Nat.gcd x y = 1 ∧ x ^ 2 = 23 * y ^ 2 := by
  rintro ⟨x, y, h1, h2, h3, h4⟩
  have h5 : Nat.Prime 23 := by decide +kernel
  obtain ⟨z, rfl⟩ := h5.dvd_of_dvd_pow (h4 ▸ dvd_mul_right 23 (y ^ 2))
  have h6 : y ^ 2 = 23 * z ^ 2 := by nlinarith
  have h7 : 23 ∣ y := h5.dvd_of_dvd_pow (h6 ▸ dvd_mul_right 23 (z ^ 2))
  exact absurd (Nat.eq_one_of_dvd_coprimes h3 (dvd_mul_right 23 z) h7) (by norm_num)
<|/tool|>
<|A|>∄ ℤ⁺ solution<|/A|><|endoftext|>
```

```record
stage: 25.13
lane: square_multiplier_reject
seed: 5
source: sampler
tool: lean
kind: verdict
tokens: 115
---
Refute or resolve x^2=49y^2 for positive integers x,y with gcd(x,y)=1.
<|tool|>lean
import Mathlib
theorem t : ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ Nat.gcd x y = 1 ∧ x ^ 2 = 49 * y ^ 2 := by
  exact ⟨7, 1, by decide +kernel⟩
<|/tool|>
<|A|>descent invalid<|/A|><|endoftext|>
```

```record
stage: 25.13
lane: square_multiplier_reject
seed: 205
source: sampler
tool: lean
kind: verdict
note: the largest `descent invalid` record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 116
---
Does x^2=25y^2 admit a positive integer solution with gcd(x,y)=1? Certify your verdict.
<|tool|>lean
import Mathlib
theorem t : ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ Nat.gcd x y = 1 ∧ x ^ 2 = 25 * y ^ 2 := by
  exact ⟨5, 1, by decide +kernel⟩
<|/tool|>
<|A|>descent invalid<|/A|><|endoftext|>
```

### 5.25 25.14 (beside, value)

`beside` (a half drop, maintainer ruling 2026-09-27, REVIEW-2 M-14). Three of the four templates print N, the answer (§8 B-12), and the `exclude:` predicate that dropped those 303 of 400 draws rejected more than half of the lane. The corrected sibling is 25.22 ([halfdrop-siblings-hd-a.md](halfdrop-siblings-hd-a.md)): no template prints N, the list is 2-4 distinct primes below 50 in the order drawn. The block below is the sibling's block keyed on this lane; the beside records are origin draws in the sibling's wording.

```lane
stage: 25.14
lane: core
tool: lean
kind: value
type: int
hole-type: ℕ
bind: search('\\[\\d+, \\d+\\]', q) => #1=q1 #2=q2 surface=1
bind: search('\\[\\d+, \\d+, \\d+\\]', q) => #1=q1 #2=q2 #3=q3 surface=2
bind: #1=q1 #2=q2 #3=q3 #4=q4 surface=3
signature: theorem t : #1 * #2 + 1 = ?1 ∧ ∀ p ∈ ({#1, #2} : Finset ℕ), ?1 % p = 1 := by
signature: theorem t : #1 * #2 * #3 + 1 = ?1 ∧ ∀ p ∈ ({#1, #2, #3} : Finset ℕ), ?1 % p = 1 := by
signature: theorem t : #1 * #2 * #3 * #4 + 1 = ?1 ∧ ∀ p ∈ ({#1, #2, #3, #4} : Finset ℕ), ?1 % p = 1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.1.symm.trans t.1
```

```record
stage: 25.14
lane: core
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-12: the sibling 25.22 never prints N; the origin draw's prime list in the sibling's wording
tokens: 129
---
For the primes [2, 3, 7, 11], give the Euclid witness N = product + 1, and certify that N leaves remainder 1 modulo each listed prime.
<|tool|>lean
import Mathlib
theorem t : 2 * 3 * 7 * 11 + 1 = 463 ∧ ∀ p ∈ ({2, 3, 7, 11} : Finset ℕ), 463 % p = 1 := by
  decide +kernel
<|/tool|>
<|A|>463<|/A|><|endoftext|>
```

```record
stage: 25.14
lane: core
seed: 23
source: beside
tool: lean
kind: value
note: §8 B-12: the sibling 25.22 never prints N; the origin draw's prime list in the sibling's wording
tokens: 110
---
Assume the only primes are [2, 11]. What is N = (product of the list) + 1? Show that each listed prime leaves remainder 1 on N.
<|tool|>lean
import Mathlib
theorem t : 2 * 11 + 1 = 23 ∧ ∀ p ∈ ({2, 11} : Finset ℕ), 23 % p = 1 := by
  decide +kernel
<|/tool|>
<|A|>23<|/A|><|endoftext|>
```

### 5.26 25.15 (claim)

```lane
stage: 25.15
lane: core
tool: lean
kind: claim
type: label
wording: 1
op: search('and merge', q) => nonresidue_and_parity(n3, n2, n5)
op: nonresidue_and_parity(n3, n2, n4)
```

```record
stage: 25.15
lane: core
seed: 1
source: sampler
tool: lean
kind: claim
tokens: 279
---
Produce two certified leaves -- x^2!=2 mod 3 (QR) and 2|x(x+3) (parity) -- and merge them.
<|tool|>lean
import Mathlib
theorem t (x : ℤ) : x ^ 2 % 3 ≠ 2 ∧ 2 ∣ x * (x + 3) := by
  constructor
  · intro h1
    have h2 : 0 ≤ x % 3 := Int.emod_nonneg x (by norm_num)
    have h3 : x % 3 < 3 := Int.emod_lt_of_pos x (by norm_num)
    interval_cases h4 : x % 3 <;> simp [pow_succ, Int.mul_emod, h4] at h1
  · have h5 : x % 2 = 0 ∨ x % 2 = 1 := by omega
    rcases h5 with h6 | h6 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h6]
<|/tool|>
<|A|>x^2!=2 mod 3, 2|x(x+3)<|/A|><|endoftext|>
```

```record
stage: 25.15
lane: core
seed: 205
source: sampler
tool: lean
kind: claim
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 282
---
Produce two certified leaves -- x^2!=2 mod 4 (QR) and 2|x(x+15) (parity) -- and merge them.
<|tool|>lean
import Mathlib
theorem t (x : ℤ) : x ^ 2 % 4 ≠ 2 ∧ 2 ∣ x * (x + 15) := by
  constructor
  · intro h1
    have h2 : 0 ≤ x % 4 := Int.emod_nonneg x (by norm_num)
    have h3 : x % 4 < 4 := Int.emod_lt_of_pos x (by norm_num)
    interval_cases h4 : x % 4 <;> simp [pow_succ, Int.mul_emod, h4] at h1
  · have h5 : x % 2 = 0 ∨ x % 2 = 1 := by omega
    rcases h5 with h6 | h6 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h6]
<|/tool|>
<|A|>x^2!=2 mod 4, 2|x(x+15)<|/A|><|endoftext|>
```

### 5.27 26.1 (value)

```lane
stage: 26.1
lane: core
tool: lean
kind: value
type: int
hole-type: ℤ
op: least_of_set(d1)
```

```record
stage: 26.1
lane: core
seed: 1
source: sampler
tool: lean
kind: value
tokens: 88
---
Recompute the least element of S={5,-30,66,55} over the explicit set.
<|tool|>lean
import Mathlib
theorem t : IsLeast ({5, -30, 66, 55} : Set ℤ) (-30) := by
  constructor <;> simp [lowerBounds]
<|/tool|>
<|A|>−30<|/A|><|endoftext|>
```

```record
stage: 26.1
lane: core
seed: 47
source: sampler
tool: lean
kind: value
tokens: 91
---
S={50,81,56,86}. Anchor the induction/descent at the least element of S.
<|tool|>lean
import Mathlib
theorem t : IsLeast ({50, 81, 56, 86} : Set ℤ) 50 := by
  constructor <;> simp [lowerBounds]
<|/tool|>
<|A|>50<|/A|><|endoftext|>
```

```record
stage: 26.1
lane: core
seed: 244
source: sampler
tool: lean
kind: value
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 114
---
S={88,59,-44,30,-35,-21,24}. Anchor the induction/descent at the least element of S.
<|tool|>lean
import Mathlib
theorem t : IsLeast ({88, 59, -44, 30, -35, -21, 24} : Set ℤ) (-44) := by
  constructor <;> simp [lowerBounds]
<|/tool|>
<|A|>−44<|/A|><|endoftext|>
```

### 5.28 26.2 (value; beside)

**Status `beside` (maintainer ruling 2026-09-27, half drop).** The v2.2 `exclude:` predicate of this lane rejected 302/400 draws: the templates T2/T3/T5-T8 do not say what S sums, and the kept T1/T4 print the closed form, so the answer is a copy (§8 B-2). The corrected stage is the sibling 26.19 ([halfdrop-siblings-hd-b.md](halfdrop-siblings-hd-b.md)), whose every question template states what the statement needs and prints no answer, so its tool lane drops no draw. The lane block below is the sibling's form. The beside records keep the origin seed, its numbers and its phrase, ask the sibling's question and answer in the sibling's notation (STYLE.md §6.3); they never enter a shard.

```lane
stage: 26.2
lane: core
tool: lean
kind: value
type: record
read: S(n) = $0n^2 + $1n => ($0, $1)
read: S(n) = $0n^2 - $1n => ($0, -$1)
hole-type: ℤ ; ℤ
wording: 0
signature: theorem t : ∀ n : ℕ, 1 ≤ n → ∑ i ∈ Finset.range n, (#q1 + #q2 * (i : ℤ)) = ?1 * n ^ 2 + ?2 * n := by
proof: (value) => intro n h1
proof: (value) => induction n, h1 using Nat.le_induction with
proof: (value) => | base => norm_num
proof: (value) => | succ k h2 ih => rw [Finset.sum_range_succ, ih]; push_cast; ring
---
  intro v1 v2 h
  have h1 := h 1 le_rfl
  have h2 := h 2 (by norm_num)
  have h3 := t 1 le_rfl
  have h4 := t 2 (by norm_num)
  simp [Finset.sum_range_succ] at h1 h2 h3 h4
  constructor <;> linarith
```

```record
stage: 26.2
lane: core
seed: 5
source: beside
tool: lean
kind: value
note: §8 B-2: half drop (maintainer ruling 2026-09-27); the question and answer of the sibling 26.19 (halfdrop-siblings-hd-b.md) at this seed's numbers
tokens: 192
---
S(n) is the sum of the first n terms of the arithmetic progression with first term 6 and common difference 6. Give S(n) as a polynomial in n and prove it by weak induction from n = 1.
<|tool|>lean
import Mathlib
theorem t : ∀ n : ℕ, 1 ≤ n → ∑ i ∈ Finset.range n, (6 + 6 * (i : ℤ)) = 3 * n ^ 2 + 3 * n := by
  intro n h1
  induction n, h1 using Nat.le_induction with
  | base => norm_num
  | succ k h2 ih => rw [Finset.sum_range_succ, ih]; push_cast; ring
<|/tool|>
<|A|>S(n) = 3n^2 + 3n<|/A|><|endoftext|>
```

```record
stage: 26.2
lane: core
seed: 34
source: beside
tool: lean
kind: value
note: §8 B-2: half drop (maintainer ruling 2026-09-27); the question and answer of the sibling 26.19 (halfdrop-siblings-hd-b.md) at this seed's numbers
tokens: 196
---
Let S(n) be the sum of 1 + 6i over i = 0, 1, …, n − 1. Find S(n) as a polynomial in n and prove it by weak induction on n ≥ 1.
<|tool|>lean
import Mathlib
theorem t : ∀ n : ℕ, 1 ≤ n → ∑ i ∈ Finset.range n, (1 + 6 * (i : ℤ)) = 3 * n ^ 2 + -2 * n := by
  intro n h1
  induction n, h1 using Nat.le_induction with
  | base => norm_num
  | succ k h2 ih => rw [Finset.sum_range_succ, ih]; push_cast; ring
<|/tool|>
<|A|>S(n) = 3n^2 − 2n<|/A|><|endoftext|>
```

### 5.29 26.3 (claim; beside)

**Status `beside` (maintainer ruling 2026-09-27, half drop).** The v2.2 `exclude:` predicate of this lane rejected 287/400 draws: all templates but T2/T8 do not say what S sums, and the kept two print the closed form (§8 B-2). The corrected stage is the sibling 26.17 ([core-wide-siblings.md](core-wide-siblings.md)), whose every question template states what the statement needs and prints no answer, so its tool lane drops no draw. The lane block below is the sibling's form. The beside records keep the origin seed, its numbers and its phrase, ask the sibling's question and answer in the sibling's notation (STYLE.md §6.3); they never enter a shard.

```lane
stage: 26.3
lane: core
tool: lean
kind: claim
type: label
wording: 0
bind: search('Σ', q) => #1=q3
bind: #1=q1
signature: theorem t : ∀ n : ℕ, ∑ i ∈ Finset.range n, #1 * (2 * i + 1) = #1 * n ^ 2 := by
proof: (claim) => intro n
proof: (claim) => induction n using Nat.strong_induction_on with
proof: (claim) => | _ n ih =>
proof: (claim) =>   rcases n with _ | k
proof: (claim) =>   · simp
proof: (claim) =>   · rw [Finset.sum_range_succ, ih k (Nat.lt_succ_self k)]; ring
```

```record
stage: 26.3
lane: core
seed: 2
source: beside
tool: lean
kind: claim
note: §8 B-2: half drop (maintainer ruling 2026-09-27); the question and answer of the sibling 26.17 (core-wide-siblings.md) at this seed's numbers
tokens: 185
---
Let S(n) be the sum of 2(2i+1) over i = 0, …, n−1. Find a closed form for S(n) and prove it by strong induction on n.
<|tool|>lean
import Mathlib
theorem t : ∀ n : ℕ, ∑ i ∈ Finset.range n, 2 * (2 * i + 1) = 2 * n ^ 2 := by
  intro n
  induction n using Nat.strong_induction_on with
  | _ n ih =>
    rcases n with _ | k
    · simp
    · rw [Finset.sum_range_succ, ih k (Nat.lt_succ_self k)]; ring
<|/tool|>
<|A|>S(n) = 2n^2<|/A|><|endoftext|>
```

```record
stage: 26.3
lane: core
seed: 205
source: beside
tool: lean
kind: claim
note: §8 B-2: half drop (maintainer ruling 2026-09-27); the question and answer of the sibling 26.17 (core-wide-siblings.md) at this seed's numbers
tokens: 191
---
For natural n, S(n) = 8(2·0+1) + 8(2·1+1) + … + 8(2(n−1)+1). State the closed form and prove it by strong induction.
<|tool|>lean
import Mathlib
theorem t : ∀ n : ℕ, ∑ i ∈ Finset.range n, 8 * (2 * i + 1) = 8 * n ^ 2 := by
  intro n
  induction n using Nat.strong_induction_on with
  | _ n ih =>
    rcases n with _ | k
    · simp
    · rw [Finset.sum_range_succ, ih k (Nat.lt_succ_self k)]; ring
<|/tool|>
<|A|>S(n) = 8n^2<|/A|><|endoftext|>
```

### 5.30 26.5 (value; beside)

**Status `beside` (maintainer ruling 2026-09-27, half drop).** The v2.2 `exclude:` predicate of this lane rejected 309/400 draws: the templates T2/T4-T8 leave lpd undefined or do not state the process (§8 B-2). The corrected stage is the sibling 26.20 ([halfdrop-siblings-hd-b.md](halfdrop-siblings-hd-b.md)), whose every question template states what the statement needs and prints no answer, so its tool lane drops no draw. The lane block below is the sibling's form. The beside records keep the origin seed, its numbers and its phrase, ask the sibling's question and answer in the sibling's notation (STYLE.md §6.3); they never enter a shard.

```lane
stage: 26.5
lane: core
tool: lean
kind: value
type: int
hole-type: ℕ
signature: theorem t : IsLeast {v : ℕ | (fun n : ℕ => n - n / Nat.minFac n)^[v] #q1 = 1} ?1 := by
proof: (value) => constructor
proof: (value) => · decide +kernel
proof: (value) => · intro v h1
proof: (value) =>   by_contra h2
proof: (value) =>   rw [not_le] at h2
proof: (value) =>   interval_cases v <;> exact absurd h1 (by decide +kernel)
---
  intro v1 h
  exact h.unique t
```

```record
stage: 26.5
lane: core
seed: 3
source: beside
tool: lean
kind: value
note: §8 B-2: half drop (maintainer ruling 2026-09-27); the question and answer of the sibling 26.20 (halfdrop-siblings-hd-b.md) at this seed's numbers
tokens: 159
---
Start at n = 43. A move replaces n by n − lpd(n), where lpd(n) is the largest divisor of n that is less than n. How many moves bring n to 1?
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | (fun n : ℕ => n - n / Nat.minFac n)^[v] 43 = 1} 8 := by
  constructor
  · decide +kernel
  · intro v h1
    by_contra h2
    rw [not_le] at h2
    interval_cases v <;> exact absurd h1 (by decide +kernel)
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

```record
stage: 26.5
lane: core
seed: 34
source: beside
tool: lean
kind: value
note: §8 B-2: half drop (maintainer ruling 2026-09-27); the question and answer of the sibling 26.20 (halfdrop-siblings-hd-b.md) at this seed's numbers
tokens: 159
---
Let lpd(n) be the largest proper divisor of n, the largest divisor below n. Starting from 43, apply n → n − lpd(n) until n = 1 and count the moves.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | (fun n : ℕ => n - n / Nat.minFac n)^[v] 43 = 1} 8 := by
  constructor
  · decide +kernel
  · intro v h1
    by_contra h2
    rw [not_le] at h2
    interval_cases v <;> exact absurd h1 (by decide +kernel)
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

### 5.31 26.7 (value)

```lane
stage: 26.7
lane: core
tool: lean
kind: value
type: record
read: max(S)=$0 => $0
hole-type: ℕ
op: greatest_of_set(d1)
exclude: search('z=', q)
```

```record
stage: 26.7
lane: core
seed: 36
source: sampler
tool: lean
kind: value
tokens: 94
---
Show y0=21 is not extremal in S={1,6,21,73} via a strictly closer witness.
<|tool|>lean
import Mathlib
theorem t : IsGreatest ({1, 6, 21, 73} : Set ℕ) 73 := by
  constructor <;> simp [upperBounds]
<|/tool|>
<|A|>max(S)=73<|/A|><|endoftext|>
```

```record
stage: 26.7
lane: core
seed: 157
source: sampler
tool: lean
kind: value
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 102
---
Apply the extremal principle to S={5,8,42,89,90}: contradict the claim that y0=89 is maximal.
<|tool|>lean
import Mathlib
theorem t : IsGreatest ({5, 8, 42, 89, 90} : Set ℕ) 90 := by
  constructor <;> simp [upperBounds]
<|/tool|>
<|A|>max(S)=90<|/A|><|endoftext|>
```

### 5.32 26.9 (verdict)

```lane
stage: 26.9
lane: even_descent square_multiplier_reject
tool: lean
kind: verdict
type: ∄ ℤ⁺ solution => label
type: descent invalid => label
op: search('Is sqrt', q) => even_square_descent(n1)
op: even_square_descent(n2)
exclude: search('Classify x', q)
```

```record
stage: 26.9
lane: even_descent
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 228
---
Test x^2=2y^2 for a positive solution -- infinite descent, or an explicit x=ky family if 2 is a square.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ x ^ 2 = 2 * y ^ 2 := by
  rintro ⟨x, y, -, h1, h2⟩
  induction x using Nat.strong_induction_on generalizing y with
  | _ x ih =>
    obtain ⟨z, rfl⟩ := Nat.prime_two.dvd_of_dvd_pow (h2 ▸ dvd_mul_right 2 (y ^ 2))
    have h3 : y ^ 2 = 2 * z ^ 2 := by nlinarith
    exact ih y (by nlinarith) z (by nlinarith) h3
<|/tool|>
<|A|>∄ ℤ⁺ solution<|/A|><|endoftext|>
```

```record
stage: 26.9
lane: even_descent
seed: 143
source: sampler
tool: lean
kind: verdict
note: the largest `∄ ℤ⁺ solution` record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 229
---
Is sqrt(2) irrational? Equivalently, decide whether x^2=2y^2 has a positive integer solution, and certify it.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ x ^ 2 = 2 * y ^ 2 := by
  rintro ⟨x, y, -, h1, h2⟩
  induction x using Nat.strong_induction_on generalizing y with
  | _ x ih =>
    obtain ⟨z, rfl⟩ := Nat.prime_two.dvd_of_dvd_pow (h2 ▸ dvd_mul_right 2 (y ^ 2))
    have h3 : y ^ 2 = 2 * z ^ 2 := by nlinarith
    exact ih y (by nlinarith) z (by nlinarith) h3
<|/tool|>
<|A|>∄ ℤ⁺ solution<|/A|><|endoftext|>
```

```record
stage: 26.9
lane: square_multiplier_reject
seed: 5
source: sampler
tool: lean
kind: verdict
tokens: 108
---
Test x^2=49y^2 for a positive solution -- infinite descent, or an explicit x=ky family if 49 is a square.
<|tool|>lean
import Mathlib
theorem t : ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ x ^ 2 = 49 * y ^ 2 := by
  exact ⟨7, 1, by decide +kernel⟩
<|/tool|>
<|A|>descent invalid<|/A|><|endoftext|>
```

```record
stage: 26.9
lane: square_multiplier_reject
seed: 289
source: sampler
tool: lean
kind: verdict
note: the largest `descent invalid` record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 109
---
Is sqrt(49) irrational? Equivalently, decide whether x^2=49y^2 has a positive integer solution, and certify it.
<|tool|>lean
import Mathlib
theorem t : ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ x ^ 2 = 49 * y ^ 2 := by
  exact ⟨7, 1, by decide +kernel⟩
<|/tool|>
<|A|>descent invalid<|/A|><|endoftext|>
```

### 5.33 26.10 (claim; beside)

```lane
stage: 26.10
lane: coprime_descent
tool: lean
kind: claim
type: label
bind: #3=s3
signature: theorem t : ¬ ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ Nat.gcd x y = 1 ∧ x ^ 2 = #3 * y ^ 2 := by
proof: (claim) => rintro ⟨x, y, h1, h2, h3, h4⟩
proof: (claim) => have h5 : Nat.Prime #3 := by decide +kernel
proof: (claim) => obtain ⟨z, rfl⟩ := h5.dvd_of_dvd_pow (h4 ▸ dvd_mul_right #3 (y ^ 2))
proof: (claim) => have h6 : y ^ 2 = #3 * z ^ 2 := by nlinarith
proof: (claim) => have h7 : #3 ∣ y := h5.dvd_of_dvd_pow (h6 ▸ dvd_mul_right #3 (z ^ 2))
proof: (claim) => exact absurd (Nat.eq_one_of_dvd_coprimes h3 (dvd_mul_right #3 z) h7) (by norm_num)
```

```record
stage: 26.10
lane: coprime_descent
seed: 1
source: beside
tool: lean
kind: claim
note: §8 B-6: one shared template bank; the premises are stated
tokens: 310
---
Premises: x, y positive integers with gcd(x,y)=1. Decide whether Fermat descent refutes x^2=41y^2 under these premises, and certify the verdict.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ Nat.gcd x y = 1 ∧ x ^ 2 = 41 * y ^ 2 := by
  rintro ⟨x, y, h1, h2, h3, h4⟩
  have h5 : Nat.Prime 41 := by decide +kernel
  obtain ⟨z, rfl⟩ := h5.dvd_of_dvd_pow (h4 ▸ dvd_mul_right 41 (y ^ 2))
  have h6 : y ^ 2 = 41 * z ^ 2 := by nlinarith
  have h7 : 41 ∣ y := h5.dvd_of_dvd_pow (h6 ▸ dvd_mul_right 41 (z ^ 2))
  exact absurd (Nat.eq_one_of_dvd_coprimes h3 (dvd_mul_right 41 z) h7) (by norm_num)
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```lane
stage: 26.10
lane: zero_measure_reject
tool: lean
kind: claim
type: label
bind: #1=s2
signature: theorem t : ∃ x y : ℤ, x ^ 2 = #1 * y ^ 2 := by
proof: (claim) => exact ⟨0, 0, by decide +kernel⟩
```

```record
stage: 26.10
lane: zero_measure_reject
seed: 5
source: beside
tool: lean
kind: claim
note: §8 B-6: one shared template bank; the premises are stated
tokens: 99
---
Premises: x, y integers. Decide whether Fermat descent refutes x^2=53y^2 under these premises, and certify the verdict.
<|tool|>lean
import Mathlib
theorem t : ∃ x y : ℤ, x ^ 2 = 53 * y ^ 2 := by
  exact ⟨0, 0, by decide +kernel⟩
<|/tool|>
<|A|>positive precondition missing<|/A|><|endoftext|>
```

```lane
stage: 26.10
lane: square_multiplier_reject
tool: lean
kind: claim
type: label
bind: #3=s3
signature: theorem t : ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ Nat.gcd x y = 1 ∧ x ^ 2 = #3 * y ^ 2 := by
proof: (claim) => exact ⟨{= isqrt(#3)}, 1, by decide +kernel⟩
```

```record
stage: 26.10
lane: square_multiplier_reject
seed: 7
source: beside
tool: lean
kind: claim
note: §8 B-6: one shared template bank; the premises are stated
tokens: 131
---
Premises: x, y positive integers with gcd(x,y)=1. Decide whether Fermat descent refutes x^2=64y^2 under these premises, and certify the verdict.
<|tool|>lean
import Mathlib
theorem t : ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ Nat.gcd x y = 1 ∧ x ^ 2 = 64 * y ^ 2 := by
  exact ⟨8, 1, by decide +kernel⟩
<|/tool|>
<|A|>descent invalid<|/A|><|endoftext|>
```

### 5.34 26.11 (value; beside)

```lane
stage: 26.11
lane: integral_root_gate
tool: lean
kind: value
type: set
hole-type: Set ℤ
bind: #1=s2 #2=s3
signature: theorem t : {x : ℤ | x ^ 2 - #1 * x + #2 = 0} = ?1 := by
proof: (value) => ext x
proof: (value) => simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
proof: (value) => constructor
proof: (value) => · intro h1
proof: (value) =>   have h2 : (x - {= (#1 - isqrt(#1 * #1 - 4 * #2)) // 2}) * (x - {= (#1 + isqrt(#1 * #1 - 4 * #2)) // 2}) = 0 := by linear_combination h1
proof: (value) =>   rcases mul_eq_zero.1 h2 with h3 | h3
proof: (value) =>   · left; linarith
proof: (value) =>   · right; linarith
proof: (value) => · rintro (rfl | rfl) <;> decide +kernel
---
  intro v1 h
  exact h.symm.trans t
```

```record
stage: 26.11
lane: integral_root_gate
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-7: the question does not state the roots
tokens: 208
---
Use Vieta's formulas to find the set of integer roots of x^2-44x+228=0.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | x ^ 2 - 44 * x + 228 = 0} = {6, 38} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x - 6) * (x - 38) = 0 := by linear_combination h1
    rcases mul_eq_zero.1 h2 with h3 | h3
    · left; linarith
    · right; linarith
  · rintro (rfl | rfl) <;> decide +kernel
<|/tool|>
<|A|>{6, 38}<|/A|><|endoftext|>
```

### 5.35 26.12 (value; beside)

```lane
stage: 26.12
lane: core
tool: lean
kind: value
type: record
read: ($0, $1) with measure $2->$3 => ($0, $1, $2, $3)
hole-type: ℤ ; ℤ ; ℤ ; ℤ
bind: #1=s4 #2=s5 #3=s6
signature: theorem t : {a : ℤ | a ≠ #2 ∧ a ^ 2 + #3 ^ 2 = #1 * (a * #3 + 1)} = {?2} ∧ (#2 : ℤ) + #3 = ?3 ∧ (#3 : ℤ) = ?1 ∧ (?1 : ℤ) + ?2 = ?4 := by
proof: (value) => refine ⟨?_, by decide +kernel, by decide +kernel, by decide +kernel⟩
proof: (value) => ext a
proof: (value) => simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
proof: (value) => constructor
proof: (value) => · rintro ⟨h1, h2⟩
proof: (value) =>   have h3 : (a - ?2) * (a - #2) = 0 := by linear_combination h2
proof: (value) =>   rcases mul_eq_zero.1 h3 with h4 | h4
proof: (value) =>   · linarith
proof: (value) =>   · exact absurd (by linarith) h1
proof: (value) => · rintro rfl
proof: (value) =>   decide +kernel
---
  intro v1 v2 v3 v4 h
  have h1 := Set.singleton_eq_singleton_iff.1 (h.1.symm.trans t.1)
  have h2 : v1 = ?1 := h.2.2.1.symm.trans t.2.2.1
  subst h1 h2
  exact ⟨rfl, rfl, h.2.1.symm.trans t.2.1, h.2.2.2.symm.trans t.2.2.2⟩
```

```record
stage: 26.12
lane: core
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-8: the question names the measure and the pair order
tokens: 329
---
For (a^2+b^2)/(ab+1)=36 with (a,b)=(216,6): flip the root in a, write the new pair as (b,a'), and give the new pair and the sum measure a+b before and after.
<|tool|>lean
import Mathlib
theorem t : {a : ℤ | a ≠ 216 ∧ a ^ 2 + 6 ^ 2 = 36 * (a * 6 + 1)} = {0} ∧ (216 : ℤ) + 6 = 222 ∧ (6 : ℤ) = 6 ∧ (6 : ℤ) + 0 = 6 := by
  refine ⟨?_, by decide +kernel, by decide +kernel, by decide +kernel⟩
  ext a
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : (a - 0) * (a - 216) = 0 := by linear_combination h2
    rcases mul_eq_zero.1 h3 with h4 | h4
    · linarith
    · exact absurd (by linarith) h1
  · rintro rfl
    decide +kernel
<|/tool|>
<|A|>(6, 0) with measure 222->6<|/A|><|endoftext|>
```

### 5.36 26.13 (verdict; beside)

```lane
stage: 26.13
lane: core
tool: lean
kind: verdict
bind: #1=s1 #2=s2 #3=s6
verdict: not minimal => theorem t : ∃ a < #1 + #2, ∃ b < #1 + #2, a + b < #1 + #2 ∧ a ^ 2 + b ^ 2 = #3 * (a * b + 1) := by
verdict: minimal => theorem t : ¬ ∃ a < #1 + #2, ∃ b < #1 + #2, a + b < #1 + #2 ∧ a ^ 2 + b ^ 2 = #3 * (a * b + 1) := by
proof: minimal => decide +kernel
proof: not minimal => exact ⟨#2, by decide +kernel, {= #3 * #2 - #1}, by decide +kernel, by decide +kernel⟩
```

```record
stage: 26.13
lane: core
seed: 2
source: beside
tool: lean
kind: verdict
note: §8 B-22: one template for both verdicts
tokens: 142
---
Decide whether (30,8) has the least sum a+b among nonnegative integer solutions of (a^2+b^2)/(ab+1)=4.
<|tool|>lean
import Mathlib
theorem t : ∃ a < 30 + 8, ∃ b < 30 + 8, a + b < 30 + 8 ∧ a ^ 2 + b ^ 2 = 4 * (a * b + 1) := by
  exact ⟨8, by decide +kernel, 2, by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>not minimal<|/A|><|endoftext|>
```

```record
stage: 26.13
lane: core
seed: 15
source: beside
tool: lean
kind: verdict
note: §8 B-22: the minimal verdict; the pair (30,8) of seed 15 is replaced by (2,0), because the old lane never draws a minimal pair
tokens: 117
---
Decide whether (2,0) has the least sum a+b among nonnegative integer solutions of (a^2+b^2)/(ab+1)=4.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ a < 2 + 0, ∃ b < 2 + 0, a + b < 2 + 0 ∧ a ^ 2 + b ^ 2 = 4 * (a * b + 1) := by
  decide +kernel
<|/tool|>
<|A|>minimal<|/A|><|endoftext|>
```

### 5.37 26.14 (value; beside)

```lane
stage: 26.14
lane: core
tool: lean
kind: value
type: record
read: $0->$1 => ($0, $1)
hole-type: ℕ ; ℕ
bind: #1=s1
signature: theorem t : #1 = ?1 ∧ Nat.minFac #1 = ?2 ∧ ?2 < ?1 := by
proof: (value) => decide +kernel
---
  intro v1 v2 h
  exact ⟨h.1.symm.trans t.1, h.2.1.symm.trans t.2.1⟩
```

```record
stage: 26.14
lane: core
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-9: the question does not state the factor
tokens: 80
---
Find the smallest prime factor of the composite 54 and certify the descent step from 54 to it.
<|tool|>lean
import Mathlib
theorem t : 54 = 54 ∧ Nat.minFac 54 = 2 ∧ 2 < 54 := by
  decide +kernel
<|/tool|>
<|A|>54->2<|/A|><|endoftext|>
```

### 5.38 27.1 (verdict)

```lane
stage: 27.1
lane: core
tool: lean
kind: verdict
type: nondeg: A∉line(BC) ∧ B≠C ∧ D∈circle(O,r²) => label
type: degenerate: A∈line(BC) => label
type: degenerate: D∉circle(O,r²) => label
op: configuration_degeneracy(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11)
```

```record
stage: 27.1
lane: core
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 314
---
Check whether A=[9, -7], line(B=[-1, -6],C=[6, 5]), circle O=[6, 3] r²=20 through D=[10, 5] hits a degenerate case (collinearity, coincidence, off-circle).
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[9, -7]) (h2 : B = !₂[-1, -6]) (h3 : C = !₂[6, 5]) : (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 ∧ B ≠ C ∧ dist (!₂[10, 5] : EuclideanSpace ℝ (Fin 2)) !₂[6, 3] ^ 2 = 20 := by
  subst h1 h2 h3
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq, PiLp.ext_iff, Fin.forall_fin_two]
<|/tool|>
<|A|>nondeg: A∉line(BC) ∧ B≠C ∧ D∈circle(O,r²)<|/A|><|endoftext|>
```

```record
stage: 27.1
lane: core
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 287
---
Discharge the nondegeneracy decision for the configuration A=[-2, 2], line(B=[2, -4],C=[0, -1]), circle O=[-3, -8] r²=58 through D=[0, -1].
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[-2, 2]) (h2 : B = !₂[2, -4]) (h3 : C = !₂[0, -1]) : (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) = 0 ∧ B ≠ C ∧ dist (!₂[0, -1] : EuclideanSpace ℝ (Fin 2)) !₂[-3, -8] ^ 2 = 58 := by
  subst h1 h2 h3
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq, PiLp.ext_iff, Fin.forall_fin_two]
<|/tool|>
<|A|>degenerate: A∈line(BC)<|/A|><|endoftext|>
```

```record
stage: 27.1
lane: core
seed: 4
source: sampler
tool: lean
kind: verdict
tokens: 298
---
Is the declaration A=[0, -6], line(B=[3, 6],C=[-5, -7]), circle O=[-7, -9] r²=130 through D=[-2, -1] nondegenerate? Recompute each precondition.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, -6]) (h2 : B = !₂[3, 6]) (h3 : C = !₂[-5, -7]) : (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 ∧ B ≠ C ∧ dist (!₂[-2, -1] : EuclideanSpace ℝ (Fin 2)) !₂[-7, -9] ^ 2 ≠ 130 := by
  subst h1 h2 h3
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq, PiLp.ext_iff, Fin.forall_fin_two]
<|/tool|>
<|A|>degenerate: D∉circle(O,r²)<|/A|><|endoftext|>
```

```record
stage: 27.1
lane: core
seed: 55
source: sampler
tool: lean
kind: verdict
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 318
---
Check whether A=[-3, -5], line(B=[0, -7],C=[-4, 0]), circle O=[-7, 2] r²=145 through D=[1, 11] hits a degenerate case (collinearity, coincidence, off-circle).
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[-3, -5]) (h2 : B = !₂[0, -7]) (h3 : C = !₂[-4, 0]) : (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 ∧ B ≠ C ∧ dist (!₂[1, 11] : EuclideanSpace ℝ (Fin 2)) !₂[-7, 2] ^ 2 = 145 := by
  subst h1 h2 h3
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq, PiLp.ext_iff, Fin.forall_fin_two]
<|/tool|>
<|A|>nondeg: A∉line(BC) ∧ B≠C ∧ D∈circle(O,r²)<|/A|><|endoftext|>
```

### 5.39 27.2 (verdict)

```lane
stage: 27.2
lane: on_line between
tool: lean
kind: verdict
type: on_line(P,A,B) => label
type: between(P,A,B) => label
op: collinear_position(n1, n2, n3, n4, n5, n6)
```

```record
stage: 27.2
lane: on_line
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 306
---
For A=[-7, -7], B=[2, -4], P=[-16, -10], confirm whether P is strictly between A and B or on line AB beyond the segment.
<|tool|>lean
import Mathlib
theorem t (A B P : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[-7, -7]) (h2 : B = !₂[2, -4]) (h3 : P = !₂[-16, -10]) : (P 0 - A 0) * (B 1 - A 1) - (P 1 - A 1) * (B 0 - A 0) = 0 ∧ ((P 0 - A 0) * (B 0 - A 0) + (P 1 - A 1) * (B 1 - A 1) < 0 ∨ dist B A ^ 2 < (P 0 - A 0) * (B 0 - A 0) + (P 1 - A 1) * (B 1 - A 1)) := by
  subst h1 h2 h3
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>on_line(P,A,B)<|/A|><|endoftext|>
```

```record
stage: 27.2
lane: on_line
seed: 57
source: sampler
tool: lean
kind: verdict
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 312
---
Does P lie strictly between A and B, or on line AB outside the segment, for A=[2, 9], B=[-9, -2], P=[-31, -24]? Recompute it exactly.
<|tool|>lean
import Mathlib
theorem t (A B P : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[2, 9]) (h2 : B = !₂[-9, -2]) (h3 : P = !₂[-31, -24]) : (P 0 - A 0) * (B 1 - A 1) - (P 1 - A 1) * (B 0 - A 0) = 0 ∧ ((P 0 - A 0) * (B 0 - A 0) + (P 1 - A 1) * (B 1 - A 1) < 0 ∨ dist B A ^ 2 < (P 0 - A 0) * (B 0 - A 0) + (P 1 - A 1) * (B 1 - A 1)) := by
  subst h1 h2 h3
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>on_line(P,A,B)<|/A|><|endoftext|>
```

```record
stage: 27.2
lane: between
seed: 9
source: sampler
tool: lean
kind: verdict
tokens: 306
---
Does P lie strictly between A and B, or on line AB outside the segment, for A=[-4, -4], B=[8, 2], P=[-2, -3]? Recompute it exactly.
<|tool|>lean
import Mathlib
theorem t (A B P : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[-4, -4]) (h2 : B = !₂[8, 2]) (h3 : P = !₂[-2, -3]) : (P 0 - A 0) * (B 1 - A 1) - (P 1 - A 1) * (B 0 - A 0) = 0 ∧ 0 < (P 0 - A 0) * (B 0 - A 0) + (P 1 - A 1) * (B 1 - A 1) ∧ (P 0 - A 0) * (B 0 - A 0) + (P 1 - A 1) * (B 1 - A 1) < dist B A ^ 2 := by
  subst h1 h2 h3
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>between(P,A,B)<|/A|><|endoftext|>
```

```record
stage: 27.2
lane: between
seed: 145
source: sampler
tool: lean
kind: verdict
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 313
---
Verify from integer coordinates whether P is strictly between A and B or on line AB outside the segment, for A=[-6, 4], B=[-30, 28], P=[-18, 16].
<|tool|>lean
import Mathlib
theorem t (A B P : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[-6, 4]) (h2 : B = !₂[-30, 28]) (h3 : P = !₂[-18, 16]) : (P 0 - A 0) * (B 1 - A 1) - (P 1 - A 1) * (B 0 - A 0) = 0 ∧ 0 < (P 0 - A 0) * (B 0 - A 0) + (P 1 - A 1) * (B 1 - A 1) ∧ (P 0 - A 0) * (B 0 - A 0) + (P 1 - A 1) * (B 1 - A 1) < dist B A ^ 2 := by
  subst h1 h2 h3
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>between(P,A,B)<|/A|><|endoftext|>
```

```lane
stage: 27.2
lane: on_circle
tool: lean
kind: verdict
type: on_circle(P, O) => label
type: ¬on_circle(P, O) => label
op: point_on_circle(n1, n2, n3, n4, n5)
```

```record
stage: 27.2
lane: on_circle
seed: 1
source: beside
tool: lean
kind: verdict
note: §8 B-30: the question asks whether P is on the circle, and both answers occur
tokens: 128
---
Decide whether P=[14, -5] lies on the circle with center O=[9, -7] and r²=29.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[14, -5] : EuclideanSpace ℝ (Fin 2)) !₂[9, -7] ^ 2 = 29 := by
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>on_circle(P, O)<|/A|><|endoftext|>
```

```lane
stage: 27.2
lane: foot
tool: lean
kind: verdict
type: foot(F, Q, AB) => label
type: ¬foot(F, Q, AB) => label
op: perpendicular_foot(n1, n2, n3, n4, n5, n6, n7, n8)
```

```record
stage: 27.2
lane: foot
seed: 5
source: beside
tool: lean
kind: verdict
note: §8 B-31: the question asks whether F is the foot of the perpendicular, and both answers occur
tokens: 254
---
For A=[0, 3], B=[-4, 7], Q=[-4, 23], F=[-12, 15], decide whether F is the foot of the perpendicular from Q to line AB.
<|tool|>lean
import Mathlib
theorem t (A B Q F : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 3]) (h2 : B = !₂[-4, 7]) (h3 : Q = !₂[-4, 23]) (h4 : F = !₂[-12, 15]) : (F 0 - A 0) * (B 1 - A 1) - (F 1 - A 1) * (B 0 - A 0) = 0 ∧ (Q 0 - F 0) * (B 0 - A 0) + (Q 1 - F 1) * (B 1 - A 1) = 0 := by
  subst h1 h2 h3 h4
  norm_num
<|/tool|>
<|A|>foot(F, Q, AB)<|/A|><|endoftext|>
```

```lane
stage: 27.2
lane: midpoint
tool: lean
kind: verdict
type: midpoint(M, A, B) => label
type: ¬midpoint(M, A, B) => label
op: segment_midpoint(n1, n2, n3, n4, n5, n6)
```

```record
stage: 27.2
lane: midpoint
seed: 7
source: beside
tool: lean
kind: verdict
note: §8 B-32: the question asks whether M is the midpoint of AB, and both answers occur
tokens: 144
---
For A=[6, -16], B=[-14, 16], M=[-4, 0], decide whether M is the midpoint of AB.
<|tool|>lean
import Mathlib
theorem t : (!₂[-4, 0] : EuclideanSpace ℝ (Fin 2)) = midpoint ℝ !₂[6, -16] !₂[-14, 16] := by
  norm_num [PiLp.ext_iff, Fin.forall_fin_two, midpoint_eq_smul_add]
<|/tool|>
<|A|>midpoint(M, A, B)<|/A|><|endoftext|>
```

### 5.40 27.3 (verdict)

```lane
stage: 27.3
lane: perpendicular parallel
tool: lean
kind: verdict
type: u⟂v => label
type: u∥v => label
op: direction_relation(n1, n2, n3, n4)
```

```record
stage: 27.3
lane: perpendicular
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 128
---
Verify the exact direction-vector identity for u=[2, 5], v=[-5, 2]: is u perpendicular or parallel to v?
<|tool|>lean
import Mathlib
theorem t (u v : EuclideanSpace ℝ (Fin 2)) (h1 : u = !₂[2, 5]) (h2 : v = !₂[-5, 2]) : u 0 * v 0 + u 1 * v 1 = 0 := by
  subst h1 h2
  norm_num
<|/tool|>
<|A|>u⟂v<|/A|><|endoftext|>
```

```record
stage: 27.3
lane: perpendicular
seed: 43
source: sampler
tool: lean
kind: verdict
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 127
---
Are the direction vectors u=[5, 3], v=[-12, 20] perpendicular or parallel? Recompute it.
<|tool|>lean
import Mathlib
theorem t (u v : EuclideanSpace ℝ (Fin 2)) (h1 : u = !₂[5, 3]) (h2 : v = !₂[-12, 20]) : u 0 * v 0 + u 1 * v 1 = 0 := by
  subst h1 h2
  norm_num
<|/tool|>
<|A|>u⟂v<|/A|><|endoftext|>
```

```record
stage: 27.3
lane: parallel
seed: 7
source: sampler
tool: lean
kind: verdict
tokens: 125
---
Given u=[3, 7], v=[-9, -21], are u and v perpendicular or parallel? Verify it exactly.
<|tool|>lean
import Mathlib
theorem t (u v : EuclideanSpace ℝ (Fin 2)) (h1 : u = !₂[3, 7]) (h2 : v = !₂[-9, -21]) : u 0 * v 1 - u 1 * v 0 = 0 := by
  subst h1 h2
  norm_num
<|/tool|>
<|A|>u∥v<|/A|><|endoftext|>
```

```record
stage: 27.3
lane: parallel
seed: 315
source: sampler
tool: lean
kind: verdict
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 126
---
Are the direction vectors u=[7, 6], v=[-21, -18] perpendicular or parallel? Recompute it.
<|tool|>lean
import Mathlib
theorem t (u v : EuclideanSpace ℝ (Fin 2)) (h1 : u = !₂[7, 6]) (h2 : v = !₂[-21, -18]) : u 0 * v 1 - u 1 * v 0 = 0 := by
  subst h1 h2
  norm_num
<|/tool|>
<|A|>u∥v<|/A|><|endoftext|>
```

### 5.41 27.4 (value)

```lane
stage: 27.4
lane: core
tool: lean
kind: value
type: int
hole-type: ℤ
op: search('mod 180°:|directed angle x=', q) and search('\\)-angle', q) => directed_angle_difference(n2, n3)
op: search('mod 180°:|directed angle x=', q) => directed_angle_sum(n2, n3)
op: search('\\)-angle|° - ', q) => directed_angle_difference(n1, n2)
op: directed_angle_sum(n1, n2)
```

```record
stage: 27.4
lane: core
seed: 1
source: sampler
tool: lean
kind: value
tokens: 97
---
Directed angles mod 180°: angle(l,m)=145°, angle(n,p)=16°. Compute dang x = angle(l,m)-angle(n,p).
<|tool|>lean
import Mathlib
theorem t : (145 - 16 : ℤ) % 180 = 129 := by
  decide +kernel
<|/tool|>
<|A|>129<|/A|><|endoftext|>
```

```record
stage: 27.4
lane: core
seed: 56
source: sampler
tool: lean
kind: value
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 103
---
Given angle(l,m)=121° and angle(n,p)=167°, recompute directed_angle(x)=angle(l,m)-angle(n,p) mod 180.
<|tool|>lean
import Mathlib
theorem t : (121 - 167 : ℤ) % 180 = 134 := by
  decide +kernel
<|/tool|>
<|A|>134<|/A|><|endoftext|>
```

### 5.42 27.5 (verdict)

```lane
stage: 27.5
lane: core
tool: lean
kind: verdict
type: concyclic(A,B,C,D) => label
type: not_concyclic(A,B,C,D) => label
op: concyclic_four(n1, n2, n3, n4, n5, n6, n7, n8)
```

```record
stage: 27.5
lane: core
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 196
---
Recompute the directed-angle concyclicity criterion for A=[0, 0], B=[4, 0], C=[4, 10], D=[0, 10] and decide.
<|tool|>lean
import Mathlib
theorem t : ∃ Q : EuclideanSpace ℝ (Fin 2), ∀ P ∈ [!₂[4, 0], !₂[4, 10], !₂[0, 10]], dist P Q = dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) Q := by
  refine ⟨!₂[2, 5], ?_⟩
  norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>concyclic(A,B,C,D)<|/A|><|endoftext|>
```

```record
stage: 27.5
lane: core
seed: 4
source: sampler
tool: lean
kind: verdict
tokens: 242
---
Given A=[0, 0], B=[10, 0], C=[10, 4], D=[-2, 1], decide concyclicity through the directed angles and the determinant leaf.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ Q : EuclideanSpace ℝ (Fin 2), ∀ P ∈ [!₂[10, 0], !₂[10, 4], !₂[-2, 1]], dist P Q = dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) Q := by
  rintro ⟨Q, h1⟩
  simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_inj, add_nonneg, sq_nonneg] at h1
  linarith [h1.1, h1.2.1, h1.2.2]
<|/tool|>
<|A|>not_concyclic(A,B,C,D)<|/A|><|endoftext|>
```

```record
stage: 27.5
lane: core
seed: 202
source: sampler
tool: lean
kind: verdict
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 260
---
Decide concyclic(A,B,C,D) via dang(CA,CB)=dang(DA,DB) for A=[0, 0], B=[19, 1], C=[16, 14], D=[0, 14].
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ Q : EuclideanSpace ℝ (Fin 2), ∀ P ∈ [!₂[19, 1], !₂[16, 14], !₂[0, 14]], dist P Q = dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) Q := by
  rintro ⟨Q, h1⟩
  simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_inj, add_nonneg, sq_nonneg] at h1
  linarith [h1.1, h1.2.1, h1.2.2]
<|/tool|>
<|A|>not_concyclic(A,B,C,D)<|/A|><|endoftext|>
```

### 5.43 27.6 (verdict)

```lane
stage: 27.6
lane: core
tool: lean
kind: verdict
type: cyclic(ABCD) => label
type: not_cyclic(ABCD) => label
op: cyclic_on_circle(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11)
```

```record
stage: 27.6
lane: core
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 187
---
Decide whether ABCD is cyclic via a common circumcircle for O=[9, -7], r²=29, A=[7, -12], B=[8, -11], C=[4, -9], D=[7, -2].
<|tool|>lean
import Mathlib
theorem t : ¬ ∀ P ∈ [!₂[7, -12], !₂[8, -11], !₂[4, -9], !₂[7, -2]], dist P (!₂[9, -7] : EuclideanSpace ℝ (Fin 2)) ^ 2 = 29 := by
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>not_cyclic(ABCD)<|/A|><|endoftext|>
```

```record
stage: 27.6
lane: core
seed: 4
source: sampler
tool: lean
kind: verdict
tokens: 185
---
Do all four vertices of O=[0, -6], r²=113, A=[7, -14], B=[7, 2], C=[8, -13], D=[-8, 1] share one circumcircle? Decide.
<|tool|>lean
import Mathlib
theorem t : ∀ P ∈ [!₂[7, -14], !₂[7, 2], !₂[8, -13], !₂[-8, 1]], dist P (!₂[0, -6] : EuclideanSpace ℝ (Fin 2)) ^ 2 = 113 := by
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>cyclic(ABCD)<|/A|><|endoftext|>
```

```record
stage: 27.6
lane: core
seed: 15
source: sampler
tool: lean
kind: verdict
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 202
---
Do A, B, C, D in O=[-9, 7], r²=10, A=[-10, 4], B=[-8, 10], C=[-8, 3], D=[-10, 10] lie on a common circle? Evaluate the characterization.
<|tool|>lean
import Mathlib
theorem t : ¬ ∀ P ∈ [!₂[-10, 4], !₂[-8, 10], !₂[-8, 3], !₂[-10, 10]], dist P (!₂[-9, 7] : EuclideanSpace ℝ (Fin 2)) ^ 2 = 10 := by
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>not_cyclic(ABCD)<|/A|><|endoftext|>
```

### 5.44 27.8 (value)

```lane
stage: 27.8
lane: core
tool: lean
kind: value
type: int
hole-type: ℕ
op: power_of_point(n1, n2, n3, n4)
degenerate: n[0] * n[1] in n
```

```record
stage: 27.8
lane: core
seed: 1
source: sampler
tool: lean
kind: value
tokens: 94
---
Given equal secant products PA*PB=20*4 and PC*PD=8*10, certify cyclic(A,B,C,D) and compute the shared power of the point.
<|tool|>lean
import Mathlib
theorem t : 20 * 4 = 80 ∧ 8 * 10 = 80 := by
  decide +kernel
<|/tool|>
<|A|>80<|/A|><|endoftext|>
```

```record
stage: 27.8
lane: core
seed: 288
source: sampler
tool: lean
kind: value
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 105
---
Secants from P meet a circle so that PA=17, PB=17, PC=17, PD=17. Conclude cyclic(A,B,C,D) and report the common power PA*PB.
<|tool|>lean
import Mathlib
theorem t : 17 * 17 = 289 ∧ 17 * 17 = 289 := by
  decide +kernel
<|/tool|>
<|A|>289<|/A|><|endoftext|>
```

### 5.45 27.13 (value)

```lane
stage: 27.13
lane: core
tool: lean
kind: value
type: record
read: (t1,t2;t3,t4)=$0 => $0
hole-type: ℚ
wording: 1 2 3 4
op: cross_ratio(n1, n2, n3, n4)
```

```record
stage: 27.13
lane: core
seed: 1
source: sampler
tool: lean
kind: value
tokens: 108
---
Recompute, from the parameters t=(-7,-1,-6,6), the value of the cross-ratio.
<|tool|>lean
import Mathlib
theorem t : ((-7 - -6 : ℚ) * (-1 - 6)) / ((-7 - 6) * (-1 - -6)) = -7 / 65 := by
  norm_num
<|/tool|>
<|A|>(t1,t2;t3,t4)=−7/65<|/A|><|endoftext|>
```

```record
stage: 27.13
lane: core
seed: 196
source: sampler
tool: lean
kind: value
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 116
---
Evaluate the cross-ratio (t1,t2;t3,t4) for the parameters t=(-3,4,1,-7).
<|tool|>lean
import Mathlib
theorem t : ((-3 - 1 : ℚ) * (4 - -7)) / ((-3 - -7) * (4 - 1)) = -11 / 3 := by
  norm_num
<|/tool|>
<|A|>(t1,t2;t3,t4)=−11/3<|/A|><|endoftext|>
```

### 5.46 27.14 (verdict)

```lane
stage: 27.14
lane: core
tool: lean
kind: verdict
type: tangent => label
type: secant => label
type: disjoint => label
op: line_circle_position(n1, n2, n3, n4, n5, n6, n7)
```

```record
stage: 27.14
lane: core
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 212
---
Discharge the line-circle position leaf for p=[8, -6], q=[11, -6], center=[8, -8], r²=4.
<|tool|>lean
import Mathlib
theorem t (p q center : EuclideanSpace ℝ (Fin 2)) (h1 : p = !₂[8, -6]) (h2 : q = !₂[11, -6]) (h3 : center = !₂[8, -8]) : ((q 0 - p 0) * (center 1 - p 1) - (q 1 - p 1) * (center 0 - p 0)) ^ 2 - 4 * dist q p ^ 2 = 0 := by
  subst h1 h2 h3
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>tangent<|/A|><|endoftext|>
```

```record
stage: 27.14
lane: core
seed: 3
source: sampler
tool: lean
kind: verdict
tokens: 210
---
Decide the line-circle position for p=[8, 1], q=[5, 4], center=[8, 7], r²=37.
<|tool|>lean
import Mathlib
theorem t (p q center : EuclideanSpace ℝ (Fin 2)) (h1 : p = !₂[8, 1]) (h2 : q = !₂[5, 4]) (h3 : center = !₂[8, 7]) : ((q 0 - p 0) * (center 1 - p 1) - (q 1 - p 1) * (center 0 - p 0)) ^ 2 - 37 * dist q p ^ 2 < 0 := by
  subst h1 h2 h3
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>secant<|/A|><|endoftext|>
```

```record
stage: 27.14
lane: core
seed: 11
source: sampler
tool: lean
kind: verdict
tokens: 217
---
Close the line-circle position leaf (exact integer criterion) for p=[9, -2], q=[18, 1], center=[7, 4], r²=33.
<|tool|>lean
import Mathlib
theorem t (p q center : EuclideanSpace ℝ (Fin 2)) (h1 : p = !₂[9, -2]) (h2 : q = !₂[18, 1]) (h3 : center = !₂[7, 4]) : ((q 0 - p 0) * (center 1 - p 1) - (q 1 - p 1) * (center 0 - p 0)) ^ 2 - 33 * dist q p ^ 2 > 0 := by
  subst h1 h2 h3
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>disjoint<|/A|><|endoftext|>
```

```record
stage: 27.14
lane: core
seed: 204
source: sampler
tool: lean
kind: verdict
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 231
---
Classify the line through p=[-17, 15], q=[-19, 21], center=[-8, 8], r²=40 against the circle: tangent, secant, or disjoint?
<|tool|>lean
import Mathlib
theorem t (p q center : EuclideanSpace ℝ (Fin 2)) (h1 : p = !₂[-17, 15]) (h2 : q = !₂[-19, 21]) (h3 : center = !₂[-8, 8]) : ((q 0 - p 0) * (center 1 - p 1) - (q 1 - p 1) * (center 0 - p 0)) ^ 2 - 40 * dist q p ^ 2 = 0 := by
  subst h1 h2 h3
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>tangent<|/A|><|endoftext|>
```

### 5.47 27.15 (verdict)

```lane
stage: 27.15
lane: core
tool: lean
kind: verdict
type: cyclic(ABCD) ∧ tangent(A,⊙O) => label
type: cyclic(ABCD) ∧ ¬tangent(A,⊙O) => label
type: ¬cyclic(ABCD) ∧ tangent(A,⊙O) => label
type: ¬cyclic(ABCD) ∧ ¬tangent(A,⊙O) => label
op: concyclic_and_tangent(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13)
```

```record
stage: 27.15
lane: core
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 377
---
Discharge the full two-leaf configuration decision (concyclic + tangent) for A=[0, 0], B=[4, 0], C=[4, 10], D=[0, 10], O=[2, 5], r²=29, T=[-3, 3].
<|tool|>lean
import Mathlib
theorem t (A O T : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : O = !₂[2, 5]) (h3 : T = !₂[-3, 3]) : (∃ Q : EuclideanSpace ℝ (Fin 2), ∀ P ∈ [!₂[4, 0], !₂[4, 10], !₂[0, 10]], dist P Q = dist A Q) ∧ ((T 0 - A 0) * (O 1 - A 1) - (T 1 - A 1) * (O 0 - A 0)) ^ 2 - 29 * dist T A ^ 2 ≠ 0 := by
  subst h1 h2 h3
  refine ⟨?_, by norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]⟩
  refine ⟨!₂[2, 5], ?_⟩
  norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>cyclic(ABCD) ∧ ¬tangent(A,⊙O)<|/A|><|endoftext|>
```

```record
stage: 27.15
lane: core
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 364
---
Decide the cyclic and tangent-at-A leaves and combine them for A=[0, 0], B=[4, 0], C=[4, 4], D=[0, 4], O=[2, 2], r²=8, T=[-2, 2].
<|tool|>lean
import Mathlib
theorem t (A O T : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : O = !₂[2, 2]) (h3 : T = !₂[-2, 2]) : (∃ Q : EuclideanSpace ℝ (Fin 2), ∀ P ∈ [!₂[4, 0], !₂[4, 4], !₂[0, 4]], dist P Q = dist A Q) ∧ ((T 0 - A 0) * (O 1 - A 1) - (T 1 - A 1) * (O 0 - A 0)) ^ 2 - 8 * dist T A ^ 2 = 0 := by
  subst h1 h2 h3
  refine ⟨?_, by norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]⟩
  refine ⟨!₂[2, 2], ?_⟩
  norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>cyclic(ABCD) ∧ tangent(A,⊙O)<|/A|><|endoftext|>
```

```record
stage: 27.15
lane: core
seed: 4
source: sampler
tool: lean
kind: verdict
tokens: 417
---
Decide concyclicity and tangency-at-A, then assemble the two leaves: A=[0, 0], B=[10, 0], C=[10, 4], D=[1, 2], O=[5, 2], r²=29, T=[-2, 5].
<|tool|>lean
import Mathlib
theorem t (A O T : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : O = !₂[5, 2]) (h3 : T = !₂[-2, 5]) : (¬ ∃ Q : EuclideanSpace ℝ (Fin 2), ∀ P ∈ [!₂[10, 0], !₂[10, 4], !₂[1, 2]], dist P Q = dist A Q) ∧ ((T 0 - A 0) * (O 1 - A 1) - (T 1 - A 1) * (O 0 - A 0)) ^ 2 - 29 * dist T A ^ 2 = 0 := by
  subst h1 h2 h3
  refine ⟨?_, by norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]⟩
  rintro ⟨Q, h4⟩
  simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_inj, add_nonneg, sq_nonneg] at h4
  linarith [h4.1, h4.2.1, h4.2.2]
<|/tool|>
<|A|>¬cyclic(ABCD) ∧ tangent(A,⊙O)<|/A|><|endoftext|>
```

```record
stage: 27.15
lane: core
seed: 10
source: sampler
tool: lean
kind: verdict
tokens: 423
---
Close the full mixed geometry configuration (decide each leaf) for A=[0, 0], B=[14, 0], C=[14, 16], D=[-2, 17], O=[7, 8], r²=113, T=[-7, 8].
<|tool|>lean
import Mathlib
theorem t (A O T : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : O = !₂[7, 8]) (h3 : T = !₂[-7, 8]) : (¬ ∃ Q : EuclideanSpace ℝ (Fin 2), ∀ P ∈ [!₂[14, 0], !₂[14, 16], !₂[-2, 17]], dist P Q = dist A Q) ∧ ((T 0 - A 0) * (O 1 - A 1) - (T 1 - A 1) * (O 0 - A 0)) ^ 2 - 113 * dist T A ^ 2 ≠ 0 := by
  subst h1 h2 h3
  refine ⟨?_, by norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]⟩
  rintro ⟨Q, h4⟩
  simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_inj, add_nonneg, sq_nonneg] at h4
  linarith [h4.1, h4.2.1, h4.2.2]
<|/tool|>
<|A|>¬cyclic(ABCD) ∧ ¬tangent(A,⊙O)<|/A|><|endoftext|>
```

```record
stage: 27.15
lane: core
seed: 173
source: sampler
tool: lean
kind: verdict
note: the largest record over the admitted draws of seeds 1-400 (STYLE §9)
tokens: 431
---
Decide concyclicity and tangency-at-A, then assemble the two leaves: A=[0, 0], B=[16, 0], C=[16, 18], D=[-2, 19], O=[8, 9], r²=145, T=[-11, 8].
<|tool|>lean
import Mathlib
theorem t (A O T : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : O = !₂[8, 9]) (h3 : T = !₂[-11, 8]) : (¬ ∃ Q : EuclideanSpace ℝ (Fin 2), ∀ P ∈ [!₂[16, 0], !₂[16, 18], !₂[-2, 19]], dist P Q = dist A Q) ∧ ((T 0 - A 0) * (O 1 - A 1) - (T 1 - A 1) * (O 0 - A 0)) ^ 2 - 145 * dist T A ^ 2 ≠ 0 := by
  subst h1 h2 h3
  refine ⟨?_, by norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]⟩
  rintro ⟨Q, h4⟩
  simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_inj, add_nonneg, sq_nonneg] at h4
  linarith [h4.1, h4.2.1, h4.2.2]
<|/tool|>
<|A|>¬cyclic(ABCD) ∧ ¬tangent(A,⊙O)<|/A|><|endoftext|>
```

## 6. Contract check

**What the question fixes.** In every record lane the statement is a function of
the values the clean templates show plus the lane's fixed template (§5); the
proof text is fixed per lane (§9), with the residue order, the simp list and
the witness given by rule. The choices below are made by the generator or by
this design and are not in the question.

| # | choice | where | disclosed? | resolution |
|---|---|---|---|---|
| 1 | 26.9 descent unroll depth ∈ {1, 2, 3} and hypothesis name (fixed at 1 and `H_sol` since 2026-11-06) | `proof_machinery.py:1060-1061` | no | DSL-only. The Lean body is one strong induction (C-11) and does not depend on the depth: the same question gives the same body. §8 B-14 |
| 2 | 24.12 vertex A=(0,0) | trace `given:` only | no | blocks: beside (§8 B-3) |
| 3 | 25.13 positivity and coprimality in T7/T8; 26.9 positivity in T5 | question templates | no | template exclusion (§8 B-2) |
| 4 | the witness of a positive verdict or claim record | Lean only | n/a | the smallest: (√D, 1); (0, 0) for 26.10 `zero_measure_reject` |
| 5 | lpd as `n / Nat.minFac n` | Lean only | n/a | fixed (pilot choice 5) |
| 6 | DSL mod notation to Lean | Lean only | n/a | `%` over ℤ (STYLE A.2, pilot C-7) |
| 7 | conjunct order in 24.2, 24.11, 24.15, 26.12 | Lean only | n/a | the order of the answer string, then the theorem |
| 8 | carrier of 24.15 | Lean only | n/a | ℚ, because over ℤ `raw ↔ k * x = m` holds for every (k, m) with no integer root; ℚ pins m/k |
| 9 | the verdict of 25.6, 25.13, 26.9, 27.x | computed from the numbers | yes (the numbers) | a verdict table over the template group (STYLE §5.3); 25.6 a `value verdict` table |
| 10 | 25.13, 26.9, 27.2, 27.3 lane inside a shared template | computed from the numbers or coordinates | yes | the lane is the verdict; one lane block per group, `record` for both members |

**Claim-echo lanes.** 24.1, 24.3, 24.6, 24.14, 25.1-25.3, 25.7-25.9 and
25.15 state their claim in the question, so the `<|A|>` repeats it. (24.7,
26.2 and 26.3 left this list on 2026-11-06: 24.7 answers the derived square form,
and 26.2 and 26.3 state the sum or recurrence and ask for the closed form.) Their prediction is in the `have` lines (the QR table, k², the split, the
base value). This is legal under the contract (the shape is fixed), but
`tool/answer_acc` measures nothing on them (§10 Q-1).

**26.9 and 25.13 depth independence.** 26.9's DSL depth was random
until 2026-11-06 (B-14; now one descent step), and no Lean record depends on a DSL depth: the negative body is one strong
induction over x (26.9) or one prime-divisor argument (25.13), whatever the
DSL unrolls.

## 7. Phrase classes

The interim bank of STYLE §2.1 applies. Exclude for this family:

| phrase kind | example | why |
|---|---|---|
| names a tactic | "Prove it with omega." | fixes a proof shape the lane's template may not use |
| names a proof method | "Prove it by contradiction in Lean." | contradicts 25.8/25.9, whose proof is negation introduction, not RAA (C-10) |
| statement-only | "State it in Lean without proof." | the verifier needs a proof |
| one-line or short | "a short Lean proof" | 24.11, 26.2, 26.9 and 27.x are multi-line |

"State and prove the answer as a Lean theorem" reads oddly after a claim-echo
question, but it is still correct. The questions already name the method in
many templates, which is correct (Pretraining contract, 2026-07-26); the phrase
must not add a second method.

## 8. Beside-stage requirements

Old stages are never edited (R1). Observed 2026-09-26 at `451bb92` plus the
working tree, over seeds 1-400 (template ids from a monkeypatched `_question`
that records the drawn index; spun and raw questions were equal on 284 checked
draws).

| # | stages | requirement for the sibling | evidence | blocks? |
|---|---|---|---|---|
| B-1 | 24.1, 24.2 | No template may forbid the proof the tool channel gives ("do not prove", "without proving", "leave the proof for later") | 24.1 T2/T4/T5/T7, 24.2 T1/T2/T3/T5/T6/T8; seed 2 of 24.1: "... without proving it." | does not block (template exclusion) |
| B-2 | 24.3, 24.5, 24.7, 24.10, 24.15, 25.12, 25.13, 26.2, 26.3, 26.5, 26.9 | Every template states every fact the statement needs: the hypothesis, the bounds, the domain, the body, the normal form, the equation, positivity and coprimality, what S sums, what lpd means | 24.7 T4 "Discharge the eigenvariable scope for the universal claim n^4>=0" (no domain); 26.5 T2 "n -> n - lpd(n)" (lpd undefined) | does not block (template exclusion) |
| B-3 | 24.12 | The question states A=(0,0). The context is a triangle, not a cyclic quadrilateral (`theorem_context=cyclic_quad` with three points, pilot D-6) | seed 1 trace line 0 has `A=(0,0)`; no template has it | **blocks** (beside) |
| B-4 | 24.13 | The question states the hypothesis k∣n that the reduction uses | no template states it; seed 1 "Certify the backward reduction of n^2==0 mod 121 to a sufficient subgoal, k=11." | **blocks** (beside) |
| B-5 | 25.5 | The question fixes the witness: the least n that makes n²+n+k composite | every template asks for "one composite value"; the DSL answers n=k, and any n ≡ 0, −1 (mod k) also works | **blocks** (beside) |
| B-6 | 26.10 | One template bank for all three lanes, with the premises (positivity, coprimality) stated as data | `zero_measure_reject` templates say "positivity premise is dropped", `square_multiplier_reject` T8 says "because 64 is a perfect square" | **blocks** (beside) |
| B-7 | 26.11 | The question gives the quadratic and asks for its roots | T1/T2/T4/T5/T6/T8 print the roots; T3/T7 ask for a sum and product the equation states | **blocks** (beside) |
| B-8 | 26.12 | The question names the measure (a+b) and the order of the new pair (b, a') | seed 1 T5 "flip the root in a and verify the measure drops": neither is defined | **blocks** (beside) |
| B-9 | 26.14 | The question does not state the smallest prime factor | T1 "composite 455 jumps to its factor 5"; every template prints `{a}` | **blocks** (beside) |
| B-10 | 24.8 | The question fixes the witness | only T2 names n=k; T4 "Find and certify a witness n" admits many | does not block (T2 kept) |
| B-11 | 24.9 | The answer is a true, pinned claim, not the negated target used as an assumption | answer `n^2 mod 121!=0` is false under k∣n | **blocks** (none) |
| B-12 | 25.11, 26.8, 25.14, 26.7 | The question does not print the answer (m=a·b, N, z) | 25.11 seed 1 "m=44=11*4" → `11 \| 44`; 25.14 T1-T3 print N; 26.7 T2/T7/T8 print z | **blocks** 25.11, 26.8 (none); does not block 25.14, 26.7 (template exclusion) |
| B-13 | 26.6 | The board and the colouring are stated, and the answer is not −(removed cells) | seed 5 "32 cells with 4 cells ... removed" → `phi_end=-4` | **blocks** (none) |
| B-14 | 26.9 | The descent depth and hypothesis name are fixed by the question or removed (pilot D-1) | seeds 1 and 2: same question, different traces; met by the old generator on 2026-11-06 (depth 1, `H_sol`, W-DSLB) | does not block (DSL-only; C-11) |
| B-15 | 26.9 | The descent lane draws more than D=2 (pilot D-9) | 177/177 clean `even_descent` draws have D=2 | does not block |
| B-16 | 27.8 | PA ≠ PB on one secant; T1 does not presuppose the circle it concludes (pilot D-7) | seed 2: PA=PB=PC=PD=4 | does not block |
| B-17 | 25.13 | The square lane's `given:` keeps gcd(x,y)=1, and the family x=ky is replaced by the coprime witness (pilot D-8) | seed 5 | does not block |
| B-18 | 25.3 | The `given:` line does not list the target as a precondition (pilot D-10) | seed 1 line 0 | does not block |
| B-19 | 24.11 | The trace shows √(ab) = pq before 2√(ab) (pilot D-11) | seed 1 line 6 | does not block |
| B-20 | 25.13, 26.9 | A yes/no question is answered yes/no (pilot D-12); the record's verdict table carries the answer | seed 5 "Does x^2=49y^2 admit ...?" → `descent invalid` | does not block |
| B-21 | 27.4 | T1 defines `dang` (pilot D-13) | seed 1 "Compute dang x = ..." | does not block |
| B-22 | 26.13 | A sibling mixes minimal and non-minimal pairs under one template. Constant-lane test (STYLE §6.3): both outcomes have a pinning statement, so the lane is `beside`. Not minimal: `∃ a < s, ∃ b < s, a + b < a0 + b0 ∧ a ^ 2 + b ^ 2 = k * (a * b + 1)` with the Vieta-flip witness; minimal: its negation by `decide +kernel` (bounded search over sums below s). No same-substage lane has this shape, so `fold into` does not apply | 400/400 draws answer `(a,b) is not minimal` | **blocks** (beside) |
| B-23 | 26.7 | The `descent_step:` line states the witness w > y0 instead of `parent=68; child=0` (a measure z−y0 the question never defines) | seed 1 line 4 | does not block (DSL-only) |
| B-24 | 27.2, 27.3, 27.7 | Lanes that are told apart only by point names share one template with the other verdicts | 27.2 `on_circle` always prints O, r²; 27.7 prints "similar ... (orientation-reversing)" | **blocks** (none) |
| B-25 | 27.10 | The question does not name the theorem that fixes the sign | "(menelaus)" → `= -1` in every draw | **blocks** (none) |
| B-26 | 25.4 | The answer is a checkable value (the truth value, or a witness), not the NNF spelling | `not(forall n:Int, n^2>=38)` → `exists n:Int, n^2<38` | **blocks** (none) |
| B-27 | 24.3 | The answer answers the question (dependency edges), not the lemma L1 (pilot D-3) | seed 3 | does not block |
| B-28 | 24.1, 24.3 | k² is not in the question when k² is the value (pilot D-2) | 24.1 T1/T3/T6/T8 print k² | does not block (claim-echo) |
| B-29 | 27.9 | The answer is a value or a pinned relation instance, not a theorem name | `AC·BD=AB·CD+BC·DA` | **blocks** (none) |
| B-30 | 27.2 `on_circle` | One template asks whether P lies on the circle (O, r²), and the sibling draws points on and off the circle. Both verdicts have a statement: `dist P O ^ 2 = r²` and its negation (NONE-LANES-1, both kernel-checked) | 81/81 draws answer `on_circle(P,O)`; the label is fixed by the names O, r², P | **blocks** (beside) |
| B-31 | 27.2 `foot` | One template asks whether F is the foot of the perpendicular from Q to line AB, and the sibling draws feet and non-feet. Both verdicts have a statement: the cross and dot conditions and their negation (NONE-LANES-1) | 79/79 draws answer `foot(F,Q,AB)` | **blocks** (beside) |
| B-32 | 27.2 `midpoint` | One template asks whether M is the midpoint of AB, and the sibling draws midpoints and other points. Both verdicts have a statement: `M = midpoint ℝ A B` and its negation (NONE-LANES-1). Not merged into the on_line/between template, because a midpoint is also between (a hidden precedence) | 72/72 draws answer `midpoint(M,A,B)` | **blocks** (beside) |
| B-33 | 25.2 | The question fixes the number, order and kinds of the hypotheses, so one lane template states every draw. Today the list has 3-5 entries in any order with per-draw variable names, and the answer is the position of the clashing pair, so a fixed order makes the answer constant. The honest fix is a template slot for a binder list (STYLE amendment, see the report), not a sibling | 281 distinct signature shapes in 400 draws | **blocks** (none) |
| B-34 | 25.6 | Closed in v2.1: STYLE §5.3 lets one lane block carry a value outcome and a label (`value verdict`), so the 193/400 no-solution draws are admitted as `no solution` verdict records beside the T-CRT value records. v2 dropped them with `degenerate: a == 'no solution'`, a predicate that read the answer. No sibling is needed | 193/400 draws answer `no solution` | no (closed) |
| B-35 | 27.6 | The question asks whether A, B, C, D have a common circle without giving (O, r²), or asks whether all four lie on the given circle. Today it gives O and r² and asks "cyclic via a common circumcircle"; the record states membership on ⊙(O, r²), which equals "no common circle" only because three vertices are on ⊙(O, r²) in every draw | 400/400 draws: three of the four points satisfy `dist P O ^ 2 = r²` | does not block (shadow named) |
| B-36 | 27.8 | No secant length is 1. With PC=1 the question prints PD = PA·PB, the answer (REVIEW-1 M-2) | 114/400 draws; seed 6 "PC=1, PD=170" → `170` | does not block (degenerate) |

| B-37 | 24.1, 24.3, 24.4, 24.5, 24.7, 25.1, 25.3, 25.7, 25.9, 26.3 (`core`) | The sibling draws a wide instance space (DIVERSITY-1 H4). Target over seeds 1-4,000: at least 200 distinct instances per lane, where the parameter range allows it. One-parameter lanes: k from 2 to 201 (24.1, 24.3, 24.4, 24.5), c from 1 to 200 (26.3), odd c from 1 to 399 (25.7). 24.7: even exponents 2 to 40 with the 6 variable names, 120 instances (the proof `positivity` does not read the exponent, so a wider range adds no signal). Residue-table lanes: 25.1 every m ≤ 20 where −1 is a non-residue (14 moduli; today 6, and 8 and 9 are missing), 25.3 every non-residue t of every m ≤ 13 (43 pairs). Their proof lists the residue table, so a record grows with m. Estimated tool records, built from the lane template and counted with the SmolLM2 tokenizer (the m = 11 estimate equals the seed-1 record, 378): 25.1 m = 20 505 tokens, m = 24 562, m = 30 729; 25.3 m = 13 414. The DSL trace also lists the residues, and a DSL record must stay under 512 tokens (its length at m > 12 is not measured), so the sibling author checks the DSL channel at the bound; these lanes cannot reach 200 instances without leaving the stage's modulus range. 25.9 already draws every non-residue of 8 and 9 (10 pairs, complete); its sibling adds question frames, not instances. The statuses do not change for this requirement | distinct DSL answers over seeds 1-4,000, W2D 2026-09-26: 24.1 11, 24.3 11, 24.4 11, 24.5 11 (k from 2 to 12), 24.7 12, 25.1 6, 25.3 8, 25.7 8, 25.9 10, 26.3 9 (c from 1 to 9); every draw of the stage lands on these lanes | does not block |
The beside records in §5 carry the corrected question for B-3 to B-9, B-22 and
B-30 to B-32.

## 9. Conventions

The pilot conventions C-1 to C-16 are settled in STYLE Appendix A.2 (C-15
rejected: hypotheses are `h1..hn`, `ih`). Two pilot rules change here:
C-12's closing `simp only [...]; norm_num` becomes `decide +kernel`, because
the iterate is a closed decidable proposition over ℕ (STYLE §5.5), and the
same holds for every closed ℕ/ℤ goal in this family (`Nat.minFac`,
`Nat.Prime`, set membership over literals, `%` arithmetic). Family rules
STYLE does not fix:

- **F-1. An unstated domain takes the DSL's declared domain.** ℤ for the formal-atom
  and refutation stages (`domain=Int` in the trace), ℝ for 24.2 and 24.11 (√, a real
  inequality). Every numeric conjunct carries the carrier: 24.2 writes
  `(2 : ℝ) * x * y`, because a bare `2 * 21 * 8 = 336` elaborates in ℕ (the
  v2 probe found this through `u`, whose hole type is ℝ). Rejected: ℕ for 25.x
  residue claims, which changes the claim.
- **F-2. Claim variables are signature binders, with no leading ∀,** except in
  24.7, where introducing the ∀ is the stage.
- **F-3. `(a^2+b^2)/(ab+1)=k` is stated with the denominator cleared,**
  `a ^ 2 + b ^ 2 = k * (a * b + 1)`. Rejected: ℚ division, which needs a
  nonzero side condition.
- **F-4. The second root is pinned as a singleton set** `{a : ℤ | a ≠ a0 ∧ ...} = {a'}`,
  proved by factoring `(a - a') * (a - a0) = 0`; `u` is
  `Set.singleton_eq_singleton_iff.1`.
- **F-5. Coordinate geometry (v2, Shortener-1).** A point used more than once
  in the statement is an `EuclideanSpace ℝ (Fin 2)` binder with
  `h : P = !₂[x, y]`; a point used once is an inline literal (L68). Squared
  distance has one form, `dist X Y ^ 2` (27.1, 27.2, 27.6, 27.14, 27.15), never
  the coordinate sum. Concyclicity of four points is
  `∃ Q : E, ∀ P ∈ [B, C, D], dist P Q = dist A Q` (27.5, 27.15), proved by the
  circumcentre as witness, refuted by expanding the three equations and
  `linarith`. Membership on a circle the question declares is
  `dist P O ^ 2 = r²` (27.1, 27.6, 27.2 `on_circle`). The proof is
  `subst h1 ...` and one `norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]`.
  Rejected: the v1 `have` lines that carried each computed value
  (`have h4 : <det> = -30`): the kernel computes them, they add about 60-150
  tokens per record, and with them 27.15 reached 517 tokens. Rejected:
  Mathlib `Collinear`/`Concyclic`/`Sbtw`, whose proofs change with the
  instance. Rejected for 27.15: "all four on ⊙(O, r²)", which is weaker than
  the verdict the label names (Shortener-1).
- **F-6. Verdict lanes.** A lane whose DSL answer takes two or more labels over
  its draws, or whose template group draws two or more labels (STYLE §5.3), is
  kind `verdict` with a table; 25.6, which draws values and one label, is
  `value verdict`. `P` / `¬ P` tables need no refutation (25.13, 26.9, 27.5,
  27.6, 26.13 beside, 27.2 beside lanes);
  other tables refute every other label at the record's instance by
  specializing both statements (`h9 _ _ _ rfl rfl rfl`, `t _ _ _ rfl rfl rfl`)
  and closing with `tauto` (27.1, 27.15), `linarith` (27.14) or `norm_num`
  (27.2 `on_line`/`between`, 27.3 `perpendicular`/`parallel`). A 27.1 label
  is the whole classification (all three checks), so each label's statement is
  a full description of the instance and the refutation is propositional. A
  lane that draws one label and whose template group draws no other is a copy
  (L53): it is `beside` or `none`, never a `claim` record.
- **F-7. 24.15 is stated over ℚ** as
  `(∀ x : ℚ, raw ↔ k * x = m) ∧ (m : ℤ).gcd k = 1 ∧ (0 : ℤ) < k`. The iff pins
  m/k and the gcd and sign conjuncts pin (k, m). `(m : ℤ).gcd k` is one form
  for both signs of m (v1 needed `Int.gcd k (-9)` and `Int.gcd k 9`). A k=1
  answer (`x==-4`) keeps `1 * x`. The lane lists one template per way the
  question writes an x coefficient (`#k * x`, `x`, `-x` on each side) and per
  sign of each constant (`+ #2`, `- #2`), 28 templates in all (7 coefficient
  pairs, `x`/`x` and `-x`/`-x` cannot be drawn because a ≠ c, times 4 sign
  pairs). The question has no `$…$` span, so an operator slot `@k` has no `oN`
  to bind; the sign is fixed text and a `bind:` line selects it by a regex over
  the question (v2.2).
- **F-8. The 24.6 and 24.14 simp list follows pilot C-6** (lemmas by the symbols
  of the statement). One signature template per claim shape of the pool.
  v2.2: every residue case split whose modulus varies with the instance
  (24.6, 25.1, 25.3, 25.8, 25.9, 25.15) is one text, `interval_cases hN : n %
  m` over the bounds `Int.emod_nonneg` and `Int.emod_lt_of_pos`, then the C-6
  simp. v2.1 wrote the residue disjunction out (`n % 9 = 0 ∨ … ∨ n % 9 = 8`),
  whose length is a function of m, so the tactic lines were not one text per
  lane (L83). The fixed parity and mod-3 leaves of 24.14 and 25.7 keep their
  written disjunctions, which do not vary.
- **F-9. The pair order of a 26.12 answer is (b, a')**, and every part is a
  hole (b, a', a0+b, b+a'): `(#3 : ℤ) = ?1` pins b, and the measure after is
  `?1 + ?2`, the sum of the new pair. v2.1 read b and dropped it
  (`read: ($0, $1) with measure $2->$3 => ($1, $2, $3)`), so a wrong b in the
  guess was never compared (REVIEW-2 B-4, L88). 26.14 had the same defect
  (`read: $0->$1 => $1`); it now reads both parts, `#1 = ?1 ∧ Nat.minFac #1 =
  ?2 ∧ ?2 < ?1`, the descent from ?1 to ?2.
- **F-10. A hole that is a function of a binder is pinned through a closed
  coefficient.** 24.4 states `... = ?1 * a * b` with hole `4 * k` (a closed
  term, `u` specializes a = b = 1; v2.2 renders the hole as its value,
  `44 * a * b` for the answer `4*11*a*b`, because the holes are derived from
  the guess, STYLE §8.4.5); 24.10 states `3 + ?1 + x + ?1` with hole k (its
  `read:` pattern `3+$0+x+$0` repeats the capture, so both copies of k in the
  guess are compared, REVIEW-2 B-4)
  (`u` instantiates the function by its definition and x = 0, for either binder
  order). Rejected: a hole `4 * k * a * b`, which is not closed, so `u` cannot
  be stated.
- **F-11. Extremum over a stated set.** 26.1 and 26.7 state
  `IsLeast {(m0 : ℤ), ...} v` and `IsGreatest {(m0 : ℕ), ...} z` on the set
  literal, proved by `constructor <;> simp [lowerBounds]` (or `upperBounds`).
  The v1 extra conjunct `¬ IsGreatest y0` of 26.7 is dropped: `IsGreatest`
  pins z alone. 25.10 and 26.5 use the set-builder form `{v : ℕ | ...}` (L49).
- **F-12. Coprimality is `Nat.gcd x y = 1`** (25.13, 26.10), not
  `Nat.Coprime x y`, so a question that writes gcd(x,y)=1 has its 1 in the
  statement (L31).
- **F-14. `wording:` numbers, with their reasons.** 24.14 `3`: the "mod-3
  leaf" names the case split, not a given. 25.10 `1`: T5 says "(1 means no
  collision is forced)". 26.7 `0`: the digit of the name `y0`. 27.13
  `1 2 3 4`: the subscripts of `t1..t4`. The last two exist because the
  question-number reader counts the digit of an identifier as a number (linter
  bug, reported); the Lean-side reader does not.
  25.7 and 25.15 `1`: the labels H1/H2 of 25.15, and "mod 2==1", which is the
  word "odd" of the lane's other templates; the statement `2 ∣ n * (n + c)`
  is its refutation.
- **F-15. 25.1 templates T1/T5/T7 state the reduced residue** ("by reducing
  to n^2==10"). Their statement adds that claim as a second conjunct,
  `(n ^ 2 + 1) % m ≠ 0 ∧ n ^ 2 % m ≠ m - 1`, closed by the residue table and
  one `omega`. It is the work the question asks for, and it grounds the
  number (L31). Rejected: excluding the three templates (156 clean draws).
- **F-13. 25.6 is T-CRT over ℕ with the guard** (STYLE §5.6):
  `(∀ x : ℕ, x % m1 = a ∧ x % m2 = b ↔ x % l = c) ∧ c < l`, with the
  guarded `u` of the STYLE fixture lane `16.9 compatible_pair
  incompatible_pair`. An incompatible system is the label `no solution`,
  `∀ x : ℕ, x % m1 = a ∧ x % m2 = b ↔ False`, in the same block. The guard
  costs 29 tokens on the largest value record (113 → 142, seed 56); without
  it the value statement is true at a no-solution instance for every `c ≥ l`
  (STYLE §5.3), and the `refute: (value)` check fails.
- **F-16. A named object used once is written in place** (STYLE §5.2). 26.2
  and 26.3 bound `S` with `h1 : ∀ n, S n = ∑ ...` and used `S` once in the
  statement. v2.1 writes the sum in place: `∀ n : ℕ, 1 ≤ n → ∑ i ∈
  Finset.range n, (a + d * (i : ℚ)) = ...`. The proof is the same induction
  with `Finset.sum_range_succ` in place of the `S` step lemma. It saves 106
  and 87 tokens on the largest records (299 → 193, 261 → 174), and the
  signature carries no hypothesis, so it needs no `witness:`.
- **F-18. A set whose elements form a thousands group (v2.2, closed by S22
  2026-09-27).** The question reader takes `93,189` in `S={22,44,93,189}` as
  one number with the parts 93 and 189 (STYLE §8.4.2), and a run reference
  `qN..qM` joins the merged readings, so a `##k` slot filled `{22, 44, 93189}`.
  The merged fill was worse than a failure: it matched L31 through the merged
  reading, and its Lean probe checked, because the least element of
  `{116106, 75, −53, …}` is still −53. v2.2 adds the parts run `pN..`
  (STYLE §8.4.3): each comma group is read as its parts. 26.1 binds
  `##1=p1..` and 26.7 `##1=p1..-1` (or `p2..` on the "Show y0" template), and
  both state the set as `({##1} : Set ℤ)` / `({##1} : Set ℕ)` (§5.6: a run
  cannot ascribe its first element). Every draw now fills: 26.1 had 157/400
  and 26.7 248/255 admitted draws unbound before.
- **F-17. Shorter proofs of v2.1.** 24.1 is `simpa using pow_dvd_pow_of_dvd
  h1 2` (158 → 119 tokens): the claim `k² ∣ n²` is the lemma `a ∣ b → a ^ 2
  ∣ b ^ 2`, and `simpa` evaluates `k ^ 2`. 24.3 keeps its `have` line,
  because the `have` states its answer `n^2=k²*m^2`. The coprime descent of
  25.13 and 26.10 ends with `Nat.eq_one_of_dvd_coprimes` (−18 tokens), and
  the 26.9 descent proves `0 < z` by `nlinarith` in place of a 4-line case
  split (−40 tokens). 24.5 keeps its two `have` lines: `constructor <;>
  nlinarith` fails on the cube (checked on the 3070), which needs the square
  bound as a hypothesis.

## 10. Open questions for the maintainer

- **Q-1. Claim-echo lanes** (§6). Admit them as `claim` records and exclude them
  from `tool/answer_acc`? STYLE adopts the kind; the metric rule is not in STYLE.
- **Q-2. 24.1 and 24.2.** Only some templates forbid a proof, so this file
  keeps them `record` with the forbidding templates excluded (STYLE §6.4).
- **Q-3. The bound variable `t`.** STYLE §5.2 says bound variables take the
  question's names, and "never `t`". 24.7 draws `t` as its variable. This file
  keeps the question's name; Lean accepts a binder `t` inside `theorem t`.
- **Q-4. 27.9 as a claim.** Ptolemy instances here are axis-parallel rectangles
  with integer lengths, and Stewart instances have B, C, D on the x-axis, so a
  claim record per theorem is possible. The answer is still the theorem's
  name. `none` or a claim record?
- **Q-5. 26.10 `zero_measure_reject`.** The beside record proves
  `∃ x y : ℤ, x ^ 2 = D * y ^ 2` by ⟨0, 0⟩: true, pinned, and a little thin.
  Keep, or make the zero lane `none`?
- **Q-6. 25.2 (decided in STYLE v2.1 §13 item c).** No binder-list slot:
  it would blind L32 to the hypotheses, and no statement over such a list
  pins the answer. 25.2 stays `none` (§8 B-33).

## 11. Not verified

- v2.2 (W-PM, 2026-09-27): the lint run with Lean checked every record and one probe per (outcome, `bind:` line, question template). EMT's full admission run (seeds 1-400, Lean) admitted every draw of the v2.2 blocks except the L84 draws of 26.1 and 26.7 and two defects fixed after it (24.10 bind line, 24.15 hole type). The beside lanes' negative outcomes of 27.2 (`¬on_circle`, `¬foot`, `¬midpoint`) have `proof:` lines but no record, so no Lean run checked them. The prose of §1-§4 and the token table keep their v2.1 figures.

- Every record in §5 is kernel-checked by the lint run with Lean, with its `u`
  or its refutations. Beyond the records, a probe kernel-checked, per lane, the
  first draw of every signature template and verdict label plus the largest
  draw (114 draws, with `u` and refutations). The other admitted draws were
  built and matched against the lane templates in Python (0 errors, 0
  mismatches over seeds 1-400), not kernel-checked.
- The verdict of every 27.x draw was recomputed in Python from the
  coordinates and asserted equal to the DSL answer on every draw of 27.1,
  27.2 (on_line, between), 27.3 (perpendicular, parallel), 27.5, 27.6, 27.14
  and 27.15 in seeds 1-400 (the builders assert it).
- v2.1 (W2D): the bodies that changed (24.1, 24.13 beside, 25.6, 25.13
  `coprime_descent`, 26.2, 26.3, 26.9 `even_descent`, 26.10 beside) and the
  new `witness:` and `refute:` lines were kernel-checked at the records only.
  The same script that gives the v2.1 token column built every admitted draw's
  body, but it did not kernel-check them or match them against the lane
  templates. The v2 probe over 114 draws predates these bodies.
- Kernel time per record was not isolated; the lint run reports `lean_ms`
  wall time per file.
- The admission code that applies `exclude:` and `degenerate:` does not exist
  yet (STYLE §6.4); the predicates were checked against the template ids of
  a monkeypatched `_question` (every `exclude:` fires on exactly the v1
  excluded templates) and against the lint's own draw counts.
- The corrected questions of the beside records are designs. No sibling
  generator exists. The 27.2 sibling records show one polarity each; the other
  polarity is the negation, checked by NONE-LANES-1, not here.
- The IR in §4 is a plan; no generator was changed.
- DSL token counts in §3 are for the shown records only.
- No test in `tests/` was run (brief rule).
