# Trace family: verified_goal (bands 58-62: geometry, inequality, functional-equation, combinatorics and mixed leaves)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-11-06, W-VG58; W-GFIX58 the same day: nine generator fixes, seven new record lanes); the `lint_records.py` results are in the W-VG58 and W-GFIX58 gate files.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-VG58 (Spec 03 stage building, T-703). Date: 2026-11-06. Measured at `d8278a3` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is a Lean op lane (STYLE v3.0 §8.5). The new
ops are in `ops/lean_vgoal.py` (W-VG58). Six lanes reuse an op of another
module, because the concept and its statement form are the same (STYLE §5.6):
58.4 `pt_midpoint` and 62.3 `pt_distance` (`lean_geometry.py`), 59.2.1 and
59.2.3 `sum_square_amgm_gap` (`lean_closure_a.py`), 61.1 `derangement_count`
and 61.2.3 `tree_edge_count` (`lean_counting.py`). One new op wraps an
existing one under the label its lane uses: `regular_graph_edges_or_none`
(61.2.1) states the statements of 15.16 `regular_graph_or_infeasible` with
the label `none` in place of `infeasible`, and adds the value check that op
does not make. Each new op computes the value from the question's numbers and
refuses a guess that is not that value (`value_disagrees`) or that names
another outcome (`verdict_disagrees`). `derangement_count` and
`tree_edge_count` make no value check of their own: a wrong guess reaches the
kernel, `t` fails and admission rejects the row. An op also refuses numbers
that are not an instance of the object it states (`op_arg_type`): a radius
that is not positive, a table that is not a function on {0..n−1}, a
formula the question writes with other numbers than the statement's, a
Catalan index past the measured budget.

The questions of these bands are one sentence, "{verb} the {task} {prep}
{data}." (`generators/verified_goal.py`), with the data in prose (`A=(-3,0)`,
`x=37, y=42`, `f={0:4,1:5}`, `a=9, m=5`) and no `$...$` span, so every
op reads question numbers (`nN`), points, lists and tables (`dN`) and, for the
x0 a sentence ends with, a prose value (`eN`).

Many stages of these bands draw the same questions as a sibling, byte for
byte at the same seed (§4, §8 B-1). Each such group gets one record lane, at
the stage whose name fits the computation; the others are `none`.

**Result.** 55 lanes. 32 `record` (32 Lean, 0 Python), 0 `beside`, 23 `none`
(9 of them a reader gap, 12 duplicates of a record lane). W-GFIX58 (2026-11-06) fixed nine generators of these bands under the none plan (c) of the 2026-11-06 rulings; seven of their lanes are records now (§4, §8).

## 1. Substages covered

Every stage is one generator `verified_goal_<band>_<k>` of
`src/olympiad_data/generators/verified_goal.py` with one lane, and every lane
is its own template group. The spin frames (a verb, a preposition and an
optional `Using exact finite checks,`) all state the question core, so no
lane has an `exclude:` line. Five stages are deprecated parents (58.2, 59.2,
60.2, 61.2, 62.2: they have sub-substages, so
`curriculum.stages._get_deprecated_stages` drops them and no schedule trains
them); all five are `none`, and the maintainer's ruling 5 of 2026-11-06 keeps
deprecated parents out of the pool.

| id | name | tool | question (seed 1) | answer (seed 1) | what the record states |
|---|---|---|---|---|---|
| 58.1 | Coordinate Predicate Atoms | Lean | Compute the collinearity determinant of (A,B,C) for A=(-3,0), B=(1,1), C=(5,3). | `4` | `(!![x₁, y₁, 1; x₂, y₂, 1; x₃, y₃, 1] : Matrix (Fin 3) (Fin 3) ℤ).det = ?1` |
| 58.2 | Angle and Circle Preconditions | none | Produce the inner product of (P-R) and (Q-R) from P=(1,-3), Q=(0,4), R=(-3,0). | `0` | §4 |
| 58.2.1 | Cyclic Nondegeneracy Gate | none | Compute the collinearity determinant of (A,B,C) for A=(-3,0), B=(1,1), C=(5,3). | `4` | §4 |
| 58.2.2 | Tangent Radius Gate | none | Find the power of P w.r.t. the circle (O,r) given O=(1,3), P=(7,3), r=5. | `11` | §4 |
| 58.2.3 | Chord Angle Gate | none | Produce the inner product of (P-R) and (Q-R) from P=(1,-3), Q=(0,4), R=(-3,0). | `0` | §4 |
| 58.2.4 | Diameter Right-Angle Gate | Lean | Produce the inner product of (P-R) and (Q-R) from P=(1,-3), Q=(0,4), R=(-3,0). | `0` | `(P - R) ⬝ᵥ (Q - R) = ?1` over `Fin 2 → ℤ`, R a binder |
| 58.3 | Similarity and Power Leaves | Lean | Find the power of P w.r.t. the circle (O,r) given O=(1,3), P=(7,3), r=5. | `11` | `EuclideanGeometry.Sphere.power ⟨O, r⟩ P = ?1` |
| 58.4 | Auxiliary Construction Discovery | Lean | Determine the midpoint of segment AB for the data A=(-6,0), B=(-6,6). | `-6,3` | `midpoint ℝ A B = !₂[?1, ?2]` |
| 58.5 | Geometry Leaf Assemblies | Lean | Using exact finite checks, compute the \|OM\|^2 where M is the midpoint of AB for A=(-6,0), B=(-6,6), O=(0,0). | `45` | `dist O (midpoint ℝ A B) ^ 2 = ?1` |
| 58.6 | Geometry Edge-Case Rejection | none | Compute the collinearity determinant of (A,B,C) for A=(-3,0), B=(1,1), C=(5,3). | `4` | §4 |
| 58.7 | Geometry Predicate Handoff | none | Produce the inner product of (P-R) and (Q-R) from P=(1,-3), Q=(0,4), R=(-3,0). | `0` | §4 |
| 59.1 | Domain and Sign Legality | Lean | Return the exact m*(b-a) sign-legality product given a=5, b=22, m=38. | `646` | `(m : ℤ) * (b - a) = ?1` |
| 59.2 | Equality Case Certification | none | Evaluate the AM-GM gap (x+y)^2-4xy using x=37, y=42. | `25` | §4 |
| 59.2.1 | AM-GM Equality Witness | Lean | Evaluate the AM-GM gap (x+y)^2-4xy using x=37, y=42. | `25` | `((x : ℤ) + y) ^ 2 - 4 * x * y = ?1` |
| 59.2.2 | Cauchy Equality Witness | Lean | Evaluate the Cauchy-Schwarz gap (ad-bc)^2 using u=(5,1), v=(3,1). | `4` | `((a : ℤ) * d - b * c) ^ 2 = ?1` |
| 59.2.3 | Boundary Equality Rejection | Lean | Evaluate the AM-GM gap (x+y)^2-4xy using x=37, y=42. | `25` | as 59.2.1 |
| 59.2.4 | Quadratic Equality Gate | Lean | Using exact finite checks, compute the discriminant b^2-4ac for a=5, b=6, c=-4. | `116` | `(b : ℤ) ^ 2 - 4 * a * c = ?1` |
| 59.3 | Normalization and Substitution | Lean | State the sum of the value list for values=[4,1,3]. | `8` | `([…] : List ℕ).sum = ?1` |
| 59.4 | Bounded Extremal Search | Lean | Evaluate the integer minimum using f(x)=x^2-8x+39 on [0,4]. | `23` | `IsLeast (f '' Set.Icc lo hi) ?1` for f : ℤ → ℤ with `∀ x : ℤ, f x = x ^ 2 + p * x + q` |
| 59.5 | Inequality Proof Assemblies | Lean | Find the k times the AM-GM gap given x=37, y=42, k=10. | `250` | `(k : ℤ) * ((x + y) ^ 2 - 4 * x * y) = ?1` |
| 59.6 | Inequality Edge-Case Rejection | none | Evaluate the AM-GM gap (x+y)^2-4xy using x=37, y=42. | `25` | §4 |
| 59.7 | Inequality Branch Handoff | Lean | Report the sum of the value list for values=[5,1,3]. | `9` | as 59.3 |
| 60.1 | Domain and Codomain Legality | none | Determine the f(x0) for the data f(x)=(5x+0) mod 6, x0=2. | `4` | §4 |
| 60.2 | Substitution Dependency Graphs | none | Certify the f(f(x0)) for f(x)=(5x+0) mod 6, x0=2. | `2` | §4 |
| 60.2.1 | Zero Substitution Gate | none | Produce the f(0) from f(x)=(5x+18) mod 6, x0=0. | `0` | §4 |
| 60.2.2 | Oddness at Zero Gate | Lean | Certify the f(-k)+f(0) where f(x)-c is odd for c=-2, k=2, f(k)=7. | `-13` | `f (-k) + f 0 = ?1` for every f : ℚ → ℚ with `Function.Odd (fun x : ℚ => f x - c)` and f k = v |
| 60.2.3 | Composition Legality Gate | none | Certify the f(f(x0)) for f(x)=(5x+0) mod 6, x0=2. | `2` | §4 |
| 60.2.4 | Parameter Substitution Gate | none | Determine the f(x0) for the data f(x)=(5x+0) mod 6, x0=2. | `4` | §4 |
| 60.3 | Finite-Domain FE Tables | Lean | State the f(f(x0)) on the finite table for f={0:4,1:5,2:1,3:3,4:0,5:2}, x0=5. | `1` | `(f (f x₀)).val = ?1`, f a binder `f = ![…] : Fin n → Fin n` |
| 60.4 | Candidate Classification | Lean | Work out the a,b for f(x)=ax+b, f(3)=-9, f(7)=-13. | `-1,-6` | `a = ?1 ∧ b = ?2` for every a, b : ℚ with x₀ * a + b = y₀ and x₁ * a + b = y₁ |
| 60.5 | FE Branch Proof Assemblies | none | Find the f(f(x0)) via two cited substitutions given f(x)=(5x+0) mod 6, x0=2. | `2` | §4 |
| 60.6 | FE Edge-Case Rejection | none | Determine the f(x0) for the data f(x)=(5x+0) mod 6, x0=2. | `4` | §4 |
| 60.7 | FE Algebraic Law Handoff | none | Determine the f(x0) for the data f(x)=(5x+0) mod 6, x0=2. | `4` | §4 |
| 61.1 | Derangements and Restricted Permutations | Lean | Determine the number of derangements of n items for the data n=6. | `265` | `(Finset.univ.filter (fun σ : Equiv.Perm (Fin n) => ∀ i, σ i ≠ i)).card = ?1` |
| 61.2 | Graph Feasibility and Handshaking | none | Work out the edge count of a k-regular graph on V vertices for V=39, k=4. | `78` | §4 |
| 61.2.1 | Regular Graph Degree Gate | Lean | Work out the edge count of a k-regular graph on V vertices for V=39, k=4. | `78` | `∃ G : SimpleGraph (Fin V), …, (∀ i, G.degree i = k) ∧ G.edgeFinset.card = ?1`, or `¬ ∃ G …` |
| 61.2.2 | Bipartite Edge Gate | Lean | Using exact finite checks, compute the maximum edges of a complete bipartite graph for left=38, right=56. | `2128` | `(completeBipartiteGraph (Fin l) (Fin r)).edgeSet.encard = ?1` |
| 61.2.3 | Tree Edge Gate | Lean | Certify the edge count of a tree on v vertices for vertices=584. | `583` | `G.edgeFinset.card = ?1` for every tree G on `Fin n` |
| 61.2.4 | Degree Sequence Gate | Lean | Find the edge count from the degree sequence given deg=[1,3,1,1]. | `3` | `∃ G : SimpleGraph (Fin n), …, (∀ i, G.degree i = d i) ∧ G.edgeFinset.card = ?1`, or `¬ ∃ G …` |
| 61.3 | Coloring and Case Partitions | Lean | Give the sizes of the even/odd color classes of {0,...,n-1} for n=585. | `293,292` | `((Finset.Icc 0 (n - 1)).filter Even).card = ?1 ∧ ((Finset.Icc 0 (n - 1)).filter Odd).card = ?2` |
| 61.4 | Burnside and Orbit Counting | none | Produce the orbit count by Burnside from fix=[73,1,9,1], \|G\|=4. | `21` | §4 |
| 61.5 | Catalan and Generating Starter Atoms | Lean | Find the the n-th Catalan number given n=3. | `5` | `catalan n = ?1` |
| 61.6 | Combinatorics Proof Assemblies | Lean | Report the the n-th Catalan number reduced mod m for n=11, m=435. | `61` | `catalan n % m = ?1` |
| 61.7 | Discrete Structure Handoff | none | Determine the number of derangements of n items for the data n=6. | `265` | §4 |
| 62.1 | Algebra plus Inequality Handoff | Lean | Find the square of the root of kx=c given 38x=190. | `25` | `x ^ 2 = ?1` for every x : ℚ with k * x = c |
| 62.2 | Number Theory plus Algebra Handoff | none | Give the x mod 10 for the CRT solution for x≡27 (mod 31), x≡0 (mod 3), target mod 10. | `7` | §4 |
| 62.2.1 | CRT to Polynomial Branch | Lean | Determine the square of the least non-negative CRT solution for the data x≡27 (mod 31), x≡0 (mod 3). | `729` | `∃ x : ℕ, IsLeast {x : ℕ \| x % m₁ = r₁ ∧ x % m₂ = r₂} x ∧ x ^ 2 = ?1` |
| 62.2.2 | Valuation to Inequality Branch | Lean | Return the exact square of a mod m given a=9, m=5. | `16` | `(a % m) ^ 2 = ?1` |
| 62.2.3 | Congruence to Counting Branch | Lean | Report the the (a mod m)-th Catalan number for a=173, m=10. | `5` | `catalan (a % m) = ?1` |
| 62.2.4 | Diophantine to Parameter Branch | Lean | Report the k times the least non-negative CRT solution for x≡27 (mod 31), x≡0 (mod 3), k=10. | `270` | `∃ x : ℕ, IsLeast {x : ℕ \| x % m₁ = r₁ ∧ x % m₂ = r₂} x ∧ k * x = ?1` |
| 62.3 | Geometry plus Algebra Handoff | Lean | Compute the positive x with x^2=\|AB\|^2 for A=(0,-3), B=(20,18). | `29` | `dist A B = ?1` |
| 62.4 | Combinatorics plus Number Theory Handoff | none | Certify the the n-th Catalan number mod m for n=11, m=435. | `61` | §4 |
| 62.5 | Formal Leaf Stitching | Lean | Give the (a+b) mod m for a=7, b=9, m=2. | `0` | `(a + b) % m = ?1` |
| 62.6 | Mixed Edge-Case Rejection | none | Give the (a+b) mod m for a=7, b=9, m=2. | `0` | §4 |
| 62.7 | Three-Leaf Mixed Assembly | none | Work out the x^2 where x = C_n mod m for c=C_6, modulus 18. | `36` | §4 |

