# Trace family: rounded_closure (bands 53-56: probability atoms, linear algebra, algorithms, algebra)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-17, W-RC53; resumed and measured again at `d8278a3` on 2026-11-06); the `lint_records.py` result is in the W-RC53 gate file.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-RC53 (Spec 03 stage building, T-703). Date: 2026-10-17, resumed 2026-11-06. Measured at `d8278a3` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is an op lane (STYLE v3.0 §8.5). The Lean ops
are in `ops/lean_closure_d.py` and the Python ops in `ops/closure_d.py` (both
W-RC53). Four Lean lanes reuse an op of another module, because the concept is
the same (STYLE §5.6): 54.2.1 `matrix_eigenvalues`, 54.3 `vector_projection`
and 54.6 `basis_coordinates` of `lean_linalg.py`, and 54.5 `matrix_mul_vec` of
`lean_analysis.py`. Each op computes the value or the verdict from the
question's numbers and refuses a guess that is not that value
(`value_disagrees`, `verdict_disagrees`), except the reused `matrix_mul_vec`,
which writes the guess into the statement and leaves the refusal to the kernel
(§5; the wave-4 rule asks for every such reused op to be listed). A Lean
op also refuses numbers that are not an instance of the object it
states (`op_arg_type`): events whose sizes cannot exist, a singular P, a matrix
that is not a Jordan block, a translation that is not a group action, a
factorisation pᵃ·m with p ∣ m, a modulus that is not prime.

The questions of these bands write their data in prose (`X~Bin(4,1/4), k=3`,
`A=[[3,3,3],[−9,−9,−9],[−3,−3,−3]]`, `G=Z_8, H=⟨4⟩`, `F_5[x]/(x²+1),
a=2x+3`) and hold no `$...$` span, so every op reads question numbers (`nN`)
and structures (`dN`) and checks that each fixed number of the stage's object
is the one the question writes (the 1 and 2 of `T(k)=k(k+1)/2`, the corners
(0,0) and (R−1,C−1) of a grid, the modulus written twice in `x+g·3 mod 6`).

Bands 41-45 and 46-52 of the same generator family are W-RC41's, W-RC46's and
W-RC50's files; this file does not change them. §2 lists every concept these
lanes share with an op of another band (STYLE §5.6) and why each lane keeps
the op or the tool it has.

**Result.** 33 lanes. 26 `record` (20 Lean, 6 Python), 0 `beside`, 7 `none`
(4 of them `reader gap`).

## 1. Substages covered

Every stage is one builder of `src/olympiad_data/generators/rounded_closure_bandc.py`
(through `rounded_closure.py`), one generator `rounded_closure_<band>_<k>` with
one lane, and every lane is its own template group. The spin frames
(`rounded_closure_bandc.spin`) all state the question core, so no lane has an
`exclude:` line.

| id | name | tool | question | answer (seed 1) | what the record states or prints |
|---|---|---|---|---|---|
| 53.1 | Bayes odds and likelihood ratios | Python | posterior odds from prior a:b and LR c:d | `2:15` | the pair in lowest terms by `Fraction.as_integer_ratio`, `sympy.fraction`, `math.gcd` |
| 53.2 | independence versus disjointness | Lean | classify A, B from \|Ω\|, \|A\|, \|B\|, \|A∩B\| | `independent` | `∀ A B : Finset (Fin o)` with those sizes, `(¬) ProbabilityTheory.IndepSet A B (uniformOn Set.univ)` |
| 53.3 | variance covariance assembly | Lean | the population variance of a listed sample | `98/9` | the definition `(∑ i, (x i − (∑ j, x j) / n) ^ 2) / n` |
| 53.4 | distribution support boundaries | Lean | P(X = k) for X ~ Bin(n, a/b), 0 off the support | `3/64` | `(ProbabilityTheory.binomial n p).real {k}` |
| 53.5 | estimator and interval mechanics | none | "the sample mean and whether it lies in the margin interval" | `11` | §4 |
| 53.6 | CLT standardization atoms | Python | z of a sum S of n draws | `−10/7` | (S − nμ)/√(nσ²) by `sympy.sqrt`, `math.isqrt` with `Fraction`, the mean form |
| 54.1 | rank nullity proof atom | Lean | rank and nullity of a 3x3 A | `1,2` | `A.rank = ?1 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = ?2` |
| 54.2 | diagonalization gate | none | "the eigenvalues and whether A is diagonalizable" | `3,3:blocked` | §4 |
| 54.2.1 | diagonal matrix eigenbasis | Lean | the eigenvalues of a 2x2 A | `−4,4` | `spectrum ℚ A = {?1, ?2}` (the 32.x form) |
| 54.2.2 | eigenbasis size gate | Python | the number of independent eigenvectors | `3` | the basis lengths of `sympy.Matrix.eigenvects()` |
| 54.2.3 | PDP inverse reconstruction | Lean | A = P·D·P⁻¹ entry by entry | `5,−4,0,1` | `P * D * P⁻¹ = !![?1, ?2; ?3, ?4]`, P a binder (it is used twice), D in place |
| 54.2.4 | repeated eigenvalue gate | Python | diagonalizable or not | `diagonalizable` | each eigenvalue's basis against its multiplicity (`.eigenvects()`) |
| 54.2.5 | nondiagonalizable block | Lean | the top row of [[λ,1],[0,λ]]^k | `16;32` | `(A ^ k) 0 0 = ?1 ∧ (A ^ k) 0 1 = ?2` |
| 54.3 | projection orthogonality proof | Lean | the projection of v onto u | `−28/13,−42/13` | `(ℝ ∙ u).starProjection v` (the 32.x form) |
| 54.4 | definiteness and quadratic forms | Lean | the class of a symmetric 2x2 | `positive_definite` | the class for both A and −A: `A.PosDef ∧ ¬ (-A).PosSemidef`, `¬ A.PosSemidef ∧ (-A).PosDef`, neither semidefinite, or semidefinite only |
| 54.5 | change of basis proof atom | Lean | B times a coordinate vector | `−10,−6` | `B.mulVec c = ![?1, ?2]` (the 32.x form) |
| 54.6 | matrix factorization lite | Lean | y with L·y = b | `3,12` | `L.mulVec ![?1, ?2] = b` (the 32.x form) |
| 55.1 | recurrence induction proofs | Lean | T(n) via the induction identity | `2628` | the identity for every m, by induction, then the sum at n |
| 55.2 | BFS and DFS reachability | none | vertices reachable from the start | `2` | §4 (reader gap) |
| 55.3 | topological ordering | none | the Kahn order, or cycle | `1,2,3,0` | §4 (reader gap) |
| 55.4 | shortest path invariants | Python | the least path weight from src to tgt | `5` | `min` and `sympy.Min` over the paths of a weight dict |
| 55.5 | dynamic programming recurrences | Python | ordered compositions of n into the stated steps | `144` | a declared counting loop, `sympy.series` of 1/(1 − Σ tˢ), `itertools.product` |
| 55.5.1 | coin change DP | Lean | unordered ways to make T from the coins | `24` | the count vectors with Σ cᵢ xᵢ = T, a `Finset.filter` |
| 55.5.2 | grid path DP | Lean | monotone grid paths avoiding a cell | `3` | the step sequences that do not pass the cell, a `Finset.filter` |
| 55.5.3 | bounded knapsack DP | none | the best value within the capacity | `56` | §4 |
| 55.5.4 | LCS table DP | none | the LCS length of two strings | `0` | §4 (reader gap) |
| 55.6 | finite automata construction | none | the final state and verdict | `q0:accepted` | §4 (reader gap) |
| 56.1 | orbit stabilizer II | Lean | the orbit size via orbit-stabilizer | `2` | the orbit an image, and \|orb\|·\|stab\| = \|G\| |
| 56.2 | Sylow-lite divisibility | Lean | the admissible Sylow counts | `1,11` | `(N : ℕ) = p ^ a * m ∧ (Nat.divisors m).filter (fun x : ℕ => x % p = 1) = ?1` |
| 56.3 | product and quotient groups II | Lean | \|Z_n / ⟨h⟩\| | `4` | `Nat.card (ZMod n ⧸ AddSubgroup.zmultiples h) = ?1` |
| 56.4 | ideals and quotient rings II | Lean | a·b in Z_n / (d) | `1` | `Ideal.Quotient.mk (span {d}) (a * b) = mk ?1 ∧ ?1 < d` |
| 56.5 | toy field extensions | Lean | a·b in F_p[x]/(x² + 1) | `0,1` | `AdjoinRoot.mk (X ^ 2 + c) (a * b) = AdjoinRoot.mk (X ^ 2 + c) (C ?1 * X + C ?2)` |
| 56.6 | polynomial ring irreducibility II | Lean | the roots of x² + c over F_p, or irreducible | `2,3` | `¬ Irreducible f ∧` the root filter `= ?1`, or `Irreducible f` |

