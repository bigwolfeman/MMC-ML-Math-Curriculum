# Trace family: verified-goal breadth, bands 80-84 (measure and probability, metric and topological spaces, category language, applied assembly, algorithms and proof checks)

Status: migrated to [STYLE.md](../STYLE.md) v3.0 (2026-11-07, W-VB80); the lint result is in §8.

Op lanes: migrated (W-VB80, Spec 03 stage building, 2026-11-07). Every lane block below states `op:` lines (STYLE §8.5; Lean ops in `ops/lean_breadth_c.py`, Python ops in `ops/breadth_c.py`). No lane is raw.

Spec: [Spec 03](../../../03-tool-program-compiler/). Contract: [STYLE.md](../STYLE.md). Author: W-VB80. Date: 2026-11-07. Measured at 3f2124b, seeds 1-400, difficulty 1.0, every generator (`ignored/spec03/w-vb80/census.md`).

A **trace family** is a set of substages whose tool record has the same shape up to parameters. This file holds the 84 stages of bands 80-84 that no family file covered: the parents 80.1-80.8, 81.1-81.8, 82.1-82.8, 83.1-83.8 and 84.1-84.10 (`generators/verified_goal_breadth.py`) and their siblings 80.9-80.16, 81.9-81.16, 82.9-82.16, 83.9-83.16 and 84.11-84.20 (`generators/verified_goal_siblings.py`, specs in `verified_goal_siblings_77_80.py` and `verified_goal_siblings_81_84.py`).

Result: 20 lanes are records, 8 Lean (80.10, 81.9, 81.16, 83.12, 84.13, 84.15, 84.16, 84.17) and 12 Python (80.9, 80.11, 80.15, 80.16, 82.9, 82.10, 82.11, 82.14, 82.15, 83.15, 84.11, 84.20); 64 are `none`. Every parent asks for nothing ([QUESTIONS-71-84.md](../QUESTIONS-71-84.md)); its sibling is the stage that asks. Of the 42 siblings, 20 are records; 22 are `none` for the reasons in their rows: the transcriber has no reading of the data the question asks about (8, "reader gap"), the answer is a copy of printed data (5, 81.12 by its brackets), an unasked label or field (4), the relabeling functor no program writes without string formatting (2), an unused given (2), and an unstated order (1).

## 1. Substages covered

Every stage registers one generator with one lane of the same name. `instances` is the W-D83 key (`instances.instance_key`: the scratchpad with names renamed, plus the answer); the floor is 7, and every record lane is above it (the least is 84.13 with 36). `modal` is the modal answer over seeds 1-400.

| id | name | generator module | answers | instances (D-83) | modal | sibling | status |
|---|---|---|---|---|---|---|---|
| 80.1 | Finite Measures/Additivity | `verified_goal_breadth.py` | 41 | 388 | `mu=9` 25/400 = 6% | 80.9 | none |
| 80.2 | Simple Functions | `verified_goal_breadth.py` | 130 | 397 | `I=6` 12/400 = 3% | 80.10 | none |
| 80.3 | Expectation as Integral | `verified_goal_breadth.py` | 269 | 397 | `E=2` 8/400 = 2% | 80.11 | none |
| 80.4 | CDF/Survival | `verified_goal_breadth.py` | 71 | 400 | `F=1` 52/400 = 13% | 80.12 | none |
| 80.5 | Density Normalization | `verified_goal_breadth.py` | 24 | 169 | `no_c` 112/400 = 28% | 80.13 | none |
| 80.6 | Affine Change of Variable | `verified_goal_breadth.py` | 116 | 282 | `image=0..3` 14/400 = 4% | 80.14 | none |
| 80.7 | Total Expectation | `verified_goal_breadth.py` | 262 | 398 | `E=3` 10/400 = 2% | 80.15 | none |
| 80.8 | Measure/Probability Assembly | `verified_goal_breadth.py` | 58 | 302 | `E=0` 52/400 = 13% | 80.16 | none |
| 80.9 | Finite Measure Union Asked | `verified_goal_siblings_77_80.py` | 41 | 388 | `9` 25/400 = 6% |  | record |
| 80.10 | Simple Integral Asked | `verified_goal_siblings_77_80.py` | 130 | 397 | `6` 12/400 = 3% |  | record |
| 80.11 | Expectation Asked | `verified_goal_siblings_77_80.py` | 272 | 397 | `2` 8/400 = 2% |  | record |
| 80.12 | CDF/Survival Asked | `verified_goal_siblings_77_80.py` | 54 | 400 | `1` 89/400 = 22% |  | none |
| 80.13 | Density Normalization Asked (New Instance) | `verified_goal_siblings_77_80.py` | 121 | 262 | `no_density` 132/400 = 33% |  | none |
| 80.14 | Affine-Transformed Density Asked (New Instance) | `verified_goal_siblings_77_80.py` | 74 | 345 | `1/2` 41/400 = 10% |  | none |
| 80.15 | Expectation via Partition Asked | `verified_goal_siblings_77_80.py` | 259 | 398 | `3` 10/400 = 2% |  | record |
| 80.16 | Measure Assembly Asked | `verified_goal_siblings_77_80.py` | 58 | 302 | `0` 52/400 = 13% |  | record |
| 81.1 | Finite Metric Spaces | `verified_goal_breadth.py` | 2 | 231 | `not_metric` 208/400 = 52% | 81.9 | none |
| 81.2 | Open/Closed Balls | `verified_goal_breadth.py` | 5 | 266 | `\|B\|=1` 109/400 = 27% | 81.10 | none |
| 81.3 | Connectedness Toys | `verified_goal_breadth.py` | 2 | 298 | `connected` 210/400 = 52% | 81.11 | none |
| 81.4 | Compactness Examples | `verified_goal_breadth.py` | 2 | 123 | `compact` 213/400 = 53% | 81.12 | none |
| 81.5 | Preimage Gates | `verified_goal_breadth.py` | 2 | 172 | `continuous` 214/400 = 54% | 81.13 | none |
| 81.6 | Graph Path-Connectedness | `verified_goal_breadth.py` | 2 | 382 | `path_connected` 214/400 = 54% | 81.14 | none |
| 81.7 | Homeomorphism-lite Invariants | `verified_goal_breadth.py` | 2 | 301 | `possible` 210/400 = 52% | 81.15 | none |
| 81.8 | Topology Assembly | `verified_goal_breadth.py` | 3 | 360 | `\|B\|=1` 201/400 = 50% | 81.16 | none |
| 81.9 | Finite Metric Spaces Asked | `verified_goal_siblings_81_84.py` | 2 | 231 | `not_metric` 208/400 = 52% |  | record |
| 81.10 | Ball Membership Asked | `verified_goal_siblings_81_84.py` | 4 | 266 | `2` 155/400 = 39% |  | none |
| 81.11 | Connectedness Asked | `verified_goal_siblings_81_84.py` | 2 | 201 | `connected` 210/400 = 52% |  | none |
| 81.12 | Compactness Asked | `verified_goal_siblings_81_84.py` | 2 | 314 | `compact` 203/400 = 51% |  | none |
| 81.13 | Continuity Asked | `verified_goal_siblings_81_84.py` | 2 | 172 | `continuous` 214/400 = 54% |  | none |
| 81.14 | Graph Path-Connectedness Asked | `verified_goal_siblings_81_84.py` | 2 | 382 | `path_connected` 214/400 = 54% |  | none |
| 81.15 | Homeomorphism Asked (New Instance) | `verified_goal_siblings_81_84.py` | 2 | 211 | `homeomorphic` 210/400 = 52% |  | none |
| 81.16 | Topology Assembly Asked | `verified_goal_siblings_81_84.py` | 3 | 360 | `\|B\|=1` 201/400 = 50% |  | record |
| 82.1 | Objects and Morphisms | `verified_goal_breadth.py` | 2 | 190 | `id_law_violated` 203/400 = 51% | 82.9 | none |
| 82.2 | Identity/Composition Laws | `verified_goal_breadth.py` | 3 | 391 | `not_composable` 149/400 = 37% | 82.10 | none |
| 82.3 | Commutative Diagrams | `verified_goal_breadth.py` | 2 | 143 | `broken` 215/400 = 54% | 82.11 | none |
| 82.4 | Products/Coproducts | `verified_goal_breadth.py` | 60 | 393 | `copair@inr1=x2` 17/400 = 4% | 82.12 | none |
| 82.5 | Functor-lite Preservation | `verified_goal_breadth.py` | 2 | 233 | `violated` 212/400 = 53% | 82.13 | none |
| 82.6 | Naturality Squares | `verified_goal_breadth.py` | 2 | 80 | `broken` 214/400 = 54% | 82.14 | none |
| 82.7 | Universal Properties | `verified_goal_breadth.py` | 2 | 134 | `factors` 212/400 = 53% | 82.15 | none |
| 82.8 | Structure-Preserving Assembly | `verified_goal_breadth.py` | 2 | 210 | `structure_violated` 212/400 = 53% | 82.16 | none |
| 82.9 | Identity Law Asked | `verified_goal_siblings_81_84.py` | 2 | 190 | `id_law_violated` 203/400 = 51% |  | record |
| 82.10 | Composition Law Asked | `verified_goal_siblings_81_84.py` | 2 | 380 | `composed` 203/400 = 51% |  | record |
| 82.11 | Commutative Diagram Asked | `verified_goal_siblings_81_84.py` | 2 | 143 | `broken` 215/400 = 54% |  | record |
| 82.12 | Product/Coproduct Value Asked | `verified_goal_siblings_81_84.py` | 9 | 358 | `(a0, x1)` 55/400 = 14% |  | none |
| 82.13 | Functor Preservation Asked | `verified_goal_siblings_81_84.py` | 2 | 233 | `violated` 212/400 = 53% |  | none |
| 82.14 | Naturality Square Asked | `verified_goal_siblings_81_84.py` | 2 | 80 | `broken` 214/400 = 54% |  | record |
| 82.15 | Universal Property Asked | `verified_goal_siblings_81_84.py` | 2 | 134 | `factors` 212/400 = 53% |  | record |
| 82.16 | Functor Laws Assembly Asked (New Instance) | `verified_goal_siblings_81_84.py` | 4 | 301 | `id_law=false, comp_law=false` 117/400 = 29% |  | none |
| 83.1 | Probability + LinAlg | `verified_goal_breadth.py` | 27 | 105 | `eigs=2,0` 50/400 = 12% | 83.9 | none |
| 83.2 | Optimization + LinAlg | `verified_goal_breadth.py` | 276 | 400 | `no_unique_solution` 118/400 = 30% | 83.10 | none |
| 83.3 | Algebra + NT | `verified_goal_breadth.py` | 142 | 335 | `x=3 mod 15` 9/400 = 2% | 83.11 | none |
| 83.4 | Analysis + Optimization | `verified_goal_breadth.py` | 18 | 257 | `min=0` 97/400 = 24% | 83.12 | none |
| 83.5 | Discrete + Algebra | `verified_goal_breadth.py` | 256 | 276 | `orbits=24` 7/400 = 2% | 83.13 | none |
| 83.6 | Complex + Geometry | `verified_goal_breadth.py` | 50 | 385 | `\|iz\|^2=85` 27/400 = 7% | 83.14 | none |
| 83.7 | Statistics + Optimization | `verified_goal_breadth.py` | 323 | 397 | `beta=(-12/5,21/10)` 3/400 = 1% | 83.15 | none |
| 83.8 | Three-Domain Assembly | `verified_goal_breadth.py` | 17 | 22 | `max_var=6` 43/400 = 11% | 83.16 | none |
| 83.9 | Covariance Eigenvalues Asked | `verified_goal_siblings_81_84.py` | 27 | 105 | `(2, 0)` 50/400 = 12% |  | none |
| 83.10 | OLS Uniqueness and Value Asked | `verified_goal_siblings_81_84.py` | 276 | 400 | `no_unique_solution` 118/400 = 30% |  | none |
| 83.11 | CRT Residue Asked | `verified_goal_siblings_81_84.py` | 142 | 335 | `x=3 mod 15` 9/400 = 2% |  | none |
| 83.12 | Bounded Minimum Asked | `verified_goal_siblings_81_84.py` | 18 | 257 | `min=0` 97/400 = 24% |  | record |
| 83.13 | Burnside Orbit Count Asked | `verified_goal_siblings_81_84.py` | 256 | 261 | `orbits=24` 7/400 = 2% |  | none |
| 83.14 | Rotation Radius-Squared Asked | `verified_goal_siblings_81_84.py` | 50 | 385 | `\|iz\|^2=85` 27/400 = 7% |  | none |
| 83.15 | OLS Beta Asked | `verified_goal_siblings_81_84.py` | 323 | 397 | `(−12/5, 21/10)` 3/400 = 1% |  | record |
| 83.16 | Maximum Variance Asked | `verified_goal_siblings_81_84.py` | 17 | 22 | `max_var=6` 43/400 = 11% |  | none |
| 84.1 | Typed Decomposition | `verified_goal_breadth.py` | 5 | 256 | `layers=3` 225/400 = 56% | 84.11 | none |
| 84.2 | Hypothesis Ledger | `verified_goal_breadth.py` | 18 | 41 | `evt_applies` 28/400 = 7% | 84.12 | none |
| 84.3 | Equality Chain Certification | `verified_goal_breadth.py` | 2 | 36 | `inverse_reversal_holds` 206/400 = 52% | 84.13 | none |
| 84.4 | Induction Skeletons | `verified_goal_breadth.py` | 16 | 371 | `replayed_n=0..11` 36/400 = 9% | 84.14 | none |
| 84.5 | Contradiction/Counterexample | `verified_goal_breadth.py` | 2 | 195 | `attained` 210/400 = 52% | 84.15 | none |
| 84.6 | Construction/Witness | `verified_goal_breadth.py` | 52 | 327 | `inv=5` 25/400 = 6% | 84.16 | none |
| 84.7 | Proof Repair | `verified_goal_breadth.py` | 2 | 214 | `n2=0 mod 4` 210/400 = 52% | 84.17 | none |
| 84.8 | Artifact Consumption | `verified_goal_breadth.py` | 2 | 362 | `artifact_accepted` 224/400 = 56% | 84.18 | none |
| 84.9 | Mixed Proof Graph Assembly | `verified_goal_breadth.py` | 194 | 247 | `orbit_stab=24` 9/400 = 2% | 84.19 | none |
| 84.10 | Broad Capstone | `verified_goal_breadth.py` | 7 | 129 | `layers=2` 119/400 = 30% | 84.20 | none |
| 84.11 | BFS Layer Count Asked | `verified_goal_siblings_81_84.py` | 5 | 256 | `layers=3` 225/400 = 56% |  | record |
| 84.12 | Hypothesis Ledger Asked | `verified_goal_siblings_81_84.py` | 2 | 41 | `applies` 213/400 = 53% |  | none |
| 84.13 | Inverse Reversal Claim Stated | `verified_goal_siblings_81_84.py` | 2 | 36 | `inverse_reversal_holds` 206/400 = 52% |  | record |
| 84.14 | Induction Closed-Form Value Asked | `verified_goal_siblings_81_84.py` | 71 | 371 | `55` 30/400 = 8% |  | none |
| 84.15 | Residue Attainment Asked | `verified_goal_siblings_81_84.py` | 2 | 195 | `attained` 210/400 = 52% |  | record |
| 84.16 | Modular Inverse Asked | `verified_goal_siblings_81_84.py` | 52 | 327 | `inv=5` 25/400 = 6% |  | record |
| 84.17 | Parity-Square Residue Asked | `verified_goal_siblings_81_84.py` | 3 | 214 | `1` 190/400 = 48% |  | record |
| 84.18 | Artifact Handoff Asked | `verified_goal_siblings_81_84.py` | 2 | 362 | `artifact_accepted` 224/400 = 56% |  | none |
| 84.19 | Orbit-Stabilizer Product Asked | `verified_goal_siblings_81_84.py` | 194 | 247 | `24` 9/400 = 2% |  | none |
| 84.20 | Broad Capstone BFS Layers Asked | `verified_goal_siblings_81_84.py` | 7 | 129 | `layers=2` 119/400 = 30% |  | record |