```coverage
stages: 58.1 58.2 58.2.1 58.2.2 58.2.3 58.2.4 58.3 58.4 58.5 58.6 58.7 59.1 59.2 59.2.1 59.2.2 59.2.3 59.2.4 59.3 59.4 59.5 59.6 59.7 60.1 60.2 60.2.1 60.2.2 60.2.3 60.2.4 60.3 60.4 60.5 60.6 60.7 61.1 61.2 61.2.1 61.2.2 61.2.3 61.2.4 61.3 61.4 61.5 61.6 61.7 62.1 62.2 62.2.1 62.2.2 62.2.3 62.2.4 62.3 62.4 62.5 62.6 62.7
stage | lane | tool | status | note
58.1 | verified_goal_58_1 | lean | record | 38 answers, 396 instances, modal `-24` 8%; leak 33/400 are small determinants equal to a coordinate (§5); the lane of 58.2.1 and 58.6, which draw the same questions (§8 B-1)
58.2 | verified_goal_58_2 | lean | none | duplicate of 58.2.4: 400/400 of its questions are byte-identical to 58.2.4's at the same seed, so a record adds no signal (§4, §8 B-1); also a deprecated parent (it has sub-substages, `curriculum.stages._get_deprecated_stages`): no schedule trains it
58.2.1 | verified_goal_58_2_1 | lean | none | duplicate of 58.1: 400/400 of its questions are byte-identical to 58.1's at the same seed, so a record adds no signal (§4, §8 B-1)
58.2.2 | verified_goal_58_2_2 | lean | none | duplicate of 58.3: 400/400 of its questions are byte-identical to 58.3's at the same seed, so a record adds no signal (§4, §8 B-1)
58.2.3 | verified_goal_58_2_3 | lean | none | duplicate of 58.2.4: 400/400 of its questions are byte-identical to 58.2.4's at the same seed, so a record adds no signal (§4, §8 B-1)
58.2.4 | verified_goal_58_2_4 | lean | record | 41 answers, 397 instances, modal `0` 14% (a right angle at R); leak 65/400, 56 of them the answer 0 with a coordinate 0 (§5); the lane of 58.2, 58.2.3 and 58.7, which draw the same questions (§8 B-1)
58.3 | verified_goal_58_3 | lean | record | 16 answers, 314 instances, modal `56` 8%; the lane of 58.2.2, which draws the same questions (§8 B-1)
58.4 | verified_goal_58_4 | lean | record | 188 answers, 386 instances, modal `2,0` 2%; leak 29/400 and field leak 127/400: a coordinate of M equals one of A and B when they share it (§5)
58.5 | verified_goal_58_5_proof_assembly | lean | record | 41 answers, 386 instances, modal `26` 6%; leak 32/400 (§5)
58.6 | verified_goal_58_6 | lean | none | duplicate of 58.1: 400/400 of its questions are byte-identical to 58.1's at the same seed, so a record adds no signal (§4, §8 B-1)
58.7 | verified_goal_58_7 | lean | none | duplicate of 58.2.4: 400/400 of its questions are byte-identical to 58.2.4's at the same seed, so a record adds no signal (§4, §8 B-1)
59.1 | verified_goal_59_1 | lean | record | 315 answers, 400 instances, modal `120` 1%; leak 8/400 (§5)
59.2 | verified_goal_59_2 | lean | none | duplicate of 59.2.1: 400/400 of its questions are byte-identical to 59.2.1's at the same seed, so a record adds no signal (§4, §8 B-1); also a deprecated parent (it has sub-substages, `curriculum.stages._get_deprecated_stages`): no schedule trains it
59.2.1 | verified_goal_59_2_1 | lean | record | 41 answers, 340 instances, modal `0` 15% (the equality witness y = x); leak 13/400 (§5); the lane of 59.2 and 59.6 (§8 B-1)
59.2.2 | verified_goal_59_2_2 | lean | record | 36 answers, 349 instances, modal `16` 7%; leak 30/400 (§5)
59.2.3 | verified_goal_59_2_3 | lean | record | 40 answers, 354 instances, modal `1225` 5%; leak 17/400 (§5); 70/400 of its questions are also 59.2.1 questions (64 at the same seed, §8 B-1)
59.2.4 | verified_goal_59_2_4 | lean | record | 84 answers, 307 instances, modal `25` 4%; leak 36/400 (§5)
59.3 | verified_goal_59_3 | lean | record | 17 answers, 203 instances, modal `10` 13%; 54/400 of its questions are also 59.7 questions, at other seeds (§8 B-1)
59.4 | verified_goal_59_4 | lean | record | 59 answers, 394 instances, modal `21` 4%; leak 83/400 are small minima equal to a question number by value, no single question number is the answer on more than 33/400 (§5); W-GFIX58 fixed the copy of the stated k (§8 B-2): f is written x^2+px+q, so the vertex value is derived
59.5 | verified_goal_59_5_proof_assembly | lean | record | 288 answers, 397 instances, modal `576` 1%; leak 8/400 (§5)
59.6 | verified_goal_59_6 | lean | none | duplicate of 59.2.1: 400/400 of its questions are byte-identical to 59.2.1's at the same seed, so a record adds no signal (§4, §8 B-1)
59.7 | verified_goal_59_7 | lean | record | 16 answers, 183 instances, modal `11` 14%; 55/400 of its questions are also 59.3 questions, at other seeds (§8 B-1)
60.1 | verified_goal_60_1 | lean | none | reader gap: `f(x)=(5x+0) mod 6` is prose the reader leaves as `prose-word` residue (`mod`), and its numbers are not read another way (§4, §8 B-3)
60.2 | verified_goal_60_2 | lean | none | reader gap as 60.1 (§8 B-3); the questions of 60.2.3 (§8 B-1); also a deprecated parent (it has sub-substages, `curriculum.stages._get_deprecated_stages`): no schedule trains it
60.2.1 | verified_goal_60_2_1 | lean | none | reader gap as 60.1 (§4, §8 B-3). The copy is fixed (W-GFIX58, §8 B-4): b is drawn in [n, 5n−1], so f(0) = b mod n is a reduction (10 answers, 279 instances, modal `3` 18%)
60.2.2 | verified_goal_60_2_2 | lean | record | 53 answers, 353 instances, modal `-2` 4%; leak 55/400 (§5); W-GFIX58 fixed the copy of −f(k) (§8 B-11): f(x)−c is odd with c ≠ 0, so the answer 3c − f(k) needs both givens
60.2.3 | verified_goal_60_2_3 | lean | none | reader gap as 60.1 (§4, §8 B-3)
60.2.4 | verified_goal_60_2_4 | lean | none | reader gap as 60.1 (§8 B-3); also duplicate of 60.1: 400/400 of its questions are byte-identical to 60.1's at the same seed, so a record adds no signal (§4, §8 B-1)
60.3 | verified_goal_60_3 | lean | record | 10 answers, 390 instances, modal `1` 17%; every answer is a value of the table the question lists (400/400), which the two lookups still have to find (§5)
60.4 | verified_goal_60_4 | lean | record | 161 answers, 386 instances, modal `5,5` 2%; leak 34/400 (§5); W-GFIX58 fixed the copy of f(0) (§8 B-5): neither point is at x = 0, and the model f(x)=ax+b is data, so no residue holds a number
60.5 | verified_goal_60_5_proof_assembly | lean | none | reader gap as 60.1 (§4, §8 B-3); the instances and answers of 60.2 at every seed, in other words (§8 B-1)
60.6 | verified_goal_60_6 | lean | none | reader gap as 60.1 (§8 B-3); also duplicate of 60.1: 400/400 of its questions are byte-identical to 60.1's at the same seed, so a record adds no signal (§4, §8 B-1)
60.7 | verified_goal_60_7 | lean | none | reader gap as 60.1 (§8 B-3); also duplicate of 60.1: 400/400 of its questions are byte-identical to 60.1's at the same seed, so a record adds no signal (§4, §8 B-1)
61.1 | verified_goal_61_1 | lean | record | 7 answers, only 7 instances (n = 2..8, §8 B-10), modal `265` 17%
61.2 | verified_goal_61_2 | lean | none | duplicate of 61.2.1: 400/400 of its questions are byte-identical to 61.2.1's at the same seed, so a record adds no signal (§4, §8 B-1); also a deprecated parent (it has sub-substages, `curriculum.stages._get_deprecated_stages`): no schedule trains it
61.2.1 | verified_goal_61_2_1 | lean | record | 212 answers, 353 instances, modal `none` 22% (V·k odd); leak 44/400 are k = 2 (V edges, 25) and k = 0 (0 edges, 19) (§5); the lane of 61.2 (§8 B-1)
61.2.2 | verified_goal_61_2_2 | lean | record | 326 answers, 381 instances, modal `168` 1%; the question asks for the `maximum` edges of a complete bipartite graph, which has one edge count (§8 B-12)
61.2.3 | verified_goal_61_2_3 | lean | record | 327 answers, 327 instances, modal `589` 1%
61.2.4 | verified_goal_61_2_4 | lean | record | 23 answers, 310 instances, modal `none` 14% (an odd degree sum); leak 87/400 are edge counts equal to a degree, no single position more than 54/400 (§5); W-GFIX58 (§8 B-6): every even-sum sequence is a drawn graph's, the odd sums answer `none`
61.3 | verified_goal_61_3 | lean | record | 292 answers, 292 instances, modal `242,241` 1%; leak 0/400; W-GFIX58 (§8 B-7): the question names {0,...,n-1}, the set the trace counts
61.4 | verified_goal_61_4 | lean | none | the question is honest now (W-GFIX58, §8 B-8: the fixed-point list is read off a drawn action), but a record states Burnside's lemma for every action of a group of the order given, and its uniqueness theorem u needs one such action built in Lean per draw, which no op builds (§4); 60 answers, 368 instances, modal `39` 4%
61.5 | verified_goal_61_5 | lean | record | 18 answers, only 18 instances (n = 1..18, §8 B-10), modal `35357670` 8%; leak 41/400 are C₁ = 1 (n = 1) and C₂ = 2 (n = 2) (§5)
61.6 | verified_goal_61_6_proof_assembly | lean | record | 139 answers, 286 instances, modal `0` 18%; leak 12/400 (§5); the lane of 62.4 (§8 B-1)
61.7 | verified_goal_61_7 | lean | none | duplicate of 61.1: 400/400 of its questions are byte-identical to 61.1's at the same seed, so a record adds no signal (§4, §8 B-1)
62.1 | verified_goal_62_1_proof_assembly | lean | record | 40 answers, 353 instances, modal `1225` 4%; leak 11/400 (§5)
62.2 | verified_goal_62_2_proof_assembly | lean | none | held out: a deprecated parent (it has sub-substages, `curriculum.stages._get_deprecated_stages`): no schedule trains it, and deprecated parents stay out of the pool (maintainer ruling 5, 2026-11-06); its question also does not say which member of the CRT class x is, and x mod T of the next member differs on 353/400 draws (§4, §8 B-13)
62.2.1 | verified_goal_62_2_1_proof_assembly | lean | record | 93 answers, 328 instances, modal `361` 4%; leak 14/400 (§5); W-GFIX58 (§8 B-13): the question asks for the least non-negative CRT solution
62.2.2 | verified_goal_62_2_2_proof_assembly | lean | record | 9 answers, 204 instances, modal `4` 22%; leak 24/400 (§5)
62.2.3 | verified_goal_62_2_3_proof_assembly | lean | record | 10 answers, 350 instances, modal `42` 19%; leak 1/400
62.2.4 | verified_goal_62_2_4_proof_assembly | lean | record | 257 answers, 394 instances, modal `132` 2%; leak 11/400 (§5); W-GFIX58 (§8 B-13): the question asks for the least non-negative CRT solution
62.3 | verified_goal_62_3_proof_assembly | lean | record | 20 answers, 395 instances, modal `100` 8%; leak 40/400 (§5)
62.4 | verified_goal_62_4_proof_assembly | lean | none | duplicate of 61.6: at every seed 1-400 it draws 61.6's instance (n, m) and answer, only the words differ (`mod m` for `reduced mod m`), so its record body is 61.6's byte for byte (§4, §8 B-1)
62.5 | verified_goal_62_5_proof_assembly | lean | record | 7 answers, 220 instances, modal `0` 27%; leak 31/400 (§5); the lane of 62.6 (§8 B-1)
62.6 | verified_goal_62_6_proof_assembly | lean | none | duplicate of 62.5: 400/400 of its questions are byte-identical to 62.5's at the same seed, so a record adds no signal (§4, §8 B-1)
62.7 | verified_goal_62_7_proof_assembly | lean | none | reader gap: `x = C_n mod m for c=C_6` is `prose-word` residue that swallows the index of c (§4, §8 B-9)
```

