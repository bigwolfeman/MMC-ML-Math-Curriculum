# Trace family: geometry.circle_strategy (band 10: inscribed angles, cyclic quadrilaterals, tangents, power of a point)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-08, W-G10); the `lint_records.py` result is in §11.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-G10 (Spec 03 stage building, T-703). Date: 2026-10-08. Measured at `a5a25a8` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is a Lean op lane (STYLE v3.0 §8.5) over the
circle ops of `ops/lean_geometry.py`: the inscribed-angle, tangent-chord and
cyclic-quadrilateral ops (arcs as oriented central angles), the chord,
tangent-secant and two-secant figures, the equal-tangent figures and the
radical-axis verdicts.

**Result.** 56 lanes. 27 `record`, 17 `beside`, 12 `none`. Admission at seeds 1-400
kernel-checks every admitted draw of every record lane on the 3070 (the
numbers are in the W-G10 gate file, N4).

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 10.1 | inscribed angle | `inscribed_angle_10_1` (`InscribedAngleGenerator`) | an inscribed angle and its arc: `Sphere.oangle_center_eq_two_zsmul_oangle` |
| 10.2 | cyclic quadrilateral | `cyclic_quadrilateral_10_2` (`CyclicQuadrilateralGenerator`) | opposite angles of a cyclic quadrilateral are supplementary |
| 10.3 | tangent-chord angle | `tangent_chord_angle_10_3` (`TangentChordAngleGenerator`) | the angle between a tangent and a chord is half its arc |
| 10.4 | intersecting chords | `chord_intersection_power_10_4` (`ChordIntersectionPowerGenerator`) | `PA·PB = PC·PD` inside the circle |
| 10.5 | tangent and secant | `secant_tangent_power_10_5` (`SecantTangentPowerGenerator`) | `PT² = PA·PB` from an outside point |
| 10.6 | equal tangents | `tangent_lengths_equal_10_6` (`TangentLengthsEqualGenerator`) | the two tangents from a point are equal |
| 10.7 | radical axis | `radical_axis_power_10_7` (`RadicalAxisPowerGenerator`) | equal powers to two circles |

```coverage
module: geometry/circle_strategy.py
stage | lane | tool | status | note
10.1 | angle_from_arc | lean | record | 20 answers, modal 15%; over 512: Mathlib states the inscribed angle theorem only for oriented angles (`Sphere.oangle_center_eq_two_zsmul_oangle`, an equation of `2 •` angles mod 2π); halving it needs the sign hypothesis and `Real.Angle.two_zsmul_eq_iff`, and the unoriented answer needs `angle_eq_abs_oangle_toReal`; `u` builds the figure on the unit circle
10.1 | near_semicircle_angle | lean | record | 3 answers, modal 47%; over 512: Mathlib states the inscribed angle theorem only for oriented angles (`Sphere.oangle_center_eq_two_zsmul_oangle`, an equation of `2 •` angles mod 2π); halving it needs the sign hypothesis and `Real.Angle.two_zsmul_eq_iff`, and the unoriented answer needs `angle_eq_abs_oangle_toReal`; `u` builds the figure on the unit circle
10.1 | same_arc_equal_angles | lean | record | 23 answers, modal 17%; over 512: Mathlib states the inscribed angle theorem only for oriented angles (`Sphere.oangle_center_eq_two_zsmul_oangle`, an equation of `2 •` angles mod 2π); halving it needs the sign hypothesis and `Real.Angle.two_zsmul_eq_iff`, and the unoriented answer needs `angle_eq_abs_oangle_toReal`; `u` builds the figure on the unit circle
10.1 | arc_from_angle | lean | record | 37 answers, modal 9%; over 512: as angle_from_arc, and the asked arc is the `toIcoMod` value of an oriented angle
10.1 | recover_major_arc | lean | record | 30 answers, modal 13%; over 512: as angle_from_arc, and the asked arc is the `toIcoMod` value of an oriented angle
10.1 | diameter_right_angle | lean | none | constant answer 90° on 47/47 draws; fold into angle_from_arc (§8 B-2)
10.1 | validate_inscribed_angle | lean | beside | one label on 42/42 draws (§8 B-1); over 512: Mathlib states the inscribed angle theorem only for oriented angles (`Sphere.oangle_center_eq_two_zsmul_oangle`, an equation of `2 •` angles mod 2π); halving it needs the sign hypothesis and `Real.Angle.two_zsmul_eq_iff`, and the unoriented answer needs `angle_eq_abs_oangle_toReal`; `u` builds the figure on the unit circle
10.1 | reject_wrong_arc | lean | beside | one label on 55/55 draws (§8 B-1); over 512: Mathlib states the inscribed angle theorem only for oriented angles (`Sphere.oangle_center_eq_two_zsmul_oangle`, an equation of `2 •` angles mod 2π); halving it needs the sign hypothesis and `Real.Angle.two_zsmul_eq_iff`, and the unoriented answer needs `angle_eq_abs_oangle_toReal`; `u` builds the figure on the unit circle
10.2 | opposite_angle | lean | record | `degenerate:` drops the right angle, whose supplement is itself (2/53, §8 B-16); 25 answers, modal 10%; over 512: Mathlib's cyclic fact is `Cospherical.two_zsmul_oangle_eq` (an equation of `2 •` oriented angles); the supplementary unoriented angle needs the side hypothesis (`SOppSide.oangle_sign_eq_neg`) and a cosine step, and `u` builds the isosceles figure
10.2 | recover_angle_a | lean | record | `degenerate:` drops the right angle (2/42, §8 B-16); 24 answers, modal 12%; over 512: Mathlib's cyclic fact is `Cospherical.two_zsmul_oangle_eq` (an equation of `2 •` oriented angles); the supplementary unoriented angle needs the side hypothesis (`SOppSide.oangle_sign_eq_neg`) and a cosine step, and `u` builds the isosceles figure
10.2 | recover_missing_angle | lean | record | `degenerate:` drops the right angle (3/53, §8 B-16); 25 answers, modal 12%; over 512: Mathlib's cyclic fact is `Cospherical.two_zsmul_oangle_eq` (an equation of `2 •` oriented angles); the supplementary unoriented angle needs the side hypothesis (`SOppSide.oangle_sign_eq_neg`) and a cosine step, and `u` builds the isosceles figure
10.2 | converse_cyclic_check | lean | beside | one label on 47/47 draws (§8 B-1); over 512: Mathlib's cyclic fact is `Cospherical.two_zsmul_oangle_eq` (an equation of `2 •` oriented angles); the supplementary unoriented angle needs the side hypothesis (`SOppSide.oangle_sign_eq_neg`) and a cosine step, and `u` builds the isosceles figure
10.2 | reject_noncyclic_angles | lean | beside | one label on 47/47 draws (§8 B-1); over 512: Mathlib's cyclic fact is `Cospherical.two_zsmul_oangle_eq` (an equation of `2 •` oriented angles); the supplementary unoriented angle needs the side hypothesis (`SOppSide.oangle_sign_eq_neg`) and a cosine step, and `u` builds the isosceles figure
10.2 | validate_supplementary | lean | beside | one label on 56/56 draws (§8 B-1); over 512: Mathlib's cyclic fact is `Cospherical.two_zsmul_oangle_eq` (an equation of `2 •` oriented angles); the supplementary unoriented angle needs the side hypothesis (`SOppSide.oangle_sign_eq_neg`) and a cosine step, and `u` builds the isosceles figure
10.2 | validate_pair_bd | lean | beside | one label on 55/55 draws (§8 B-1); over 512: Mathlib's cyclic fact is `Cospherical.two_zsmul_oangle_eq` (an equation of `2 •` oriented angles); the supplementary unoriented angle needs the side hypothesis (`SOppSide.oangle_sign_eq_neg`) and a cosine step, and `u` builds the isosceles figure
10.2 | reject_pair_bd | lean | beside | one label on 47/47 draws (§8 B-1); over 512: Mathlib's cyclic fact is `Cospherical.two_zsmul_oangle_eq` (an equation of `2 •` oriented angles); the supplementary unoriented angle needs the side hypothesis (`SOppSide.oangle_sign_eq_neg`) and a cosine step, and `u` builds the isosceles figure
10.3 | angle_from_arc | lean | record | 20 answers, modal 15%; over 512: Mathlib has no tangent-chord angle lemma; the proof builds it from the tangent-radius right angle and the isosceles base angle (`Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left`), then halves it as in 10.1
10.3 | near_diameter_tangent | lean | record | 2 answers, modal 58% (§8 B-13); over 512: Mathlib has no tangent-chord angle lemma; the proof builds it from the tangent-radius right angle and the isosceles base angle (`Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left`), then halves it as in 10.1
10.3 | opposite_arc_angle | lean | record | 20 answers, modal 13%; over 512: Mathlib has no tangent-chord angle lemma; the proof builds it from the tangent-radius right angle and the isosceles base angle (`Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left`), then halves it as in 10.1
10.3 | arc_from_angle | lean | record | 37 answers, modal 9%; over 512: Mathlib has no tangent-chord angle lemma; the proof builds it from the tangent-radius right angle and the isosceles base angle (`Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left`), then halves it as in 10.1
10.3 | minor_arc_from_tangent | lean | record | 32 answers, modal 11%; over 512: Mathlib has no tangent-chord angle lemma; the proof builds it from the tangent-radius right angle and the isosceles base angle (`Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left`), then halves it as in 10.1
10.3 | recover_chord_arc_pair | lean | record | 22 answers, modal 17%; over 512: Mathlib has no tangent-chord angle lemma; the proof builds it from the tangent-radius right angle and the isosceles base angle (`Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left`), then halves it as in 10.1
10.3 | validate_tangent_chord | lean | beside | one label on 53/53 draws (§8 B-1); over 512: Mathlib has no tangent-chord angle lemma; the proof builds it from the tangent-radius right angle and the isosceles base angle (`Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left`), then halves it as in 10.1
10.3 | reject_wrong_tangent_angle | lean | beside | one label on 42/42 draws (§8 B-1); over 512: Mathlib has no tangent-chord angle lemma; the proof builds it from the tangent-radius right angle and the isosceles base angle (`Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left`), then halves it as in 10.1
10.4 | intersecting_chords | lean | record | `degenerate:` drops a draw whose answer PD is a given segment (16/53, §8 B-16); 28 answers, modal 11%
10.4 | fractional_segment | lean | record | 3 answers, modal 38%
10.4 | recover_product | lean | record | `degenerate:` drops a unit segment, where the product is the other segment (7/47, §8 B-16); 28 answers, modal 10%
10.4 | solve_first_segment | lean | record | `degenerate:` drops a draw whose answer PA is a given segment (13/56, §8 B-16); 7 answers, modal 30%
10.4 | equal_chord_halves | lean | none | the answer is the given segment on 42/42 draws; fold into intersecting_chords (§8 B-3)
10.4 | near_boundary_chord | lean | none | PA = PC = 1, so PD is the given PB on 47/47 draws; fold into intersecting_chords (§8 B-3)
10.4 | validate_chord_product | lean | beside | one label on 47/47 draws (§8 B-1); over 512: as reject_chord_product
10.4 | reject_chord_product | lean | beside | one label on 53/53 draws (§8 B-1); over 512: the valid polarity builds the four points on a circle and proves them cospherical with the two straight angles at P; Mathlib has no lemma that builds two chords with given segments
10.5 | secant_from_tangent | lean | record | `degenerate:` drops PT = PA (13/56, §8 B-4); 4 answers, modal 41%
10.5 | tangent_from_secant | lean | record | `degenerate:` drops PA = PB (12/53, §8 B-4); 3 answers, modal 40%
10.5 | recover_near_segment | lean | record | `degenerate:` drops PT = PB (6/47, §8 B-4); 5 answers, modal 30%
10.5 | compare_two_secants | lean | record | `degenerate:` drops PA = PB (12/47, §8 B-4) and the unit product `1·100` (7/47, §8 B-16); 3 answers, modal 43%
10.5 | unit_near_segment | lean | none | constant answer 10 on 55/55 draws (PA=1, PB=100); fold into tangent_from_secant (§8 B-5)
10.5 | whole_from_fractional_power | lean | none | constant answer 25 on 47/47 draws (PT=10, PA=4); fold into secant_from_tangent (§8 B-5)
10.5 | validate_secant_tangent | lean | beside | one label on 53/53 draws; 15 of them are no secant (§8 B-1, B-4); over 512: as reject_bad_tangent
10.5 | reject_bad_tangent | lean | beside | one label on 42/42 draws (§8 B-1, B-4); over 512: the valid polarity builds the circle through A, B and T and proves the tangency from the power of P; Mathlib has no lemma that builds a tangent and a secant of given lengths
10.6 | recover_base | lean | record | `degenerate:` drops perimeters with no figure (23/56, §8 B-7); 13 answers, modal 12%
10.6 | recover_tangent_from_perimeter | lean | record | `degenerate:` drops perimeters with no figure (13/42, §8 B-7); 20 answers, modal 21%
10.6 | equal_tangents | lean | beside | 28/53 draws have AB ≥ 2·PA, no figure (§8 B-6)
10.6 | construct_radius_check | lean | none | the answer PB is the given PA on 47/47 draws (§8 B-8)
10.6 | equal_tangent_boundary | lean | none | the answer PB is the given PA on 47/47 draws (§8 B-8)
10.6 | reject_different_points | lean | none | the verdict compares two stated lengths that differ (47/47); no relation to state (§8 B-9)
10.6 | reject_secant_pair | lean | none | the verdict compares two stated lengths that differ (53/53) (§8 B-9)
10.6 | validate_equal_tangents | lean | beside | the question states the equality it asks about (`both measure n`) on 55/55 draws, one label; `degenerate:` marks every old draw (§8 B-15); over 512: the valid polarity builds a circle tangent to both axes and proves each tangency from the power of the point (`Sphere.isTangentAt_iff_dist_sq_eq_power`); Mathlib has no lemma that builds a tangent pair of a given length
10.7 | equal_powers | lean | record | `degenerate:` drops a tangent in place of a secant (1/53, §8 B-12) and an answer that is a given factor (16/53, §8 B-16; 16/53 in all); 28 answers, modal 11%
10.7 | recover_first_factor | lean | record | `degenerate:` as equal_powers (2/56, §8 B-12; 13/56, §8 B-16; 15/56 in all); 7 answers, modal 32%
10.7 | same_point_two_secants | lean | record | `degenerate:` as equal_powers (5/47, §8 B-12; 17/47, §8 B-16; 19/47 in all); 21 answers, modal 11%
10.7 | unit_power_boundary | lean | none | the answer is the given factor on 47/47 draws; fold into equal_powers (§8 B-10)
10.7 | fractional_power_segment | lean | none | constant answer 15/2 on 55/55 draws; fold into equal_powers (§8 B-10)
10.7 | construct_radical_axis | lean | none | the answer `line PQ` is a construction label on 42/42 draws (§8 B-11)
10.7 | validate_equal_powers | lean | beside | one label on 47/47 draws (§8 B-1)
10.7 | reject_equal_power_claim | lean | beside | one label on 53/53 draws (§8 B-1)
```

## 2. Tool

`lean` for every lane (bands 9-30, STYLE.md §6.1). Circles are
`EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))`, tangency is
`Sphere.IsTangentAt`, and an arc is an oriented central angle (§9).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1` (working tree on `a5a25a8`).

```text
stage 10.1  generator 0 inscribed_angle_10_1  class olympiad_data.generators.geometry.circle_strategy.InscribedAngleGenerator

===== seed 1  generator 0 inscribed_angle_10_1  lane diameter_right_angle  tokens 126  answer '90°'
Chord $AC$ is a diameter and $B$ lies on the circle. What is inscribed $∠ABC$.
<|S|>
<|0|> given: diameter(AC), point_B_on_circle
<|1|> goal: angle(ABC)
<|2|> use: inscribed_angle_theorem
<|3|> fact: angle_subtending_a_diameter_is_90°
<|4|> $arc_AC=180°$
<|5|> $∠ABC=arc_AC/2$
<|6|> $∠ABC=90°$
<|/S|>
<|A|>
90°
<|/A|>
```

```text
stage 10.5  generator 0 secant_tangent_power_10_5  class olympiad_data.generators.geometry.circle_strategy.SecantTangentPowerGenerator

===== seed 1  generator 0 secant_tangent_power_10_5  lane recover_near_segment  tokens 151  answer '100'
From $P$, tangent $PT=100$ and whole secant $PB=100$. Solve for near segment $PA$.
<|S|>
<|0|> given: tangent_secant(P,T,A,B), PT=100, PB=100
<|1|> goal: PA
<|2|> use: secant_tangent_power
<|3|> fact: PT^2=PA*PB
<|4|> $PT²=PA·PB$
<|5|> $100²=x×100$
<|6|> $x=10,000÷100$
<|7|> $x=100$
<|/S|>
<|A|>
100
<|/A|>
```

## 4. Instance and IR

- Arcs and angles: `arc := ∡ A O C` (oriented, counterclockwise under `o`), `angle := ∠ A B C`. Degree answers are `?1 * π / 180` holes, radian answers are written as the question writes them (`π / 3`, `2 * π / 3`).
- Lengths: `PA`, `PB`, `PC`, `PD`, `PT` are `dist`; powers are products of lengths.
- `answer_type` is an exact real (`expr`, STYLE §7). The generator draws most lanes from a short list of fixed instances (`circle_strategy.py`, the `_choice` tuples), which §8 B-2..B-11 quote.

## 5. Tool records

**10.1 statement.** `A B C ∈ s`, `B ≠ A`, `B ≠ C`, the arc
`o.oangle (A -ᵥ s.center) (C -ᵥ s.center) = ↑θ`, and the sign hypothesis
`(o.oangle (A -ᵥ B) (C -ᵥ B)).sign = 1` (B is on the other arc, so the
inscribed angle opens onto arc AC). The proof is
`Sphere.oangle_center_eq_two_zsmul_oangle`, then the half-angle step
(`Real.Angle.two_zsmul_eq_iff`; the sign rules out the `+ π` case). An arc
asked for is `toIcoMod Real.two_pi_pos 0 (…).toReal`, its value in [0, 2π).
`u` builds the figure on the unit circle from rotations of `!₂[1, 0]`.

```lane
stage: 10.1
lane: angle_from_arc
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('°', q) => inscribed_angle_deg(n1)
op: inscribed_angle_pi_n(n1)
```

```record
stage: 10.1
lane: angle_from_arc
seed: 2
source: sampler
tool: lean
kind: value
tokens: 771
---
Inscribed $∠ABC$ intercepts arc $AC=136°$. Recover $∠ABC$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : C ∈ s) (h4 : B ≠ A) (h5 : B ≠ C) (h6 : o.oangle (A -ᵥ s.center) (C -ᵥ s.center) = ↑(136 * π / 180)) (h7 : (o.oangle (A -ᵥ B) (C -ᵥ B)).sign = 1) : ∠ A B C = 68 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : (↑(136 * π / 180) : Real.Angle) = (2 : ℤ) • ∡ A B C := h6 ▸ EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h4 h5
  rw [show (136 * π / 180 : ℝ) = (2 : ℤ) • (136 * π / 180 / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at h8
  have h9 : (↑(136 * π / 180 / 2) : Real.Angle).sign = 1 := Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 (by rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]; exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
  rcases Real.Angle.two_zsmul_eq_iff.1 h8.symm with h10 | h10
  · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h10]
    exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩).trans (by ring)
  · have h11 : (∡ A B C).sign = 1 := h7
    rw [h10, Real.Angle.sign_add_pi, h9] at h11
    exact absurd h11 (by decide +kernel)