```coverage
stages: 80.1 80.2 80.3 80.4 80.5 80.6 80.7 80.8 80.9 80.10 80.11 80.12 80.13 80.14 80.15 80.16 81.1 81.2 81.3 81.4 81.5 81.6 81.7 81.8 81.9 81.10 81.11 81.12 81.13 81.14 81.15 81.16 82.1 82.2 82.3 82.4 82.5 82.6 82.7 82.8 82.9 82.10 82.11 82.12 82.13 82.14 82.15 82.16 83.1 83.2 83.3 83.4 83.5 83.6 83.7 83.8 83.9 83.10 83.11 83.12 83.13 83.14 83.15 83.16 84.1 84.2 84.3 84.4 84.5 84.6 84.7 84.8 84.9 84.10 84.11 84.12 84.13 84.14 84.15 84.16 84.17 84.18 84.19 84.20
stage | lane | tool | status | note
80.1 | verified_goal_80_1 | lean | none | the question asks for no quantity (LABEL-ONLY, QUESTIONS-71-84: `mu:` label; mu of which set (A∪B) hidden); 385 frames over seeds 1-400, a request verb on 154/400 and the verb's object is frame text; the sibling 80.9 asks (record)
80.2 | verified_goal_80_2 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: ∫f dμ; same surface template as 80.3); 369 frames over seeds 1-400, a request verb on 141/400 and the verb's object is frame text; the sibling 80.10 asks (record)
80.3 | verified_goal_80_3 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: E = ∫f dμ/μ(Ω); same surface as 80.2 with another answer); 371 frames over seeds 1-400, a request verb on 141/400 and the verb's object is frame text; the sibling 80.11 asks (record)
80.4 | verified_goal_80_4 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: F(t) vs survival: title names both); 351 frames over seeds 1-400, a request verb on 128/400 and the verb's object is frame text; the sibling 80.12 asks (none)
80.5 | verified_goal_80_5 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: c or no_c / no_density); 306 frames over seeds 1-400, a request verb on 122/400 and the verb's object is frame text; the sibling 80.13 asks (none)
80.6 | verified_goal_80_6 | lean | none | the question asks for no quantity (LABEL-ONLY, QUESTIONS-71-84: answer image is printed in the question (400/400, notation changed)); 326 frames over seeds 1-400, a request verb on 132/400 and the verb's object is frame text; the sibling 80.14 asks (none)
80.7 | verified_goal_80_7 | lean | none | the question asks for no quantity (LABEL-ONLY, QUESTIONS-71-84: `E[X given B]` labels; E[X] not named); 370 frames over seeds 1-400, a request verb on 135/400 and the verb's object is frame text; the sibling 80.15 asks (record)
80.8 | verified_goal_80_8 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: E); 326 frames over seeds 1-400, a request verb on 137/400 and the verb's object is frame text; the sibling 80.16 asks (record)
80.9 | verified_goal_sibling_80_9 | python | record | A ∪ B is every atom on 400/400 draws, so μ(A∪B) is the total mass (§8 B-1)
80.10 | verified_goal_sibling_80_10 | lean | record |
80.11 | verified_goal_sibling_80_11 | python | record | degenerate: one nonzero mass (7/400) or one f value at every atom (11/400), where E[X] is a printed f value, a copy (§8 B-15); the question asks E[X] and defines f, never X (400/400, §8 B-3)
80.12 | verified_goal_sibling_80_12 | lean | none | reader gap: the support `(x,P): (−1,1/9), (2,4/9), …` lists 3 or 4 pairs and the transcriber reads only the first as a structure (400/400; the rest are bare numbers with no pairing)
80.13 | verified_goal_sibling_80_13 | lean | none | reader gap: the request `∫c·g over the window` is prose residue (400/400), and the answer has three shapes (`no_c` 131, `no_density` 132, `density, c=…, P=…` 137) whose `c=` and `P=` fields are named only inside that residue
80.14 | verified_goal_sibling_80_14 | lean | none | reader gap: `Y=aX+b with a=…` and the point `y=a·u+b` are prose residue (400/400 each), so the affine map and its evaluation point have no reading
80.15 | verified_goal_sibling_80_15 | python | record | degenerate: one conditional mean in every part (7/400), where E[X] is that printed mean, a copy (§8 B-15)
80.16 | verified_goal_sibling_80_16 | python | record | degenerate: one mass 0 (59/400) or one f value at both atoms (69/400), where E[X] is a printed f value, a copy (§8 B-15); the partition is A={a}, B={b} on 400/400 draws and the question asks E[X] for an X it never defines (f is defined; §8 B-2, B-3)
81.1 | verified_goal_81_1 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: metric?); 356 frames over seeds 1-400, a request verb on 131/400 and the verb's object is frame text; the sibling 81.9 asks (record)
81.2 | verified_goal_81_2 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: `N sample points` never listed; the ball size of a finite ball); 371 frames over seeds 1-400, a request verb on 131/400 and the verb's object is frame text; the sibling 81.10 asks (none)
81.3 | verified_goal_81_3 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: connected?); 361 frames over seeds 1-400, a request verb on 143/400 and the verb's object is frame text; the sibling 81.11 asks (none)
81.4 | verified_goal_81_4 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: compact?); 393 frames over seeds 1-400, a request verb on 135/400 and the verb's object is frame text; the sibling 81.12 asks (none)
81.5 | verified_goal_81_5 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: continuous?); 389 frames over seeds 1-400, a request verb on 124/400 and the verb's object is frame text; the sibling 81.13 asks (none)
81.6 | verified_goal_81_6 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: path connected?); 380 frames over seeds 1-400, a request verb on 138/400 and the verb's object is frame text; the sibling 81.14 asks (none)
81.7 | verified_goal_81_7 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: homeomorphism possible?); 396 frames over seeds 1-400, a request verb on 126/400 and the verb's object is frame text; the sibling 81.15 asks (none)
81.8 | verified_goal_81_8 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: the ball size); 357 frames over seeds 1-400, a request verb on 119/400 and the verb's object is frame text; the sibling 81.16 asks (record)
81.9 | verified_goal_sibling_81_9 | lean | record | modal `not_metric` 208/400 = 52% of a two-label lane
81.10 | verified_goal_sibling_81_10 | lean | none | reader gap: the finite-metric family (207/400) names its centre by a letter (`centered at b`) the transcriber does not read (207/207); an `exclude:` of that family rejects over half the draws, which needs a ruling (STYLE §6.4, L66)
81.11 | verified_goal_sibling_81_11 | lean | none | reader gap: X is a union of 1 to 3 intervals (2 or 3 on 392/400) and the transcriber reads only the first as a structure (400/400)
81.12 | verified_goal_sibling_81_12 | lean | none | surface-decided: the answer is `compact` exactly when both brackets are closed (400/400), a copy of two glyphs; the half-open intervals have no reading (137/400) (§8 B-4)
81.13 | verified_goal_sibling_81_13 | lean | none | reader gap: the topologies `T_X=⟨…⟩`, `T_Y=⟨…⟩` have no reading (400/400; only f is read)
81.14 | verified_goal_sibling_81_14 | lean | none | reader gap: the vertex range `0..n` loses its bound (400/400: the numbers read are the 0, the edge ends and the start vertex), and `every vertex is reachable` needs the vertex set
81.15 | verified_goal_sibling_81_15 | lean | none | reader gap: the topologies `⟨…⟩` have no reading (400/400; only P is read)
81.16 | verified_goal_sibling_81_16 | lean | record | modal `1` 201/400 = 50% (three answers: 1, 2, 3)
82.1 | verified_goal_82_1 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: identity law); 369 frames over seeds 1-400, a request verb on 140/400 and the verb's object is frame text; the sibling 82.9 asks (record)
82.2 | verified_goal_82_2 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: 3-way composite verdict); 391 frames over seeds 1-400, a request verb on 126/400 and the verb's object is frame text; the sibling 82.10 asks (record)
82.3 | verified_goal_82_3 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: commutes?); 356 frames over seeds 1-400, a request verb on 144/400 and the verb's object is frame text; the sibling 82.11 asks (record)
82.4 | verified_goal_82_4 | lean | none | the question asks for no quantity (TERM, QUESTIONS-71-84: `product <f,g>@k` / `coproduct [f,g]@inr k` term); 388 frames over seeds 1-400, a request verb on 130/400 and the verb's object is frame text; the sibling 82.12 asks (none)
82.5 | verified_goal_82_5 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: functorial?); 363 frames over seeds 1-400, a request verb on 141/400 and the verb's object is frame text; the sibling 82.13 asks (none)
82.6 | verified_goal_82_6 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: natural?); 366 frames over seeds 1-400, a request verb on 137/400 and the verb's object is frame text; the sibling 82.14 asks (record)
82.7 | verified_goal_82_7 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: factors?); 393 frames over seeds 1-400, a request verb on 131/400 and the verb's object is frame text; the sibling 82.15 asks (record)
82.8 | verified_goal_82_8 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: same surface as 82.5, other labels); 363 frames over seeds 1-400, a request verb on 143/400 and the verb's object is frame text; the sibling 82.16 asks (none)
82.9 | verified_goal_sibling_82_9 | python | record | modal `id_law_violated` 203/400 = 51% of a two-label lane
82.10 | verified_goal_sibling_82_10 | python | record | modal `composed` 203/400 = 51% of a two-label lane
82.11 | verified_goal_sibling_82_11 | python | record | modal `broken` 215/400 = 54% of a two-label lane
82.12 | verified_goal_sibling_82_12 | lean | none | copy: the pair (f(x), g(x)) is two entries the question's maps print (400/400); a record is two lookups
82.13 | verified_goal_sibling_82_13 | lean | none | the relabeling functor F: i ↦ x_i makes a name from a number; a program writes it only with `str()` or string formatting, which L25 bans (R2), or reads names back with `int(k[1:])`, string surgery that teaches no category theory; Lean has no carrier for the names either (§2); the composite it checks is 82.10's record (§8 B-14)
82.14 | verified_goal_sibling_82_14 | python | record | modal `broken` 214/400 = 54% of a two-label lane; 80 instances
82.15 | verified_goal_sibling_82_15 | python | record | modal `factors` 212/400 = 53% of a two-label lane
82.16 | verified_goal_sibling_82_16 | lean | none | as 82.13: both laws are stated through the relabeling F: i ↦ x_i, which no program writes without `str()` (L25) and no Lean type holds without renaming (§8 B-14)
83.1 | verified_goal_83_1 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: eigenvalues of the covariance never named); 356 frames over seeds 1-400, a request verb on 124/400 and the verb's object is frame text; the sibling 83.9 asks (none)
83.2 | verified_goal_83_2 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: least-squares beta; no_unique branch); 312 frames over seeds 1-400, a request verb on 135/400 and the verb's object is frame text; the sibling 83.10 asks (none)
83.3 | verified_goal_83_3 | lean | none | the question asks for no quantity (TERM, QUESTIONS-71-84: `v reduced mod p and q, combined mod pq` denotes v mod pq); 324 frames over seeds 1-400, a request verb on 147/400 and the verb's object is frame text; the sibling 83.11 asks (none)
83.4 | verified_goal_83_4 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: min or max of x^2 not said); 331 frames over seeds 1-400, a request verb on 131/400 and the verb's object is frame text; the sibling 83.12 asks (record)
83.5 | verified_goal_83_5 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: orbit count not named); 387 frames over seeds 1-400, a request verb on 150/400 and the verb's object is frame text; the sibling 83.13 asks (none)
83.6 | verified_goal_83_6 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: answer the squared norm of iz; probe point is a second object); 331 frames over seeds 1-400, a request verb on 151/400 and the verb's object is frame text; the sibling 83.14 asks (none)
83.7 | verified_goal_83_7 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: beta); 319 frames over seeds 1-400, a request verb on 124/400 and the verb's object is frame text; the sibling 83.15 asks (record)
83.8 | verified_goal_83_8 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: `pm-2` distribution only by convention; max variance not named); 317 frames over seeds 1-400, a request verb on 133/400 and the verb's object is frame text; the sibling 83.16 asks (none)
83.9 | verified_goal_sibling_83_9 | lean | none | unstated order: the eigenvalue pair is written largest first on 280/400 draws, smallest first on 64 and equal on 56, and the question fixes no order (§8 B-5)
83.10 | verified_goal_sibling_83_10 | lean | none | unasked field: 282/400 answers begin `unique, `, which the question names only as a condition (`If so, give (b0,b1)`), Ruling 4 of 2026-11-06 (§8 B-6)
83.11 | verified_goal_sibling_83_11 | lean | none | unasked label: the answer `x=… mod 35` carries a label `x` no question writes (0/400) and restates the modulus; the CRT step is decoration (§8 B-7)
83.12 | verified_goal_sibling_83_12 | lean | record | the label `min` abbreviates the question's `minimum` (Open question 3)
83.13 | verified_goal_sibling_83_13 | lean | none | unasked label: the answer label `orbits` is in no question (0/400), which asks for the orbit count of X/G (Ruling 4)
83.14 | verified_goal_sibling_83_14 | lean | none | unused given: `probe=(…)` is stated on 400/400 draws and never used (L31; a hypothesis the proof never reads prints a warning, L50), and the answer is the squared norm of the stated iz (400/400) (§8 B-8)
83.15 | verified_goal_sibling_83_15 | python | record |
83.16 | verified_goal_sibling_83_16 | lean | none | unasked label `max_var` (0/400 name it), and `(±2,±2)` with P(x=y) fixes the joint law only by convention (QUESTIONS-71-84 83.8) (§8 B-9)
84.1 | verified_goal_84_1 | lean | none | the question asks for no quantity (LABEL-ONLY, QUESTIONS-71-84: `BFS_layers@0` label); 378 frames over seeds 1-400, a request verb on 139/400 and the verb's object is frame text; the sibling 84.11 asks (record)
84.2 | verified_goal_84_2 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: <thm>_applies / _blocked); 396 frames over seeds 1-400, a request verb on 144/400 and the verb's object is frame text; the sibling 84.12 asks (none)
84.3 | verified_goal_84_3 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: claim (g∘f)^-1 = f^-1∘g^-1 never stated; `cand g⁻¹∘f⁻¹` only); 325 frames over seeds 1-400, a request verb on 142/400 and the verb's object is frame text; the sibling 84.13 asks (record)
84.4 | verified_goal_84_4 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: answer range = `base n=a, window to b` copied 400/400); 382 frames over seeds 1-400, a request verb on 152/400 and the verb's object is frame text; the sibling 84.14 asks (none)
84.5 | verified_goal_84_5 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: attained / no_solution); 364 frames over seeds 1-400, a request verb on 138/400 and the verb's object is frame text; the sibling 84.15 asks (record)
84.6 | verified_goal_84_6 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: modular inverse not named); 321 frames over seeds 1-400, a request verb on 143/400 and the verb's object is frame text; the sibling 84.16 asks (record)
84.7 | verified_goal_84_7 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: answer fixed by the word even/odd (2 answers)); 351 frames over seeds 1-400, a request verb on 137/400 and the verb's object is frame text; the sibling 84.17 asks (record)
84.8 | verified_goal_84_8 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: accepted / stale); 400 frames over seeds 1-400, a request verb on 124/400 and the verb's object is frame text; the sibling 84.18 asks (none)
84.9 | verified_goal_84_9 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: orbit_stab product not named); 328 frames over seeds 1-400, a request verb on 140/400 and the verb's object is frame text; the sibling 84.19 asks (none)
84.10 | verified_goal_84_10 | lean | none | the question asks for no quantity (GENERIC, QUESTIONS-71-84: BFS root unstated; degree_sum is given data); 379 frames over seeds 1-400, a request verb on 141/400 and the verb's object is frame text; the sibling 84.20 asks (record)
84.11 | verified_goal_sibling_84_11 | python | record | modal `layers=3` 225/400 = 56% (five answers, 2 to 6)
84.12 | verified_goal_sibling_84_12 | lean | none | copy: the verdict is `applies` exactly when every printed bit is 1 (400/400); no mathematics is asked
84.13 | verified_goal_sibling_84_13 | lean | record | modal `inverse_reversal_holds` 206/400 = 52% of a two-label lane; 36 instances, every pair of permutations of {0, 1, 2}
84.14 | verified_goal_sibling_84_14 | lean | none | unused givens: `up to n=…` and `sampled at n=…,…` state numbers the asked C(n) never uses (400/400), and C(n) is the stated closed form at a printed n (§8 B-10)
84.15 | verified_goal_sibling_84_15 | lean | record | modal `attained` 210/400 = 52% of a two-label lane
84.16 | verified_goal_sibling_84_16 | lean | record |
84.17 | verified_goal_sibling_84_17 | lean | record | modal `1` 190/400 = 48%: the answer follows n mod 4 (odd → 1, 2 → 4, 0 → 0)
84.18 | verified_goal_sibling_84_18 | lean | none | copy: the verdict is the equality of two printed tags (400/400)
84.19 | verified_goal_sibling_84_19 | lean | none | copy: the answer is m·k, the product of the two printed numbers (400/400); G is never stated, so the orbit-stabilizer statement cannot be written without the order of G (§8 B-11)
84.20 | verified_goal_sibling_84_20 | python | record |
```