Counts: 55 rows; 32 `record` (32 Lean, 0 Python), 0 `beside`, 23 `none` (9 reader gaps, 12 duplicates, 61.4 and the deprecated parent 62.2). The census numbers are over the draws of seeds 1-400: distinct answers, distinct instances (the tuple of the question's numbers) and the share of the most common answer. A leak counts a draw whose answer numbers are all numbers of the question, signs dropped.

## 2. Tool

Bands 58-62 are in bands 31-84 (STYLE.md §6.1): a lane is `lean` when it
passes the probe, else `python`. Each lane is its own template group, so the
tool is per lane. Every lane that gets a record passed the Lean probe: the
statement forms were kernel-checked on the 3070 through
`scripts/trace_design/lean_check.sh` before admission, on seed 1 and on the
draw with the largest numbers of each of 30 lanes (the 25 record lanes and five since
turned `none`), plus a `none` draw and a
k = 0 draw of 61.2.1 (62 files, `ignored/spec03/w-vg58/run/lean1/`, all exit
0; the slowest, 61.2.1 at V = 18, k = 0, took 11.8 s). The AFTER admission
kernel-checks every admitted record of seeds 1-400. W-GFIX58 probed its seven
lanes the same way (49 bodies and six uniqueness theorems, `ignored/spec03/w-gfix58/run/lean9`,
`lean10`, all exit 0). No lane is Python: the 23
`none` lanes are `none` because of their questions (§4), which a Python
program does not change.

The statements state the object of the question:

- **Coordinate geometry (58.1-58.5, 62.3).** The collinearity determinant is
  `Matrix.det` of the 3×3 integer matrix with rows (x, y, 1), the
  `matrix_det` form of `lean_analysis`, decided by the kernel. The inner
  product of P − R and Q − R is the dot product `⬝ᵥ` of `Fin 2 → ℤ` vectors;
  R occurs twice, so it is a binder with its defining equation (STYLE §5.2).
  The power of a point is Mathlib's `EuclideanGeometry.Sphere.power` of the
  sphere `⟨O, r⟩` in `EuclideanSpace ℝ (Fin 2)`, opened by `Sphere.power`,
  `EuclideanSpace.dist_eq` and `Real.sq_sqrt`. The midpoint is `midpoint ℝ A
  B` (58.4 `pt_midpoint`, 58.5 inside `dist O (midpoint ℝ A B) ^ 2`), and
  62.3's positive x with x² = |AB|² is `dist A B` (`pt_distance`), the
  positive root the question names.
- **Formulas at stated numbers (59.1-59.2.4, 59.5, 62.2.2, 62.5).** Each is
  the expression the question writes, at its numbers, over ℤ or ℕ, decided by
  the kernel: m·(b − a), (x + y)² − 4xy (the `sum_square_amgm_gap` form of
  13.x and its k-fold multiple), (ad − bc)², b² − 4ac, (a mod m)² and
  (a + b) mod m. The ops check the numbers of the written formula (the 2 of a
  square, the 4 of 4ac) against the form they state.
- **Lists and tables (59.3, 59.7, 60.3).** A list is `([…] : List ℕ).sum`. A
  table f on {0..n−1} is the function `Fin n → Fin n` it lists, a binder
  with its defining equation `f = ![…]` (it is applied twice), and the answer
  is `(f (f x₀)).val`.
- **Counting (61.1-61.2.3, 61.5, 61.6, 62.2.3).** Derangements are the
  permutations of `Fin n` with no fixed point, counted through
  `card_derangements_eq_numDerangements` (`derangement_count`). A k-regular
  graph on V vertices exists exactly when V·k is even (k < V): the circulant
  witness with V·k/2 edges by `decide +kernel`, or the handshake refutation
  for odd V·k (15.16's statements). The complete bipartite graph's edge set
  has `encard` l·r (`SimpleGraph.encard_edgeSet_completeBipartiteGraph`, in
  `ℕ∞`). A tree on n vertices has n − 1 edges for every tree
  (`tree_edge_count`, `SimpleGraph.IsTree.card_edgeFinset`). Catalan numbers
  are Mathlib's `catalan n`, opened by `catalan_eq_centralBinom_div` and the
  factorial form of the central binomial and evaluated by `norm_num`; a
  probe of `decide +kernel` took 22 s at n = 11 and timed out at n = 18, so
  the op does not decide it.
- **The lanes of the fixed generators (W-GFIX58).** 59.4's integer minimum is
  `IsLeast (f '' Set.Icc lo hi)` for a bound f : ℤ → ℤ (the prose function head
  with its domain, W-READ2), the clamped vertex the witness and `interval_cases`
  the rest. 60.2.2 binds f : ℚ → ℚ with `Function.Odd (fun x : ℚ =>
  f x - c)` and f k = v; `u` takes the line through (0, c) and (k, v). 60.4 binds
  a, b : ℚ with the two equations and solves them by `linarith`. 61.2.4 is the
  verdict form of 61.2.1 for a stated degree list: the Havel-Hakimi graph as
  `SimpleGraph.fromRel` of its edge list, or the handshake refutation of an odd
  sum. 61.3 counts `Finset.Icc 0 (n - 1)` by parity. 62.2.1 and 62.2.4 are the
  `least_crt_power` form with x² and k·x.
- **The root of a linear equation (62.1).** The op binds x : ℚ with the
  stated k·x = c and states x² for every such x (`linarith` solves the
  equation, the root is substituted, `norm_num` closes); `u` takes x = c/k.

There is no Python lane, so this file teaches no `sympy`, `math`,
`itertools` or `fractions` call. The ops' tests use `sympy` as the oracle
(`Matrix.det`, `Point.distance`, `Point.midpoint`, `factor`,
`discriminant`, `catalan`, `subfactorial`, `solve`, `Mod`).

## 3. Tool records

**58.1.** Largest admitted record of seeds 1-400: seed 349, 145 trained tokens. Records: seed 349.

```lane
stage: 58.1
lane: verified_goal_58_1
tool: lean
kind: value
type: int
hole-type: ℤ
op: collinearity_det(d1, d2, d3)
```

```record
stage: 58.1
lane: verified_goal_58_1
seed: 349
source: sampler
tool: lean
kind: value
tokens: 119
---
Using exact finite checks, compute the collinearity determinant of (A,B,C) for A=(4,2), B=(12,5), C=(20,4).
<|tool|>lean
import Mathlib
theorem t : (!![4, 2, 1; 12, 5, 1; 20, 4, 1] : Matrix (Fin 3) (Fin 3) ℤ).det = -32 := by
  decide +kernel
<|/tool|>
<|A|>−32<|/A|><|endoftext|>
```

**58.2.4.** Largest admitted record of seeds 1-400: seed 132, 157 trained tokens. Records: seed 132.

```lane
stage: 58.2.4
lane: verified_goal_58_2_4
tool: lean
kind: value
type: int
hole-type: ℤ
op: difference_inner_product(d1, d2, d3)
```

```record
stage: 58.2.4
lane: verified_goal_58_2_4
seed: 132
source: sampler
tool: lean
kind: value
tokens: 131
---
Using exact finite checks, compute the inner product of (P-R) and (Q-R) for P=(6,-2), Q=(-4,10), R=(-2,2).
<|tool|>lean
import Mathlib
theorem t (R : Fin 2 → ℤ) (h1 : R = ![-2, 2]) : (![6, -2] - R) ⬝ᵥ (![-4, 10] - R) = -48 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>−48<|/A|><|endoftext|>
```

**58.3.** Largest admitted record of seeds 1-400: seed 159, 194 trained tokens. Records: seed 159.

```lane
stage: 58.3
lane: verified_goal_58_3
tool: lean
kind: value
type: int
hole-type: ℝ
op: circle_point_power(d1, d2, n5)
```

```record
stage: 58.3
lane: verified_goal_58_3
seed: 159
source: sampler
tool: lean
kind: value
tokens: 167
---
Using exact finite checks, compute the power of P w.r.t. the circle (O,r) for O=(-2,2), P=(11,2), r=9.
<|tool|>lean
import Mathlib
theorem t : EuclideanGeometry.Sphere.power ⟨!₂[-2, 2], 9⟩ (!₂[11, 2] : EuclideanSpace ℝ (Fin 2)) = 88 := by
  rw [EuclideanGeometry.Sphere.power, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]
<|/tool|>
<|A|>88<|/A|><|endoftext|>
```

**58.4.** Largest admitted record of seeds 1-400: seed 121, 144 trained tokens. Records: seed 121.

```lane
stage: 58.4
lane: verified_goal_58_4
tool: lean
kind: value
type: record
read: $0,$1 => ($0, $1)
hole-type: ℝ ; ℝ
op: pt_midpoint(n1, n2, n3, n4)
```

```record
stage: 58.4
lane: verified_goal_58_4
seed: 121
source: sampler
tool: lean
kind: value
tokens: 119
---
Using exact finite checks, compute the midpoint of segment AB for A=(-2,4), B=(-4,8).
<|tool|>lean
import Mathlib
theorem t : midpoint ℝ (!₂[-2, 4] : EuclideanSpace ℝ (Fin 2)) !₂[-4, 8] = !₂[-3, 6] := by
  ext i
  fin_cases i <;> norm_num [midpoint_eq_smul_add]
<|/tool|>
<|A|>−3,6<|/A|><|endoftext|>
```

**58.5.** Largest admitted record of seeds 1-400: seed 1, 197 trained tokens. Records: seed 1.

```lane
stage: 58.5
lane: verified_goal_58_5_proof_assembly
tool: lean
kind: value
type: int
hole-type: ℝ
op: midpoint_distance_sq(n1, d1, d2, d3)
```

```record
stage: 58.5
lane: verified_goal_58_5_proof_assembly
seed: 1
source: sampler
tool: lean
kind: value
tokens: 170
---
Using exact finite checks, compute the |OM|^2 where M is the midpoint of AB for A=(-6,0), B=(-6,6), O=(0,0).
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) (midpoint ℝ !₂[-6, 0] !₂[-6, 6]) ^ 2 = 45 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two, midpoint_eq_smul_add, Real.dist_eq, sq_abs]
<|/tool|>
<|A|>45<|/A|><|endoftext|>
```

**59.1.** Largest admitted record of seeds 1-400: seed 11, 111 trained tokens. Records: seed 11.

```lane
stage: 59.1
lane: verified_goal_59_1
tool: lean
kind: value
type: int
hole-type: ℤ
op: scaled_difference(n1, n2, n3)
```

```record
stage: 59.1
lane: verified_goal_59_1
seed: 11
source: sampler
tool: lean
kind: value
tokens: 86
---
Using exact finite checks, compute the m*(b-a) sign-legality product for a=30, b=59, m=37.
<|tool|>lean
import Mathlib
theorem t : (37 : ℤ) * (59 - 30) = 1073 := by
  decide +kernel
<|/tool|>
<|A|>1073<|/A|><|endoftext|>
```

**59.2.1.** Largest admitted record of seeds 1-400: seed 119, 118 trained tokens. Records: seed 119.

```lane
stage: 59.2.1
lane: verified_goal_59_2_1
tool: lean
kind: value
type: int
hole-type: ℤ
op: sum_square_amgm_gap(n2, n3, n4)
```

```record
stage: 59.2.1
lane: verified_goal_59_2_1
seed: 119
source: sampler
tool: lean
kind: value
tokens: 93
---
Using exact finite checks, compute the AM-GM gap (x+y)^2-4xy for x=12, y=47.
<|tool|>lean
import Mathlib
theorem t : ((12 : ℤ) + 47) ^ 2 - 4 * 12 * 47 = 1225 := by
  norm_num
<|/tool|>
<|A|>1225<|/A|><|endoftext|>
```

**59.2.2.** Largest admitted record of seeds 1-400: seed 312, 113 trained tokens. Records: seed 312.

```lane
stage: 59.2.2
lane: verified_goal_59_2_2
tool: lean
kind: value
type: int
hole-type: ℤ
op: cauchy_schwarz_gap(n1, d1, d2)
```

```record
stage: 59.2.2
lane: verified_goal_59_2_2
seed: 312
source: sampler
tool: lean
kind: value
tokens: 88
---
Using exact finite checks, compute the Cauchy-Schwarz gap (ad-bc)^2 for u=(6,4), v=(1,6).
<|tool|>lean
import Mathlib
theorem t : ((6 : ℤ) * 6 - 4 * 1) ^ 2 = 1024 := by
  decide +kernel
<|/tool|>
<|A|>1024<|/A|><|endoftext|>
```

**59.2.3.** Largest admitted record of seeds 1-400: seed 119, 118 trained tokens. Records: seed 119.

```lane
stage: 59.2.3
lane: verified_goal_59_2_3
tool: lean
kind: value
type: int
hole-type: ℤ
op: sum_square_amgm_gap(n2, n3, n4)
```

```record
stage: 59.2.3
lane: verified_goal_59_2_3
seed: 119
source: sampler
tool: lean
kind: value
tokens: 93
---
Using exact finite checks, compute the AM-GM gap (x+y)^2-4xy for x=12, y=47.
<|tool|>lean
import Mathlib
theorem t : ((12 : ℤ) + 47) ^ 2 - 4 * 12 * 47 = 1225 := by
  norm_num
<|/tool|>
<|A|>1225<|/A|><|endoftext|>
```

**59.2.4.** Largest admitted record of seeds 1-400: seed 1, 107 trained tokens. Records: seed 1.

```lane
stage: 59.2.4
lane: verified_goal_59_2_4
tool: lean
kind: value
type: int
hole-type: ℤ
op: discriminant_value(n1, n2, n3, n4, n5)
```

```record
stage: 59.2.4
lane: verified_goal_59_2_4
seed: 1
source: sampler
tool: lean
kind: value
tokens: 81
---
Using exact finite checks, compute the discriminant b^2-4ac for a=5, b=6, c=-4.
<|tool|>lean
import Mathlib
theorem t : (6 : ℤ) ^ 2 - 4 * 5 * (-4) = 116 := by
  decide +kernel
<|/tool|>
<|A|>116<|/A|><|endoftext|>
```

**59.3.** Largest admitted record of seeds 1-400: seed 33, 95 trained tokens. Records: seed 33.

```lane
stage: 59.3
lane: verified_goal_59_3
tool: lean
kind: value
type: int
hole-type: ℕ
op: value_list_sum(d1)
```

```record
stage: 59.3
lane: verified_goal_59_3
seed: 33
source: sampler
tool: lean
kind: value
tokens: 68
---
Using exact finite checks, compute the sum of the value list for values=[5,2,3].
<|tool|>lean
import Mathlib
theorem t : ([5, 2, 3] : List ℕ).sum = 10 := by
  decide +kernel
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

**59.4.** Largest admitted record of seeds 1-400: seed 180, 222 trained tokens. Records: seed 180.

```lane
stage: 59.4
lane: verified_goal_59_4
tool: lean
kind: value
type: int
hole-type: ℤ
op: integer_interval_min(e1)
```

```record
stage: 59.4
lane: verified_goal_59_4
seed: 180
source: sampler
tool: lean
kind: value
tokens: 195
---
Using exact finite checks, compute the integer minimum for f(x)=x^2+10x+43 on [-10,-4].
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = x ^ 2 + 10 * x + 43) : IsLeast (f '' Set.Icc (-10) (-4)) 18 := by
  refine ⟨⟨-5, by norm_num, by rw [h1]; norm_num⟩, ?_⟩
  rintro _ ⟨x, ⟨h2, h3⟩, rfl⟩
  rw [h1]
  interval_cases x <;> norm_num
<|/tool|>
<|A|>18<|/A|><|endoftext|>
```

**59.5.** Largest admitted record of seeds 1-400: seed 12, 123 trained tokens. Records: seed 12.

```lane
stage: 59.5
lane: verified_goal_59_5_proof_assembly
tool: lean
kind: value
type: int
hole-type: ℤ
op: amgm_gap_multiple(n1, n2, n3)
```

```record
stage: 59.5
lane: verified_goal_59_5_proof_assembly
seed: 12
source: sampler
tool: lean
kind: value
tokens: 99
---
Using exact finite checks, compute the k times the AM-GM gap for x=18, y=52, k=13.
<|tool|>lean
import Mathlib
theorem t : (13 : ℤ) * ((18 + 52) ^ 2 - 4 * 18 * 52) = 15028 := by
  decide +kernel
<|/tool|>
<|A|>15028<|/A|><|endoftext|>
```

**59.7.** Largest admitted record of seeds 1-400: seed 11, 95 trained tokens. Records: seed 11.

```lane
stage: 59.7
lane: verified_goal_59_7
tool: lean
kind: value
type: int
hole-type: ℕ
op: value_list_sum(d1)
```

```record
stage: 59.7
lane: verified_goal_59_7
seed: 11
source: sampler
tool: lean
kind: value
tokens: 68
---
Using exact finite checks, compute the sum of the value list for values=[5,4,4].
<|tool|>lean
import Mathlib
theorem t : ([5, 4, 4] : List ℕ).sum = 13 := by
  decide +kernel
<|/tool|>
<|A|>13<|/A|><|endoftext|>
```

**60.2.2.** Largest admitted record of seeds 1-400: seed 15, 180 trained tokens. Records: seed 15.

```lane
stage: 60.2.2
lane: verified_goal_60_2_2
tool: lean
kind: value
type: int
hole-type: ℚ
op: shifted_odd_sum(n1, n2, n3, n4)
```

```record
stage: 60.2.2
lane: verified_goal_60_2_2
seed: 15
source: sampler
tool: lean
kind: value
tokens: 153
---
Using exact finite checks, compute the f(-k)+f(0) where f(x)-c is odd for c=6, k=1, f(k)=-3.
<|tool|>lean
import Mathlib
theorem t (f : ℚ → ℚ) (h1 : Function.Odd (fun x : ℚ => f x - 6)) (h2 : f 1 = -3) : f (-1) + f 0 = 21 := by
  have h3 := h1 0
  have h4 := h1 1
  simp only [neg_zero] at h3 h4
  linarith
<|/tool|>
<|A|>21<|/A|><|endoftext|>
```

**60.3.** Largest admitted record of seeds 1-400: seed 38, 185 trained tokens. Records: seed 38.

```lane
stage: 60.3
lane: verified_goal_60_3
tool: lean
kind: value
type: int
hole-type: ℕ
op: table_double_apply(d1, e1)
```

```record
stage: 60.3
lane: verified_goal_60_3
seed: 38
source: sampler
tool: lean
kind: value
tokens: 157
---
Using exact finite checks, compute the f(f(x0)) on the finite table for f={0:8,1:3,2:6,3:9,4:4,5:0,6:2,7:7,8:5,9:1}, x0=5.
<|tool|>lean
import Mathlib
theorem t (f : Fin 10 → Fin 10) (h1 : f = ![8, 3, 6, 9, 4, 0, 2, 7, 5, 1]) : (f (f 5)).val = 8 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

**60.4.** Largest admitted record of seeds 1-400: seed 31, 140 trained tokens. Records: seed 31.

```lane
stage: 60.4
lane: verified_goal_60_4
tool: lean
kind: value
type: record
read: $0,$1 => ($0, $1)
hole-type: ℚ ; ℚ
op: affine_two_points(n1, n2, n3, n4)
```

```record
stage: 60.4
lane: verified_goal_60_4
seed: 31
source: sampler
tool: lean
kind: value
tokens: 115
---
Using exact finite checks, compute the a,b for f(x)=ax+b, f(-5)=-15, f(-3)=-11.
<|tool|>lean
import Mathlib
theorem t (a b : ℚ) (h1 : -5 * a + b = -15) (h2 : -3 * a + b = -11) : a = 2 ∧ b = -5 := by
  constructor <;> linarith
<|/tool|>
<|A|>2,−5<|/A|><|endoftext|>
```

**61.1.** Largest admitted record of seeds 1-400: seed 35, 225 trained tokens. Records: seed 35.

```lane
stage: 61.1
lane: verified_goal_61_1
tool: lean
kind: value
type: int
hole-type: ℕ
op: derangement_count(n1)
```

```record
stage: 61.1
lane: verified_goal_61_1
seed: 35
source: sampler
tool: lean
kind: value
tokens: 201
---
Using exact finite checks, compute the number of derangements of n items for n=8.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 8) => ∀ i : Fin 8, σ i ≠ i)).card = 14833 := by
  have h1 : (derangements (Fin 8)).toFinset = Finset.univ.filter (fun σ : Equiv.Perm (Fin 8) => ∀ i : Fin 8, σ i ≠ i) := by
    ext
    simp [derangements]
  rw [← h1, Set.toFinset_card, card_derangements_eq_numDerangements, Fintype.card_fin]
  decide +kernel
<|/tool|>
<|A|>14833<|/A|><|endoftext|>
```

**61.2.1.** Largest admitted record of seeds 1-400: seed 295, 237 trained tokens. Records: seeds 295, 13.

```lane
stage: 61.2.1
lane: verified_goal_61_2_1
tool: lean
kind: value verdict
type: int
hole-type: ℕ
type: none => label
op: regular_graph_edges_or_none(n1, n2)
```

```record
stage: 61.2.1
lane: verified_goal_61_2_1
seed: 295
source: sampler
tool: lean
kind: value
tokens: 212
---
Using exact finite checks, compute the edge count of a k-regular graph on V vertices for V=54, k=45.
<|tool|>lean
import Mathlib
theorem t : ∃ (G : SimpleGraph (Fin 54)) (_ : DecidableRel G.Adj), (∀ i : Fin 54, G.degree i = 45) ∧ G.edgeFinset.card = 1215 := by
  refine ⟨SimpleGraph.fromRel (fun i j : Fin 54 => 2 * ((j.val + 54 - i.val) % 54) ≤ 45 ∨ (45 % 2 = 1 ∧ i.val < 54 / 2 ∧ j.val = i.val + 54 / 2)), inferInstance, by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>1215<|/A|><|endoftext|>
```
```record
stage: 61.2.1
lane: verified_goal_61_2_1
seed: 13
source: sampler
tool: lean
kind: verdict
tokens: 167
---
Determine the edge count of a k-regular graph on V vertices for the data V=21, k=5.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ (G : SimpleGraph (Fin 21)) (_ : DecidableRel G.Adj), ∀ i : Fin 21, G.degree i = 5 := by
  rintro ⟨G, _, h1⟩
  have h2 := G.sum_degrees_eq_twice_card_edges
  simp only [h1, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h2
  omega
<|/tool|>
<|A|>none<|/A|><|endoftext|>
```

**61.2.2.** Largest admitted record of seeds 1-400: seed 1, 157 trained tokens. Records: seed 1.

```lane
stage: 61.2.2
lane: verified_goal_61_2_2
tool: lean
kind: value
type: int
hole-type: ℕ∞
op: complete_bipartite_edges(n1, n2)
```

```record
stage: 61.2.2
lane: verified_goal_61_2_2
seed: 1
source: sampler
tool: lean
kind: value
tokens: 132
---
Using exact finite checks, compute the maximum edges of a complete bipartite graph for left=38, right=56.
<|tool|>lean
import Mathlib
theorem t : (completeBipartiteGraph (Fin 38) (Fin 56)).edgeSet.encard = 2128 := by
  rw [SimpleGraph.encard_edgeSet_completeBipartiteGraph]
  simp only [ENat.card_eq_coe_fintype_card, Fintype.card_fin]
  rfl
<|/tool|>
<|A|>2128<|/A|><|endoftext|>
```

**61.2.3.** Largest admitted record of seeds 1-400: seed 35, 147 trained tokens. Records: seed 35.

```lane
stage: 61.2.3
lane: verified_goal_61_2_3
tool: lean
kind: value
type: int
hole-type: ℕ
op: tree_edge_count(n1)
```

```record
stage: 61.2.3
lane: verified_goal_61_2_3
seed: 35
source: sampler
tool: lean
kind: value
tokens: 121
---
Using exact finite checks, compute the edge count of a tree on v vertices for vertices=770.
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 770)) [DecidableRel G.Adj] (h1 : G.IsTree) : G.edgeFinset.card = 769 := by
  have h2 := h1.card_edgeFinset
  simp only [Fintype.card_fin] at h2
  omega
<|/tool|>
<|A|>769<|/A|><|endoftext|>
```

**61.2.4.** Largest admitted record of seeds 1-400: seed 343, 321 trained tokens. Records: seeds 343, 2.

```lane
stage: 61.2.4
lane: verified_goal_61_2_4
tool: lean
kind: value verdict
type: int
hole-type: ℕ
type: none => label
op: degree_sequence_edges_or_none(d1)
```

```record
stage: 61.2.4
lane: verified_goal_61_2_4
seed: 343
source: sampler
tool: lean
kind: value
tokens: 294
---
Report the edge count from the degree sequence for deg=[6,6,6,6,6,6,6].
<|tool|>lean
import Mathlib
theorem t : ∃ (G : SimpleGraph (Fin 7)) (_ : DecidableRel G.Adj), (∀ i : Fin 7, G.degree i = ![6, 6, 6, 6, 6, 6, 6] i) ∧ G.edgeFinset.card = 21 := by
  refine ⟨SimpleGraph.fromRel (fun i j : Fin 7 => (i.val, j.val) ∈ [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (2, 3), (2, 4), (2, 5), (2, 6), (3, 4), (3, 5), (3, 6), (4, 5), (4, 6), (5, 6)]), inferInstance, by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>21<|/A|><|endoftext|>
```
```record
stage: 61.2.4
lane: verified_goal_61_2_4
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 175
---
Compute the edge count from the degree sequence for deg=[2,2,2,1].
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ (G : SimpleGraph (Fin 4)) (_ : DecidableRel G.Adj), ∀ i : Fin 4, G.degree i = ![2, 2, 2, 1] i := by
  rintro ⟨G, _, h1⟩
  have h2 := G.sum_degrees_eq_twice_card_edges
  simp only [h1, Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] at h2
  omega
<|/tool|>
<|A|>none<|/A|><|endoftext|>
```

**61.3.** Largest admitted record of seeds 1-400: seed 21, 139 trained tokens. Records: seed 21.

```lane
stage: 61.3
lane: verified_goal_61_3
tool: lean
kind: value
type: record
read: $0,$1 => ($0, $1)
hole-type: ℕ ; ℕ
op: parity_class_sizes(n1, n2, n3)
```

```record
stage: 61.3
lane: verified_goal_61_3
seed: 21
source: sampler
tool: lean
kind: value
tokens: 117
---
Using exact finite checks, compute the sizes of the even/odd color classes of {0,...,n-1} for n=431.
<|tool|>lean
import Mathlib
theorem t : ((Finset.Icc 0 (431 - 1)).filter Even).card = 216 ∧ ((Finset.Icc 0 (431 - 1)).filter Odd).card = 215 := by
  decide +kernel
<|/tool|>
<|A|>216,215<|/A|><|endoftext|>
```

**61.5.** Largest admitted record of seeds 1-400: seed 160, 140 trained tokens. Records: seed 160.

```lane
stage: 61.5
lane: verified_goal_61_5
tool: lean
kind: value
type: int
hole-type: ℕ
op: catalan_number(n1)
```

```record
stage: 61.5
lane: verified_goal_61_5
seed: 160
source: sampler
tool: lean
kind: value
tokens: 120
---
Using exact finite checks, compute the the n-th Catalan number for n=17.
<|tool|>lean
import Mathlib
theorem t : catalan 17 = 129644790 := by
  rw [catalan_eq_centralBinom_div, Nat.centralBinom_eq_two_mul_choose]
  norm_num [Nat.choose_eq_factorial_div_factorial, Nat.factorial]
<|/tool|>
<|A|>129644790<|/A|><|endoftext|>
```

**61.6.** Largest admitted record of seeds 1-400: seed 105, 148 trained tokens. Records: seed 105.

```lane
stage: 61.6
lane: verified_goal_61_6_proof_assembly
tool: lean
kind: value
type: int
hole-type: ℕ
op: catalan_mod(n1, n2)
```

```record
stage: 61.6
lane: verified_goal_61_6_proof_assembly
seed: 105
source: sampler
tool: lean
kind: value
tokens: 122
---
Using exact finite checks, compute the the n-th Catalan number reduced mod m for n=11, m=406.
<|tool|>lean
import Mathlib
theorem t : catalan 11 % 406 = 322 := by
  rw [catalan_eq_centralBinom_div, Nat.centralBinom_eq_two_mul_choose]
  norm_num [Nat.choose_eq_factorial_div_factorial, Nat.factorial]
<|/tool|>
<|A|>322<|/A|><|endoftext|>
```

**62.1.** Largest admitted record of seeds 1-400: seed 298, 132 trained tokens. Records: seed 298.

```lane
stage: 62.1
lane: verified_goal_62_1_proof_assembly
tool: lean
kind: value
type: int
hole-type: ℚ
op: linear_root_square(n1, n2)
```

```record
stage: 62.1
lane: verified_goal_62_1_proof_assembly
seed: 298
source: sampler
tool: lean
kind: value
tokens: 107
---
Using exact finite checks, compute the square of the root of kx=c for 37x=1258.
<|tool|>lean
import Mathlib
theorem t (x : ℚ) (h1 : 37 * x = 1258) : x ^ 2 = 1156 := by
  have h2 : x = 34 := by linarith
  subst h2
  norm_num
<|/tool|>
<|A|>1156<|/A|><|endoftext|>
```

**62.2.1.** Largest admitted record of seeds 1-400: seed 37, 194 trained tokens. Records: seed 37.

```lane
stage: 62.2.1
lane: verified_goal_62_2_1_proof_assembly
tool: lean
kind: value
type: int
hole-type: ℕ
op: least_crt_square(n1, n2, n3, n4)
```

```record
stage: 62.2.1
lane: verified_goal_62_2_1_proof_assembly
seed: 37
source: sampler
tool: lean
kind: value
tokens: 169
---
Using exact finite checks, compute the square of the least non-negative CRT solution for x≡21 (mod 31), x≡0 (mod 4).
<|tool|>lean
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 31 = 21 ∧ x % 4 = 0} x ∧ x ^ 2 = 2704 := by
  exact ⟨52, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
<|/tool|>
<|A|>2704<|/A|><|endoftext|>
```

**62.2.2.** Largest admitted record of seeds 1-400: seed 18, 90 trained tokens. Records: seed 18.

```lane
stage: 62.2.2
lane: verified_goal_62_2_2_proof_assembly
tool: lean
kind: value
type: int
hole-type: ℕ
op: mod_square(n1, n2)
```

```record
stage: 62.2.2
lane: verified_goal_62_2_2_proof_assembly
seed: 18
source: sampler
tool: lean
kind: value
tokens: 63
---
Using exact finite checks, compute the square of a mod m for a=12, m=8.
<|tool|>lean
import Mathlib
theorem t : (12 % 8) ^ 2 = 16 := by
  decide +kernel
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

**62.2.3.** Largest admitted record of seeds 1-400: seed 334, 150 trained tokens. Records: seed 334.

```lane
stage: 62.2.3
lane: verified_goal_62_2_3_proof_assembly
tool: lean
kind: value
type: int
hole-type: ℕ
op: catalan_of_mod(n1, n2)
```

```record
stage: 62.2.3
lane: verified_goal_62_2_3_proof_assembly
seed: 334
source: sampler
tool: lean
kind: value
tokens: 125
---
Using exact finite checks, compute the the (a mod m)-th Catalan number for a=278, m=10.
<|tool|>lean
import Mathlib
theorem t : catalan (278 % 10) = 1430 := by
  rw [catalan_eq_centralBinom_div, Nat.centralBinom_eq_two_mul_choose]
  norm_num [Nat.choose_eq_factorial_div_factorial, Nat.factorial]
<|/tool|>
<|A|>1430<|/A|><|endoftext|>
```

**62.2.4.** Largest admitted record of seeds 1-400: seed 97, 200 trained tokens. Records: seed 97.

```lane
stage: 62.2.4
lane: verified_goal_62_2_4_proof_assembly
tool: lean
kind: value
type: int
hole-type: ℕ
op: least_crt_multiple(n1, n2, n3, n4, n5)
```

```record
stage: 62.2.4
lane: verified_goal_62_2_4_proof_assembly
seed: 97
source: sampler
tool: lean
kind: value
tokens: 175
---
Using exact finite checks, compute the k times the least non-negative CRT solution for x≡11 (mod 23), x≡0 (mod 4), k=20.
<|tool|>lean
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 23 = 11 ∧ x % 4 = 0} x ∧ 20 * x = 1600 := by
  exact ⟨80, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
