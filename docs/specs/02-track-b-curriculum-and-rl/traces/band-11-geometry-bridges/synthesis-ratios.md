# Trace family: geometry.synthesis_strategy, ratio theorems (band 11: Ceva, Menelaus, centroid, section, Ptolemy, medians, mass points, angle bisectors)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-08, W-G11); the `lint_records.py` result is in §11.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-G11 (Spec 03 stage building, T-703). Date: 2026-10-08. Measured at `94d1225` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is a Lean op lane (STYLE v3.0 §8.5) over the band-11 ops of
`ops/lean_geometry.py`: Ceva and Menelaus by side ratios (Mathlib's
`Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line`; Menelaus derived from the
collinearity), the centroid on a median, a section point, Ptolemy, the Apollonius median, mass points
(`Finset.centerMass`) and the internal and external angle bisector theorems. A verdict op states the
claim for both outcomes, so each beside sibling below has a pinning statement for every draw.

**Result.** 57 lanes. 28 `record`, 14 `beside`, 15 `none`. Admission at seeds 1-400 kernel-checks every admitted draw of every record lane on the 3070 (the numbers are in the W-G11 gate file, N4).

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 11.1 | Ceva ratios | `ceva_ratio_11_1` (`CevaRatioGenerator`) | three cevians through one point: BD·CE·AF = DC·EA·FB |
| 11.2 | Menelaus ratios | `menelaus_ratio_11_2` (`MenelausRatioGenerator`) | a transversal: the same product of magnitudes, collinear D, E, F |
| 11.3 | centroid on a median | `centroid_median_ratio_11_3` (`CentroidMedianRatioGenerator`) | AG : GM = 2 : 1 |
| 11.5 | section point | `affine_section_ratio_11_5` (`AffineSectionRatioGenerator`) | P = A + t(B − A) by coordinates |
| 11.8 | Ptolemy | `ptolemy_cyclic_11_8` (`PtolemyCyclicGenerator`) | AB·CD + BC·DA = AC·BD for a cyclic quadrilateral |
| 11.9 | median length | `stewart_median_11_9` (`StewartMedianGenerator`) | the median to the base of an isosceles triangle (Apollonius) |
| 11.10 | mass points | `mass_points_11_10` (`MassPointsGenerator`) | vertex masses, centers of mass on the cevians |
| 11.13 | angle bisector | `angle_bisector_ratio_11_13` (`AngleBisectorRatioGenerator`) | BD : DC = AB : AC, internal and external |

```coverage
module: geometry/synthesis_strategy.py
stages: 11.1 11.2 11.3 11.5 11.8 11.9 11.10 11.13
stage | lane | tool | status | note
11.1 | ceva_area_chain | lean | record | 21 answers, 30 instances, modal 13% over 53 draws; over 512: the statement needs the seven points, the three sidelines and the three lines through P (h1-h7); the proof is Mathlib's Ceva product `Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line` and the clearing of the divisions
11.1 | ceva_check_valid | lean | beside | one label on 56/56 draws (§8 B-1); over 512: the ∃ statement restates the figure, and the concurrent polarity builds the three cevians from masses at the vertices
11.1 | ceva_directed_extension_branch | lean | record | 23 answers, 34 instances, modal 9% over 55 draws; over 512: the statement needs the seven points, the three sidelines and the three lines through P (h1-h7); the proof is Mathlib's Ceva product `Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line` and the clearing of the divisions
11.1 | ceva_missing_ratio | lean | record | 21 answers, 32 instances, modal 11% over 53 draws; over 512: the statement needs the seven points, the three sidelines and the three lines through P (h1-h7); the proof is Mathlib's Ceva product `Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line` and the clearing of the divisions
11.1 | ceva_recover_first_ratio | lean | record | 7 answers, 29 instances, modal 21% over 42 draws; over 512: the statement needs the seven points, the three sidelines and the three lines through P (h1-h7); the proof is Mathlib's Ceva product `Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line` and the clearing of the divisions
11.1 | ceva_reject_product | lean | beside | one label on 47/47 draws (§8 B-1); over 512: the ∃ statement restates the figure, and the concurrent polarity builds the three cevians from masses at the vertices
11.1 | ceva_reject_sideline_precondition | lean | none | a precondition label on 47/47 draws, one instance (§8 B-5)
11.1 | ceva_unit_ratio_boundary | lean | none | constant answer 1 on 47/47 draws; fold into ceva_missing_ratio (§8 B-3)
11.2 | extension_branch | lean | record | 21 answers, 30 instances, modal 13% over 53 draws; over 512: Mathlib has no Menelaus theorem; the proof derives d·e·f = −(1 − d)(1 − e)(1 − f) from the collinearity of D, E, F and the independence of B − A and C − A
11.2 | menelaus_check_valid | lean | beside | one label on 56/56 draws (§8 B-1); over 512: Mathlib has no Menelaus theorem; the proof derives d·e·f = −(1 − d)(1 − e)(1 − f) from the collinearity of D, E, F and the independence of B − A and C − A
11.2 | menelaus_directed_sign_branch | lean | record | `degenerate:` drops 1/55; 23 answers, 33 instances, modal 9% over 54 draws; the dropped draw has no transversal (§8 B-11); over 512: Mathlib has no Menelaus theorem; the proof derives d·e·f = −(1 − d)(1 − e)(1 − f) from the collinearity of D, E, F and the independence of B − A and C − A
11.2 | menelaus_missing_ratio | lean | record | `degenerate:` drops 2/53; 21 answers, 31 instances, modal 12% over 51 draws; the dropped draws have no transversal (§8 B-11); over 512: Mathlib has no Menelaus theorem; the proof derives d·e·f = −(1 − d)(1 − e)(1 − f) from the collinearity of D, E, F and the independence of B − A and C − A
11.2 | menelaus_recover_first_ratio | lean | record | 7 answers, 29 instances, modal 21% over 42 draws; over 512: Mathlib has no Menelaus theorem; the proof derives d·e·f = −(1 − d)(1 − e)(1 − f) from the collinearity of D, E, F and the independence of B − A and C − A
11.2 | menelaus_reject_noncollinear_precondition | lean | none | a precondition label on 47/47 draws, one instance (§8 B-5)
11.2 | menelaus_reject_product | lean | beside | one label on 47/47 draws (§8 B-1); over 512: Mathlib has no Menelaus theorem; the proof derives d·e·f = −(1 − d)(1 − e)(1 − f) from the collinearity of D, E, F and the independence of B − A and C − A
11.2 | menelaus_unit_boundary | lean | none | the premise is unsatisfiable (D, E midpoints, DE ∥ AB, no F), so every value proves; Lean derives False from it (§8 B-4)
11.3 | centroid_from_median | lean | record | 4 answers, 4 instances, modal 28% over 53 draws; small instance pool (§8 B-12)
11.3 | centroid_valid_check | lean | beside | one label on 47/47 draws (§8 B-1)
11.3 | median_from_centroid | lean | record | 11 answers, 11 instances, modal 20% over 56 draws
11.3 | recover_full_median_from_short | lean | record | 6 answers, 6 instances, modal 26% over 47 draws; small instance pool (§8 B-12)
11.3 | recover_short_segment | lean | record | 5 answers, 5 instances, modal 29% over 42 draws; small instance pool (§8 B-12)
11.3 | recover_vertex_segment | lean | record | 6 answers, 6 instances, modal 22% over 55 draws; small instance pool (§8 B-12)
11.3 | reject_off_median_point | lean | none | the question states G is off every median, so the label is fixed by the wording on 47/47 draws (§8 B-6)
11.3 | reject_wrong_ratio_direction | lean | beside | one label on 53/53 draws (§8 B-1)
11.5 | internal_section | lean | record | `degenerate:` drops 1/400; 399 answers, 399 instances, modal 0% over 399 draws; over 512: the proof solves `Wbtw` for the section parameter and reads B off coordinate by coordinate
11.8 | missing_diagonal | lean | record | 4 answers, 4 instances, modal 28% over 53 draws; small instance pool (§8 B-12); BD equals the printed BC on most draws (§8 B-15)
11.8 | recover_other_diagonal | lean | record | 4 answers, 4 instances, modal 31% over 55 draws; small instance pool (§8 B-12)
11.8 | recover_side | lean | record | 4 answers, 4 instances, modal 29% over 42 draws; small instance pool (§8 B-12); CD equals the printed BD on 12/42 draws (§8 B-15)
11.8 | rectangle_diagonal | lean | none | the answer is the stated diagonal AC on 56/56 draws (§8 B-7)
11.8 | reject_missing_cyclic_precondition | lean | none | a precondition label on 47/47 draws (§8 B-5)
11.8 | reject_noncyclic_claim | lean | beside | one label on 53/53 draws (§8 B-1, B-13); over 512: the cyclic polarity builds the quadrilateral on the circle with diameter AC and proves that its diagonals cross
11.8 | square_ptolemy_check | lean | none | a label (valid square Ptolemy case) on 47/47 draws (§8 B-5)
11.8 | validate_ptolemy | lean | beside | one label on 47/47 draws (§8 B-1, B-13)
11.9 | altitude_construction | lean | record | 5 answers, 5 instances, modal 27% over 56 draws; small instance pool (§8 B-12)
11.9 | isosceles_median | lean | record | 5 answers, 5 instances, modal 25% over 53 draws; small instance pool (§8 B-12)
11.9 | midpoint_precondition_branch | lean | none | a precondition label on 47/47 draws (§8 B-5)
11.9 | recover_base | lean | record | 5 answers, 5 instances, modal 30% over 47 draws; small instance pool (§8 B-12)
11.9 | recover_equal_side | lean | record | 5 answers, 5 instances, modal 25% over 55 draws; small instance pool (§8 B-12)
11.9 | reject_impossible_median | lean | beside | one label on 47/47 draws (§8 B-1); over 512: the possible polarity builds the triangle and proves that it is not collinear
11.9 | reject_nonmedian_claim | lean | beside | one label on 53/53 draws (§8 B-1)
11.9 | validate_median_formula | lean | beside | one label on 42/42 draws (§8 B-1)
11.10 | balance_check | lean | record | 5 answers, 5 instances, modal 30% over 47 draws; small instance pool (§8 B-12); over 512: each centre of mass is rewritten as a `lineMap` point (`module`), and A ≠ D comes from the non-collinearity
11.10 | cevian_split | lean | record | 5 answers, 5 instances, modal 25% over 53 draws; small instance pool (§8 B-12); over 512: P is where two cevians meet, so the proof solves for its parameters from the independence of B − A and C − A (Mathlib has no mass-point lemma)
11.10 | equal_mass_boundary | lean | none | a label (centroid median split) on 47/47 draws, one instance (§8 B-5)
11.10 | normalize_masses | lean | record | 5 answers, 14 instances, modal 24% over 42 draws
11.10 | recover_masses | lean | none | every positive multiple of the masses is compatible, so the answer is not pinned (§8 B-8)
11.10 | recover_side_ratio | lean | record | `degenerate:` drops 6/55; 4 answers, 4 instances, modal 29% over 49 draws; the dropped draws have equal masses, so BD/DC = 1 is printed as the masses (the equal_mass_boundary case, §8 B-5); small instance pool (§8 B-12)
11.10 | reject_unbalanced_ratio | lean | none | one label on 47/47 draws; the verdict compares two stated ratios (§8 B-9)
11.10 | reject_zero_mass | lean | none | a validity label on 53/53 draws (§8 B-5)
11.13 | bisector_valid_check | lean | beside | one label on 47/47 draws, no draw is a triangle (§8 B-1, B-2); over 512: Mathlib has no angle-bisector ratio lemma; the proof is two laws of sines and the supplementary angles at D (as 9.9)
11.13 | construct_bisector | lean | none | a construction label on 55/55 draws (§8 B-5)
11.13 | external_bisector_branch | lean | record | `degenerate:` drops 6/47; 5 answers, 5 instances, modal 29% over 41 draws; the dropped draws have AB = AC, no external D (§8 B-10); over 512: the external angle condition becomes an inner-product equation (`Real.arccos_injOn`), solved for the directed ratio; Mathlib has no external bisector lemma
11.13 | recover_side_ratio | lean | record | 6 answers, 6 instances, modal 21% over 42 draws; small instance pool (§8 B-12); over 512: Mathlib has no angle-bisector ratio lemma; the proof is two laws of sines and the supplementary angles at D (as 9.9)
11.13 | recover_total | lean | record | 5 answers, 6 instances, modal 34% over 56 draws; small instance pool (§8 B-12)
11.13 | reject_ratio_mismatch | lean | beside | one label on 53/53 draws, no draw is a triangle (§8 B-1, B-2); over 512: the valid polarity builds the triangle and the bisector point (no Mathlib lemma gives a point with ∠BAD = ∠DAC)
11.13 | reject_zero_side | lean | none | a precondition label on 47/47 draws (§8 B-5)
11.13 | split_side | lean | beside | no draw is a triangle, BC = AB + AC on 53/53 (§8 B-2); over 512: Mathlib has no angle-bisector ratio lemma; the proof is two laws of sines and the supplementary angles at D (as 9.9)
```

## 2. Tool

`lean` for every lane (bands 9-30, STYLE.md §6.1). Points are `EuclideanSpace ℝ (Fin 2)`, written `!₂[x, y]`; complex numbers are `ℂ`, a value `⟨re, im⟩`; matrices are `Matrix (Fin m) (Fin n) ℝ`.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1` (working tree on `94d1225`).

```text
stage 11.1  generator 0 ceva_ratio_11_1  class olympiad_data.generators.geometry.synthesis_strategy.CevaRatioGenerator