```coverage
stages: 53.1 53.2 53.3 53.4 53.5 53.6 54.1 54.2 54.2.1 54.2.2 54.2.3 54.2.4 54.2.5 54.3 54.4 54.5 54.6 55.1 55.2 55.3 55.4 55.5 55.5.1 55.5.2 55.5.3 55.5.4 55.6 56.1 56.2 56.3 56.4 56.5 56.6
stage | lane | tool | status | note
53.1 | rounded_closure_53_1 | python | record | degenerate: a 1:1 factor, whose answer is the other factor (123/400, §8 B-2); 77 answers, 232 instances, modal `1:1` 10%; the measure-theoretic Bayes statement failed the probe (`p30/a.lean`, nlinarith, §2)
53.2 | rounded_closure_53_2 | lean | record | degenerate: disjoint events (the labels overlap) and sizes no events have (161/400, §8 B-1); 2 labels, 180 instances, modal `dependent` 55%, decided by the size of A∩B times the size of Ω against the product of the sizes of A and B
53.3 | rounded_closure_53_3 | lean | record | 92 answers, 373 instances, modal 7%
53.4 | rounded_closure_53_4 | lean | record | 48 answers, 154 instances, modal `0` 15% (k > n, off the support)
53.5 | rounded_closure_53_5 | lean | none | the question asks for the mean and whether it lies in the interval; the answer is the mean alone on 400/400 draws (§8 B-3)
53.6 | rounded_closure_53_6 | python | record | 171 answers, 382 instances, modal 3%; the z value is the CLT's arithmetic shadow, the Mathlib CLT is a limit statement (§2)
54.1 | rounded_closure_54_1 | lean | record | 4 answers (one per rank), 370 instances, modal `2,1` 33%
54.2 | rounded_closure_54_2 | lean | none | the verdict is in the answer only when negative, as the label `blocked` the question does not use (119/400), and missing on 281/400 (§8 B-4)
54.2.1 | rounded_closure_54_2_1 | lean | record | 91 answers, 293 instances, modal 3%
54.2.2 | rounded_closure_54_2_2 | python | record | 4 answers, 369 instances, modal `1` 30%; the eigenspace dimension is no decidable proposition (`p31/a_54_2_2.lean`, §2)
54.2.3 | rounded_closure_54_2_3 | lean | record | 60 answers, 60 instances, modal 3%
54.2.4 | rounded_closure_54_2_4 | python | record | 2 labels, 386 instances, modal `diagonalizable` 54%; Mathlib has no diagonalizability predicate and `¬ ∃ P` is not decidable (`p31/b_54_2_4.lean`, §2)
54.2.5 | rounded_closure_54_2_5 | lean | record | degenerate: the block [[1,1],[0,1]], whose top row is 1 and k, a copy (16/400, §8 B-9); 76 answers, 80 instances, modal 4%
54.3 | rounded_closure_54_3 | lean | record | degenerate: v parallel to u, whose projection is v, a copy (23/400, §8 B-9); 249 answers, 368 instances, modal `0,0` 6%
54.4 | rounded_closure_54_4 | lean | record | 4 labels, 260 instances, modal `negative_definite` 34%
54.5 | rounded_closure_54_5 | lean | record | degenerate: the coordinate vector (0,0) (6/400, §8 B-9); 325 answers, 394 instances, modal 1%; the reused `matrix_mul_vec` leaves a wrong guess to the kernel (§5)
54.6 | rounded_closure_54_6 | lean | record | degenerate: b₁ = 0, where y = b, a copy (27/400, §8 B-9); 250 answers, 334 instances, modal 2%
55.1 | rounded_closure_55_1 | lean | record | 229 answers, 229 instances, modal 2%
55.2 | rounded_closure_55_2 | lean | none | reader gap: the edge set `\{0−3,1−2\}` and the range `\{0..3\}` are no structure, and no prose expression, the transcriber reads (400/400 at `d8278a3`, after W-READ's reader, §8 B-5)
55.3 | rounded_closure_55_3 | lean | none | reader gap: the edge set `\{3→0,1→0\}` is no structure, and no prose expression, the transcriber reads (400/400 at `d8278a3`, §8 B-5)
55.4 | rounded_closure_55_4 | python | record | 16 answers, 399 instances, modal `8` 14%; no weighted path in Mathlib and an `IsLeast` over lists is not decidable (`p31/c_55_4.lean`, §2)
55.5 | rounded_closure_55_5 | python | record | 38 answers, 38 instances, modal 5%; the kernel does not reduce the count of `Composition n` (`p31/d_55_5.lean`), and band 15's cut-set form hits the 180 s cap at n = 11 (`p35/cut_11.lean`, §2)
55.5.1 | rounded_closure_55_5_1 | lean | record | 35 answers, 360 instances, modal `2` 17%
55.5.2 | rounded_closure_55_5_2 | lean | record | 9 answers, 21 instances, modal `4` 28%
55.5.3 | rounded_closure_55_5_3 | lean | none | the question does not say whether an item may repeat; the answer reuses items on 400/400 draws and the 0/1 optimum differs on 343/400 (§8 B-6)
55.5.4 | rounded_closure_55_5_4 | lean | none | reader gap: the strings `s=xax, t=yyyya` are residue `prose-word` for W-READ's reader on 400/400 draws at `d8278a3` (§4, §8 B-5)
55.6 | rounded_closure_55_6 | lean | none | reader gap: the word `w=ab` is residue `prose-word` and the transition rule has no reader head, 400/400 at `d8278a3` (§4, §8 B-5)
56.1 | rounded_closure_56_1 | lean | record | 9 answers, 275 instances, modal `2` 42%
56.2 | rounded_closure_56_2 | lean | record | 15 answers, 70 instances, modal `1` 32%
56.3 | rounded_closure_56_3 | lean | record | 6 answers, 36 instances, modal `1` 34%
56.4 | rounded_closure_56_4 | lean | record | degenerate: a residue 0 or 1 (36/400, §8 B-9); 9 answers, 159 instances, modal `1` 29%
56.5 | rounded_closure_56_5 | lean | record | degenerate: the factor 0 or 1 (91/400, §8 B-9); 46 answers, 252 instances, modal `2,1` 7%
56.6 | rounded_closure_56_6 | lean | record | 35 answers, 67 instances, modal `irreducible` 43%; the one-root instance x²+1, p=2 is 53/400 draws
```

Counts: 33 rows; 26 `record` (20 Lean, 6 Python), 0 `beside`, 7 `none` (4 reader gaps). The census numbers are over the draws of seeds 1-400 that the lane's predicates keep: distinct answers, distinct instances (the tuple of the question's numbers) and the share of the most common answer.

## 2. Tool

Bands 53-56 are in bands 31-84 (STYLE.md §6.1): a lane is `lean` when it
passes the probe, else `python`. Each lane is its own template group, so the
tool is per lane. The probes ran on the 3070 through
`scripts/trace_design/lean_check.sh` (Mathlib `fabf563`), files in
`ignored/spec03/w-rc53/lean/`.

The 20 Lean lanes state the question's object, not an arithmetic shadow of
it: two events of an equally likely space and `ProbabilityTheory.IndepSet`
under `uniformOn` (53.2), the variance by its definition (53.3), Mathlib's
binomial measure (53.4), `Matrix.rank` and the kernel of `A.mulVecLin`
(54.1), `PosDef`/`PosSemidef` (54.4), the induction identity of T(n) proved
for every m (55.1), the count vectors of a coin change and the step
sequences of a grid path as `Finset.filter`s (55.5.1, 55.5.2), the orbit as
an image and orbit-stabilizer as |orb|·|stab| = |G| (56.1), the Sylow
conditions as a divisor filter (56.2), `ZMod n ⧸ AddSubgroup.zmultiples h`
(56.3), `Ideal.Quotient.mk` (56.4), `AdjoinRoot (X ^ 2 + c)` over `ZMod p`
(56.5) and `Irreducible` with the root filter (56.6). Uniqueness: a closed
equation pins its hole (STYLE §5.4); a statement with binders gets `u` from the
binders' own values (`h _ rfl`); 56.4 and 56.5 bound their natural-number
holes by the modulus (`?1 < d`) and decide the bounded cases; 54.2.3 reads the
four entries off the matrix equation.