Counts: 84 rows; 20 `record` (8 Lean, 12 Python), 64 `none`.

## 2. Tool

Bands 80-84 are in bands 31-84, so STYLE §6.1 decides per lane by the Lean probe. Eight asked lanes pass it and are Lean; twelve fail it and are Python. Probe: the records of the eight Lean lanes with the theorems checked beside them, on the 3070 (`scripts/trace_design/lean_check.sh`), the first draw of every (answer shape, question template) pair with at most 40 per lane for 80.10 and at most 14 for the others, plus the draw with the largest numbers (`ignored/spec03/w-vb80/run/lean/p5`, `p6`, `p7`, all exit 0 on the final statement forms; the AFTER admission then checked every admitted body, §5 of the gate report).

Why each Python lane fails the Lean probe:

- **80.9, 80.11, 80.16 (μ of a set, μ(Ω)).** A measure of a set is an `ENNReal`; every form tried for `(μ (A ∪ B)).toReal = v` with fractional masses left `toReal` goals of fraction sums unsolved (`simp`, `ENNReal.toReal_add` with finiteness side goals, `ENNReal.ofReal` weights, `norm_cast`; `run/lean/p0/m3.out`, `m5.out`, `m6.out`), and an untyped `(3 / 2) •` is ℕ division, another measure. The integral of 80.10 is real-valued and passes (`MeasureTheory.integral_add_measure`, `integral_smul_nnreal_measure`, `integral_dirac`); a normalized expectation needs μ(Ω), the same `ENNReal` value.
- **80.15 (total expectation).** The question gives each part's probability and conditional mean as data; Σ pᵢ·eᵢ written in Lean is the arithmetic of the data, the shadow §6.1 refuses, and a faithful statement needs a measure space with a partition and conditional expectations the question never builds.
- **82.9-82.11, 82.14, 82.15 (maps of named elements).** The maps send numbers to names (`{0↦m0,1↦n0}`, `{p0↦P1,…}`); no type of the §5.1 table holds `m0` or `P1` without renaming them to `Fin n` indices, which states another question. A Python dict holds them as written.
- **83.15 (least squares on a grid).** `least_squares_line` (`ops/lean_linalg.py`) states the fit, but the question also states T=Σy; L31 needs every question number in the statement and a hypothesis the proof never reads prints a warning (L50). The Python programs read T: b0 = (T − b1·Σt)/n and ȳ = T/n.
- **84.11, 84.20 (BFS layers).** Layers from a root are 1 + the eccentricity of the root; `SimpleGraph.eccent` and `SimpleGraph.dist` are infima with no `Decidable` instance the kernel evaluates (`decide` fails; `simp [SimpleGraph.eccent]` leaves `⨆ v, edist 0 v + 1 = 3`; `run/lean/p8/bfs.out`).

Each Lean op computes the answer from the question and refuses a guess that names another value (`value_disagrees`) or another outcome (`verdict_disagrees`), and refuses a draw that is not an instance of its statement (`op_arg_type`). Each Python op has two or three emitters, a parity generator inside the stage's ranges and a reference by a route no emitter takes. Tests: `tests/tool_records/ops/test_lean_breadth_c_ops.py` (an oracle on the generator's `cert_payload` for every draw of seeds 1-400, never the question) and `tests/tool_records/ops/test_breadth_c_ops.py` (parity at `OPS_PARITY_N`, 1,000 at the gate, and every real draw of seeds 1-400 compiled and run against its answer). Every check is falsified once (`ignored/spec03/w-vb80/run/falsify.md`).

## 3. Tool records

One block per record lane: the statement or program shape, the lane block, and the records. Each record is the fill of its lane block at a real draw (`scripts/trace_design/make_record.py`).

### 80.9 Finite Measure Union Asked

Shape: Python: `sum(mu[w] for w in A | B)`, `A.union(B)`, or μ(A) + μ(B) − μ(A ∩ B).

**80.9.** Largest admitted record of seeds 1-400: seed 291, 179 tokens

```lane
stage: 80.9
lane: verified_goal_sibling_80_9
tool: python
kind: value
type: rational
op: search('^mu: \\w=[^ ,]+, \\w=[^ ,]+, \\w=[^ ,]+\\.', q) => b80_union_measure_3(e1, e2, e3, d1, d2)
op: search('^mu: \\w=[^ ,]+, \\w=[^ ,]+, \\w=[^ ,]+, \\w=[^ ,]+\\.', q) => b80_union_measure_4(e1, e2, e3, e4, d1, d2)
op: search('^mu: \\w=[^ ,]+, \\w=[^ ,]+, \\w=[^ ,]+, \\w=[^ ,]+, \\w=[^ ,]+\\.', q) => b80_union_measure_5(e1, e2, e3, e4, e5, d1, d2)
```

```record
stage: 80.9
lane: verified_goal_sibling_80_9
seed: 1
source: sampler
tool: python
kind: value
tokens: 120
---
mu: a=1, b=6, c=4. Let A={a}, B={b,c}. Find μ(A∪B).
<|tool|>python
mu = {'a': 1, 'b': 6, 'c': 4}
A = {'a'}
B = {'b', 'c'}
print(sum(mu[w] for w in A) + sum(mu[w] for w in B) - sum(mu[w] for w in A & B))
<|/tool|>
<|A|>11<|/A|><|endoftext|>
```

```record
stage: 80.9
lane: verified_goal_sibling_80_9
seed: 2
source: sampler
tool: python
kind: value
tokens: 83
---
mu: a=2, b=6, c=1. Let A={a}, B={b,c}. Find μ(A∪B).
<|tool|>python
print(sum({'a': 2, 'b': 6, 'c': 1}[w] for w in {'a'}.union({'b', 'c'})))
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 80.9
lane: verified_goal_sibling_80_9
seed: 3
source: sampler
tool: python
kind: value
tokens: 87
---
mu: a=2, b=2, c=5. Let A={a,b}, B={b,c}. Find μ(A∪B).
<|tool|>python
print(sum({'a': 2, 'b': 2, 'c': 5}[w] for w in {'a', 'b'} | {'b', 'c'}))
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 80.9
lane: verified_goal_sibling_80_9
seed: 5
source: sampler
tool: python
kind: value
tokens: 166
---
mu: a=3/2, b=3, c=1, d=1, e=1. Let A={a,b}, B={c,d,e}. Find μ(A∪B).
<|tool|>python
import sympy
mu = {'a': sympy.Rational(3, 2), 'b': 3, 'c': 1, 'd': 1, 'e': 1}
A = {'a', 'b'}
B = {'c', 'd', 'e'}
print(sum(mu[w] for w in A) + sum(mu[w] for w in B) - sum(mu[w] for w in A & B))
<|/tool|>
<|A|>15/2<|/A|><|endoftext|>
```

```record
stage: 80.9
lane: verified_goal_sibling_80_9
seed: 7
source: sampler
tool: python
kind: value
tokens: 99
---
mu: a=2, b=3, c=4, d=2. Let A={a,b}, B={c,d}. Find μ(A∪B).
<|tool|>python
print(sum({'a': 2, 'b': 3, 'c': 4, 'd': 2}[w] for w in {'a', 'b'}.union({'c', 'd'})))
<|/tool|>
<|A|>11<|/A|><|endoftext|>
```

```record
stage: 80.9
lane: verified_goal_sibling_80_9
seed: 291
source: sampler
tool: python
kind: value
tokens: 179
---
mu: a=3, b=2, c=4, d=3/2, e=3/2. Let A={a,b,c,d}, B={d,e}. Find μ(A∪B).
<|tool|>python
import sympy
mu = {'a': 3, 'b': 2, 'c': 4, 'd': sympy.Rational(3, 2), 'e': sympy.Rational(3, 2)}
A = {'a', 'b', 'c', 'd'}
B = {'d', 'e'}
print(sum(mu[w] for w in A) + sum(mu[w] for w in B) - sum(mu[w] for w in A & B))
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

### 80.10 Simple Integral Asked

Shape: `MeasureTheory.integral (Σ (m : NNReal) • MeasureTheory.Measure.dirac i : MeasureTheory.Measure (Fin k)) ![f(a), …] = ?1`.

**80.10.** Largest admitted record of seeds 1-400: seed 191, 355 tokens

```lane
stage: 80.10
lane: verified_goal_sibling_80_10
tool: lean
kind: value
type: rational
hole-type: ℝ
op: search('^mu: \\w=[^ ,]+, \\w=[^ ,]+\\. f:', q) => b80_atom_integral(e1, e2, e3, e4)
op: search('^mu: \\w=[^ ,]+, \\w=[^ ,]+, \\w=[^ ,]+\\. f:', q) => b80_atom_integral(e1, e2, e3, e4, e5, e6)
op: search('^mu: \\w=[^ ,]+, \\w=[^ ,]+, \\w=[^ ,]+, \\w=[^ ,]+\\. f:', q) => b80_atom_integral(e1, e2, e3, e4, e5, e6, e7, e8)
```

```record
stage: 80.10
lane: verified_goal_sibling_80_10
seed: 1
source: sampler
tool: lean
kind: value
tokens: 226
---
mu: a=1, b=6. f: a=2, b=3. Find ∫f dμ=Σf(a)·μ(a).
<|tool|>lean
import Mathlib
theorem t : MeasureTheory.integral ((1 : NNReal) • MeasureTheory.Measure.dirac 0 + (6 : NNReal) • MeasureTheory.Measure.dirac 1 : MeasureTheory.Measure (Fin 2)) ![(2 : ℝ), 3] = 20 := by
  rw [MeasureTheory.integral_add_measure .of_finite .of_finite]
  simp only [MeasureTheory.integral_smul_nnreal_measure, MeasureTheory.integral_dirac]
  norm_num [NNReal.smul_def, Matrix.cons_val_two, Matrix.cons_val_three, Matrix.tail_cons, Matrix.head_cons]
<|/tool|>
<|A|>20<|/A|><|endoftext|>
```

```record
stage: 80.10
lane: verified_goal_sibling_80_10
seed: 2
source: sampler
tool: lean
kind: value
tokens: 229
---
mu: a=2, b=6. f: a=1/2, b=0. Find ∫f dμ=Σf(a)·μ(a).
<|tool|>lean
import Mathlib
theorem t : MeasureTheory.integral ((2 : NNReal) • MeasureTheory.Measure.dirac 0 + (6 : NNReal) • MeasureTheory.Measure.dirac 1 : MeasureTheory.Measure (Fin 2)) ![(1 / 2 : ℝ), 0] = 1 := by
  rw [MeasureTheory.integral_add_measure .of_finite .of_finite]
  simp only [MeasureTheory.integral_smul_nnreal_measure, MeasureTheory.integral_dirac]
  norm_num [NNReal.smul_def, Matrix.cons_val_two, Matrix.cons_val_three, Matrix.tail_cons, Matrix.head_cons]
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 80.10
lane: verified_goal_sibling_80_10
seed: 3
source: sampler
tool: lean
kind: value
tokens: 226
---
mu: a=2, b=2. f: a=6, b=6. Find ∫f dμ=Σf(a)·μ(a).
<|tool|>lean
import Mathlib
theorem t : MeasureTheory.integral ((2 : NNReal) • MeasureTheory.Measure.dirac 0 + (2 : NNReal) • MeasureTheory.Measure.dirac 1 : MeasureTheory.Measure (Fin 2)) ![(6 : ℝ), 6] = 24 := by
  rw [MeasureTheory.integral_add_measure .of_finite .of_finite]
  simp only [MeasureTheory.integral_smul_nnreal_measure, MeasureTheory.integral_dirac]
  norm_num [NNReal.smul_def, Matrix.cons_val_two, Matrix.cons_val_three, Matrix.tail_cons, Matrix.head_cons]
<|/tool|>
<|A|>24<|/A|><|endoftext|>
```

```record
stage: 80.10
lane: verified_goal_sibling_80_10
seed: 5
source: sampler
tool: lean
kind: value
tokens: 340
---
mu: a=3/2, b=3, c=1, d=1. f: a=−3, b=−2, c=4, d=3/2. Find ∫f dμ=Σf(a)·μ(a).
<|tool|>lean
import Mathlib
theorem t : MeasureTheory.integral ((3 / 2 : NNReal) • MeasureTheory.Measure.dirac 0 + (3 : NNReal) • MeasureTheory.Measure.dirac 1 + (1 : NNReal) • MeasureTheory.Measure.dirac 2 + (1 : NNReal) • MeasureTheory.Measure.dirac 3 : MeasureTheory.Measure (Fin 4)) ![(-3 : ℝ), -2, 4, 3 / 2] = -5 := by
  rw [MeasureTheory.integral_add_measure .of_finite .of_finite, MeasureTheory.integral_add_measure .of_finite .of_finite, MeasureTheory.integral_add_measure .of_finite .of_finite]
  simp only [MeasureTheory.integral_smul_nnreal_measure, MeasureTheory.integral_dirac]
  norm_num [NNReal.smul_def, Matrix.cons_val_two, Matrix.cons_val_three, Matrix.tail_cons, Matrix.head_cons]