<|/tool|>
<|A|>68°<|/A|><|endoftext|>
```


```lane
stage: 10.1
lane: near_semicircle_angle
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('°', q) => inscribed_angle_deg(n1)
op: inscribed_angle_pi()
```

```record
stage: 10.1
lane: near_semicircle_angle
seed: 17
source: sampler
tool: lean
kind: value
tokens: 770
---
An inscribed angle intercepts a near-semicircle arc of $180°$. Calculate the angle.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : C ∈ s) (h4 : B ≠ A) (h5 : B ≠ C) (h6 : o.oangle (A -ᵥ s.center) (C -ᵥ s.center) = ↑(180 * π / 180)) (h7 : (o.oangle (A -ᵥ B) (C -ᵥ B)).sign = 1) : ∠ A B C = 90 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : (↑(180 * π / 180) : Real.Angle) = (2 : ℤ) • ∡ A B C := h6 ▸ EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h4 h5
  rw [show (180 * π / 180 : ℝ) = (2 : ℤ) • (180 * π / 180 / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at h8
  have h9 : (↑(180 * π / 180 / 2) : Real.Angle).sign = 1 := Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 (by rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]; exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
  rcases Real.Angle.two_zsmul_eq_iff.1 h8.symm with h10 | h10
  · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h10]
    exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩).trans (by ring)
  · have h11 : (∡ A B C).sign = 1 := h7
    rw [h10, Real.Angle.sign_add_pi, h9] at h11
    exact absurd h11 (by decide +kernel)
<|/tool|>
<|A|>90°<|/A|><|endoftext|>
```

```record
stage: 10.1
lane: near_semicircle_angle
seed: 25
source: sampler
tool: lean
kind: value
tokens: 771
---
An inscribed angle intercepts a near-semicircle arc of $178°$. What is the angle.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : C ∈ s) (h4 : B ≠ A) (h5 : B ≠ C) (h6 : o.oangle (A -ᵥ s.center) (C -ᵥ s.center) = ↑(178 * π / 180)) (h7 : (o.oangle (A -ᵥ B) (C -ᵥ B)).sign = 1) : ∠ A B C = 89 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : (↑(178 * π / 180) : Real.Angle) = (2 : ℤ) • ∡ A B C := h6 ▸ EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h4 h5
  rw [show (178 * π / 180 : ℝ) = (2 : ℤ) • (178 * π / 180 / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at h8
  have h9 : (↑(178 * π / 180 / 2) : Real.Angle).sign = 1 := Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 (by rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]; exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
  rcases Real.Angle.two_zsmul_eq_iff.1 h8.symm with h10 | h10
  · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h10]
    exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩).trans (by ring)
  · have h11 : (∡ A B C).sign = 1 := h7
    rw [h10, Real.Angle.sign_add_pi, h9] at h11
    exact absurd h11 (by decide +kernel)
<|/tool|>
<|A|>89°<|/A|><|endoftext|>
```

```lane
stage: 10.1
lane: same_arc_equal_angles
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('°', q) => inscribed_angle_deg(n1)
op: search(r'=\d+π', q) => inscribed_angle_kpi_n(n1, n2)
op: inscribed_angle_pi_n(n1)
```

```record
stage: 10.1
lane: same_arc_equal_angles
seed: 9
source: sampler
tool: lean
kind: value
tokens: 757
---
Two inscribed angles intercept the same arc $AC=2°$. If one is known, give the other angle.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : C ∈ s) (h4 : B ≠ A) (h5 : B ≠ C) (h6 : o.oangle (A -ᵥ s.center) (C -ᵥ s.center) = ↑(2 * π / 180)) (h7 : (o.oangle (A -ᵥ B) (C -ᵥ B)).sign = 1) : ∠ A B C = 1 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : (↑(2 * π / 180) : Real.Angle) = (2 : ℤ) • ∡ A B C := h6 ▸ EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h4 h5
  rw [show (2 * π / 180 : ℝ) = (2 : ℤ) • (2 * π / 180 / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at h8
  have h9 : (↑(2 * π / 180 / 2) : Real.Angle).sign = 1 := Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 (by rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]; exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
  rcases Real.Angle.two_zsmul_eq_iff.1 h8.symm with h10 | h10
  · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h10]
    exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩).trans (by ring)
  · have h11 : (∡ A B C).sign = 1 := h7
    rw [h10, Real.Angle.sign_add_pi, h9] at h11
    exact absurd h11 (by decide +kernel)
<|/tool|>
<|A|>1°<|/A|><|endoftext|>
```

```record
stage: 10.1
lane: same_arc_equal_angles
seed: 27
source: sampler
tool: lean
kind: value
tokens: 772
---
Two inscribed angles intercept the same arc $AC=120°$. If one is known, what is the other angle.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : C ∈ s) (h4 : B ≠ A) (h5 : B ≠ C) (h6 : o.oangle (A -ᵥ s.center) (C -ᵥ s.center) = ↑(120 * π / 180)) (h7 : (o.oangle (A -ᵥ B) (C -ᵥ B)).sign = 1) : ∠ A B C = 60 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : (↑(120 * π / 180) : Real.Angle) = (2 : ℤ) • ∡ A B C := h6 ▸ EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h4 h5
  rw [show (120 * π / 180 : ℝ) = (2 : ℤ) • (120 * π / 180 / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at h8
  have h9 : (↑(120 * π / 180 / 2) : Real.Angle).sign = 1 := Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 (by rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]; exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
  rcases Real.Angle.two_zsmul_eq_iff.1 h8.symm with h10 | h10
  · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h10]
    exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩).trans (by ring)
  · have h11 : (∡ A B C).sign = 1 := h7
    rw [h10, Real.Angle.sign_add_pi, h9] at h11
    exact absurd h11 (by decide +kernel)
<|/tool|>
<|A|>60°<|/A|><|endoftext|>
```

```lane
stage: 10.1
lane: arc_from_angle
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('°', q) => inscribed_arc_deg(n1)
op: search(r'=\d+π', q) => inscribed_arc_kpi_n(n1, n2)
op: inscribed_arc_pi_n(n1)
```

```record
stage: 10.1
lane: arc_from_angle
seed: 6
source: sampler
tool: lean
kind: value
tokens: 599
---
Inscribed $∠ABC=10°$ intercepts arc $AC$. Compute arc $AC$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : C ∈ s) (h4 : B ≠ A) (h5 : B ≠ C) (h6 : ∠ A B C = 10 * π / 180) (h7 : (o.oangle (A -ᵥ B) (C -ᵥ B)).sign = 1) : toIcoMod Real.two_pi_pos 0 (o.oangle (A -ᵥ s.center) (C -ᵥ s.center)).toReal = 20 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : o.oangle (A -ᵥ s.center) (C -ᵥ s.center) = ↑((2 : ℤ) • (10 * π / 180)) := by
    rw [Real.Angle.coe_zsmul, ← h6, ← EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h7]
    exact EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h4 h5
  rw [h8, toIcoMod_eq_iff]
  obtain ⟨k, h9⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (Real.Angle.coe_toReal (↑((2 : ℤ) • (10 * π / 180)) : Real.Angle))
  refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, k, ?_⟩
  simp only [zsmul_eq_mul] at h9 ⊢
  push_cast at h9 ⊢
  linarith
<|/tool|>
<|A|>20°<|/A|><|endoftext|>
```

```record
stage: 10.1
lane: arc_from_angle
seed: 66
source: sampler
tool: lean
kind: value
tokens: 606
---
Inscribed $∠ABC=120°$ intercepts arc $AC$. What is arc $AC$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : C ∈ s) (h4 : B ≠ A) (h5 : B ≠ C) (h6 : ∠ A B C = 120 * π / 180) (h7 : (o.oangle (A -ᵥ B) (C -ᵥ B)).sign = 1) : toIcoMod Real.two_pi_pos 0 (o.oangle (A -ᵥ s.center) (C -ᵥ s.center)).toReal = 240 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : o.oangle (A -ᵥ s.center) (C -ᵥ s.center) = ↑((2 : ℤ) • (120 * π / 180)) := by
    rw [Real.Angle.coe_zsmul, ← h6, ← EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h7]
    exact EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h4 h5
  rw [h8, toIcoMod_eq_iff]
  obtain ⟨k, h9⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (Real.Angle.coe_toReal (↑((2 : ℤ) • (120 * π / 180)) : Real.Angle))
  refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, k, ?_⟩
  simp only [zsmul_eq_mul] at h9 ⊢
  push_cast at h9 ⊢
  linarith
<|/tool|>
<|A|>240°<|/A|><|endoftext|>
```

```lane
stage: 10.1
lane: recover_major_arc
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('°', q) => inscribed_arc_deg(n1)
op: inscribed_arc_kpi_n(n1, n2)
```

```record
stage: 10.1
lane: recover_major_arc
seed: 3
source: sampler
tool: lean
kind: value
tokens: 607
---
Inscribed $∠ABC=163°$ opens onto the major arc $AC$. Recover that arc.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : C ∈ s) (h4 : B ≠ A) (h5 : B ≠ C) (h6 : ∠ A B C = 163 * π / 180) (h7 : (o.oangle (A -ᵥ B) (C -ᵥ B)).sign = 1) : toIcoMod Real.two_pi_pos 0 (o.oangle (A -ᵥ s.center) (C -ᵥ s.center)).toReal = 326 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : o.oangle (A -ᵥ s.center) (C -ᵥ s.center) = ↑((2 : ℤ) • (163 * π / 180)) := by
    rw [Real.Angle.coe_zsmul, ← h6, ← EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h7]
    exact EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h4 h5
  rw [h8, toIcoMod_eq_iff]
  obtain ⟨k, h9⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (Real.Angle.coe_toReal (↑((2 : ℤ) • (163 * π / 180)) : Real.Angle))
  refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, k, ?_⟩
  simp only [zsmul_eq_mul] at h9 ⊢
  push_cast at h9 ⊢
  linarith
<|/tool|>
<|A|>326°<|/A|><|endoftext|>
```


```lane
stage: 10.1
lane: validate_inscribed_angle
tool: lean
kind: verdict
type: valid inscribed angle => label
type: reject inscribed-angle claim => label
op: search('°', q) => inscribed_angle_verdict_deg_deg(n1, n2)
op: inscribed_angle_verdict_kpi_n_pi_n(n1, n2, n3)
```

```record
stage: 10.1
lane: validate_inscribed_angle
seed: 13
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a reject; ∠ABC=46° is changed to 47°
tokens: 842
---
Arc $AC$ measures $92°$ and inscribed $∠ABC=47°$. Determine whether they match.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ¬ ∃ (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C : EuclideanSpace ℝ (Fin 2)), A ∈ s ∧ B ∈ s ∧ C ∈ s ∧ B ≠ A ∧ B ≠ C ∧ o.oangle (A -ᵥ s.center) (C -ᵥ s.center) = ↑(92 * π / 180) ∧ (o.oangle (A -ᵥ B) (C -ᵥ B)).sign = 1 ∧ ∠ A B C = 47 * π / 180 := by
  rintro ⟨s, A, B, C, h1, h2, h3, h4, h5, h6, h7, h8⟩
  have h9 : ∠ A B C = 92 * π / 180 / 2 := by
    letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
    have h10 : (↑(92 * π / 180) : Real.Angle) = (2 : ℤ) • ∡ A B C := h6 ▸ EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h4 h5
    rw [show (92 * π / 180 : ℝ) = (2 : ℤ) • (92 * π / 180 / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at h10
    have h11 : (↑(92 * π / 180 / 2) : Real.Angle).sign = 1 := Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 (by rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]; exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
    rcases Real.Angle.two_zsmul_eq_iff.1 h10.symm with h12 | h12
    · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h12]
      exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
    · have h13 : (∡ A B C).sign = 1 := h7
      rw [h12, Real.Angle.sign_add_pi, h11] at h13
      exact absurd h13 (by decide +kernel)
  rw [h9] at h8
  linarith [Real.pi_pos]
<|/tool|>
<|A|>reject inscribed-angle claim<|/A|><|endoftext|>
```

```lane
stage: 10.1
lane: reject_wrong_arc
tool: lean
kind: verdict
type: valid inscribed angle => label
type: reject inscribed-angle claim => label
op: inscribed_angle_verdict_deg_deg(n1, n2)
```

```record
stage: 10.1
lane: reject_wrong_arc
seed: 16
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a valid pair; the angle 63° is changed to 62°
tokens: 2270
---
A diagram claims arc $AC=124°$ subtends inscribed angle $62°$. Determine the claim.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ∃ (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C : EuclideanSpace ℝ (Fin 2)), A ∈ s ∧ B ∈ s ∧ C ∈ s ∧ B ≠ A ∧ B ≠ C ∧ o.oangle (A -ᵥ s.center) (C -ᵥ s.center) = ↑(124 * π / 180) ∧ (o.oangle (A -ᵥ B) (C -ᵥ B)).sign = 1 ∧ ∠ A B C = 62 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  set v : EuclideanSpace ℝ (Fin 2) := !₂[1, 0]
  have k1 : v ≠ 0 := by
    intro k
    have k2 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) k
    simp [v] at k2
  have k2 : ‖v‖ = 1 := by simp [v, EuclideanSpace.norm_eq]
  have K1 : ∀ a b : ℝ, o.rotation (↑b) v - o.rotation (↑a) v = (2 * Real.sin ((b - a) / 2)) • o.rotation (↑((a + b) / 2 + π / 2)) v := by
    intro a b
    obtain ⟨m, d, rfl, rfl⟩ : ∃ m d : ℝ, a = m - d ∧ b = m + d := ⟨(a + b) / 2, (b - a) / 2, by ring, by ring⟩
    rw [show (m + d - (m - d)) / 2 = d by ring, show (m - d + (m + d)) / 2 = m by ring]
    simp only [o.rotation_apply, Real.Angle.cos_coe, Real.Angle.sin_coe, Real.cos_add, Real.cos_sub, Real.sin_add, Real.sin_sub, Real.cos_pi_div_two, Real.sin_pi_div_two]
    module
  have K2 : ∀ a b : ℝ, o.oangle (o.rotation (↑a) v) (o.rotation (↑b) v) = ↑(b - a) := by
    intro a b
    rw [o.oangle_rotation_left (by simpa using k1) (by simpa using k1), o.oangle_rotation_right k1 (by simpa using k1), o.oangle_self, zero_add, ← Real.Angle.coe_sub]
  have K3 : ∀ a : ℝ, o.rotation (↑a) v ∈ EuclideanGeometry.Sphere.mk (0 : EuclideanSpace ℝ (Fin 2)) 1 := by
    intro a
    rw [EuclideanGeometry.mem_sphere, dist_zero_right, LinearIsometryEquiv.norm_map, k2]
  have K4 : ∀ a p r : ℝ, 0 < Real.sin ((p - a) / 2) → 0 < Real.sin ((r - a) / 2) → o.oangle (o.rotation (↑p) v -ᵥ o.rotation (↑a) v) (o.rotation (↑r) v -ᵥ o.rotation (↑a) v) = ↑((r - p) / 2) := by
    intro a p r k3 k4
    rw [vsub_eq_sub, vsub_eq_sub, K1, K1, o.oangle_smul_left_of_pos _ _ (by linarith), o.oangle_smul_right_of_pos _ _ (by linarith), K2]
    congr 1
    ring
  have K5 : ∀ a b : ℝ, 0 < Real.sin ((b - a) / 2) → o.rotation (↑b) v ≠ o.rotation (↑a) v := by
    intro a b k3 k4
    have k5 := K1 a b
    rw [k4, sub_self, eq_comm, smul_eq_zero] at k5
    rcases k5 with k5 | k5
    · linarith
    · exact k1 ((LinearIsometryEquiv.map_eq_zero_iff _).1 k5)
  have S : ∀ x : ℝ, 0 < x → x < π → 0 < Real.sin x := fun _ => Real.sin_pos_of_pos_of_lt_pi
  have SG : ∀ x : ℝ, 0 < x → x < π → (↑x : Real.Angle).sign = 1 := by
    intro x k3 k4
    apply Real.Angle.toReal_mem_Ioo_iff_sign_pos.1
    rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, k4.le⟩]
    exact ⟨k3, k4⟩
  have m1 := K3 0
  have m2 := K3 (124 * π / 180 / 2 - π)
  have m3 := K3 (124 * π / 180)
  have m4 := (K5 (124 * π / 180 / 2 - π) 0 (S _ (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos]))).symm
  have m5 := (K5 (124 * π / 180 / 2 - π) (124 * π / 180) (S _ (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos]))).symm
  have m6 : o.oangle (o.rotation (↑(0 : ℝ)) v -ᵥ (EuclideanGeometry.Sphere.mk (0 : EuclideanSpace ℝ (Fin 2)) 1).center) (o.rotation (↑(124 * π / 180 : ℝ)) v -ᵥ (EuclideanGeometry.Sphere.mk (0 : EuclideanSpace ℝ (Fin 2)) 1).center) = ↑(124 * π / 180) := by
    simp only [vsub_eq_sub, sub_zero]
    rw [K2]
    congr 1
    ring
  have m7 : (o.oangle (o.rotation (↑(0 : ℝ)) v -ᵥ o.rotation (↑(124 * π / 180 / 2 - π : ℝ)) v) (o.rotation (↑(124 * π / 180 : ℝ)) v -ᵥ o.rotation (↑(124 * π / 180 / 2 - π : ℝ)) v)).sign = 1 := by
    rw [K4 _ _ _ (S _ (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])) (S _ (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos]))]
    exact SG _ (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  refine ⟨EuclideanGeometry.Sphere.mk 0 1, _, _, _, m1, m2, m3, m4, m5, m6, m7, ?_⟩
  have m9 : ∡ (o.rotation (↑(0 : ℝ)) v) (o.rotation (↑(124 * π / 180 / 2 - π : ℝ)) v) (o.rotation (↑(124 * π / 180 : ℝ)) v) = ↑((124 * π / 180 - 0) / 2) := K4 _ _ _ (S _ (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])) (S _ (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos]))
  rw [EuclideanGeometry.angle_eq_abs_oangle_toReal (K5 (124 * π / 180 / 2 - π) 0 (S _ (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos]))) (K5 (124 * π / 180 / 2 - π) (124 * π / 180) (S _ (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos]))), m9]
  exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩).trans (by ring)