**53.2 passed the probe after a Python draft.** The first draft reused
`independent_events` (`counting.py`, band 31's Python op). Band 53 is not band
31, so it needs the probe: `p29/a.lean` (dependent: the sizes 12, 4, 6, 3 give
P(A∩B) ≠ P(A) P(B) for every such A, B) and `p29/b.lean` (independent: 12, 4,
6, 2) kernel-check, and `p29/c.lean` checks a pair with the stated sizes. The
lane is the verdict op `events_independence`. The other verdict is refuted at
that pair, so a refutation also proves the sizes possible: an instance with
|A| + |B| − |A∩B| > |Ω| makes both ∀ statements vacuous, and the lane drops it
(§8 B-1).

**56.5 passed the probe after a Python draft.** `p31/f_56_5.lean` failed
(`ring_nf` leaves `C` constants), `p31/g_56_5.lean` (`ZMod` holes) passed `t`
and failed `u` (the difference has the other sign), and `p31/k1`-`k4.lean`
(natural-number holes bounded by p, `reduce_mod_char`) pass on p = 3, 5, 7.
The Python op `quadratic_extension_product` of the draft is deleted, so the
concept has one op.

Six lanes are Python. Each failed a probe:

- **53.1** (posterior odds). The question's object is Bayes' rule in odds
  form. A faithful statement quantifies over a probability measure and two
  events, with `μ[E|H]` (`ProbabilityTheory.cond`): `p30/a.lean`. After
  `field_simp` the hypotheses are `p·3 = q·2` and `q·a·4 = p·b·9` and the
  goal `2a = 3b`: the step needs the division by p ≠ 0, and `nlinarith`
  fails ("linarith failed to find a contradiction"). A certificate per
  instance (`mul_left_cancel₀` with `linear_combination` coefficients
  computed from a:b and c:d) would close it; I did not build it (§7 Q-1). The
  odds product alone, (a/b)(c/d), is the arithmetic shadow.
- **53.6** (CLT standardization). Mathlib has the CLT
  (`Mathlib/Probability/CentralLimitTheorem.lean`,
  `tendstoInDistribution_inv_sqrt_mul_sum`), a statement about convergence in
  distribution. The question asks for the value z = (S − nμ)/√(nσ²) of one
  observation, which no theorem of the CLT gives: the only Lean statement is
  the formula's arithmetic, the shadow the probe rejects.
- **54.2.2** (independent eigenvectors). `p31/a_54_2_2.lean`:
  `Module.finrank ℚ ↥(⨆ μ, Module.End.eigenspace (Matrix.toLin' A) μ) = 2`
  fails with "Tactic `decide` failed … did not reduce to `isTrue` or
  `isFalse`". A proof by hand needs the eigenvalues from the characteristic
  polynomial, each eigenspace's dimension by rank-nullity, and the
  independence of eigenspaces (`Module.End.eigenspaces_iSupIndep`), for 3x3
  and 4x4 matrices: no op has that machinery.
- **54.2.4** (diagonalizable or not). Mathlib has no diagonalizability
  predicate for a matrix (`grep -rn "Diagonalizable" Mathlib`: 0 hits).
  `p31/b_54_2_4.lean`, `¬ ∃ P, IsUnit P ∧ (P⁻¹ * A * P).IsDiag`, fails with
  "failed to synthesize Decidable", and a refutation over every P needs the
  same eigenspace machinery as 54.2.2.
- **55.4** (weighted shortest path). Mathlib's `SimpleGraph.dist` is
  unweighted and noncomputable, and there is no weighted path type.
  `p31/c_55_4.lean`, an `IsLeast` over vertex lists, fails with "failed to
  synthesize Decidable" (lists of any length are no `Fintype`). The minimum
  over the listed paths is the shadow.
- **55.5** (ordered compositions). Mathlib has the object (`Composition n`),
  but the kernel does not reduce its count: `p31/d_55_5.lean`,
  `Fintype.card {c : Composition 11 // ∀ b ∈ c.blocks, b ∈ {1, 2}} = 144`,
  fails with "Tactic `decide` failed … did not reduce", at n = 11; the lane
  draws n up to 40 (`p31/e_55_5.lean`, n = 30, fails the same way). Band 15
  states the same object as the set of cut points (`lean_counting.py`
  `monomer_domino_tilings`, `compositions_parts_123`: a `Finset.filter` of
  `(Finset.Icc 0 n).powerset`), which the kernel decides for band 15's small
  n. At 55.5's seed-1 instance (n = 11, answer 144) that form hits the
  180 s cap of `lean_check.sh` (`p35/cut_11.lean`: exit 124,
  `lean_ms=180024`); it enumerates 2^(n+1) subsets, and the lane draws n up
  to 40.

**Concepts another band already states (STYLE §5.6, the gate's one op per
concept).** Each was found by a grep of `ops/` at `d8278a3`.

| lane | the other op | decision |
|---|---|---|
| 54.1 | 32.x `rank_nullity` (`lean_analysis_verdict.py`) | the same statement, `A.rank = r ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = k`. That op is a verdict op on 2x3 matrices whose label holds the rank (`rank=2,nullity=$0`); 54.1 gives a 3x3 A and answers both numbers, so neither its typing nor its matrix shape fits. 54.1 keeps its own op and that op's statement. |
| 54.2.3 | 33.x `diagonalization_check` (`lean_linalg.py`) | that op verifies a claimed A = PDP⁻¹; 54.2.3 computes the product. The statements follow the same rule: P is a binder (used twice), D is written in place. |
| 54.4 | 33.x `positive_definite_minors` (`lean_linalg.py`) | that op answers yes or no with the two leading minors; 54.4 names one of four classes. Both state `Matrix.PosDef`, and 54.4's definite case is that op's proof. |
| 53.3 | 31.x `population_variance` (Python), 37.5 `covariance_matrix` (Lean) | band 53 is Lean by the probe. 37.5 binds its mean μ because the statement reads it twice; in 53.3 the mean is read once, so it is written in place (§5.2). |
| 53.4 | 31.x `binomial_pmf` (Python) | band 31 is a Python band; band 53 is Lean by the probe. |
| 53.6 | 31.x `z_score` (Python, x, μ, σ) | 53.6 gives n, μ, σ² and the sum S: z = (S − nμ)/√(nσ²) is not z_score's (x − μ)/σ of its references, and an op line holds no arithmetic. Its own op, with z_score's `Fraction` and `sympy.Rational` shapes. |
| 55.5 | band-15 cut-set form (Lean), `arith.tilings_1_2` (Python, n only) | the Lean form fails the kernel budget (above); `tilings_1_2` takes n alone, and 55.5 states the step set as data, which every program must hold (L97). |
| 55.5.1 | 15.x `two_coin_solutions` (`lean_counting.py`) | that op states `{(a, b) : ℕ × ℕ \| a + c * b = n}.ncard` for two coins, one of them 1. 55.5.1 draws two or three coins of any value, so it states a `Finset.filter` over a product of ranges, which the kernel decides. Two forms for one concept: proposed for the §5.6 table in the W-RC53 report, not decided here. |
| 56.3 | 39.9 `Nat.card (ZMod n ⧸ I)` (`lean_rings.py`) | 39.9 is a ring quotient by an ideal with a listed carrier; 56.3 asks for a group quotient by ⟨h⟩, `AddSubgroup.zmultiples`. Another object. |
| 56.5 | 39.13 (`rings.py`, Python `sympy.rem(..., modulus=p, symmetric=False)`) | the same concept, a product in F_p[x]/(m). W-AA39 kept 39.13 in Python because a `(ZMod p)[X]` hole does not pin its printed form. 56.5's holes are the two coefficients as natural numbers below p, which pin it (its `u` checks). So 56.5 passes the probe; whether 39.13 should move to Lean is in the W-RC53 report. |

The Python lanes teach `fractions.Fraction.as_integer_ratio`,
`sympy.fraction`, `sympy.Rational`, `math.gcd`, `sympy.sqrt`, `math.isqrt`,
`sympy.Matrix.eigenvects`, `.rows`, `min`, `sympy.Min`, `sympy.series` with
`.coeff`, `itertools.product` and a declared loop (STYLE §4.3); the draw key
picks one of 2 or 3 programs per draw (§6).

**One step the question names stays in the statement (DESIGN-GUIDE N-45,
N-58).** 55.1 asks for the sum "via the induction identity" T(k)=k(k+1)/2,
so the statement holds the identity for every m and the proof proves it by
induction (`Finset.sum_Icc_succ_top`), then reads the sum at n through it; a
`decide` on the sum alone would drop the step the question writes. 56.1 asks
for the orbit "via orbit-stabilizer", so the statement holds
|orb(p)|·|stab(p)| = |G| beside the orbit size. 54.6 asks to solve L·y = b
"by forward substitution": that names how to compute y, not a fact, so the
statement is the system and its solution (the 32.x `basis_coordinates` form).

## 3. Tool records

**53.1.** Largest admitted record of seeds 1-400: seed 33, 91 tokens

```lane
stage: 53.1
lane: rounded_closure_53_1
tool: python
kind: value
type: record
read: $0:$1 => ($0, $1)
degenerate: n[0] == n[1] or n[2] == n[3]
op: posterior_odds(n1, n2, n3, n4)
```

```record
stage: 53.1
lane: rounded_closure_53_1
seed: 33
source: sampler
tool: python
kind: value
tokens: 91
---
Task (bayes Odds and Likelihood Ratios): Give the posterior odds in lowest terms. Inputs: prior=5:2, LR=6:2.
<|tool|>python
import math
num = 5 * 6
den = 2 * 2
g = math.gcd(num, den)
print((num // g, den // g))
<|/tool|>
<|A|>15:2<|/A|><|endoftext|>
```

**53.2.** Largest admitted record of seeds 1-400: seed 17, 435 tokens

```lane
stage: 53.2
lane: rounded_closure_53_2
tool: lean
kind: verdict
type: independent => label
type: dependent => label
degenerate: n[3] == 0 or n[1] + n[2] - n[3] > n[0]
op: events_independence(n1, n2, n3, n4)
```

```record
stage: 53.2
lane: rounded_closure_53_2
seed: 17
source: sampler
tool: lean
kind: verdict
tokens: 435
---
Task (independence versus Disjointness): Classify A,B: independent, disjoint, or dependent. Inputs: |Ω|=14, |A|=6, |B|=7, |A∩B|=3.
<|tool|>lean
import Mathlib
theorem t : ∀ A B : Finset (Fin 14), A.card = 6 → B.card = 7 → (A ∩ B).card = 3 → ProbabilityTheory.IndepSet (A : Set (Fin 14)) (B : Set (Fin 14)) (ProbabilityTheory.uniformOn Set.univ) := by
  intro A B h1 h2 h3
  rw [ProbabilityTheory.indepSet_iff_measure_inter_eq_mul A.measurableSet B.measurableSet _, ← Finset.coe_inter, ← Finset.coe_univ, ProbabilityTheory.uniformOn_apply_finset, ProbabilityTheory.uniformOn_apply_finset, ProbabilityTheory.uniformOn_apply_finset]
  simp only [Finset.univ_inter, h1, h2, h3, Finset.card_univ, Fintype.card_fin]
  rw [← ENNReal.toReal_eq_toReal_iff' (ENNReal.div_ne_top (by norm_num) (by norm_num)) (ENNReal.mul_ne_top (ENNReal.div_ne_top (by norm_num) (by norm_num)) (ENNReal.div_ne_top (by norm_num) (by norm_num)))]
  simp only [ENNReal.toReal_mul, ENNReal.toReal_div, ENNReal.toReal_natCast]
  norm_num
<|/tool|>
<|A|>independent<|/A|><|endoftext|>
```
```record
stage: 53.2
lane: rounded_closure_53_2
seed: 7
source: sampler
tool: lean
kind: verdict
tokens: 383
---
Independence versus Disjointness. Classify A,B: independent, disjoint, or dependent. Given |Ω|=11, |A|=8, |B|=2, |A∩B|=1.
<|tool|>lean
import Mathlib
theorem t : ∀ A B : Finset (Fin 11), A.card = 8 → B.card = 2 → (A ∩ B).card = 1 → ¬ ProbabilityTheory.IndepSet (A : Set (Fin 11)) (B : Set (Fin 11)) (ProbabilityTheory.uniformOn Set.univ) := by
  intro A B h1 h2 h3 h4
  have h5 := (ProbabilityTheory.indepSet_iff_measure_inter_eq_mul A.measurableSet B.measurableSet _).1 h4
  rw [← Finset.coe_inter, ← Finset.coe_univ, ProbabilityTheory.uniformOn_apply_finset, ProbabilityTheory.uniformOn_apply_finset, ProbabilityTheory.uniformOn_apply_finset] at h5
  simp only [Finset.univ_inter, h1, h2, h3, Finset.card_univ, Fintype.card_fin] at h5
  have h6 := congrArg ENNReal.toReal h5
  rw [ENNReal.toReal_mul] at h6
  simp only [ENNReal.toReal_div, ENNReal.toReal_natCast] at h6
  norm_num at h6
<|/tool|>
<|A|>dependent<|/A|><|endoftext|>
```

**53.3.** Largest admitted record of seeds 1-400: seed 30, 176 tokens

```lane
stage: 53.3
lane: rounded_closure_53_3
tool: lean
kind: value
type: rational
hole-type: ℚ
op: len(n) == 4 => variance_definition(d1, n4)
op: len(n) == 5 => variance_definition(d1, n5)
```

```record
stage: 53.3
lane: rounded_closure_53_3
seed: 30
source: sampler
tool: lean
kind: value
tokens: 176
---
Task (variance Covariance Assembly): Compute the population variance as an exact fraction. Inputs: data=[9,0,9,3], n=4.
<|tool|>lean
import Mathlib
theorem t (x : Fin 4 → ℚ) (h1 : x = ![9, 0, 9, 3]) : (∑ i, (x i - (∑ j, x j) / 4) ^ 2) / 4 = 243 / 16 := by
  subst h1
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ]
  norm_num
<|/tool|>
<|A|>243/16<|/A|><|endoftext|>
```

**53.4.** Largest admitted record of seeds 1-400: seed 30, 146 tokens

```lane
stage: 53.4
lane: rounded_closure_53_4
tool: lean
kind: value
type: rational
hole-type: ℝ
wording: 0
op: binomial_point_mass(n2, n3, n4, n5)
```

```record
stage: 53.4
lane: rounded_closure_53_4
seed: 30
source: sampler
tool: lean
kind: value
tokens: 146
---
Task (distribution Support Boundaries): Give the binomial point probability, or 0 outside support. Inputs: X~Bin(5,1/4), k=1.
<|tool|>lean
import Mathlib
theorem t (p : unitInterval) (h1 : (p : ℝ) = 1 / 4) : (ProbabilityTheory.binomial 5 p).real {1} = 405 / 1024 := by
  rw [ProbabilityTheory.binomial_real_singleton, h1]
  norm_num [Nat.choose]
<|/tool|>
<|A|>405/1024<|/A|><|endoftext|>
```

**53.6.** Largest admitted record of seeds 1-400: seed 77, 97 tokens

```lane
stage: 53.6
lane: rounded_closure_53_6
tool: python
kind: value
type: rational
op: clt_standardize(n1, n2, n3, n4)
```

```record
stage: 53.6
lane: rounded_closure_53_6
seed: 77
source: sampler
tool: python
kind: value
tokens: 97
---
Task (cLT Standardization Atoms): Standardize the observation S via the CLT. Inputs: n=16, μ=2, σ²=4, S=19.
<|tool|>python
import sympy
print((sympy.Rational(19, 16) - 2) / (sympy.sqrt(4) / sympy.sqrt(16)))
<|/tool|>
<|A|>−13/8<|/A|><|endoftext|>
```

**54.1.** Largest admitted record of seeds 1-400: seed 25, 448 tokens

```lane
stage: 54.1
lane: rounded_closure_54_1
tool: lean
kind: value
type: record
read: $0,$1 => ($0, $1)
hole-type: ℕ ; ℕ
op: rank_and_nullity(d1)
```

```record
stage: 54.1
lane: rounded_closure_54_1
seed: 25
source: sampler
tool: lean
kind: value
tokens: 448
---
Task (rank Nullity Proof Atom): Give the rank and nullity of A. Inputs: A=[[3,3,−3],[−2,3,−1],[7,−3,−1]].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 3) (Fin 3) ℚ) (h1 : A = !![3, 3, -3; -2, 3, -1; 7, -3, -1]) : A.rank = 2 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = 1 := by
  refine (fun h2 => ⟨h2, ?_⟩) ?_
  · exact le_antisymm ((congrArg Matrix.rank (show A = (!![1, 0; 0, 1; 1, -2] : Matrix (Fin 3) (Fin 2) ℚ) * (!![3, 3, -3; -2, 3, -1] : Matrix (Fin 2) (Fin 3) ℚ) by subst h1; decide +kernel)).trans_le ((Matrix.rank_mul_le_left _ _).trans (Matrix.rank_le_width _))) ((Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (isUnit_iff_ne_zero.2 (by subst h1; decide +kernel : (A.submatrix ![0, 1] ![0, 1]).det ≠ 0)))).symm.trans_le (Matrix.rank_submatrix_le _ ![0, 1] ![0, 1]))
  · rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]
    simp
<|/tool|>
<|A|>2,1<|/A|><|endoftext|>
```

**54.2.1.** Largest admitted record of seeds 1-400: seed 78, 425 tokens

```lane
stage: 54.2.1
lane: rounded_closure_54_2_1
tool: lean
kind: value
type: set
read: $0,$1 => {$0, $1}
hole-type: Set ℚ
op: matrix_eigenvalues(d1)
```

```record
stage: 54.2.1
lane: rounded_closure_54_2_1
seed: 78
source: sampler
tool: lean
kind: value
tokens: 425
---
Task (diagonal Matrix Eigenbasis): Compute the eigenvalues of A. Inputs: A=[[17,−10],[20,−13]].
<|tool|>lean
import Mathlib
theorem t : spectrum ℚ (!![17, -10; 20, -13] : Matrix (Fin 2) (Fin 2) ℚ) = {-3, 7} := by
  have h1 : (!![17, -10; 20, -13] : Matrix (Fin 2) (Fin 2) ℚ).trace = 4 := by norm_num [Matrix.trace_fin_two]
  have h2 : (!![17, -10; 20, -13] : Matrix (Fin 2) (Fin 2) ℚ).det = -21 := by norm_num [Matrix.det_fin_two_of]
  ext x
  rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]
  simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h3
    have h4 : (x + 3) * (x - 7) = 0 := by linear_combination h3
    rcases mul_eq_zero.1 h4 with h5 | h5
    · left
      linarith
    · right
      linarith
  · rintro (h3 | h3) <;> subst h3 <;> norm_num
<|/tool|>
<|A|>−3,7<|/A|><|endoftext|>
```

**54.2.2.** Largest admitted record of seeds 1-400: seed 38, 150 tokens

```lane
stage: 54.2.2
lane: rounded_closure_54_2_2
tool: python
kind: value
type: int
op: eigenbasis_size(d1)
```

```record
stage: 54.2.2
lane: rounded_closure_54_2_2
seed: 38
source: sampler
tool: python
kind: value
tokens: 150
---
Task (eigenbasis Size Gate): Give the total number of independent eigenvectors. Inputs: A=[[2,1,2,−2],[0,6,1,−1],[0,0,8,−1],[0,0,0,1]].
<|tool|>python
import sympy
print(len([v for value, multiplicity, basis in sympy.Matrix([[2, 1, 2, -2], [0, 6, 1, -1], [0, 0, 8, -1], [0, 0, 0, 1]]).eigenvects() for v in basis]))
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

**54.2.3.** Largest admitted record of seeds 1-400: seed 1, 193 tokens

```lane
stage: 54.2.3
lane: rounded_closure_54_2_3
tool: lean
kind: value
type: record
read: $0,$1,$2,$3 => ($0, $1, $2, $3)
hole-type: ℚ ; ℚ ; ℚ ; ℚ
op: similarity_product(d1, d2)
```

```record
stage: 54.2.3
lane: rounded_closure_54_2_3
seed: 1
source: sampler
tool: lean
kind: value
tokens: 193
---
Task (pDP Inverse Reconstruction): Compute A=P·D·P⁻¹ and give its entries. Inputs: P=[[1,1],[0,1]], D=[[5,0],[0,1]].
<|tool|>lean
import Mathlib
theorem t (P : Matrix (Fin 2) (Fin 2) ℚ) (h1 : P = !![1, 1; 0, 1]) : P * !![5, 0; 0, 1] * P⁻¹ = !![5, -4; 0, 1] := by
  subst h1
  rw [Matrix.inv_eq_right_inv (B := !![1, -1; 0, 1]) (by decide +kernel)]
  decide +kernel
<|/tool|>
<|A|>5,−4,0,1<|/A|><|endoftext|>
```

**54.2.4.** Largest admitted record of seeds 1-400: seed 147, 139 tokens

```lane
stage: 54.2.4
lane: rounded_closure_54_2_4
tool: python
kind: value
type: label
op: diagonalizable_or_defective(d1)
```

```record
stage: 54.2.4
lane: rounded_closure_54_2_4
seed: 147
source: sampler
tool: python
kind: value
tokens: 139
---
Task (repeated Eigenvalue Gate): Decide whether the repeated-eigenvalue matrix is diagonalizable. Inputs: A=[[3,10,−4],[0,8,−2],[0,0,3]].
<|tool|>python
import sympy
A = sympy.Matrix([[3, 10, -4], [0, 8, -2], [0, 0, 3]])
print('diagonalizable' if sum(len(basis) for value, multiplicity, basis in A.eigenvects()) == A.rows else 'defective')
<|/tool|>
<|A|>diagonalizable<|/A|><|endoftext|>
```

**54.2.5.** Largest admitted record of seeds 1-400: seed 20, 166 tokens

```lane
stage: 54.2.5
lane: rounded_closure_54_2_5
tool: lean
kind: value
type: record
read: $0;$1 => ($0, $1)
hole-type: ℤ ; ℤ
degenerate: n[0] == 1 and n[1] == 1
op: jordan_power_top_row(d1, n5)
```

```record
stage: 54.2.5
lane: rounded_closure_54_2_5
seed: 20
source: sampler
tool: lean
kind: value
tokens: 166
---
Task (nondiagonalizable Block): Give the top row of the Jordan block raised to the k-th power. Inputs: A=[[6,2],[0,6]], k=4.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℤ) (h1 : A = !![6, 2; 0, 6]) : (A ^ 4) 0 0 = 1296 ∧ (A ^ 4) 0 1 = 1728 := by
  subst h1
  norm_num [pow_succ, Matrix.mul_fin_two]