<|/tool|>
<|A|>−5<|/A|><|endoftext|>
```

```record
stage: 80.10
lane: verified_goal_sibling_80_10
seed: 7
source: sampler
tool: lean
kind: value
tokens: 278
---
mu: a=2, b=3, c=4. f: a=5, b=−3, c=3. Find ∫f dμ=Σf(a)·μ(a).
<|tool|>lean
import Mathlib
theorem t : MeasureTheory.integral ((2 : NNReal) • MeasureTheory.Measure.dirac 0 + (3 : NNReal) • MeasureTheory.Measure.dirac 1 + (4 : NNReal) • MeasureTheory.Measure.dirac 2 : MeasureTheory.Measure (Fin 3)) ![(5 : ℝ), -3, 3] = 13 := by
  rw [MeasureTheory.integral_add_measure .of_finite .of_finite, MeasureTheory.integral_add_measure .of_finite .of_finite]
  simp only [MeasureTheory.integral_smul_nnreal_measure, MeasureTheory.integral_dirac]
  norm_num [NNReal.smul_def, Matrix.cons_val_two, Matrix.cons_val_three, Matrix.tail_cons, Matrix.head_cons]
<|/tool|>
<|A|>13<|/A|><|endoftext|>
```

```record
stage: 80.10
lane: verified_goal_sibling_80_10
seed: 191
source: sampler
tool: lean
kind: value
tokens: 355
---
mu: a=5/2, b=3/2, c=1/2, d=0. f: a=4, b=3, c=−3/2, d=−1. Find ∫f dμ=Σf(a)·μ(a).
<|tool|>lean
import Mathlib
theorem t : MeasureTheory.integral ((5 / 2 : NNReal) • MeasureTheory.Measure.dirac 0 + (3 / 2 : NNReal) • MeasureTheory.Measure.dirac 1 + (1 / 2 : NNReal) • MeasureTheory.Measure.dirac 2 + (0 : NNReal) • MeasureTheory.Measure.dirac 3 : MeasureTheory.Measure (Fin 4)) ![(4 : ℝ), 3, -3 / 2, -1] = 55 / 4 := by
  rw [MeasureTheory.integral_add_measure .of_finite .of_finite, MeasureTheory.integral_add_measure .of_finite .of_finite, MeasureTheory.integral_add_measure .of_finite .of_finite]
  simp only [MeasureTheory.integral_smul_nnreal_measure, MeasureTheory.integral_dirac]
  norm_num [NNReal.smul_def, Matrix.cons_val_two, Matrix.cons_val_three, Matrix.tail_cons, Matrix.head_cons]
<|/tool|>
<|A|>55/4<|/A|><|endoftext|>
```

### 80.11 Expectation Asked

Shape: Python: `sympy.Rational(Σ μ(a)·f(a), Σ μ(a))` over the tables by atom or over lists with `zip`.

**80.11.** Largest admitted record of seeds 1-400: seed 389, 213 tokens

```lane
stage: 80.11
lane: verified_goal_sibling_80_11
tool: python
kind: value
type: rational
degenerate: search('^mu: (?:\\w=0, )*\\w=[^,.]+(?:, \\w=0)*\\. f:', q)
degenerate: search('f: \\w=([^,.\\s]+)(?:, \\w=\\1)*\\.', q)
op: search('^mu: \\w=[^ ,]+, \\w=[^ ,]+\\.', q) => b80_expectation_2(e1, e2, e3, e4)
op: search('^mu: \\w=[^ ,]+, \\w=[^ ,]+, \\w=[^ ,]+\\.', q) => b80_expectation_3(e1, e2, e3, e4, e5, e6)
op: search('^mu: \\w=[^ ,]+, \\w=[^ ,]+, \\w=[^ ,]+, \\w=[^ ,]+\\.', q) => b80_expectation_4(e1, e2, e3, e4, e5, e6, e7, e8)
```

```record
stage: 80.11
lane: verified_goal_sibling_80_11
seed: 1
source: sampler
tool: python
kind: value
tokens: 131
---
mu: a=1, b=6. f: a=2, b=3. Treating μ/μ(Ω) as a probability, find E[X]=∫X dμ/μ(Ω).
<|tool|>python
import sympy
mu = {'a': 1, 'b': 6}
f = {'a': 2, 'b': 3}
print(sympy.Rational(sum(mu[w] * f[w] for w in f), sum(mu[w] for w in mu)))
<|/tool|>
<|A|>20/7<|/A|><|endoftext|>
```

```record
stage: 80.11
lane: verified_goal_sibling_80_11
seed: 2
source: sampler
tool: python
kind: value
tokens: 118
---
mu: a=2, b=6. f: a=1/2, b=0. Treating μ/μ(Ω) as a probability, find E[X]=∫X dμ/μ(Ω).
<|tool|>python
import sympy
mu = [2, 6]
print(sympy.Rational(sum(m * x for m, x in zip(mu, [sympy.Rational(1, 2), 0])), sum(mu)))
<|/tool|>
<|A|>1/8<|/A|><|endoftext|>
```

```record
stage: 80.11
lane: verified_goal_sibling_80_11
seed: 4
source: sampler
tool: python
kind: value
tokens: 133
---
mu: a=6, b=1. f: a=−3, b=5. Treating μ/μ(Ω) as a probability, find E[X]=∫X dμ/μ(Ω).
<|tool|>python
import sympy
mu = {'a': 6, 'b': 1}
f = {'a': -3, 'b': 5}
print(sympy.Rational(sum(mu[w] * f[w] for w in f), sum(mu[w] for w in mu)))
<|/tool|>
<|A|>−13/7<|/A|><|endoftext|>
```

```record
stage: 80.11
lane: verified_goal_sibling_80_11
seed: 5
source: sampler
tool: python
kind: value
tokens: 195
---
mu: a=3/2, b=3, c=1, d=1. f: a=−3, b=−2, c=4, d=3/2. Treating μ/μ(Ω) as a probability, find E[X]=∫X dμ/μ(Ω).
<|tool|>python
import sympy
mu = {'a': sympy.Rational(3, 2), 'b': 3, 'c': 1, 'd': 1}
f = {'a': -3, 'b': -2, 'c': 4, 'd': sympy.Rational(3, 2)}
print(sympy.Rational(sum(mu[w] * f[w] for w in f), sum(mu[w] for w in mu)))
<|/tool|>
<|A|>−10/13<|/A|><|endoftext|>
```

```record
stage: 80.11
lane: verified_goal_sibling_80_11
seed: 7
source: sampler
tool: python
kind: value
tokens: 152
---
mu: a=2, b=3, c=4. f: a=5, b=−3, c=3. Treating μ/μ(Ω) as a probability, find E[X]=∫X dμ/μ(Ω).
<|tool|>python
import sympy
mu = {'a': 2, 'b': 3, 'c': 4}
f = {'a': 5, 'b': -3, 'c': 3}
print(sympy.Rational(sum(mu[w] * f[w] for w in f), sum(mu[w] for w in mu)))
<|/tool|>
<|A|>13/9<|/A|><|endoftext|>
```

```record
stage: 80.11
lane: verified_goal_sibling_80_11
seed: 389
source: sampler
tool: python
kind: value
tokens: 213
---
mu: a=3/2, b=5, c=6, d=1/2. f: a=0, b=4, c=−3/2, d=1/2. Treating μ/μ(Ω) as a probability, find E[X]=∫X dμ/μ(Ω).
<|tool|>python
import sympy
mu = {'a': sympy.Rational(3, 2), 'b': 5, 'c': 6, 'd': sympy.Rational(1, 2)}
f = {'a': 0, 'b': 4, 'c': sympy.Rational(-3, 2), 'd': sympy.Rational(1, 2)}
print(sympy.Rational(sum(mu[w] * f[w] for w in f), sum(mu[w] for w in mu)))
<|/tool|>
<|A|>45/52<|/A|><|endoftext|>
```

### 80.15 Expectation via Partition Asked

Shape: Python: `sum(p * e for p, e in parts)` or `sympy.Add(*[…])`.

**80.15.** Largest admitted record of seeds 1-400: seed 38, 187 tokens

```lane
stage: 80.15
lane: verified_goal_sibling_80_15
tool: python
kind: value
type: rational
degenerate: search('=\\[\\([^,()]+,([^()]+)\\)(?:, \\([^,()]+,\\1\\))*\\]', q)
op: b80_total_expectation(d1)
```

```record
stage: 80.15
lane: verified_goal_sibling_80_15
seed: 1
source: sampler
tool: python
kind: value
tokens: 113
---
A random variable X is split into parts with (P(B_i),E[X|B_i])=[(5/6,4), (1/6,11)]. Find E[X]=Σp_i·e_i.
<|tool|>python
from fractions import Fraction
print(sum(p * e for p, e in [(Fraction(5, 6), 4), (Fraction(1, 6), 11)]))
<|/tool|>
<|A|>31/6<|/A|><|endoftext|>
```

```record
stage: 80.15
lane: verified_goal_sibling_80_15
seed: 2
source: sampler
tool: python
kind: value
tokens: 117
---
A random variable X is split into parts with (P(B_i),E[X|B_i])=[(1/2,7), (1/2,5)]. Find E[X]=Σp_i·e_i.
<|tool|>python
from fractions import Fraction
import sympy
print(sympy.Add(*[p * e for p, e in [(Fraction(1, 2), 7), (Fraction(1, 2), 5)]]))
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

```record
stage: 80.15
lane: verified_goal_sibling_80_15
seed: 3
source: sampler
tool: python
kind: value
tokens: 120
---
A random variable X is split into parts with (P(B_i),E[X|B_i])=[(1/2,0), (1/2,11/2)]. Find E[X]=Σp_i·e_i.
<|tool|>python
from fractions import Fraction
print(sum(p * e for p, e in [(Fraction(1, 2), 0), (Fraction(1, 2), Fraction(11, 2))]))
<|/tool|>
<|A|>11/4<|/A|><|endoftext|>
```

```record
stage: 80.15
lane: verified_goal_sibling_80_15
seed: 38
source: sampler
tool: python
kind: value
tokens: 187
---
A random variable X is split into parts with (P(B_i),E[X|B_i])=[(2/5,7/2), (2/5,10), (1/10,−3/2), (1/10,1/2)]. Find E[X]=Σp_i·e_i.
<|tool|>python
from fractions import Fraction
import sympy
print(sympy.Add(*[p * e for p, e in [(Fraction(2, 5), Fraction(7, 2)), (Fraction(2, 5), 10), (Fraction(1, 10), Fraction(-3, 2)), (Fraction(1, 10), Fraction(1, 2))]]))
<|/tool|>
<|A|>53/10<|/A|><|endoftext|>
```

### 80.16 Measure Assembly Asked

Shape: Python: Ω = A | B (or the parts [A, B]), `sympy.Rational(Σ_Ω μ·f, Σ_Ω μ)`.

**80.16.** Largest admitted record of seeds 1-400: seed 87, 153 tokens

```lane
stage: 80.16
lane: verified_goal_sibling_80_16
tool: python
kind: value
type: rational
degenerate: search('^mu: (?:\\w=0, )*\\w=[^,.]+(?:, \\w=0)*\\. f:', q)
degenerate: search('f: \\w=([^,.\\s]+)(?:, \\w=\\1)*\\.', q)
op: b80_partition_expectation(e1, e2, e3, e4, d1, d2)
```

```record
stage: 80.16
lane: verified_goal_sibling_80_16
seed: 2
source: sampler
tool: python
kind: value
tokens: 138
---
mu: a=2, b=3. f: a=1, b=6. Let A={a}, B={b} partition the atoms. Treating μ/μ(A∪B) as a probability, find E[X].
<|tool|>python
import sympy
mu = {'a': 2, 'b': 3}
omega = {'a'} | {'b'}
print(sympy.Rational(sum(mu[w] * {'a': 1, 'b': 6}[w] for w in omega), sum(mu[w] for w in omega)))
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 80.16
lane: verified_goal_sibling_80_16
seed: 4
source: sampler
tool: python
kind: value
tokens: 140
---
mu: a=3, b=1. f: a=−3, b=5. Let A={a}, B={b} partition the atoms. Treating μ/μ(A∪B) as a probability, find E[X].
<|tool|>python
import sympy
mu = {'a': 3, 'b': 1}
omega = {'a'} | {'b'}
print(sympy.Rational(sum(mu[w] * {'a': -3, 'b': 5}[w] for w in omega), sum(mu[w] for w in omega)))
<|/tool|>
<|A|>−1<|/A|><|endoftext|>
```

```record
stage: 80.16
lane: verified_goal_sibling_80_16
seed: 5
source: sampler
tool: python
kind: value
tokens: 138
---
mu: a=1, b=1. f: a=1, b=3. Let A={a}, B={b} partition the atoms. Treating μ/μ(A∪B) as a probability, find E[X].
<|tool|>python
import sympy
mu = {'a': 1, 'b': 1}
omega = {'a'} | {'b'}
print(sympy.Rational(sum(mu[w] * {'a': 1, 'b': 3}[w] for w in omega), sum(mu[w] for w in omega)))
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 80.16
lane: verified_goal_sibling_80_16
seed: 87
source: sampler
tool: python
kind: value
tokens: 153
---
mu: a=3, b=2. f: a=−2, b=−3. Let A={a}, B={b} partition the atoms. Treating μ/μ(A∪B) as a probability, find E[X].
<|tool|>python
import sympy
mu = {'a': 3, 'b': 2}
parts = [{'a'}, {'b'}]
print(sympy.Rational(sum(mu[w] * {'a': -2, 'b': -3}[w] for s in parts for w in s), sum(mu[w] for s in parts for w in s)))
<|/tool|>
<|A|>−12/5<|/A|><|endoftext|>
```

### 81.9 Finite Metric Spaces Asked

Shape: `(∀ i j : Fin k, d i j = d j i) ∧ (∀ i j : Fin k, d i j = 0 ↔ i = j) ∧ ∀ i j l : Fin k, d i l ≤ d i j + d j l`, or its negation, d a binder.

**81.9.** Largest admitted record of seeds 1-400: seed 5, 245 tokens

```lane
stage: 81.9
lane: verified_goal_sibling_81_9
tool: lean
kind: verdict
type: metric => label
type: not_metric => label
wording: 1 2 3
op: search('^Points 0\\.\\.2 ', q) => b81_metric_axioms(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10)
op: b81_metric_axioms(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13, n14, n15, n16, n17, n18, n19)
```

```record
stage: 81.9
lane: verified_goal_sibling_81_9
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 194
---
Points 0..2 with distances d(0,1)=2, d(0,2)=1, d(1,2)=2. Decide whether d is a metric on these points. Answer metric or not_metric.
<|tool|>lean
import Mathlib
theorem t (d : Fin 3 → Fin 3 → ℕ) (h1 : d = ![![0, 2, 1], ![2, 0, 2], ![1, 2, 0]]) : (∀ i j : Fin 3, d i j = d j i) ∧ (∀ i j : Fin 3, d i j = 0 ↔ i = j) ∧ ∀ i j l : Fin 3, d i l ≤ d i j + d j l := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>metric<|/A|><|endoftext|>
```