<|/tool|>
<|A|>valid inscribed angle<|/A|><|endoftext|>
```

**10.2 statement.** `Cospherical {A, B, C, D}` and
`line[ℝ, B, D].SOppSide A C` (A and C on opposite sides of the diagonal BD, so
ABCD is a quadrilateral in that order), the given angle, the opposite angle
asked. The proof picks an orientation, gets `2 • ∡BAD = 2 • ∡BCD` from
`Cospherical.two_zsmul_oangle_eq`, opposite signs from
`SOppSide.oangle_sign_eq_neg`, so `∡BCD = ∡BAD + π`, and closes with the
cosine (`Real.injOn_cos`). `u` uses the isosceles figure on the diagonal
from (−1, 0) to (1, 0).

```lane
stage: 10.2
lane: opposite_angle
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: search('=(90°|π/2)\\$', q)
op: search('°', q) => cyclic_a_to_c_deg(n1)
op: search(r'=\d+π', q) => cyclic_a_to_c_kpi_n(n1, n2)
op: cyclic_a_to_c_pi_n(n1)
```

```record
stage: 10.2
lane: opposite_angle
seed: 2
source: sampler
tool: lean
kind: value
tokens: 1000
---
In cyclic quadrilateral $ABCD$, $∠A=135°$. Recover opposite $∠C$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical ({A, B, C, D} : Set (EuclideanSpace ℝ (Fin 2)))) (h2 : line[ℝ, B, D].SOppSide A C) (h3 : ∠ D A B = 135 * π / 180) : ∠ B C D = 45 * π / 180 := by
  have i1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h4 : A ≠ B := fun h5 => h2.left_notMem (h5 ▸ left_mem_affineSpan_pair ℝ B D)
  have h5 : A ≠ D := fun h6 => h2.left_notMem (h6 ▸ right_mem_affineSpan_pair ℝ B D)
  have h6 : C ≠ B := fun h7 => h2.right_notMem (h7 ▸ left_mem_affineSpan_pair ℝ B D)
  have h7 : C ≠ D := fun h8 => h2.right_notMem (h8 ▸ right_mem_affineSpan_pair ℝ B D)
  have h8 : B ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_of_ne h4.symm] at h3
    linarith [Real.pi_pos]
  have h9 := (h1.subset (by intro p q0; simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at q0 ⊢; tauto : ({B, A, C, D} : Set (EuclideanSpace ℝ (Fin 2))) ⊆ {A, B, C, D})).two_zsmul_oangle_eq h4 h5 h6 h7
  have h10 := h2.oangle_sign_eq_neg (left_mem_affineSpan_pair ℝ B D) (right_mem_affineSpan_pair ℝ B D)
  have h11 : (∡ B A D).sign ≠ 0 := by
    rw [Ne, EuclideanGeometry.oangle_sign_eq_zero_iff_collinear]
    exact fun h12 => h2.left_notMem (h12.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h8)
  have h12 : ∡ B C D = ∡ B A D + ↑π := by
    rcases Real.Angle.two_zsmul_eq_iff.1 h9.symm with h13 | h13
    · rw [h13] at h10
      generalize (∡ B A D).sign = σ at h10 h11
      exfalso
      revert h10 h11
      cases σ <;> decide +kernel
    · exact h13
  apply Real.injOn_cos ⟨EuclideanGeometry.angle_nonneg _ _ _, EuclideanGeometry.angle_le_pi _ _ _⟩ ⟨by positivity, by linarith [Real.pi_pos]⟩
  rw [← EuclideanGeometry.cos_oangle_eq_cos_angle h6.symm h7.symm, h12, Real.Angle.cos_add_pi, EuclideanGeometry.cos_oangle_eq_cos_angle h4.symm h5.symm, EuclideanGeometry.angle_comm B A D, h3, ← Real.cos_pi_sub]
  congr 1
  ring
<|/tool|>
<|A|>45°<|/A|><|endoftext|>
```


```lane
stage: 10.2
lane: recover_angle_a
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: search('=(90°|π/2)\\$', q)
op: search('°', q) => cyclic_c_to_a_deg(n1)
op: search(r'=\d+π', q) => cyclic_c_to_a_kpi_n(n1, n2)
op: cyclic_c_to_a_pi_n(n1)
```

```record
stage: 10.2
lane: recover_angle_a
seed: 5
source: sampler
tool: lean
kind: value
tokens: 1021
---
In cyclic $ABCD$, opposite angle $∠C=3°$. Recover $∠A$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical ({A, B, C, D} : Set (EuclideanSpace ℝ (Fin 2)))) (h2 : line[ℝ, B, D].SOppSide A C) (h3 : ∠ B C D = 3 * π / 180) : ∠ D A B = 177 * π / 180 := by
  have i1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h4 : C ≠ B := fun h5 => h2.symm.left_notMem (h5 ▸ left_mem_affineSpan_pair ℝ B D)
  have h5 : C ≠ D := fun h6 => h2.symm.left_notMem (h6 ▸ right_mem_affineSpan_pair ℝ B D)
  have h6 : A ≠ B := fun h7 => h2.symm.right_notMem (h7 ▸ left_mem_affineSpan_pair ℝ B D)
  have h7 : A ≠ D := fun h8 => h2.symm.right_notMem (h8 ▸ right_mem_affineSpan_pair ℝ B D)
  have h8 : B ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_of_ne h4.symm] at h3
    linarith [Real.pi_pos]
  have h9 := (h1.subset (by intro p q0; simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at q0 ⊢; tauto : ({B, C, A, D} : Set (EuclideanSpace ℝ (Fin 2))) ⊆ {A, B, C, D})).two_zsmul_oangle_eq h4 h5 h6 h7
  have h10 := h2.symm.oangle_sign_eq_neg (left_mem_affineSpan_pair ℝ B D) (right_mem_affineSpan_pair ℝ B D)
  have h11 : (∡ B C D).sign ≠ 0 := by
    rw [Ne, EuclideanGeometry.oangle_sign_eq_zero_iff_collinear]
    exact fun h12 => h2.symm.left_notMem (h12.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h8)
  have h12 : ∡ B A D = ∡ B C D + ↑π := by
    rcases Real.Angle.two_zsmul_eq_iff.1 h9.symm with h13 | h13
    · rw [h13] at h10
      generalize (∡ B C D).sign = σ at h10 h11
      exfalso
      revert h10 h11
      cases σ <;> decide +kernel
    · exact h13
  apply Real.injOn_cos ⟨EuclideanGeometry.angle_nonneg _ _ _, EuclideanGeometry.angle_le_pi _ _ _⟩ ⟨by positivity, by linarith [Real.pi_pos]⟩
  rw [EuclideanGeometry.angle_comm D A B]
  rw [← EuclideanGeometry.cos_oangle_eq_cos_angle h6.symm h7.symm, h12, Real.Angle.cos_add_pi, EuclideanGeometry.cos_oangle_eq_cos_angle h4.symm h5.symm, h3, ← Real.cos_pi_sub]
  congr 1
  ring
<|/tool|>
<|A|>177°<|/A|><|endoftext|>
```

```record
stage: 10.2
lane: recover_angle_a
seed: 60
source: sampler
tool: lean
kind: value
tokens: 1023
---
In cyclic $ABCD$, opposite angle $∠C=140°$. Recover $∠A$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical ({A, B, C, D} : Set (EuclideanSpace ℝ (Fin 2)))) (h2 : line[ℝ, B, D].SOppSide A C) (h3 : ∠ B C D = 140 * π / 180) : ∠ D A B = 40 * π / 180 := by
  have i1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h4 : C ≠ B := fun h5 => h2.symm.left_notMem (h5 ▸ left_mem_affineSpan_pair ℝ B D)
  have h5 : C ≠ D := fun h6 => h2.symm.left_notMem (h6 ▸ right_mem_affineSpan_pair ℝ B D)
  have h6 : A ≠ B := fun h7 => h2.symm.right_notMem (h7 ▸ left_mem_affineSpan_pair ℝ B D)
  have h7 : A ≠ D := fun h8 => h2.symm.right_notMem (h8 ▸ right_mem_affineSpan_pair ℝ B D)
  have h8 : B ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_of_ne h4.symm] at h3
    linarith [Real.pi_pos]
  have h9 := (h1.subset (by intro p q0; simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at q0 ⊢; tauto : ({B, C, A, D} : Set (EuclideanSpace ℝ (Fin 2))) ⊆ {A, B, C, D})).two_zsmul_oangle_eq h4 h5 h6 h7
  have h10 := h2.symm.oangle_sign_eq_neg (left_mem_affineSpan_pair ℝ B D) (right_mem_affineSpan_pair ℝ B D)
  have h11 : (∡ B C D).sign ≠ 0 := by
    rw [Ne, EuclideanGeometry.oangle_sign_eq_zero_iff_collinear]
    exact fun h12 => h2.symm.left_notMem (h12.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h8)
  have h12 : ∡ B A D = ∡ B C D + ↑π := by
    rcases Real.Angle.two_zsmul_eq_iff.1 h9.symm with h13 | h13
    · rw [h13] at h10
      generalize (∡ B C D).sign = σ at h10 h11
      exfalso
      revert h10 h11
      cases σ <;> decide +kernel
    · exact h13
  apply Real.injOn_cos ⟨EuclideanGeometry.angle_nonneg _ _ _, EuclideanGeometry.angle_le_pi _ _ _⟩ ⟨by positivity, by linarith [Real.pi_pos]⟩
  rw [EuclideanGeometry.angle_comm D A B]
  rw [← EuclideanGeometry.cos_oangle_eq_cos_angle h6.symm h7.symm, h12, Real.Angle.cos_add_pi, EuclideanGeometry.cos_oangle_eq_cos_angle h4.symm h5.symm, h3, ← Real.cos_pi_sub]
  congr 1
  ring
<|/tool|>
<|A|>40°<|/A|><|endoftext|>
```

```lane
stage: 10.2
lane: recover_missing_angle
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: search('=(90°|π/2)\\$', q)
op: search('°', q) => cyclic_b_to_d_deg(n1)
op: search(r'=\d+π', q) => cyclic_b_to_d_kpi_n(n1, n2)
op: cyclic_b_to_d_pi_n(n1)
```

```record
stage: 10.2
lane: recover_missing_angle
seed: 3
source: sampler
tool: lean
kind: value
tokens: 1004
---
In cyclic $ABCD$, opposite angle $∠B=17°$. Find $∠D$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical ({A, B, C, D} : Set (EuclideanSpace ℝ (Fin 2)))) (h2 : line[ℝ, A, C].SOppSide B D) (h3 : ∠ A B C = 17 * π / 180) : ∠ C D A = 163 * π / 180 := by
  have i1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h4 : B ≠ A := fun h5 => h2.left_notMem (h5 ▸ left_mem_affineSpan_pair ℝ A C)
  have h5 : B ≠ C := fun h6 => h2.left_notMem (h6 ▸ right_mem_affineSpan_pair ℝ A C)
  have h6 : D ≠ A := fun h7 => h2.right_notMem (h7 ▸ left_mem_affineSpan_pair ℝ A C)
  have h7 : D ≠ C := fun h8 => h2.right_notMem (h8 ▸ right_mem_affineSpan_pair ℝ A C)
  have h8 : A ≠ C := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_of_ne h4.symm] at h3
    linarith [Real.pi_pos]
  have h9 := (h1.subset (by intro p q0; simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at q0 ⊢; tauto : ({A, B, D, C} : Set (EuclideanSpace ℝ (Fin 2))) ⊆ {A, B, C, D})).two_zsmul_oangle_eq h4 h5 h6 h7
  have h10 := h2.oangle_sign_eq_neg (left_mem_affineSpan_pair ℝ A C) (right_mem_affineSpan_pair ℝ A C)
  have h11 : (∡ A B C).sign ≠ 0 := by
    rw [Ne, EuclideanGeometry.oangle_sign_eq_zero_iff_collinear]
    exact fun h12 => h2.left_notMem (h12.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h8)
  have h12 : ∡ A D C = ∡ A B C + ↑π := by
    rcases Real.Angle.two_zsmul_eq_iff.1 h9.symm with h13 | h13
    · rw [h13] at h10
      generalize (∡ A B C).sign = σ at h10 h11
      exfalso
      revert h10 h11
      cases σ <;> decide +kernel
    · exact h13
  apply Real.injOn_cos ⟨EuclideanGeometry.angle_nonneg _ _ _, EuclideanGeometry.angle_le_pi _ _ _⟩ ⟨by positivity, by linarith [Real.pi_pos]⟩
  rw [EuclideanGeometry.angle_comm C D A]
  rw [← EuclideanGeometry.cos_oangle_eq_cos_angle h6.symm h7.symm, h12, Real.Angle.cos_add_pi, EuclideanGeometry.cos_oangle_eq_cos_angle h4.symm h5.symm, h3, ← Real.cos_pi_sub]
  congr 1
  ring
<|/tool|>
<|A|>163°<|/A|><|endoftext|>
```

```record
stage: 10.2
lane: recover_missing_angle
seed: 114
source: sampler
tool: lean
kind: value
tokens: 1005
---
In cyclic $ABCD$, opposite angle $∠B=135°$. What is $∠D$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical ({A, B, C, D} : Set (EuclideanSpace ℝ (Fin 2)))) (h2 : line[ℝ, A, C].SOppSide B D) (h3 : ∠ A B C = 135 * π / 180) : ∠ C D A = 45 * π / 180 := by
  have i1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h4 : B ≠ A := fun h5 => h2.left_notMem (h5 ▸ left_mem_affineSpan_pair ℝ A C)
  have h5 : B ≠ C := fun h6 => h2.left_notMem (h6 ▸ right_mem_affineSpan_pair ℝ A C)
  have h6 : D ≠ A := fun h7 => h2.right_notMem (h7 ▸ left_mem_affineSpan_pair ℝ A C)
  have h7 : D ≠ C := fun h8 => h2.right_notMem (h8 ▸ right_mem_affineSpan_pair ℝ A C)
  have h8 : A ≠ C := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_of_ne h4.symm] at h3
    linarith [Real.pi_pos]
  have h9 := (h1.subset (by intro p q0; simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at q0 ⊢; tauto : ({A, B, D, C} : Set (EuclideanSpace ℝ (Fin 2))) ⊆ {A, B, C, D})).two_zsmul_oangle_eq h4 h5 h6 h7
  have h10 := h2.oangle_sign_eq_neg (left_mem_affineSpan_pair ℝ A C) (right_mem_affineSpan_pair ℝ A C)
  have h11 : (∡ A B C).sign ≠ 0 := by
    rw [Ne, EuclideanGeometry.oangle_sign_eq_zero_iff_collinear]
    exact fun h12 => h2.left_notMem (h12.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h8)
  have h12 : ∡ A D C = ∡ A B C + ↑π := by
    rcases Real.Angle.two_zsmul_eq_iff.1 h9.symm with h13 | h13
    · rw [h13] at h10
      generalize (∡ A B C).sign = σ at h10 h11
      exfalso
      revert h10 h11
      cases σ <;> decide +kernel
    · exact h13
  apply Real.injOn_cos ⟨EuclideanGeometry.angle_nonneg _ _ _, EuclideanGeometry.angle_le_pi _ _ _⟩ ⟨by positivity, by linarith [Real.pi_pos]⟩
  rw [EuclideanGeometry.angle_comm C D A]
  rw [← EuclideanGeometry.cos_oangle_eq_cos_angle h6.symm h7.symm, h12, Real.Angle.cos_add_pi, EuclideanGeometry.cos_oangle_eq_cos_angle h4.symm h5.symm, h3, ← Real.cos_pi_sub]
  congr 1
  ring
<|/tool|>
<|A|>45°<|/A|><|endoftext|>
```

**10.2 verdicts (beside).** `converse_cyclic_check` and
`reject_noncyclic_angles` state the converse: for every quadrilateral with
these opposite angles, `Cospherical` (or its negation). `valid` is
`cospherical_of_two_zsmul_oangle_eq_of_not_collinear`; `reject` is the
forward theorem. `validate_supplementary`, `validate_pair_bd` and
`reject_pair_bd` state that a cyclic quadrilateral with these opposite angles
exists (or not).

```lane
stage: 10.2
lane: converse_cyclic_check
tool: lean
kind: verdict
type: cyclic by converse => label
type: reject cyclic claim => label
op: search('°', q) => cyclic_converse_verdict_deg_deg(n1, n2)
op: cyclic_converse_verdict_kpi_n_pi_n(n1, n2, n3)
```

```record
stage: 10.2
lane: converse_cyclic_check
seed: 9
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a reject; 179° is changed to 178°
tokens: 1070
---
A quadrilateral has opposite angles $1°$ and $178°$. Determine whether the cyclic converse applies.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : line[ℝ, B, D].SOppSide A C) (h2 : ∠ D A B = 1 * π / 180) (h3 : ∠ B C D = 178 * π / 180) : ¬ EuclideanGeometry.Cospherical ({A, B, C, D} : Set (EuclideanSpace ℝ (Fin 2))) := by
  intro h4
  have i1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h5 : A ≠ B := fun h6 => h1.left_notMem (h6 ▸ left_mem_affineSpan_pair ℝ B D)
  have h6 : A ≠ D := fun h7 => h1.left_notMem (h7 ▸ right_mem_affineSpan_pair ℝ B D)
  have h7 : C ≠ B := fun h8 => h1.right_notMem (h8 ▸ left_mem_affineSpan_pair ℝ B D)
  have h8 : C ≠ D := fun h9 => h1.right_notMem (h9 ▸ right_mem_affineSpan_pair ℝ B D)
  have h9 : B ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_of_ne h5.symm] at h2
    linarith [Real.pi_pos]
  have h10 := (h4.subset (by intro p q0; simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at q0 ⊢; tauto : ({B, A, C, D} : Set (EuclideanSpace ℝ (Fin 2))) ⊆ {A, B, C, D})).two_zsmul_oangle_eq h5 h6 h7 h8
  have h11 := h1.oangle_sign_eq_neg (left_mem_affineSpan_pair ℝ B D) (right_mem_affineSpan_pair ℝ B D)
  have h12 : (∡ B A D).sign ≠ 0 := by
    rw [Ne, EuclideanGeometry.oangle_sign_eq_zero_iff_collinear]
    exact fun h13 => h1.left_notMem (h13.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h9)
  have h13 : ∡ B C D = ∡ B A D + ↑π := by
    rcases Real.Angle.two_zsmul_eq_iff.1 h10.symm with h14 | h14
    · rw [h14] at h11
      generalize (∡ B A D).sign = σ at h11 h12
      exfalso
      revert h11 h12
      cases σ <;> decide +kernel
    · exact h14
  have h15 : Real.cos (∠ B C D) = Real.cos (π - (1 * π / 180)) := by
    rw [← EuclideanGeometry.cos_oangle_eq_cos_angle h7.symm h8.symm, h13, Real.Angle.cos_add_pi, EuclideanGeometry.cos_oangle_eq_cos_angle h5.symm h6.symm, EuclideanGeometry.angle_comm B A D, h2, ← Real.cos_pi_sub]
  have h16 := Real.injOn_cos ⟨EuclideanGeometry.angle_nonneg _ _ _, EuclideanGeometry.angle_le_pi _ _ _⟩ ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ h15
  rw [h16] at h3
  linarith [Real.pi_pos]