===== seed 1  generator 0 ceva_ratio_11_1  lane ceva_reject_product  tokens 148  answer 'reject concurrence'
Three cevians are claimed concurrent with ratios $BD/DC=2/3$, $CE/EA=100/99$, $AF/FB=497/200$. Recover the claim.
<|S|>
<|0|> given: claimed concurrent cevians
<|1|> goal: accept_or_reject
<|2|> use: ceva_precondition
<|3|> $product=(2/3)(100/99)(497/200)$
<|4|> $product=497/297≠1$
<|5|> $concurrence_claim_invalid$
<|6|> $reject$
<|/S|>
<|A|>
reject concurrence
<|/A|>
```

## 4. Instance and IR

- Lengths are `dist`; a ratio p/q in the question is `dist X Y / dist Y Z = p / q`, a directed ratio is a scalar `r` with `Y -ᵥ X = r • (Z -ᵥ Y)`.
- Points are data binders `(A B C … : EuclideanSpace ℝ (Fin 2))`; a figure condition is a hypothesis (`¬ Collinear ℝ {A, B, C}`, `D ∈ line[ℝ, B, C]`, `Wbtw ℝ A G M`, `Cospherical {A, B, C, D}`).
- `answer_type` is an exact rational (`expr`) for a length or ratio, a pair for a coordinate answer, and a label for a verdict.

## 5. Tool records

**11.1 statement.** D, E, F on the sidelines (`line[ℝ, B, C]`, …), the cevians AD, BE, CF through one point P, and the given ratios as `dist B D / dist D C = p / q`. The proof applies `Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line` (BD·CE·AF = DC·EA·FB) and solves for the asked ratio. `u` builds the cevians from masses at the corners of (0,0), (1,0), (0,1). `ceva_verdict` states "there is a triangle whose cevians with these ratios concur" (`concurrent`, the mass witness) or its negation (`reject concurrence`, the product is not 1).

```lane
stage: 11.1
lane: ceva_area_chain
tool: lean
kind: value
type: expr
hole-type: ℝ
op: len(n) == 4 => ceva_af(n1, n2, n3, n4)
op: len(n) == 3 => ceva_af(n1, n2, n3)
op: ceva_af(n1, n2)
```

```record
stage: 11.1
lane: ceva_area_chain
seed: 3
source: sampler
tool: lean
kind: value
tokens: 771
---
Using area ratios from concurrent cevians, $BD/DC=2/3$ and $CE/EA=2/3$. Recover $AF/FB$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F P : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : E ∈ line[ℝ, C, A]) (h4 : F ∈ line[ℝ, A, B]) (h5 : P ∈ line[ℝ, A, D]) (h6 : P ∈ line[ℝ, B, E]) (h7 : P ∈ line[ℝ, C, F]) (h8 : dist B D / dist D C = 2 / 3) (h9 : dist C E / dist E A = 2 / 3) : dist A F / dist F B = 9 / 4 := by
  have h10 := Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line (t := ⟨![A, B, C], affineIndependent_iff_not_collinear_set.2 h1⟩) (p := ![D, E, F]) (p' := P) (fun i : Fin 3 => by fin_cases i <;> assumption) (fun i : Fin 3 => by fin_cases i <;> assumption)
  simp [Fin.prod_univ_three] at h10
  have h11 : dist D C ≠ 0 := fun h12 => by rw [h12, div_zero] at h8; norm_num at h8
  have h13 : dist E A ≠ 0 := fun h14 => by rw [h14, div_zero] at h9; norm_num at h9
  rw [div_eq_iff h11] at h8
  rw [div_eq_iff h13] at h9
  have h15 : dist F B = 4 / 9 * dist A F := by
    have h16 : dist D C * dist E A * (4 / 9 * dist A F - dist F B) = 0 := by
      linear_combination h10 - dist C E * dist A F * h8 - 2 / 3 * dist D C * dist A F * h9
    rcases mul_eq_zero.1 h16 with h17 | h17
    · exact absurd h17 (mul_ne_zero h11 h13)
    · linarith
  have h18 : dist A F ≠ 0 := by
    intro h19
    rw [h19, mul_zero, dist_eq_zero] at h15
    rw [dist_eq_zero] at h19
    subst h19 h15
    exact h1 (by rw [Set.insert_eq_of_mem (Set.mem_insert _ _)]; exact collinear_pair ℝ _ _)
  rw [div_eq_iff (by rw [h15]; exact mul_ne_zero (by norm_num) h18), h15]
  ring
<|/tool|>
<|A|>9/4<|/A|><|endoftext|>
```

```record
stage: 11.1
lane: ceva_area_chain
seed: 154
source: sampler
tool: lean
kind: value
tokens: 819
---
Area ratios along concurrent cevians of triangle $ABC$ give $BD/DC=100/99$ and $CE/EA=100/99$. Find $AF/FB$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F P : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : E ∈ line[ℝ, C, A]) (h4 : F ∈ line[ℝ, A, B]) (h5 : P ∈ line[ℝ, A, D]) (h6 : P ∈ line[ℝ, B, E]) (h7 : P ∈ line[ℝ, C, F]) (h8 : dist B D / dist D C = 100 / 99) (h9 : dist C E / dist E A = 100 / 99) : dist A F / dist F B = 9801 / 10000 := by
  have h10 := Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line (t := ⟨![A, B, C], affineIndependent_iff_not_collinear_set.2 h1⟩) (p := ![D, E, F]) (p' := P) (fun i : Fin 3 => by fin_cases i <;> assumption) (fun i : Fin 3 => by fin_cases i <;> assumption)
  simp [Fin.prod_univ_three] at h10
  have h11 : dist D C ≠ 0 := fun h12 => by rw [h12, div_zero] at h8; norm_num at h8
  have h13 : dist E A ≠ 0 := fun h14 => by rw [h14, div_zero] at h9; norm_num at h9
  rw [div_eq_iff h11] at h8
  rw [div_eq_iff h13] at h9
  have h15 : dist F B = 10000 / 9801 * dist A F := by
    have h16 : dist D C * dist E A * (10000 / 9801 * dist A F - dist F B) = 0 := by
      linear_combination h10 - dist C E * dist A F * h8 - 100 / 99 * dist D C * dist A F * h9
    rcases mul_eq_zero.1 h16 with h17 | h17
    · exact absurd h17 (mul_ne_zero h11 h13)
    · linarith
  have h18 : dist A F ≠ 0 := by
    intro h19
    rw [h19, mul_zero, dist_eq_zero] at h15
    rw [dist_eq_zero] at h19
    subst h19 h15
    exact h1 (by rw [Set.insert_eq_of_mem (Set.mem_insert _ _)]; exact collinear_pair ℝ _ _)
  rw [div_eq_iff (by rw [h15]; exact mul_ne_zero (by norm_num) h18), h15]
  ring
<|/tool|>
<|A|>9,801/10,000<|/A|><|endoftext|>
```

```lane
stage: 11.1
lane: ceva_directed_extension_branch
tool: lean
kind: value
type: expr
hole-type: ℝ
op: len(n) == 4 => ceva_af(n1, n2, n3, n4)
op: len(n) == 3 => ceva_af(n1, n2, n3)
op: ceva_af(n1, n2)
```

```record
stage: 11.1
lane: ceva_directed_extension_branch
seed: 7
source: sampler
tool: lean
kind: value
tokens: 763
---
One cevian of a concurrent triple meets an extension of its sideline; $BD/DC=2$ and $CE/EA=3/2$. Calculate $AF/FB$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F P : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : E ∈ line[ℝ, C, A]) (h4 : F ∈ line[ℝ, A, B]) (h5 : P ∈ line[ℝ, A, D]) (h6 : P ∈ line[ℝ, B, E]) (h7 : P ∈ line[ℝ, C, F]) (h8 : dist B D / dist D C = 2) (h9 : dist C E / dist E A = 3 / 2) : dist A F / dist F B = 1 / 3 := by
  have h10 := Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line (t := ⟨![A, B, C], affineIndependent_iff_not_collinear_set.2 h1⟩) (p := ![D, E, F]) (p' := P) (fun i : Fin 3 => by fin_cases i <;> assumption) (fun i : Fin 3 => by fin_cases i <;> assumption)
  simp [Fin.prod_univ_three] at h10
  have h11 : dist D C ≠ 0 := fun h12 => by rw [h12, div_zero] at h8; norm_num at h8
  have h13 : dist E A ≠ 0 := fun h14 => by rw [h14, div_zero] at h9; norm_num at h9
  rw [div_eq_iff h11] at h8
  rw [div_eq_iff h13] at h9
  have h15 : dist F B = 3 * dist A F := by
    have h16 : dist D C * dist E A * (3 * dist A F - dist F B) = 0 := by
      linear_combination h10 - dist C E * dist A F * h8 - 2 * dist D C * dist A F * h9
    rcases mul_eq_zero.1 h16 with h17 | h17
    · exact absurd h17 (mul_ne_zero h11 h13)
    · linarith
  have h18 : dist A F ≠ 0 := by
    intro h19
    rw [h19, mul_zero, dist_eq_zero] at h15
    rw [dist_eq_zero] at h19
    subst h19 h15
    exact h1 (by rw [Set.insert_eq_of_mem (Set.mem_insert _ _)]; exact collinear_pair ℝ _ _)
  rw [div_eq_iff (by rw [h15]; exact mul_ne_zero (by norm_num) h18), h15]
  ring
<|/tool|>
<|A|>1/3<|/A|><|endoftext|>
```

```record
stage: 11.1
lane: ceva_directed_extension_branch
seed: 135
source: sampler
tool: lean
kind: value
tokens: 822
---
One cevian of a concurrent triple meets an extension of its sideline; $BD/DC=99/100$ and $CE/EA=99/100$. Find $AF/FB$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F P : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : E ∈ line[ℝ, C, A]) (h4 : F ∈ line[ℝ, A, B]) (h5 : P ∈ line[ℝ, A, D]) (h6 : P ∈ line[ℝ, B, E]) (h7 : P ∈ line[ℝ, C, F]) (h8 : dist B D / dist D C = 99 / 100) (h9 : dist C E / dist E A = 99 / 100) : dist A F / dist F B = 10000 / 9801 := by
  have h10 := Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line (t := ⟨![A, B, C], affineIndependent_iff_not_collinear_set.2 h1⟩) (p := ![D, E, F]) (p' := P) (fun i : Fin 3 => by fin_cases i <;> assumption) (fun i : Fin 3 => by fin_cases i <;> assumption)
  simp [Fin.prod_univ_three] at h10
  have h11 : dist D C ≠ 0 := fun h12 => by rw [h12, div_zero] at h8; norm_num at h8
  have h13 : dist E A ≠ 0 := fun h14 => by rw [h14, div_zero] at h9; norm_num at h9
  rw [div_eq_iff h11] at h8
  rw [div_eq_iff h13] at h9
  have h15 : dist F B = 9801 / 10000 * dist A F := by
    have h16 : dist D C * dist E A * (9801 / 10000 * dist A F - dist F B) = 0 := by
      linear_combination h10 - dist C E * dist A F * h8 - 99 / 100 * dist D C * dist A F * h9
    rcases mul_eq_zero.1 h16 with h17 | h17
    · exact absurd h17 (mul_ne_zero h11 h13)
    · linarith
  have h18 : dist A F ≠ 0 := by
    intro h19
    rw [h19, mul_zero, dist_eq_zero] at h15
    rw [dist_eq_zero] at h19
    subst h19 h15
    exact h1 (by rw [Set.insert_eq_of_mem (Set.mem_insert _ _)]; exact collinear_pair ℝ _ _)
  rw [div_eq_iff (by rw [h15]; exact mul_ne_zero (by norm_num) h18), h15]
  ring
<|/tool|>
<|A|>10,000/9,801<|/A|><|endoftext|>
```

```lane
stage: 11.1
lane: ceva_missing_ratio
tool: lean
kind: value
type: expr
hole-type: ℝ
op: len(n) == 4 => ceva_af(n1, n2, n3, n4)
op: len(n) == 3 => ceva_af(n1, n2, n3)
op: ceva_af(n1, n2)
```

```record
stage: 11.1
lane: ceva_missing_ratio
seed: 2
source: sampler
tool: lean
kind: value
tokens: 749
---
For triangle $ABC$, three cevians concur. If $BD/DC=1$ and $CE/EA=1$, give $AF/FB$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F P : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : E ∈ line[ℝ, C, A]) (h4 : F ∈ line[ℝ, A, B]) (h5 : P ∈ line[ℝ, A, D]) (h6 : P ∈ line[ℝ, B, E]) (h7 : P ∈ line[ℝ, C, F]) (h8 : dist B D / dist D C = 1) (h9 : dist C E / dist E A = 1) : dist A F / dist F B = 1 := by
  have h10 := Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line (t := ⟨![A, B, C], affineIndependent_iff_not_collinear_set.2 h1⟩) (p := ![D, E, F]) (p' := P) (fun i : Fin 3 => by fin_cases i <;> assumption) (fun i : Fin 3 => by fin_cases i <;> assumption)
  simp [Fin.prod_univ_three] at h10
  have h11 : dist D C ≠ 0 := fun h12 => by rw [h12, div_zero] at h8; norm_num at h8
  have h13 : dist E A ≠ 0 := fun h14 => by rw [h14, div_zero] at h9; norm_num at h9
  rw [div_eq_iff h11] at h8
  rw [div_eq_iff h13] at h9
  have h15 : dist F B = 1 * dist A F := by
    have h16 : dist D C * dist E A * (1 * dist A F - dist F B) = 0 := by
      linear_combination h10 - dist C E * dist A F * h8 - 1 * dist D C * dist A F * h9
    rcases mul_eq_zero.1 h16 with h17 | h17
    · exact absurd h17 (mul_ne_zero h11 h13)
    · linarith
  have h18 : dist A F ≠ 0 := by
    intro h19
    rw [h19, mul_zero, dist_eq_zero] at h15
    rw [dist_eq_zero] at h19
    subst h19 h15
    exact h1 (by rw [Set.insert_eq_of_mem (Set.mem_insert _ _)]; exact collinear_pair ℝ _ _)
  rw [div_eq_iff (by rw [h15]; exact mul_ne_zero (by norm_num) h18), h15]
  ring
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 11.1
lane: ceva_missing_ratio
seed: 162
source: sampler
tool: lean
kind: value
tokens: 818
---
In triangle $ABC$, cevians are concurrent. If $BD/DC=99/100$ and $CE/EA=99/100$, calculate $AF/FB$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F P : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : E ∈ line[ℝ, C, A]) (h4 : F ∈ line[ℝ, A, B]) (h5 : P ∈ line[ℝ, A, D]) (h6 : P ∈ line[ℝ, B, E]) (h7 : P ∈ line[ℝ, C, F]) (h8 : dist B D / dist D C = 99 / 100) (h9 : dist C E / dist E A = 99 / 100) : dist A F / dist F B = 10000 / 9801 := by
  have h10 := Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line (t := ⟨![A, B, C], affineIndependent_iff_not_collinear_set.2 h1⟩) (p := ![D, E, F]) (p' := P) (fun i : Fin 3 => by fin_cases i <;> assumption) (fun i : Fin 3 => by fin_cases i <;> assumption)
  simp [Fin.prod_univ_three] at h10
  have h11 : dist D C ≠ 0 := fun h12 => by rw [h12, div_zero] at h8; norm_num at h8
  have h13 : dist E A ≠ 0 := fun h14 => by rw [h14, div_zero] at h9; norm_num at h9
  rw [div_eq_iff h11] at h8
  rw [div_eq_iff h13] at h9
  have h15 : dist F B = 9801 / 10000 * dist A F := by
    have h16 : dist D C * dist E A * (9801 / 10000 * dist A F - dist F B) = 0 := by
      linear_combination h10 - dist C E * dist A F * h8 - 99 / 100 * dist D C * dist A F * h9
    rcases mul_eq_zero.1 h16 with h17 | h17
    · exact absurd h17 (mul_ne_zero h11 h13)
    · linarith
  have h18 : dist A F ≠ 0 := by
    intro h19
    rw [h19, mul_zero, dist_eq_zero] at h15
    rw [dist_eq_zero] at h19
    subst h19 h15
    exact h1 (by rw [Set.insert_eq_of_mem (Set.mem_insert _ _)]; exact collinear_pair ℝ _ _)
  rw [div_eq_iff (by rw [h15]; exact mul_ne_zero (by norm_num) h18), h15]
  ring
<|/tool|>
<|A|>10,000/9,801<|/A|><|endoftext|>
```

```lane
stage: 11.1
lane: ceva_recover_first_ratio
tool: lean
kind: value
type: expr
hole-type: ℝ
op: len(n) == 4 => ceva_bd(n1, n2, n3, n4)
op: len(n) == 3 => ceva_bd(n1, n2, n3)
op: ceva_bd(n1, n2)
```

```record
stage: 11.1
lane: ceva_recover_first_ratio
seed: 5
source: sampler
tool: lean
kind: value
tokens: 781
---
Concurrent cevians of triangle $ABC$ satisfy $CE/EA=1/2$ and $AF/FB=200/99$. Recover $BD/DC$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F P : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : E ∈ line[ℝ, C, A]) (h4 : F ∈ line[ℝ, A, B]) (h5 : P ∈ line[ℝ, A, D]) (h6 : P ∈ line[ℝ, B, E]) (h7 : P ∈ line[ℝ, C, F]) (h8 : dist C E / dist E A = 1 / 2) (h9 : dist A F / dist F B = 200 / 99) : dist B D / dist D C = 99 / 100 := by
  have h10 := Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line (t := ⟨![A, B, C], affineIndependent_iff_not_collinear_set.2 h1⟩) (p := ![D, E, F]) (p' := P) (fun i : Fin 3 => by fin_cases i <;> assumption) (fun i : Fin 3 => by fin_cases i <;> assumption)
  simp [Fin.prod_univ_three] at h10
  have h11 : dist E A ≠ 0 := fun h12 => by rw [h12, div_zero] at h8; norm_num at h8
  have h13 : dist F B ≠ 0 := fun h14 => by rw [h14, div_zero] at h9; norm_num at h9
  rw [div_eq_iff h11] at h8
  rw [div_eq_iff h13] at h9
  have h15 : dist D C = 100 / 99 * dist B D := by
    have h16 : dist E A * dist F B * (100 / 99 * dist B D - dist D C) = 0 := by
      linear_combination h10 - dist A F * dist B D * h8 - 1 / 2 * dist E A * dist B D * h9
    rcases mul_eq_zero.1 h16 with h17 | h17
    · exact absurd h17 (mul_ne_zero h11 h13)
    · linarith
  have h18 : dist B D ≠ 0 := by
    intro h19
    rw [h19, mul_zero, dist_eq_zero] at h15
    rw [dist_eq_zero] at h19
    subst h19 h15
    exact h1 (by rw [Set.pair_eq_singleton]; exact collinear_pair ℝ _ _)
  rw [div_eq_iff (by rw [h15]; exact mul_ne_zero (by norm_num) h18), h15]
  ring
<|/tool|>
<|A|>99/100<|/A|><|endoftext|>
```

```record
stage: 11.1
lane: ceva_recover_first_ratio
seed: 386
source: sampler
tool: lean
kind: value
tokens: 783
---
Concurrent cevians of triangle $ABC$ satisfy $CE/EA=3/2$ and $AF/FB=200/297$. Solve for $BD/DC$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F P : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : E ∈ line[ℝ, C, A]) (h4 : F ∈ line[ℝ, A, B]) (h5 : P ∈ line[ℝ, A, D]) (h6 : P ∈ line[ℝ, B, E]) (h7 : P ∈ line[ℝ, C, F]) (h8 : dist C E / dist E A = 3 / 2) (h9 : dist A F / dist F B = 200 / 297) : dist B D / dist D C = 99 / 100 := by
  have h10 := Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line (t := ⟨![A, B, C], affineIndependent_iff_not_collinear_set.2 h1⟩) (p := ![D, E, F]) (p' := P) (fun i : Fin 3 => by fin_cases i <;> assumption) (fun i : Fin 3 => by fin_cases i <;> assumption)
  simp [Fin.prod_univ_three] at h10
  have h11 : dist E A ≠ 0 := fun h12 => by rw [h12, div_zero] at h8; norm_num at h8
  have h13 : dist F B ≠ 0 := fun h14 => by rw [h14, div_zero] at h9; norm_num at h9
  rw [div_eq_iff h11] at h8
  rw [div_eq_iff h13] at h9
  have h15 : dist D C = 100 / 99 * dist B D := by
    have h16 : dist E A * dist F B * (100 / 99 * dist B D - dist D C) = 0 := by
      linear_combination h10 - dist A F * dist B D * h8 - 3 / 2 * dist E A * dist B D * h9
    rcases mul_eq_zero.1 h16 with h17 | h17
    · exact absurd h17 (mul_ne_zero h11 h13)
    · linarith
  have h18 : dist B D ≠ 0 := by
    intro h19
    rw [h19, mul_zero, dist_eq_zero] at h15
    rw [dist_eq_zero] at h19
    subst h19 h15
    exact h1 (by rw [Set.pair_eq_singleton]; exact collinear_pair ℝ _ _)
  rw [div_eq_iff (by rw [h15]; exact mul_ne_zero (by norm_num) h18), h15]
  ring
<|/tool|>
<|A|>99/100<|/A|><|endoftext|>
```

```lane
stage: 11.1
lane: ceva_check_valid
tool: lean
kind: verdict
type: concurrent => label
type: reject concurrence => label
op: len(n) == 6 => ceva_verdict(n1, n2, n3, n4, n5, n6)
op: len(n) == 5 => ceva_verdict(n1, n2, n3, n4, n5)
op: len(n) == 4 => ceva_verdict(n1, n2, n3, n4)
op: ceva_verdict(n1, n2, n3)
```

```record
stage: 11.1
lane: ceva_check_valid
seed: 74
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a reject; AF/FB=2 is changed to 3
tokens: 734
---
In $\triangle ABC$, the cevian side ratios are $BD/DC=1/2$, $CE/EA=1$, and $AF/FB=3$. Recover whether the three cevians concur.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ A B C D E F P : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ D ∈ line[ℝ, B, C] ∧ E ∈ line[ℝ, C, A] ∧ F ∈ line[ℝ, A, B] ∧ P ∈ line[ℝ, A, D] ∧ P ∈ line[ℝ, B, E] ∧ P ∈ line[ℝ, C, F] ∧ dist B D / dist D C = 1 / 2 ∧ dist C E / dist E A = 1 ∧ dist A F / dist F B = 3 := by
  rintro ⟨A, B, C, D, E, F, P, h1, h2, h3, h4, h5, h6, h7, h8, h9, h10⟩
  have h11 := Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line (t := ⟨![A, B, C], affineIndependent_iff_not_collinear_set.2 h1⟩) (p := ![D, E, F]) (p' := P) (fun i : Fin 3 => by fin_cases i <;> assumption) (fun i : Fin 3 => by fin_cases i <;> assumption)
  simp [Fin.prod_univ_three] at h11
  have h12 : dist D C ≠ 0 := fun h13 => by rw [h13, div_zero] at h8; norm_num at h8
  have h14 : dist E A ≠ 0 := fun h15 => by rw [h15, div_zero] at h9; norm_num at h9
  have h16 : dist F B ≠ 0 := fun h17 => by rw [h17, div_zero] at h10; norm_num at h10
  rw [div_eq_iff h12] at h8
  rw [div_eq_iff h14] at h9
  rw [div_eq_iff h16] at h10
  have h18 : dist D C * dist E A * dist F B * ((1 / 2) * 1 * 3 - 1) = 0 := by
    linear_combination h11 - dist C E * dist A F * h8 - (1 / 2) * dist D C * dist A F * h9 - (1 / 2) * 1 * dist D C * dist E A * h10
  exact mul_ne_zero (mul_ne_zero (mul_ne_zero h12 h14) h16) (by norm_num) h18
<|/tool|>
<|A|>reject concurrence<|/A|><|endoftext|>
```

```lane
stage: 11.1
lane: ceva_reject_product
tool: lean
kind: verdict
type: concurrent => label
type: reject concurrence => label
op: len(n) == 6 => ceva_verdict(n1, n2, n3, n4, n5, n6)
op: len(n) == 5 => ceva_verdict(n1, n2, n3, n4, n5)
op: len(n) == 4 => ceva_verdict(n1, n2, n3, n4)
op: ceva_verdict(n1, n2, n3)
```

```record
stage: 11.1
lane: ceva_reject_product
seed: 22
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a concurrent triple; AF/FB=3/2 is changed to 1/2
tokens: 2078
---
A triple of cevians with $BD/DC=2$, $CE/EA=1$, $AF/FB=1/2$ is asserted concurrent. Obtain the assertion.
<|tool|>lean
import Mathlib
theorem t : ∃ A B C D E F P : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ D ∈ line[ℝ, B, C] ∧ E ∈ line[ℝ, C, A] ∧ F ∈ line[ℝ, A, B] ∧ P ∈ line[ℝ, A, D] ∧ P ∈ line[ℝ, B, E] ∧ P ∈ line[ℝ, C, F] ∧ dist B D / dist D C = 2 ∧ dist C E / dist E A = 1 ∧ dist A F / dist F B = 1 / 2 := by
  have k1 : ¬ Collinear ℝ {(!₂[0, 0] : EuclideanSpace ℝ (Fin 2)), !₂[1, 0], !₂[0, 1]} := by
    intro k20
    obtain ⟨v, k21⟩ := (collinear_iff_of_mem (p₀ := (!₂[0, 0] : EuclideanSpace ℝ (Fin 2))) (by simp)).1 k20
    obtain ⟨m, k22⟩ := k21 !₂[1, 0] (by simp)
    obtain ⟨n, k23⟩ := k21 !₂[0, 1] (by simp)
    have k24 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) k22
    have k25 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) k22
    have k26 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) k23
    simp at k24 k25 k26
    rcases k25 with k27 | k27 <;> simp [k27] at k24 k26
  have k2 : dist (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 1] ≠ 0 := dist_ne_zero.2 fun h0 => by have k21 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) h0; norm_num at k21
  have k3 : dist (!₂[0, 1] : EuclideanSpace ℝ (Fin 2)) !₂[0, 0] ≠ 0 := dist_ne_zero.2 fun h0 => by have k21 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) h0; norm_num at k21
  have k4 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[1, 0] ≠ 0 := dist_ne_zero.2 fun h0 => by have k21 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) h0; norm_num at k21
  have k5 : (AffineMap.lineMap (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 1] (2 / 3 : ℝ)) ∈ line[ℝ, !₂[1, 0], !₂[0, 1]] := AffineMap.lineMap_mem_affineSpan_pair _ _ _
  have k6 : (AffineMap.lineMap (!₂[0, 1] : EuclideanSpace ℝ (Fin 2)) !₂[0, 0] (1 / 2 : ℝ)) ∈ line[ℝ, !₂[0, 1], !₂[0, 0]] := AffineMap.lineMap_mem_affineSpan_pair _ _ _
  have k7 : (AffineMap.lineMap (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[1, 0] (1 / 3 : ℝ)) ∈ line[ℝ, !₂[0, 0], !₂[1, 0]] := AffineMap.lineMap_mem_affineSpan_pair _ _ _
  have k8 : (!₂[1 / 5, 2 / 5] : EuclideanSpace ℝ (Fin 2)) ∈ line[ℝ, !₂[0, 0], (AffineMap.lineMap (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 1] (2 / 3 : ℝ))] := mem_affineSpan_pair_iff_exists_lineMap_eq.2 ⟨3 / 5, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩
  have k9 : (!₂[1 / 5, 2 / 5] : EuclideanSpace ℝ (Fin 2)) ∈ line[ℝ, !₂[1, 0], (AffineMap.lineMap (!₂[0, 1] : EuclideanSpace ℝ (Fin 2)) !₂[0, 0] (1 / 2 : ℝ))] := mem_affineSpan_pair_iff_exists_lineMap_eq.2 ⟨4 / 5, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩
  have k10 : (!₂[1 / 5, 2 / 5] : EuclideanSpace ℝ (Fin 2)) ∈ line[ℝ, !₂[0, 1], (AffineMap.lineMap (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[1, 0] (1 / 3 : ℝ))] := mem_affineSpan_pair_iff_exists_lineMap_eq.2 ⟨3 / 5, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩
  have k31 : dist (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)) (AffineMap.lineMap (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 1] (2 / 3 : ℝ)) / dist (AffineMap.lineMap (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 1] (2 / 3 : ℝ)) !₂[0, 1] = 2 := by rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ k2]; norm_num [Real.norm_eq_abs]
  have k32 : dist (!₂[0, 1] : EuclideanSpace ℝ (Fin 2)) (AffineMap.lineMap (!₂[0, 1] : EuclideanSpace ℝ (Fin 2)) !₂[0, 0] (1 / 2 : ℝ)) / dist (AffineMap.lineMap (!₂[0, 1] : EuclideanSpace ℝ (Fin 2)) !₂[0, 0] (1 / 2 : ℝ)) !₂[0, 0] = 1 := by rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ k3]; norm_num [Real.norm_eq_abs]
  have k33 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) (AffineMap.lineMap (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[1, 0] (1 / 3 : ℝ)) / dist (AffineMap.lineMap (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[1, 0] (1 / 3 : ℝ)) !₂[1, 0] = 1 / 2 := by rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ k4]; norm_num [Real.norm_eq_abs]
  exact ⟨_, _, _, _, _, _, _, k1, k5, k6, k7, k8, k9, k10, k31, k32, k33⟩
<|/tool|>
<|A|>concurrent<|/A|><|endoftext|>
```

**11.2 statement.** D, E, F on the sidelines and `Collinear ℝ {D, E, F}`, the ratios as distances. Mathlib has no Menelaus: the proof writes D, E, F as `lineMap` points, derives d·e·f = −(1 − d)(1 − e)(1 − f) from the collinearity and the independence of B − A, C − A, and takes absolute values. `menelaus_verdict` states that some transversal has these ratio magnitudes (`collinear`) or that none has (`reject collinearity`); it refuses BD/DC = CE/EA = AF/FB = 1, where no transversal exists.

```lane
stage: 11.2
lane: extension_branch
tool: lean
kind: value
type: expr
hole-type: ℝ
op: len(n) == 4 => menelaus_af(n1, n2, n3, n4)
op: len(n) == 3 => menelaus_af(n1, n2, n3)
op: menelaus_af(n1, n2)
```

```record
stage: 11.2
lane: extension_branch
seed: 3
source: sampler
tool: lean
kind: value
tokens: 1663
---
A line crosses two sides of $ABC$ and the extension of the third. If $BD/DC=2/3$ and $CE/EA=2/3$, recover $AF/FB$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : E ∈ line[ℝ, C, A]) (h4 : F ∈ line[ℝ, A, B]) (h5 : Collinear ℝ {D, E, F}) (h6 : dist B D / dist D C = 2 / 3) (h7 : dist C E / dist E A = 2 / 3) : dist A F / dist F B = 9 / 4 := by
  obtain ⟨d, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h2
  obtain ⟨e, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h3
  obtain ⟨f, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h4
  obtain ⟨v, h8⟩ := (collinear_iff_of_mem (p₀ := AffineMap.lineMap B C d) (by simp)).1 h5
  obtain ⟨r, h9⟩ := h8 (AffineMap.lineMap C A e) (by simp)
  obtain ⟨s, h10⟩ := h8 (AffineMap.lineMap A B f) (by simp)
  rw [← affineIndependent_iff_not_collinear_set, affineIndependent_iff_linearIndependent_vsub ℝ _ (0 : Fin 3), ← linearIndependent_equiv (finSuccAboveEquiv (0 : Fin 3))] at h1
  have h11 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A] := by
    convert! h1
    ext i
    fin_cases i <;> rfl
  rw [LinearIndependent.pair_iff] at h11
  simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add] at h9 h10 h11
  have h12 := h11 (-s * (1 - d) - r * (f - 1 + d)) (s * (1 - e - d) + r * d) (by linear_combination (norm := module) s • h9 - r • h10)
  have h13 : d * e * f = -((1 - d) * (1 - e) * (1 - f)) := by
    by_cases h14 : r = 0 ∧ s = 0
    · obtain ⟨rfl, rfl⟩ := h14
      have h15 := h11 (-(1 - d)) (1 - e - d) (by linear_combination (norm := module) h9)
      have h16 := h11 (f - 1 + d) (-d) (by linear_combination (norm := module) h10)
      linarith [h15.1, h16.2]
    · rcases not_and_or.1 h14 with h14 | h14
      · exact mul_left_cancel₀ h14 (by linear_combination (1 - e - d) * h12.1 + (1 - d) * h12.2)
      · exact mul_left_cancel₀ h14 (by linear_combination -d * h12.1 - (f - 1 + d) * h12.2)
  have h17 : dist B C ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 1 (-1) (by rw [h18]; module); norm_num at h19
  have h20 : dist C A ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 0 1 (by rw [h18]; module); norm_num at h19
  have h21 : dist A B ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 1 0 (by rw [h18]; module); norm_num at h19
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h17, Real.norm_eq_abs, Real.norm_eq_abs] at h6
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h20, Real.norm_eq_abs, Real.norm_eq_abs] at h7
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h21, Real.norm_eq_abs, Real.norm_eq_abs]
  have h22 : |d| * |e| * |f| = |1 - d| * |1 - e| * |1 - f| := by simpa only [abs_mul, abs_neg] using congrArg abs h13
  have h23 : |1 - d| ≠ 0 := fun h24 => by rw [h24, div_zero] at h6; norm_num at h6
  have h25 : |1 - e| ≠ 0 := fun h26 => by rw [h26, div_zero] at h7; norm_num at h7
  rw [div_eq_iff h23] at h6
  rw [div_eq_iff h25] at h7
  have h27 : |1 - f| = 4 / 9 * |f| := by
    have h28 : |1 - d| * |1 - e| * (4 / 9 * |f| - |1 - f|) = 0 := by
      linear_combination h22 - |e| * |f| * h6 - 2 / 3 * |1 - d| * |f| * h7
    rcases mul_eq_zero.1 h28 with h29 | h29
    · exact absurd h29 (mul_ne_zero h23 h25)
    · linarith
  have h30 : |f| ≠ 0 := fun h31 => by rw [h31, mul_zero, abs_eq_zero] at h27; rw [abs_eq_zero] at h31; linarith
  rw [div_eq_iff (by rw [h27]; exact mul_ne_zero (by norm_num) h30), h27]
  ring