<|/tool|>
<|A|>1296;1728<|/A|><|endoftext|>
```

**54.3.** Largest admitted record of seeds 1-400: seed 179, 214 tokens

```lane
stage: 54.3
lane: rounded_closure_54_3
tool: lean
kind: value
type: vector
read: $0,$1 => [$0, $1]
hole-type: Fin 2 → ℝ
degenerate: (1 - 2 * search(r'u=\(−', q)) * n[0] * (1 - 2 * search(r'v=\([^,]*,−', q)) * n[3] == (1 - 2 * search(r'u=\([^,]*,−', q)) * n[1] * (1 - 2 * search(r'v=\(−', q)) * n[2]
op: vector_projection(d1, d2)
```

```record
stage: 54.3
lane: rounded_closure_54_3
seed: 179
source: sampler
tool: lean
kind: value
tokens: 214
---
Task (projection Orthogonality Proof): Project v onto u and give the projection vector. Inputs: u=(−1,−3), v=(−4,−5).
<|tool|>lean
import Mathlib
theorem t : (EuclideanSpace.equiv (Fin 2) ℝ) ((ℝ ∙ (!₂[-1, -3] : EuclideanSpace ℝ (Fin 2))).starProjection !₂[-4, -5]) = ![-19 / 10, -57 / 10] := by
  rw [Submodule.starProjection_singleton, EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity)]
  ext i
  fin_cases i <;> norm_num [EuclideanSpace.inner_eq_star_dotProduct, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>−19/10,−57/10<|/A|><|endoftext|>
```

**54.4.** Largest admitted record of seeds 1-400: seed 35, 421 tokens

```lane
stage: 54.4
lane: rounded_closure_54_4
tool: lean
kind: verdict
type: positive_definite => label
type: negative_definite => label
type: indefinite => label
type: semidefinite => label
op: definiteness_class(d1)
```

```record
stage: 54.4
lane: rounded_closure_54_4
seed: 35
source: sampler
tool: lean
kind: verdict
tokens: 421
---
Task (definiteness and Quadratic Forms): Classify the definiteness of the symmetric matrix. Inputs: A=[[−2,−2],[−2,−3]].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![-2, -2; -2, -3]) : ¬ A.PosSemidef ∧ (-A).PosDef := by
  subst h1
  refine ⟨fun h2 => ?_, ?_⟩
  · have h3 := h2.dotProduct_mulVec_nonneg ![1, 0]
    norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two] at h3
  · refine Matrix.posDef_iff_dotProduct_mulVec.2 ⟨Matrix.IsHermitian.ext fun (i j : Fin 2) => ?_, fun (x : Fin 2 → ℚ) h2 => ?_⟩
    · fin_cases i <;> fin_cases j <;> rfl
    · have h3 : x 0 ≠ 0 ∨ x 1 ≠ 0 := by
        by_contra h3
        simp only [not_or, not_not] at h3
        exact h2 (by ext i; fin_cases i <;> simp [h3])
      simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
      rcases h3 with h3 | h3 <;> nlinarith [sq_nonneg (-2 * x 0 - 2 * x 1), sq_nonneg (-2 * x 0 - 3 * x 1), sq_pos_of_ne_zero h3]