<|/tool|>
<|A|>reject cyclic claim<|/A|><|endoftext|>
```

```lane
stage: 10.2
lane: reject_noncyclic_angles
tool: lean
kind: verdict
type: cyclic by converse => label
type: reject cyclic claim => label
op: cyclic_converse_verdict_deg_deg(n1, n2)
```

```record
stage: 10.2
lane: reject_noncyclic_angles
seed: 18
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a cyclic pair; 100° is changed to 90°
tokens: 1141
---
A quadrilateral is claimed cyclic, but opposite angles are $90°$ and $90°$. Find whether the claim is valid.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : line[ℝ, B, D].SOppSide A C) (h2 : ∠ D A B = 90 * π / 180) (h3 : ∠ B C D = 90 * π / 180) : EuclideanGeometry.Cospherical ({A, B, C, D} : Set (EuclideanSpace ℝ (Fin 2))) := by
  have i1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h4 : A ≠ B := fun h5 => h1.left_notMem (h5 ▸ left_mem_affineSpan_pair ℝ B D)
  have h5 : A ≠ D := fun h6 => h1.left_notMem (h6 ▸ right_mem_affineSpan_pair ℝ B D)
  have h6 : C ≠ B := fun h7 => h1.right_notMem (h7 ▸ left_mem_affineSpan_pair ℝ B D)
  have h7 : C ≠ D := fun h8 => h1.right_notMem (h8 ▸ right_mem_affineSpan_pair ℝ B D)
  have h8 : B ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_of_ne h4.symm] at h2
    linarith [Real.pi_pos]
  have h9 := h1.oangle_sign_eq_neg (left_mem_affineSpan_pair ℝ B D) (right_mem_affineSpan_pair ℝ B D)
  have h10 : ¬ Collinear ℝ ({B, A, D} : Set (EuclideanSpace ℝ (Fin 2))) := fun h11 => h1.left_notMem (h11.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h8)
  have h11 : (∡ B A D).sign ≠ 0 := by
    rw [Ne, EuclideanGeometry.oangle_sign_eq_zero_iff_collinear]
    exact h10
  have h12 : (2 : ℤ) • ∡ B A D = (2 : ℤ) • ∡ B C D := by
    rcases h13 : (∡ B A D).sign with _ | _ | _ <;> rw [h13] at h9
    · exact absurd h13 h11
    · rw [EuclideanGeometry.oangle_eq_neg_angle_of_sign_eq_neg_one (by rw [h13]; decide +kernel), EuclideanGeometry.oangle_eq_angle_of_sign_eq_one (by rw [h9]; decide +kernel), EuclideanGeometry.angle_comm B A D, h2, h3, ← Real.Angle.coe_neg, ← Real.Angle.coe_zsmul, ← Real.Angle.coe_zsmul, Real.Angle.angle_eq_iff_two_pi_dvd_sub]
      exact ⟨-1, by simp only [zsmul_eq_mul]; push_cast; ring⟩
    · rw [EuclideanGeometry.oangle_eq_angle_of_sign_eq_one (by rw [h13]; decide +kernel), EuclideanGeometry.oangle_eq_neg_angle_of_sign_eq_neg_one (by rw [h9]; decide +kernel), EuclideanGeometry.angle_comm B A D, h2, h3, ← Real.Angle.coe_neg, ← Real.Angle.coe_zsmul, ← Real.Angle.coe_zsmul, Real.Angle.angle_eq_iff_two_pi_dvd_sub]
      exact ⟨1, by simp only [zsmul_eq_mul]; push_cast; ring⟩
  have h14 := EuclideanGeometry.cospherical_of_two_zsmul_oangle_eq_of_not_collinear h12 h10
  rwa [Set.insert_comm B A] at h14
<|/tool|>
<|A|>cyclic by converse<|/A|><|endoftext|>
```

```lane
stage: 10.2
lane: validate_supplementary
tool: lean
kind: verdict
type: cyclic possible => label
type: reject cyclic claim => label
op: search('°', q) => cyclic_exists_verdict_a_to_c_deg_deg(n1, n2)
op: search(r'∠A=\d+π', q) => cyclic_exists_verdict_a_to_c_kpi_n_pi_n(n1, n2, n3)
op: cyclic_exists_verdict_a_to_c_pi_n_kpi_n(n1, n2, n3)
```

```record
stage: 10.2
lane: validate_supplementary
seed: 6
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a reject; ∠C=170° is changed to 160°
tokens: 1100
---
A quadrilateral has opposite angles $∠A=10°$ and $∠C=160°$. Compute whether this passes the cyclic angle test.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), EuclideanGeometry.Cospherical ({A, B, C, D} : Set (EuclideanSpace ℝ (Fin 2))) ∧ line[ℝ, B, D].SOppSide A C ∧ ∠ D A B = 10 * π / 180 ∧ ∠ B C D = 160 * π / 180 := by
  rintro ⟨A, B, C, D, h1, h2, h3, h4⟩
  have i1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h5 : A ≠ B := fun h6 => h2.left_notMem (h6 ▸ left_mem_affineSpan_pair ℝ B D)
  have h6 : A ≠ D := fun h7 => h2.left_notMem (h7 ▸ right_mem_affineSpan_pair ℝ B D)
  have h7 : C ≠ B := fun h8 => h2.right_notMem (h8 ▸ left_mem_affineSpan_pair ℝ B D)
  have h8 : C ≠ D := fun h9 => h2.right_notMem (h9 ▸ right_mem_affineSpan_pair ℝ B D)
  have h9 : B ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_of_ne h5.symm] at h3
    linarith [Real.pi_pos]
  have h10 := (h1.subset (by intro p q0; simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at q0 ⊢; tauto : ({B, A, C, D} : Set (EuclideanSpace ℝ (Fin 2))) ⊆ {A, B, C, D})).two_zsmul_oangle_eq h5 h6 h7 h8
  have h11 := h2.oangle_sign_eq_neg (left_mem_affineSpan_pair ℝ B D) (right_mem_affineSpan_pair ℝ B D)
  have h12 : (∡ B A D).sign ≠ 0 := by
    rw [Ne, EuclideanGeometry.oangle_sign_eq_zero_iff_collinear]
    exact fun h13 => h2.left_notMem (h13.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h9)
  have h13 : ∡ B C D = ∡ B A D + ↑π := by
    rcases Real.Angle.two_zsmul_eq_iff.1 h10.symm with h14 | h14
    · rw [h14] at h11
      generalize (∡ B A D).sign = σ at h11 h12
      exfalso
      revert h11 h12
      cases σ <;> decide +kernel
    · exact h14
  have h15 : Real.cos (∠ B C D) = Real.cos (π - (10 * π / 180)) := by
    rw [← EuclideanGeometry.cos_oangle_eq_cos_angle h7.symm h8.symm, h13, Real.Angle.cos_add_pi, EuclideanGeometry.cos_oangle_eq_cos_angle h5.symm h6.symm, EuclideanGeometry.angle_comm B A D, h3, ← Real.cos_pi_sub]
  have h16 := Real.injOn_cos ⟨EuclideanGeometry.angle_nonneg _ _ _, EuclideanGeometry.angle_le_pi _ _ _⟩ ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ h15
  rw [h16] at h4
  linarith [Real.pi_pos]
<|/tool|>
<|A|>reject cyclic claim<|/A|><|endoftext|>
```

```lane
stage: 10.2
lane: validate_pair_bd
tool: lean
kind: verdict
type: valid opposite pair => label
type: reject cyclic claim => label
op: search('°', q) => cyclic_exists_verdict_b_to_d_deg_deg(n1, n2)
op: search(r'are \$\d+π', q) => cyclic_exists_verdict_b_to_d_kpi_n_pi_n(n1, n2, n3)
op: cyclic_exists_verdict_b_to_d_pi_n_kpi_n(n1, n2, n3)
```

```record
stage: 10.2
lane: validate_pair_bd
seed: 16
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a reject; 89° is changed to 90°
tokens: 1100
---
Opposite angles $B,D$ in a claimed cyclic quadrilateral are $91°$ and $90°$. Determine the pair.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), EuclideanGeometry.Cospherical ({A, B, C, D} : Set (EuclideanSpace ℝ (Fin 2))) ∧ line[ℝ, A, C].SOppSide B D ∧ ∠ A B C = 91 * π / 180 ∧ ∠ C D A = 90 * π / 180 := by
  rintro ⟨A, B, C, D, h1, h2, h3, h4⟩
  have i1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h5 : B ≠ A := fun h6 => h2.left_notMem (h6 ▸ left_mem_affineSpan_pair ℝ A C)
  have h6 : B ≠ C := fun h7 => h2.left_notMem (h7 ▸ right_mem_affineSpan_pair ℝ A C)
  have h7 : D ≠ A := fun h8 => h2.right_notMem (h8 ▸ left_mem_affineSpan_pair ℝ A C)
  have h8 : D ≠ C := fun h9 => h2.right_notMem (h9 ▸ right_mem_affineSpan_pair ℝ A C)
  have h9 : A ≠ C := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_of_ne h5.symm] at h3
    linarith [Real.pi_pos]
  have h10 := (h1.subset (by intro p q0; simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at q0 ⊢; tauto : ({A, B, D, C} : Set (EuclideanSpace ℝ (Fin 2))) ⊆ {A, B, C, D})).two_zsmul_oangle_eq h5 h6 h7 h8
  have h11 := h2.oangle_sign_eq_neg (left_mem_affineSpan_pair ℝ A C) (right_mem_affineSpan_pair ℝ A C)
  have h12 : (∡ A B C).sign ≠ 0 := by
    rw [Ne, EuclideanGeometry.oangle_sign_eq_zero_iff_collinear]
    exact fun h13 => h2.left_notMem (h13.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h9)
  have h13 : ∡ A D C = ∡ A B C + ↑π := by
    rcases Real.Angle.two_zsmul_eq_iff.1 h10.symm with h14 | h14
    · rw [h14] at h11
      generalize (∡ A B C).sign = σ at h11 h12
      exfalso
      revert h11 h12
      cases σ <;> decide +kernel
    · exact h14
  have h15 : Real.cos (∠ C D A) = Real.cos (π - (91 * π / 180)) := by
    rw [EuclideanGeometry.angle_comm C D A]
    rw [← EuclideanGeometry.cos_oangle_eq_cos_angle h7.symm h8.symm, h13, Real.Angle.cos_add_pi, EuclideanGeometry.cos_oangle_eq_cos_angle h5.symm h6.symm, h3, ← Real.cos_pi_sub]
  have h16 := Real.injOn_cos ⟨EuclideanGeometry.angle_nonneg _ _ _, EuclideanGeometry.angle_le_pi _ _ _⟩ ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ h15
  rw [h16] at h4
  linarith [Real.pi_pos]