```record
stage: 81.9
lane: verified_goal_sibling_81_9
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 194
---
Points 0..2 with distances d(0,1)=1, d(0,2)=2, d(1,2)=1. Decide whether d is a metric on these points. Answer metric or not_metric.
<|tool|>lean
import Mathlib
theorem t (d : Fin 3 → Fin 3 → ℕ) (h1 : d = ![![0, 1, 2], ![1, 0, 1], ![2, 1, 0]]) : (∀ i j : Fin 3, d i j = d j i) ∧ (∀ i j : Fin 3, d i j = 0 ↔ i = j) ∧ ∀ i j l : Fin 3, d i l ≤ d i j + d j l := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>metric<|/A|><|endoftext|>
```

```record
stage: 81.9
lane: verified_goal_sibling_81_9
seed: 3
source: sampler
tool: lean
kind: verdict
tokens: 194
---
Points 0..2 with distances d(0,1)=3, d(0,2)=4, d(1,2)=3. Decide whether d is a metric on these points. Answer metric or not_metric.
<|tool|>lean
import Mathlib
theorem t (d : Fin 3 → Fin 3 → ℕ) (h1 : d = ![![0, 3, 4], ![3, 0, 3], ![4, 3, 0]]) : (∀ i j : Fin 3, d i j = d j i) ∧ (∀ i j : Fin 3, d i j = 0 ↔ i = j) ∧ ∀ i j l : Fin 3, d i l ≤ d i j + d j l := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>metric<|/A|><|endoftext|>
```

```record
stage: 81.9
lane: verified_goal_sibling_81_9
seed: 4
source: sampler
tool: lean
kind: verdict
tokens: 199
---
Points 0..2 with distances d(0,1)=3, d(0,2)=6, d(1,2)=1. Decide whether d is a metric on these points. Answer metric or not_metric.
<|tool|>lean
import Mathlib
theorem t (d : Fin 3 → Fin 3 → ℕ) (h1 : d = ![![0, 3, 6], ![3, 0, 1], ![6, 1, 0]]) : ¬ ((∀ i j : Fin 3, d i j = d j i) ∧ (∀ i j : Fin 3, d i j = 0 ↔ i = j) ∧ ∀ i j l : Fin 3, d i l ≤ d i j + d j l) := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>not_metric<|/A|><|endoftext|>
```

```record
stage: 81.9
lane: verified_goal_sibling_81_9
seed: 5
source: sampler
tool: lean
kind: verdict
tokens: 245
---
Points 0..3 with distances d(0,1)=1, d(0,2)=3, d(0,3)=6, d(1,2)=4, d(1,3)=2, d(2,3)=4. Decide whether d is a metric on these points. Answer metric or not_metric.
<|tool|>lean
import Mathlib
theorem t (d : Fin 4 → Fin 4 → ℕ) (h1 : d = ![![0, 1, 3, 6], ![1, 0, 4, 2], ![3, 4, 0, 4], ![6, 2, 4, 0]]) : ¬ ((∀ i j : Fin 4, d i j = d j i) ∧ (∀ i j : Fin 4, d i j = 0 ↔ i = j) ∧ ∀ i j l : Fin 4, d i l ≤ d i j + d j l) := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>not_metric<|/A|><|endoftext|>
```

```record
stage: 81.9
lane: verified_goal_sibling_81_9
seed: 6
source: sampler
tool: lean
kind: verdict
tokens: 240
---
Points 0..3 with distances d(0,1)=2, d(0,2)=2, d(0,3)=1, d(1,2)=1, d(1,3)=1, d(2,3)=2. Decide whether d is a metric on these points. Answer metric or not_metric.
<|tool|>lean
import Mathlib
theorem t (d : Fin 4 → Fin 4 → ℕ) (h1 : d = ![![0, 2, 2, 1], ![2, 0, 1, 1], ![2, 1, 0, 2], ![1, 1, 2, 0]]) : (∀ i j : Fin 4, d i j = d j i) ∧ (∀ i j : Fin 4, d i j = 0 ↔ i = j) ∧ ∀ i j l : Fin 4, d i l ≤ d i j + d j l := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>metric<|/A|><|endoftext|>
```

### 81.16 Topology Assembly Asked

Shape: `(Finset.univ.filter fun j : Fin 3 => (![![…]] : Fin 3 → Fin 3 → ℚ) c j < r).card = ?1` (`≤` for the closed ball).

**81.16.** Largest admitted record of seeds 1-400: seed 2, 161 tokens

```lane
stage: 81.16
lane: verified_goal_sibling_81_16
tool: lean
kind: value
type: int
read: |B|=$0 => $0
hole-type: ℕ
wording: 1 2
op: search('open ball of radius \\d+ ', q) => b81_ball_card_open(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13, n14)
op: search('closed ball of radius \\d+ ', q) => b81_ball_card_closed(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13, n14)
op: search('open ball of radius \\d+/\\d+ ', q) => b81_ball_card_open_q(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13, n14, n15)
op: b81_ball_card_closed_q(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13, n14, n15)
```

```record
stage: 81.16
lane: verified_goal_sibling_81_16
seed: 1
source: sampler
tool: lean
kind: value
tokens: 156
---
Points 0,1,2 with d(0,1)=2, d(0,2)=2, d(1,2)=1 (a metric). Let B be the open ball of radius 1 centered at 0. Find |B|.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter fun j : Fin 3 => (![![0, 2, 2], ![2, 0, 1], ![2, 1, 0]] : Fin 3 → Fin 3 → ℚ) 0 j < 1).card = 1 := by
  decide +kernel
<|/tool|>
<|A|>|B|=1<|/A|><|endoftext|>
```

```record
stage: 81.16
lane: verified_goal_sibling_81_16
seed: 2
source: sampler
tool: lean
kind: value
tokens: 161
---
Points 0,1,2 with d(0,1)=1, d(0,2)=1, d(1,2)=1 (a metric). Let B be the open ball of radius 1/2 centered at 1. Find |B|.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter fun j : Fin 3 => (![![0, 1, 1], ![1, 0, 1], ![1, 1, 0]] : Fin 3 → Fin 3 → ℚ) 1 j < 1 / 2).card = 1 := by
  decide +kernel
<|/tool|>
<|A|>|B|=1<|/A|><|endoftext|>
```

```record
stage: 81.16
lane: verified_goal_sibling_81_16
seed: 3
source: sampler
tool: lean
kind: value
tokens: 156
---
Points 0,1,2 with d(0,1)=2, d(0,2)=3, d(1,2)=2 (a metric). Let B be the closed ball of radius 4 centered at 2. Find |B|.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter fun j : Fin 3 => (![![0, 2, 3], ![2, 0, 2], ![3, 2, 0]] : Fin 3 → Fin 3 → ℚ) 2 j ≤ 4).card = 3 := by
  decide +kernel
<|/tool|>
<|A|>|B|=3<|/A|><|endoftext|>
```

```record
stage: 81.16
lane: verified_goal_sibling_81_16
seed: 21
source: sampler
tool: lean
kind: value
tokens: 161
---
Points 0,1,2 with d(0,1)=2, d(0,2)=5, d(1,2)=4 (a metric). Let B be the closed ball of radius 3/2 centered at 2. Find |B|.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter fun j : Fin 3 => (![![0, 2, 5], ![2, 0, 4], ![5, 4, 0]] : Fin 3 → Fin 3 → ℚ) 2 j ≤ 3 / 2).card = 1 := by
  decide +kernel
<|/tool|>
<|A|>|B|=1<|/A|><|endoftext|>
```

### 82.9 Identity Law Asked

Shape: Python label: `c == {i: f[i] for i in f}`, or sizes and pointwise.

**82.9.** Largest admitted record of seeds 1-400: seed 5, 212 tokens

```lane
stage: 82.9
lane: verified_goal_sibling_82_9
tool: python
kind: value
type: label
op: b82_identity_law(d1, d2)
```

```record
stage: 82.9
lane: verified_goal_sibling_82_9
seed: 1
source: sampler
tool: python
kind: value
tokens: 144
---
f={0↦y1,1↦y0}; g=id; declared c={0↦y1,1↦y0}. Decide whether c=id∘f (i.e. c=f). Answer id_law_holds or id_law_violated.
<|tool|>python
f = {0: 'y1', 1: 'y0'}
print('id_law_holds' if {0: 'y1', 1: 'y0'} == {i: f[i] for i in f} else 'id_law_violated')
<|/tool|>
<|A|>id_law_holds<|/A|><|endoftext|>
```

```record
stage: 82.9
lane: verified_goal_sibling_82_9
seed: 2
source: sampler
tool: python
kind: value
tokens: 160
---
f={0↦y0,1↦y1}; g=id; declared c={0↦y0,1↦y0}. Decide whether c=id∘f (i.e. c=f). Answer id_law_holds or id_law_violated.
<|tool|>python
f = {0: 'y0', 1: 'y1'}
c = {0: 'y0', 1: 'y0'}
print('id_law_holds' if len(c) == len(f) and all(c[i] == f[i] for i in f) else 'id_law_violated')
<|/tool|>
<|A|>id_law_violated<|/A|><|endoftext|>
```

```record
stage: 82.9
lane: verified_goal_sibling_82_9
seed: 3
source: sampler
tool: python
kind: value
tokens: 160
---
f={0↦y1,1↦y1}; g=id; declared c={0↦y0,1↦y1}. Decide whether c=id∘f (i.e. c=f). Answer id_law_holds or id_law_violated.
<|tool|>python
f = {0: 'y1', 1: 'y1'}
c = {0: 'y0', 1: 'y1'}
print('id_law_holds' if len(c) == len(f) and all(c[i] == f[i] for i in f) else 'id_law_violated')
<|/tool|>
<|A|>id_law_violated<|/A|><|endoftext|>
```

```record
stage: 82.9
lane: verified_goal_sibling_82_9
seed: 5
source: sampler
tool: python
kind: value
tokens: 212
---
f={0↦y2,1↦y1,2↦y2,3↦y2}; g=id; declared c={0↦y1,1↦y1,2↦y2,3↦y2}. Decide whether c=id∘f (i.e. c=f). Answer id_law_holds or id_law_violated.
<|tool|>python
f = {0: 'y2', 1: 'y1', 2: 'y2', 3: 'y2'}
c = {0: 'y1', 1: 'y1', 2: 'y2', 3: 'y2'}
print('id_law_holds' if len(c) == len(f) and all(c[i] == f[i] for i in f) else 'id_law_violated')
<|/tool|>
<|A|>id_law_violated<|/A|><|endoftext|>
```

### 82.10 Composition Law Asked

Shape: Python label: `c == {i: g[f[i]] for i in f}`, or sizes and pointwise.

**82.10.** Largest admitted record of seeds 1-400: seed 5, 220 tokens

```lane
stage: 82.10
lane: verified_goal_sibling_82_10
tool: python
kind: value
type: label
op: b82_composite(d1, d2, d3)
```

```record
stage: 82.10
lane: verified_goal_sibling_82_10
seed: 1
source: sampler
tool: python
kind: value
tokens: 152
---
f={0↦m0,1↦n0}; g={m0↦z1,n0↦z1}; declared c={0↦z1,1↦z0}. Decide whether c=g∘f. Answer composed or composite_neq.
<|tool|>python
f = {0: 'm0', 1: 'n0'}
print('composed' if {0: 'z1', 1: 'z0'} == {i: {'m0': 'z1', 'n0': 'z1'}[f[i]] for i in f} else 'composite_neq')
<|/tool|>
<|A|>composite_neq<|/A|><|endoftext|>
```

```record
stage: 82.10
lane: verified_goal_sibling_82_10
seed: 2
source: sampler
tool: python
kind: value
tokens: 204
---
f={0↦n0,1↦n0,2↦n0,3↦m3}; g={m3↦z0,n0↦z1}; declared c={0↦z1,1↦z1,2↦z0,3↦z0}. Decide whether c=g∘f. Answer composed or composite_neq.
<|tool|>python
f = {0: 'n0', 1: 'n0', 2: 'n0', 3: 'm3'}
print('composed' if {0: 'z1', 1: 'z1', 2: 'z0', 3: 'z0'} == {i: {'m3': 'z0', 'n0': 'z1'}[f[i]] for i in f} else 'composite_neq')
<|/tool|>
<|A|>composite_neq<|/A|><|endoftext|>
```

```record
stage: 82.10
lane: verified_goal_sibling_82_10
seed: 3
source: sampler
tool: python
kind: value
tokens: 168
---
f={0↦m2,1↦m2}; g={m0↦z0,m2↦z1}; declared c={0↦z1,1↦z0}. Decide whether c=g∘f. Answer composed or composite_neq.
<|tool|>python
f = {0: 'm2', 1: 'm2'}
c = {0: 'z1', 1: 'z0'}
print('composed' if len(c) == len(f) and all(c[i] == {'m0': 'z0', 'm2': 'z1'}[f[i]] for i in f) else 'composite_neq')
<|/tool|>
<|A|>composite_neq<|/A|><|endoftext|>
```

```record
stage: 82.10
lane: verified_goal_sibling_82_10
seed: 5
source: sampler
tool: python
kind: value
tokens: 220
---
f={0↦m2,1↦n1,2↦m2,3↦m2}; g={m2↦z0,n1↦z0}; declared c={0↦z0,1↦z0,2↦z0,3↦z1}. Decide whether c=g∘f. Answer composed or composite_neq.
<|tool|>python
f = {0: 'm2', 1: 'n1', 2: 'm2', 3: 'm2'}
c = {0: 'z0', 1: 'z0', 2: 'z0', 3: 'z1'}
print('composed' if len(c) == len(f) and all(c[i] == {'m2': 'z0', 'n1': 'z0'}[f[i]] for i in f) else 'composite_neq')
<|/tool|>
<|A|>composite_neq<|/A|><|endoftext|>
```

### 82.11 Commutative Diagram Asked

Shape: Python label: the two paths of the square as dicts, or sizes and pointwise.

**82.11.** Largest admitted record of seeds 1-400: seed 7, 239 tokens

```lane
stage: 82.11
lane: verified_goal_sibling_82_11
tool: python
kind: value
type: label
op: b82_square(d1, d2, d3, d4)
```

```record
stage: 82.11
lane: verified_goal_sibling_82_11
seed: 1
source: sampler
tool: python
kind: value
tokens: 197
---
top={0↦a0,1↦a1}; right={a0↦p0,a1↦p1}; left={0↦b0,1↦b1}; bottom={b0↦p0,b1↦p0}. Decide whether the square commutes (ρ∘τ=β∘λ). Answer commutes or broken.
<|tool|>python
top = {0: 'a0', 1: 'a1'}
left = {0: 'b0', 1: 'b1'}
print('commutes' if len(top) == len(left) and all({'a0': 'p0', 'a1': 'p1'}[top[i]] == {'b0': 'p0', 'b1': 'p0'}[left[i]] for i in top) else 'broken')
<|/tool|>
<|A|>broken<|/A|><|endoftext|>
```

```record
stage: 82.11
lane: verified_goal_sibling_82_11
seed: 2
source: sampler
tool: python
kind: value
tokens: 197
---
top={0↦a0,1↦a0}; right={a0↦p1,a1↦p0}; left={0↦b0,1↦b1}; bottom={b0↦p1,b1↦p0}. Decide whether the square commutes (ρ∘τ=β∘λ). Answer commutes or broken.
<|tool|>python
top = {0: 'a0', 1: 'a0'}
left = {0: 'b0', 1: 'b1'}
print('commutes' if {i: {'a0': 'p1', 'a1': 'p0'}[top[i]] for i in top} == {i: {'b0': 'p1', 'b1': 'p0'}[left[i]] for i in left} else 'broken')
<|/tool|>
<|A|>broken<|/A|><|endoftext|>
```