<|/tool|>
<|A|>negative_definite<|/A|><|endoftext|>
```
```record
stage: 54.4
lane: rounded_closure_54_4
seed: 5
source: sampler
tool: lean
kind: verdict
tokens: 233
---
Work the exact case. Classify the definiteness of the symmetric matrix. Setup: A=[[2,−4],[−4,1]].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![2, -4; -4, 1]) : ¬ A.PosSemidef ∧ ¬ (-A).PosSemidef := by
  subst h1
  refine ⟨fun h2 => ?_, fun h2 => ?_⟩
  · have h3 := h2.dotProduct_mulVec_nonneg ![4, 2]
    norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two] at h3
  · have h3 := h2.dotProduct_mulVec_nonneg ![1, 0]
    norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two] at h3
<|/tool|>
<|A|>indefinite<|/A|><|endoftext|>
```
```record
stage: 54.4
lane: rounded_closure_54_4
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 407
---
Compute exactly. Classify the definiteness of the symmetric matrix. Values: A=[[4,3],[3,4]].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![4, 3; 3, 4]) : A.PosDef ∧ ¬ (-A).PosSemidef := by
  subst h1
  refine ⟨?_, fun h2 => ?_⟩
  · refine Matrix.posDef_iff_dotProduct_mulVec.2 ⟨Matrix.IsHermitian.ext fun (i j : Fin 2) => ?_, fun (x : Fin 2 → ℚ) h2 => ?_⟩
    · fin_cases i <;> fin_cases j <;> rfl
    · have h3 : x 0 ≠ 0 ∨ x 1 ≠ 0 := by
        by_contra h3
        simp only [not_or, not_not] at h3
        exact h2 (by ext i; fin_cases i <;> simp [h3])
      simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
      rcases h3 with h3 | h3 <;> nlinarith [sq_nonneg (4 * x 0 + 3 * x 1), sq_nonneg (3 * x 0 + 4 * x 1), sq_pos_of_ne_zero h3]
  · have h3 := h2.dotProduct_mulVec_nonneg ![1, 0]
    norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two] at h3
<|/tool|>
<|A|>positive_definite<|/A|><|endoftext|>
```
```record
stage: 54.4
lane: rounded_closure_54_4
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 369
---
Classify the definiteness of the symmetric matrix. Use the stated data: A=[[1,1],[1,1]].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![1, 1; 1, 1]) : (A.PosSemidef ∨ (-A).PosSemidef) ∧ ¬ A.PosDef ∧ ¬ (-A).PosDef := by
  subst h1
  refine ⟨Or.inl (Matrix.posSemidef_iff_dotProduct_mulVec.2 ⟨Matrix.IsHermitian.ext fun (i j : Fin 2) => ?_, fun (x : Fin 2 → ℚ) => ?_⟩), fun h2 => ?_, fun h2 => ?_⟩
  · fin_cases i <;> fin_cases j <;> rfl
  · simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
    nlinarith [sq_nonneg (x 0 + x 1)]
  · have h3 := h2.dotProduct_mulVec_pos (x := ![-1, 1]) (by intro h4; have h5 := congrFun h4 0; norm_num at h5)
    norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two] at h3
  · have h3 := h2.diag_pos (i := 0)
    norm_num at h3
<|/tool|>
<|A|>semidefinite<|/A|><|endoftext|>
```

**54.5.** Largest admitted record of seeds 1-400: seed 303, 120 tokens

```lane
stage: 54.5
lane: rounded_closure_54_5
tool: lean
kind: value
type: vector
read: $0,$1 => [$0, $1]
hole-type: Fin 2 → ℤ
degenerate: n[4] == 0 and n[5] == 0
op: matrix_mul_vec(d1, d2)
```

```record
stage: 54.5
lane: rounded_closure_54_5
seed: 303
source: sampler
tool: lean
kind: value
tokens: 120
---
Task (change of Basis Proof Atom): Map the coordinate vector through B. Inputs: B=[[−4,−1],[−1,−3]], coords=(4,4).
<|tool|>lean
import Mathlib
theorem t : (!![-4, -1; -1, -3] : Matrix (Fin 2) (Fin 2) ℤ).mulVec ![4, 4] = ![-20, -16] := by
  decide +kernel