<|/tool|>
<|A|>1600<|/A|><|endoftext|>
```

**62.3.** Largest admitted record of seeds 1-400: seed 88, 179 trained tokens. Records: seed 88.

```lane
stage: 62.3
lane: verified_goal_62_3_proof_assembly
tool: lean
kind: value
type: int
hole-type: ℝ
wording: 2
op: pt_distance(n3, n4, n5, n6)
```

```record
stage: 62.3
lane: verified_goal_62_3_proof_assembly
seed: 88
source: sampler
tool: lean
kind: value
tokens: 152
---
Using exact finite checks, compute the positive x with x^2=|AB|^2 for A=(-4,4), B=(-28,14).
<|tool|>lean
import Mathlib
theorem t : dist (!₂[-4, 4] : EuclideanSpace ℝ (Fin 2)) !₂[-28, 14] = 26 := by
  rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq (by positivity) (by positivity)]
  norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]
<|/tool|>
<|A|>26<|/A|><|endoftext|>
```

**62.5.** Largest admitted record of seeds 1-400: seed 37, 93 trained tokens. Records: seed 37.

```lane
stage: 62.5
lane: verified_goal_62_5_proof_assembly
tool: lean
kind: value
type: int
hole-type: ℕ
op: sum_mod(n1, n2, n3)
```

```record
stage: 62.5
lane: verified_goal_62_5_proof_assembly
seed: 37
source: sampler
tool: lean
kind: value
tokens: 65
---
Using exact finite checks, compute the (a+b) mod m for a=7, b=8, m=7.
<|tool|>lean
import Mathlib
theorem t : (7 + 8) % 7 = 1 := by
  decide +kernel
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