<|/tool|>
<|A|>reject cyclic claim<|/A|><|endoftext|>
```

```lane
stage: 10.2
lane: reject_pair_bd
tool: lean
kind: verdict
type: valid opposite pair => label
type: reject cyclic claim => label
op: cyclic_exists_verdict_b_to_d_deg_deg(n1, n2)
```

```record
stage: 10.2
lane: reject_pair_bd
seed: 17
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a valid pair; D=61° is changed to 60°
tokens: 2529
---
A cyclic claim gives opposite angles $B=120°$ and $D=60°$. Determine the claim.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ∃ A B C D : EuclideanSpace ℝ (Fin 2), EuclideanGeometry.Cospherical ({A, B, C, D} : Set (EuclideanSpace ℝ (Fin 2))) ∧ line[ℝ, A, C].SOppSide B D ∧ ∠ A B C = 120 * π / 180 ∧ ∠ C D A = 60 * π / 180 := by
  have QA : ∀ x : ℝ, 0 < x → x < π → ∠ (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, Real.cos (x / 2) / Real.sin (x / 2)] !₂[-1, 0] = x := by
    intro x q1 q2
    have q3 : 0 < Real.sin (x / 2) := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith)
    have q4 := Real.sin_sq_add_cos_sq (x / 2)
    have q5 : ∀ w : ℝ, w ^ 2 = 1 → ‖(!₂[w, 0] : EuclideanSpace ℝ (Fin 2)) -ᵥ !₂[0, Real.cos (x / 2) / Real.sin (x / 2)]‖ = 1 / Real.sin (x / 2) := by
      intro w q6
      rw [vsub_eq_sub, EuclideanSpace.norm_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by positivity)]
      simp [Fin.sum_univ_two, sq_abs]
      field_simp
      nlinarith [q6]
    rw [EuclideanGeometry.angle, InnerProductGeometry.angle, q5 1 (by norm_num), q5 (-1) (by norm_num)]
    conv_rhs => rw [← Real.arccos_cos q1.le q2.le]
    congr 1
    simp [PiLp.inner_apply, Fin.sum_univ_two]
    rw [show x = 2 * (x / 2) by ring, Real.cos_two_mul]
    field_simp
    nlinarith
  have QC : ∀ x : ℝ, 0 < x → x < π → ∠ (!₂[-1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, -(Real.cos (x / 2) / Real.sin (x / 2))] !₂[1, 0] = x := by
    intro x q1 q2
    have q3 : 0 < Real.sin (x / 2) := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith)
    have q4 := Real.sin_sq_add_cos_sq (x / 2)
    have q5 : ∀ w : ℝ, w ^ 2 = 1 → ‖(!₂[w, 0] : EuclideanSpace ℝ (Fin 2)) -ᵥ !₂[0, -(Real.cos (x / 2) / Real.sin (x / 2))]‖ = 1 / Real.sin (x / 2) := by
      intro w q6
      rw [vsub_eq_sub, EuclideanSpace.norm_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by positivity)]
      simp [Fin.sum_univ_two, sq_abs]
      field_simp
      nlinarith [q6]
    rw [EuclideanGeometry.angle, InnerProductGeometry.angle, q5 (-1) (by norm_num), q5 1 (by norm_num)]
    conv_rhs => rw [← Real.arccos_cos q1.le q2.le]
    congr 1
    simp [PiLp.inner_apply, Fin.sum_univ_two]
    rw [show x = 2 * (x / 2) by ring, Real.cos_two_mul]
    field_simp
    nlinarith
  set y := Real.cos ((120 * π / 180) / 2) / Real.sin ((120 * π / 180) / 2) with gy
  set z := Real.cos ((π - (120 * π / 180)) / 2) / Real.sin ((π - (120 * π / 180)) / 2) with gz
  have p1 : 0 < Real.sin ((120 * π / 180) / 2) := Real.sin_pos_of_pos_of_lt_pi (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  have p2 : 0 < Real.cos ((120 * π / 180) / 2) := Real.cos_pos_of_mem_Ioo ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
  have p3 : 0 < y := div_pos p2 p1
  have p6 : 0 < Real.sin ((π - (120 * π / 180)) / 2) := Real.sin_pos_of_pos_of_lt_pi (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  have p7 : 0 < Real.cos ((π - (120 * π / 180)) / 2) := Real.cos_pos_of_mem_Ioo ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
  have p5 : 0 < z := div_pos p7 p6
  have p4 : y * z = 1 := by
    rw [gy, gz, show (π - (120 * π / 180)) / 2 = π / 2 - (120 * π / 180) / 2 by ring, Real.cos_pi_div_two_sub, Real.sin_pi_div_two_sub]
    rw [div_mul_div_comm, mul_comm (Real.cos _) (Real.sin _), div_self (mul_pos p1 p2).ne']
  have g3 : (0 : EuclideanSpace ℝ (Fin 2)) ∈ line[ℝ, (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)), !₂[-1, 0]] := by
    convert AffineMap.lineMap_mem_affineSpan_pair (1 / 2 : ℝ) (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[-1, 0] using 1
    ext i
    fin_cases i <;> norm_num [AffineMap.lineMap_apply]
  have g4 : (!₂[0, y] : EuclideanSpace ℝ (Fin 2)) ∉ line[ℝ, (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)), !₂[-1, 0]] := by
    rw [mem_affineSpan_pair_iff_exists_lineMap_eq]
    rintro ⟨r, g5⟩
    have g6 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) g5
    simp [AffineMap.lineMap_apply] at g6
    linarith
  have g2 : line[ℝ, (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)), !₂[-1, 0]].SOppSide !₂[0, y] !₂[0, -z] := by
    refine Sbtw.sOppSide_of_notMem_of_mem ⟨⟨y / (y + z), ⟨by positivity, by rw [div_le_one (by positivity)]; linarith⟩, ?_⟩, ?_, ?_⟩ g4 g3
    · ext i
      fin_cases i <;> simp [AffineMap.lineMap_apply]
      field_simp
      ring
    · intro g7
      have g8 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) g7
      simp at g8
      linarith
    · intro g7
      have g8 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) g7
      simp at g8
      linarith
  have g9 : ∠ (!₂[1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, y] !₂[-1, 0] = 120 * π / 180 := QA _ (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  have g10 : ∠ (!₂[-1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, -z] !₂[1, 0] = (π - (120 * π / 180)) := QC _ (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  have g1 : EuclideanGeometry.Cospherical ({!₂[1, 0], !₂[0, y], !₂[-1, 0], !₂[0, -z]} : Set (EuclideanSpace ℝ (Fin 2))) := by
    refine ⟨!₂[0, (y - z) / 2], (y + z) / 2, ?_⟩
    simp only [Set.mem_insert_iff, Set.mem_singleton_iff]
    rintro p (rfl | rfl | rfl | rfl) <;> rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by positivity)] <;> simp [Fin.sum_univ_two, Real.dist_eq, sq_abs] <;> nlinarith [p4]
  exact ⟨!₂[1, 0], !₂[0, y], !₂[-1, 0], !₂[0, -z], g1, g2, g9, g10.trans (by ring)⟩
<|/tool|>
<|A|>valid opposite pair<|/A|><|endoftext|>
```

**10.3 statement.** `A B ∈ s`, `s.IsTangentAt A line[ℝ, A, T]`, `B ≠ A`,
`T ≠ A`, the arc `o.oangle (A -ᵥ s.center) (B -ᵥ s.center)` and the sign
hypothesis `(o.oangle (T -ᵥ A) (B -ᵥ A)).sign = 1`. The proof: the tangent is
perpendicular to the radius (`IsTangentAt.inner_left_eq_zero_of_mem`, so
`2 • ∡TAO = π`), the base angle of the isosceles triangle OAB is
`Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left`, and their sum is
`∡TAB`; then the half-angle step of 10.1.

```lane
stage: 10.3
lane: angle_from_arc
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('°', q) => tangent_chord_angle_deg(n1)
op: tangent_chord_angle_pi_n(n1)
```

```record
stage: 10.3
lane: angle_from_arc
seed: 2
source: sampler
tool: lean
kind: value
tokens: 1271
---
A tangent at $A$ and chord $AB$ intercept arc $AB=136°$. Recover the tangent-chord angle.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B T : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : s.IsTangentAt A line[ℝ, A, T]) (h4 : B ≠ A) (h5 : T ≠ A) (h6 : o.oangle (A -ᵥ s.center) (B -ᵥ s.center) = ↑(136 * π / 180)) (h7 : (o.oangle (T -ᵥ A) (B -ᵥ A)).sign = 1) : ∠ T A B = 68 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : s.center ≠ A := fun h9 => h4 (by rw [EuclideanGeometry.mem_sphere, ← h9, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h9] at h2)
  have h9 : (2 : ℤ) • ∡ T A s.center = ↑π := by
    have h10 := h3.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ A T)
    rw [← neg_vsub_eq_vsub_rev s.center A, inner_neg_right, neg_eq_zero] at h10
    rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h10 with h11 | h11 | h11 | h11
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h5
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h8
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h11)
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h11)
  have h10 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h4
  have h11 := EuclideanGeometry.oangle_add h5 h8 h4
  have h12 : ∡ A s.center B = (2 : ℤ) • ∡ T A B := by
    rw [← h11, smul_add, h9, show (2 : ℤ) • ∡ s.center A B = ↑π - ∡ B s.center A by rw [h10]; abel, EuclideanGeometry.oangle_rev A s.center B, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
  have h13 : (↑(136 * π / 180) : Real.Angle) = (2 : ℤ) • ∡ T A B := h6 ▸ h12
  rw [show (136 * π / 180 : ℝ) = (2 : ℤ) • (136 * π / 180 / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at h13
  have h14 : (↑(136 * π / 180 / 2) : Real.Angle).sign = 1 := Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 (by rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]; exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
  rcases Real.Angle.two_zsmul_eq_iff.1 h13.symm with h15 | h15
  · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h5 h4, h15]
    exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩).trans (by ring)
  · have h16 : (∡ T A B).sign = 1 := h7
    rw [h15, Real.Angle.sign_add_pi, h14] at h16
    exact absurd h16 (by decide +kernel)
<|/tool|>
<|A|>68°<|/A|><|endoftext|>
```


```lane
stage: 10.3
lane: near_diameter_tangent
tool: lean
kind: value
type: expr
hole-type: ℝ
op: tangent_chord_angle_deg(n1)
```

```record
stage: 10.3
lane: near_diameter_tangent
seed: 7
source: sampler
tool: lean
kind: value
tokens: 1265
---
A tangent-chord angle intercepts a near-diameter arc of $178°$. Calculate the angle.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B T : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : s.IsTangentAt A line[ℝ, A, T]) (h4 : B ≠ A) (h5 : T ≠ A) (h6 : o.oangle (A -ᵥ s.center) (B -ᵥ s.center) = ↑(178 * π / 180)) (h7 : (o.oangle (T -ᵥ A) (B -ᵥ A)).sign = 1) : ∠ T A B = 89 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : s.center ≠ A := fun h9 => h4 (by rw [EuclideanGeometry.mem_sphere, ← h9, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h9] at h2)
  have h9 : (2 : ℤ) • ∡ T A s.center = ↑π := by
    have h10 := h3.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ A T)
    rw [← neg_vsub_eq_vsub_rev s.center A, inner_neg_right, neg_eq_zero] at h10
    rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h10 with h11 | h11 | h11 | h11
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h5
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h8
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h11)
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h11)
  have h10 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h4
  have h11 := EuclideanGeometry.oangle_add h5 h8 h4
  have h12 : ∡ A s.center B = (2 : ℤ) • ∡ T A B := by
    rw [← h11, smul_add, h9, show (2 : ℤ) • ∡ s.center A B = ↑π - ∡ B s.center A by rw [h10]; abel, EuclideanGeometry.oangle_rev A s.center B, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
  have h13 : (↑(178 * π / 180) : Real.Angle) = (2 : ℤ) • ∡ T A B := h6 ▸ h12
  rw [show (178 * π / 180 : ℝ) = (2 : ℤ) • (178 * π / 180 / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at h13
  have h14 : (↑(178 * π / 180 / 2) : Real.Angle).sign = 1 := Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 (by rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]; exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
  rcases Real.Angle.two_zsmul_eq_iff.1 h13.symm with h15 | h15
  · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h5 h4, h15]
    exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩).trans (by ring)
  · have h16 : (∡ T A B).sign = 1 := h7
    rw [h15, Real.Angle.sign_add_pi, h14] at h16
    exact absurd h16 (by decide +kernel)
<|/tool|>
<|A|>89°<|/A|><|endoftext|>
```

```record
stage: 10.3
lane: near_diameter_tangent
seed: 16
source: sampler
tool: lean
kind: value
tokens: 1266
---
A tangent-chord angle intercepts a near-diameter arc of $180°$. What is the angle.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B T : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : s.IsTangentAt A line[ℝ, A, T]) (h4 : B ≠ A) (h5 : T ≠ A) (h6 : o.oangle (A -ᵥ s.center) (B -ᵥ s.center) = ↑(180 * π / 180)) (h7 : (o.oangle (T -ᵥ A) (B -ᵥ A)).sign = 1) : ∠ T A B = 90 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : s.center ≠ A := fun h9 => h4 (by rw [EuclideanGeometry.mem_sphere, ← h9, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h9] at h2)
  have h9 : (2 : ℤ) • ∡ T A s.center = ↑π := by
    have h10 := h3.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ A T)
    rw [← neg_vsub_eq_vsub_rev s.center A, inner_neg_right, neg_eq_zero] at h10
    rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h10 with h11 | h11 | h11 | h11
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h5
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h8
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h11)
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h11)
  have h10 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h4
  have h11 := EuclideanGeometry.oangle_add h5 h8 h4
  have h12 : ∡ A s.center B = (2 : ℤ) • ∡ T A B := by
    rw [← h11, smul_add, h9, show (2 : ℤ) • ∡ s.center A B = ↑π - ∡ B s.center A by rw [h10]; abel, EuclideanGeometry.oangle_rev A s.center B, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
  have h13 : (↑(180 * π / 180) : Real.Angle) = (2 : ℤ) • ∡ T A B := h6 ▸ h12
  rw [show (180 * π / 180 : ℝ) = (2 : ℤ) • (180 * π / 180 / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at h13
  have h14 : (↑(180 * π / 180 / 2) : Real.Angle).sign = 1 := Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 (by rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]; exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
  rcases Real.Angle.two_zsmul_eq_iff.1 h13.symm with h15 | h15
  · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h5 h4, h15]
    exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩).trans (by ring)
  · have h16 : (∡ T A B).sign = 1 := h7
    rw [h15, Real.Angle.sign_add_pi, h14] at h16
    exact absurd h16 (by decide +kernel)
<|/tool|>
<|A|>90°<|/A|><|endoftext|>
```

```lane
stage: 10.3
lane: opposite_arc_angle
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('°', q) => tangent_chord_angle_deg(n1)
op: tangent_chord_angle_kpi_n(n1, n2)
```

```record
stage: 10.3
lane: opposite_arc_angle
seed: 17
source: sampler
tool: lean
kind: value
tokens: 1265
---
A tangent-chord angle opens toward the opposite arc of $240°$. Calculate the angle.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B T : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : s.IsTangentAt A line[ℝ, A, T]) (h4 : B ≠ A) (h5 : T ≠ A) (h6 : o.oangle (A -ᵥ s.center) (B -ᵥ s.center) = ↑(240 * π / 180)) (h7 : (o.oangle (T -ᵥ A) (B -ᵥ A)).sign = 1) : ∠ T A B = 120 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : s.center ≠ A := fun h9 => h4 (by rw [EuclideanGeometry.mem_sphere, ← h9, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h9] at h2)
  have h9 : (2 : ℤ) • ∡ T A s.center = ↑π := by
    have h10 := h3.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ A T)
    rw [← neg_vsub_eq_vsub_rev s.center A, inner_neg_right, neg_eq_zero] at h10
    rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h10 with h11 | h11 | h11 | h11
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h5
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h8
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h11)
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h11)
  have h10 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h4
  have h11 := EuclideanGeometry.oangle_add h5 h8 h4
  have h12 : ∡ A s.center B = (2 : ℤ) • ∡ T A B := by
    rw [← h11, smul_add, h9, show (2 : ℤ) • ∡ s.center A B = ↑π - ∡ B s.center A by rw [h10]; abel, EuclideanGeometry.oangle_rev A s.center B, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
  have h13 : (↑(240 * π / 180) : Real.Angle) = (2 : ℤ) • ∡ T A B := h6 ▸ h12
  rw [show (240 * π / 180 : ℝ) = (2 : ℤ) • (240 * π / 180 / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at h13
  have h14 : (↑(240 * π / 180 / 2) : Real.Angle).sign = 1 := Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 (by rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]; exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
  rcases Real.Angle.two_zsmul_eq_iff.1 h13.symm with h15 | h15
  · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h5 h4, h15]
    exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩).trans (by ring)
  · have h16 : (∡ T A B).sign = 1 := h7
    rw [h15, Real.Angle.sign_add_pi, h14] at h16
    exact absurd h16 (by decide +kernel)
<|/tool|>
<|A|>120°<|/A|><|endoftext|>
```

```record
stage: 10.3
lane: opposite_arc_angle
seed: 25
source: sampler
tool: lean
kind: value
tokens: 1266
---
A tangent-chord angle opens toward the opposite arc of $358°$. What is the angle.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B T : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : s.IsTangentAt A line[ℝ, A, T]) (h4 : B ≠ A) (h5 : T ≠ A) (h6 : o.oangle (A -ᵥ s.center) (B -ᵥ s.center) = ↑(358 * π / 180)) (h7 : (o.oangle (T -ᵥ A) (B -ᵥ A)).sign = 1) : ∠ T A B = 179 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : s.center ≠ A := fun h9 => h4 (by rw [EuclideanGeometry.mem_sphere, ← h9, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h9] at h2)
  have h9 : (2 : ℤ) • ∡ T A s.center = ↑π := by
    have h10 := h3.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ A T)
    rw [← neg_vsub_eq_vsub_rev s.center A, inner_neg_right, neg_eq_zero] at h10
    rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h10 with h11 | h11 | h11 | h11
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h5
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h8
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h11)
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h11)
  have h10 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h4
  have h11 := EuclideanGeometry.oangle_add h5 h8 h4
  have h12 : ∡ A s.center B = (2 : ℤ) • ∡ T A B := by
    rw [← h11, smul_add, h9, show (2 : ℤ) • ∡ s.center A B = ↑π - ∡ B s.center A by rw [h10]; abel, EuclideanGeometry.oangle_rev A s.center B, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
  have h13 : (↑(358 * π / 180) : Real.Angle) = (2 : ℤ) • ∡ T A B := h6 ▸ h12
  rw [show (358 * π / 180 : ℝ) = (2 : ℤ) • (358 * π / 180 / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at h13
  have h14 : (↑(358 * π / 180 / 2) : Real.Angle).sign = 1 := Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 (by rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]; exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
  rcases Real.Angle.two_zsmul_eq_iff.1 h13.symm with h15 | h15
  · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h5 h4, h15]
    exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩).trans (by ring)
  · have h16 : (∡ T A B).sign = 1 := h7
    rw [h15, Real.Angle.sign_add_pi, h14] at h16
    exact absurd h16 (by decide +kernel)
<|/tool|>
<|A|>179°<|/A|><|endoftext|>
```

```lane
stage: 10.3
lane: arc_from_angle
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('°', q) => tangent_chord_arc_deg(n1)
op: search(r'angle \$\d+π', q) => tangent_chord_arc_kpi_n(n1, n2)
op: tangent_chord_arc_pi_n(n1)
```

```record
stage: 10.3
lane: arc_from_angle
seed: 6
source: sampler
tool: lean
kind: value
tokens: 1103
---
A tangent at $A$ makes angle $10°$ with chord $AB$. Compute intercepted arc $AB$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B T : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : s.IsTangentAt A line[ℝ, A, T]) (h4 : B ≠ A) (h5 : T ≠ A) (h6 : ∠ T A B = 10 * π / 180) (h7 : (o.oangle (T -ᵥ A) (B -ᵥ A)).sign = 1) : toIcoMod Real.two_pi_pos 0 (o.oangle (A -ᵥ s.center) (B -ᵥ s.center)).toReal = 20 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : s.center ≠ A := fun h9 => h4 (by rw [EuclideanGeometry.mem_sphere, ← h9, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h9] at h2)
  have h9 : (2 : ℤ) • ∡ T A s.center = ↑π := by
    have h10 := h3.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ A T)
    rw [← neg_vsub_eq_vsub_rev s.center A, inner_neg_right, neg_eq_zero] at h10
    rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h10 with h11 | h11 | h11 | h11
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h5
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h8
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h11)
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h11)
  have h10 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h4
  have h11 := EuclideanGeometry.oangle_add h5 h8 h4
  have h12 : ∡ A s.center B = (2 : ℤ) • ∡ T A B := by
    rw [← h11, smul_add, h9, show (2 : ℤ) • ∡ s.center A B = ↑π - ∡ B s.center A by rw [h10]; abel, EuclideanGeometry.oangle_rev A s.center B, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
  have h13 : o.oangle (A -ᵥ s.center) (B -ᵥ s.center) = ↑((2 : ℤ) • (10 * π / 180)) := by
    rw [Real.Angle.coe_zsmul, ← h6, ← EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h7]
    exact h12
  rw [h13, toIcoMod_eq_iff]
  obtain ⟨k, h14⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (Real.Angle.coe_toReal (↑((2 : ℤ) • (10 * π / 180)) : Real.Angle))
  refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, k, ?_⟩
  simp only [zsmul_eq_mul] at h14 ⊢
  push_cast at h14 ⊢
  linarith
<|/tool|>
<|A|>20°<|/A|><|endoftext|>
```

```record
stage: 10.3
lane: arc_from_angle
seed: 66
source: sampler
tool: lean
kind: value
tokens: 1110
---
A tangent at $A$ makes angle $120°$ with chord $AB$. What is intercepted arc $AB$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B T : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : s.IsTangentAt A line[ℝ, A, T]) (h4 : B ≠ A) (h5 : T ≠ A) (h6 : ∠ T A B = 120 * π / 180) (h7 : (o.oangle (T -ᵥ A) (B -ᵥ A)).sign = 1) : toIcoMod Real.two_pi_pos 0 (o.oangle (A -ᵥ s.center) (B -ᵥ s.center)).toReal = 240 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : s.center ≠ A := fun h9 => h4 (by rw [EuclideanGeometry.mem_sphere, ← h9, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h9] at h2)
  have h9 : (2 : ℤ) • ∡ T A s.center = ↑π := by
    have h10 := h3.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ A T)
    rw [← neg_vsub_eq_vsub_rev s.center A, inner_neg_right, neg_eq_zero] at h10
    rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h10 with h11 | h11 | h11 | h11
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h5
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h8
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h11)
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h11)
  have h10 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h4
  have h11 := EuclideanGeometry.oangle_add h5 h8 h4
  have h12 : ∡ A s.center B = (2 : ℤ) • ∡ T A B := by
    rw [← h11, smul_add, h9, show (2 : ℤ) • ∡ s.center A B = ↑π - ∡ B s.center A by rw [h10]; abel, EuclideanGeometry.oangle_rev A s.center B, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
  have h13 : o.oangle (A -ᵥ s.center) (B -ᵥ s.center) = ↑((2 : ℤ) • (120 * π / 180)) := by
    rw [Real.Angle.coe_zsmul, ← h6, ← EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h7]
    exact h12
  rw [h13, toIcoMod_eq_iff]
  obtain ⟨k, h14⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (Real.Angle.coe_toReal (↑((2 : ℤ) • (120 * π / 180)) : Real.Angle))
  refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, k, ?_⟩
  simp only [zsmul_eq_mul] at h14 ⊢
  push_cast at h14 ⊢
  linarith
<|/tool|>
<|A|>240°<|/A|><|endoftext|>
```

```lane
stage: 10.3
lane: minor_arc_from_tangent
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('°', q) => tangent_chord_arc_deg(n1)
op: tangent_chord_arc_pi_n(n1)
```

```record
stage: 10.3
lane: minor_arc_from_tangent
seed: 1
source: sampler
tool: lean
kind: value
tokens: 1098
---
A tangent-chord angle is $17°$. Solve for its intercepted minor arc.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B T : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : s.IsTangentAt A line[ℝ, A, T]) (h4 : B ≠ A) (h5 : T ≠ A) (h6 : ∠ T A B = 17 * π / 180) (h7 : (o.oangle (T -ᵥ A) (B -ᵥ A)).sign = 1) : toIcoMod Real.two_pi_pos 0 (o.oangle (A -ᵥ s.center) (B -ᵥ s.center)).toReal = 34 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : s.center ≠ A := fun h9 => h4 (by rw [EuclideanGeometry.mem_sphere, ← h9, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h9] at h2)
  have h9 : (2 : ℤ) • ∡ T A s.center = ↑π := by
    have h10 := h3.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ A T)
    rw [← neg_vsub_eq_vsub_rev s.center A, inner_neg_right, neg_eq_zero] at h10
    rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h10 with h11 | h11 | h11 | h11
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h5
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h8
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h11)
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h11)
  have h10 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h4
  have h11 := EuclideanGeometry.oangle_add h5 h8 h4
  have h12 : ∡ A s.center B = (2 : ℤ) • ∡ T A B := by
    rw [← h11, smul_add, h9, show (2 : ℤ) • ∡ s.center A B = ↑π - ∡ B s.center A by rw [h10]; abel, EuclideanGeometry.oangle_rev A s.center B, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
  have h13 : o.oangle (A -ᵥ s.center) (B -ᵥ s.center) = ↑((2 : ℤ) • (17 * π / 180)) := by
    rw [Real.Angle.coe_zsmul, ← h6, ← EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h7]
    exact h12
  rw [h13, toIcoMod_eq_iff]
  obtain ⟨k, h14⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (Real.Angle.coe_toReal (↑((2 : ℤ) • (17 * π / 180)) : Real.Angle))
  refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, k, ?_⟩
  simp only [zsmul_eq_mul] at h14 ⊢
  push_cast at h14 ⊢
  linarith
<|/tool|>
<|A|>34°<|/A|><|endoftext|>
```

```record
stage: 10.3
lane: minor_arc_from_tangent
seed: 18
source: sampler
tool: lean
kind: value
tokens: 1100
---
A tangent-chord angle is $63°$. Recover its intercepted minor arc.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B T : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : s.IsTangentAt A line[ℝ, A, T]) (h4 : B ≠ A) (h5 : T ≠ A) (h6 : ∠ T A B = 63 * π / 180) (h7 : (o.oangle (T -ᵥ A) (B -ᵥ A)).sign = 1) : toIcoMod Real.two_pi_pos 0 (o.oangle (A -ᵥ s.center) (B -ᵥ s.center)).toReal = 126 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : s.center ≠ A := fun h9 => h4 (by rw [EuclideanGeometry.mem_sphere, ← h9, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h9] at h2)
  have h9 : (2 : ℤ) • ∡ T A s.center = ↑π := by
    have h10 := h3.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ A T)
    rw [← neg_vsub_eq_vsub_rev s.center A, inner_neg_right, neg_eq_zero] at h10
    rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h10 with h11 | h11 | h11 | h11
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h5
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h8
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h11)
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h11)
  have h10 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h4
  have h11 := EuclideanGeometry.oangle_add h5 h8 h4
  have h12 : ∡ A s.center B = (2 : ℤ) • ∡ T A B := by
    rw [← h11, smul_add, h9, show (2 : ℤ) • ∡ s.center A B = ↑π - ∡ B s.center A by rw [h10]; abel, EuclideanGeometry.oangle_rev A s.center B, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
  have h13 : o.oangle (A -ᵥ s.center) (B -ᵥ s.center) = ↑((2 : ℤ) • (63 * π / 180)) := by
    rw [Real.Angle.coe_zsmul, ← h6, ← EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h7]
    exact h12
  rw [h13, toIcoMod_eq_iff]
  obtain ⟨k, h14⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (Real.Angle.coe_toReal (↑((2 : ℤ) • (63 * π / 180)) : Real.Angle))
  refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, k, ?_⟩
  simp only [zsmul_eq_mul] at h14 ⊢
  push_cast at h14 ⊢
  linarith
<|/tool|>
<|A|>126°<|/A|><|endoftext|>
```

```lane
stage: 10.3
lane: recover_chord_arc_pair
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('°', q) => tangent_chord_arc_deg(n1)
op: tangent_chord_arc_pi_n(n1)
```

```record
stage: 10.3
lane: recover_chord_arc_pair
seed: 9
source: sampler
tool: lean
kind: value
tokens: 1094
---
At $A$, a tangent makes $1°$ with chord $AB$. Give arc $AB$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B T : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : s.IsTangentAt A line[ℝ, A, T]) (h4 : B ≠ A) (h5 : T ≠ A) (h6 : ∠ T A B = 1 * π / 180) (h7 : (o.oangle (T -ᵥ A) (B -ᵥ A)).sign = 1) : toIcoMod Real.two_pi_pos 0 (o.oangle (A -ᵥ s.center) (B -ᵥ s.center)).toReal = 2 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : s.center ≠ A := fun h9 => h4 (by rw [EuclideanGeometry.mem_sphere, ← h9, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h9] at h2)
  have h9 : (2 : ℤ) • ∡ T A s.center = ↑π := by
    have h10 := h3.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ A T)
    rw [← neg_vsub_eq_vsub_rev s.center A, inner_neg_right, neg_eq_zero] at h10
    rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h10 with h11 | h11 | h11 | h11
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h5
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h8
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h11)
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h11)
  have h10 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h4
  have h11 := EuclideanGeometry.oangle_add h5 h8 h4
  have h12 : ∡ A s.center B = (2 : ℤ) • ∡ T A B := by
    rw [← h11, smul_add, h9, show (2 : ℤ) • ∡ s.center A B = ↑π - ∡ B s.center A by rw [h10]; abel, EuclideanGeometry.oangle_rev A s.center B, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
  have h13 : o.oangle (A -ᵥ s.center) (B -ᵥ s.center) = ↑((2 : ℤ) • (1 * π / 180)) := by
    rw [Real.Angle.coe_zsmul, ← h6, ← EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h7]
    exact h12
  rw [h13, toIcoMod_eq_iff]
  obtain ⟨k, h14⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (Real.Angle.coe_toReal (↑((2 : ℤ) • (1 * π / 180)) : Real.Angle))
  refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, k, ?_⟩
  simp only [zsmul_eq_mul] at h14 ⊢
  push_cast at h14 ⊢
  linarith
<|/tool|>
<|A|>2°<|/A|><|endoftext|>
```

```record
stage: 10.3
lane: recover_chord_arc_pair
seed: 27
source: sampler
tool: lean
kind: value
tokens: 1103
---
At $A$, a tangent makes $60°$ with chord $AB$. Solve for arc $AB$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B T : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : s.IsTangentAt A line[ℝ, A, T]) (h4 : B ≠ A) (h5 : T ≠ A) (h6 : ∠ T A B = 60 * π / 180) (h7 : (o.oangle (T -ᵥ A) (B -ᵥ A)).sign = 1) : toIcoMod Real.two_pi_pos 0 (o.oangle (A -ᵥ s.center) (B -ᵥ s.center)).toReal = 120 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : s.center ≠ A := fun h9 => h4 (by rw [EuclideanGeometry.mem_sphere, ← h9, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h9] at h2)
  have h9 : (2 : ℤ) • ∡ T A s.center = ↑π := by
    have h10 := h3.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ A T)
    rw [← neg_vsub_eq_vsub_rev s.center A, inner_neg_right, neg_eq_zero] at h10
    rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h10 with h11 | h11 | h11 | h11
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h5
    · exact absurd (vsub_eq_zero_iff_eq.1 h11) h8
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h11)
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h11)
  have h10 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h4
  have h11 := EuclideanGeometry.oangle_add h5 h8 h4
  have h12 : ∡ A s.center B = (2 : ℤ) • ∡ T A B := by
    rw [← h11, smul_add, h9, show (2 : ℤ) • ∡ s.center A B = ↑π - ∡ B s.center A by rw [h10]; abel, EuclideanGeometry.oangle_rev A s.center B, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
  have h13 : o.oangle (A -ᵥ s.center) (B -ᵥ s.center) = ↑((2 : ℤ) • (60 * π / 180)) := by
    rw [Real.Angle.coe_zsmul, ← h6, ← EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h7]
    exact h12
  rw [h13, toIcoMod_eq_iff]
  obtain ⟨k, h14⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (Real.Angle.coe_toReal (↑((2 : ℤ) • (60 * π / 180)) : Real.Angle))
  refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, k, ?_⟩
  simp only [zsmul_eq_mul] at h14 ⊢
  push_cast at h14 ⊢
  linarith
<|/tool|>
<|A|>120°<|/A|><|endoftext|>
```

```lane
stage: 10.3
lane: validate_tangent_chord
tool: lean
kind: verdict
type: valid tangent-chord data => label
type: reject tangent-chord claim => label
op: search('°', q) => tangent_chord_verdict_deg_deg(n2, n1)
op: tangent_chord_verdict_kpi_n_pi_n(n2, n3, n1)
```

```record
stage: 10.3
lane: validate_tangent_chord
seed: 4
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a reject; the arc 30° is changed to 32°
tokens: 1342
---
A tangent-chord angle is $15°$ and its arc is $32°$. Determine whether this is consistent.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ¬ ∃ (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B T : EuclideanSpace ℝ (Fin 2)), A ∈ s ∧ B ∈ s ∧ s.IsTangentAt A line[ℝ, A, T] ∧ B ≠ A ∧ T ≠ A ∧ o.oangle (A -ᵥ s.center) (B -ᵥ s.center) = ↑(32 * π / 180) ∧ (o.oangle (T -ᵥ A) (B -ᵥ A)).sign = 1 ∧ ∠ T A B = 15 * π / 180 := by
  rintro ⟨s, A, B, T, h1, h2, h3, h4, h5, h6, h7, h8⟩
  have h9 : ∠ T A B = 32 * π / 180 / 2 := by
    letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
    have h10 : s.center ≠ A := fun h11 => h4 (by rw [EuclideanGeometry.mem_sphere, ← h11, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h11] at h2)
    have h11 : (2 : ℤ) • ∡ T A s.center = ↑π := by
      have h12 := h3.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ A T)
      rw [← neg_vsub_eq_vsub_rev s.center A, inner_neg_right, neg_eq_zero] at h12
      rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h12 with h13 | h13 | h13 | h13
      · exact absurd (vsub_eq_zero_iff_eq.1 h13) h5
      · exact absurd (vsub_eq_zero_iff_eq.1 h13) h10
      · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h13)
      · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h13)
    have h12 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h4
    have h13 := EuclideanGeometry.oangle_add h5 h10 h4
    have h14 : ∡ A s.center B = (2 : ℤ) • ∡ T A B := by
      rw [← h13, smul_add, h11, show (2 : ℤ) • ∡ s.center A B = ↑π - ∡ B s.center A by rw [h12]; abel, EuclideanGeometry.oangle_rev A s.center B, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
    have h15 : (↑(32 * π / 180) : Real.Angle) = (2 : ℤ) • ∡ T A B := h6 ▸ h14
    rw [show (32 * π / 180 : ℝ) = (2 : ℤ) • (32 * π / 180 / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at h15
    have h16 : (↑(32 * π / 180 / 2) : Real.Angle).sign = 1 := Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 (by rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]; exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
    rcases Real.Angle.two_zsmul_eq_iff.1 h15.symm with h17 | h17
    · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h5 h4, h17]
      exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
    · have h18 : (∡ T A B).sign = 1 := h7
      rw [h17, Real.Angle.sign_add_pi, h16] at h18
      exact absurd h18 (by decide +kernel)
  rw [h9] at h8
  linarith [Real.pi_pos]
<|/tool|>
<|A|>reject tangent-chord claim<|/A|><|endoftext|>
```

```lane
stage: 10.3
lane: reject_wrong_tangent_angle
tool: lean
kind: verdict
type: valid tangent-chord data => label
type: reject tangent-chord claim => label
op: tangent_chord_verdict_deg_deg(n1, n2)
```

```record
stage: 10.3
lane: reject_wrong_tangent_angle
seed: 13
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a valid pair; the angle 47° is changed to 46°
tokens: 2635
---
A tangent and chord intercept arc $92°$, but the angle is claimed to be $46°$. Find the claim.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ∃ (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B T : EuclideanSpace ℝ (Fin 2)), A ∈ s ∧ B ∈ s ∧ s.IsTangentAt A line[ℝ, A, T] ∧ B ≠ A ∧ T ≠ A ∧ o.oangle (A -ᵥ s.center) (B -ᵥ s.center) = ↑(92 * π / 180) ∧ (o.oangle (T -ᵥ A) (B -ᵥ A)).sign = 1 ∧ ∠ T A B = 46 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  set v : EuclideanSpace ℝ (Fin 2) := !₂[1, 0]
  have k1 : v ≠ 0 := by
    intro k
    have k2 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) k
    simp [v] at k2
  have k2 : ‖v‖ = 1 := by simp [v, EuclideanSpace.norm_eq]
  have K1 : ∀ a b : ℝ, o.rotation (↑b) v - o.rotation (↑a) v = (2 * Real.sin ((b - a) / 2)) • o.rotation (↑((a + b) / 2 + π / 2)) v := by
    intro a b
    obtain ⟨m, d, rfl, rfl⟩ : ∃ m d : ℝ, a = m - d ∧ b = m + d := ⟨(a + b) / 2, (b - a) / 2, by ring, by ring⟩
    rw [show (m + d - (m - d)) / 2 = d by ring, show (m - d + (m + d)) / 2 = m by ring]
    simp only [o.rotation_apply, Real.Angle.cos_coe, Real.Angle.sin_coe, Real.cos_add, Real.cos_sub, Real.sin_add, Real.sin_sub, Real.cos_pi_div_two, Real.sin_pi_div_two]
    module
  have K2 : ∀ a b : ℝ, o.oangle (o.rotation (↑a) v) (o.rotation (↑b) v) = ↑(b - a) := by
    intro a b
    rw [o.oangle_rotation_left (by simpa using k1) (by simpa using k1), o.oangle_rotation_right k1 (by simpa using k1), o.oangle_self, zero_add, ← Real.Angle.coe_sub]
  have K3 : ∀ a : ℝ, o.rotation (↑a) v ∈ EuclideanGeometry.Sphere.mk (0 : EuclideanSpace ℝ (Fin 2)) 1 := by
    intro a
    rw [EuclideanGeometry.mem_sphere, dist_zero_right, LinearIsometryEquiv.norm_map, k2]
  have K4 : ∀ a p r : ℝ, 0 < Real.sin ((p - a) / 2) → 0 < Real.sin ((r - a) / 2) → o.oangle (o.rotation (↑p) v -ᵥ o.rotation (↑a) v) (o.rotation (↑r) v -ᵥ o.rotation (↑a) v) = ↑((r - p) / 2) := by
    intro a p r k3 k4
    rw [vsub_eq_sub, vsub_eq_sub, K1, K1, o.oangle_smul_left_of_pos _ _ (by linarith), o.oangle_smul_right_of_pos _ _ (by linarith), K2]
    congr 1
    ring
  have K5 : ∀ a b : ℝ, 0 < Real.sin ((b - a) / 2) → o.rotation (↑b) v ≠ o.rotation (↑a) v := by
    intro a b k3 k4
    have k5 := K1 a b
    rw [k4, sub_self, eq_comm, smul_eq_zero] at k5
    rcases k5 with k5 | k5
    · linarith
    · exact k1 ((LinearIsometryEquiv.map_eq_zero_iff _).1 k5)
  have S : ∀ x : ℝ, 0 < x → x < π → 0 < Real.sin x := fun _ => Real.sin_pos_of_pos_of_lt_pi
  have SG : ∀ x : ℝ, 0 < x → x < π → (↑x : Real.Angle).sign = 1 := by
    intro x k3 k4
    apply Real.Angle.toReal_mem_Ioo_iff_sign_pos.1
    rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, k4.le⟩]
    exact ⟨k3, k4⟩
  have m1 := K3 0
  have m2 := K3 (92 * π / 180)
  have m0 : o.rotation (↑(0 : ℝ)) v + o.rotation (↑(π / 2 : ℝ)) v -ᵥ o.rotation (↑(0 : ℝ)) v = o.rotation (↑(π / 2 : ℝ)) v := by rw [vsub_eq_sub, add_sub_cancel_left]
  have m3 : (EuclideanGeometry.Sphere.mk (0 : EuclideanSpace ℝ (Fin 2)) 1).IsTangentAt (o.rotation (↑(0 : ℝ)) v) line[ℝ, o.rotation (↑(0 : ℝ)) v, o.rotation (↑(0 : ℝ)) v + o.rotation (↑(π / 2 : ℝ)) v] := by
    refine EuclideanGeometry.Sphere.IsTangentAt_of_angle_eq_pi_div_two ?_ m1
    rw [EuclideanGeometry.angle, m0, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
    simp only [vsub_eq_sub, zero_sub, inner_neg_right, neg_eq_zero]
    rw [Real.Angle.coe_zero, o.rotation_zero, LinearIsometryEquiv.coe_refl, id_eq, o.rotation_pi_div_two]
    exact o.inner_rightAngleRotation_self v
  have m4 := K5 0 (92 * π / 180) (S _ (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos]))
  have m5 : o.rotation (↑(0 : ℝ)) v + o.rotation (↑(π / 2 : ℝ)) v ≠ o.rotation (↑(0 : ℝ)) v := by
    intro m8
    rw [← sub_eq_zero, add_sub_cancel_left] at m8
    exact k1 ((LinearIsometryEquiv.map_eq_zero_iff _).1 m8)
  have m6 : o.oangle (o.rotation (↑(0 : ℝ)) v -ᵥ (EuclideanGeometry.Sphere.mk (0 : EuclideanSpace ℝ (Fin 2)) 1).center) (o.rotation (↑(92 * π / 180 : ℝ)) v -ᵥ (EuclideanGeometry.Sphere.mk (0 : EuclideanSpace ℝ (Fin 2)) 1).center) = ↑(92 * π / 180) := by
    simp only [vsub_eq_sub, sub_zero]
    rw [K2]
    congr 1
    ring
  have m9 : o.oangle (o.rotation (↑(0 : ℝ)) v + o.rotation (↑(π / 2 : ℝ)) v -ᵥ o.rotation (↑(0 : ℝ)) v) (o.rotation (↑(92 * π / 180 : ℝ)) v -ᵥ o.rotation (↑(0 : ℝ)) v) = ↑(92 * π / 180 / 2) := by
    rw [m0, vsub_eq_sub, K1, o.oangle_smul_right_of_pos _ _ (by linarith [S ((92 * π / 180 - 0) / 2) (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])]), K2]
    congr 1
    ring
  have m7 : (o.oangle (o.rotation (↑(0 : ℝ)) v + o.rotation (↑(π / 2 : ℝ)) v -ᵥ o.rotation (↑(0 : ℝ)) v) (o.rotation (↑(92 * π / 180 : ℝ)) v -ᵥ o.rotation (↑(0 : ℝ)) v)).sign = 1 := by
    rw [m9]
    exact SG _ (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  refine ⟨EuclideanGeometry.Sphere.mk 0 1, _, _, _, m1, m2, m3, m4, m5, m6, m7, ?_⟩
  have m10 : ∡ (o.rotation (↑(0 : ℝ)) v + o.rotation (↑(π / 2 : ℝ)) v) (o.rotation (↑(0 : ℝ)) v) (o.rotation (↑(92 * π / 180 : ℝ)) v) = ↑(92 * π / 180 / 2) := m9
  rw [EuclideanGeometry.angle_eq_abs_oangle_toReal m5 m4, m10]
  exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩).trans (by ring)