<|/tool|>
<|A|>9/4<|/A|><|endoftext|>
```

```record
stage: 11.2
lane: extension_branch
seed: 273
source: sampler
tool: lean
kind: value
tokens: 1716
---
One side of triangle $ABC$ is extended to meet a transversal that also crosses the other two sides, with $BD/DC=99/100$ and $CE/EA=99/100$. Solve for $AF/FB$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : E ∈ line[ℝ, C, A]) (h4 : F ∈ line[ℝ, A, B]) (h5 : Collinear ℝ {D, E, F}) (h6 : dist B D / dist D C = 99 / 100) (h7 : dist C E / dist E A = 99 / 100) : dist A F / dist F B = 10000 / 9801 := by
  obtain ⟨d, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h2
  obtain ⟨e, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h3
  obtain ⟨f, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h4
  obtain ⟨v, h8⟩ := (collinear_iff_of_mem (p₀ := AffineMap.lineMap B C d) (by simp)).1 h5
  obtain ⟨r, h9⟩ := h8 (AffineMap.lineMap C A e) (by simp)
  obtain ⟨s, h10⟩ := h8 (AffineMap.lineMap A B f) (by simp)
  rw [← affineIndependent_iff_not_collinear_set, affineIndependent_iff_linearIndependent_vsub ℝ _ (0 : Fin 3), ← linearIndependent_equiv (finSuccAboveEquiv (0 : Fin 3))] at h1
  have h11 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A] := by
    convert! h1
    ext i
    fin_cases i <;> rfl
  rw [LinearIndependent.pair_iff] at h11
  simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add] at h9 h10 h11
  have h12 := h11 (-s * (1 - d) - r * (f - 1 + d)) (s * (1 - e - d) + r * d) (by linear_combination (norm := module) s • h9 - r • h10)
  have h13 : d * e * f = -((1 - d) * (1 - e) * (1 - f)) := by
    by_cases h14 : r = 0 ∧ s = 0
    · obtain ⟨rfl, rfl⟩ := h14
      have h15 := h11 (-(1 - d)) (1 - e - d) (by linear_combination (norm := module) h9)
      have h16 := h11 (f - 1 + d) (-d) (by linear_combination (norm := module) h10)
      linarith [h15.1, h16.2]
    · rcases not_and_or.1 h14 with h14 | h14
      · exact mul_left_cancel₀ h14 (by linear_combination (1 - e - d) * h12.1 + (1 - d) * h12.2)
      · exact mul_left_cancel₀ h14 (by linear_combination -d * h12.1 - (f - 1 + d) * h12.2)
  have h17 : dist B C ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 1 (-1) (by rw [h18]; module); norm_num at h19
  have h20 : dist C A ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 0 1 (by rw [h18]; module); norm_num at h19
  have h21 : dist A B ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 1 0 (by rw [h18]; module); norm_num at h19
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h17, Real.norm_eq_abs, Real.norm_eq_abs] at h6
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h20, Real.norm_eq_abs, Real.norm_eq_abs] at h7
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h21, Real.norm_eq_abs, Real.norm_eq_abs]
  have h22 : |d| * |e| * |f| = |1 - d| * |1 - e| * |1 - f| := by simpa only [abs_mul, abs_neg] using congrArg abs h13
  have h23 : |1 - d| ≠ 0 := fun h24 => by rw [h24, div_zero] at h6; norm_num at h6
  have h25 : |1 - e| ≠ 0 := fun h26 => by rw [h26, div_zero] at h7; norm_num at h7
  rw [div_eq_iff h23] at h6
  rw [div_eq_iff h25] at h7
  have h27 : |1 - f| = 9801 / 10000 * |f| := by
    have h28 : |1 - d| * |1 - e| * (9801 / 10000 * |f| - |1 - f|) = 0 := by
      linear_combination h22 - |e| * |f| * h6 - 99 / 100 * |1 - d| * |f| * h7
    rcases mul_eq_zero.1 h28 with h29 | h29
    · exact absurd h29 (mul_ne_zero h23 h25)
    · linarith
  have h30 : |f| ≠ 0 := fun h31 => by rw [h31, mul_zero, abs_eq_zero] at h27; rw [abs_eq_zero] at h31; linarith
  rw [div_eq_iff (by rw [h27]; exact mul_ne_zero (by norm_num) h30), h27]
  ring
<|/tool|>
<|A|>10,000/9,801<|/A|><|endoftext|>
```

```lane
stage: 11.2
lane: menelaus_directed_sign_branch
tool: lean
kind: value
type: expr
hole-type: ℝ
op: len(n) == 4 => menelaus_af(n1, n2, n3, n4)
op: len(n) == 3 => menelaus_af(n1, n2, n3)
op: menelaus_af(n1, n2)
degenerate: len(n) == 2 and n[0] == 1 and n[1] == 1
```

```record
stage: 11.2
lane: menelaus_directed_sign_branch
seed: 7
source: sampler
tool: lean
kind: value
tokens: 1653
---
A Menelaus line crosses one sideline extension, so its ratios carry sign. With $BD/DC=2$ and $CE/EA=3/2$, calculate $AF/FB$ in magnitude.
<|tool|>lean
import Mathlib
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : E ∈ line[ℝ, C, A]) (h4 : F ∈ line[ℝ, A, B]) (h5 : Collinear ℝ {D, E, F}) (h6 : dist B D / dist D C = 2) (h7 : dist C E / dist E A = 3 / 2) : dist A F / dist F B = 1 / 3 := by
  obtain ⟨d, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h2
  obtain ⟨e, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h3
  obtain ⟨f, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h4
  obtain ⟨v, h8⟩ := (collinear_iff_of_mem (p₀ := AffineMap.lineMap B C d) (by simp)).1 h5
  obtain ⟨r, h9⟩ := h8 (AffineMap.lineMap C A e) (by simp)
  obtain ⟨s, h10⟩ := h8 (AffineMap.lineMap A B f) (by simp)
  rw [← affineIndependent_iff_not_collinear_set, affineIndependent_iff_linearIndependent_vsub ℝ _ (0 : Fin 3), ← linearIndependent_equiv (finSuccAboveEquiv (0 : Fin 3))] at h1
  have h11 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A] := by
    convert! h1
    ext i
    fin_cases i <;> rfl
  rw [LinearIndependent.pair_iff] at h11
  simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add] at h9 h10 h11
  have h12 := h11 (-s * (1 - d) - r * (f - 1 + d)) (s * (1 - e - d) + r * d) (by linear_combination (norm := module) s • h9 - r • h10)
  have h13 : d * e * f = -((1 - d) * (1 - e) * (1 - f)) := by
    by_cases h14 : r = 0 ∧ s = 0
    · obtain ⟨rfl, rfl⟩ := h14
      have h15 := h11 (-(1 - d)) (1 - e - d) (by linear_combination (norm := module) h9)
      have h16 := h11 (f - 1 + d) (-d) (by linear_combination (norm := module) h10)
      linarith [h15.1, h16.2]
    · rcases not_and_or.1 h14 with h14 | h14
      · exact mul_left_cancel₀ h14 (by linear_combination (1 - e - d) * h12.1 + (1 - d) * h12.2)
      · exact mul_left_cancel₀ h14 (by linear_combination -d * h12.1 - (f - 1 + d) * h12.2)
  have h17 : dist B C ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 1 (-1) (by rw [h18]; module); norm_num at h19
  have h20 : dist C A ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 0 1 (by rw [h18]; module); norm_num at h19
  have h21 : dist A B ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 1 0 (by rw [h18]; module); norm_num at h19
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h17, Real.norm_eq_abs, Real.norm_eq_abs] at h6
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h20, Real.norm_eq_abs, Real.norm_eq_abs] at h7
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h21, Real.norm_eq_abs, Real.norm_eq_abs]
  have h22 : |d| * |e| * |f| = |1 - d| * |1 - e| * |1 - f| := by simpa only [abs_mul, abs_neg] using congrArg abs h13
  have h23 : |1 - d| ≠ 0 := fun h24 => by rw [h24, div_zero] at h6; norm_num at h6
  have h25 : |1 - e| ≠ 0 := fun h26 => by rw [h26, div_zero] at h7; norm_num at h7
  rw [div_eq_iff h23] at h6
  rw [div_eq_iff h25] at h7
  have h27 : |1 - f| = 3 * |f| := by
    have h28 : |1 - d| * |1 - e| * (3 * |f| - |1 - f|) = 0 := by
      linear_combination h22 - |e| * |f| * h6 - 2 * |1 - d| * |f| * h7
    rcases mul_eq_zero.1 h28 with h29 | h29
    · exact absurd h29 (mul_ne_zero h23 h25)
    · linarith
  have h30 : |f| ≠ 0 := fun h31 => by rw [h31, mul_zero, abs_eq_zero] at h27; rw [abs_eq_zero] at h31; linarith
  rw [div_eq_iff (by rw [h27]; exact mul_ne_zero (by norm_num) h30), h27]
  ring
<|/tool|>
<|A|>1/3<|/A|><|endoftext|>
```

```record
stage: 11.2
lane: menelaus_directed_sign_branch
seed: 135
source: sampler
tool: lean
kind: value
tokens: 1712
---
A Menelaus line crosses one sideline extension, so its ratios carry sign. With $BD/DC=99/100$ and $CE/EA=99/100$, find $AF/FB$ in magnitude.
<|tool|>lean
import Mathlib
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : E ∈ line[ℝ, C, A]) (h4 : F ∈ line[ℝ, A, B]) (h5 : Collinear ℝ {D, E, F}) (h6 : dist B D / dist D C = 99 / 100) (h7 : dist C E / dist E A = 99 / 100) : dist A F / dist F B = 10000 / 9801 := by
  obtain ⟨d, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h2
  obtain ⟨e, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h3
  obtain ⟨f, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h4
  obtain ⟨v, h8⟩ := (collinear_iff_of_mem (p₀ := AffineMap.lineMap B C d) (by simp)).1 h5
  obtain ⟨r, h9⟩ := h8 (AffineMap.lineMap C A e) (by simp)
  obtain ⟨s, h10⟩ := h8 (AffineMap.lineMap A B f) (by simp)
  rw [← affineIndependent_iff_not_collinear_set, affineIndependent_iff_linearIndependent_vsub ℝ _ (0 : Fin 3), ← linearIndependent_equiv (finSuccAboveEquiv (0 : Fin 3))] at h1
  have h11 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A] := by
    convert! h1
    ext i
    fin_cases i <;> rfl
  rw [LinearIndependent.pair_iff] at h11
  simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add] at h9 h10 h11
  have h12 := h11 (-s * (1 - d) - r * (f - 1 + d)) (s * (1 - e - d) + r * d) (by linear_combination (norm := module) s • h9 - r • h10)
  have h13 : d * e * f = -((1 - d) * (1 - e) * (1 - f)) := by
    by_cases h14 : r = 0 ∧ s = 0
    · obtain ⟨rfl, rfl⟩ := h14
      have h15 := h11 (-(1 - d)) (1 - e - d) (by linear_combination (norm := module) h9)
      have h16 := h11 (f - 1 + d) (-d) (by linear_combination (norm := module) h10)
      linarith [h15.1, h16.2]
    · rcases not_and_or.1 h14 with h14 | h14
      · exact mul_left_cancel₀ h14 (by linear_combination (1 - e - d) * h12.1 + (1 - d) * h12.2)
      · exact mul_left_cancel₀ h14 (by linear_combination -d * h12.1 - (f - 1 + d) * h12.2)
  have h17 : dist B C ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 1 (-1) (by rw [h18]; module); norm_num at h19
  have h20 : dist C A ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 0 1 (by rw [h18]; module); norm_num at h19
  have h21 : dist A B ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 1 0 (by rw [h18]; module); norm_num at h19
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h17, Real.norm_eq_abs, Real.norm_eq_abs] at h6
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h20, Real.norm_eq_abs, Real.norm_eq_abs] at h7
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h21, Real.norm_eq_abs, Real.norm_eq_abs]
  have h22 : |d| * |e| * |f| = |1 - d| * |1 - e| * |1 - f| := by simpa only [abs_mul, abs_neg] using congrArg abs h13
  have h23 : |1 - d| ≠ 0 := fun h24 => by rw [h24, div_zero] at h6; norm_num at h6
  have h25 : |1 - e| ≠ 0 := fun h26 => by rw [h26, div_zero] at h7; norm_num at h7
  rw [div_eq_iff h23] at h6
  rw [div_eq_iff h25] at h7
  have h27 : |1 - f| = 9801 / 10000 * |f| := by
    have h28 : |1 - d| * |1 - e| * (9801 / 10000 * |f| - |1 - f|) = 0 := by
      linear_combination h22 - |e| * |f| * h6 - 99 / 100 * |1 - d| * |f| * h7
    rcases mul_eq_zero.1 h28 with h29 | h29
    · exact absurd h29 (mul_ne_zero h23 h25)
    · linarith
  have h30 : |f| ≠ 0 := fun h31 => by rw [h31, mul_zero, abs_eq_zero] at h27; rw [abs_eq_zero] at h31; linarith
  rw [div_eq_iff (by rw [h27]; exact mul_ne_zero (by norm_num) h30), h27]
  ring
<|/tool|>
<|A|>10,000/9,801<|/A|><|endoftext|>
```

```lane
stage: 11.2
lane: menelaus_missing_ratio
tool: lean
kind: value
type: expr
hole-type: ℝ
op: len(n) == 4 => menelaus_af(n1, n2, n3, n4)
op: len(n) == 3 => menelaus_af(n1, n2, n3)
op: menelaus_af(n1, n2)
degenerate: len(n) == 2 and n[0] == 1 and n[1] == 1
```

```record
stage: 11.2
lane: menelaus_missing_ratio
seed: 10
source: sampler
tool: lean
kind: value
tokens: 1660
---
A transversal crosses each sideline of triangle $ABC$, giving $BD/DC=3/2$ and $CE/EA=3/2$. Compute $AF/FB$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : E ∈ line[ℝ, C, A]) (h4 : F ∈ line[ℝ, A, B]) (h5 : Collinear ℝ {D, E, F}) (h6 : dist B D / dist D C = 3 / 2) (h7 : dist C E / dist E A = 3 / 2) : dist A F / dist F B = 4 / 9 := by
  obtain ⟨d, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h2
  obtain ⟨e, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h3
  obtain ⟨f, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h4
  obtain ⟨v, h8⟩ := (collinear_iff_of_mem (p₀ := AffineMap.lineMap B C d) (by simp)).1 h5
  obtain ⟨r, h9⟩ := h8 (AffineMap.lineMap C A e) (by simp)
  obtain ⟨s, h10⟩ := h8 (AffineMap.lineMap A B f) (by simp)
  rw [← affineIndependent_iff_not_collinear_set, affineIndependent_iff_linearIndependent_vsub ℝ _ (0 : Fin 3), ← linearIndependent_equiv (finSuccAboveEquiv (0 : Fin 3))] at h1
  have h11 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A] := by
    convert! h1
    ext i
    fin_cases i <;> rfl
  rw [LinearIndependent.pair_iff] at h11
  simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add] at h9 h10 h11
  have h12 := h11 (-s * (1 - d) - r * (f - 1 + d)) (s * (1 - e - d) + r * d) (by linear_combination (norm := module) s • h9 - r • h10)
  have h13 : d * e * f = -((1 - d) * (1 - e) * (1 - f)) := by
    by_cases h14 : r = 0 ∧ s = 0
    · obtain ⟨rfl, rfl⟩ := h14
      have h15 := h11 (-(1 - d)) (1 - e - d) (by linear_combination (norm := module) h9)
      have h16 := h11 (f - 1 + d) (-d) (by linear_combination (norm := module) h10)
      linarith [h15.1, h16.2]
    · rcases not_and_or.1 h14 with h14 | h14
      · exact mul_left_cancel₀ h14 (by linear_combination (1 - e - d) * h12.1 + (1 - d) * h12.2)
      · exact mul_left_cancel₀ h14 (by linear_combination -d * h12.1 - (f - 1 + d) * h12.2)
  have h17 : dist B C ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 1 (-1) (by rw [h18]; module); norm_num at h19
  have h20 : dist C A ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 0 1 (by rw [h18]; module); norm_num at h19
  have h21 : dist A B ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 1 0 (by rw [h18]; module); norm_num at h19
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h17, Real.norm_eq_abs, Real.norm_eq_abs] at h6
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h20, Real.norm_eq_abs, Real.norm_eq_abs] at h7
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h21, Real.norm_eq_abs, Real.norm_eq_abs]
  have h22 : |d| * |e| * |f| = |1 - d| * |1 - e| * |1 - f| := by simpa only [abs_mul, abs_neg] using congrArg abs h13
  have h23 : |1 - d| ≠ 0 := fun h24 => by rw [h24, div_zero] at h6; norm_num at h6
  have h25 : |1 - e| ≠ 0 := fun h26 => by rw [h26, div_zero] at h7; norm_num at h7
  rw [div_eq_iff h23] at h6
  rw [div_eq_iff h25] at h7
  have h27 : |1 - f| = 9 / 4 * |f| := by
    have h28 : |1 - d| * |1 - e| * (9 / 4 * |f| - |1 - f|) = 0 := by
      linear_combination h22 - |e| * |f| * h6 - 3 / 2 * |1 - d| * |f| * h7
    rcases mul_eq_zero.1 h28 with h29 | h29
    · exact absurd h29 (mul_ne_zero h23 h25)
    · linarith
  have h30 : |f| ≠ 0 := fun h31 => by rw [h31, mul_zero, abs_eq_zero] at h27; rw [abs_eq_zero] at h31; linarith
  rw [div_eq_iff (by rw [h27]; exact mul_ne_zero (by norm_num) h30), h27]
  ring