## 4. None lanes

Twenty-three lanes get no tool record. Each reason holds on the draws of seeds
1-400 that the numbers cite (`ignored/spec03/w-vg58/run/census.json`; the
overlap counts are `ignored/spec03/w-vg58/run/overlap.md`).

**Duplicates (§8 B-1).** These stages draw the questions of a record lane:
at every seed 1-400 the question is byte-identical, so a record would repeat
the record lane's row under another stage name. One record per group carries
the signal; the rest add no instance and no wording.

| stage | its questions are those of | same question, same seed | note |
|---|---|---|---|
| 58.2.1, 58.6 | 58.1 | 400/400 | |
| 58.2, 58.2.3, 58.7 | 58.2.4 | 400/400 | 58.2 is a deprecated parent |
| 58.2.2 | 58.3 | 400/400 | the power of a point fits 58.3's name, not "Tangent Radius Gate" |
| 59.2, 59.6 | 59.2.1 | 400/400 | 59.2 is a deprecated parent |
| 61.7 | 61.1 | 400/400 | |
| 61.2 | 61.2.1 | 400/400 | a deprecated parent |
| 62.6 | 62.5 | 400/400 | |
| 62.4 | 61.6 | 0/400 (same instance and answer 400/400) | the words differ (`mod m` for `reduced mod m`); both lanes state `catalan n % m`, so the record bodies are the same bytes |