<|/tool|>
<|A|>valid tangent-chord data<|/A|><|endoftext|>
```

**10.4 statement.** `Cospherical {A, B, C, D}`, `∠ A P B = π` and
`∠ C P D = π` (P strictly inside both chords), the given lengths; the proof is
`EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi`. `u`
puts the chords on the axes.

```lane
stage: 10.4
lane: intersecting_chords
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: any(n[0] * n[1] == n[2] * x for x in n)
op: intersecting_chords(n1, n2, n3)
```

```record
stage: 10.4
lane: intersecting_chords
seed: 10
source: sampler
tool: lean
kind: value
tokens: 224
---
Chords $AB$ and $CD$ meet at $P$. If $PA=5$, $PB=49$, and $PC=1$, calculate $PD$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : ∠ A P B = π) (h3 : ∠ C P D = π) (h4 : dist A P = 5) (h5 : dist B P = 49) (h6 : dist C P = 1) : dist D P = 245 := by
  have h7 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi h1 h2 h3
  rw [h4, h5, h6] at h7
  linarith
<|/tool|>
<|A|>245<|/A|><|endoftext|>
```

```record
stage: 10.4
lane: intersecting_chords
seed: 316
source: sampler
tool: lean
kind: value
tokens: 240
---
Chords $AB$ and $CD$ meet at $P$. If $PA=100$, $PB=1,000$, and $PC=1$, compute $PD$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : ∠ A P B = π) (h3 : ∠ C P D = π) (h4 : dist A P = 100) (h5 : dist B P = 1000) (h6 : dist C P = 1) : dist D P = 100000 := by
  have h7 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi h1 h2 h3
  rw [h4, h5, h6] at h7
  linarith
<|/tool|>
<|A|>100,000<|/A|><|endoftext|>
```

```lane
stage: 10.4
lane: fractional_segment
tool: lean
kind: value
type: expr
hole-type: ℝ
op: intersecting_chords(n1, n2, n3)
```

```record
stage: 10.4
lane: fractional_segment
seed: 7
source: sampler
tool: lean
kind: value
tokens: 215
---
Chords meet with $PA=3$, $PB=5$, and $PC=2$. Calculate fractional $PD$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : ∠ A P B = π) (h3 : ∠ C P D = π) (h4 : dist A P = 3) (h5 : dist B P = 5) (h6 : dist C P = 2) : dist D P = 15 / 2 := by
  have h7 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi h1 h2 h3
  rw [h4, h5, h6] at h7
  linarith
<|/tool|>
<|A|>15/2<|/A|><|endoftext|>
```

```record
stage: 10.4
lane: fractional_segment
seed: 48
source: sampler
tool: lean
kind: value
tokens: 218
---
Chords meet with $PA=9$, $PB=10$, and $PC=4$. Recover fractional $PD$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : ∠ A P B = π) (h3 : ∠ C P D = π) (h4 : dist A P = 9) (h5 : dist B P = 10) (h6 : dist C P = 4) : dist D P = 45 / 2 := by
  have h7 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi h1 h2 h3
  rw [h4, h5, h6] at h7
  linarith
<|/tool|>
<|A|>45/2<|/A|><|endoftext|>
```

```lane
stage: 10.4
lane: recover_product
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] * n[1] in n
op: chord_product(n1, n2)
```

```record
stage: 10.4
lane: recover_product
seed: 17
source: sampler
tool: lean
kind: value
tokens: 215
---
At an interior point $P$, chord segments $PA=100$ and $PB=11$. Calculate the matching product on any other chord.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : ∠ A P B = π) (h3 : ∠ C P D = π) (h4 : dist A P = 100) (h5 : dist B P = 11) : dist C P * dist D P = 1100 := by
  have h6 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi h1 h2 h3
  rw [h4, h5] at h6
  linarith