<|/tool|>
<|A|>4/9<|/A|><|endoftext|>
```

```record
stage: 11.2
lane: menelaus_missing_ratio
seed: 162
source: sampler
tool: lean
kind: value
tokens: 1703
---
A line meets the sidelines of triangle $ABC$. If $BD/DC=99/100$ and $CE/EA=99/100$, calculate $AF/FB$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : E ∈ line[ℝ, C, A]) (h4 : F ∈ line[ℝ, A, B]) (h5 : Collinear ℝ {D, E, F}) (h6 : dist B D / dist D C = 99 / 100) (h7 : dist C E / dist E A = 99 / 100) : dist A F / dist F B = 10000 / 9801 := by
  obtain ⟨d, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h2
  obtain ⟨e, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h3
  obtain ⟨f, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h4
  obtain ⟨v, h8⟩ := (collinear_iff_of_mem (p₀ := AffineMap.lineMap B C d) (by simp)).1 h5
  obtain ⟨r, h9⟩ := h8 (AffineMap.lineMap C A e) (by simp)
  obtain ⟨s, h10⟩ := h8 (AffineMap.lineMap A B f) (by simp)
  rw [← affineIndependent_iff_not_collinear_set, affineIndependent_iff_linearIndependent_vsub ℝ _ (0 : Fin 3), ← linearIndependent_equiv (finSuccAboveEquiv (0 : Fin 3))] at h1
  have h11 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A] := by
    convert! h1
    ext i
    fin_cases i <;> rfl
  rw [LinearIndependent.pair_iff] at h11
  simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add] at h9 h10 h11
  have h12 := h11 (-s * (1 - d) - r * (f - 1 + d)) (s * (1 - e - d) + r * d) (by linear_combination (norm := module) s • h9 - r • h10)
  have h13 : d * e * f = -((1 - d) * (1 - e) * (1 - f)) := by
    by_cases h14 : r = 0 ∧ s = 0
    · obtain ⟨rfl, rfl⟩ := h14
      have h15 := h11 (-(1 - d)) (1 - e - d) (by linear_combination (norm := module) h9)
      have h16 := h11 (f - 1 + d) (-d) (by linear_combination (norm := module) h10)
      linarith [h15.1, h16.2]
    · rcases not_and_or.1 h14 with h14 | h14
      · exact mul_left_cancel₀ h14 (by linear_combination (1 - e - d) * h12.1 + (1 - d) * h12.2)
      · exact mul_left_cancel₀ h14 (by linear_combination -d * h12.1 - (f - 1 + d) * h12.2)
  have h17 : dist B C ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 1 (-1) (by rw [h18]; module); norm_num at h19
  have h20 : dist C A ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 0 1 (by rw [h18]; module); norm_num at h19
  have h21 : dist A B ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 1 0 (by rw [h18]; module); norm_num at h19
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h17, Real.norm_eq_abs, Real.norm_eq_abs] at h6
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h20, Real.norm_eq_abs, Real.norm_eq_abs] at h7
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h21, Real.norm_eq_abs, Real.norm_eq_abs]
  have h22 : |d| * |e| * |f| = |1 - d| * |1 - e| * |1 - f| := by simpa only [abs_mul, abs_neg] using congrArg abs h13
  have h23 : |1 - d| ≠ 0 := fun h24 => by rw [h24, div_zero] at h6; norm_num at h6
  have h25 : |1 - e| ≠ 0 := fun h26 => by rw [h26, div_zero] at h7; norm_num at h7
  rw [div_eq_iff h23] at h6
  rw [div_eq_iff h25] at h7
  have h27 : |1 - f| = 9801 / 10000 * |f| := by
    have h28 : |1 - d| * |1 - e| * (9801 / 10000 * |f| - |1 - f|) = 0 := by
      linear_combination h22 - |e| * |f| * h6 - 99 / 100 * |1 - d| * |f| * h7
    rcases mul_eq_zero.1 h28 with h29 | h29
    · exact absurd h29 (mul_ne_zero h23 h25)
    · linarith
  have h30 : |f| ≠ 0 := fun h31 => by rw [h31, mul_zero, abs_eq_zero] at h27; rw [abs_eq_zero] at h31; linarith
  rw [div_eq_iff (by rw [h27]; exact mul_ne_zero (by norm_num) h30), h27]
  ring
<|/tool|>
<|A|>10,000/9,801<|/A|><|endoftext|>
```

```lane
stage: 11.2
lane: menelaus_recover_first_ratio
tool: lean
kind: value
type: expr
hole-type: ℝ
op: len(n) == 4 => menelaus_bd(n1, n2, n3, n4)
op: len(n) == 3 => menelaus_bd(n1, n2, n3)
op: menelaus_bd(n1, n2)
```

```record
stage: 11.2
lane: menelaus_recover_first_ratio
seed: 5
source: sampler
tool: lean
kind: value
tokens: 1690
---
A transversal meets the sidelines of triangle $ABC$ at collinear points $D,E,F$, where $CE/EA=1/2$ and $AF/FB=200/99$. Recover $BD/DC$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : E ∈ line[ℝ, C, A]) (h4 : F ∈ line[ℝ, A, B]) (h5 : Collinear ℝ {D, E, F}) (h6 : dist C E / dist E A = 1 / 2) (h7 : dist A F / dist F B = 200 / 99) : dist B D / dist D C = 99 / 100 := by
  obtain ⟨d, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h2
  obtain ⟨e, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h3
  obtain ⟨f, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h4
  obtain ⟨v, h8⟩ := (collinear_iff_of_mem (p₀ := AffineMap.lineMap B C d) (by simp)).1 h5
  obtain ⟨r, h9⟩ := h8 (AffineMap.lineMap C A e) (by simp)
  obtain ⟨s, h10⟩ := h8 (AffineMap.lineMap A B f) (by simp)
  rw [← affineIndependent_iff_not_collinear_set, affineIndependent_iff_linearIndependent_vsub ℝ _ (0 : Fin 3), ← linearIndependent_equiv (finSuccAboveEquiv (0 : Fin 3))] at h1
  have h11 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A] := by
    convert! h1
    ext i
    fin_cases i <;> rfl
  rw [LinearIndependent.pair_iff] at h11
  simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add] at h9 h10 h11
  have h12 := h11 (-s * (1 - d) - r * (f - 1 + d)) (s * (1 - e - d) + r * d) (by linear_combination (norm := module) s • h9 - r • h10)
  have h13 : d * e * f = -((1 - d) * (1 - e) * (1 - f)) := by
    by_cases h14 : r = 0 ∧ s = 0
    · obtain ⟨rfl, rfl⟩ := h14
      have h15 := h11 (-(1 - d)) (1 - e - d) (by linear_combination (norm := module) h9)
      have h16 := h11 (f - 1 + d) (-d) (by linear_combination (norm := module) h10)
      linarith [h15.1, h16.2]
    · rcases not_and_or.1 h14 with h14 | h14
      · exact mul_left_cancel₀ h14 (by linear_combination (1 - e - d) * h12.1 + (1 - d) * h12.2)
      · exact mul_left_cancel₀ h14 (by linear_combination -d * h12.1 - (f - 1 + d) * h12.2)
  have h17 : dist B C ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 1 (-1) (by rw [h18]; module); norm_num at h19
  have h20 : dist C A ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 0 1 (by rw [h18]; module); norm_num at h19
  have h21 : dist A B ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 1 0 (by rw [h18]; module); norm_num at h19
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h20, Real.norm_eq_abs, Real.norm_eq_abs] at h6
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h21, Real.norm_eq_abs, Real.norm_eq_abs] at h7
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h17, Real.norm_eq_abs, Real.norm_eq_abs]
  have h22 : |d| * |e| * |f| = |1 - d| * |1 - e| * |1 - f| := by simpa only [abs_mul, abs_neg] using congrArg abs h13
  have h23 : |1 - e| ≠ 0 := fun h24 => by rw [h24, div_zero] at h6; norm_num at h6
  have h25 : |1 - f| ≠ 0 := fun h26 => by rw [h26, div_zero] at h7; norm_num at h7
  rw [div_eq_iff h23] at h6
  rw [div_eq_iff h25] at h7
  have h27 : |1 - d| = 100 / 99 * |d| := by
    have h28 : |1 - e| * |1 - f| * (100 / 99 * |d| - |1 - d|) = 0 := by
      linear_combination h22 - |f| * |d| * h6 - 1 / 2 * |1 - e| * |d| * h7
    rcases mul_eq_zero.1 h28 with h29 | h29
    · exact absurd h29 (mul_ne_zero h23 h25)
    · linarith
  have h30 : |d| ≠ 0 := fun h31 => by rw [h31, mul_zero, abs_eq_zero] at h27; rw [abs_eq_zero] at h31; linarith
  rw [div_eq_iff (by rw [h27]; exact mul_ne_zero (by norm_num) h30), h27]
  ring
<|/tool|>
<|A|>99/100<|/A|><|endoftext|>
```

```record
stage: 11.2
lane: menelaus_recover_first_ratio
seed: 386
source: sampler
tool: lean
kind: value
tokens: 1692
---
A transversal meets the sidelines of triangle $ABC$ at collinear points $D,E,F$, where $CE/EA=3/2$ and $AF/FB=200/297$. Solve for $BD/DC$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : E ∈ line[ℝ, C, A]) (h4 : F ∈ line[ℝ, A, B]) (h5 : Collinear ℝ {D, E, F}) (h6 : dist C E / dist E A = 3 / 2) (h7 : dist A F / dist F B = 200 / 297) : dist B D / dist D C = 99 / 100 := by
  obtain ⟨d, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h2
  obtain ⟨e, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h3
  obtain ⟨f, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h4
  obtain ⟨v, h8⟩ := (collinear_iff_of_mem (p₀ := AffineMap.lineMap B C d) (by simp)).1 h5
  obtain ⟨r, h9⟩ := h8 (AffineMap.lineMap C A e) (by simp)
  obtain ⟨s, h10⟩ := h8 (AffineMap.lineMap A B f) (by simp)
  rw [← affineIndependent_iff_not_collinear_set, affineIndependent_iff_linearIndependent_vsub ℝ _ (0 : Fin 3), ← linearIndependent_equiv (finSuccAboveEquiv (0 : Fin 3))] at h1
  have h11 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A] := by
    convert! h1
    ext i
    fin_cases i <;> rfl
  rw [LinearIndependent.pair_iff] at h11
  simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add] at h9 h10 h11
  have h12 := h11 (-s * (1 - d) - r * (f - 1 + d)) (s * (1 - e - d) + r * d) (by linear_combination (norm := module) s • h9 - r • h10)
  have h13 : d * e * f = -((1 - d) * (1 - e) * (1 - f)) := by
    by_cases h14 : r = 0 ∧ s = 0
    · obtain ⟨rfl, rfl⟩ := h14
      have h15 := h11 (-(1 - d)) (1 - e - d) (by linear_combination (norm := module) h9)
      have h16 := h11 (f - 1 + d) (-d) (by linear_combination (norm := module) h10)
      linarith [h15.1, h16.2]
    · rcases not_and_or.1 h14 with h14 | h14
      · exact mul_left_cancel₀ h14 (by linear_combination (1 - e - d) * h12.1 + (1 - d) * h12.2)
      · exact mul_left_cancel₀ h14 (by linear_combination -d * h12.1 - (f - 1 + d) * h12.2)
  have h17 : dist B C ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 1 (-1) (by rw [h18]; module); norm_num at h19
  have h20 : dist C A ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 0 1 (by rw [h18]; module); norm_num at h19
  have h21 : dist A B ≠ 0 := dist_ne_zero.2 fun h18 => by have h19 := h11 1 0 (by rw [h18]; module); norm_num at h19
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h20, Real.norm_eq_abs, Real.norm_eq_abs] at h6
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h21, Real.norm_eq_abs, Real.norm_eq_abs] at h7
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h17, Real.norm_eq_abs, Real.norm_eq_abs]
  have h22 : |d| * |e| * |f| = |1 - d| * |1 - e| * |1 - f| := by simpa only [abs_mul, abs_neg] using congrArg abs h13
  have h23 : |1 - e| ≠ 0 := fun h24 => by rw [h24, div_zero] at h6; norm_num at h6
  have h25 : |1 - f| ≠ 0 := fun h26 => by rw [h26, div_zero] at h7; norm_num at h7
  rw [div_eq_iff h23] at h6
  rw [div_eq_iff h25] at h7
  have h27 : |1 - d| = 100 / 99 * |d| := by
    have h28 : |1 - e| * |1 - f| * (100 / 99 * |d| - |1 - d|) = 0 := by
      linear_combination h22 - |f| * |d| * h6 - 3 / 2 * |1 - e| * |d| * h7
    rcases mul_eq_zero.1 h28 with h29 | h29
    · exact absurd h29 (mul_ne_zero h23 h25)
    · linarith
  have h30 : |d| ≠ 0 := fun h31 => by rw [h31, mul_zero, abs_eq_zero] at h27; rw [abs_eq_zero] at h31; linarith
  rw [div_eq_iff (by rw [h27]; exact mul_ne_zero (by norm_num) h30), h27]
  ring
<|/tool|>
<|A|>99/100<|/A|><|endoftext|>
```

```lane
stage: 11.2
lane: menelaus_check_valid
tool: lean
kind: verdict
type: collinear => label
type: reject collinearity => label
op: len(n) == 6 => menelaus_verdict(n1, n2, n3, n4, n5, n6)
op: len(n) == 5 => menelaus_verdict(n1, n2, n3, n4, n5)
op: len(n) == 4 => menelaus_verdict(n1, n2, n3, n4)
op: menelaus_verdict(n1, n2, n3)
```

```record
stage: 11.2
lane: menelaus_check_valid
seed: 74
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a reject; AF/FB=2 is changed to 3
tokens: 1667
---
In $\triangle ABC$, a transversal produces side ratios $BD/DC=1/2$, $CE/EA=1$, and $AF/FB=3$. Recover whether the Menelaus magnitude condition holds.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ D ∈ line[ℝ, B, C] ∧ E ∈ line[ℝ, C, A] ∧ F ∈ line[ℝ, A, B] ∧ Collinear ℝ {D, E, F} ∧ dist B D / dist D C = 1 / 2 ∧ dist C E / dist E A = 1 ∧ dist A F / dist F B = 3 := by
  rintro ⟨A, B, C, D, E, F, h1, h2, h3, h4, h5, h6, h7, h8⟩
  obtain ⟨d, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h2
  obtain ⟨e, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h3
  obtain ⟨f, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h4
  obtain ⟨v, h9⟩ := (collinear_iff_of_mem (p₀ := AffineMap.lineMap B C d) (by simp)).1 h5
  obtain ⟨r, h10⟩ := h9 (AffineMap.lineMap C A e) (by simp)
  obtain ⟨s, h11⟩ := h9 (AffineMap.lineMap A B f) (by simp)
  rw [← affineIndependent_iff_not_collinear_set, affineIndependent_iff_linearIndependent_vsub ℝ _ (0 : Fin 3), ← linearIndependent_equiv (finSuccAboveEquiv (0 : Fin 3))] at h1
  have h12 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A] := by
    convert! h1
    ext i
    fin_cases i <;> rfl
  rw [LinearIndependent.pair_iff] at h12
  simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add] at h10 h11 h12
  have h13 := h12 (-s * (1 - d) - r * (f - 1 + d)) (s * (1 - e - d) + r * d) (by linear_combination (norm := module) s • h10 - r • h11)
  have h14 : d * e * f = -((1 - d) * (1 - e) * (1 - f)) := by
    by_cases h15 : r = 0 ∧ s = 0
    · obtain ⟨rfl, rfl⟩ := h15
      have h16 := h12 (-(1 - d)) (1 - e - d) (by linear_combination (norm := module) h10)
      have h17 := h12 (f - 1 + d) (-d) (by linear_combination (norm := module) h11)
      linarith [h16.1, h17.2]
    · rcases not_and_or.1 h15 with h15 | h15
      · exact mul_left_cancel₀ h15 (by linear_combination (1 - e - d) * h13.1 + (1 - d) * h13.2)
      · exact mul_left_cancel₀ h15 (by linear_combination -d * h13.1 - (f - 1 + d) * h13.2)
  have h18 : dist B C ≠ 0 := dist_ne_zero.2 fun h19 => by have h20 := h12 1 (-1) (by rw [h19]; module); norm_num at h20
  have h21 : dist C A ≠ 0 := dist_ne_zero.2 fun h19 => by have h20 := h12 0 1 (by rw [h19]; module); norm_num at h20
  have h22 : dist A B ≠ 0 := dist_ne_zero.2 fun h19 => by have h20 := h12 1 0 (by rw [h19]; module); norm_num at h20
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h18, Real.norm_eq_abs, Real.norm_eq_abs] at h6
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h21, Real.norm_eq_abs, Real.norm_eq_abs] at h7
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h22, Real.norm_eq_abs, Real.norm_eq_abs] at h8
  have h23 : |d| * |e| * |f| = |1 - d| * |1 - e| * |1 - f| := by simpa only [abs_mul, abs_neg] using congrArg abs h14
  have h24 : |1 - d| ≠ 0 := fun h25 => by rw [h25, div_zero] at h6; norm_num at h6
  have h26 : |1 - e| ≠ 0 := fun h27 => by rw [h27, div_zero] at h7; norm_num at h7
  have h28 : |1 - f| ≠ 0 := fun h29 => by rw [h29, div_zero] at h8; norm_num at h8
  rw [div_eq_iff h24] at h6
  rw [div_eq_iff h26] at h7
  rw [div_eq_iff h28] at h8
  have h30 : |1 - d| * |1 - e| * |1 - f| * ((1 / 2) * 1 * 3 - 1) = 0 := by
    linear_combination h23 - |e| * |f| * h6 - (1 / 2) * |1 - d| * |f| * h7 - (1 / 2) * 1 * |1 - d| * |1 - e| * h8
  exact mul_ne_zero (mul_ne_zero (mul_ne_zero h24 h26) h28) (by norm_num) h30
<|/tool|>
<|A|>reject collinearity<|/A|><|endoftext|>
```

```lane
stage: 11.2
lane: menelaus_reject_product
tool: lean
kind: verdict
type: collinear => label
type: reject collinearity => label
op: len(n) == 6 => menelaus_verdict(n1, n2, n3, n4, n5, n6)
op: len(n) == 5 => menelaus_verdict(n1, n2, n3, n4, n5)
op: len(n) == 4 => menelaus_verdict(n1, n2, n3, n4)
op: menelaus_verdict(n1, n2, n3)
```

```record
stage: 11.2
lane: menelaus_reject_product
seed: 95
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a collinear triple; AF/FB=5/3 is changed to 2/3
tokens: 2022
---
Points $D,E,F$ are claimed collinear with $BD/DC=3/2$, $CE/EA=1$, $AF/FB=2/3$. Give the claim.
<|tool|>lean
import Mathlib
theorem t : ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ D ∈ line[ℝ, B, C] ∧ E ∈ line[ℝ, C, A] ∧ F ∈ line[ℝ, A, B] ∧ Collinear ℝ {D, E, F} ∧ dist B D / dist D C = 3 / 2 ∧ dist C E / dist E A = 1 ∧ dist A F / dist F B = 2 / 3 := by
  have k1 : ¬ Collinear ℝ {(!₂[0, 0] : EuclideanSpace ℝ (Fin 2)), !₂[1, 0], !₂[0, 1]} := by
    intro k20
    obtain ⟨v, k21⟩ := (collinear_iff_of_mem (p₀ := (!₂[0, 0] : EuclideanSpace ℝ (Fin 2))) (by simp)).1 k20
    obtain ⟨m, k22⟩ := k21 !₂[1, 0] (by simp)
    obtain ⟨n, k23⟩ := k21 !₂[0, 1] (by simp)
    have k24 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) k22
    have k25 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) k22
    have k26 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) k23
    simp at k24 k25 k26
    rcases k25 with k27 | k27 <;> simp [k27] at k24 k26
  have k2 : dist (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 1] ≠ 0 := dist_ne_zero.2 fun h0 => by have k21 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) h0; norm_num at k21
  have k3 : dist (!₂[0, 1] : EuclideanSpace ℝ (Fin 2)) !₂[0, 0] ≠ 0 := dist_ne_zero.2 fun h0 => by have k21 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) h0; norm_num at k21
  have k4 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[1, 0] ≠ 0 := dist_ne_zero.2 fun h0 => by have k21 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) h0; norm_num at k21
  have k5 : (AffineMap.lineMap (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 1] (3 / 5 : ℝ)) ∈ line[ℝ, !₂[1, 0], !₂[0, 1]] := AffineMap.lineMap_mem_affineSpan_pair _ _ _
  have k6 : (AffineMap.lineMap (!₂[0, 1] : EuclideanSpace ℝ (Fin 2)) !₂[0, 0] (1 / 2 : ℝ)) ∈ line[ℝ, !₂[0, 1], !₂[0, 0]] := AffineMap.lineMap_mem_affineSpan_pair _ _ _
  have k7 : (AffineMap.lineMap (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[1, 0] (-2 : ℝ)) ∈ line[ℝ, !₂[0, 0], !₂[1, 0]] := AffineMap.lineMap_mem_affineSpan_pair _ _ _
  have k8 : Collinear ℝ {(AffineMap.lineMap (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 1] (3 / 5 : ℝ)), (AffineMap.lineMap (!₂[0, 1] : EuclideanSpace ℝ (Fin 2)) !₂[0, 0] (1 / 2 : ℝ)), (AffineMap.lineMap (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[1, 0] (-2 : ℝ))} := by
    rw [collinear_iff_of_mem (p₀ := (AffineMap.lineMap (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 1] (3 / 5 : ℝ))) (by simp)]
    refine ⟨(AffineMap.lineMap (!₂[0, 1] : EuclideanSpace ℝ (Fin 2)) !₂[0, 0] (1 / 2 : ℝ)) -ᵥ (AffineMap.lineMap (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 1] (3 / 5 : ℝ)), ?_⟩
    simp only [Set.mem_insert_iff, Set.mem_singleton_iff, forall_eq_or_imp, forall_eq]
    refine ⟨⟨0, by simp⟩, ⟨1, by simp⟩, ⟨6, ?_⟩⟩
    ext i
    fin_cases i <;> norm_num [AffineMap.lineMap_apply]
  have k31 : dist (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)) (AffineMap.lineMap (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 1] (3 / 5 : ℝ)) / dist (AffineMap.lineMap (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 1] (3 / 5 : ℝ)) !₂[0, 1] = 3 / 2 := by rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ k2]; norm_num [Real.norm_eq_abs]
  have k32 : dist (!₂[0, 1] : EuclideanSpace ℝ (Fin 2)) (AffineMap.lineMap (!₂[0, 1] : EuclideanSpace ℝ (Fin 2)) !₂[0, 0] (1 / 2 : ℝ)) / dist (AffineMap.lineMap (!₂[0, 1] : EuclideanSpace ℝ (Fin 2)) !₂[0, 0] (1 / 2 : ℝ)) !₂[0, 0] = 1 := by rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ k3]; norm_num [Real.norm_eq_abs]
  have k33 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) (AffineMap.lineMap (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[1, 0] (-2 : ℝ)) / dist (AffineMap.lineMap (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[1, 0] (-2 : ℝ)) !₂[1, 0] = 2 / 3 := by rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ k4]; norm_num [Real.norm_eq_abs]
  exact ⟨_, _, _, _, _, _, k1, k5, k6, k7, k8, k31, k32, k33⟩
<|/tool|>
<|A|>collinear<|/A|><|endoftext|>
```

**11.3 statement.** G is `Finset.univ.centroid ℝ ![A, B, C]` and M the midpoint of BC; the proof writes G as `lineMap A M (2/3)`, so AG = 2/3·AM and GM = 1/3·AM. `centroid_verdict` takes a point G of the median (`Wbtw ℝ A G M`) with the two given lengths and states G = centroid (`valid centroid`) or G ≠ centroid (`reject centroid claim`).

```lane
stage: 11.3
lane: centroid_from_median
tool: lean
kind: value
type: expr
hole-type: ℝ
op: centroid_am_from_ag(n1)
```

```record
stage: 11.3
lane: centroid_from_median
seed: 2
source: sampler
tool: lean
kind: value
tokens: 255
---
Centroid $G$ lies on median $AM$ with $AG=100$. Obtain $AM$.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A (Finset.univ.centroid ℝ ![A, B, C]) = 100) : dist A (midpoint ℝ B C) = 150 := by
  have h2 : (Finset.univ.centroid ℝ ![A, B, C]) = AffineMap.lineMap A (midpoint ℝ B C) (2 / 3 : ℝ) := by
    ext i
    simp [Finset.centerMass, Finset.centroidWeights, Fin.sum_univ_three, midpoint_eq_smul_add, AffineMap.lineMap_apply]
    ring
  rw [h2, dist_left_lineMap] at h1
  norm_num [Real.norm_eq_abs] at h1
  linarith