```record
stage: 82.11
lane: verified_goal_sibling_82_11
seed: 3
source: sampler
tool: python
kind: value
tokens: 197
---
top={0↦a0,1↦a1}; right={a0↦p1,a1↦p0}; left={0↦b0,1↦b1}; bottom={b0↦p1,b1↦p1}. Decide whether the square commutes (ρ∘τ=β∘λ). Answer commutes or broken.
<|tool|>python
top = {0: 'a0', 1: 'a1'}
left = {0: 'b0', 1: 'b1'}
print('commutes' if len(top) == len(left) and all({'a0': 'p1', 'a1': 'p0'}[top[i]] == {'b0': 'p1', 'b1': 'p1'}[left[i]] for i in top) else 'broken')
<|/tool|>
<|A|>broken<|/A|><|endoftext|>
```

```record
stage: 82.11
lane: verified_goal_sibling_82_11
seed: 7
source: sampler
tool: python
kind: value
tokens: 239
---
top={0↦a0,1↦a1,2↦a0}; right={a0↦p0,a1↦p0}; left={0↦b0,1↦b1,2↦b2}; bottom={b0↦p0,b1↦p0,b2↦p0}. Decide whether the square commutes (ρ∘τ=β∘λ). Answer commutes or broken.
<|tool|>python
top = {0: 'a0', 1: 'a1', 2: 'a0'}
left = {0: 'b0', 1: 'b1', 2: 'b2'}
print('commutes' if len(top) == len(left) and all({'a0': 'p0', 'a1': 'p0'}[top[i]] == {'b0': 'p0', 'b1': 'p0', 'b2': 'p0'}[left[i]] for i in top) else 'broken')
<|/tool|>
<|A|>commutes<|/A|><|endoftext|>
```

### 82.14 Naturality Square Asked

Shape: Python label: the two paths of the naturality square as dicts, or sizes and pointwise.

**82.14.** Largest admitted record of seeds 1-400: seed 7, 297 tokens

```lane
stage: 82.14
lane: verified_goal_sibling_82_14
tool: python
kind: value
type: label
op: b82_naturality(d1, d2, d3, d4)
```

```record
stage: 82.14
lane: verified_goal_sibling_82_14
seed: 1
source: sampler
tool: python
kind: value
tokens: 237
---
Ff={p0↦P0,p1↦P1}; Gf={q0↦Q0,q1↦Q1}; η at the source objects: {p0↦q0,p1↦q1}; the declared η at the target objects: {P0↦Q0,P1↦Q1}. Decide whether the square commutes (Gf∘η=η∘Ff on every element). Answer commutes or broken.
<|tool|>python
Ff = {'p0': 'P0', 'p1': 'P1'}
eta_s = {'p0': 'q0', 'p1': 'q1'}
print('commutes' if {p: {'q0': 'Q0', 'q1': 'Q1'}[eta_s[p]] for p in eta_s} == {p: {'P0': 'Q0', 'P1': 'Q1'}[Ff[p]] for p in Ff} else 'broken')
<|/tool|>
<|A|>commutes<|/A|><|endoftext|>
```

```record
stage: 82.14
lane: verified_goal_sibling_82_14
seed: 2
source: sampler
tool: python
kind: value
tokens: 237
---
Ff={p0↦P0,p1↦P0}; Gf={q0↦Q0,q1↦Q0}; η at the source objects: {p0↦q0,p1↦q1}; the declared η at the target objects: {P0↦Q0,P1↦Q1}. Decide whether the square commutes (Gf∘η=η∘Ff on every element). Answer commutes or broken.
<|tool|>python
Ff = {'p0': 'P0', 'p1': 'P0'}
eta_s = {'p0': 'q0', 'p1': 'q1'}
print('commutes' if len(eta_s) == len(Ff) and all({'q0': 'Q0', 'q1': 'Q0'}[eta_s[p]] == {'P0': 'Q0', 'P1': 'Q1'}[Ff[p]] for p in Ff) else 'broken')
<|/tool|>
<|A|>commutes<|/A|><|endoftext|>
```

```record
stage: 82.14
lane: verified_goal_sibling_82_14
seed: 3
source: sampler
tool: python
kind: value
tokens: 236
---
Ff={p0↦P1,p1↦P1}; Gf={q0↦Q1,q1↦Q1}; η at the source objects: {p0↦q0,p1↦q1}; the declared η at the target objects: {P0↦Q1,P1↦Q0}. Decide whether the square commutes (Gf∘η=η∘Ff on every element). Answer commutes or broken.
<|tool|>python
Ff = {'p0': 'P1', 'p1': 'P1'}
eta_s = {'p0': 'q0', 'p1': 'q1'}
print('commutes' if len(eta_s) == len(Ff) and all({'q0': 'Q1', 'q1': 'Q1'}[eta_s[p]] == {'P0': 'Q1', 'P1': 'Q0'}[Ff[p]] for p in Ff) else 'broken')
<|/tool|>
<|A|>broken<|/A|><|endoftext|>
```

```record
stage: 82.14
lane: verified_goal_sibling_82_14
seed: 7
source: sampler
tool: python
kind: value
tokens: 297
---
Ff={p0↦P0,p1↦P1,p2↦P2}; Gf={q0↦Q0,q1↦Q1,q2↦Q2}; η at the source objects: {p0↦q0,p1↦q1,p2↦q2}; the declared η at the target objects: {P0↦Q0,P1↦Q1,P2↦Q2}. Decide whether the square commutes (Gf∘η=η∘Ff on every element). Answer commutes or broken.
<|tool|>python
Ff = {'p0': 'P0', 'p1': 'P1', 'p2': 'P2'}
eta_s = {'p0': 'q0', 'p1': 'q1', 'p2': 'q2'}
print('commutes' if {p: {'q0': 'Q0', 'q1': 'Q1', 'q2': 'Q2'}[eta_s[p]] for p in eta_s} == {p: {'P0': 'Q0', 'P1': 'Q1', 'P2': 'Q2'}[Ff[p]] for p in Ff} else 'broken')
<|/tool|>
<|A|>commutes<|/A|><|endoftext|>
```

### 82.15 Universal Property Asked

Shape: Python label: equal q-values force equal k-values, or the pairs (q(i), k(i)) are no more than q's values.

**82.15.** Largest admitted record of seeds 1-400: seed 11, 188 tokens

```lane
stage: 82.15
lane: verified_goal_sibling_82_15
tool: python
kind: value
type: label
op: b82_factor_through(d1, d2)
```

```record
stage: 82.15
lane: verified_goal_sibling_82_15
seed: 1
source: sampler
tool: python
kind: value
tokens: 164
---
q={0↦b,1↦a,2↦b}; k={0↦z1,1↦z0,2↦z0}. Decide whether k factors through q (∃k̄ with k=k̄∘q). Answer factors or no_factor.
<|tool|>python
q = {0: 'b', 1: 'a', 2: 'b'}
k = {0: 'z1', 1: 'z0', 2: 'z0'}
print('factors' if all(k[i] == k[j] for i in q for j in q if q[i] == q[j]) else 'no_factor')
<|/tool|>
<|A|>no_factor<|/A|><|endoftext|>
```

```record
stage: 82.15
lane: verified_goal_sibling_82_15
seed: 2
source: sampler
tool: python
kind: value
tokens: 164
---
q={0↦a,1↦b,2↦b}; k={0↦z1,1↦z0,2↦z1}. Decide whether k factors through q (∃k̄ with k=k̄∘q). Answer factors or no_factor.
<|tool|>python
q = {0: 'a', 1: 'b', 2: 'b'}
k = {0: 'z1', 1: 'z0', 2: 'z1'}
print('factors' if all(k[i] == k[j] for i in q for j in q if q[i] == q[j]) else 'no_factor')
<|/tool|>
<|A|>no_factor<|/A|><|endoftext|>
```

```record
stage: 82.15
lane: verified_goal_sibling_82_15
seed: 3
source: sampler
tool: python
kind: value
tokens: 164
---
q={0↦b,1↦a,2↦b}; k={0↦z0,1↦z1,2↦z1}. Decide whether k factors through q (∃k̄ with k=k̄∘q). Answer factors or no_factor.
<|tool|>python
q = {0: 'b', 1: 'a', 2: 'b'}
k = {0: 'z0', 1: 'z1', 2: 'z1'}
print('factors' if all(k[i] == k[j] for i in q for j in q if q[i] == q[j]) else 'no_factor')
<|/tool|>
<|A|>no_factor<|/A|><|endoftext|>
```

```record
stage: 82.15
lane: verified_goal_sibling_82_15
seed: 11
source: sampler
tool: python
kind: value
tokens: 188
---
q={0↦a,1↦a,2↦b,3↦a}; k={0↦z1,1↦z0,2↦z1,3↦z0}. Decide whether k factors through q (∃k̄ with k=k̄∘q). Answer factors or no_factor.
<|tool|>python
q = {0: 'a', 1: 'a', 2: 'b', 3: 'a'}
k = {0: 'z1', 1: 'z0', 2: 'z1', 3: 'z0'}
print('factors' if all(k[i] == k[j] for i in q for j in q if q[i] == q[j]) else 'no_factor')
<|/tool|>
<|A|>no_factor<|/A|><|endoftext|>
```

### 83.12 Bounded Minimum Asked

Shape: `IsLeast {v : ℤ | ∃ x : ℤ, lo ≤ x ∧ x ≤ hi ∧ v = x ^ 2} ?1`.

**83.12.** Largest admitted record of seeds 1-400: seed 2, 152 tokens

```lane
stage: 83.12
lane: verified_goal_sibling_83_12
tool: lean
kind: value
type: int
read: min=$0 => $0
hole-type: ℤ
op: b83_int_square_min(n1, n2)
```

```record
stage: 83.12
lane: verified_goal_sibling_83_12
seed: 1
source: sampler
tool: lean
kind: value
tokens: 145
---
Integer range [−12,−1]. Find the minimum of x² over x in this range.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℤ | ∃ x : ℤ, -12 ≤ x ∧ x ≤ -1 ∧ v = x ^ 2} 1 := by
  refine ⟨⟨-1, by norm_num, by norm_num, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  nlinarith
<|/tool|>
<|A|>min=1<|/A|><|endoftext|>
```

```record
stage: 83.12
lane: verified_goal_sibling_83_12
seed: 2
source: sampler
tool: lean
kind: value
tokens: 152
---
Integer range [−17,−14]. Find the minimum of x² over x in this range.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℤ | ∃ x : ℤ, -17 ≤ x ∧ x ≤ -14 ∧ v = x ^ 2} 196 := by
  refine ⟨⟨-14, by norm_num, by norm_num, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, h2, rfl⟩
  nlinarith
<|/tool|>
<|A|>min=196<|/A|><|endoftext|>
```

```record
stage: 83.12
lane: verified_goal_sibling_83_12
seed: 3
source: sampler
tool: lean
kind: value
tokens: 137
---
Integer range [−5,6]. Find the minimum of x² over x in this range.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℤ | ∃ x : ℤ, -5 ≤ x ∧ x ≤ 6 ∧ v = x ^ 2} 0 := by
  refine ⟨⟨0, by norm_num, by norm_num, by norm_num⟩, ?_⟩
  rintro v ⟨x, -, -, rfl⟩
  positivity
<|/tool|>
<|A|>min=0<|/A|><|endoftext|>
```

### 83.15 OLS Beta Asked

Shape: Python: the normal equations with Σy = T, or the centred form with ȳ = T/n.

**83.15.** Largest admitted record of seeds 1-400: seed 43, 206 tokens

```lane
stage: 83.15
lane: verified_goal_sibling_83_15
tool: python
kind: value
type: record
read: ($0, $1) => ($0, $1)
op: b83_least_squares_grid(n1, n2, n3, n4, d1, n9)
```

```record
stage: 83.15
lane: verified_goal_sibling_83_15
seed: 1
source: sampler
tool: python
kind: value
tokens: 195
---
Grid t=0,1,2,3 with y=[−2, 5, 8, 8], T=Σy=19. Find (b0,b1), the least-squares line y=b0+b1·t.
<|tool|>python
import sympy
t = [0, 1, 2, 3]
b1 = sympy.Rational(len(t) * sum(a * b for a, b in zip(t, [-2, 5, 8, 8])) - sum(t) * 19, len(t) * sum(a * a for a in t) - sum(t) ** 2)
print(((19 - b1 * sum(t)) / len(t), b1))
<|/tool|>
<|A|>(−1/5, 33/10)<|/A|><|endoftext|>
```

```record
stage: 83.15
lane: verified_goal_sibling_83_15
seed: 2
source: sampler
tool: python
kind: value
tokens: 201
---
Grid t=0,1,2,3 with y=[−4, −3, −3, 1], T=Σy=−9. Find (b0,b1), the least-squares line y=b0+b1·t.
<|tool|>python
import sympy
t = [0, 1, 2, 3]
tbar = sympy.Rational(sum(t), len(t))
ybar = sympy.Rational(-9, len(t))
b1 = sum((a - tbar) * (b - ybar) for a, b in zip(t, [-4, -3, -3, 1])) / sum((a - tbar) ** 2 for a in t)
print((ybar - b1 * tbar, b1))
<|/tool|>
<|A|>(−9/2, 3/2)<|/A|><|endoftext|>
```

```record
stage: 83.15
lane: verified_goal_sibling_83_15
seed: 3
source: sampler
tool: python
kind: value
tokens: 191
---
Grid t=0,1,2,3 with y=[−1, 5, 4, −2], T=Σy=6. Find (b0,b1), the least-squares line y=b0+b1·t.
<|tool|>python
import sympy
t = [0, 1, 2, 3]
b1 = sympy.Rational(len(t) * sum(a * b for a, b in zip(t, [-1, 5, 4, -2])) - sum(t) * 6, len(t) * sum(a * a for a in t) - sum(t) ** 2)
print(((6 - b1 * sum(t)) / len(t), b1))
<|/tool|>
<|A|>(21/10, −2/5)<|/A|><|endoftext|>
```

```record
stage: 83.15
lane: verified_goal_sibling_83_15
seed: 43
source: sampler
tool: python
kind: value
tokens: 206
---
Grid t=0,1,2,3 with y=[−4, 0, 7, 8], T=Σy=11. Find (b0,b1), the least-squares line y=b0+b1·t.
<|tool|>python
import sympy
t = [0, 1, 2, 3]
tbar = sympy.Rational(sum(t), len(t))
ybar = sympy.Rational(11, len(t))
b1 = sum((a - tbar) * (b - ybar) for a, b in zip(t, [-4, 0, 7, 8])) / sum((a - tbar) ** 2 for a in t)
print((ybar - b1 * tbar, b1))
<|/tool|>
<|A|>(−37/10, 43/10)<|/A|><|endoftext|>
```

### 84.11 BFS Layer Count Asked

Shape: Python: BFS by levels (`while levels[-1]:`) or over a list queue with a depth dict.

**84.11.** Largest admitted record of seeds 1-400: seed 12, 209 tokens