<|/tool|>
<|A|>1,100<|/A|><|endoftext|>
```

```record
stage: 10.4
lane: recover_product
seed: 25
source: sampler
tool: lean
kind: value
tokens: 225
---
At an interior point $P$, chord segments $PA=100$ and $PB=1,000$. What is the matching product on any other chord.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : ∠ A P B = π) (h3 : ∠ C P D = π) (h4 : dist A P = 100) (h5 : dist B P = 1000) : dist C P * dist D P = 100000 := by
  have h6 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi h1 h2 h3
  rw [h4, h5] at h6
  linarith
<|/tool|>
<|A|>100,000<|/A|><|endoftext|>
```

```lane
stage: 10.4
lane: solve_first_segment
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: any(n[1] * n[2] == n[0] * x for x in n)
op: chord_first_segment(n1, n2, n3)
```

```record
stage: 10.4
lane: solve_first_segment
seed: 6
source: sampler
tool: lean
kind: value
tokens: 222
---
Two chords meet at $P$. If $PB=999$, $PC=1$, and $PD=4,995$, determine $PA$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : ∠ A P B = π) (h3 : ∠ C P D = π) (h4 : dist B P = 999) (h5 : dist C P = 1) (h6 : dist D P = 4995) : dist A P = 5 := by
  have h7 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi h1 h2 h3
  rw [h4, h5, h6] at h7
  linarith
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```record
stage: 10.4
lane: solve_first_segment
seed: 370
source: sampler
tool: lean
kind: value
tokens: 228
---
Two chords meet at $P$. If $PB=1,000$, $PC=100$, and $PD=250$, compute $PA$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : ∠ A P B = π) (h3 : ∠ C P D = π) (h4 : dist B P = 1000) (h5 : dist C P = 100) (h6 : dist D P = 250) : dist A P = 25 := by
  have h7 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi h1 h2 h3
  rw [h4, h5, h6] at h7
  linarith
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

```lane
stage: 10.4
lane: validate_chord_product
tool: lean
kind: verdict
type: valid chord products => label
type: reject chord configuration => label
op: chord_segments_verdict(n1, n2, n3, n4)
```

```record
stage: 10.4
lane: validate_chord_product
seed: 18
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a reject; 20 is changed to 21
tokens: 248
---
Intersecting chord segments are $1$, $100$, $5$, and $21$. Determine whether they fit.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ¬ ∃ A B C D P : EuclideanSpace ℝ (Fin 2), EuclideanGeometry.Cospherical {A, B, C, D} ∧ ∠ A P B = π ∧ ∠ C P D = π ∧ dist A P = 1 ∧ dist B P = 100 ∧ dist C P = 5 ∧ dist D P = 21 := by
  rintro ⟨A, B, C, D, P, h1, h2, h3, h4, h5, h6, h7⟩
  have h8 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi h1 h2 h3
  rw [h4, h5, h6, h7] at h8
  norm_num at h8
<|/tool|>
<|A|>reject chord configuration<|/A|><|endoftext|>
```

```lane
stage: 10.4
lane: reject_chord_product
tool: lean
kind: verdict
type: valid chord products => label
type: reject chord configuration => label
op: chord_segments_verdict(n1, n2, n3, n4)
```

```record
stage: 10.4
lane: reject_chord_product
seed: 4
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a valid set; PD=9 is changed to PD=8
tokens: 550
---
A proposed chord intersection has $PA=4$, $PB=2$, $PC=1$, $PD=8$. Determine the claim.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ∃ A B C D P : EuclideanSpace ℝ (Fin 2), EuclideanGeometry.Cospherical {A, B, C, D} ∧ ∠ A P B = π ∧ ∠ C P D = π ∧ dist A P = 4 ∧ dist B P = 2 ∧ dist C P = 1 ∧ dist D P = 8 := by
  refine ⟨!₂[-4, 0], !₂[2, 0], !₂[0, -1], !₂[0, 8], 0, ⟨!₂[-1, 7 / 2], dist (!₂[-4, 0] : EuclideanSpace ℝ (Fin 2)) !₂[-1, 7 / 2], ?_⟩, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · simp only [Set.mem_insert_iff, Set.mem_singleton_iff]
    rintro p (rfl | rfl | rfl | rfl) <;> norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, InnerProductGeometry.angle_eq_pi_iff]
    exact ⟨by simp, -1 / 2, by norm_num, by ext i; fin_cases i <;> norm_num⟩
  · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, InnerProductGeometry.angle_eq_pi_iff]
    exact ⟨by simp, -8, by norm_num, by ext i; fin_cases i <;> norm_num⟩
  all_goals norm_num [EuclideanSpace.dist_eq, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
<|/tool|>
<|A|>valid chord products<|/A|><|endoftext|>
```

**10.5 statement.** `A B ∈ s`, `P ∈ line[ℝ, A, B]`,
`s.IsTangentAt T line[ℝ, P, T]` and the lengths; the proof is
`Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant`. Two secants from P:
`Sphere.mul_dist_eq_abs_power` on each. `u` puts P at the origin, the secant
on the x-axis and T on the y-axis.

```lane
stage: 10.5
lane: secant_from_tangent
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == n[1]
op: tangent_secant_whole(n1, n2)
```

```record
stage: 10.5
lane: secant_from_tangent
seed: 6
source: sampler
tool: lean
kind: value
tokens: 238
---
From $P$, tangent $PT=100$ and secant near segment $PA=10$. Compute whole secant $PB$.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T A B : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : P ∈ line[ℝ, A, B]) (h4 : s.IsTangentAt T line[ℝ, P, T]) (h5 : dist P T = 100) (h6 : dist P A = 10) : dist P B = 1000 := by
  have h7 := EuclideanGeometry.Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant h1 h2 h3 h4
  rw [h5, h6] at h7
  linarith
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

```record
stage: 10.5
lane: secant_from_tangent
seed: 366
source: sampler
tool: lean
kind: value
tokens: 239
---
From $P$, tangent $PT=100$ and secant near segment $PA=10$. What is whole secant $PB$.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T A B : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : P ∈ line[ℝ, A, B]) (h4 : s.IsTangentAt T line[ℝ, P, T]) (h5 : dist P T = 100) (h6 : dist P A = 10) : dist P B = 1000 := by
  have h7 := EuclideanGeometry.Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant h1 h2 h3 h4
  rw [h5, h6] at h7
  linarith
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

```lane
stage: 10.5
lane: tangent_from_secant
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == n[1]
op: tangent_secant_tangent(n1, n2)
```

```record
stage: 10.5
lane: tangent_from_secant
seed: 2
source: sampler
tool: lean
kind: value
tokens: 245
---
From $P$, secant has $PA=1$ and whole $PB=100$. Recover tangent $PT$.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T A B : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : P ∈ line[ℝ, A, B]) (h4 : s.IsTangentAt T line[ℝ, P, T]) (h5 : dist P A = 1) (h6 : dist P B = 100) : dist P T = 10 := by
  have h7 := EuclideanGeometry.Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant h1 h2 h3 h4
  rw [h5, h6] at h7
  nlinarith [dist_nonneg (x := P) (y := T)]
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 10.5
lane: tangent_from_secant
seed: 56
source: sampler
tool: lean
kind: value
tokens: 252
---
From $P$, secant has $PA=10$ and whole $PB=1,000$. What is tangent $PT$.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T A B : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : P ∈ line[ℝ, A, B]) (h4 : s.IsTangentAt T line[ℝ, P, T]) (h5 : dist P A = 10) (h6 : dist P B = 1000) : dist P T = 100 := by
  have h7 := EuclideanGeometry.Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant h1 h2 h3 h4
  rw [h5, h6] at h7
  nlinarith [dist_nonneg (x := P) (y := T)]
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```lane
stage: 10.5
lane: recover_near_segment
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == n[1]
op: tangent_secant_near(n1, n2)
```

```record
stage: 10.5
lane: recover_near_segment
seed: 18
source: sampler
tool: lean
kind: value
tokens: 230
---
From $P$, tangent $PT=10$ and whole secant $PB=100$. Recover near segment $PA$.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T A B : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : P ∈ line[ℝ, A, B]) (h4 : s.IsTangentAt T line[ℝ, P, T]) (h5 : dist P T = 10) (h6 : dist P B = 100) : dist P A = 1 := by
  have h7 := EuclideanGeometry.Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant h1 h2 h3 h4
  rw [h5, h6] at h7
  linarith
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 10.5
lane: recover_near_segment
seed: 100
source: sampler
tool: lean
kind: value
tokens: 237
---
From $P$, tangent $PT=100$ and whole secant $PB=1,000$. Solve for near segment $PA$.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T A B : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : P ∈ line[ℝ, A, B]) (h4 : s.IsTangentAt T line[ℝ, P, T]) (h5 : dist P T = 100) (h6 : dist P B = 1000) : dist P A = 10 := by
  have h7 := EuclideanGeometry.Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant h1 h2 h3 h4
  rw [h5, h6] at h7
  linarith
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```lane
stage: 10.5
lane: compare_two_secants
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == n[1]
degenerate: n[0] * n[1] in n
op: secants_product(n1, n2)
```

```record
stage: 10.5
lane: compare_two_secants
seed: 12
source: sampler
tool: lean
kind: value
tokens: 260
---
Two secants leave point $P$. One has near-whole product $9\cdot16$. Find the other product.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : C ∈ s) (h4 : D ∈ s) (h5 : P ∈ line[ℝ, A, B]) (h6 : P ∈ line[ℝ, C, D]) (h7 : dist P A = 9) (h8 : dist P B = 16) : dist P C * dist P D = 144 := by
  have h9 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h5 h1 h2
  have h10 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h6 h3 h4
  rw [h7, h8] at h9
  linarith
<|/tool|>
<|A|>144<|/A|><|endoftext|>
```

```record
stage: 10.5
lane: compare_two_secants
seed: 293
source: sampler
tool: lean
kind: value
tokens: 273
---
Two secants leave point $P$. One has near-whole product $10\cdot1,000$. What is the other product.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : C ∈ s) (h4 : D ∈ s) (h5 : P ∈ line[ℝ, A, B]) (h6 : P ∈ line[ℝ, C, D]) (h7 : dist P A = 10) (h8 : dist P B = 1000) : dist P C * dist P D = 10000 := by
  have h9 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h5 h1 h2
  have h10 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h6 h3 h4
  rw [h7, h8] at h9
  linarith
<|/tool|>
<|A|>10,000<|/A|><|endoftext|>
```

```lane
stage: 10.5
lane: validate_secant_tangent
tool: lean
kind: verdict
type: valid tangent-secant data => label
type: reject tangent length => label
op: tangent_secant_verdict(n1, n2, n3)
```

```record
stage: 10.5
lane: validate_secant_tangent
seed: 4
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-4: the old lane never draws a reject; PT=12 is changed to PT=13
tokens: 267
---
Given $PT=13$, $PA=9$, and $PB=16$, determine whether the tangent-secant data fit.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T A B : EuclideanSpace ℝ (Fin 2)), A ∈ s ∧ B ∈ s ∧ P ∈ line[ℝ, A, B] ∧ s.IsTangentAt T line[ℝ, P, T] ∧ dist P T = 13 ∧ dist P A = 9 ∧ dist P B = 16 := by
  rintro ⟨s, P, T, A, B, h1, h2, h3, h4, h5, h6, h7⟩
  have h8 := EuclideanGeometry.Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant h1 h2 h3 h4
  rw [h5, h6, h7] at h8
  norm_num at h8
<|/tool|>
<|A|>reject tangent length<|/A|><|endoftext|>
```

```lane
stage: 10.5
lane: reject_bad_tangent
tool: lean
kind: verdict
type: valid tangent-secant data => label
type: reject tangent length => label
op: tangent_secant_verdict(n1, n2, n3)
```

```record
stage: 10.5
lane: reject_bad_tangent
seed: 5
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a valid tangent; the claim 13 is changed to 12
tokens: 953
---
A tangent from $P$ is claimed to be $12$ while $PA=9$ and $PB=16$. Determine the claim.
<|tool|>lean
import Mathlib
theorem t : ∃ (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T A B : EuclideanSpace ℝ (Fin 2)), A ∈ s ∧ B ∈ s ∧ P ∈ line[ℝ, A, B] ∧ s.IsTangentAt T line[ℝ, P, T] ∧ dist P T = 12 ∧ dist P A = 9 ∧ dist P B = 16 := by
  have h1 : (!₂[9, 0] : EuclideanSpace ℝ (Fin 2)) ∈ (EuclideanGeometry.Sphere.mk (!₂[25 / 2, 12] : EuclideanSpace ℝ (Fin 2)) (25 / 2 : ℝ)) := by
    rw [EuclideanGeometry.mem_sphere]
    norm_num [EuclideanSpace.dist_eq, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have h2 : (!₂[16, 0] : EuclideanSpace ℝ (Fin 2)) ∈ (EuclideanGeometry.Sphere.mk (!₂[25 / 2, 12] : EuclideanSpace ℝ (Fin 2)) (25 / 2 : ℝ)) := by
    rw [EuclideanGeometry.mem_sphere]
    norm_num [EuclideanSpace.dist_eq, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have h3 : (!₂[0, 12] : EuclideanSpace ℝ (Fin 2)) ∈ (EuclideanGeometry.Sphere.mk (!₂[25 / 2, 12] : EuclideanSpace ℝ (Fin 2)) (25 / 2 : ℝ)) := by
    rw [EuclideanGeometry.mem_sphere]
    norm_num [EuclideanSpace.dist_eq, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  refine ⟨(EuclideanGeometry.Sphere.mk (!₂[25 / 2, 12] : EuclideanSpace ℝ (Fin 2)) (25 / 2 : ℝ)), 0, !₂[0, 12], !₂[9, 0], !₂[16, 0], h1, h2, ?_, ?_, ?_, ?_, ?_⟩
  · convert AffineMap.lineMap_mem_affineSpan_pair (-9 / 7 : ℝ) (!₂[9, 0] : EuclideanSpace ℝ (Fin 2)) !₂[16, 0] using 1
    ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]
  · rw [EuclideanGeometry.Sphere.isTangentAt_iff_dist_sq_eq_power h3, EuclideanGeometry.Sphere.power]
    rw [EuclideanSpace.dist_eq, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity), Real.sq_sqrt (by positivity)]
    norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]
  all_goals norm_num [EuclideanSpace.dist_eq, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
<|/tool|>
<|A|>valid tangent-secant data<|/A|><|endoftext|>
```

**10.6 statement.** Two tangents from P touch the circle at A and B
(`s.IsTangentAt A line[ℝ, P, A]`, `s.IsTangentAt B line[ℝ, P, B]`, `A ≠ B`);
the proof gets `PA = PB` from the two tangent powers. `u` builds the kite on
the x-axis.

```lane
stage: 10.6
lane: recover_base
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[1] >= 4 * n[0] or n[1] <= 2 * n[0]
op: tangents_base(n1, n2)
```

```record
stage: 10.6
lane: recover_base
seed: 29
source: sampler
tool: lean
kind: value
tokens: 237
---
From $P$, two tangents touch at $A,B$ and $PA=80$. If triangle perimeter $PAB$ is $184$, determine $AB$.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B : EuclideanSpace ℝ (Fin 2)) (h1 : s.IsTangentAt A line[ℝ, P, A]) (h2 : s.IsTangentAt B line[ℝ, P, B]) (h3 : dist P A = 80) (h4 : dist P A + dist P B + dist A B = 184) : dist A B = 24 := by
  have h5 := h1.dist_eq_of_mem_of_mem h2 (left_mem_affineSpan_pair ℝ P A) (left_mem_affineSpan_pair ℝ P B)
  linarith
<|/tool|>
<|A|>24<|/A|><|endoftext|>
```

```record
stage: 10.6
lane: recover_base
seed: 194
source: sampler
tool: lean
kind: value
tokens: 247
---
From $P$, two tangents touch at $A,B$ and $PA=1,000$. If triangle perimeter $PAB$ is $2,101$, give $AB$.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B : EuclideanSpace ℝ (Fin 2)) (h1 : s.IsTangentAt A line[ℝ, P, A]) (h2 : s.IsTangentAt B line[ℝ, P, B]) (h3 : dist P A = 1000) (h4 : dist P A + dist P B + dist A B = 2101) : dist A B = 101 := by
  have h5 := h1.dist_eq_of_mem_of_mem h2 (left_mem_affineSpan_pair ℝ P A) (left_mem_affineSpan_pair ℝ P B)
  linarith
<|/tool|>
<|A|>101<|/A|><|endoftext|>
```

```lane
stage: 10.6
lane: recover_tangent_from_perimeter
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: 2 * n[0] >= n[1]
op: tangents_length(n1, n2)
```

```record
stage: 10.6
lane: recover_tangent_from_perimeter
seed: 13
source: sampler
tool: lean
kind: value
tokens: 230
---
Triangle $PAB$ is formed by two tangents from $P$ with base $AB=9$ and perimeter $57$. Find $PA$.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B : EuclideanSpace ℝ (Fin 2)) (h1 : s.IsTangentAt A line[ℝ, P, A]) (h2 : s.IsTangentAt B line[ℝ, P, B]) (h3 : dist A B = 9) (h4 : dist P A + dist P B + dist A B = 57) : dist P A = 24 := by
  have h5 := h1.dist_eq_of_mem_of_mem h2 (left_mem_affineSpan_pair ℝ P A) (left_mem_affineSpan_pair ℝ P B)
  linarith
<|/tool|>
<|A|>24<|/A|><|endoftext|>
```

```record
stage: 10.6
lane: recover_tangent_from_perimeter
seed: 288
source: sampler
tool: lean
kind: value
tokens: 245
---
Triangle $PAB$ is formed by two tangents from $P$ with base $AB=100$ and perimeter $2,100$. Recover $PA$.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B : EuclideanSpace ℝ (Fin 2)) (h1 : s.IsTangentAt A line[ℝ, P, A]) (h2 : s.IsTangentAt B line[ℝ, P, B]) (h3 : dist A B = 100) (h4 : dist P A + dist P B + dist A B = 2100) : dist P A = 1000 := by
  have h5 := h1.dist_eq_of_mem_of_mem h2 (left_mem_affineSpan_pair ℝ P A) (left_mem_affineSpan_pair ℝ P B)
  linarith
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

```lane
stage: 10.6
lane: validate_equal_tangents
tool: lean
kind: verdict
type: valid tangent pair => label
type: reject tangent pair => label
degenerate: search('both measure', q)
op: equal_tangents_verdict(n1, n2)
```