<|/tool|>
<|A|>150<|/A|><|endoftext|>
```

```record
stage: 11.3
lane: centroid_from_median
seed: 123
source: sampler
tool: lean
kind: value
tokens: 268
---
Consider triangle $ABC$: the centroid $G$ lies on median $AM$, and $AG=1,000$. Find $AM$.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A (Finset.univ.centroid ℝ ![A, B, C]) = 1000) : dist A (midpoint ℝ B C) = 1500 := by
  have h2 : (Finset.univ.centroid ℝ ![A, B, C]) = AffineMap.lineMap A (midpoint ℝ B C) (2 / 3 : ℝ) := by
    ext i
    simp [Finset.centerMass, Finset.centroidWeights, Fin.sum_univ_three, midpoint_eq_smul_add, AffineMap.lineMap_apply]
    ring
  rw [h2, dist_left_lineMap] at h1
  norm_num [Real.norm_eq_abs] at h1
  linarith
<|/tool|>
<|A|>1,500<|/A|><|endoftext|>
```

```lane
stage: 11.3
lane: median_from_centroid
tool: lean
kind: value
type: expr
hole-type: ℝ
op: centroid_ag_from_am(n1)
```

```record
stage: 11.3
lane: median_from_centroid
seed: 6
source: sampler
tool: lean
kind: value
tokens: 255
---
In $\triangle ABC$, the centroid $G$ lies on median $AM=68$. Obtain $AG$.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A (midpoint ℝ B C) = 68) : dist A (Finset.univ.centroid ℝ ![A, B, C]) = 136 / 3 := by
  have h2 : (Finset.univ.centroid ℝ ![A, B, C]) = AffineMap.lineMap A (midpoint ℝ B C) (2 / 3 : ℝ) := by
    ext i
    simp [Finset.centerMass, Finset.centroidWeights, Fin.sum_univ_three, midpoint_eq_smul_add, AffineMap.lineMap_apply]
    ring
  rw [h2, dist_left_lineMap, h1]
  norm_num [Real.norm_eq_abs]
<|/tool|>
<|A|>136/3<|/A|><|endoftext|>
```

```record
stage: 11.3
lane: median_from_centroid
seed: 91
source: sampler
tool: lean
kind: value
tokens: 265
---
Median $AM=1,000$ of triangle $ABC$ passes through centroid $G$. Give the vertex segment $AG$.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A (midpoint ℝ B C) = 1000) : dist A (Finset.univ.centroid ℝ ![A, B, C]) = 2000 / 3 := by
  have h2 : (Finset.univ.centroid ℝ ![A, B, C]) = AffineMap.lineMap A (midpoint ℝ B C) (2 / 3 : ℝ) := by
    ext i
    simp [Finset.centerMass, Finset.centroidWeights, Fin.sum_univ_three, midpoint_eq_smul_add, AffineMap.lineMap_apply]
    ring
  rw [h2, dist_left_lineMap, h1]
  norm_num [Real.norm_eq_abs]
<|/tool|>
<|A|>2,000/3<|/A|><|endoftext|>
```

```lane
stage: 11.3
lane: recover_full_median_from_short
tool: lean
kind: value
type: expr
hole-type: ℝ
op: centroid_am_from_gm(n1)
```

```record
stage: 11.3
lane: recover_full_median_from_short
seed: 17
source: sampler
tool: lean
kind: value
tokens: 256
---
On median $AM$, centroid $G$ leaves the short segment $GM=33$. Calculate $AM$.
<|tool|>lean
import Mathlib
theorem t (A B C M : EuclideanSpace ℝ (Fin 2)) (h1 : M = midpoint ℝ B C) (h2 : dist (Finset.univ.centroid ℝ ![A, B, C]) M = 33) : dist A M = 99 := by
  have h3 : (Finset.univ.centroid ℝ ![A, B, C]) = AffineMap.lineMap A M (2 / 3 : ℝ) := by
    subst h1
    ext i
    simp [Finset.centerMass, Finset.centroidWeights, Fin.sum_univ_three, midpoint_eq_smul_add, AffineMap.lineMap_apply]
    ring
  rw [h3, dist_lineMap_right] at h2
  norm_num [Real.norm_eq_abs] at h2
  linarith
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

```record
stage: 11.3
lane: recover_full_median_from_short
seed: 130
source: sampler
tool: lean
kind: value
tokens: 271
---
The centroid $G$ splits median $AM$ into a short piece $GM=100$ and a long piece $AG$. Give the full median $AM$.
<|tool|>lean
import Mathlib
theorem t (A B C M : EuclideanSpace ℝ (Fin 2)) (h1 : M = midpoint ℝ B C) (h2 : dist (Finset.univ.centroid ℝ ![A, B, C]) M = 100) : dist A M = 300 := by
  have h3 : (Finset.univ.centroid ℝ ![A, B, C]) = AffineMap.lineMap A M (2 / 3 : ℝ) := by
    subst h1
    ext i
    simp [Finset.centerMass, Finset.centroidWeights, Fin.sum_univ_three, midpoint_eq_smul_add, AffineMap.lineMap_apply]
    ring
  rw [h3, dist_lineMap_right] at h2
  norm_num [Real.norm_eq_abs] at h2
  linarith
<|/tool|>
<|A|>300<|/A|><|endoftext|>
```

```lane
stage: 11.3
lane: recover_short_segment
tool: lean
kind: value
type: expr
hole-type: ℝ
op: centroid_gm_from_ag(n1)
```

```record
stage: 11.3
lane: recover_short_segment
seed: 5
source: sampler
tool: lean
kind: value
tokens: 277
---
Centroid $G$ lies on median $AM$ and $AG=1,000$. Recover $GM$.
<|tool|>lean
import Mathlib
theorem t (A B C G : EuclideanSpace ℝ (Fin 2)) (h1 : G = Finset.univ.centroid ℝ ![A, B, C]) (h2 : dist A G = 1000) : dist G (midpoint ℝ B C) = 500 := by
  have h3 : G = AffineMap.lineMap A (midpoint ℝ B C) (2 / 3 : ℝ) := by
    subst h1
    ext i
    simp [Finset.centerMass, Finset.centroidWeights, Fin.sum_univ_three, midpoint_eq_smul_add, AffineMap.lineMap_apply]
    ring
  rw [h3, dist_left_lineMap] at h2
  norm_num [Real.norm_eq_abs] at h2
  rw [h3, dist_lineMap_right]
  norm_num [Real.norm_eq_abs]
  linarith
<|/tool|>
<|A|>500<|/A|><|endoftext|>
```

```record
stage: 11.3
lane: recover_short_segment
seed: 23
source: sampler
tool: lean
kind: value
tokens: 282
---
In $\triangle ABC$, centroid $G$ lies on median $AM$ with $AG=1,000$. Compute $GM$.
<|tool|>lean
import Mathlib
theorem t (A B C G : EuclideanSpace ℝ (Fin 2)) (h1 : G = Finset.univ.centroid ℝ ![A, B, C]) (h2 : dist A G = 1000) : dist G (midpoint ℝ B C) = 500 := by
  have h3 : G = AffineMap.lineMap A (midpoint ℝ B C) (2 / 3 : ℝ) := by
    subst h1
    ext i
    simp [Finset.centerMass, Finset.centroidWeights, Fin.sum_univ_three, midpoint_eq_smul_add, AffineMap.lineMap_apply]
    ring
  rw [h3, dist_left_lineMap] at h2
  norm_num [Real.norm_eq_abs] at h2
  rw [h3, dist_lineMap_right]
  norm_num [Real.norm_eq_abs]
  linarith
<|/tool|>
<|A|>500<|/A|><|endoftext|>
```

```lane
stage: 11.3
lane: recover_vertex_segment
tool: lean
kind: value
type: expr
hole-type: ℝ
op: centroid_ag_from_gm(n1)
```

```record
stage: 11.3
lane: recover_vertex_segment
seed: 7
source: sampler
tool: lean
kind: value
tokens: 273
---
Centroid $G$ lies on median $AM$ with $GM=100$. Compute $AG$.
<|tool|>lean
import Mathlib
theorem t (A B C G : EuclideanSpace ℝ (Fin 2)) (h1 : G = Finset.univ.centroid ℝ ![A, B, C]) (h2 : dist G (midpoint ℝ B C) = 100) : dist A G = 200 := by
  have h3 : G = AffineMap.lineMap A (midpoint ℝ B C) (2 / 3 : ℝ) := by
    subst h1
    ext i
    simp [Finset.centerMass, Finset.centroidWeights, Fin.sum_univ_three, midpoint_eq_smul_add, AffineMap.lineMap_apply]
    ring
  rw [h3, dist_lineMap_right] at h2
  norm_num [Real.norm_eq_abs] at h2
  rw [h3, dist_left_lineMap]
  norm_num [Real.norm_eq_abs]
  linarith
<|/tool|>
<|A|>200<|/A|><|endoftext|>
```

```record
stage: 11.3
lane: recover_vertex_segment
seed: 214
source: sampler
tool: lean
kind: value
tokens: 281
---
On median $AM$ of triangle $ABC$, centroid $G$ leaves $GM=100$. Recover the vertex segment $AG$.
<|tool|>lean
import Mathlib
theorem t (A B C G : EuclideanSpace ℝ (Fin 2)) (h1 : G = Finset.univ.centroid ℝ ![A, B, C]) (h2 : dist G (midpoint ℝ B C) = 100) : dist A G = 200 := by
  have h3 : G = AffineMap.lineMap A (midpoint ℝ B C) (2 / 3 : ℝ) := by
    subst h1
    ext i
    simp [Finset.centerMass, Finset.centroidWeights, Fin.sum_univ_three, midpoint_eq_smul_add, AffineMap.lineMap_apply]
    ring
  rw [h3, dist_lineMap_right] at h2
  norm_num [Real.norm_eq_abs] at h2
  rw [h3, dist_left_lineMap]
  norm_num [Real.norm_eq_abs]
  linarith
<|/tool|>
<|A|>200<|/A|><|endoftext|>
```

```lane
stage: 11.3
lane: centroid_valid_check
tool: lean
kind: verdict
type: valid centroid => label
type: reject centroid claim => label
op: centroid_verdict(n1, n2)
```

```record
stage: 11.3
lane: centroid_valid_check
seed: 20
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a reject; GM=100 is changed to 150
tokens: 297
---
Point $G$ lies on median $AM$ with $AG=200$ and $GM=150$. Work out whether $G$ is the centroid.
<|tool|>lean
import Mathlib
theorem t (A B C G M : EuclideanSpace ℝ (Fin 2)) (h1 : M = midpoint ℝ B C) (h2 : Wbtw ℝ A G M) (h3 : dist A G = 200) (h4 : dist G M = 150) : G ≠ Finset.univ.centroid ℝ ![A, B, C] := by
  intro h5
  have h6 : G = AffineMap.lineMap A M (2 / 3 : ℝ) := by
    subst h1 h5
    ext i
    simp [Finset.centerMass, Finset.centroidWeights, Fin.sum_univ_three, midpoint_eq_smul_add, AffineMap.lineMap_apply]
    ring
  rw [h6, dist_left_lineMap] at h3
  rw [h6, dist_lineMap_right] at h4
  clear h2
  norm_num at h3 h4
  linarith
<|/tool|>
<|A|>reject centroid claim<|/A|><|endoftext|>
```

```lane
stage: 11.3
lane: reject_wrong_ratio_direction
tool: lean
kind: verdict
type: valid centroid => label
type: reject centroid claim => label
op: centroid_verdict(n1, n2)
```

```record
stage: 11.3
lane: reject_wrong_ratio_direction
seed: 3
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a centroid; AG=33, GM=66 are swapped
tokens: 421
---
A point $G$ with $AG=66$ and $GM=33$ on median $AM$ is proposed as the centroid. Determine the claim.
<|tool|>lean
import Mathlib
theorem t (A B C G M : EuclideanSpace ℝ (Fin 2)) (h1 : M = midpoint ℝ B C) (h2 : Wbtw ℝ A G M) (h3 : dist A G = 66) (h4 : dist G M = 33) : G = Finset.univ.centroid ℝ ![A, B, C] := by
  obtain ⟨t, ⟨h5, h6⟩, rfl⟩ := h2
  rw [dist_left_lineMap, Real.norm_eq_abs, abs_of_nonneg h5] at h3
  rw [dist_lineMap_right, Real.norm_eq_abs, abs_of_nonneg (by linarith)] at h4
  have h7 : (3 * t - 2) * dist A M = 0 := by linear_combination h3 - 2 * h4
  have h8 : dist A M ≠ 0 := fun h9 => by rw [h9, mul_zero] at h3; norm_num at h3
  have h10 : t = 2 / 3 := by
    rcases mul_eq_zero.1 h7 with h11 | h11
    · linarith
    · exact absurd h11 h8
  subst h1 h10
  ext i
  simp [Finset.centerMass, Finset.centroidWeights, Fin.sum_univ_three, midpoint_eq_smul_add, AffineMap.lineMap_apply]
  ring
<|/tool|>
<|A|>valid centroid<|/A|><|endoftext|>
```

**11.5 statement.** A section point P = A + t·(B − A) with the coordinates of A and B, or the midpoint; the op solves for the asked endpoint or point coordinate by coordinates.

```lane
stage: 11.5
lane: internal_section
tool: lean
kind: value
type: record
read: ($0, $1) => ($0, $1)
hole-type: ℝ ; ℝ
op: search('midpoint|bisects', q) => midpoint_endpoint(n1, n2, n3, n4)
op: search('has \\$A', q) => section_endpoint(n1, n2, n3, n4, n5, n6)
op: section_endpoint(n5, n6, n1, n2, n3, n4)
degenerate: search(r'\$P=(\([^)]*\))\$.*\$A=\1\$|\$A=(\([^)]*\))\$.*\$P=\2\$', q)
```

```record
stage: 11.5
lane: internal_section
seed: 1
source: sampler
tool: lean
kind: value
tokens: 610
---
Segment $AB$ has $A=(48, −1)$ and is divided by $P=(999, 1)$ in the ratio $AP:PB=1:5$. Solve for endpoint $B$.
<|tool|>lean
import Mathlib
theorem t (A P B : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[48, -1]) (h2 : P = !₂[999, 1]) (h3 : Wbtw ℝ A P B) (h4 : dist A P / dist P B = 1 / 5) : B = !₂[5754, 11] := by
  subst h1 h2
  obtain ⟨r, ⟨h5, h6⟩, h7⟩ := h3
  have h8 : (!₂[48, -1] : EuclideanSpace ℝ (Fin 2)) ≠ B := by
    rintro rfl
    rw [AffineMap.lineMap_same_apply] at h7
    have h9 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h7
    norm_num at h9
  rw [← h7, dist_left_lineMap, dist_lineMap_right, Real.norm_of_nonneg h5, Real.norm_of_nonneg (by linarith), div_eq_div_iff (fun h9 => by rw [h9, div_zero] at h4; norm_num at h4) (by norm_num)] at h4
  have h9 : (6 * r - 1) * dist (!₂[48, -1] : EuclideanSpace ℝ (Fin 2)) B = 0 := by linear_combination h4
  obtain h10 | h10 := mul_eq_zero.1 h9
  · have h11 : r = 1 / 6 := by linarith
    subst h11
    ext i
    fin_cases i
    · have h12 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h7
      simp [AffineMap.lineMap_apply] at h12 ⊢
      linarith
    · have h12 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) h7
      simp [AffineMap.lineMap_apply] at h12 ⊢
      linarith
  · exact absurd (dist_eq_zero.1 h10) h8
<|/tool|>
<|A|>(5,754, 11)<|/A|><|endoftext|>
```

```record
stage: 11.5
lane: internal_section
seed: 26
source: sampler
tool: lean
kind: value
tokens: 656
---
Segment $AB$ has $A=(−10, 33)$ and is divided by $P=(999, −1,000)$ in the ratio $AP:PB=99:2$. Give endpoint $B$.
<|tool|>lean
import Mathlib
theorem t (A P B : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[-10, 33]) (h2 : P = !₂[999, -1000]) (h3 : Wbtw ℝ A P B) (h4 : dist A P / dist P B = 99 / 2) : B = !₂[100919 / 99, -101066 / 99] := by
  subst h1 h2
  obtain ⟨r, ⟨h5, h6⟩, h7⟩ := h3
  have h8 : (!₂[-10, 33] : EuclideanSpace ℝ (Fin 2)) ≠ B := by
    rintro rfl
    rw [AffineMap.lineMap_same_apply] at h7
    have h9 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h7
    norm_num at h9
  rw [← h7, dist_left_lineMap, dist_lineMap_right, Real.norm_of_nonneg h5, Real.norm_of_nonneg (by linarith), div_eq_div_iff (fun h9 => by rw [h9, div_zero] at h4; norm_num at h4) (by norm_num)] at h4
  have h9 : (101 * r - 99) * dist (!₂[-10, 33] : EuclideanSpace ℝ (Fin 2)) B = 0 := by linear_combination h4
  obtain h10 | h10 := mul_eq_zero.1 h9
  · have h11 : r = 99 / 101 := by linarith
    subst h11
    ext i
    fin_cases i
    · have h12 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h7
      simp [AffineMap.lineMap_apply] at h12 ⊢
      linarith
    · have h12 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) h7
      simp [AffineMap.lineMap_apply] at h12 ⊢
      linarith
  · exact absurd (dist_eq_zero.1 h10) h8
<|/tool|>
<|A|>(100,919/99, −101,066/99)<|/A|><|endoftext|>
```

**11.8 statement.** `Cospherical {A, B, C, D}`, the diagonals crossing at P (`∠ A P C = π`, `∠ B P D = π`), and the given lengths; the proof is `EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical`. `ptolemy_verdict` states that a cyclic quadrilateral with the six lengths exists (`valid Ptolemy data`, built on the circle with diameter AC, so it needs AB² + BC² = CD² + DA² = AC²) or that none exists (`reject cyclic claim`, Ptolemy).

```lane
stage: 11.8
lane: missing_diagonal
tool: lean
kind: value
type: expr
hole-type: ℝ
op: ptolemy_find_bd(m2, m3, m4, m5, m6)
```

```record
stage: 11.8
lane: missing_diagonal
seed: 2
source: sampler
tool: lean
kind: value
tokens: 279
---
In cyclic quadrilateral $ABCD$, $AC=65$, $AB=39$, $BC=52$, $CD=56$, and $DA=33$. Obtain $BD$.
<|tool|>lean
import Mathlib
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : dist A C = 65) (h5 : dist A B = 39) (h6 : dist B C = 52) (h7 : dist C D = 56) (h8 : dist D A = 33) : dist B D = 60 := by
  have h9 := EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical h1 h2.angle₁₂₃_eq_pi h3.angle₁₂₃_eq_pi
  rw [h4, h5, h6, h7, h8] at h9
  linarith
<|/tool|>
<|A|>60<|/A|><|endoftext|>
```

```record
stage: 11.8
lane: missing_diagonal
seed: 10
source: sampler
tool: lean
kind: value
tokens: 298
---
$ABCD$ is inscribed in a circle with diagonal $AC=1,000$ and sides $AB=600$, $BC=800$, $CD=960$, $DA=280$. Calculate $BD$.
<|tool|>lean
import Mathlib
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : dist A C = 1000) (h5 : dist A B = 600) (h6 : dist B C = 800) (h7 : dist C D = 960) (h8 : dist D A = 280) : dist B D = 800 := by
  have h9 := EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical h1 h2.angle₁₂₃_eq_pi h3.angle₁₂₃_eq_pi
  rw [h4, h5, h6, h7, h8] at h9
  linarith
<|/tool|>
<|A|>800<|/A|><|endoftext|>
```