<|/tool|>
<|A|>−20,−16<|/A|><|endoftext|>
```

**54.6.** Largest admitted record of seeds 1-400: seed 32, 148 tokens

```lane
stage: 54.6
lane: rounded_closure_54_6
tool: lean
kind: value
type: vector
read: $0,$1 => [$0, $1]
hole-type: Fin 2 → ℚ
degenerate: n[4] == 0
op: basis_coordinates(d1, d2)
```

```record
stage: 54.6
lane: rounded_closure_54_6
seed: 32
source: sampler
tool: lean
kind: value
tokens: 148
---
Task (matrix Factorization Lite): Solve L·y=b by forward substitution. Inputs: L=[[1,0],[−3,1]], b=(−3,−4).
<|tool|>lean
import Mathlib
theorem t : (!![1, 0; -3, 1] : Matrix (Fin 2) (Fin 2) ℚ).mulVec ![-3, -13] = ![-3, -4] := by
  ext i
  fin_cases i <;> norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>−3,−13<|/A|><|endoftext|>
```

**55.1.** Largest admitted record of seeds 1-400: seed 12, 336 tokens

```lane
stage: 55.1
lane: rounded_closure_55_1
tool: lean
kind: value
type: int
hole-type: ℕ
op: triangular_sum(n1, n2, n3)
```

```record
stage: 55.1
lane: rounded_closure_55_1
seed: 12
source: sampler
tool: lean
kind: value
tokens: 336
---
Task (recurrence Induction Proofs): Compute the triangular sum via the induction identity. Inputs: T(k)=k(k+1)/2, n=246.
<|tool|>lean
import Mathlib
theorem t : (∀ m : ℕ, ∑ k ∈ Finset.Icc 1 m, k = m * (m + 1) / 2) ∧ ∑ k ∈ Finset.Icc (1 : ℕ) 246, k = 30381 := by
  have h1 : ∀ m : ℕ, (∑ k ∈ Finset.Icc 1 m, k) * 2 = m * (m + 1) := by
    intro m
    induction m with
    | zero => rfl
    | succ m ih =>
      rw [Finset.sum_Icc_succ_top (by omega), add_mul, ih]
      ring
  have h2 : ∀ m : ℕ, ∑ k ∈ Finset.Icc 1 m, k = m * (m + 1) / 2 :=
    fun m : ℕ => (Nat.div_eq_of_eq_mul_left two_pos (h1 m).symm).symm
  exact ⟨h2, (h2 246).trans (by norm_num)⟩
<|/tool|>
<|A|>30381<|/A|><|endoftext|>
```

**55.4.** Largest admitted record of seeds 1-400: seed 193, 194 tokens

```lane
stage: 55.4
lane: rounded_closure_55_4
tool: python
kind: value
type: int
op: shortest_path_5(n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, n11, n12, n13, n14, n15, n16, n17)
```

```record
stage: 55.4
lane: rounded_closure_55_4
seed: 193
source: sampler
tool: python
kind: value
tokens: 194
---
Task (shortest Path Invariants): Compute the shortest distance from source to target. Inputs: 0→1 w=9, 0→2 w=8, 2→1 w=3, 1→3 w=5, 2→3 w=9, src=0, tgt=3.
<|tool|>python
import sympy
w = {(0, 1): 9, (0, 2): 8, (2, 1): 3, (1, 3): 5, (2, 3): 9}
print(sympy.Min(w[0, 1] + w[1, 3], w[0, 2] + w[2, 1] + w[1, 3], w[0, 2] + w[2, 3]))
<|/tool|>
<|A|>14<|/A|><|endoftext|>
```

**55.5.** Largest admitted record of seeds 1-400: seed 129, 115 tokens

```lane
stage: 55.5
lane: rounded_closure_55_5
tool: python
kind: value
type: int
declare: letters=t
op: step_compositions(d1, n3)
```

```record
stage: 55.5
lane: rounded_closure_55_5
seed: 129
source: sampler
tool: python
kind: value
tokens: 115
---
Task (dynamic Programming Recurrences): Count ordered step compositions reaching n. Inputs: steps∈\{1,2\}, n=40, ordered.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.series(1 / (1 - sum(t ** s for s in {1, 2})), t, 0, 40 + 1).coeff(t, 40))
<|/tool|>
<|A|>165580141<|/A|><|endoftext|>
```

**55.5.1.** Largest admitted record of seeds 1-400: seed 254, 165 tokens

```lane
stage: 55.5.1
lane: rounded_closure_55_5_1
tool: lean
kind: value
type: int
hole-type: ℕ
op: len(n) == 3 => coin_change_ways(d1, n3)
op: len(n) == 4 => coin_change_ways(d1, n4)
```

```record
stage: 55.5.1
lane: rounded_closure_55_5_1
seed: 254
source: sampler
tool: lean
kind: value
tokens: 165
---
Task (coin Change DP): Count unordered ways to make the target from the coins. Inputs: coins=\{2,5,6\}, target=26.
<|tool|>lean
import Mathlib
theorem t : ((Finset.range (26 / 2 + 1) ×ˢ Finset.range (26 / 5 + 1) ×ˢ Finset.range (26 / 6 + 1)).filter fun x : ℕ × ℕ × ℕ => 2 * x.1 + 5 * x.2.1 + 6 * x.2.2 = 26).card = 10 := by
  decide +kernel
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

**55.5.2.** Largest admitted record of seeds 1-400: seed 60, 173 tokens

```lane
stage: 55.5.2
lane: rounded_closure_55_5_2
tool: lean
kind: value
type: int
hole-type: ℕ
wording: 0 3 4
op: grid_paths_avoiding(n1, n2, n3, n4, n5, n6, n7, n8)
```

```record
stage: 55.5.2
lane: rounded_closure_55_5_2
seed: 60
source: sampler
tool: lean
kind: value
tokens: 173
---
Task (grid Path DP): Count monotone lattice paths avoiding the blocked cell. Inputs: grid 4×4 from (0,0) to (3,3), block=(3,1).
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun f : Fin (3 + 3) → Bool => (Finset.univ.filter (fun i : Fin (3 + 3) => f i = true)).card = 3 ∧ (Finset.univ.filter (fun i : Fin (3 + 3) => i.val < 3 + 1 ∧ f i = true)).card ≠ 3)).card = 16 := by
  decide +kernel
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

**56.1.** Largest admitted record of seeds 1-400: seed 263, 216 tokens

```lane
stage: 56.1
lane: rounded_closure_56_1
tool: lean
kind: value
type: int
hole-type: ℕ
op: orbit_size_translation(n1, n2, n3, n4, n5)
```

```record
stage: 56.1
lane: rounded_closure_56_1
seed: 263
source: sampler
tool: lean
kind: value
tokens: 216
---
Task (orbit Stabilizer II): Give the orbit size via orbit-stabilizer. Inputs: G=Z_36, X=Z_12, g·x=x+g·11 mod 12, point=11.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.image fun g : Fin 36 => (11 + g.val * 11) % 12).card = 12 ∧ (Finset.univ.image fun g : Fin 36 => (11 + g.val * 11) % 12).card * (Finset.univ.filter fun g : Fin 36 => (11 + g.val * 11) % 12 = 11).card = 36 := by
  exact ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

**56.2.** Largest admitted record of seeds 1-400: seed 21, 151 tokens

```lane
stage: 56.2
lane: rounded_closure_56_2
tool: lean
kind: value
type: set
read: $0,$1,$2,$3,$4,$5 => {$0, $1, $2, $3, $4, $5}
read: $0,$1,$2,$3,$4 => {$0, $1, $2, $3, $4}
read: $0,$1,$2,$3 => {$0, $1, $2, $3}
read: $0,$1,$2 => {$0, $1, $2}
read: $0,$1 => {$0, $1}
read: $0 => {$0}
hole-type: Finset ℕ
op: sylow_admissible_counts(n1, n2, n3, n4, n5)
```

```record
stage: 56.2
lane: rounded_closure_56_2
seed: 21
source: sampler
tool: lean
kind: value
tokens: 151
---
Task (sylow-Lite Divisibility): List the admissible Sylow counts n_p. Inputs: |G|=60=2^2·15, p=2.
<|tool|>lean
import Mathlib
theorem t : (60 : ℕ) = 2 ^ 2 * 15 ∧ (Nat.divisors 15).filter (fun x : ℕ => x % 2 = 1) = {1, 3, 5, 15} := by
  exact ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>1,3,5,15<|/A|><|endoftext|>
```

**56.3.** Largest admitted record of seeds 1-400: seed 29, 204 tokens

```lane
stage: 56.3
lane: rounded_closure_56_3
tool: lean
kind: value
type: int
hole-type: ℕ
op: zmod_quotient_cyclic(n1, n2)
```