```record
stage: 10.6
lane: validate_equal_tangents
seed: 7
source: beside
tool: lean
kind: verdict
note: §8 B-15: the old question states the equality; the sibling states two lengths, here equal
tokens: 976
---
Segments $PA$ and $PB$ are tangents from the same point and measure $10$ and $10$. Determine the data.
<|tool|>lean
import Mathlib
theorem t : ∃ (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B : EuclideanSpace ℝ (Fin 2)), A ≠ B ∧ s.IsTangentAt A line[ℝ, P, A] ∧ s.IsTangentAt B line[ℝ, P, B] ∧ dist P A = 10 ∧ dist P B = 10 := by
  have h1 : (!₂[10, 0] : EuclideanSpace ℝ (Fin 2)) ∈ (EuclideanGeometry.Sphere.mk (!₂[10, 10] : EuclideanSpace ℝ (Fin 2)) (10 : ℝ)) := by
    rw [EuclideanGeometry.mem_sphere]
    norm_num [EuclideanSpace.dist_eq, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have h2 : (!₂[0, 10] : EuclideanSpace ℝ (Fin 2)) ∈ (EuclideanGeometry.Sphere.mk (!₂[10, 10] : EuclideanSpace ℝ (Fin 2)) (10 : ℝ)) := by
    rw [EuclideanGeometry.mem_sphere]
    norm_num [EuclideanSpace.dist_eq, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have h3 : (EuclideanGeometry.Sphere.mk (!₂[10, 10] : EuclideanSpace ℝ (Fin 2)) (10 : ℝ)).IsTangentAt !₂[10, 0] line[ℝ, 0, !₂[10, 0]] := by
    rw [EuclideanGeometry.Sphere.isTangentAt_iff_dist_sq_eq_power h1, EuclideanGeometry.Sphere.power]
    rw [EuclideanSpace.dist_eq, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity), Real.sq_sqrt (by positivity)]
    norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h4 : (EuclideanGeometry.Sphere.mk (!₂[10, 10] : EuclideanSpace ℝ (Fin 2)) (10 : ℝ)).IsTangentAt !₂[0, 10] line[ℝ, 0, !₂[0, 10]] := by
    rw [EuclideanGeometry.Sphere.isTangentAt_iff_dist_sq_eq_power h2, EuclideanGeometry.Sphere.power]
    rw [EuclideanSpace.dist_eq, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity), Real.sq_sqrt (by positivity)]
    norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]
  refine ⟨(EuclideanGeometry.Sphere.mk (!₂[10, 10] : EuclideanSpace ℝ (Fin 2)) (10 : ℝ)), 0, !₂[10, 0], !₂[0, 10], ?_, h3, h4, ?_, ?_⟩
  · intro h5
    have h6 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) h5
    norm_num at h6
  all_goals norm_num [EuclideanSpace.dist_eq, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
<|/tool|>
<|A|>valid tangent pair<|/A|><|endoftext|>
```

```record
stage: 10.6
lane: validate_equal_tangents
seed: 16
source: beside
tool: lean
kind: verdict
note: §8 B-15: the old lane never draws a reject; the second length 63 is changed to 64
tokens: 246
---
Segments $PA$ and $PB$ are tangents from the same point and measure $63$ and $64$. Determine the data.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B : EuclideanSpace ℝ (Fin 2)), A ≠ B ∧ s.IsTangentAt A line[ℝ, P, A] ∧ s.IsTangentAt B line[ℝ, P, B] ∧ dist P A = 63 ∧ dist P B = 64 := by
  rintro ⟨s, P, A, B, -, h1, h2, h3, h4⟩
  have h5 := h1.dist_eq_of_mem_of_mem h2 (left_mem_affineSpan_pair ℝ P A) (left_mem_affineSpan_pair ℝ P B)
  linarith
<|/tool|>
<|A|>reject tangent pair<|/A|><|endoftext|>
```

```lane
stage: 10.6
lane: equal_tangents
tool: lean
kind: value
type: expr
hole-type: ℝ
op: tangents_perimeter(n1, n2)
```

```record
stage: 10.6
lane: equal_tangents
seed: 10
source: beside
tool: lean
kind: value
note: §8 B-6: AB=1,000 ≥ 2·PA=114 has no figure; AB is changed to 100
tokens: 241
---
Tangents from $P$ touch a circle at $A,B$. If $PA=57$ and $AB=100$, calculate $PA+PB+AB$.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B : EuclideanSpace ℝ (Fin 2)) (h1 : s.IsTangentAt A line[ℝ, P, A]) (h2 : s.IsTangentAt B line[ℝ, P, B]) (h3 : dist P A = 57) (h4 : dist A B = 100) : dist P A + dist P B + dist A B = 214 := by
  have h5 := h1.dist_eq_of_mem_of_mem h2 (left_mem_affineSpan_pair ℝ P A) (left_mem_affineSpan_pair ℝ P B)
  linarith
<|/tool|>
<|A|>214<|/A|><|endoftext|>
```

**10.7 statement.** Two circles and a point P with `s₁.power P` and
`s₂.power P` given as products of secant segments; the proof uses
`Sphere.mul_dist_eq_abs_power` on each secant.

```lane
stage: 10.7
lane: equal_powers
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == n[1] or n[2] * n[2] == n[0] * n[1]
degenerate: any(n[0] * n[1] == n[2] * x for x in n)
op: radical_fourth(n1, n2, n3)
```

```record
stage: 10.7
lane: equal_powers
seed: 10
source: sampler
tool: lean
kind: value
tokens: 318
---
Point $P$ has equal powers to two circles. If one power is $5\cdot49$ and the other is $1x$, calculate $x$.
<|tool|>lean
import Mathlib
theorem t (s₁ s₂ : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s₁) (h2 : B ∈ s₁) (h3 : C ∈ s₂) (h4 : D ∈ s₂) (h5 : P ∈ line[ℝ, A, B]) (h6 : P ∈ line[ℝ, C, D]) (h7 : s₁.power P = s₂.power P) (h8 : dist P A = 5) (h9 : dist P B = 49) (h10 : dist P C = 1) : dist P D = 245 := by
  have h11 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h5 h1 h2
  have h12 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h6 h3 h4
  rw [h7, ← h12, h8, h9, h10] at h11
  linarith
<|/tool|>
<|A|>245<|/A|><|endoftext|>
```

```record
stage: 10.7
lane: equal_powers
seed: 316
source: sampler
tool: lean
kind: value
tokens: 334
---
Point $P$ has equal powers to two circles. If one power is $100\cdot1,000$ and the other is $1x$, compute $x$.
<|tool|>lean
import Mathlib
theorem t (s₁ s₂ : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s₁) (h2 : B ∈ s₁) (h3 : C ∈ s₂) (h4 : D ∈ s₂) (h5 : P ∈ line[ℝ, A, B]) (h6 : P ∈ line[ℝ, C, D]) (h7 : s₁.power P = s₂.power P) (h8 : dist P A = 100) (h9 : dist P B = 1000) (h10 : dist P C = 1) : dist P D = 100000 := by
  have h11 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h5 h1 h2
  have h12 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h6 h3 h4
  rw [h7, ← h12, h8, h9, h10] at h11
  linarith
<|/tool|>
<|A|>100,000<|/A|><|endoftext|>
```

```lane
stage: 10.7
lane: recover_first_factor
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[1] == n[2] or n[0] * n[0] == n[1] * n[2]
degenerate: any(n[1] * n[2] == n[0] * x for x in n)
op: radical_first(n1, n2, n3)
```

```record
stage: 10.7
lane: recover_first_factor
seed: 6
source: sampler
tool: lean
kind: value
tokens: 315
---
Point $P$ lies on a radical axis: $y\cdot999=1\cdot4,995$. Determine $y$.
<|tool|>lean
import Mathlib
theorem t (s₁ s₂ : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s₁) (h2 : B ∈ s₁) (h3 : C ∈ s₂) (h4 : D ∈ s₂) (h5 : P ∈ line[ℝ, A, B]) (h6 : P ∈ line[ℝ, C, D]) (h7 : s₁.power P = s₂.power P) (h8 : dist P B = 999) (h9 : dist P C = 1) (h10 : dist P D = 4995) : dist P A = 5 := by
  have h11 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h5 h1 h2
  have h12 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h6 h3 h4
  rw [h7, ← h12, h8, h9, h10] at h11
  linarith
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```record
stage: 10.7
lane: recover_first_factor
seed: 370
source: sampler
tool: lean
kind: value
tokens: 321
---
Point $P$ lies on a radical axis: $y\cdot1,000=100\cdot250$. Compute $y$.
<|tool|>lean
import Mathlib
theorem t (s₁ s₂ : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s₁) (h2 : B ∈ s₁) (h3 : C ∈ s₂) (h4 : D ∈ s₂) (h5 : P ∈ line[ℝ, A, B]) (h6 : P ∈ line[ℝ, C, D]) (h7 : s₁.power P = s₂.power P) (h8 : dist P B = 1000) (h9 : dist P C = 100) (h10 : dist P D = 250) : dist P A = 25 := by
  have h11 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h5 h1 h2
  have h12 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h6 h3 h4
  rw [h7, ← h12, h8, h9, h10] at h11
  linarith
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

```lane
stage: 10.7
lane: same_point_two_secants
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == n[1] or n[2] * n[2] == n[0] * n[1]
degenerate: any(n[0] * n[1] == n[2] * x for x in n)
op: secants_fourth(n1, n2, n3)
```

```record
stage: 10.7
lane: same_point_two_secants
seed: 9
source: sampler
tool: lean
kind: value
tokens: 280
---
From the same point $P$, two secants have products $10\cdot24$ and $4x$. Give $x$.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : C ∈ s) (h4 : D ∈ s) (h5 : P ∈ line[ℝ, A, B]) (h6 : P ∈ line[ℝ, C, D]) (h7 : dist P A = 10) (h8 : dist P B = 24) (h9 : dist P C = 4) : dist P D = 60 := by
  have h10 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h5 h1 h2
  have h11 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h6 h3 h4
  rw [h7, h8, ← h11, h9] at h10
  linarith
<|/tool|>
<|A|>60<|/A|><|endoftext|>
```

```record
stage: 10.7
lane: same_point_two_secants
seed: 83
source: sampler
tool: lean
kind: value
tokens: 294
---
From the same point $P$, two secants have products $100\cdot1,000$ and $5x$. Compute $x$.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : C ∈ s) (h4 : D ∈ s) (h5 : P ∈ line[ℝ, A, B]) (h6 : P ∈ line[ℝ, C, D]) (h7 : dist P A = 100) (h8 : dist P B = 1000) (h9 : dist P C = 5) : dist P D = 20000 := by
  have h10 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h5 h1 h2
  have h11 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h6 h3 h4
  rw [h7, h8, ← h11, h9] at h10
  linarith
<|/tool|>
<|A|>20,000<|/A|><|endoftext|>
```

```lane
stage: 10.7
lane: validate_equal_powers
tool: lean
kind: verdict
type: on radical axis => label
type: reject radical-axis claim => label
op: radical_axis_verdict(n1, n2, n3, n4)
```

```record
stage: 10.7
lane: validate_equal_powers
seed: 18
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a reject; 5·20 is changed to 5·21
tokens: 160
---
Two circle powers at $P$ are $1\cdot100$ and $5\cdot21$. Determine whether $P$ lies on the radical axis.
<|tool|>lean
import Mathlib
theorem t (s₁ s₂ : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P : EuclideanSpace ℝ (Fin 2)) (h1 : s₁.power P = 1 * 100) (h2 : s₂.power P = 5 * 21) : s₁.power P ≠ s₂.power P := by
  norm_num [h1, h2]
<|/tool|>
<|A|>reject radical-axis claim<|/A|><|endoftext|>
```

```lane
stage: 10.7
lane: reject_equal_power_claim
tool: lean
kind: verdict
type: on radical axis => label
type: reject radical-axis claim => label
op: radical_axis_verdict_one(n1, n2, n3)
```

```record
stage: 10.7
lane: reject_equal_power_claim
seed: 4
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a point on the axis; 1·9 is changed to 1·8
tokens: 142
---
A point is claimed on a radical axis, but its powers are $8$ and $1\cdot8$. Determine the claim.
<|tool|>lean
import Mathlib
theorem t (s₁ s₂ : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P : EuclideanSpace ℝ (Fin 2)) (h1 : s₁.power P = 8) (h2 : s₂.power P = 1 * 8) : s₁.power P = s₂.power P := by
  norm_num [h1, h2]
<|/tool|>
<|A|>on radical axis<|/A|><|endoftext|>
```

## 6. Contract check

Each lane has one template (two or three where the angle is written in
degrees or as a multiple of π; the op line's predicate reads the form). The
op reads the numbers in question order and writes one proof text per op. The
sign hypothesis of 10.1, 10.3 and 10.8 is part of the statement, so the
proof shape does not depend on a hidden choice.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Single-label verdict lanes draw one label under their own template: 10.1 `validate_inscribed_angle` (42/42), `reject_wrong_arc` (55/55); 10.2 `converse_cyclic_check` (47/47), `reject_noncyclic_angles` (47/47), `validate_supplementary` (56/56), `validate_pair_bd` (55/55), `reject_pair_bd` (47/47); 10.3 `validate_tangent_chord` (53/53), `reject_wrong_tangent_angle` (42/42); 10.4 `validate_chord_product` (47/47), `reject_chord_product` (53/53); 10.5 `validate_secant_tangent` (53/53), `reject_bad_tangent` (42/42); 10.7 `validate_equal_powers` (47/47), `reject_equal_power_claim` (53/53). The sibling draws both labels under one template. | census seeds 1-400 | blocks |
| B-2 | 10.1 `diameter_right_angle` answers 90° on 47/47 draws (the arc is always a semicircle). The sibling is `angle_from_arc` with the 180° arc in its draw. | census seeds 1-400 | blocks |
| B-3 | 10.4 `equal_chord_halves` states three equal segments and asks the fourth (the answer is the given number, 42/42); `near_boundary_chord` states PA = PC = 1, so PD = PB (47/47). Both fold into `intersecting_chords`. | census seeds 1-400 | blocks |
| B-4 | 10.5 draws a secant with PA = PB (it meets the circle once, so it is no secant): `compare_two_secants` 12/47 (100·100), `recover_near_segment` 6/47, `secant_from_tangent` 13/56, `tangent_from_secant` 12/53, `validate_secant_tangent` 15/53 (PT = PA = PB = 100, DSL answer `valid`, which no figure has), `reject_bad_tangent` 9/42. The record lanes drop them (`degenerate: n[0] == n[1]`); the sibling draws PA < PB. | census seeds 1-400; the op refuses PA = PB | blocks for the verdict lanes, not for the record lanes |
| B-5 | 10.5 `unit_near_segment` answers 10 on 55/55 draws (PA=1, PB=100; `tangent_from_secant` draws it 10/53); `whole_from_fractional_power` answers 25 on 47/47 draws (PT=10, PA=4; `secant_from_tangent` draws it 15/56). Both fold. | census seeds 1-400 | blocks |
| B-6 | 10.6 `equal_tangents` draws AB ≥ 2·PA on 28/53 draws (PA=2, AB=50; PA=57, AB=1,000; …): two tangents of length PA have chord AB < 2·PA, so no figure exists. The sibling draws AB < 2·PA. More than half, so no `degenerate:` predicate (STYLE §6.4). | census seeds 1-400 | blocks |
| B-7 | 10.6 `recover_base` draws a perimeter outside (2·PA, 4·PA) on 23/56 draws; `recover_tangent_from_perimeter` a perimeter ≤ 2·AB on 13/42. The record lanes drop them (`degenerate:`). | census seeds 1-400 | does not block |
| B-8 | 10.6 `construct_radius_check` and `equal_tangent_boundary` ask PB after stating PA: the answer is the given number on every draw (47/47 each). The equal-tangent fact is the content of `recover_base` and `recover_tangent_from_perimeter`. | census seeds 1-400 | blocks |
| B-9 | 10.6 `reject_different_points` (two tangents from different points, lengths n and n + 1, 47/47) and `reject_secant_pair` (a tangent and a secant from P, two different lengths, 53/53) decide "equal?" by comparing two stated numbers. No theorem relates a tangent from P to a tangent from Q, or a tangent to a whole secant, so no sibling of these questions has a decided verdict that is not the comparison. | census seeds 1-400 | blocks |
| B-10 | 10.7 `unit_power_boundary` (`1·n = 1·x`, the answer is n, 47/47) and `fractional_power_segment` (`3·5 = 2x`, constant 15/2, 55/55) fold into `equal_powers`. | census seeds 1-400 | blocks |
| B-11 | 10.7 `construct_radical_axis` answers the label `line PQ` on 42/42 draws: a construction name, not a value (STYLE §6.2). | census seeds 1-400 | blocks |
| B-12 | 10.7 draws where a secant would have equal segments (`n[0] = n[1]`, or the unknown equals the given factor): `equal_powers` 1/53, `recover_first_factor` 2/56, `same_point_two_secants` 5/47; dropped by `degenerate:`. | census seeds 1-400 | does not block |
| B-13 | 10.3 `near_diameter_tangent` has two answers (90° 32/55, 89° 23/55). The sibling draws more arcs. | census seeds 1-400 | does not block |
| B-14 | Query-bank grammar: "What is whether the claim is valid." (10.2 seed 1), "Calculate the claim." (10.1 seed 7), "What is inscribed ∠ABC." (10.1 seed 1). | the seeds named | does not block |
| B-15 | 10.6 `validate_equal_tangents` states "both measure n" and asks whether the two tangents fit: the answer is in the question on 55/55 draws (one label). The sibling states two lengths, equal or not, for two tangents from one point; `equal_tangents_verdict` decides it by `Sphere.IsTangentAt.dist_eq_of_mem_of_mem`. | census seeds 1-400; lean/ev/equal_tangents_verdict.lean (both outcomes, errors=0) | blocks |
| B-16 | Instance-level copies: a unit or repeated segment makes the unknown one of the given numbers, and a right angle is its own supplement, so the answer is written in the question. 10.2 `opposite_angle` 2/53 (seed 231: ∠A=90°, ∠C=90°), `recover_angle_a` 2/42, `recover_missing_angle` 3/53; 10.4 `intersecting_chords` 16/53 (seed 2: PA=1, PB=2, PC=1, PD=2), `solve_first_segment` 13/56 (PB=100, PC=100, PD=10, PA=10), `recover_product` 7/47 (PA=10, PB=1); 10.5 `compare_two_secants` 7/47 (`1·100`); 10.7 `equal_powers` 16/53, `recover_first_factor` 13/56, `same_point_two_secants` 17/47. Each lane drops them by `degenerate:` (the product relation evaluated on the question's numbers gives a given number; over the census it drops exactly the draws whose answer is in the question). Kept on purpose: 10.6 `recover_base` (3/33, seed 121: PA=24, perimeter 72, AB=24) and `recover_tangent_from_perimeter` (3/29, seed 109) draw an equilateral triangle, so the answer equals the given side; the answer still needs `perimeter − 2·PA` (or its inverse), so the instance is not trivial. The sibling draws segments that are not 1 and not equal, and perimeters other than 3·PA. | census seeds 1-400 | does not block |

## 9. Conventions

- An arc is the oriented central angle `o.oangle (X -ᵥ s.center) (Y -ᵥ s.center)` under an orientation binder `o`; a given arc is `= ↑θ`, an arc asked for is `toIcoMod Real.two_pi_pos 0 (…).toReal`. Which arc an inscribed or tangent-chord angle opens onto is a sign hypothesis. Rejected: unoriented `∠ X O Y` (it cannot state an arc over 180°, and recover_major_arc asks for one).
- The orientation is a data binder `(o : Orientation …)`, not `[Module.Oriented …]`: the witness theorem of a verdict admits only `[Fact …]` instance binders (`lane_spec.binder_groups`).

## 10. Open questions for the maintainer

- 10.3 `near_diameter_tangent` (two answers, modal 58%) is kept as a record; a ruling that a two-answer lane with a modal share over 50% is `beside` would move it.

## 11. Not verified

- `lint_records.py` on this file: see the gate file EVIDENCE N5 (W-G10).
- Lean: every admitted draw's record and its `u`/`ht` were checked on the 3070; the beside records were checked as probes.
- Review-only rules of STYLE §10: the faithfulness of the sign hypotheses as "B lies on the other arc" and "T is on the side the arc opens to" is read by a reviewer, not checked.