```lane
stage: 11.8
lane: recover_other_diagonal
tool: lean
kind: value
type: expr
hole-type: ℝ
op: ptolemy_other_diagonal(m2, m3, m4, m5, m6)
```

```record
stage: 11.8
lane: recover_other_diagonal
seed: 7
source: sampler
tool: lean
kind: value
tokens: 283
---
Quadrilateral $ABCD$ is cyclic with $AB=7$, $BC=24$, $CD=20$, $DA=15$, and diagonal $BD=20$. Compute the other diagonal $AC$.
<|tool|>lean
import Mathlib
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : dist A B = 7) (h5 : dist B C = 24) (h6 : dist C D = 20) (h7 : dist D A = 15) (h8 : dist B D = 20) : dist A C = 25 := by
  have h9 := EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical h1 h2.angle₁₂₃_eq_pi h3.angle₁₂₃_eq_pi
  rw [h4, h5, h6, h7, h8] at h9
  linarith
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

```record
stage: 11.8
lane: recover_other_diagonal
seed: 16
source: sampler
tool: lean
kind: value
tokens: 301
---
Quadrilateral $ABCD$ is cyclic with $AB=600$, $BC=800$, $CD=960$, $DA=280$, and diagonal $BD=800$. Solve for the other diagonal $AC$.
<|tool|>lean
import Mathlib
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : dist A B = 600) (h5 : dist B C = 800) (h6 : dist C D = 960) (h7 : dist D A = 280) (h8 : dist B D = 800) : dist A C = 1000 := by
  have h9 := EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical h1 h2.angle₁₂₃_eq_pi h3.angle₁₂₃_eq_pi
  rw [h4, h5, h6, h7, h8] at h9
  linarith
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

```lane
stage: 11.8
lane: recover_side
tool: lean
kind: value
type: expr
hole-type: ℝ
op: ptolemy_side_cd(m2, m3, m4, m5, m6)
```

```record
stage: 11.8
lane: recover_side
seed: 5
source: sampler
tool: lean
kind: value
tokens: 286
---
$ABCD$ is cyclic with three known sides $AB=60$, $BC=80$, $DA=28$ and diagonals $AC=100$, $BD=80$. Recover $CD$.
<|tool|>lean
import Mathlib
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : dist A B = 60) (h5 : dist B C = 80) (h6 : dist D A = 28) (h7 : dist A C = 100) (h8 : dist B D = 80) : dist C D = 96 := by
  have h9 := EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical h1 h2.angle₁₂₃_eq_pi h3.angle₁₂₃_eq_pi
  rw [h4, h5, h6, h7, h8] at h9
  linarith
<|/tool|>
<|A|>96<|/A|><|endoftext|>
```

```record
stage: 11.8
lane: recover_side
seed: 295
source: sampler
tool: lean
kind: value
tokens: 306
---
Quadrilateral $ABCD$ is inscribed in a circle, with $AB=600$, $BC=800$, $DA=280$, and diagonals $AC=1,000$, $BD=800$. Solve for the missing side $CD$.
<|tool|>lean
import Mathlib
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : dist A B = 600) (h5 : dist B C = 800) (h6 : dist D A = 280) (h7 : dist A C = 1000) (h8 : dist B D = 800) : dist C D = 960 := by
  have h9 := EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical h1 h2.angle₁₂₃_eq_pi h3.angle₁₂₃_eq_pi
  rw [h4, h5, h6, h7, h8] at h9
  linarith
<|/tool|>
<|A|>960<|/A|><|endoftext|>
```

```lane
stage: 11.8
lane: validate_ptolemy
tool: lean
kind: verdict
type: valid Ptolemy data => label
type: reject cyclic claim => label
op: ptolemy_verdict(n1, n2, n3, n4, n5, n6)
```

```record
stage: 11.8
lane: validate_ptolemy
seed: 22
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a reject; the diagonal 20 is changed to 21
tokens: 300
---
A quadrilateral has sides $7,24,20,15$ and diagonals $25,21$. Obtain whether Ptolemy is satisfied.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ¬ ∃ A B C D P : EuclideanSpace ℝ (Fin 2), EuclideanGeometry.Cospherical ({A, B, C, D} : Set (EuclideanSpace ℝ (Fin 2))) ∧ ∠ A P C = π ∧ ∠ B P D = π ∧ dist A B = 7 ∧ dist B C = 24 ∧ dist C D = 20 ∧ dist D A = 15 ∧ dist A C = 25 ∧ dist B D = 21 := by
  rintro ⟨A, B, C, D, P, h1, h2, h3, h4, h5, h6, h7, h8, h9⟩
  have h10 := EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical h1 h2 h3
  rw [h4, h5, h6, h7, h8, h9] at h10
  norm_num at h10
<|/tool|>
<|A|>reject cyclic claim<|/A|><|endoftext|>
```

```lane
stage: 11.8
lane: reject_noncyclic_claim
tool: lean
kind: verdict
type: valid Ptolemy data => label
type: reject cyclic claim => label
op: ptolemy_verdict(n1, n2, n3, n4, n5, n6)
```

```record
stage: 11.8
lane: reject_noncyclic_claim
seed: 3
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a cyclic quadrilateral; the diagonal 21 is changed to 20
tokens: 667
---
A quadrilateral with sides $7,24,20,15$ and diagonals $25,20$ is asserted to be cyclic. Determine whether the assertion holds.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ∃ A B C D P : EuclideanSpace ℝ (Fin 2), EuclideanGeometry.Cospherical ({A, B, C, D} : Set (EuclideanSpace ℝ (Fin 2))) ∧ ∠ A P C = π ∧ ∠ B P D = π ∧ dist A B = 7 ∧ dist B C = 24 ∧ dist C D = 20 ∧ dist D A = 15 ∧ dist A C = 25 ∧ dist B D = 20 := by
  refine ⟨!₂[-25 / 2, 0], !₂[-527 / 50, 168 / 25], !₂[25 / 2, 0], !₂[-7 / 2, -12], !₂[-625 / 78, 0], ⟨!₂[0, 0], 25 / 2, ?_⟩, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · simp only [Set.mem_insert_iff, Set.mem_singleton_iff]
    rintro x (rfl | rfl | rfl | rfl) <;> norm_num [EuclideanSpace.dist_eq, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  · rw [EuclideanGeometry.angle, InnerProductGeometry.angle_eq_pi_iff]
    exact ⟨fun h0 => by have k2 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) h0; norm_num at k2, -32 / 7, by norm_num, by ext i; fin_cases i <;> norm_num⟩
  · rw [EuclideanGeometry.angle, InnerProductGeometry.angle_eq_pi_iff]
    exact ⟨fun h0 => by have k2 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) h0; norm_num at k2, -25 / 14, by norm_num, by ext i; fin_cases i <;> norm_num⟩
  all_goals norm_num [EuclideanSpace.dist_eq, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
<|/tool|>
<|A|>valid Ptolemy data<|/A|><|endoftext|>
```

**11.9 statement.** AB = AC, M the midpoint of BC, and Apollonius (`EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq`): AB² + AC² = 2(AM² + (BC/2)²). `median_length_verdict` states AM = m or AM ≠ m for every such triangle; `median_possible_verdict` states that an isosceles triangle with the median m exists (0 < m < s) or not; `median_claim_verdict` states M = midpoint or M ≠ midpoint from BM and MC.

```lane
stage: 11.9
lane: altitude_construction
tool: lean
kind: value
type: expr
hole-type: ℝ
op: isosceles_median_length(n1, n2)
```

```record
stage: 11.9
lane: altitude_construction
seed: 6
source: sampler
tool: lean
kind: value
tokens: 247
---
In $\triangle ABC$, $AB=AC=500$ and $BC=280$. Dropping the median-altitude $AM$, obtain its length.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = 500) (h2 : dist A C = 500) (h3 : dist B C = 280) : dist A (midpoint ℝ B C) = 480 := by
  have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq A B C
  rw [h1, h2, h3] at h4
  have h5 : dist A (midpoint ℝ B C) ^ 2 = 480 ^ 2 := by linarith
  exact (pow_left_inj₀ dist_nonneg (by norm_num) two_ne_zero).1 h5
<|/tool|>
<|A|>480<|/A|><|endoftext|>
```

```record
stage: 11.9
lane: altitude_construction
seed: 390
source: sampler
tool: lean
kind: value
tokens: 255
---
Isosceles triangle $ABC$ has $AB=AC=1,000$ and base $BC=560$. Recover the median-altitude $AM$ from $A$.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = 1000) (h2 : dist A C = 1000) (h3 : dist B C = 560) : dist A (midpoint ℝ B C) = 960 := by
  have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq A B C
  rw [h1, h2, h3] at h4
  have h5 : dist A (midpoint ℝ B C) ^ 2 = 960 ^ 2 := by linarith
  exact (pow_left_inj₀ dist_nonneg (by norm_num) two_ne_zero).1 h5
<|/tool|>
<|A|>960<|/A|><|endoftext|>
```

```lane
stage: 11.9
lane: isosceles_median
tool: lean
kind: value
type: expr
hole-type: ℝ
op: isosceles_median_length(n1, n2)
```

```record
stage: 11.9
lane: isosceles_median
seed: 2
source: sampler
tool: lean
kind: value
tokens: 235
---
In triangle $ABC$, $AB=AC=13$ and $BC=10$. Recover median $AM$ to $BC$.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = 13) (h2 : dist A C = 13) (h3 : dist B C = 10) : dist A (midpoint ℝ B C) = 12 := by
  have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq A B C
  rw [h1, h2, h3] at h4
  have h5 : dist A (midpoint ℝ B C) ^ 2 = 12 ^ 2 := by linarith
  exact (pow_left_inj₀ dist_nonneg (by norm_num) two_ne_zero).1 h5
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```record
stage: 11.9
lane: isosceles_median
seed: 141
source: sampler
tool: lean
kind: value
tokens: 249
---
Consider triangle $ABC$: $AB=AC=1,000$ and $BC=560$. Determine the median $AM$ drawn to $BC$.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = 1000) (h2 : dist A C = 1000) (h3 : dist B C = 560) : dist A (midpoint ℝ B C) = 960 := by
  have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq A B C
  rw [h1, h2, h3] at h4
  have h5 : dist A (midpoint ℝ B C) ^ 2 = 960 ^ 2 := by linarith
  exact (pow_left_inj₀ dist_nonneg (by norm_num) two_ne_zero).1 h5
<|/tool|>
<|A|>960<|/A|><|endoftext|>
```

```lane
stage: 11.9
lane: recover_base
tool: lean
kind: value
type: expr
hole-type: ℝ
op: isosceles_base_from_median(n1, n2)
```

```record
stage: 11.9
lane: recover_base
seed: 1
source: sampler
tool: lean
kind: value
tokens: 236
---
An isosceles triangle has equal sides $1,000$ and median to the base $960$. Solve for the base.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = 1000) (h2 : dist A C = 1000) (h3 : dist A (midpoint ℝ B C) = 960) : dist B C = 560 := by
  have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq A B C
  rw [h1, h2, h3] at h4
  have h5 : dist B C ^ 2 = 560 ^ 2 := by linarith
  exact (pow_left_inj₀ dist_nonneg (by norm_num) two_ne_zero).1 h5
<|/tool|>
<|A|>560<|/A|><|endoftext|>
```

```record
stage: 11.9
lane: recover_base
seed: 166
source: sampler
tool: lean
kind: value
tokens: 240
---
Provided an isosceles triangle has equal sides $1,000$ and its median to the base is $960$, recover the base length.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = 1000) (h2 : dist A C = 1000) (h3 : dist A (midpoint ℝ B C) = 960) : dist B C = 560 := by
  have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq A B C
  rw [h1, h2, h3] at h4
  have h5 : dist B C ^ 2 = 560 ^ 2 := by linarith
  exact (pow_left_inj₀ dist_nonneg (by norm_num) two_ne_zero).1 h5
<|/tool|>
<|A|>560<|/A|><|endoftext|>
```

```lane
stage: 11.9
lane: recover_equal_side
tool: lean
kind: value
type: expr
hole-type: ℝ
op: isosceles_side_from_median(n1, n2)
```

```record
stage: 11.9
lane: recover_equal_side
seed: 7
source: sampler
tool: lean
kind: value
tokens: 231
---
Given an isosceles triangle has base $14$ and the median to that base measures $24$, recover the length of the equal sides.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = dist A C) (h2 : dist B C = 14) (h3 : dist A (midpoint ℝ B C) = 24) : dist A B = 25 := by
  have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq A B C
  rw [← h1, h2, h3] at h4
  have h5 : dist A B ^ 2 = 25 ^ 2 := by linarith
  exact (pow_left_inj₀ dist_nonneg (by norm_num) two_ne_zero).1 h5
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

```record
stage: 11.9
lane: recover_equal_side
seed: 170
source: sampler
tool: lean
kind: value
tokens: 243
---
Given that an isosceles triangle has base $560$ and the median to that base measures $960$, find the length of the equal sides.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = dist A C) (h2 : dist B C = 560) (h3 : dist A (midpoint ℝ B C) = 960) : dist A B = 1000 := by
  have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq A B C
  rw [← h1, h2, h3] at h4
  have h5 : dist A B ^ 2 = 1000 ^ 2 := by linarith
  exact (pow_left_inj₀ dist_nonneg (by norm_num) two_ne_zero).1 h5
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

```lane
stage: 11.9
lane: validate_median_formula
tool: lean
kind: verdict
type: valid median length => label
type: reject median length => label
op: median_length_verdict(n1, n2, n3)
```

```record
stage: 11.9
lane: validate_median_formula
seed: 23
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a reject; AM=12 is changed to 11
tokens: 205
---
In isosceles $ABC$, $AB=AC=13$, $BC=10$, and $M$ is the midpoint. Compute whether $AM=11$ is valid.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = 13) (h2 : dist A C = 13) (h3 : dist B C = 10) : dist A (midpoint ℝ B C) ≠ 11 := by
  intro h4
  have h5 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq A B C
  rw [h1, h2, h3, h4] at h5
  norm_num at h5
<|/tool|>
<|A|>reject median length<|/A|><|endoftext|>
```

```lane
stage: 11.9
lane: reject_impossible_median
tool: lean
kind: verdict
type: valid median length => label
type: reject median length => label
op: median_possible_verdict(n1, n2)
```

```record
stage: 11.9
lane: reject_impossible_median
seed: 17
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a possible median; 98 is changed to 48
tokens: 669
---
Consider triangle $ABC$: $AB=AC=50$, and someone claims the median to the base equals $48$. Calculate whether this is possible.
<|tool|>lean
import Mathlib
theorem t : ∃ A B C : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B = 50 ∧ dist A C = 50 ∧ dist A (midpoint ℝ B C) = 48 := by
  refine ⟨!₂[0, 48], !₂[-14, 0], !₂[14, 0], ?_, ?_, ?_, ?_⟩
  · intro h1
    have h2 := h1.mem_affineSpan_of_mem_of_ne (p₁ := (!₂[0, 48] : EuclideanSpace ℝ (Fin 2))) (p₂ := !₂[-14, 0]) (p₃ := !₂[14, 0]) (by simp) (by simp) (by simp) (fun h3 => by have h4 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) h3; norm_num at h4)
    obtain ⟨r, h3⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h2
    have h4 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) h3
    have h5 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) h3
    norm_num [AffineMap.lineMap_apply_module] at h4 h5
    linarith
  · norm_num [EuclideanSpace.dist_eq, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  · norm_num [EuclideanSpace.dist_eq, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  · rw [show midpoint ℝ (!₂[-14, 0] : EuclideanSpace ℝ (Fin 2)) !₂[14, 0] = !₂[0, 0] by ext i; fin_cases i <;> norm_num [midpoint_eq_smul_add]]
    norm_num [EuclideanSpace.dist_eq, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
<|/tool|>
<|A|>valid median length<|/A|><|endoftext|>
```

```lane
stage: 11.9
lane: reject_nonmedian_claim
tool: lean
kind: verdict
type: valid median claim => label
type: reject median claim => label
op: median_claim_verdict(n1, n2, n3)
```

```record
stage: 11.9
lane: reject_nonmedian_claim
seed: 4
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a median; BM=15, MC=13 are changed to 14, 14
tokens: 301
---
In $ABC$, a point $M$ on $BC=28$ has $BM=14$ and $MC=14$. Obtain whether $AM$ is a median.
<|tool|>lean
import Mathlib
theorem t (B C M : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 28) (h2 : dist B M = 14) (h3 : dist M C = 14) : M = midpoint ℝ B C := by
  have h4 : Wbtw ℝ B M C := dist_add_dist_eq_iff.1 (by rw [h1, h2, h3]; norm_num)
  obtain ⟨t, ⟨h5, h6⟩, rfl⟩ := h4
  rw [dist_left_lineMap, h1, Real.norm_eq_abs, abs_of_nonneg h5] at h2
  rw [dist_lineMap_right, h1, Real.norm_eq_abs, abs_of_nonneg (by linarith)] at h3
  have h7 : t = 1 / 2 := by linarith
  rw [h7, midpoint, invOf_eq_inv, one_div]
<|/tool|>
<|A|>valid median claim<|/A|><|endoftext|>
```

**11.10 statement.** Mass points as `Finset.centerMass` of the vertices with the masses as weights: the cevian foot D is the center of mass of B and C (`lineMap` with the mass ratio), so BD/DC = m_C/m_B; the balance point P splits AD as AP/PD = (m_B + m_C)/m_A. `normalize_masses` divides by `Nat.gcd`.

```lane
stage: 11.10
lane: balance_check
tool: lean
kind: value
type: expr
hole-type: ℝ
op: mass_balance(n1, n2, n3)
```

```record
stage: 11.10
lane: balance_check
seed: 1
source: sampler
tool: lean
kind: value
tokens: 636
---
Masses at $A,B,C$ are $100:99:100$. On cevian $AD$, what is $AP/PD$.
<|tool|>lean
import Mathlib
theorem t (A B C P : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : P = Finset.univ.centerMass ![(100 : ℝ), 99, 100] ![A, B, C]) : dist A P / dist P (Finset.univ.centerMass ![(99 : ℝ), 100] ![B, C]) = 199 / 100 := by
  have h3 : Finset.univ.centerMass ![(99 : ℝ), 100] ![B, C] = AffineMap.lineMap B C (100 / 199 : ℝ) := by
    rw [Finset.centerMass, Fin.sum_univ_two, Fin.sum_univ_two, AffineMap.lineMap_apply]
    simp only [Matrix.cons_val_zero, Matrix.cons_val_one, vsub_eq_sub, vadd_eq_add]
    module
  have h4 : P = AffineMap.lineMap A (Finset.univ.centerMass ![(99 : ℝ), 100] ![B, C]) (199 / 299 : ℝ) := by
    rw [h2, h3, Finset.centerMass, Fin.sum_univ_three, Fin.sum_univ_three, AffineMap.lineMap_apply, AffineMap.lineMap_apply]
    simp only [Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two, Matrix.tail_cons, Matrix.head_cons, vsub_eq_sub, vadd_eq_add]
    module
  have h5 : A ≠ Finset.univ.centerMass ![(99 : ℝ), 100] ![B, C] := fun h6 => h1 (by rw [h6, h3]; exact collinear_insert_of_mem_affineSpan_pair (AffineMap.lineMap_mem_affineSpan_pair _ _ _))
  rw [h4, dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ (dist_ne_zero.2 h5)]
  norm_num [Real.norm_eq_abs]
<|/tool|>
<|A|>199/100<|/A|><|endoftext|>
```

```record
stage: 11.10
lane: balance_check
seed: 102
source: sampler
tool: lean
kind: value
tokens: 640
---
In triangle $ABC$, masses $100:99:100$ are assigned to $A,B,C$. Find $AP/PD$ along cevian $AD$.
<|tool|>lean
import Mathlib
theorem t (A B C P : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : P = Finset.univ.centerMass ![(100 : ℝ), 99, 100] ![A, B, C]) : dist A P / dist P (Finset.univ.centerMass ![(99 : ℝ), 100] ![B, C]) = 199 / 100 := by
  have h3 : Finset.univ.centerMass ![(99 : ℝ), 100] ![B, C] = AffineMap.lineMap B C (100 / 199 : ℝ) := by
    rw [Finset.centerMass, Fin.sum_univ_two, Fin.sum_univ_two, AffineMap.lineMap_apply]
    simp only [Matrix.cons_val_zero, Matrix.cons_val_one, vsub_eq_sub, vadd_eq_add]
    module
  have h4 : P = AffineMap.lineMap A (Finset.univ.centerMass ![(99 : ℝ), 100] ![B, C]) (199 / 299 : ℝ) := by
    rw [h2, h3, Finset.centerMass, Fin.sum_univ_three, Fin.sum_univ_three, AffineMap.lineMap_apply, AffineMap.lineMap_apply]
    simp only [Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two, Matrix.tail_cons, Matrix.head_cons, vsub_eq_sub, vadd_eq_add]
    module
  have h5 : A ≠ Finset.univ.centerMass ![(99 : ℝ), 100] ![B, C] := fun h6 => h1 (by rw [h6, h3]; exact collinear_insert_of_mem_affineSpan_pair (AffineMap.lineMap_mem_affineSpan_pair _ _ _))
  rw [h4, dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ (dist_ne_zero.2 h5)]
  norm_num [Real.norm_eq_abs]
<|/tool|>
<|A|>199/100<|/A|><|endoftext|>
```

```lane
stage: 11.10
lane: cevian_split
tool: lean
kind: value
type: expr
hole-type: ℝ
op: len(n) == 4 => mass_cevian_split(n1, n2, n3, n4)
op: len(n) == 3 => mass_cevian_split(n1, n2, n3)
op: mass_cevian_split(n1, n2)
```

```record
stage: 11.10
lane: cevian_split
seed: 2
source: sampler
tool: lean
kind: value
tokens: 1158
---
In triangle $ABC$, cevians $AD$ and $BE$ meet at $P$. If $BD/DC=1$ and $CE/EA=1$, obtain $AP/PD$.
<|tool|>lean
import Mathlib
theorem t (A B C D E P : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : Sbtw ℝ B D C) (h3 : Sbtw ℝ C E A) (h4 : dist B D / dist D C = 1) (h5 : dist C E / dist E A = 1) (h6 : P ∈ line[ℝ, A, D]) (h7 : P ∈ line[ℝ, B, E]) : dist A P / dist P D = 2 := by
  obtain ⟨⟨d, ⟨h8, h9⟩, rfl⟩, h10, h11⟩ := h2
  obtain ⟨⟨e, ⟨h12, h13⟩, rfl⟩, h14, h15⟩ := h3
  obtain ⟨x, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h6
  obtain ⟨y, h16⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h7
  rw [← affineIndependent_iff_not_collinear_set, affineIndependent_iff_linearIndependent_vsub ℝ _ (0 : Fin 3), ← linearIndependent_equiv (finSuccAboveEquiv (0 : Fin 3))] at h1
  have h17 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A] := by
    convert! h1
    ext i
    fin_cases i <;> rfl
  rw [LinearIndependent.pair_iff] at h17
  have h18 : d ≠ 1 := fun h19 => h11 (by rw [h19, AffineMap.lineMap_apply_one])
  have h19 : e ≠ 1 := fun h20 => h15 (by rw [h20, AffineMap.lineMap_apply_one])
  simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add] at h16 h17
  have h20 : dist B C ≠ 0 := dist_ne_zero.2 fun h21 => by have h22 := h17 1 (-1) (by rw [h21]; module); norm_num at h22
  have h21 : dist C A ≠ 0 := dist_ne_zero.2 fun h22 => by have h23 := h17 0 1 (by rw [h22]; module); norm_num at h23
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h20, Real.norm_of_nonneg h8, Real.norm_of_nonneg (by linarith), div_eq_iff (sub_ne_zero.2 (Ne.symm h18))] at h4
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h21, Real.norm_of_nonneg h12, Real.norm_of_nonneg (by linarith), div_eq_iff (sub_ne_zero.2 (Ne.symm h19))] at h5
  have h22 := h17 (1 - y - x * (1 - d)) (y * (1 - e) - x * d) (by linear_combination (norm := module) h16)
  have h23 : d = 1 / 2 := by linarith
  have h24 : e = 1 / 2 := by linarith
  subst h23 h24
  have h25 : x = 2 / 3 := by linarith [h22.1, h22.2]
  have h26 : A ≠ AffineMap.lineMap B C (1 / 2 : ℝ) := fun h27 => by
    have h28 := h17 (1 - (1 / 2)) (1 / 2) (by rw [h27]; simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add]; module)
    norm_num at h28
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ (dist_ne_zero.2 h26), h25]
  norm_num [Real.norm_eq_abs]
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 11.10
lane: cevian_split
seed: 327
source: sampler
tool: lean
kind: value
tokens: 1205
---
In $\triangle ABC$, cevians $AD$ and $BE$ meet at point $P$, with $BD/DC=100/99$ and $CE/EA=1$. Recover $AP/PD$.
<|tool|>lean
import Mathlib
theorem t (A B C D E P : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : Sbtw ℝ B D C) (h3 : Sbtw ℝ C E A) (h4 : dist B D / dist D C = 100 / 99) (h5 : dist C E / dist E A = 1) (h6 : P ∈ line[ℝ, A, D]) (h7 : P ∈ line[ℝ, B, E]) : dist A P / dist P D = 199 / 100 := by
  obtain ⟨⟨d, ⟨h8, h9⟩, rfl⟩, h10, h11⟩ := h2
  obtain ⟨⟨e, ⟨h12, h13⟩, rfl⟩, h14, h15⟩ := h3
  obtain ⟨x, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h6
  obtain ⟨y, h16⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h7
  rw [← affineIndependent_iff_not_collinear_set, affineIndependent_iff_linearIndependent_vsub ℝ _ (0 : Fin 3), ← linearIndependent_equiv (finSuccAboveEquiv (0 : Fin 3))] at h1
  have h17 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A] := by
    convert! h1
    ext i
    fin_cases i <;> rfl
  rw [LinearIndependent.pair_iff] at h17
  have h18 : d ≠ 1 := fun h19 => h11 (by rw [h19, AffineMap.lineMap_apply_one])
  have h19 : e ≠ 1 := fun h20 => h15 (by rw [h20, AffineMap.lineMap_apply_one])
  simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add] at h16 h17
  have h20 : dist B C ≠ 0 := dist_ne_zero.2 fun h21 => by have h22 := h17 1 (-1) (by rw [h21]; module); norm_num at h22
  have h21 : dist C A ≠ 0 := dist_ne_zero.2 fun h22 => by have h23 := h17 0 1 (by rw [h22]; module); norm_num at h23
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h20, Real.norm_of_nonneg h8, Real.norm_of_nonneg (by linarith), div_eq_iff (sub_ne_zero.2 (Ne.symm h18))] at h4
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h21, Real.norm_of_nonneg h12, Real.norm_of_nonneg (by linarith), div_eq_iff (sub_ne_zero.2 (Ne.symm h19))] at h5
  have h22 := h17 (1 - y - x * (1 - d)) (y * (1 - e) - x * d) (by linear_combination (norm := module) h16)
  have h23 : d = 100 / 199 := by linarith
  have h24 : e = 1 / 2 := by linarith
  subst h23 h24
  have h25 : x = 199 / 299 := by linarith [h22.1, h22.2]
  have h26 : A ≠ AffineMap.lineMap B C (100 / 199 : ℝ) := fun h27 => by
    have h28 := h17 (1 - (100 / 199)) (100 / 199) (by rw [h27]; simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add]; module)
    norm_num at h28
  rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ (dist_ne_zero.2 h26), h25]
  norm_num [Real.norm_eq_abs]