```lane
stage: 84.11
lane: verified_goal_sibling_84_11
tool: python
kind: value
type: int
read: layers=$0 => $0
op: search('edges=\\d+-\\d+;\\d+-\\d+\\. ', q) => b84_bfs_layers_2(n1, n2, n3, n4, n5, n6)
op: search('edges=\\d+-\\d+;\\d+-\\d+;\\d+-\\d+\\. ', q) => b84_bfs_layers_3(n1, n2, n3, n4, n5, n6, n7, n8)
op: search('edges=\\d+-\\d+;\\d+-\\d+;\\d+-\\d+;\\d+-\\d+\\. ', q) => b84_bfs_layers_4(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10)
op: search('edges=\\d+-\\d+;\\d+-\\d+;\\d+-\\d+;\\d+-\\d+;\\d+-\\d+\\. ', q) => b84_bfs_layers_5(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12)
op: search('edges=\\d+-\\d+;\\d+-\\d+;\\d+-\\d+;\\d+-\\d+;\\d+-\\d+;\\d+-\\d+\\. ', q) => b84_bfs_layers_6(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13, n14)
op: b84_bfs_layers_7(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13, n14, n15, n16)
```

```record
stage: 84.11
lane: verified_goal_sibling_84_11
seed: 1
source: sampler
tool: python
kind: value
tokens: 179
---
Graph 0..4, edges=0-1;1-2;0-3;3-4. Find the number of BFS layers from root 0.
<|tool|>python
edges = [(0, 1), (1, 2), (0, 3), (3, 4)]
arcs = edges + [(w, u) for u, w in edges]
depth = {0: 1}
queue = [0]
for u in queue:
    depth |= {w: depth[u] + 1 for v, w in arcs if v == u and w not in depth}
    queue += [w for v, w in arcs if v == u and w not in queue]
print(max(depth[w] for w in queue))
<|/tool|>
<|A|>layers=3<|/A|><|endoftext|>
```

```record
stage: 84.11
lane: verified_goal_sibling_84_11
seed: 2
source: sampler
tool: python
kind: value
tokens: 131
---
Graph 0..3, edges=0-1;0-2;1-3. Find the number of BFS layers from root 0.
<|tool|>python
edges = [(0, 1), (0, 2), (1, 3)]
levels = [{0}]
while levels[-1]:
    levels += [({w for u, w in edges if u in levels[-1]} | {u for u, w in edges if w in levels[-1]}) - set().union(*levels)]
print(len(levels) - 1)
<|/tool|>
<|A|>layers=3<|/A|><|endoftext|>
```

```record
stage: 84.11
lane: verified_goal_sibling_84_11
seed: 3
source: sampler
tool: python
kind: value
tokens: 141
---
Graph 0..4, edges=0-1;1-2;2-3;3-4. Find the number of BFS layers from root 0.
<|tool|>python
edges = [(0, 1), (1, 2), (2, 3), (3, 4)]
levels = [{0}]
while levels[-1]:
    levels += [({w for u, w in edges if u in levels[-1]} | {u for u, w in edges if w in levels[-1]}) - set().union(*levels)]
print(len(levels) - 1)
<|/tool|>
<|A|>layers=5<|/A|><|endoftext|>
```

```record
stage: 84.11
lane: verified_goal_sibling_84_11
seed: 4
source: sampler
tool: python
kind: value
tokens: 151
---
Graph 0..4, edges=0-1;0-2;2-3;3-4;0-4. Find the number of BFS layers from root 0.
<|tool|>python
edges = [(0, 1), (0, 2), (2, 3), (3, 4), (0, 4)]
levels = [{0}]
while levels[-1]:
    levels += [({w for u, w in edges if u in levels[-1]} | {u for u, w in edges if w in levels[-1]}) - set().union(*levels)]
print(len(levels) - 1)
<|/tool|>
<|A|>layers=3<|/A|><|endoftext|>
```

```record
stage: 84.11
lane: verified_goal_sibling_84_11
seed: 9
source: sampler
tool: python
kind: value
tokens: 161
---
Graph 0..6, edges=0-1;1-2;0-3;1-4;0-5;2-6. Find the number of BFS layers from root 0.
<|tool|>python
edges = [(0, 1), (1, 2), (0, 3), (1, 4), (0, 5), (2, 6)]
levels = [{0}]
while levels[-1]:
    levels += [({w for u, w in edges if u in levels[-1]} | {u for u, w in edges if w in levels[-1]}) - set().union(*levels)]
print(len(levels) - 1)
<|/tool|>
<|A|>layers=4<|/A|><|endoftext|>
```

```record
stage: 84.11
lane: verified_goal_sibling_84_11
seed: 12
source: sampler
tool: python
kind: value
tokens: 209
---
Graph 0..6, edges=0-1;1-2;0-3;3-4;0-5;2-6;5-3. Find the number of BFS layers from root 0.
<|tool|>python
edges = [(0, 1), (1, 2), (0, 3), (3, 4), (0, 5), (2, 6), (5, 3)]
arcs = edges + [(w, u) for u, w in edges]
depth = {0: 1}
queue = [0]
for u in queue:
    depth |= {w: depth[u] + 1 for v, w in arcs if v == u and w not in depth}
    queue += [w for v, w in arcs if v == u and w not in queue]
print(max(depth[w] for w in queue))
<|/tool|>
<|A|>layers=4<|/A|><|endoftext|>
```

### 84.13 Inverse Reversal Claim Stated

Shape: `g⁻¹ * f⁻¹ = (g * f)⁻¹` or `≠`, f and g binders in `Equiv.Perm (Fin 3)` by cycle notation, the identity `(1 : Equiv.Perm (Fin 3))` in place.

**84.13.** Largest admitted record of seeds 1-400: seed 12, 195 tokens

```lane
stage: 84.13
lane: verified_goal_sibling_84_13
tool: lean
kind: verdict
type: inverse_reversal_holds => label
type: inverse_reversal_violated => label
wording: 0 1 2
op: b84_perm_inverse_reversal(d1, d2)
```

```record
stage: 84.13
lane: verified_goal_sibling_84_13
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 192
---
f={0↦0,1↦2,2↦1}; g={0↦0,1↦1,2↦2} (permutations). Let h=g∘f. Decide whether the declared candidate g⁻¹∘f⁻¹ (reversed order) equals h⁻¹. Answer inverse_reversal_holds or inverse_reversal_violated.
<|tool|>lean
import Mathlib
theorem t (f : Equiv.Perm (Fin 3)) (h1 : f = c[1, 2]) : (1 : Equiv.Perm (Fin 3))⁻¹ * f⁻¹ = ((1 : Equiv.Perm (Fin 3)) * f)⁻¹ := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>inverse_reversal_holds<|/A|><|endoftext|>
```

```record
stage: 84.13
lane: verified_goal_sibling_84_13
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 188
---
f={0↦0,1↦2,2↦1}; g={0↦1,1↦0,2↦2} (permutations). Let h=g∘f. Decide whether the declared candidate g⁻¹∘f⁻¹ (reversed order) equals h⁻¹. Answer inverse_reversal_holds or inverse_reversal_violated.
<|tool|>lean
import Mathlib
theorem t (f g : Equiv.Perm (Fin 3)) (h1 : f = c[1, 2]) (h2 : g = c[0, 1]) : g⁻¹ * f⁻¹ ≠ (g * f)⁻¹ := by
  subst h1 h2
  decide +kernel
<|/tool|>
<|A|>inverse_reversal_violated<|/A|><|endoftext|>
```

```record
stage: 84.13
lane: verified_goal_sibling_84_13
seed: 3
source: sampler
tool: lean
kind: verdict
tokens: 188
---
f={0↦0,1↦2,2↦1}; g={0↦2,1↦1,2↦0} (permutations). Let h=g∘f. Decide whether the declared candidate g⁻¹∘f⁻¹ (reversed order) equals h⁻¹. Answer inverse_reversal_holds or inverse_reversal_violated.
<|tool|>lean
import Mathlib
theorem t (f g : Equiv.Perm (Fin 3)) (h1 : f = c[1, 2]) (h2 : g = c[0, 2]) : g⁻¹ * f⁻¹ ≠ (g * f)⁻¹ := by
  subst h1 h2
  decide +kernel
<|/tool|>
<|A|>inverse_reversal_violated<|/A|><|endoftext|>
```

```record
stage: 84.13
lane: verified_goal_sibling_84_13
seed: 12
source: sampler
tool: lean
kind: verdict
tokens: 195
---
f={0↦1,1↦2,2↦0}; g={0↦0,1↦1,2↦2} (permutations). Let h=g∘f. Decide whether the declared candidate g⁻¹∘f⁻¹ (reversed order) equals h⁻¹. Answer inverse_reversal_holds or inverse_reversal_violated.
<|tool|>lean
import Mathlib
theorem t (f : Equiv.Perm (Fin 3)) (h1 : f = c[0, 1, 2]) : (1 : Equiv.Perm (Fin 3))⁻¹ * f⁻¹ = ((1 : Equiv.Perm (Fin 3)) * f)⁻¹ := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>inverse_reversal_holds<|/A|><|endoftext|>
```

### 84.15 Residue Attainment Asked

Shape: `∃ r ∈ Finset.range m, r ^ e % m = t` or its negation.

**84.15.** Largest admitted record of seeds 1-400: seed 68, 103 tokens

```lane
stage: 84.15
lane: verified_goal_sibling_84_15
tool: lean
kind: verdict
type: attained => label
type: no_solution => label
wording: 0
op: search('to the square,', q) => b84_power_hit_square(n1, n2, n3)
op: search('to the cube,', q) => b84_power_hit_cube(n1, n2, n3)
op: b84_power_hit_fourth(n1, n2, n3)
```

```record
stage: 84.15
lane: verified_goal_sibling_84_15
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 93
---
For r=0..3, f(r)=r to the cube, taken mod 4. target=0. Decide whether target is attained by some f(r). Answer attained or no_solution.
<|tool|>lean
import Mathlib
theorem t : ∃ r ∈ Finset.range 4, r ^ 3 % 4 = 0 := by
  decide +kernel
<|/tool|>
<|A|>attained<|/A|><|endoftext|>
```

```record
stage: 84.15
lane: verified_goal_sibling_84_15
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 96
---
For r=0..2, f(r)=r to the square, taken mod 3. target=2. Decide whether target is attained by some f(r). Answer attained or no_solution.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ r ∈ Finset.range 3, r ^ 2 % 3 = 2 := by
  decide +kernel
<|/tool|>
<|A|>no_solution<|/A|><|endoftext|>
```

```record
stage: 84.15
lane: verified_goal_sibling_84_15
seed: 3
source: sampler
tool: lean
kind: verdict
tokens: 97
---
For r=0..10, f(r)=r to the square, taken mod 11. target=3. Decide whether target is attained by some f(r). Answer attained or no_solution.
<|tool|>lean
import Mathlib
theorem t : ∃ r ∈ Finset.range 11, r ^ 2 % 11 = 3 := by
  decide +kernel
<|/tool|>
<|A|>attained<|/A|><|endoftext|>
```

```record
stage: 84.15
lane: verified_goal_sibling_84_15
seed: 4
source: sampler
tool: lean
kind: verdict
tokens: 94
---
For r=0..3, f(r)=r to the fourth power, taken mod 4. target=1. Decide whether target is attained by some f(r). Answer attained or no_solution.
<|tool|>lean
import Mathlib
theorem t : ∃ r ∈ Finset.range 4, r ^ 4 % 4 = 1 := by
  decide +kernel
<|/tool|>
<|A|>attained<|/A|><|endoftext|>
```

```record
stage: 84.15
lane: verified_goal_sibling_84_15
seed: 5
source: sampler
tool: lean
kind: verdict
tokens: 100
---
For r=0..13, f(r)=r to the cube, taken mod 14. target=2. Decide whether target is attained by some f(r). Answer attained or no_solution.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ r ∈ Finset.range 14, r ^ 3 % 14 = 2 := by
  decide +kernel
<|/tool|>
<|A|>no_solution<|/A|><|endoftext|>
```

```record
stage: 84.15
lane: verified_goal_sibling_84_15
seed: 15
source: sampler
tool: lean
kind: verdict
tokens: 97
---
For r=0..2, f(r)=r to the fourth power, taken mod 3. target=2. Decide whether target is attained by some f(r). Answer attained or no_solution.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ r ∈ Finset.range 3, r ^ 4 % 3 = 2 := by
  decide +kernel
<|/tool|>
<|A|>no_solution<|/A|><|endoftext|>
```

```record
stage: 84.15
lane: verified_goal_sibling_84_15
seed: 68
source: sampler
tool: lean
kind: verdict
tokens: 103
---
For r=0..13, f(r)=r to the fourth power, taken mod 14. target=12. Decide whether target is attained by some f(r). Answer attained or no_solution.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ r ∈ Finset.range 14, r ^ 4 % 14 = 12 := by
  decide +kernel
<|/tool|>
<|A|>no_solution<|/A|><|endoftext|>
```

### 84.16 Modular Inverse Asked

Shape: `a * ?1 % m = 1 ∧ ?1 < m`.

**84.16.** Largest admitted record of seeds 1-400: seed 3, 84 tokens

```lane
stage: 84.16
lane: verified_goal_sibling_84_16
tool: lean
kind: value
type: int
read: inv=$0 => $0
hole-type: ℕ
op: b84_zmod_inverse(n1, n2)
```

```record
stage: 84.16
lane: verified_goal_sibling_84_16
seed: 1
source: sampler
tool: lean
kind: value
tokens: 81
---
a=15 mod m=26. Find the modular inverse of a mod m (the unique inv with a·inv≡1 mod m).
<|tool|>lean
import Mathlib
theorem t : 15 * 7 % 26 = 1 ∧ 7 < 26 := by
  decide +kernel
<|/tool|>
<|A|>inv=7<|/A|><|endoftext|>
```

```record
stage: 84.16
lane: verified_goal_sibling_84_16
seed: 2
source: sampler
tool: lean
kind: value
tokens: 81
---
a=37 mod m=59. Find the modular inverse of a mod m (the unique inv with a·inv≡1 mod m).
<|tool|>lean
import Mathlib
theorem t : 37 * 8 % 59 = 1 ∧ 8 < 59 := by
  decide +kernel
<|/tool|>
<|A|>inv=8<|/A|><|endoftext|>
```

```record
stage: 84.16
lane: verified_goal_sibling_84_16
seed: 3
source: sampler
tool: lean
kind: value
tokens: 84
---
a=16 mod m=33. Find the modular inverse of a mod m (the unique inv with a·inv≡1 mod m).
<|tool|>lean
import Mathlib
theorem t : 16 * 31 % 33 = 1 ∧ 31 < 33 := by
  decide +kernel
<|/tool|>
<|A|>inv=31<|/A|><|endoftext|>
```

### 84.17 Parity-Square Residue Asked

Shape: `n ^ 2 % 8 = ?1`.

**84.17.** Largest admitted record of seeds 1-400: seed 3, 52 tokens

```lane
stage: 84.17
lane: verified_goal_sibling_84_17
tool: lean
kind: value
type: int
hole-type: ℕ
op: b84_square_mod(n1, n2)
```