**Reader gaps (§8 B-3).** The transcriber reads the function of these
questions as prose and leaves it as `prose-word` residue, which a lane may
not read another way (the eN rule):

- **60.1, 60.2, 60.2.3, 60.2.4, 60.5, 60.6, 60.7.** "Determine the f(x0) for
  the data f(x)=(5x+0) mod 6, x0=2." `e1 '(5x+0) mod 6'` is residue (`mod`:
  a word). 60.2.4, 60.6 and 60.7 also draw 60.1's questions (400/400), 60.2
  draws 60.2.3's (400/400), and 60.5 draws 60.2's instances and answers at
  every seed in other words. They are Lean candidates
  (`(5 * x + 0) % 6`, `f (f x0)`) once the reader reads `mod`, and the group
  then needs one record per distinct computation (f(x0), f(f(x0))), not
  seven.
- **62.7** (§8 B-9). "Work out the x^2 where x = C_n mod m for c=C_6,
  modulus 18." `e1 'C_n mod m for c=C_6'` is residue, and the index 6 of c is
  inside it.

**Fixed generators (W-GFIX58, 2026-11-06).** the maintainer's none plan (c) of
2026-11-06 ("fix those generators") reached nine `none` stages of these bands.
Each fix changes the generator's question, answer and trace together, and only
the target stage's draws (the draw diff over seeds 1-400 of all 55 stages is
in the W-GFIX58 gate file); `tests/generators/test_verified_goal_question_contract.py`
fails on the old generators. Seven lanes are records now (§3):