<|/tool|>
<|A|>199/100<|/A|><|endoftext|>
```

```lane
stage: 11.10
lane: normalize_masses
tool: lean
kind: value
type: record
read: $0:$1:$2 => ($0, $1, $2)
hole-type: ℕ ; ℕ ; ℕ
op: mass_normalize(n1, n2, n3)
```

```record
stage: 11.10
lane: normalize_masses
seed: 5
source: sampler
tool: lean
kind: value
tokens: 123
---
Raw masses $30:20:60$ are assigned in a mass-points setup. Recover their normalized ratio.
<|tool|>lean
import Mathlib
theorem t (g : ℕ) (h1 : g = Nat.gcd (Nat.gcd 30 20) 60) : (30 / g, 20 / g, 60 / g) = (3, 2, 6) := by
  subst h1
  norm_num
<|/tool|>
<|A|>3:2:6<|/A|><|endoftext|>
```

```record
stage: 11.10
lane: normalize_masses
seed: 169
source: sampler
tool: lean
kind: value
tokens: 147
---
A mass-points setup gives raw masses $1,000:990:1,000$. Give the normalized mass ratio.
<|tool|>lean
import Mathlib
theorem t (g : ℕ) (h1 : g = Nat.gcd (Nat.gcd 1000 990) 1000) : (1000 / g, 990 / g, 1000 / g) = (100, 99, 100) := by
  subst h1
  norm_num
<|/tool|>
<|A|>100:99:100<|/A|><|endoftext|>
```

```lane
stage: 11.10
lane: recover_side_ratio
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == n[1]
op: mass_side_ratio(n1, n2)
```

```record
stage: 11.10
lane: recover_side_ratio
seed: 7
source: sampler
tool: lean
kind: value
tokens: 285
---
Given masses $m_B=3$ and $m_C=5$ are placed at $B$ and $C$, find $BD/DC$.
<|tool|>lean
import Mathlib
theorem t (B C D : EuclideanSpace ℝ (Fin 2)) (h1 : B ≠ C) (h2 : D = Finset.univ.centerMass ![(3 : ℝ), 5] ![B, C]) : dist B D / dist D C = 5 / 3 := by
  have h3 : D = AffineMap.lineMap B C (5 / 8 : ℝ) := by
    rw [h2, Finset.centerMass, Fin.sum_univ_two, Fin.sum_univ_two, AffineMap.lineMap_apply]
    simp only [Matrix.cons_val_zero, Matrix.cons_val_one, vsub_eq_sub, vadd_eq_add]
    module
  rw [h3, dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ (dist_ne_zero.2 h1)]
  norm_num [Real.norm_eq_abs]
<|/tool|>
<|A|>5/3<|/A|><|endoftext|>
```

```record
stage: 11.10
lane: recover_side_ratio
seed: 170
source: sampler
tool: lean
kind: value
tokens: 302
---
Given that masses $m_B=99$ and $m_C=100$ are placed at $B$ and $C$, determine $BD/DC$.
<|tool|>lean
import Mathlib
theorem t (B C D : EuclideanSpace ℝ (Fin 2)) (h1 : B ≠ C) (h2 : D = Finset.univ.centerMass ![(99 : ℝ), 100] ![B, C]) : dist B D / dist D C = 100 / 99 := by
  have h3 : D = AffineMap.lineMap B C (100 / 199 : ℝ) := by
    rw [h2, Finset.centerMass, Fin.sum_univ_two, Fin.sum_univ_two, AffineMap.lineMap_apply]
    simp only [Matrix.cons_val_zero, Matrix.cons_val_one, vsub_eq_sub, vadd_eq_add]
    module
  rw [h3, dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ (dist_ne_zero.2 h1)]
  norm_num [Real.norm_eq_abs]
<|/tool|>
<|A|>100/99<|/A|><|endoftext|>
```

**11.13 statement.** The internal bisector `∠ B A D = ∠ D A C` with D strictly between B and C; the angle bisector theorem comes from the law of sines in ABD and ADC (W-G10's `_bisector_core`). The external bisector is the line through A with `∠ B A D + ∠ D A C = π`; the op turns that into an inner-product condition (`Real.arccos_injOn`) and finds the directed ratio D − B = r·(C − D), r = −AB/AC.

```lane
stage: 11.13
lane: external_bisector_branch
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == n[1]
op: external_bisector_ratio(n1, n2)
```

```record
stage: 11.13
lane: external_bisector_branch
seed: 17
source: sampler
tool: lean
kind: value
tokens: 1589
---
Provided the external bisector of angle $A$ meets the extension of $BC$, and $AB:AC=3:2$, calculate the directed ratio $BD/DC$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : ∠ B A D + ∠ D A C = π) (h4 : dist A B / dist A C = 3 / 2) : D -ᵥ B = (-3 / 2 : ℝ) • (C -ᵥ D) := by
  obtain ⟨s, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h2
  have h5 : B ≠ A := fun h6 => h1 (by rw [h6, Set.insert_eq_of_mem (Set.mem_insert _ _)]; exact collinear_pair ℝ _ _)
  have h6 : C ≠ A := fun h7 => h1 (by rw [h7, Set.pair_comm, Set.insert_eq_of_mem (Set.mem_insert _ _)]; exact collinear_pair ℝ _ _)
  have h7 : AffineMap.lineMap B C s ≠ A := fun h8 => h1 (by
    rw [← h8]
    exact collinear_insert_of_mem_affineSpan_pair (AffineMap.lineMap_mem_affineSpan_pair _ _ _))
  have h8 : ∠ B A C ≠ π := fun h9 => h1 (by
    have h10 := EuclideanGeometry.collinear_of_angle_eq_pi h9
    rwa [Set.insert_comm] at h10)
  rw [EuclideanGeometry.angle, EuclideanGeometry.angle] at h3
  rw [EuclideanGeometry.angle] at h8
  set u := B -ᵥ A
  set w := C -ᵥ A
  set d := AffineMap.lineMap B C s -ᵥ A
  have h9 : d = (1 - s) • u + s • w := by
    simp only [d, u, w, AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add]
    module
  have h10 : u ≠ 0 := vsub_ne_zero.2 h5
  have h11 : w ≠ 0 := vsub_ne_zero.2 h6
  have h12 : d ≠ 0 := vsub_ne_zero.2 h7
  have h13 : InnerProductGeometry.angle d (-w) = InnerProductGeometry.angle d u := by
    rw [InnerProductGeometry.angle_neg_right, InnerProductGeometry.angle_comm d u]
    linarith
  unfold InnerProductGeometry.angle at h13
  have h14 := Real.arccos_injOn (abs_le.1 (abs_real_inner_div_norm_mul_norm_le_one d (-w)))
    (abs_le.1 (abs_real_inner_div_norm_mul_norm_le_one d u)) h13
  rw [norm_neg, inner_neg_right] at h14
  have h15 : ‖d‖ ≠ 0 := norm_ne_zero_iff.2 h12
  have h16 : ‖u‖ ≠ 0 := norm_ne_zero_iff.2 h10
  have h17 : ‖w‖ ≠ 0 := norm_ne_zero_iff.2 h11
  rw [div_eq_div_iff (mul_ne_zero h15 h17) (mul_ne_zero h15 h16)] at h14
  have h18 : inner ℝ w u = inner ℝ u w := real_inner_comm _ _
  have h19 : inner ℝ d u = (1 - s) * ‖u‖ ^ 2 + s * inner ℝ u w := by
    rw [h9, inner_add_left, real_inner_smul_left, real_inner_smul_left, real_inner_self_eq_norm_sq, h18]
  have h20 : inner ℝ d w = (1 - s) * inner ℝ u w + s * ‖w‖ ^ 2 := by
    rw [h9, inner_add_left, real_inner_smul_left, real_inner_smul_left, real_inner_self_eq_norm_sq]
  rw [h19, h20] at h14
  have h21 : inner ℝ u w + ‖u‖ * ‖w‖ ≠ 0 := by
    intro h22
    apply h8
    exact (InnerProductGeometry.inner_eq_neg_mul_norm_iff_angle_eq_pi h10 h11).1 (by linarith)
  have h22 : dist A B = ‖u‖ := by rw [dist_comm, dist_eq_norm_vsub]
  have h23 : dist A C = ‖w‖ := by rw [dist_comm, dist_eq_norm_vsub]
  rw [h22, h23, div_eq_iff h17] at h4
  have h24 : (1 - s) * ‖u‖ + s * ‖w‖ = 0 := by
    have h25 : ‖d‖ * (inner ℝ u w + ‖u‖ * ‖w‖) * ((1 - s) * ‖u‖ + s * ‖w‖) = 0 := by linear_combination -h14
    rcases mul_eq_zero.1 h25 with h26 | h26
    · exact absurd h26 (mul_ne_zero h15 h21)
    · exact h26
  have h25 : s = 3 := by
    rw [h4] at h24
    have h26 : ‖w‖ * ((3 / 2) - s * ((3 / 2) - 1)) = 0 := by linear_combination h24
    rcases mul_eq_zero.1 h26 with h27 | h27
    · exact absurd h27 h17
    · linarith
  subst h25
  rw [AffineMap.lineMap_apply]
  simp only [vsub_eq_sub, vadd_eq_add]
  module
<|/tool|>
<|A|>−3/2<|/A|><|endoftext|>
```

```record
stage: 11.13
lane: external_bisector_branch
seed: 349
source: sampler
tool: lean
kind: value
tokens: 1610
---
Given that the external bisector of angle $A$ meets the extension of $BC$, and $AB:AC=100:99$, what is the directed ratio $BD/DC$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ∈ line[ℝ, B, C]) (h3 : ∠ B A D + ∠ D A C = π) (h4 : dist A B / dist A C = 100 / 99) : D -ᵥ B = (-100 / 99 : ℝ) • (C -ᵥ D) := by
  obtain ⟨s, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h2
  have h5 : B ≠ A := fun h6 => h1 (by rw [h6, Set.insert_eq_of_mem (Set.mem_insert _ _)]; exact collinear_pair ℝ _ _)
  have h6 : C ≠ A := fun h7 => h1 (by rw [h7, Set.pair_comm, Set.insert_eq_of_mem (Set.mem_insert _ _)]; exact collinear_pair ℝ _ _)
  have h7 : AffineMap.lineMap B C s ≠ A := fun h8 => h1 (by
    rw [← h8]
    exact collinear_insert_of_mem_affineSpan_pair (AffineMap.lineMap_mem_affineSpan_pair _ _ _))
  have h8 : ∠ B A C ≠ π := fun h9 => h1 (by
    have h10 := EuclideanGeometry.collinear_of_angle_eq_pi h9
    rwa [Set.insert_comm] at h10)
  rw [EuclideanGeometry.angle, EuclideanGeometry.angle] at h3
  rw [EuclideanGeometry.angle] at h8
  set u := B -ᵥ A
  set w := C -ᵥ A
  set d := AffineMap.lineMap B C s -ᵥ A
  have h9 : d = (1 - s) • u + s • w := by
    simp only [d, u, w, AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add]
    module
  have h10 : u ≠ 0 := vsub_ne_zero.2 h5
  have h11 : w ≠ 0 := vsub_ne_zero.2 h6
  have h12 : d ≠ 0 := vsub_ne_zero.2 h7
  have h13 : InnerProductGeometry.angle d (-w) = InnerProductGeometry.angle d u := by
    rw [InnerProductGeometry.angle_neg_right, InnerProductGeometry.angle_comm d u]
    linarith
  unfold InnerProductGeometry.angle at h13
  have h14 := Real.arccos_injOn (abs_le.1 (abs_real_inner_div_norm_mul_norm_le_one d (-w)))
    (abs_le.1 (abs_real_inner_div_norm_mul_norm_le_one d u)) h13
  rw [norm_neg, inner_neg_right] at h14
  have h15 : ‖d‖ ≠ 0 := norm_ne_zero_iff.2 h12
  have h16 : ‖u‖ ≠ 0 := norm_ne_zero_iff.2 h10
  have h17 : ‖w‖ ≠ 0 := norm_ne_zero_iff.2 h11
  rw [div_eq_div_iff (mul_ne_zero h15 h17) (mul_ne_zero h15 h16)] at h14
  have h18 : inner ℝ w u = inner ℝ u w := real_inner_comm _ _
  have h19 : inner ℝ d u = (1 - s) * ‖u‖ ^ 2 + s * inner ℝ u w := by
    rw [h9, inner_add_left, real_inner_smul_left, real_inner_smul_left, real_inner_self_eq_norm_sq, h18]
  have h20 : inner ℝ d w = (1 - s) * inner ℝ u w + s * ‖w‖ ^ 2 := by
    rw [h9, inner_add_left, real_inner_smul_left, real_inner_smul_left, real_inner_self_eq_norm_sq]
  rw [h19, h20] at h14
  have h21 : inner ℝ u w + ‖u‖ * ‖w‖ ≠ 0 := by
    intro h22
    apply h8
    exact (InnerProductGeometry.inner_eq_neg_mul_norm_iff_angle_eq_pi h10 h11).1 (by linarith)
  have h22 : dist A B = ‖u‖ := by rw [dist_comm, dist_eq_norm_vsub]
  have h23 : dist A C = ‖w‖ := by rw [dist_comm, dist_eq_norm_vsub]
  rw [h22, h23, div_eq_iff h17] at h4
  have h24 : (1 - s) * ‖u‖ + s * ‖w‖ = 0 := by
    have h25 : ‖d‖ * (inner ℝ u w + ‖u‖ * ‖w‖) * ((1 - s) * ‖u‖ + s * ‖w‖) = 0 := by linear_combination -h14
    rcases mul_eq_zero.1 h25 with h26 | h26
    · exact absurd h26 (mul_ne_zero h15 h21)
    · exact h26
  have h25 : s = 100 := by
    rw [h4] at h24
    have h26 : ‖w‖ * ((100 / 99) - s * ((100 / 99) - 1)) = 0 := by linear_combination h24
    rcases mul_eq_zero.1 h26 with h27 | h27
    · exact absurd h27 h17
    · linarith
  subst h25
  rw [AffineMap.lineMap_apply]
  simp only [vsub_eq_sub, vadd_eq_add]
  module
<|/tool|>
<|A|>−100/99<|/A|><|endoftext|>
```

```lane
stage: 11.13
lane: recover_side_ratio
tool: lean
kind: value
type: expr
read: $0:$1 => $0 / $1
hole-type: ℝ
op: bisector_side_ratio(n1, n2)
```

```record
stage: 11.13
lane: recover_side_ratio
seed: 5
source: sampler
tool: lean
kind: value
tokens: 673
---
If angle bisector $AD$ divides $BC$ into $BD=900$ and $DC=1,000$, calculate the side ratio $AB:AC$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : Sbtw ℝ B D C) (h3 : ∠ B A D = ∠ D A C) (h4 : dist B D = 900) (h5 : dist D C = 1000) : dist A B / dist A C = 9 / 10 := by
  have h6 : ¬ Collinear ℝ {A, D, B} := fun h7 => h1 (collinear_insert_of_mem_affineSpan_pair (affineSpan_pair_le_of_mem_of_mem h2.wbtw.mem_affineSpan (left_mem_affineSpan_pair ℝ B C) (h7.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h2.ne_left)))
  have h7 := EuclideanGeometry.law_sin A D B
  have h8 := EuclideanGeometry.law_sin A D C
  have h9 := EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h2.angle₁₂₃_eq_pi
  rw [show ∠ A D C = π - ∠ A D B by linarith [EuclideanGeometry.angle_comm B D A], Real.sin_pi_sub, EuclideanGeometry.angle_comm C A D, ← h3] at h8
  have h10 : Real.sin (∠ A D B) * (dist D B * dist C A - dist D C * dist B A) = 0 := by linear_combination dist C A * h7 - dist B A * h8
  have h11 : dist B D * dist A C = dist D C * dist A B := by
    rcases mul_eq_zero.1 h10 with h12 | h12
    · exact absurd h12 (EuclideanGeometry.sin_pos_of_not_collinear h6).ne'
    · rw [dist_comm B D, dist_comm A C, dist_comm A B]
      linarith
  have h13 : A ≠ C := fun h14 => h1 (by rw [h14, Set.insert_eq_of_mem (by simp)]; exact collinear_pair ℝ B C)
  rw [h4, h5] at h11
  rw [div_eq_iff (dist_ne_zero.2 h13)]
  linarith