```record
stage: 84.17
lane: verified_goal_sibling_84_17
seed: 1
source: sampler
tool: lean
kind: value
tokens: 50
---
n=34. Find n² mod 8.
<|tool|>lean
import Mathlib
theorem t : 34 ^ 2 % 8 = 4 := by
  decide +kernel
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 84.17
lane: verified_goal_sibling_84_17
seed: 2
source: sampler
tool: lean
kind: value
tokens: 50
---
n=31. Find n² mod 8.
<|tool|>lean
import Mathlib
theorem t : 31 ^ 2 % 8 = 1 := by
  decide +kernel
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 84.17
lane: verified_goal_sibling_84_17
seed: 3
source: sampler
tool: lean
kind: value
tokens: 52
---
n=280. Find n² mod 8.
<|tool|>lean
import Mathlib
theorem t : 280 ^ 2 % 8 = 0 := by
  decide +kernel
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

### 84.20 Broad Capstone BFS Layers Asked

Shape: as 84.11.

**84.20.** Largest admitted record of seeds 1-400: seed 19, 212 tokens

```lane
stage: 84.20
lane: verified_goal_sibling_84_20
tool: python
kind: value
type: int
read: layers=$0 => $0
op: search('edges=\\d+-\\d+;\\d+-\\d+\\. ', q) => b84_bfs_layers_2(n1, n2, n3, n4, n5, n6)
op: search('edges=\\d+-\\d+;\\d+-\\d+;\\d+-\\d+\\. ', q) => b84_bfs_layers_3(n1, n2, n3, n4, n5, n6, n7, n8)
op: search('edges=\\d+-\\d+;\\d+-\\d+;\\d+-\\d+;\\d+-\\d+\\. ', q) => b84_bfs_layers_4(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10)
op: search('edges=\\d+-\\d+;\\d+-\\d+;\\d+-\\d+;\\d+-\\d+;\\d+-\\d+\\. ', q) => b84_bfs_layers_5(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12)
op: search('edges=\\d+-\\d+;\\d+-\\d+;\\d+-\\d+;\\d+-\\d+;\\d+-\\d+;\\d+-\\d+\\. ', q) => b84_bfs_layers_6(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13, n14)
op: b84_bfs_layers_7(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13, n14, n15, n16)
```

```record
stage: 84.20
lane: verified_goal_sibling_84_20
seed: 1
source: sampler
tool: python
kind: value
tokens: 172
---
Random tree on vertices 0..3, edges=0-1;1-2;0-3. Find the number of BFS layers from root 0.
<|tool|>python
edges = [(0, 1), (1, 2), (0, 3)]
arcs = edges + [(w, u) for u, w in edges]
depth = {0: 1}
queue = [0]
for u in queue:
    depth |= {w: depth[u] + 1 for v, w in arcs if v == u and w not in depth}
    queue += [w for v, w in arcs if v == u and w not in queue]
print(max(depth[w] for w in queue))
<|/tool|>
<|A|>layers=3<|/A|><|endoftext|>
```

```record
stage: 84.20
lane: verified_goal_sibling_84_20
seed: 2
source: sampler
tool: python
kind: value
tokens: 162
---
Random tree on vertices 0..2, edges=0-1;1-2. Find the number of BFS layers from root 0.
<|tool|>python
edges = [(0, 1), (1, 2)]
arcs = edges + [(w, u) for u, w in edges]
depth = {0: 1}
queue = [0]
for u in queue:
    depth |= {w: depth[u] + 1 for v, w in arcs if v == u and w not in depth}
    queue += [w for v, w in arcs if v == u and w not in queue]
print(max(depth[w] for w in queue))
<|/tool|>
<|A|>layers=3<|/A|><|endoftext|>
```

```record
stage: 84.20
lane: verified_goal_sibling_84_20
seed: 3
source: sampler
tool: python
kind: value
tokens: 134
---
Random tree on vertices 0..3, edges=0-1;1-2;2-3. Find the number of BFS layers from root 0.
<|tool|>python
edges = [(0, 1), (1, 2), (2, 3)]
levels = [{0}]
while levels[-1]:
    levels += [({w for u, w in edges if u in levels[-1]} | {u for u, w in edges if w in levels[-1]}) - set().union(*levels)]
print(len(levels) - 1)
<|/tool|>
<|A|>layers=4<|/A|><|endoftext|>
```

```record
stage: 84.20
lane: verified_goal_sibling_84_20
seed: 5
source: sampler
tool: python
kind: value
tokens: 202
---
Random tree on vertices 0..6, edges=0-1;0-2;0-3;0-4;0-5;0-6. Find the number of BFS layers from root 0.
<|tool|>python
edges = [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6)]
arcs = edges + [(w, u) for u, w in edges]
depth = {0: 1}
queue = [0]
for u in queue:
    depth |= {w: depth[u] + 1 for v, w in arcs if v == u and w not in depth}
    queue += [w for v, w in arcs if v == u and w not in queue]
print(max(depth[w] for w in queue))
<|/tool|>
<|A|>layers=2<|/A|><|endoftext|>
```

```record
stage: 84.20
lane: verified_goal_sibling_84_20
seed: 7
source: sampler
tool: python
kind: value
tokens: 144
---
Random tree on vertices 0..4, edges=0-1;0-2;0-3;0-4. Find the number of BFS layers from root 0.
<|tool|>python
edges = [(0, 1), (0, 2), (0, 3), (0, 4)]
levels = [{0}]
while levels[-1]:
    levels += [({w for u, w in edges if u in levels[-1]} | {u for u, w in edges if w in levels[-1]}) - set().union(*levels)]
print(len(levels) - 1)
<|/tool|>
<|A|>layers=2<|/A|><|endoftext|>
```

```record
stage: 84.20
lane: verified_goal_sibling_84_20
seed: 9
source: sampler
tool: python
kind: value
tokens: 154
---
Random tree on vertices 0..5, edges=0-1;0-2;0-3;0-4;2-5. Find the number of BFS layers from root 0.
<|tool|>python
edges = [(0, 1), (0, 2), (0, 3), (0, 4), (2, 5)]
levels = [{0}]
while levels[-1]:
    levels += [({w for u, w in edges if u in levels[-1]} | {u for u, w in edges if w in levels[-1]}) - set().union(*levels)]
print(len(levels) - 1)
<|/tool|>
<|A|>layers=3<|/A|><|endoftext|>
```

```record
stage: 84.20
lane: verified_goal_sibling_84_20
seed: 19
source: sampler
tool: python
kind: value
tokens: 212
---
Random tree on vertices 0..7, edges=0-1;1-2;2-3;3-4;4-5;5-6;6-7. Find the number of BFS layers from root 0.
<|tool|>python
edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7)]
arcs = edges + [(w, u) for u, w in edges]
depth = {0: 1}
queue = [0]
for u in queue:
    depth |= {w: depth[u] + 1 for v, w in arcs if v == u and w not in depth}
    queue += [w for v, w in arcs if v == u and w not in queue]
print(max(depth[w] for w in queue))
<|/tool|>
<|A|>layers=8<|/A|><|endoftext|>
```

## 4. None lanes

The coverage rows hold each reason with its count over seeds 1-400 (`ignored/spec03/w-vb80/run/facts80.txt`, `facts8x.txt`, `asks.md`). The groups:

- **Parents asking for nothing (42 stages: 80.1-80.8, 81.1-81.8, 82.1-82.8, 83.1-83.8, 84.1-84.10).** [QUESTIONS-71-84.md](../QUESTIONS-71-84.md) classes every one GENERIC, LABEL-ONLY or TERM: the question is one of hundreds of frames around a data dump (306 to 400 frames per stage) and never names the quantity. Its sibling is the stage that asks; 20 of the 42 siblings are records.
- **Reader gap (9 siblings: 80.12, 80.13, 80.14, 81.10, 81.11, 81.13, 81.14, 81.15; 81.12 also).** The data the question asks about has no reading in `ops/transcribe.py`: a list of support pairs (80.12), a request or an affine map in prose (80.13, 80.14), a centre named by a letter (81.10), a union of intervals (81.11), a half-open interval (81.12), a topology `⟨…⟩` (81.13, 81.15), and a vertex range whose bound is lost (81.14). An op cannot take what the transcriber cannot read, and a reading is not an op module's to add.
- **Copies (82.12, 84.12, 84.18, 84.19; 81.12 by its brackets).** The answer is printed data: two map entries, a conjunction of printed bits, the equality of two printed tags, the product of two printed numbers.
- **Unasked label or field (83.10, 83.11, 83.13, 83.16).** Ruling 4 of 2026-11-06: an unasked field is `none`.
- **Unused givens (83.14, 84.14).** L31 needs each question number in the statement, a hypothesis the proof never reads prints a warning (L50), and the numbers vary per draw, so no `wording:` line exempts them.
- **Unstated order (83.9).** The pair of eigenvalues has no order the question states.
- **The relabeling functor (82.13, 82.16).** F: i ↦ x_i turns a number into a name. A program writes that only with `str()` or string formatting, which L25 bans, and a Lean statement needs a carrier for the names.

## 5. Contract check

- Trace shape fixed by the question: each lane's `op:` lines are chosen by question text only (the number of atoms, edges or points, the ball's kind and radius form, the exponent word); one draw selects exactly one line (every draw of seeds 1-400 compiles, `ignored/spec03/w-vb80/run/logs/compile.log`).
- Answer not copyable: the verdict lanes list their labels in the question as options, which is the asked form; the value lanes compute their value (§5 of the gate report has the value-leak count per lane).
- Modal share: nine two-label lanes sit at 50% to 54% (81.9, 82.9-82.11, 82.14, 82.15, 84.13, 84.15) and 81.16 at 50%, 84.11 at 56%; each label is computed from the data (`metric`: three axioms decided; `composed`: g∘f against c; `attained`: a search over the residues), not read from a token. Every record lane has at least 36 instances (W-D83 floor 7).
- Admission BEFORE and AFTER, collisions, exemplars and empty Lean responses: `ignored/spec03/orch/gates/W-VB80.md` (N4), outputs in `ignored/spec03/w-vb80/before` and `after`.

## 6. Conventions

- The atoms `a`, `b`, `c`, … of a measure (80.10) and the points 0, 1, 2, … of a finite metric (81.9, 81.16) are the elements 0, 1, 2, … of `Fin n` in the question's order.
- A measure is written in place as a sum of `NNReal` multiples of `MeasureTheory.Measure.dirac`, each mass ascribed `NNReal` (an unascribed `(3 / 2) •` is ℕ division); f is the vector `![(f(a) : ℝ), …]` with its first entry ascribed.
- Scoped notation outside the STYLE §5.1 open table is not written: `MeasureTheory.integral μ f`, not `∫ x, f x ∂μ`.
- A distance table read once (81.16) is written in place with its type `(![![…]] : Fin 3 → Fin 3 → ℚ)`; read many times (81.9) it is a binder `d` with its defining equation. Every `∀` and `fun` binder is typed (`∀ i j : Fin k`, `fun j : Fin 3`).
- A permutation of {0, 1, 2} is written in Mathlib's cycle notation (`c[1, 2]`, `c[0, 1, 2]`, `1` for the identity), each cycle from its least point.
- A residue is `b ^ e % m = r` over ℕ and a modular inverse `a * ?1 % m = 1 ∧ ?1 < m` (STYLE §5.6); the hole type stays ℕ for every m, which `ZMod m` would not.
- A Python program writes a map the question lists as a dict of its keys and names, as the question writes them; a map read once is written where it is used (STYLE §4.3), a map read twice is bound under the question's name.

## 7. Open questions for the maintainer

- A W-READ pass for support-pair lists (80.12), unions of intervals (81.11), topologies `⟨…⟩` (81.13, 81.15), letter-named centres (81.10) and vertex ranges `0..n` (81.14, which also feeds 84.11 and 84.20) would turn up to seven lanes into op work. Is that pass wanted before Phase A?
- 81.10's real-line family (193/400) passes everything a lane needs; the letter family is the reader gap. Is an `exclude:` that rejects 207/400 draws acceptable here (L66 needs a ruling over half)?
- 83.12 answers `min=…` and the question says "Find the minimum of x²". The record keeps it (the Lean record carries the value, never the label); if `min` counts as an unasked label (Ruling 4), the lane becomes `none`.

## 8. Requirements and defects

Question defects of the stages above, for the repair queue. Generators are not edited here (R1).

| id | requirement | class | blocks the tool record? | evidence |
|---|---|---|---|---|
| B-1 | 80.9: A ∪ B is every atom on every draw, so μ(A∪B) is the total mass and the union is never tested. | degenerate instance | No (80.9 record) | 400/400; seed 1 `mu: a=1, b=6, c=4. Let A={a}, B={b,c}` → 11. |
| B-2 | 80.16: the partition is always A={a}, B={b}. | degenerate instance | No (80.16 record) | 400/400. |
| B-3 | 80.11 and 80.16 ask for E[X] and define f, never X. | undefined name | No (records read f) | 400/400 each; seed 1 of 80.11 `f: a=2, b=3. … find E[X]=∫X dμ/μ(Ω)`. |
| B-4 | 81.12: the bracket pair alone decides compactness. | surface-decided | Yes (81.12 `none`) | 400/400: `[a,b]` → compact, every other pair → not_compact. |
| B-5 | 83.9: the eigenvalue pair has no stated order. | unstated order | Yes (83.9 `none`) | largest first 280/400, smallest first 64, equal 56. |
| B-6 | 83.10: 282/400 answers begin `unique, `, a field the question does not ask. | unasked field | Yes (83.10 `none`) | seed 1 `unique, (33/43, 15/43)`. |
| B-7 | 83.11: the answer `x=… mod 35` has a label in no question and restates the modulus. | unasked label | Yes (83.11 `none`) | 0/400 write `x`; seed 1 `x=15 mod 35`. |
| B-8 | 83.14: `probe=(…)` is never used, and the answer is the squared norm of the stated iz. | unused given; copy | Yes (83.14 `none`) | 400/400 each. |
| B-9 | 83.13 `orbits=`, 83.16 `max_var=`: labels in no question; 83.16's distribution needs a convention. | unasked label | Yes (`none`) | 0/400 each. |
| B-10 | 84.14 states `up to n=…` and `sampled at n=…,…`, which the asked C(n) never uses. | unused givens | Yes (84.14 `none`) | 400/400. |
| B-11 | 84.19's answer is m·k of two printed numbers; G is never stated. | copy | Yes (84.19 `none`) | 400/400. |
| B-12 | 82.12, 84.12, 84.18: the answer is printed data (map entries, bits, tag equality). | copy | Yes (`none`) | 400/400 each. |
| B-13 | 84.13 calls the candidate g⁻¹∘f⁻¹ "(reversed order)"; the reversed order of g∘f is f⁻¹∘g⁻¹. The answer is computed for g⁻¹∘f⁻¹ as written. | misleading wording | No (84.13 record states g⁻¹ * f⁻¹) | 400/400; seed 1. |
| B-14 | 82.13 and 82.16 state their functor as a relabeling of numbers into names (i ↦ x_i); a question over the same maps with numeric images would let a program check the law. | notation | Yes (82.13, 82.16 `none`) | 400/400. |
| B-15 | 80.11, 80.15 and 80.16 draw instances where E[X] is a printed value: one nonzero mass, one f value at every atom, or one conditional mean in every part. | copy | No (`degenerate:` lines drop them) | 80.16 122/400 (one mass 0: 59, one f value: 69, overlap 6), 80.11 18/400 (7, 11), 80.15 7/400; 80.16 `mu: a=0, b=2. f: a=3, b=5` → 5, `mu: a=3, b=3. f: a=1, b=1` → 1; 80.15 `[(1/2,3), (1/2,3)]` → 3. |

Lint: `lint_records.py` on this file, SUMMARY and self-test in `ignored/spec03/orch/gates/W-VB80.md` (N5).