- **59.4** (§8 B-2). It wrote f in vertex form `(x-c)^2+k` with c and k
  given, so the minimum was the stated k whenever c lay in [lo, hi] (328/400).
  It now writes `f(x)=x^2+px+q on [lo,hi]` with p even and c ≠ 0, and the trace
  derives c = −p/2 and k = q − c² before the clamp. The prose function head
  with its domain is a W-READ2 reading, so the reader gap is gone too.
- **60.2.2** (§8 B-11). An odd f gives f(−k) + f(0) = −f(k): the stated value
  with its sign flipped (400/400). Now f(x) − c is odd with c ≠ 0, so f(0) = c
  and f(−k) = 2c − f(k), and the answer 3c − f(k) needs both givens.
- **60.4** (§8 B-5). The first point was always x = 0, so the field b was the
  stated f(0) (400/400). Neither point is at x = 0 now, and the model
  `f(x)=ax+b` is part of the data, so its prose span holds no number.
- **61.2.4** (§8 B-6). The degrees were drawn one by one: 281/400 draws had an
  even sum but no graph. A sequence is now a drawn simple graph's (4-7
  vertices, its edge count the answer) or has an odd sum (`none`, the
  handshake parity the trace checks). The oracle now refuses an even-sum
  sequence that no graph has (Havel-Hakimi).
- **61.3** (§8 B-7). The question names the colored set, `{0,...,n-1}`, the
  set the trace counts.
- **62.2.1, 62.2.4** (§8 B-13). The question asks for "the least
  non-negative CRT solution", the member the trace finds.

Two stages stay `none`:

- **60.2.1** (§8 B-4 fixed, B-3 open). b was drawn below n, so f(0) = b
  (400/400). b is now drawn in [n, 5n−1] and f(0) = b mod n is a reduction.
  The lane keeps band 60's reader gap (`(5x+18) mod 6`).
- **61.4** (§8 B-8 fixed). The counts were drawn independently: 250/400
  lists belonged to no action. The generator now draws the action (the group,
  Z4 or Z2×Z2 at order 4, and the number of orbits of each type, at least one
  free) and reads the list off it, and the oracle refuses a list no action of
  a group of that order has. A record states Burnside's lemma
  (`MulAction.sum_card_fixedBy_eq_card_orbits_mul_card_group`) for every action
  of a group of the order given with those counts; the statement and its proof
  kernel-check (`ignored/spec03/w-gfix58/run/lean7`, four draws, and a wrong
  count fails), but the uniqueness theorem u (STYLE §5.4) must instantiate one
  such action in Lean for each draw, and no op builds it.

**Held out.** 62.2 is a deprecated parent (maintainer ruling 5 of 2026-11-06); its
question still says "the CRT solution" (its words are not touched).

## 5. Contract check

- Instances. Two record lanes draw few distinct instances (D-83): 61.1 draws
  7 (n = 2..8) and 61.5 draws 18 (n = 1..18) over seeds 1-400 (§8 B-10).
  The maintainer's ruling 1 of 2026-11-06 holds a lane with fewer than N distinct
  instances out of the pool, with N set where the rule lives; this file
  does not set N. The next fewest are 59.7 with 183 and 59.3 with 203.