<|/tool|>
<|A|>9:10<|/A|><|endoftext|>
```

```record
stage: 11.13
lane: recover_side_ratio
seed: 288
source: sampler
tool: lean
kind: value
tokens: 679
---
$AD$ bisects angle $A$ and meets $BC$ so that $BD=990$ and $DC=1,000$. Recover $AB:AC$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : Sbtw ℝ B D C) (h3 : ∠ B A D = ∠ D A C) (h4 : dist B D = 990) (h5 : dist D C = 1000) : dist A B / dist A C = 99 / 100 := by
  have h6 : ¬ Collinear ℝ {A, D, B} := fun h7 => h1 (collinear_insert_of_mem_affineSpan_pair (affineSpan_pair_le_of_mem_of_mem h2.wbtw.mem_affineSpan (left_mem_affineSpan_pair ℝ B C) (h7.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h2.ne_left)))
  have h7 := EuclideanGeometry.law_sin A D B
  have h8 := EuclideanGeometry.law_sin A D C
  have h9 := EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h2.angle₁₂₃_eq_pi
  rw [show ∠ A D C = π - ∠ A D B by linarith [EuclideanGeometry.angle_comm B D A], Real.sin_pi_sub, EuclideanGeometry.angle_comm C A D, ← h3] at h8
  have h10 : Real.sin (∠ A D B) * (dist D B * dist C A - dist D C * dist B A) = 0 := by linear_combination dist C A * h7 - dist B A * h8
  have h11 : dist B D * dist A C = dist D C * dist A B := by
    rcases mul_eq_zero.1 h10 with h12 | h12
    · exact absurd h12 (EuclideanGeometry.sin_pos_of_not_collinear h6).ne'
    · rw [dist_comm B D, dist_comm A C, dist_comm A B]
      linarith
  have h13 : A ≠ C := fun h14 => h1 (by rw [h14, Set.insert_eq_of_mem (by simp)]; exact collinear_pair ℝ B C)
  rw [h4, h5] at h11
  rw [div_eq_iff (dist_ne_zero.2 h13)]
  linarith
<|/tool|>
<|A|>99:100<|/A|><|endoftext|>
```

```lane
stage: 11.13
lane: recover_total
tool: lean
kind: value
type: expr
hole-type: ℝ
op: bisector_scaled_total(n1, n2, n3)
```

```record
stage: 11.13
lane: recover_total
seed: 6
source: sampler
tool: lean
kind: value
tokens: 160
---
Given an angle bisector splits $BC$ in ratio $99:100$ with scale factor $q=10$, obtain the full length $BC$.
<|tool|>lean
import Mathlib
theorem t (B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B D C) (h2 : dist B D = 99 * 10) (h3 : dist D C = 100 * 10) : dist B C = 1990 := by
  rw [← h1.wbtw.dist_add_dist, h2, h3]
  norm_num
<|/tool|>
<|A|>1,990<|/A|><|endoftext|>
```

```record
stage: 11.13
lane: recover_total
seed: 168
source: sampler
tool: lean
kind: value
tokens: 161
---
Suppose an angle bisector splits $BC$ in ratio $100:99$ with scale factor $q=10$, what is the full length $BC$.
<|tool|>lean
import Mathlib
theorem t (B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B D C) (h2 : dist B D = 100 * 10) (h3 : dist D C = 99 * 10) : dist B C = 1990 := by
  rw [← h1.wbtw.dist_add_dist, h2, h3]
  norm_num
<|/tool|>
<|A|>1,990<|/A|><|endoftext|>
```

```lane
stage: 11.13
lane: split_side
tool: lean
kind: value
type: record
read: $0, $1 => ($0, $1)
hole-type: ℝ ; ℝ
op: bisector_split(n1, n2, n3)
```

```record
stage: 11.13
lane: split_side
seed: 2
source: beside
tool: lean
kind: value
note: §8 B-2: no draw is a triangle (BC = AB + AC); AB, AC, BC=100, 100, 200 are changed to 300, 200, 400
tokens: 647
---
In triangle $ABC$, angle bisector $AD$ hits $BC$. If $AB=300$, $AC=200$, and $BC=400$, obtain $BD,DC$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : Sbtw ℝ B D C) (h3 : ∠ B A D = ∠ D A C) (h4 : dist A B = 300) (h5 : dist A C = 200) (h6 : dist B C = 400) : dist B D = 240 ∧ dist D C = 160 := by
  have h7 : ¬ Collinear ℝ {A, D, B} := fun h8 => h1 (collinear_insert_of_mem_affineSpan_pair (affineSpan_pair_le_of_mem_of_mem h2.wbtw.mem_affineSpan (left_mem_affineSpan_pair ℝ B C) (h8.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h2.ne_left)))
  have h8 := EuclideanGeometry.law_sin A D B
  have h9 := EuclideanGeometry.law_sin A D C
  have h10 := EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h2.angle₁₂₃_eq_pi
  rw [show ∠ A D C = π - ∠ A D B by linarith [EuclideanGeometry.angle_comm B D A], Real.sin_pi_sub, EuclideanGeometry.angle_comm C A D, ← h3] at h9
  have h11 : Real.sin (∠ A D B) * (dist D B * dist C A - dist D C * dist B A) = 0 := by linear_combination dist C A * h8 - dist B A * h9
  have h12 : dist B D * dist A C = dist D C * dist A B := by
    rcases mul_eq_zero.1 h11 with h13 | h13
    · exact absurd h13 (EuclideanGeometry.sin_pos_of_not_collinear h7).ne'
    · rw [dist_comm B D, dist_comm A C, dist_comm A B]
      linarith
  rw [h4, h5] at h12
  have h14 := h2.wbtw.dist_add_dist
  constructor <;> linarith
<|/tool|>
<|A|>240, 160<|/A|><|endoftext|>
```

```lane
stage: 11.13
lane: bisector_valid_check
tool: lean
kind: verdict
type: valid split => label
type: reject split => label
op: bisector_split_verdict(n1, n2, n3, n4)
```

```record
stage: 11.13
lane: bisector_valid_check
seed: 20
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-2: the old lane never draws a reject and no draw is a triangle (BD + DC = AB + AC); BD=300, DC=200 are changed to 250, 150
tokens: 660
---
Segment $AD$ divides $BC$ into $BD=250$ and $DC=150$, with $AB=300$ and $AC=200$. Work out whether this split is consistent with an angle bisector.
<|tool|>lean
import Mathlib
open EuclideanGeometry
theorem t : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ Sbtw ℝ B D C ∧ ∠ B A D = ∠ D A C ∧ dist A B = 300 ∧ dist A C = 200 ∧ dist B D = 250 ∧ dist D C = 150 := by
  rintro ⟨A, B, C, D, h1, h2, h3, h4, h5, h6, h7⟩
  have h8 : ¬ Collinear ℝ {A, D, B} := fun h9 => h1 (collinear_insert_of_mem_affineSpan_pair (affineSpan_pair_le_of_mem_of_mem h2.wbtw.mem_affineSpan (left_mem_affineSpan_pair ℝ B C) (h9.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h2.ne_left)))
  have h9 := EuclideanGeometry.law_sin A D B
  have h10 := EuclideanGeometry.law_sin A D C
  have h11 := EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h2.angle₁₂₃_eq_pi
  rw [show ∠ A D C = Real.pi - ∠ A D B by linarith [EuclideanGeometry.angle_comm B D A], Real.sin_pi_sub, EuclideanGeometry.angle_comm C A D, ← h3] at h10
  have h12 : Real.sin (∠ A D B) * (dist D B * dist C A - dist D C * dist B A) = 0 := by linear_combination dist C A * h9 - dist B A * h10
  have h13 : dist B D * dist A C = dist D C * dist A B := by
    rcases mul_eq_zero.1 h12 with h14 | h14
    · exact absurd h14 (EuclideanGeometry.sin_pos_of_not_collinear h8).ne'
    · rw [dist_comm B D, dist_comm A C, dist_comm A B]
      linarith
  rw [h4, h5, h6, h7] at h13
  norm_num at h13
<|/tool|>
<|A|>reject split<|/A|><|endoftext|>
```

```lane
stage: 11.13
lane: reject_ratio_mismatch
tool: lean
kind: verdict
type: valid split => label
type: reject split => label
op: bisector_split_verdict(n3, n4, n1, n2)
```

```record
stage: 11.13
lane: reject_ratio_mismatch
seed: 4
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-2: the old lane never draws a valid split and no draw is a triangle (BD + DC > AB + AC); BD=400, DC=200 are changed to 240, 160
tokens: 2137
---
A claimed angle bisector has $AB=300$, $AC=200$, $BD=240$, and $DC=160$. Obtain the claim.
<|tool|>lean
import Mathlib
open EuclideanGeometry
theorem t : ∃ A B C D : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ Sbtw ℝ B D C ∧ ∠ B A D = ∠ D A C ∧ dist A B = 300 ∧ dist A C = 200 ∧ dist B D = 240 ∧ dist D C = 160 := by
  obtain ⟨c, k1, k2⟩ : ∃ c : ℝ, 0 < c ∧ c ^ 2 = 3 / 8 := ⟨√(3 / 8), Real.sqrt_pos.2 (by norm_num), Real.sq_sqrt (by norm_num)⟩
  obtain ⟨s, k3, k4⟩ : ∃ s : ℝ, 0 < s ∧ s ^ 2 = 5 / 8 := ⟨√(5 / 8), Real.sqrt_pos.2 (by norm_num), Real.sq_sqrt (by norm_num)⟩
  have k5 : ∀ x y : ℝ, ‖(!₂[x, y] : EuclideanSpace ℝ (Fin 2))‖ = √(x ^ 2 + y ^ 2) := by
    intro x y
    simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
  have k6 : ∀ x y z w : ℝ, inner ℝ (!₂[x, y] : EuclideanSpace ℝ (Fin 2)) !₂[z, w] = x * z + y * w := by
    intro x y z w
    simp [PiLp.inner_apply, Fin.sum_univ_two]
    ring
  have k7 : (!₂[300 * c, 300 * s] : EuclideanSpace ℝ (Fin 2)) ≠ !₂[200 * c, -(200 * s)] := by
    intro k8
    have k9 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) k8
    simp at k9
    nlinarith
  have k8 : (!₂[2 * 300 * 200 * c / (300 + 200), 0] : EuclideanSpace ℝ (Fin 2)) = AffineMap.lineMap !₂[300 * c, 300 * s] !₂[200 * c, -(200 * s)] (3 / 5 : ℝ) := by
    ext i
    fin_cases i <;> simp [AffineMap.lineMap_apply] <;> ring
  have g1 : ¬ Collinear ℝ {(0 : EuclideanSpace ℝ (Fin 2)), !₂[300 * c, 300 * s], !₂[200 * c, -(200 * s)]} := by
    intro k9
    obtain ⟨v, k10⟩ := (collinear_iff_of_mem (p₀ := (0 : EuclideanSpace ℝ (Fin 2))) (by simp)).1 k9
    obtain ⟨m, k11⟩ := k10 !₂[300 * c, 300 * s] (by simp)
    obtain ⟨n, k12⟩ := k10 !₂[200 * c, -(200 * s)] (by simp)
    have e1 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) k11
    have e2 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) k11
    have e3 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) k12
    have e4 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) k12
    simp at e1 e2 e3 e4
    have e5 : 300 * c * -(200 * s) - 300 * s * (200 * c) = 0 := by
      rw [e1, e2, e3, e4]
      ring
    nlinarith [mul_pos k1 k3]
  have g2 : Sbtw ℝ (!₂[300 * c, 300 * s] : EuclideanSpace ℝ (Fin 2)) !₂[2 * 300 * 200 * c / (300 + 200), 0] !₂[200 * c, -(200 * s)] := by
    rw [k8]
    exact sbtw_lineMap_iff.2 ⟨k7, by norm_num, by norm_num⟩
  have g3 : ∠ (!₂[300 * c, 300 * s] : EuclideanSpace ℝ (Fin 2)) 0 !₂[2 * 300 * 200 * c / (300 + 200), 0] = ∠ (!₂[2 * 300 * 200 * c / (300 + 200), 0] : EuclideanSpace ℝ (Fin 2)) 0 !₂[200 * c, -(200 * s)] := by
    simp only [EuclideanGeometry.angle, vsub_eq_sub, sub_zero, InnerProductGeometry.angle, k5, k6]
    congr 1
    rw [show (300 * c) ^ 2 + (300 * s) ^ 2 = 300 ^ 2 by nlinarith, show (200 * c) ^ 2 + (-(200 * s)) ^ 2 = 200 ^ 2 by nlinarith, Real.sqrt_sq (by norm_num), Real.sqrt_sq (by norm_num), show (2 * 300 * 200 * c / (300 + 200)) ^ 2 + 0 ^ 2 = (2 * 300 * 200 * c / (300 + 200)) ^ 2 by ring, Real.sqrt_sq (by positivity)]
    field_simp
    ring
  have dAB : dist (0 : EuclideanSpace ℝ (Fin 2)) !₂[300 * c, 300 * s] = 300 := by
    rw [dist_comm, dist_zero_right, k5, show (300 * c) ^ 2 + (300 * s) ^ 2 = 300 ^ 2 by nlinarith, Real.sqrt_sq (by norm_num)]
  have dAC : dist (0 : EuclideanSpace ℝ (Fin 2)) !₂[200 * c, -(200 * s)] = 200 := by
    rw [dist_comm, dist_zero_right, k5, show (200 * c) ^ 2 + (-(200 * s)) ^ 2 = 200 ^ 2 by nlinarith, Real.sqrt_sq (by norm_num)]
  have dBC : dist (!₂[300 * c, 300 * s] : EuclideanSpace ℝ (Fin 2)) !₂[200 * c, -(200 * s)] = 400 := by
    rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]
    simp [Fin.sum_univ_two, Real.dist_eq, sq_abs]
    nlinarith [k2, k4]
  have dBD : dist (!₂[300 * c, 300 * s] : EuclideanSpace ℝ (Fin 2)) !₂[2 * 300 * 200 * c / (300 + 200), 0] = 240 := by
    rw [k8, dist_left_lineMap, dBC]
    norm_num
  have dDC : dist (!₂[2 * 300 * 200 * c / (300 + 200), 0] : EuclideanSpace ℝ (Fin 2)) !₂[200 * c, -(200 * s)] = 160 := by
    rw [k8, dist_lineMap_right, dBC]
    norm_num
  exact ⟨0, _, _, _, g1, g2, g3, dAB, dAC, dBD, dDC⟩
<|/tool|>
<|A|>valid split<|/A|><|endoftext|>
```

## 6. Contract check

Each op reads the numbers in question order; an op line's predicate picks the op by the question's wording or the
count of numbers (a ratio `p/q` is two numbers, a whole ratio one). The verdict ops decide the label themselves and
refuse a guess that names the other label. No lane has a hidden choice: the figure hypotheses that a proof needs (the
cevians on lines, the transversal's collinearity, the median's betweenness) are in the statement.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Single-label verdict lanes draw one label under their own template: 11.1 `ceva_check_valid` (56/56), `ceva_reject_product` (47/47); 11.2 `menelaus_check_valid` (56/56), `menelaus_reject_product` (47/47); 11.3 `centroid_valid_check` (47/47), `reject_wrong_ratio_direction` (53/53); 11.8 `validate_ptolemy` (47/47), `reject_noncyclic_claim` (53/53); 11.9 `validate_median_formula` (42/42), `reject_impossible_median` (47/47), `reject_nonmedian_claim` (53/53); 11.13 `bisector_valid_check` (47/47), `reject_ratio_mismatch` (53/53). The sibling draws both labels under one template; the verdict ops (`ceva_verdict`, `menelaus_verdict`, `centroid_verdict`, `ptolemy_verdict`, `median_length_verdict`, `median_possible_verdict`, `median_claim_verdict`, `bisector_split_verdict`) state both outcomes. | census seeds 1-400; W-G11 harness: every census draw and both exemplar polarities kernel-checked | blocks |
| B-2 | 11.13 draws no triangle: `split_side` has BC = AB + AC on 53/53 draws, `bisector_valid_check` and `reject_ratio_mismatch` have BD + DC ≥ AB + AC on 47/47 and 53/53. A faithful statement is vacuous; the ops refuse every draw (`form no triangle`). The sibling draws AB, AC, BC with \|AB − AC\| < BC < AB + AC. | census seeds 1-400; harness: 153/153 refused with op_arg_type | blocks |
| B-3 | 11.1 `ceva_unit_ratio_boundary` states BD = DC and CE = EA and asks AF/FB: 1 on 47/47 draws. The instance is a `ceva_missing_ratio` draw with both ratios 1. | census seeds 1-400 | blocks |
| B-4 | 11.2 `menelaus_unit_boundary` states BD = DC and CE = EA for a transversal: D and E are midpoints, DE ∥ AB, and no transversal meets AB, so the premise has no figure and every AF/FB proves. The DSL answer 1 (47/47) names no figure. | lean/p/none_evidence.lean theorem m7: the premise proves False (errors=0) | blocks |
| B-5 | Label lanes: the answer names a method, a precondition or a construction, not a value. 11.1 `ceva_reject_sideline_precondition` (47/47), 11.2 `menelaus_reject_noncollinear_precondition` (47/47), 11.8 `reject_missing_cyclic_precondition` (47/47) and `square_ptolemy_check` (47/47), 11.9 `midpoint_precondition_branch` (47/47), 11.10 `equal_mass_boundary` (47/47) and `reject_zero_mass` (53/53), 11.13 `construct_bisector` (55/55) and `reject_zero_side` (47/47). No Lean statement pins a method name (STYLE §6.2). | census seeds 1-400 | blocks |
| B-6 | 11.3 `reject_off_median_point` states that G lies off every median, so the label is fixed by the wording (47/47). | census seeds 1-400 | blocks |
| B-7 | 11.8 `rectangle_diagonal` asks BD of a rectangle and states AC: the answer is the stated diagonal on 56/56 draws. | census seeds 1-400 | blocks |
| B-8 | 11.10 `recover_masses` asks for "a mass ratio compatible" with two side ratios: every positive multiple is compatible, and the DSL answer picks one representative the question does not fix (a non-unique target). The sibling asks for the masses in lowest terms (`normalize_masses` already does). | census seeds 1-400 | blocks |
| B-9 | 11.10 `reject_unbalanced_ratio` states the ratio the masses require and a different claimed ratio (47/47, one label): the verdict compares two stated numbers. | census seeds 1-400 | blocks |
| B-10 | 11.13 `external_bisector_branch` draws AB:AC = 1:1 on 6/47 draws: the external bisector is parallel to BC, so no D exists and the DSL answer −1/1 names no point. Dropped by `degenerate:`. | census seeds 1-400; the op refuses AB = AC | does not block |
| B-11 | 11.2 Menelaus record lanes draw BD/DC = CE/EA = 1 (`menelaus_directed_sign_branch` 1/55, `menelaus_missing_ratio` 2/53): no transversal, as B-4. Dropped by `degenerate:`. | census seeds 1-400; `menelaus_af` refuses it | does not block |
| B-12 | Small instance pools (D-83): 11.3 (4-11 instances per lane), 11.8 (4), 11.9 (5), 11.10 (5, `normalize_masses` 14), 11.13 (5-6). The sibling draws more instances. | census seeds 1-400 (instances = distinct number tuples) | does not block |
| B-13 | 11.8 `validate_ptolemy` and `reject_noncyclic_claim` write the lengths as comma lists (`$600,800,960,280$`, `$1,000,800$`): 16/47 and 13/53 draws read ambiguously (a thousands separator or a list). The sibling names each length (AB = …). | W-G11 harness: unreadable on those draws | does not block |
| B-14 | 11.1 and 11.2 draw the same ratio triples at the same seeds (one shared instance list), and query-bank grammar ("Recover the claim.", "Give the claim."). | census seeds 1-400 | does not block |
| B-15 | Kept coincidences: the computed answer equals a printed number. 11.8 `missing_diagonal` BD = the printed BC on 40/53 admitted draws and `recover_side` CD = the printed BD on 12/42 (the generator's 4 quadrilaterals); 11.1 and 11.2 `recover_first_ratio` on 3/42 (AF/FB = 1/(CE/EA)², so BD/DC = CE/EA). The value is computed, not copied by the statement; the sibling draws more quadrilaterals. | AFTER admission seeds 1-400, compare_admission.py leak column, hand-read | does not block |

## 9. Conventions

- A cevian or a transversal may meet a side's extension, so D, E, F are on lines and every ratio is a ratio of distances (magnitudes). The directed ratio of 11.13's external bisector is the scalar of `D -ᵥ B = r • (C -ᵥ D)`, written `(?1 : ℝ)` so the hole is real (without the ascription `-3 / 2` elaborates in ℤ).
- The external bisector is `∠ B A D + ∠ D A C = π`, the line through A making equal angles with AB and with the extension of CA. Rejected: `∠ B A D = ∠ D A E` with E the reflection of C through A (one more point and hypothesis, the same proof).
- A verdict that a configuration exists is an `∃` statement with its witness in the proof; a verdict about every configuration with given data (`centroid_verdict`, `median_length_verdict`, `median_claim_verdict`) has binders, and the op writes the witness theorem `w` (STYLE §5.3).

## 10. Open questions for the maintainer

- Small instance pools (§8 B-12) are kept as records and reported; a ruling that a lane with ≤ 6 instances is `beside` would move them.
- 11.13 `external_bisector_branch` states the external bisector by the angle sum π (§9); a ruling for the reflected-point form would change the statement, not the answer.

## 11. Not verified

- `lint_records.py` on this file: see the gate file EVIDENCE N5 (W-G11).
- Lean: every admitted draw's record and its `u`/`ht` (and `w`, `r1`, `r2` where the op writes them) were checked on the 3070 by admission; the beside records were checked by the linter's Lean pass and by the W-G11 harness.
- Review-only rules of STYLE §10: that each statement says what the question says (the faithfulness of a hypothesis such as `Wbtw ℝ A G M` for "G lies on median AM") is read by a reviewer, not checked.
- No sibling generator exists for any `beside` row; each beside record is a design exemplar (STYLE §6.3).