```record
stage: 56.3
lane: rounded_closure_56_3
seed: 29
source: sampler
tool: lean
kind: value
tokens: 204
---
Task (product and Quotient Groups II): Give the order of the quotient group G/H. Inputs: G=Z_12, H=⟨11⟩.
<|tool|>lean
import Mathlib
theorem t : Nat.card (ZMod 12 ⧸ AddSubgroup.zmultiples (11 : ZMod 12)) = 1 := by
  have h2 := AddSubgroup.card_eq_card_quotient_mul_card_addSubgroup (AddSubgroup.zmultiples (11 : ZMod 12))
  rw [Nat.card_zmod, Nat.card_zmultiples, (addOrderOf_eq_iff (n := 12) (by norm_num)).2 ⟨by decide +kernel, by decide +kernel⟩] at h2
  omega
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

**56.4.** Largest admitted record of seeds 1-400: seed 30, 191 tokens

```lane
stage: 56.4
lane: rounded_closure_56_4
tool: lean
kind: value
type: int
hole-type: ℕ
degenerate: n[2] < 2 or n[3] < 2
op: quotient_ring_product(n1, n2, n3, n4)
```

```record
stage: 56.4
lane: rounded_closure_56_4
seed: 30
source: sampler
tool: lean
kind: value
tokens: 191
---
Task (ideals and Quotient Rings II): Multiply the representatives in the quotient ring. Inputs: R=Z_21, ideal=(7), a=6, b=3.
<|tool|>lean
import Mathlib
theorem t : Ideal.Quotient.mk (Ideal.span {(7 : ZMod 21)}) (6 * 3) = Ideal.Quotient.mk (Ideal.span {(7 : ZMod 21)}) ((4 : ℕ) : ZMod 21) ∧ (4 : ℕ) < 7 := by
  exact ⟨Ideal.Quotient.eq.2 (Ideal.mem_span_singleton.2 ⟨2, by decide +kernel⟩), by decide +kernel⟩
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

**56.5.** Largest admitted record of seeds 1-400: seed 6, 293 tokens

```lane
stage: 56.5
lane: rounded_closure_56_5
tool: lean
kind: value
type: record
read: $0,$1 => ($0, $1)
hole-type: ℕ ; ℕ
degenerate: (n[2] == 0 and n[3] < 2) or (n[4] == 0 and n[5] < 2)
op: quadratic_quotient_product(n1, n2, n3, n4, n5, n6)
```

```record
stage: 56.5
lane: rounded_closure_56_5
seed: 6
source: sampler
tool: lean
kind: value
tokens: 293
---
Task (toy Field Extensions): Multiply and reduce in the toy field extension. Inputs: F_7[x]/(x²+1), a=6x+0, b=3x+6.
<|tool|>lean
import Mathlib
theorem t : AdjoinRoot.mk (Polynomial.X ^ 2 + 1 : Polynomial (ZMod 7)) ((6 * Polynomial.X + 0) * (3 * Polynomial.X + 6)) = AdjoinRoot.mk (Polynomial.X ^ 2 + 1 : Polynomial (ZMod 7)) (Polynomial.C ((1 : ℕ) : ZMod 7) * Polynomial.X + Polynomial.C ((3 : ℕ) : ZMod 7)) ∧ (1 : ℕ) < 7 ∧ (3 : ℕ) < 7 := by
  refine ⟨AdjoinRoot.mk_eq_mk.2 ⟨18, ?_⟩, by decide +kernel, by decide +kernel⟩
  simp only [Nat.cast_one, Nat.cast_ofNat, map_one, map_ofNat]
  ring_nf
  reduce_mod_char
<|/tool|>
<|A|>1,3<|/A|><|endoftext|>
```

**56.6.** Largest admitted record of seeds 1-400: seed 9, 308 tokens

```lane
stage: 56.6
lane: rounded_closure_56_6
tool: lean
kind: value verdict
type: set
type: irreducible => label
read: $0,$1 => {$0, $1}
read: $0 => {$0}
hole-type: Finset ℕ
op: roots_or_irreducible(n1, n2)
```

```record
stage: 56.6
lane: rounded_closure_56_6
seed: 9
source: sampler
tool: lean
kind: value
tokens: 308
---
Task (polynomial Ring Irreducibility II): Find the roots over F_p, or declare irreducible. Inputs: f(x)=x²+12, p=19.
<|tool|>lean
import Mathlib
theorem t : ¬ Irreducible (Polynomial.X ^ 2 + Polynomial.C 12 : Polynomial (ZMod 19)) ∧ (Finset.range 19).filter (fun x : ℕ => (x : ZMod 19) ^ 2 + 12 = 0) = {8, 11} := by
  have h2 : (8 : ZMod 19) ^ 2 + 12 = 0 := by decide +kernel
  refine ⟨fun h3 => ?_, by decide +kernel⟩
  have h4 : Fact (Nat.Prime 19) := ⟨by norm_num⟩
  have h5 := Polynomial.degree_eq_one_of_irreducible_of_root h3 (x := 8) (by simpa [Polynomial.IsRoot.def] using h2)
  rw [Polynomial.degree_X_pow_add_C (by norm_num)] at h5
  norm_num at h5
<|/tool|>
<|A|>8,11<|/A|><|endoftext|>
```
```record
stage: 56.6
lane: rounded_closure_56_6
seed: 12
source: sampler
tool: lean
kind: verdict
tokens: 216
---
Find the roots over F_p, or declare irreducible. Use the stated data: f(x)=x²+9, p=19.
<|tool|>lean
import Mathlib
theorem t : Irreducible (Polynomial.X ^ 2 + Polynomial.C 9 : Polynomial (ZMod 19)) := by
  have h2 : ∀ x : ZMod 19, x ^ 2 + 9 ≠ 0 := by decide +kernel
  have h3 : Fact (Nat.Prime 19) := ⟨by norm_num⟩
  apply Polynomial.irreducible_of_degree_le_three_of_not_isRoot
  · rw [Polynomial.natDegree_X_pow_add_C]
    norm_num
  · intro x
    simpa [Polynomial.IsRoot.def] using h2 x
<|/tool|>
<|A|>irreducible<|/A|><|endoftext|>
```

## 4. None lanes

Seven lanes get no tool record. Each reason is a property of every draw of
seeds 1-400.

- **53.5** (§8 B-3). "Give the sample mean and whether it lies in the margin
  interval." The DSL answer is the mean alone (`11` for `sample=[9,12,12]
  (n=3), μ₀=1, margin=3`) on 400/400 draws (answer forms `#/#` 294, `#`
  106): the verdict the question asks for is not in the answer. A record that
  prints only the mean answers half the question; one that adds the verdict
  disagrees with the DSL target.
- **54.2** (§8 B-4). "Give the eigenvalues and state whether A is
  diagonalizable." The answer states the verdict only when it is negative:
  `3,3:blocked` on 119/400 draws, and the bare eigenvalues `1,2` on 281/400.
  The label `blocked` is not a word of the question, and a diagonalizable A
  gets no verdict at all, so the answer form is one reading of the question
  that the question does not fix.
- **55.2** (reader gap, §8 B-5). "Count the vertices reachable from the start
  by BFS. Values: V=\{0..3\}, E=\{0−3,1−2\}, start=0." The transcriber reads
  the numbers 0, 0, 3, 1, 2, 0 and no structure: the edge set is not a
  structure (`0−3` is a dash between two numbers), and the range `\{0..3\}`
  gives one number. An op over the loose numbers would decide the graph
  outside the reader. Measured again at `d8278a3`, after W-READ's prose
  reader (`eN`) landed: 400/400 draws have no structure, no `$...$` span and
  no prose expression (the reader finds no head in them, and
  `question_structures` reads no structure).
- **55.3** (reader gap, §8 B-5). The same edge sets with arrows
  (`E=\{3→0,1→0\}`): the transcriber reads 0, 3, 0, 1, 0 and no structure;
  the same 400/400 result at `d8278a3`.
- **55.5.3** (§8 B-6). "Give the best knapsack value within the capacity.
  Data: items(w,v)=\{(1,5),(1,8)\}, cap=7." → `56`, seven copies of the
  second item. The question does not say whether an item may be taken more
  than once, and 168/400 questions carry the title "Bounded knapsack", which
  says it may not. The answer is the unbounded optimum on 400/400 draws; the
  0/1 optimum differs on 343/400 (seed 1: 13). The answer is one reading of
  two.