- No record lane has a modal share of 50% or more. The largest are 62.5
  (`0`, 27%), 62.2.2 (`4`, 22%), 61.2.1 (`none`, 22%), 62.2.3 (`42`, 19%),
  61.6 (`0`, 18%) and 61.1 and 60.3 (17%).
- Leaks kept (a draw counts when every number of its answer is a number of
  the question, signs dropped). Each needs the stage's computation to find:
  - 60.3, 400/400: a table on {0..n−1} lists every value 0..n−1, so every
    answer is in the question; which one is f(f(x₀)) needs the two lookups.
    This is the 26.1 case of the root CLAUDE.md.
  - 58.2.4 65/400: 56 of them answer 0 (a right angle at R) where a
    coordinate is 0.
  - 61.2.1 44/400: k = 2 (V edges, 25 draws) and k = 0 (0 edges, 19 draws).
  - 61.5 41/400: C₁ = 1 and C₂ = 2.
  - 59.2.4 36/400, 58.1 33/400, 58.5 32/400, 62.5 31/400, 59.2.2 30/400,
    58.4 29/400 (and its field leak 127/400: a coordinate of M equals a
    coordinate of A and B when they share it), 62.2.2 24/400, 59.2.3
    17/400, 62.1 11/400 (and 40/400 for 62.3): small values equal to a
    question number by value.
  - The W-GFIX58 lanes: 61.2.4 87/400 (an edge count equal to a vertex degree of a small graph), 59.4 83/400 (a minimum equal to a coefficient or an end by value), 60.2.2 55/400, 60.4 34/400, 62.2.1 14/400, 62.2.4 11/400, 61.3 0/400. No rule "the answer is the i-th question number" wins on more than 54/400 draws of any of them (`tests/generators/test_verified_goal_question_contract.py` caps it at a quarter).
  No lane needs a `degenerate:` line.
- Trace shape: each lane has one op line, one statement form and one proof
  text for every draw. 61.2.1 is the one verdict lane: the op decides the
  outcome from V·k (even: the edge count, odd: `none`) and refuses a guess
  that names the other (`verdict_disagrees`).
- Copies and siblings: every byte-identical sibling question is `none` (§4),
  so no question is trained under two stage names, except the 64/400 seeds
  where 59.2.3 draws 59.2.1's question (§8 B-1).

## 6. Conventions

- Names are the question's: the points A, B, C, O, P, Q, R; f for the table
  of 60.3 and x for 62.1's unknown. A name the statement uses more than once
  is a binder with its defining equation (R in 58.2.4, f in 60.3,
  STYLE §5.2); a name used once is written in place (the circle `⟨O, r⟩`,
  the midpoint).
- 58.3, 58.4, 58.5 and 62.3 state over `EuclideanSpace ℝ (Fin 2)` (`!₂[x,
  y]`), as `pt_midpoint` and `pt_distance` of 11.17; 58.1 and 58.2.4 are
  integer arithmetic (`Matrix (Fin 3) (Fin 3) ℤ`, `Fin 2 → ℤ`), decided by
  the kernel.
- 61.2.2 states the edge count in `ℕ∞` (`Set.encard`), the type of
  `SimpleGraph.encard_edgeSet_completeBipartiteGraph`; the guess is read as
  a natural number cast to `ℕ∞`.
- A formula the question writes keeps its written numbers: the 2 of `|OM|^2`
  and of `(ad-bc)^2`, the 2 and the 4 of `b^2-4ac` are checked against the
  statement's form, and 62.3's two 2s of `x^2=|AB|^2` are `wording: 2` (the
  statement is the positive root, `dist A B`).

## 7. Open questions for the maintainer

- 61.2.3 keeps its record although its answer is the stated n minus 1 (a tree on n vertices has n − 1 edges): the answer is not a number of the question, and the record states the theorem for every tree on `Fin n`. W-GFIX58 fixed 60.2.2 (the old copy of −f(k)) and 62.2.1, 62.2.4 ("the least non-negative CRT solution"); 62.2 is a deprecated parent and keeps its words.
- The eight reader-gap stages of band 60 (`(5x+0) mod 6`) and 62.7
  (`C_n mod m`) wait for the prose reader to read `mod`; W-READ2 works on
  reader gaps now. After it, band 60 has two distinct computations (f(x0),
  f(f(x0))) over eight stages (60.2.1 is f(x0) at 0) that draw the same questions: one record lane
  each, or one per stage?
- 61.1 (7 instances) and 61.5 (18) keep records until the D-83 floor N is
  set; with N above 18 both leave the pool.
- 59.2.3 ("Boundary Equality Rejection") draws 59.2.1's question at 64/400
  seeds. Both keep records; the overlap is reported, not removed.

## 8. Requirements and defects

These are the question defects of the lanes above, for the repair queue. The
old stages are not edited (R1). Class is the 2026-11-06 none-plan class.

| id | requirement | class | blocks the tool record? | evidence |
|---|---|---|---|---|
| B-1 | Sibling stages draw the same questions: 58.1 = 58.2.1 = 58.6; 58.2 = 58.2.3 = 58.2.4 = 58.7; 58.2.2 = 58.3; 59.2 = 59.2.1 = 59.6; 60.1 = 60.2.4 = 60.6 = 60.7; 60.2 = 60.2.3; 61.1 = 61.7; 61.2 = 61.2.1; 62.5 = 62.6 (byte-identical at the same seed); 60.5 and 60.2, 62.4 and 61.6 draw the same instance and answer in other words. Each stage must draw its own computation, as its name says (58.2.2 "Tangent Radius Gate" asks for the power of a point). | DEGENERATE (duplicate) | Yes for the duplicates (`none`); no for the lane of each group | `run/overlap.md`: 400/400 per pair; 59.2.3/59.2.1 70/400 (64 at the same seed); 59.3/59.7 54/400 at other seeds. |
| B-2 | 59.4's answer is the stated k whenever the vertex c lies in [lo, hi], and the formula is prose the reader leaves as residue. | copy; reader gap | Fixed (W-GFIX58): the copy and the reader gap; 59.4 is a record | 328/400 draws; seed 1 `c=-1, k=2, lo=-2, hi=3` → `2`; `e1 '(x-c)^2+k on [lo,hi] for c=-1'` residue (`on`). |
| B-3 | Band 60 writes the map as `f(x)=(5x+0) mod 6`, prose the reader leaves as residue (`mod`), with a written `+0`. | reader gap | Yes (60.1, 60.2, 60.2.1, 60.2.3, 60.2.4, 60.5, 60.6, 60.7 `none`) | every draw of the eight stages; seed 1 `e1 '(5x+0) mod 6'`. |
| B-4 | 60.2.1 asks for f(0) of f(x) = (ax+b) mod n with b < n: the answer is the b the question writes. | copy | Fixed (W-GFIX58): the copy; 60.2.1 stays `none` for B-3 | 400/400 draws; seed 1 `f(x)=(5x+0) mod 6` → `0`. |
| B-5 | 60.4's answer field b is the stated f(0), and `f(x)=ax+b for f(0)=-4` is residue. | copy; reader gap | Fixed (W-GFIX58): the copy and the residue; 60.4 is a record | 400/400; seed 1 `f(0)=-4, f(4)=8` → `3,-4`. |
| B-6 | 61.2.4's degree sequences are not graphical on 281/400 draws, where the answer counts the edges of no graph. The generator must draw graphical sequences (Erdős-Gallai) or answer `none` for them. | ungrounded (no object) | Fixed (W-GFIX58): graphs only, and the oracle checks it; 61.2.4 is a record | 68/400 graphical, 51/400 odd sums; seed 1 `deg=[0,2,0,3,3]` → `4`. |
| B-7 | 61.3 must say which n objects are colored (0..n−1 or 1..n). | unstated rule | Fixed (W-GFIX58); 61.3 is a record | the readings differ on the 206/400 odd-n draws; seed 1 `n=585` → `293,292`, 1..n gives `292,293`. |
| B-8 | 61.4's fixed-point lists must come from a real action of a group of the stated order. | ungrounded (no object) | Fixed (W-GFIX58): the list is a drawn action's, and the oracle checks it; 61.4 stays `none` (u, §4) | 250/400 not realizable (order 3: 130/132, order 4: 120/137); seed 1 `fix=[114,102,97,11], \|G\|=4` (§4). |
| B-9 | 62.7 writes `x = C_n mod m for c=C_6`, residue that holds the index of c. | reader gap | Yes (62.7 `none`) | every draw; 95 instances, modal `0` 23%. |
| B-10 | 61.1 draws n = 2..8 (7 instances) and 61.5 n = 1..18 (18 instances). | DEGENERATE (small pool) | No (flagged, D-83) | seeds 1-400. |
| B-11 | 60.2.2's answer is −v for the stated f(k) = v. | copy | Fixed (W-GFIX58): f(x)−c odd, c ≠ 0; 60.2.2 is a record | 400/400; seed 1 `f(5)=-5` → `5`. |
| B-12 | 61.2.2 asks for the "maximum edges of a complete bipartite graph": the complete bipartite graph has one edge count, so `maximum` names no choice. | COSMETIC | No (the record states the edge count of K_{l,r}) | 400/400 draws, one question core. |
| B-13 | 62.2, 62.2.1 and 62.2.4 must name the member of the CRT class ("the least natural x"). | unstated rule | Fixed for 62.2.1 and 62.2.4 (W-GFIX58), both records; 62.2 is a deprecated parent, held out | the next member gives another answer on 353/400, 400/400, 400/400 draws; seed 1 x = 27 or 120. |