- **55.5.4** (reader gap, §8 B-5). "Give the length of the longest common
  subsequence. Inputs: s=xax, t=yyyya." The strings are prose; the
  transcriber reads no number and no structure (one distinct instance,
  the empty tuple, over 400 draws). At `d8278a3` W-READ's reader sees the
  heads `s=` and `t=` and names both runs residue `prose-word` ("a word, or
  a product the prose does not mark") on 400/400 draws: a string of letters
  is no expression, so `e1`, `e2` are unreadable by design.
- **55.6** (reader gap, §8 B-5). "Run the automaton … δ: 'a' toggles, 'b'
  holds, w=ab." The transition rule and the word are prose; the transcriber
  reads only the accept set `\{q0\}`. At `d8278a3` the word `w=…` is residue
  `prose-word` on 400/400 draws, and the rule (`δ: 'a' toggles, 'b' holds`)
  has no head the reader knows.

## 5. Contract check

- Every admitted lane draws more than 6 distinct instances over its kept
  draws (the fewest: 55.5.2 with 21, 56.3 with 36, 55.5 with 38). Two verdict
  lanes have a modal share of 50% or more: 53.2 (`dependent`, 131/239 = 55%,
  two labels after the predicate) and 54.2.4 (`diagonalizable`, 217/400 =
  54%, two labels). Each verdict is decided by the question's numbers
  (`|A∩B|·|Ω|` against `|A|·|B|`; each eigenvalue's basis against its
  multiplicity), so the modal label is not a copy. 56.6 draws the one
  instance `x²+1, p=2` on 53/400 draws (13%), the only instance with one
  root.
- Copies. An operand that is the operation's identity or zero makes the
  answer a copy of the question, and the lane block drops those draws with
  `degenerate:` (§8 B-2, B-9): a factor 1:1 in 53.1 (123/400; seed 2,
  `prior=1:1, LR=1:3` → `1:3`), v parallel to u in 54.3 (23/400; the
  projection is v), the unipotent Jordan block `[[1,1],[0,1]]` in 54.2.5
  (16/400; → `1;k`), the zero coordinate vector in 54.5 (6/400), b₁ = 0 in
  54.6 (27/400; y = b), a residue 0 or 1 in 56.4 (36/400) and the polynomial
  0 or 1 in 56.5 (91/400; `a=0x+1, b=2x+3` → `2,3`). Each predicate is tested
  against the copy read from the question's text. The draws that stay and
  still share a number with the question are values a computation reaches,
  not copies: 54.2.2 (1-4 independent eigenvectors against matrix entries
  1-9), 55.5.2, 56.1, 55.4 (a shortest path that is one edge), 56.5 on p = 5
  (x² + 1 is not irreducible there, so a·b = a with b ≠ 1 happens: seed 41,
  `a=2x+1, b=1x+3` → `2,1`), and 56.3: |Z_n/⟨h⟩| = gcd(n, h), which is h when
  h ∣ n (116/400), the theorem's own claim-echo. 56.2 on p = 2 (149/400) lists
  every divisor of m, since every divisor of an odd m is 1 mod 2; the set is
  still computed, but on those draws it is the divisors of the m the question
  writes in |G| = 2^a·m.
- The reused `vector_projection` (`lean_linalg.py`) does not prove the
  instance v = u: the first AFTER run rejected 54.3 seeds 32, 55 and 89
  (`lean_rejected`, "unsolved goals ⊢ ‖!₂[-3, -1]‖ ^ 2 / 10 = 1"): the
  proof leaves the norm unexpanded on that instance. I did not find why.
  Those three draws are parallel draws, so the 54.3 predicate drops them; the
  op itself is not mine to change. Band 32 has no `lean_rejected` row over
  seeds 1-400 (the control run of §N4 in the gate file).
- Trace shape: each op line is one statement form for every draw it selects.
  The proof text of an op is a function of the question's numbers: 53.4 by
  k > n (the support), 54.1 by the rank (each rank its matrix fact), 54.4,
  53.2 and 56.6 by the verdict the numbers decide, 56.5 by whether the
  product's difference from its representative is a multiple of x² + c over
  ℤ (`ring`) or only mod p (`reduce_mod_char`). No proof branch depends on
  anything the question does not write.

## 6. Conventions

- A Python lane prints the answer's value in one form: a tuple `(2, 15)` for
  53.1's odds (the lane reads `2:15` with `read: $0:$1 => ($0, $1)`), a
  lowest-terms rational with ASCII minus for 53.6, the integer for 54.2.2,
  55.4 and 55.5, the label for 54.2.4. Every program variant of a lane prints
  the same text (tested on the first 10 kept draws of each lane).
- 53.6's three programs need nσ² to be a perfect square (the builder draws it
  so); each emitter steps aside otherwise, so no program prints a `sqrt`.
- 54.2.4 prints `defective` for a matrix that is not diagonalizable, the DSL
  label; the question names only "diagonalizable" (§8 B-7).
- 55.5 writes the step set as data, `{1, 2}`, in every program (L97); the
  `itertools.product` program enumerates at most 2^19 sequences, so it applies
  for n ≤ 18 and the draw key picks among the other two above.
- 56.4 and 56.5 hold a residue as a natural number below the modulus,
  `((v : ℕ) : ZMod n)` with `v < n` in the statement: the hole type of a lane
  is fixed, and p varies within the lane. 56.5 writes the question's own
  factors, `0x` and `1x` included (`(1 * Polynomial.X + 0)`), N-45.
- 55.5.2 writes `wording: 0 3 4`: the statement counts step sequences of
  length (R−1) + (C−1) to the far corner, which the question also writes, so
  the grid's sides R, C and the origin (0,0) are restated, not used.
- 53.4 writes `wording: 0` for the 0 of "or 0 outside support".
- 54.4 states every class for both A and −A (`A.PosDef ∧ ¬ (-A).PosSemidef`
  for positive_definite). The four statements then bind A the same way, are
  exclusive by their text, and the label's weight lands inside the
  proposition. A first version stated `A.PosDef` alone: L68 then wanted the
  literal in place for the two definite classes only, and the
  positive-definite weight landed on the `:` after `theorem t`
  (`test_every_weighted_span_lies_in_the_proposition` now guards this).

## 7. Open questions for the maintainer

- Q-1: 53.1 is Python because my measure-theoretic Bayes statement failed at
  `nlinarith` (§2). A per-instance certificate would likely pass the probe.
  Is a proof whose `linear_combination` coefficients are computed from a:b and
  c:d what a strong Mathlib user writes, or is Python the right tool for odds
  arithmetic?
- Q-2: 53.5, 54.2 and 55.5.3 are each one phrase away from a record ("give the
  sample mean" alone, a stated label for both verdicts, "each item at most
  once" or "items may repeat"). Rewrite the questions (repair queue), or keep
  the lanes `none`?
- Q-3: 55.2, 55.3, 55.5.4 and 55.6 wait for a reader of edge sets, strings and
  prose transition rules; W-READ's `eN` reader (2026-10-17) reads expressions
  only and names these runs residue (§4). After an edge-set reader lands,
  55.2 and 55.3 are Lean candidates (`SimpleGraph.Reachable` over `Fin n`, a
  topological order as a `List`), and band 35's Python BFS op
  (`discrete.py` `_bfs_levels`) is the Python fallback.

- Q-4: 55.5 and 54.2 are parent stages that neither SmolLM2 schedule
  trains (the phase-B composition with these rows samples 53.1-53.6 without
  53.5, 54.1-54.6 without 54.2, 55.1, 55.4, 55.5.1, 55.5.2 and 56.1-56.6).
  The 400 admitted 55.5 rows are therefore in the pool and in no bundle. Add
  55.5 to a sibling fragment, or keep it as a pool-only lane? (W-RC50's 51.5
  is the same case.)

## 8. Requirements and defects

These are the question defects of the lanes above, for the repair queue. The
old stages are not edited (R1).

| id | requirement | blocks the tool record? | evidence |
|---|---|---|---|
| B-1 | 53.2 draws events whose sizes cannot exist, \|A\| + \|B\| − \|A∩B\| > \|Ω\|. | Only those draws (`degenerate:`, 91/400, beside the disjoint draws of B-1b) | seed 6: `\|Ω\|=15, \|A\|=9, \|B\|=14, \|A∩B\|=5` → `dependent`; 9 + 14 − 5 = 18 > 15. Every such instance makes "for all A, B" vacuous. |
| B-1b | 53.2's three labels overlap: two disjoint events of positive size are also dependent, and the question gives no precedence. | Only the disjoint draws (`degenerate:`, 133/400 with \|A∩B\| = 0, 63 of them also impossible) | seed 2: `\|Ω\|=6, \|A\|=3, \|B\|=2, \|A∩B\|=0` → `disjoint`; P(A∩B) = 0 ≠ 1/6 = P(A) P(B), so `dependent` is also true. |
| B-2 | 53.1 with a 1:1 factor answers the other factor verbatim. | Only those draws (`degenerate:`, 123/400) | seed 2: `prior=1:1, LR=1:3` → `1:3`; seed 9: `prior=4:5, LR=3:3` → `4:5`. |
| B-3 | 53.5 asks for the mean and a verdict; the answer is the mean alone. | Yes (53.5 `none`) | 400/400 draws; seed 1 `sample=[9,12,12] (n=3), μ₀=1, margin=3` → `11`. |
| B-4 | 54.2 states the diagonalizability verdict only when it is negative, with a label (`blocked`) the question does not use. | Yes (54.2 `none`) | 119/400 `#,#:blocked`, 281/400 `#,#`; seed 1 `A=[[3,−3],[0,3]]` → `3,3:blocked`. |
| B-5 | 55.2, 55.3 (edge sets), 55.5.4 (strings) and 55.6 (prose transitions) write their data where the transcriber reads no structure. A reader gap, not a question defect. | Yes (`none`, reader gap) | 400/400 draws of each. |
| B-6 | 55.5.3 must say whether an item may be taken more than once; its title says "Bounded" on 168/400 draws while the answer reuses items. | Yes (55.5.3 `none`) | the 0/1 optimum differs on 343/400; seed 1 `\{(1,5),(1,8)\}, cap=7` → `56` (0/1: 13). |
| B-7 | 54.2.4's answer label `defective` is not a word of the question ("Decide whether … is diagonalizable"). | No (the label is fixed per verdict) | 183/400 draws answer `defective`. |
| B-8 | 56.5 calls F_p[x]/(x²+1) a "toy field extension" on p = 5, where x² + 1 = (x − 2)(x − 3) and the quotient is not a field. | No (the product is well defined in the ring) | p = 5 on 131/400 draws; seed 7: `F_5[x]/(x²+1), a=1x+3, b=0x+0` → `0,0`. |
| B-9 | An operand that is the identity or zero of the operation makes the answer a copy: 54.3 v ∥ u, 54.2.5 the block `[[1,1],[0,1]]`, 54.5 coords (0,0), 54.6 b₁ = 0, 56.4 a or b ∈ \{0, 1\}, 56.5 a or b ∈ \{0, 1\}. | Only those draws (`degenerate:`) | 23, 16, 6, 27, 36 and 91 of 400 draws; 54.3 seed 32 `u=(−3,−1), v=(−3,−1)` → `−3,−1`; 54.6 seed 10 `L=[[1,0],[−4,1]], b=(0,1)` → `0,1`. |
