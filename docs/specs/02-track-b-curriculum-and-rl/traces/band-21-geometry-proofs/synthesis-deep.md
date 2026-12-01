# Trace family: geometry.synthesis_deep (band 21: directed angles, cyclic and tangent proofs, auxiliary points, spiral similarity, Miquel, Simson, Euler line, incenter and excenter, inversion, homothety, barycentrics, complex plane)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-08, W-G21); the `lint_records.py` result is in §11.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-G21 (Spec 03 stage building, T-703). Date: 2026-10-08. Measured at `94d1225` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is a Lean op lane (STYLE v3.0 §8.5). The ops
are in `ops/lean_geometry_synth.py` (W-G21), except 21.15, which reuses the
cyclic-quadrilateral op `cyclic_a_to_c_deg` of `ops/lean_geometry.py`. An op
reads the question's numbers, computes the value itself and refuses a guess
that is not that value (`value_disagrees`), and it refuses a figure that does
not exist (`op_arg_type`) before it writes a statement.

**Result.** 37 lanes. 26 `record`, 9 `beside`, 2 `none`. Admission at seeds
1-400 kernel-checks every admitted draw of every record lane on the 3070 (the
numbers are in the W-G21 gate file, N4).

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 21.1 | directed angles | `directed_angles_21_1` (`DirectedAnglesGenerator`) | the angle of two lines as an oriented angle mod π (`toIcoMod Real.pi_pos 0`) |
| 21.2 | prove cyclic | `prove_cyclic_21_2` (`ProveCyclicGenerator`) | the converse of the inscribed angle theorem (`cospherical_of_two_zsmul_oangle_eq_of_not_collinear`) |
| 21.3 | tangent and parallel proofs | `prove_tangent_parallel_21_3` (`ProveTangentParallelGenerator`) | equal corresponding angles make two lines parallel; the tangent-secant power |
| 21.4 | auxiliary point | `auxiliary_point_21_4` (`AuxiliaryPointGenerator`) | a midpoint and a diameter as constructed points |
| 21.5 | auxiliary parallel and perpendicular | `auxiliary_parallel_perpendicular_21_5` (`AuxiliaryParallelPerpendicularGenerator`) | an angle carried along a parallel or a perpendicular |
| 21.6 | spiral similarity | `spiral_similarity_21_6` (`SpiralSimilarityGenerator`) | the ratio and the angle of the similarity that sends AB to CD |
| 21.7 | Miquel configurations | `miquel_configurations_21_7` (`MiquelConfigurationsGenerator`) | a construction (no lane is a record, §8 B-4) |
| 21.8 | Simson and pedal | `simson_pedal_21_8` (`SimsonPedalGenerator`) | the foot of a perpendicular in coordinates (`EuclideanGeometry.orthogonalProjection`) |
| 21.9 | Euler line and nine-point circle | `euler_ninepoint_orthocenter_21_9` (`EulerNinePointOrthocenterGenerator`) | OH = 3·OG, GH = 2·OG, the nine-point radius R/2, ON = OH/2 |
| 21.10 | incenter and excenter | `incenter_excenter_21_10` (`IncenterExcenterGenerator`) | ∠BIC = 90° + A/2 (`Affine.Triangle.oangle_incenter_eq`); area = r·s |
| 21.11 | inversion | `inversion_circle_line_21_11` (`InversionCircleLineGenerator`) | the images of lines and circles (`EuclideanGeometry.inversion`) |
| 21.12 | homothety chain | `homothety_scale_chain_21_12` (`HomothetyScaleChainGenerator`) | the linear part of a composite homothety (`AffineMap.homothety_linear`) |
| 21.13 | barycentric and mass points | `barycentric_mass_synthesis_21_13` (`BarycentricMassSynthesisGenerator`) | AP/PD from masses as a vector identity |
| 21.14 | complex plane | `complex_plane_geometry_21_14` (`ComplexPlaneGeometryGenerator`) | a quarter turn as multiplication by `Complex.I` |
| 21.15 | multi-lemma assembly | `geometry_multi_lemma_assembly_21_15` (`GeometryMultiLemmaAssemblyGenerator`) | the opposite angle of a cyclic quadrilateral |

```coverage
module: geometry/synthesis_deep.py
stage | lane | tool | status | note
21.1 | difference_mod_180 | lean | record | 41 answers, 85 instances, modal 9%
21.1 | sum_mod_180 | lean | record | 42 answers, 94 instances, modal 9%
21.2 | equal_angles | lean | record | 13 answers, 13 instances, modal 10%; wording: the 2 of `arc_AD=2*angle(ABD)` (§9); over 512: Mathlib's converse is `cospherical_of_two_zsmul_oangle_eq_of_not_collinear`, an equation of `2 •` oriented angles, so the proof turns the equal angles into oriented ones with the sign hypotheses, rules out collinearity, shows C ∈ s (two circles through A, B, D agree) and reads the arc from `Sphere.oangle_center_eq_two_zsmul_oangle` as a `toIcoMod` value
21.2 | equal_products | lean | beside | the question never places P on the chords AB and CD, so four lengths do not decide "cyclic"; 4 instances, modal 49% (§8 B-1)
21.3 | parallel_boundary | lean | record | `degenerate:` drops the right angle, whose supplement is itself (37/191, §8 B-9); 4 answers, 4 instances, modal 31% (§8 B-10); over 512: a line angle is an oriented angle mod π (§9); the proof reads each given angle with `toIcoMod_eq_iff` as an integer multiple of π, derives the nonzero direction vectors from the given angles, and chains the angles with `o.oangle_add`
21.3 | tangent_boundary | lean | beside | asks to prove PA tangent from PB and PC alone, which the data cannot decide; 6 instances (§8 B-2)
21.4 | point_on_circle | lean | record | 12 answers, 12 instances, modal 11%; wording: the 2 of `R=diameter/2` (§9)
21.4 | point_on_line | lean | record | 12 answers, 12 instances, modal 11%; wording: the 2 of `AX=AB/2` (§9)
21.5 | parallel_through_point | lean | record | `degenerate:` drops the right angle (34/209, §8 B-9); 6 answers, 6 instances, modal 19% (§8 B-10); over 512: a line angle is an oriented angle mod π (§9); the proof reads each given angle with `toIcoMod_eq_iff` as an integer multiple of π, derives the nonzero direction vectors from the given angles, and chains the angles with `o.oangle_add`
21.5 | perpendicular_foot | lean | record | 7 answers, 7 instances, modal 18%; over 512: a line angle is an oriented angle mod π (§9); the proof reads each given angle with `toIcoMod_eq_iff` as an integer multiple of π, derives the nonzero direction vectors from the given angles, and chains the angles with `o.oangle_add`
21.6 | angle_from_pairs | lean | beside | the answer is the given `directed_angle(AB,CD)` on 191/191 draws (§8 B-3)
21.6 | scale_from_sides | lean | record | `degenerate:` drops AB = 1, where the scale is the given CD (17/209, §8 B-9); 30 answers, 49 instances, modal 26%
21.7 | complete_quadrilateral | lean | none | the question asks to construct the Miquel point; the DSL answer is the given angle reduced mod 180° on 209/209 draws, which the question does not ask (§8 B-4)
21.7 | triangle_sides | lean | none | the question asks to construct the Miquel point and verify membership; the DSL answer is the given angle reduced mod 180° on 191/191 draws (§8 B-4)
21.8 | anti_simson_projection | lean | record | 16 answers, 16 instances, modal 9%
21.8 | directed_feet_order | lean | record | 16 answers, 16 instances, modal 10%
21.8 | pedal_collinearity_boundary | lean | record | 8 answers, 8 instances, modal 19%
21.8 | simson_line | lean | record | 16 answers, 16 instances, modal 12%
21.9 | centroid_segment | lean | record | 12 answers, 12 instances, modal 11%
21.9 | euler_line_ratio | lean | record | 12 answers, 12 instances, modal 12%
21.9 | nine_point_radius | lean | record | 12 answers, 12 instances, modal 11%
21.9 | orthocenter_midpoint | lean | record | 12 answers, 12 instances, modal 11%
21.10 | excenter_angle | lean | beside | "the excenter angle" names neither the excenter nor the angle, and the DSL goal names the excenter opposite C, whose angle is not the answer (§8 B-5); over 512: Mathlib states that the excenter bisects the exterior oriented angles (`oangle_excenter_singleton_eq_add_pi`); 2·∡B I_A C = ∡BAC + π comes from two angle sums, and the half is picked by the side of BC (`sOppSide_excenter_singleton_point`) through a halving lemma the proof states
21.10 | excentral_supplement | lean | beside | as excenter_angle (§8 B-5); over 512: as excenter_angle
21.10 | incenter_angle | lean | record | 5 answers, 5 instances, modal 24% (§8 B-10); over 512: Mathlib states that the incenter bisects oriented angles (`Affine.Triangle.oangle_incenter_eq`); 2·∡BIC = ∡BAC + π comes from two angle sums, and the half is picked by the side of BC (`sSameSide_incenter_point`) through a halving lemma the proof states; `u` builds the isosceles triangle with ∠A = d°
21.10 | inradius_area | lean | record | `degenerate:` drops r = 1, where the area is the given s (17/97, §8 B-9); 7 answers, 7 instances, modal 19%; the sides fix r and s, so the statement checks the question's s (§8 B-15); over 512: Mathlib has no triangle area and no area-inradius lemma, so the proof builds area = r·s from the incenter's barycentric weights and the tangency of each side (§5)
21.11 | circle_not_through_center_to_circle | lean | record | 43 answers, 43 instances, modal 8%; over 512: Mathlib has the inversion images of lines and of circles through O only, so the proof shows the image of a circle that avoids O (§5)
21.11 | circle_through_center_to_line | lean | beside | the answer is the given R on 96/131 draws (d = R/2 in 3 of the 4 fixed pairs); 4 instances (§8 B-6)
21.11 | line_to_circle | lean | beside | the answer is the given R on 112/149 draws (as circle_through_center_to_line); 4 instances (§8 B-6); over 512: a line is stated as the perpendicular bisector of O and its reflection Y, so its distance from O is a `Metric.infDist` the proof computes (the midpoint is nearest, by the triangle inequality) before `image_inversion_perpBisector` applies
21.12 | signed_external_center | lean | record | 20 answers, 35 instances, modal 9%
21.12 | two_step_chain | lean | record | 22 answers, 24 instances, modal 11%
21.13 | cevian_ratio | lean | record | 4 answers, 4 instances, modal 28% (§8 B-10)
21.13 | signed_barycentric | lean | beside | the DSL answer is u/v, the reciprocal of BP/PC = v/u, on 3 of the 4 instances, and P=(0:1:−1) names no point of BC (§8 B-7)
21.14 | rotation_image | lean | record | 5 answers, 5 instances, modal 25% (§8 B-10)
21.14 | unit_circle_angle | lean | beside | the answer is the given `arg(b/a)` on 209/209 draws (§8 B-8)
21.15 | cyclic_then_tangent_angle | lean | record | `degenerate:` drops ∠A = 90° (32/209, §8 B-9); 5 answers, 5 instances, modal 23% (§8 B-10); over 512: as W-G10's 10.2 opposite_angle (circle-strategy.md): Mathlib's cyclic fact is `Cospherical.two_zsmul_oangle_eq`, and the supplementary unoriented angle needs the side hypothesis (`SOppSide.oangle_sign_eq_neg`) and a cosine step
21.15 | parallel_then_cyclic_angle | lean | record | `degenerate:` drops ∠A = 90° (36/191, §8 B-9); 5 answers, 5 instances, modal 25% (§8 B-10); over 512: as cyclic_then_tangent_angle
```

## 2. Tool

`lean` for every lane (bands 9-30, STYLE.md §6.1). Points are
`EuclideanSpace ℝ (Fin 2)`; circles are `EuclideanGeometry.Sphere`; a line
angle is an oriented angle under an orientation binder `o`, reduced mod π
(§9); triangles are `Affine.Triangle ℝ (EuclideanSpace ℝ (Fin 2))`, so the
incenter, excenters, inradius, circumcenter, orthocenter and nine-point circle
are Mathlib's own.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 21.10 --seeds 1` (working tree on `94d1225`).

```text
stage 21.10  generator 0 incenter_excenter_21_10  class olympiad_data.generators.geometry.synthesis_deep.IncenterExcenterGenerator

===== seed 1  generator 0 incenter_excenter_21_10  lane excenter_angle  tokens 263  answer '1°'
find the excenter angle; first verify angle bisectors defined. Data: angle(A)=178°.
<|S|>
<|0|> given: triangle(ABC), angle(A)=178°, angle_bisectors
<|1|> goal: angle(BI_C C)
<|2|> route: theorem_gate use=excenter_angle_formula; precondition=angle_bisectors_defined; nondegenerate=not_collinear(A,B,C), 0°<A<180°
<|3|> normalize: convention=directed_angle_mod_180
<|4|> construct: incenter/excenter I=∩(angle_bisectors); witness=bisectors_BC
<|5|> check: nondegenerate(not_collinear(A,B,C), 0°<A<180°)
<|6|> precondition_check: angle_bisectors_defined=true
<|7|> use_theorem: excenter_angle_formula
<|8|> derive_property: equation=x=90°-A/2=90°-178°/2=1°
<|9|> check: final angle(BI_C C)=1°
<|/S|>
<|A|>
1°
<|/A|>
```

## 4. Instance and IR

- A line is a direction vector; the angle of lines l and m is
  `toIcoMod Real.pi_pos 0 (o.oangle l m).toReal`, its value in [0, π). Degree
  answers are `?1 * π / 180` holes.
- Lengths are `dist`; a midpoint is `midpoint ℝ A B`; a diameter is
  `Sphere.IsDiameter`.
- `answer_type` is an exact real (`expr`, `rational`), or a pair read with
  `read: ($0,$1) => ($0, $1)` (21.8, 21.14). Every generator draws from short
  fixed lists (`synthesis_deep.py`), which §8 B-10 quotes.

## 5. Tool records

**21.1 statement.** Four direction vectors under an orientation `o`; the two
given line angles are hypotheses; the asked angle is
`toIcoMod Real.pi_pos 0` of the sum or the difference of the two oriented
angles. The proof reads both hypotheses with `toIcoMod_eq_iff`, takes the
integer multiples of π they give, and closes with `toIcoMod_eq_iff` and
`linarith`. The template "first verify angles mod 180" writes 180 as the first
number, so its op line reads n2 and n3.

```lane
stage: 21.1
lane: sum_mod_180
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('mod 180', q) => synth_line_angle_sum(n2, n3)
op: synth_line_angle_sum(n1, n2)
```

```record
stage: 21.1
lane: sum_mod_180
seed: 1
source: sampler
tool: lean
kind: value
tokens: 385
---
Construct the needed witness and find the directed angle sum x. Facts: angle(l,m)=120°, angle(n,p)=1°.
<|tool|>lean
import Mathlib
open Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (l m n p : EuclideanSpace ℝ (Fin 2)) (h1 : toIcoMod Real.pi_pos 0 (o.oangle l m).toReal = 120 * π / 180) (h2 : toIcoMod Real.pi_pos 0 (o.oangle n p).toReal = 1 * π / 180) : toIcoMod Real.pi_pos 0 ((o.oangle l m).toReal + (o.oangle n p).toReal) = 121 * π / 180 := by
  obtain ⟨-, z1, h3⟩ := (toIcoMod_eq_iff Real.pi_pos).1 h1
  obtain ⟨-, z2, h4⟩ := (toIcoMod_eq_iff Real.pi_pos).1 h2
  rw [toIcoMod_eq_iff, h3, h4]
  refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, z1 + z2, ?_⟩
  push_cast [zsmul_eq_mul]
  ring
<|/tool|>
<|A|>121°<|/A|><|endoftext|>
```

```lane
stage: 21.1
lane: difference_mod_180
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('mod 180', q) => synth_line_angle_difference(n2, n3)
op: synth_line_angle_difference(n1, n2)
```

```record
stage: 21.1
lane: difference_mod_180
seed: 5
source: sampler
tool: lean
kind: value
tokens: 388
---
Verify incidence/angle legality before you find the directed angle difference x. Facts: angle(l,m)=178°, angle(n,p)=89°.
<|tool|>lean
import Mathlib
open Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (l m n p : EuclideanSpace ℝ (Fin 2)) (h1 : toIcoMod Real.pi_pos 0 (o.oangle l m).toReal = 178 * π / 180) (h2 : toIcoMod Real.pi_pos 0 (o.oangle n p).toReal = 89 * π / 180) : toIcoMod Real.pi_pos 0 ((o.oangle l m).toReal - (o.oangle n p).toReal) = 89 * π / 180 := by
  obtain ⟨-, z1, h3⟩ := (toIcoMod_eq_iff Real.pi_pos).1 h1
  obtain ⟨-, z2, h4⟩ := (toIcoMod_eq_iff Real.pi_pos).1 h2
  rw [toIcoMod_eq_iff, h3, h4]
  refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, z1 - z2, ?_⟩
  push_cast [zsmul_eq_mul]
  ring
<|/tool|>
<|A|>89°<|/A|><|endoftext|>
```

**21.2 statement.** A, B, D on a circle s, ∠ABD = ∠ACD = θ, and B and C on
the same side of AD (the two sign hypotheses: both oriented angles are
positive). The proof shows C ∈ s with
`cospherical_of_two_zsmul_oangle_eq_of_not_collinear` and
`eq_of_mem_sphere_of_mem_sphere_of_finrank_eq_two`, and the arc
`toIcoMod Real.two_pi_pos 0 (o.oangle (A -ᵥ s.center) (D -ᵥ s.center)).toReal`
from `Sphere.oangle_center_eq_two_zsmul_oangle`.

```lane
stage: 21.2
lane: equal_angles
tool: lean
kind: value
type: expr
hole-type: ℝ
wording: 2
op: synth_equal_angles_arc(n2)
```

```record
stage: 21.2
lane: equal_angles
seed: 1
source: sampler
tool: lean
kind: value
tokens: 1286
---
prove A,B,C,D are cyclic and report central arc_AD=2*angle(ABD); first verify same-chord converse. Data: angle(ABD)=angle(ACD)=120°.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : D ∈ s) (h4 : ∠ A B D = 120 * π / 180) (h5 : ∠ A C D = 120 * π / 180) (h6 : (o.oangle (A -ᵥ B) (D -ᵥ B)).sign = 1) (h7 : (o.oangle (A -ᵥ C) (D -ᵥ C)).sign = 1) : C ∈ s ∧ toIcoMod Real.two_pi_pos 0 (o.oangle (A -ᵥ s.center) (D -ᵥ s.center)).toReal = 240 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h8 : A ≠ B := by
    intro k1
    rw [k1, vsub_self, o.oangle_zero_left, Real.Angle.sign_zero] at h6
    exact absurd h6 (by decide +kernel)
  have h9 : D ≠ B := by
    intro k1
    rw [k1, vsub_self, o.oangle_zero_right, Real.Angle.sign_zero] at h6
    exact absurd h6 (by decide +kernel)
  have h10 : A ≠ D := by
    intro k1
    rw [k1, o.oangle_self, Real.Angle.sign_zero] at h6
    exact absurd h6 (by decide +kernel)
  have h11 : ∡ A B D = ∡ A C D := by
    rw [EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h6, EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h7, h4, h5]
  have h12 : ¬ Collinear ℝ {A, B, D} := fun (k1 : Collinear ℝ {A, B, D}) => absurd (h6.symm.trans (EuclideanGeometry.oangle_sign_eq_zero_iff_collinear.2 k1)) (by decide +kernel)
  obtain ⟨c, r, h13⟩ := EuclideanGeometry.cospherical_of_two_zsmul_oangle_eq_of_not_collinear (congrArg ((2 : ℤ) • ·) h11) h12
  refine ⟨?_, ?_⟩
  · by_contra h14
    have h15 : s ≠ ⟨c, r⟩ := fun (k1 : s = ⟨c, r⟩) => h14 (k1 ▸ EuclideanGeometry.mem_sphere.2 (h13 C (by simp)))
    rcases EuclideanGeometry.eq_of_mem_sphere_of_mem_sphere_of_finrank_eq_two finrank_euclideanSpace_fin h15 h8 h1 h2 h3 (EuclideanGeometry.mem_sphere.2 (h13 A (by simp))) (EuclideanGeometry.mem_sphere.2 (h13 B (by simp))) (EuclideanGeometry.mem_sphere.2 (h13 D (by simp))) with h16 | h16
    · exact h10 h16.symm
    · exact h9 h16
  · have h14 : o.oangle (A -ᵥ s.center) (D -ᵥ s.center) = ↑((2 : ℤ) • (120 * π / 180)) := by
      rw [Real.Angle.coe_zsmul, ← h4, ← EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h6]
      exact EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h8.symm h9.symm
    rw [h14, toIcoMod_eq_iff]
    obtain ⟨k, h15⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (Real.Angle.coe_toReal (↑((2 : ℤ) • (120 * π / 180)) : Real.Angle))
    refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, k, ?_⟩
    simp only [zsmul_eq_mul] at h15 ⊢
    push_cast at h15 ⊢
    linarith
<|/tool|>
<|A|>240°<|/A|><|endoftext|>
```

**21.2 equal_products (beside).** The sibling states the configuration: P is
strictly between A and B and strictly between C and D, and A, P, C are not on
one line. Then PA·PB = PC·PD makes A, B, C, D cospherical
(`cospherical_of_mul_dist_eq_mul_dist_of_angle_eq_pi`), and the common power
is the product.

```lane
stage: 21.2
lane: equal_products
tool: lean
kind: value
type: expr
hole-type: ℝ
op: synth_converse_power(n1, n2, n3, n4)
```

```record
stage: 21.2
lane: equal_products
seed: 7
source: beside
tool: lean
kind: value
note: §8 B-1: the sibling states that P is strictly between A and B and between C and D, and that A, P, C are not on one line
tokens: 315
---
Chords AB and CD meet at P, with P strictly between A and B and strictly between C and D, and A, P, C are not on one line. Given PA=9, PB=100, PC=30, PD=30, prove A,B,C,D are cyclic and report the common power PA*PB.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A P B = π) (h2 : ∠ C P D = π) (h3 : ¬ Collinear ℝ {A, P, C}) (h4 : dist A P = 9) (h5 : dist B P = 100) (h6 : dist C P = 30) (h7 : dist D P = 30) : EuclideanGeometry.Cospherical {A, B, C, D} ∧ dist A P * dist B P = 900 := by
  refine ⟨EuclideanGeometry.cospherical_of_mul_dist_eq_mul_dist_of_angle_eq_pi (by norm_num [h4, h5, h6, h7]) h1 h2 h3, ?_⟩
  norm_num [h4, h5]
<|/tool|>
<|A|>900<|/A|><|endoftext|>
```

**21.3 statement.** Two lines l, m and a transversal t with equal line
angles θ to t: the statement proves `(2 : ℤ) • o.oangle l m = 0` (l ∥ m) and
the same-side interior angle, the line angle of t and m. The right angle is
dropped (§8 B-9).

```lane
stage: 21.3
lane: parallel_boundary
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[1] == 90
op: synth_parallel_equal_angles(n2)
```

```record
stage: 21.3
lane: parallel_boundary
seed: 7
source: sampler
tool: lean
kind: value
tokens: 996
---
Handle the boundary checks, then prove l parallel m and report the same-side interior angle 180-theta. Data: angle(l,t)=angle(m,t)=2°.
<|tool|>lean
import Mathlib
open Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (l m t : EuclideanSpace ℝ (Fin 2)) (h1 : toIcoMod Real.pi_pos 0 (o.oangle l t).toReal = 2 * π / 180) (h2 : toIcoMod Real.pi_pos 0 (o.oangle m t).toReal = 2 * π / 180) : (2 : ℤ) • o.oangle l m = 0 ∧ toIcoMod Real.pi_pos 0 (o.oangle t m).toReal = 178 * π / 180 := by
  have h3 : l ≠ 0 := by
    intro h0
    rw [h0, o.oangle_zero_left, Real.Angle.toReal_zero, (toIcoMod_eq_self Real.pi_pos).2 ⟨le_rfl, by simp [Real.pi_pos]⟩] at h1
    linarith [Real.pi_pos]
  have h4 : t ≠ 0 := by
    intro h0
    rw [h0, o.oangle_zero_right, Real.Angle.toReal_zero, (toIcoMod_eq_self Real.pi_pos).2 ⟨le_rfl, by simp [Real.pi_pos]⟩] at h1
    linarith [Real.pi_pos]
  have h5 : m ≠ 0 := by
    intro h0
    rw [h0, o.oangle_zero_left, Real.Angle.toReal_zero, (toIcoMod_eq_self Real.pi_pos).2 ⟨le_rfl, by simp [Real.pi_pos]⟩] at h2
    linarith [Real.pi_pos]
  obtain ⟨-, z1, h6⟩ := (toIcoMod_eq_iff Real.pi_pos).1 h1
  obtain ⟨-, z2, h7⟩ := (toIcoMod_eq_iff Real.pi_pos).1 h2
  obtain ⟨k, h8⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (show ((o.oangle t m).toReal : Real.Angle) = ↑(-(o.oangle m t).toReal) by rw [Real.Angle.coe_neg, Real.Angle.coe_toReal, Real.Angle.coe_toReal, o.oangle_rev])
  have h9 : (o.oangle t m).toReal = 178 * π / 180 + ((2 * k - z2 - 1 : ℤ) : ℝ) * π := by
    push_cast [zsmul_eq_mul] at h7 ⊢
    linear_combination h8 - h7
  refine ⟨?_, ?_⟩
  · rw [← o.oangle_add h3 h4 h5, ← Real.Angle.coe_toReal (o.oangle l t), ← Real.Angle.coe_toReal (o.oangle t m), h6, h9, ← Real.Angle.coe_add, ← Real.Angle.coe_zsmul, Real.Angle.coe_eq_zero_iff]
    exact ⟨z1 + 2 * k - z2, by push_cast [zsmul_eq_mul]; ring⟩
  · rw [toIcoMod_eq_iff, h9]
    exact ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, 2 * k - z2 - 1, by push_cast [zsmul_eq_mul]; ring⟩
<|/tool|>
<|A|>178°<|/A|><|endoftext|>
```

**21.3 tangent_boundary (beside).** The sibling states the tangency (line PA
is tangent at A, `Sphere.IsTangentAt`) and the secant through B and C; PA is
the square root of PB·PC (`dist_sq_eq_mul_dist_of_tangent_and_secant`).

```lane
stage: 21.3
lane: tangent_boundary
tool: lean
kind: value
type: expr
hole-type: ℝ
op: synth_tangent_length_from_secant(n1, n2)
```

```record
stage: 21.3
lane: tangent_boundary
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-2: the sibling states the tangency and asks only PA
tokens: 257
---
Line PA is tangent at A to a circle, and a secant from P meets the circle at B and C. Given PB=25, PC=100, find PA.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B C : EuclideanSpace ℝ (Fin 2)) (h1 : B ∈ s) (h2 : C ∈ s) (h3 : P ∈ line[ℝ, B, C]) (h4 : s.IsTangentAt A line[ℝ, P, A]) (h5 : dist P B = 25) (h6 : dist P C = 100) : dist P A = 50 := by
  have h7 := EuclideanGeometry.Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant h1 h2 h3 h4
  rw [h5, h6] at h7
  nlinarith [dist_nonneg (x := P) (y := A)]
<|/tool|>
<|A|>50<|/A|><|endoftext|>
```

**21.4 statement.** The midpoint of AB with AB given: `dist A (midpoint ℝ A B)`; a circle
with diameter AB given: `s.radius`. The proofs are `dist_left_midpoint` and
`Sphere.IsDiameter.dist_left_right`.

```lane
stage: 21.4
lane: point_on_line
tool: lean
kind: value
type: expr
hole-type: ℝ
wording: 2
op: synth_midpoint_half(n2)
```

```record
stage: 21.4
lane: point_on_line
seed: 1
source: sampler
tool: lean
kind: value
tokens: 113
---
construct midpoint X of AB and report AX=AB/2; first verify line membership. Data: AB=202.
<|tool|>lean
import Mathlib
theorem t (A B : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = 202) : dist A (midpoint ℝ A B) = 101 := by
  rw [dist_left_midpoint, h1]
  norm_num
<|/tool|>
<|A|>101<|/A|><|endoftext|>
```

```lane
stage: 21.4
lane: point_on_circle
tool: lean
kind: value
type: expr
hole-type: ℝ
wording: 2
op: synth_diameter_radius(n2)
```

```record
stage: 21.4
lane: point_on_circle
seed: 5
source: sampler
tool: lean
kind: value
tokens: 158
---
Close the theorem-precondition leaf for construct a witness point X on the circle and report its radius R=diameter/2. Facts: diameter=2,000.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B : EuclideanSpace ℝ (Fin 2)) (h1 : s.IsDiameter A B) (h2 : dist A B = 2000) : s.radius = 1000 := by
  have h3 := h1.dist_left_right
  rw [h2] at h3
  linarith
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

**21.5 statement.** parallel_through_point: m ∥ l
(`(2 : ℤ) • o.oangle l m = 0`) and the line angle of l and t give the line
angle of t and m (the same-side interior angle). perpendicular_foot: the line
angles of PH and l and of l and t give the line angle of PH and t.

```lane
stage: 21.5
lane: parallel_through_point
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == 90
op: synth_parallel_supplement(n1)
```

```record
stage: 21.5
lane: parallel_through_point
seed: 2
source: sampler
tool: lean
kind: value
tokens: 880
---
construct through P a line m parallel to l and report the same-side interior angle; first verify copied corresponding angle. Data: angle(l,t)=1°.
<|tool|>lean
import Mathlib
open Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (l m t : EuclideanSpace ℝ (Fin 2)) (h1 : m ≠ 0) (h2 : (2 : ℤ) • o.oangle l m = 0) (h3 : toIcoMod Real.pi_pos 0 (o.oangle l t).toReal = 1 * π / 180) : toIcoMod Real.pi_pos 0 (o.oangle t m).toReal = 179 * π / 180 := by
  have h4 : l ≠ 0 := by
    intro h0
    rw [h0, o.oangle_zero_left, Real.Angle.toReal_zero, (toIcoMod_eq_self Real.pi_pos).2 ⟨le_rfl, by simp [Real.pi_pos]⟩] at h3
    linarith [Real.pi_pos]
  have h5 : t ≠ 0 := by
    intro h0
    rw [h0, o.oangle_zero_right, Real.Angle.toReal_zero, (toIcoMod_eq_self Real.pi_pos).2 ⟨le_rfl, by simp [Real.pi_pos]⟩] at h3
    linarith [Real.pi_pos]
  obtain ⟨-, z1, h6⟩ := (toIcoMod_eq_iff Real.pi_pos).1 h3
  rw [toIcoMod_eq_iff]
  rcases Real.Angle.two_zsmul_eq_zero_iff.1 h2 with h7 | h7
  · obtain ⟨k, h8⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (show ((o.oangle t m).toReal : Real.Angle) = ↑(-(o.oangle l t).toReal) by rw [Real.Angle.coe_toReal, Real.Angle.coe_neg, Real.Angle.coe_toReal, ← o.oangle_add h5 h4 h1, h7, add_zero, o.oangle_rev])
    refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, 2 * k - z1 - 1, ?_⟩
    push_cast [zsmul_eq_mul] at h6 ⊢
    linear_combination h8 - h6
  · obtain ⟨k, h8⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (show ((o.oangle t m).toReal : Real.Angle) = ↑(-(o.oangle l t).toReal + π) by rw [Real.Angle.coe_toReal, Real.Angle.coe_add, Real.Angle.coe_neg, Real.Angle.coe_toReal, ← o.oangle_add h5 h4 h1, h7, o.oangle_rev])
    refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, 2 * k - z1, ?_⟩
    push_cast [zsmul_eq_mul] at h6 ⊢
    linear_combination h8 - h6
<|/tool|>
<|A|>179°<|/A|><|endoftext|>
```

```lane
stage: 21.5
lane: perpendicular_foot
tool: lean
kind: value
type: expr
hole-type: ℝ
op: synth_line_angle_chain(n1, n2)
```

```record
stage: 21.5
lane: perpendicular_foot
seed: 5
source: sampler
tool: lean
kind: value
tokens: 804
---
Close the theorem-precondition leaf for construct the perpendicular foot H from P to l and report angle(PH,t). Facts: angle(PH,l)=90°, angle(l,t)=91°.
<|tool|>lean
import Mathlib
open Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (PH l t : EuclideanSpace ℝ (Fin 2)) (h1 : toIcoMod Real.pi_pos 0 (o.oangle PH l).toReal = 90 * π / 180) (h2 : toIcoMod Real.pi_pos 0 (o.oangle l t).toReal = 91 * π / 180) : toIcoMod Real.pi_pos 0 (o.oangle PH t).toReal = 1 * π / 180 := by
  have h3 : PH ≠ 0 := by
    intro h0
    rw [h0, o.oangle_zero_left, Real.Angle.toReal_zero, (toIcoMod_eq_self Real.pi_pos).2 ⟨le_rfl, by simp [Real.pi_pos]⟩] at h1
    linarith [Real.pi_pos]
  have h4 : l ≠ 0 := by
    intro h0
    rw [h0, o.oangle_zero_right, Real.Angle.toReal_zero, (toIcoMod_eq_self Real.pi_pos).2 ⟨le_rfl, by simp [Real.pi_pos]⟩] at h1
    linarith [Real.pi_pos]
  have h5 : t ≠ 0 := by
    intro h0
    rw [h0, o.oangle_zero_right, Real.Angle.toReal_zero, (toIcoMod_eq_self Real.pi_pos).2 ⟨le_rfl, by simp [Real.pi_pos]⟩] at h2
    linarith [Real.pi_pos]
  obtain ⟨-, z1, h6⟩ := (toIcoMod_eq_iff Real.pi_pos).1 h1
  obtain ⟨-, z2, h7⟩ := (toIcoMod_eq_iff Real.pi_pos).1 h2
  obtain ⟨k, h8⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (show ((o.oangle PH t).toReal : Real.Angle) = ↑((o.oangle PH l).toReal + (o.oangle l t).toReal) by rw [Real.Angle.coe_add, Real.Angle.coe_toReal, Real.Angle.coe_toReal, Real.Angle.coe_toReal, o.oangle_add h3 h4 h5])
  rw [toIcoMod_eq_iff]
  refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, z1 + z2 + 2 * k + 1, ?_⟩
  push_cast [zsmul_eq_mul] at h6 h7 ⊢
  linear_combination h8 + h6 + h7
<|/tool|>
<|A|>1°<|/A|><|endoftext|>
```

**21.6 statement.** A map f that scales every distance by k
(`dist (f x) (f y) = k * dist x y`) with f A = C, f B = D and the two
lengths: k = CD/AB.

```lane
stage: 21.6
lane: scale_from_sides
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == 1
op: synth_similarity_scale(n1, n2)
```

```record
stage: 21.6
lane: scale_from_sides
seed: 1
source: sampler
tool: lean
kind: value
tokens: 209
---
find the spiral similarity scale; first verify corresponding segment identification. Data: AB=101, CD=101.
<|tool|>lean
import Mathlib
theorem t (f : EuclideanSpace ℝ (Fin 2) → EuclideanSpace ℝ (Fin 2)) (k : ℝ) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∀ x y : EuclideanSpace ℝ (Fin 2), dist (f x) (f y) = k * dist x y) (h2 : f A = C) (h3 : f B = D) (h4 : dist A B = 101) (h5 : dist C D = 101) : k = 1 := by
  have h6 := h1 A B
  rw [h2, h3, h4, h5] at h6
  linarith
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

**21.6 angle_from_pairs (beside).** The sibling gives B − A and D − C in polar
form; the similarity z ↦ a·z + c that sends A to C and B to D has
a = (D − C)/(B − A), whose argument is β − α in [0°, 360°)
(`Complex.arg_real_mul`, `Complex.arg_exp_mul_I`).

```lane
stage: 21.6
lane: angle_from_pairs
tool: lean
kind: value
type: expr
hole-type: ℝ
op: synth_spiral_angle(n1, n2, n3, n4)
```

```record
stage: 21.6
lane: angle_from_pairs
seed: 7
source: beside
tool: lean
kind: value
note: §8 B-3: the sibling gives the two directions, not their difference
tokens: 431
---
In the complex plane, B−A=2·e^{i·30°} and D−C=3·e^{i·180°}. Find the angle of the spiral similarity that sends A to C and B to D.
<|tool|>lean
import Mathlib
open Real
theorem t (A B C D : ℂ) (h1 : B - A = 2 * Complex.exp (↑(30 * π / 180) * Complex.I)) (h2 : D - C = 3 * Complex.exp (↑(180 * π / 180) * Complex.I)) : toIcoMod Real.two_pi_pos 0 (Complex.arg ((D - C) / (B - A))) = 150 * π / 180 := by
  rw [h1, h2, mul_div_mul_comm, ← Complex.exp_sub, ← sub_mul, ← Complex.ofReal_sub, show (3 : ℂ) / 2 = ((3 / 2 : ℝ) : ℂ) by push_cast; ring, Complex.arg_real_mul _ (by norm_num), Complex.arg_exp_mul_I]
  obtain ⟨-, k, h3⟩ := (toIocMod_eq_iff Real.two_pi_pos (a := -π) (b := (180 * π / 180) - (30 * π / 180))).1 rfl
  rw [toIcoMod_eq_iff]
  refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, -k, ?_⟩
  push_cast [zsmul_eq_mul] at h3 ⊢
  linarith
<|/tool|>
<|A|>150°<|/A|><|endoftext|>
```

**21.8 statement.** The foot of the perpendicular from P to line BC:
`(EuclideanGeometry.orthogonalProjection line[ℝ, B, C] P : _) = !₂[?1, ?2]`.
The proof names the foot as `AffineMap.lineMap B C τ` with τ computed from
the coordinates, shows it is on the line and that P minus it is orthogonal to
C − B (`coe_orthogonalProjection_eq_iff_mem`), and closes with `norm_num`
over `PiLp.inner_apply`. A's coordinates do not enter (§8 B-12).

```lane
stage: 21.8
lane: anti_simson_projection
tool: lean
kind: value
type: record
read: ($0,$1) => ($0, $1)
hole-type: ℝ ; ℝ
op: synth_perpendicular_foot(n3, n4, n5, n6, n7, n8)
```

```record
stage: 21.8
lane: anti_simson_projection
seed: 5
source: sampler
tool: lean
kind: value
tokens: 335
---
Verify incidence/angle legality before you construct the directed pedal feet on the Simson line and report foot X. Facts: A=(0,0), B=(4,0), C=(0,6), P=(4,6).
<|tool|>lean
import Mathlib
theorem t : (EuclideanGeometry.orthogonalProjection line[ℝ, (!₂[4, 0] : EuclideanSpace ℝ (Fin 2)), !₂[0, 6]] !₂[4, 6] : EuclideanSpace ℝ (Fin 2)) = !₂[16 / 13, 54 / 13] := by
  rw [EuclideanGeometry.coe_orthogonalProjection_eq_iff_mem, direction_affineSpan, vectorSpan_pair, Submodule.mem_orthogonal_singleton_iff_inner_right]
  refine ⟨?_, ?_⟩
  · convert AffineMap.lineMap_mem_affineSpan_pair (9 / 13 : ℝ) (!₂[4, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 6] using 1
    ext i
    fin_cases i <;> norm_num [AffineMap.lineMap_apply]
  · norm_num [PiLp.inner_apply, Fin.sum_univ_two]
<|/tool|>
<|A|>(16/13,54/13)<|/A|><|endoftext|>
```

```lane
stage: 21.8
lane: directed_feet_order
tool: lean
kind: value
type: record
read: ($0,$1) => ($0, $1)
hole-type: ℝ ; ℝ
op: synth_perpendicular_foot(n3, n4, n5, n6, n7, n8)
```

```record
stage: 21.8
lane: directed_feet_order
seed: 9
source: sampler
tool: lean
kind: value
tokens: 333
---
Construct the needed witness and track the directed foot order, project P onto BC, and report foot X. Facts: A=(0,0), B=(4,0), C=(0,6), P=(4,6).
<|tool|>lean
import Mathlib
theorem t : (EuclideanGeometry.orthogonalProjection line[ℝ, (!₂[4, 0] : EuclideanSpace ℝ (Fin 2)), !₂[0, 6]] !₂[4, 6] : EuclideanSpace ℝ (Fin 2)) = !₂[16 / 13, 54 / 13] := by
  rw [EuclideanGeometry.coe_orthogonalProjection_eq_iff_mem, direction_affineSpan, vectorSpan_pair, Submodule.mem_orthogonal_singleton_iff_inner_right]
  refine ⟨?_, ?_⟩
  · convert AffineMap.lineMap_mem_affineSpan_pair (9 / 13 : ℝ) (!₂[4, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 6] using 1
    ext i
    fin_cases i <;> norm_num [AffineMap.lineMap_apply]
  · norm_num [PiLp.inner_apply, Fin.sum_univ_two]
<|/tool|>
<|A|>(16/13,54/13)<|/A|><|endoftext|>
```

```lane
stage: 21.8
lane: pedal_collinearity_boundary simson_line
tool: lean
kind: value
type: record
read: ($0,$1) => ($0, $1)
hole-type: ℝ ; ℝ
op: synth_perpendicular_foot(n3, n4, n5, n6, n7, n8)
```

```record
stage: 21.8
lane: pedal_collinearity_boundary
seed: 1
source: sampler
tool: lean
kind: value
tokens: 323
---
Construct the needed witness and construct the pedal feet, project P onto BC, and report foot X. Facts: A=(0,0), B=(2,0), C=(0,1), P=(2,1).
<|tool|>lean
import Mathlib
theorem t : (EuclideanGeometry.orthogonalProjection line[ℝ, (!₂[2, 0] : EuclideanSpace ℝ (Fin 2)), !₂[0, 1]] !₂[2, 1] : EuclideanSpace ℝ (Fin 2)) = !₂[8 / 5, 1 / 5] := by
  rw [EuclideanGeometry.coe_orthogonalProjection_eq_iff_mem, direction_affineSpan, vectorSpan_pair, Submodule.mem_orthogonal_singleton_iff_inner_right]
  refine ⟨?_, ?_⟩
  · convert AffineMap.lineMap_mem_affineSpan_pair (1 / 5 : ℝ) (!₂[2, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 1] using 1
    ext i
    fin_cases i <;> norm_num [AffineMap.lineMap_apply]
  · norm_num [PiLp.inner_apply, Fin.sum_univ_two]
<|/tool|>
<|A|>(8/5,1/5)<|/A|><|endoftext|>
```

```record
stage: 21.8
lane: simson_line
seed: 2
source: sampler
tool: lean
kind: value
tokens: 327
---
construct the pedal feet, project P onto BC, and report foot X; first verify P on circumcircle. Data: A=(0,0), B=(4,0), C=(0,2), P=(4,2).
<|tool|>lean
import Mathlib
theorem t : (EuclideanGeometry.orthogonalProjection line[ℝ, (!₂[4, 0] : EuclideanSpace ℝ (Fin 2)), !₂[0, 2]] !₂[4, 2] : EuclideanSpace ℝ (Fin 2)) = !₂[16 / 5, 2 / 5] := by
  rw [EuclideanGeometry.coe_orthogonalProjection_eq_iff_mem, direction_affineSpan, vectorSpan_pair, Submodule.mem_orthogonal_singleton_iff_inner_right]
  refine ⟨?_, ?_⟩
  · convert AffineMap.lineMap_mem_affineSpan_pair (1 / 5 : ℝ) (!₂[4, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 2] using 1
    ext i
    fin_cases i <;> norm_num [AffineMap.lineMap_apply]
  · norm_num [PiLp.inner_apply, Fin.sum_univ_two]
<|/tool|>
<|A|>(16/5,2/5)<|/A|><|endoftext|>
```

**21.9 statement.** A triangle T with OG, OH or R given. The proofs use
Mathlib's Euler line: `Affine.Triangle.orthocenter_eq_smul_vsub_vadd_circumcenter`
(H − O = 3·(G − O)) and `ninePointCircle_radius`. `u` builds the right
triangle with vertices (0, 0), (6c, 0), (0, 8c), whose circumcenter
(`eq_circumcenter_of_dist_eq`), centroid and orthocenter are computed.

```lane
stage: 21.9
lane: euler_line_ratio
tool: lean
kind: value
type: expr
hole-type: ℝ
op: synth_euler_oh_from_og(n1)
```

```record
stage: 21.9
lane: euler_line_ratio
seed: 2
source: sampler
tool: lean
kind: value
tokens: 174
---
find OH on the Euler line; first verify Euler line ratio. Data: OG=2.
<|tool|>lean
import Mathlib
theorem t (T : Affine.Triangle ℝ (EuclideanSpace ℝ (Fin 2))) (h1 : dist T.circumcenter (Finset.univ.centroid ℝ T.points) = 2) : dist T.circumcenter T.orthocenter = 6 := by
  rw [Affine.Triangle.orthocenter_eq_smul_vsub_vadd_circumcenter, dist_comm, dist_vadd_left, norm_smul, ← dist_eq_norm_vsub', h1]
  norm_num
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

```lane
stage: 21.9
lane: centroid_segment
tool: lean
kind: value
type: expr
hole-type: ℝ
op: synth_euler_gh_from_og(n1)
```

```record
stage: 21.9
lane: centroid_segment
seed: 9
source: sampler
tool: lean
kind: value
tokens: 318
---
Close the theorem-precondition leaf for find GH from the Euler-line centroid ratio. Facts: OG=101.
<|tool|>lean
import Mathlib
theorem t (T : Affine.Triangle ℝ (EuclideanSpace ℝ (Fin 2))) (h1 : dist T.circumcenter (Finset.univ.centroid ℝ T.points) = 101) : dist (Finset.univ.centroid ℝ T.points) T.orthocenter = 202 := by
  have h2 : ∀ x y : EuclideanSpace ℝ (Fin 2), (3 : ℝ) • (x -ᵥ y) + (y -ᵥ x) = (2 : ℝ) • (x -ᵥ y) := fun (x y : EuclideanSpace ℝ (Fin 2)) => by
    rw [← neg_vsub_eq_vsub_rev]
    module
  rw [Affine.Triangle.orthocenter_eq_smul_vsub_vadd_circumcenter, dist_comm, dist_eq_norm_vsub, vadd_vsub_assoc, h2, norm_smul, ← dist_eq_norm_vsub, dist_comm, h1]
  norm_num
<|/tool|>
<|A|>202<|/A|><|endoftext|>
```

```lane
stage: 21.9
lane: nine_point_radius
tool: lean
kind: value
type: expr
hole-type: ℝ
op: synth_nine_point_radius(n1)
```

```record
stage: 21.9
lane: nine_point_radius
seed: 1
source: sampler
tool: lean
kind: value
tokens: 133
---
find the nine-point circle radius; first verify orthocenter and circumcenter defined. Data: circumradius R=101.
<|tool|>lean
import Mathlib
theorem t (T : Affine.Triangle ℝ (EuclideanSpace ℝ (Fin 2))) (h1 : T.circumradius = 101) : T.ninePointCircle.radius = 101 / 2 := by
  rw [Affine.Simplex.ninePointCircle_radius, h1]
  norm_num
<|/tool|>
<|A|>101/2<|/A|><|endoftext|>
```

```lane
stage: 21.9
lane: orthocenter_midpoint
tool: lean
kind: value
type: expr
hole-type: ℝ
op: synth_euler_on_from_oh(n1)
```

```record
stage: 21.9
lane: orthocenter_midpoint
seed: 5
source: sampler
tool: lean
kind: value
tokens: 147
---
Close the theorem-precondition leaf for find the Euler-line midpoint distance ON. Facts: OH=2,000.
<|tool|>lean
import Mathlib
theorem t (T : Affine.Triangle ℝ (EuclideanSpace ℝ (Fin 2))) (h1 : dist T.circumcenter T.orthocenter = 2000) : dist T.circumcenter (midpoint ℝ T.circumcenter T.orthocenter) = 1000 := by
  rw [dist_left_midpoint, h1]
  norm_num
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

**21.10 incenter_angle statement.** ∠BAC of a triangle given; the asked angle
is `∠ (T.points 1) T.incenter (T.points 2)`. Mathlib's
`Affine.Triangle.oangle_incenter_eq` says the incenter bisects the oriented
angles at B and C; two triangle angle sums give 2·∡BIC = ∡BAC + π; I and A
are on the same side of BC (`sSameSide_incenter_point`), which picks the half
(the halving lemma in the proof: equal signs give |∡BIC| = |∡BAC|/2 + π/2).

```lane
stage: 21.10
lane: incenter_angle
tool: lean
kind: value
type: expr
hole-type: ℝ
op: synth_incenter_angle(n1)
```

```record
stage: 21.10
lane: incenter_angle
seed: 2
source: sampler
tool: lean
kind: value
tokens: 1947
---
find angle BIC at the incenter; first verify angle bisectors defined. Data: angle(A)=2°.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (T : Affine.Triangle ℝ (EuclideanSpace ℝ (Fin 2))) (h1 : ∠ (T.points 1) (T.points 0) (T.points 2) = 2 * π / 180) : ∠ (T.points 1) T.incenter (T.points 2) = 91 * π / 180 := by
  have i1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h2 := T.oangle_incenter_eq (i₁ := 1) (i₂ := 2) (i₃ := 0) (by decide +kernel) (by decide +kernel) (by decide +kernel)
  have h3 := T.oangle_incenter_eq (i₁ := 2) (i₂ := 0) (i₃ := 1) (by decide +kernel) (by decide +kernel) (by decide +kernel)
  have h4 : T.points 0 ≠ T.points 1 := T.independent.injective.ne (by decide +kernel)
  have h5 : T.points 0 ≠ T.points 2 := T.independent.injective.ne (by decide +kernel)
  have h6 : T.points 1 ≠ T.points 2 := T.independent.injective.ne (by decide +kernel)
  have h7 := T.incenter_ne_point 1
  have h8 := T.incenter_ne_point 2
  have h9 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h6 h7 h8.symm
  have h10 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h6 h4 h5.symm
  have h11 : (2 : ℤ) • ∡ (T.points 1) T.incenter (T.points 2) = ∡ (T.points 1) (T.points 0) (T.points 2) + ↑π := by
    linear_combination (norm := module) (2 : ℤ) • h9 - h10 - (EuclideanGeometry.oangle_add h6.symm h7 h4 + h2) - (EuclideanGeometry.oangle_add h5 h8 h6 - h3)
  have h12 := (T.sSameSide_incenter_point 0).oangle_sign_eq (mem_affineSpan ℝ (by rw [Affine.Simplex.range_faceOpposite_points]; exact ⟨1, by decide +kernel, rfl⟩)) (mem_affineSpan ℝ (by rw [Affine.Simplex.range_faceOpposite_points]; exact ⟨2, by decide +kernel, rfl⟩))
  have h13 : (∡ (T.points 1) (T.points 0) (T.points 2)).sign ≠ 0 := by
    intro h14
    rcases Real.Angle.sign_eq_zero_iff.1 h14 with h15 | h15
    · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h15, Real.Angle.toReal_zero, abs_zero] at h1
      linarith [Real.pi_pos]
    · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h15, Real.Angle.toReal_pi, abs_of_pos Real.pi_pos] at h1
      linarith [Real.pi_pos]
  have h16 : ∀ ψ α : Real.Angle, (2 : ℤ) • ψ = α + ↑π → ψ.sign = α.sign → α.sign ≠ 0 → |ψ.toReal| = |α.toReal| / 2 + π / 2 := by
    intro ψ α k1 k2 k3
    have k4 := Real.Angle.toReal_le_pi α
    have k5 := Real.Angle.neg_pi_lt_toReal α
    have k6 : α.toReal ≠ 0 := fun (k7 : α.toReal = 0) => k3 (by rw [← Real.Angle.coe_toReal α, k7]; simp)
    have k7 : α.toReal ≠ π := fun (k8 : α.toReal = π) => k3 (by rw [← Real.Angle.coe_toReal α, k8]; simp)
    rw [← Real.Angle.coe_toReal α, ← Real.Angle.coe_add, show α.toReal + π = (2 : ℤ) • ((α.toReal + π) / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at k1
    rcases Real.Angle.two_zsmul_eq_iff.1 k1 with k8 | k8
    · rcases lt_or_gt_of_ne k6 with k9 | k9
      · have k10 : ψ.sign = 1 := by
          rw [k8]
          apply Real.Angle.toReal_mem_Ioo_iff_sign_pos.1
          rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩]
          exact ⟨by linarith, by linarith⟩
        rw [k10, Real.Angle.toReal_neg_iff_sign_neg.1 k9] at k2
        exact absurd k2 (by decide +kernel)
      · rw [k8, Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩, abs_of_pos (by linarith), abs_of_pos k9]
        ring
    · rw [← Real.Angle.coe_add, show (α.toReal + π) / 2 + π = (α.toReal - π) / 2 + 2 * π by ring, Real.Angle.coe_add, Real.Angle.coe_two_pi, add_zero] at k8
      rcases lt_or_gt_of_ne k6 with k9 | k9
      · rw [k8, Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩, abs_of_neg (by linarith), abs_of_neg k9]
        ring
      · have k10 : ψ.sign = -1 := by
          rw [k8]
          apply Real.Angle.toReal_neg_iff_sign_neg.1
          rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩]
          linarith [lt_of_le_of_ne k4 k7]
        rw [k10, Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 ⟨k9, lt_of_le_of_ne k4 k7⟩] at k2
        exact absurd k2 (by decide +kernel)
  rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h7.symm h8.symm, h16 _ _ h11 h12.symm h13, ← EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h1]
  ring
<|/tool|>
<|A|>91°<|/A|><|endoftext|>
```

**21.10 inradius_area statement.** The three sides and `T.inradius` are
hypotheses; the statement proves the question's s = (a + b + c)/2 and the
area `|o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2` (STYLE C-17). The proof: the incenter
is the affine combination of the vertices with positive weights w
(`incenter_eq_affineCombination`, `excenterWeights_empty_pos`), so
ω(B − I, C − I) = w₀·ω(B − A, C − A) and cyclically; each side line is the
insphere's `orthRadius` at its touchpoint
(`affineSpan_pair_eq_orthRadius_insphere`), so |ω(B − I, C − I)| = r·a
(`abs_areaForm_of_orthogonal`, `dist_incenter`); the weights sum to 1. The
r = 1 draws, where the area is the given s, are dropped (§8 B-9).

```lane
stage: 21.10
lane: inradius_area
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[3] == 1
op: synth_inradius_area(n1, n2, n3, n4, n5)
```

```record
stage: 21.10
lane: inradius_area
seed: 7
source: sampler
tool: lean
kind: value
tokens: 2476
---
compute the area from the inradius formula. Data: sides=(10,24,26), r=4, s=30.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (T : Affine.Triangle ℝ (EuclideanSpace ℝ (Fin 2))) (h1 : dist (T.points 1) (T.points 2) = 10) (h2 : dist (T.points 2) (T.points 0) = 24) (h3 : dist (T.points 0) (T.points 1) = 26) (h4 : T.inradius = 4) : (dist (T.points 1) (T.points 2) + dist (T.points 2) (T.points 0) + dist (T.points 0) (T.points 1)) / 2 = 30 ∧ |o.areaForm (T.points 1 -ᵥ T.points 0) (T.points 2 -ᵥ T.points 0)| / 2 = 120 := by
  have h5 : |o.areaForm (T.points 1 -ᵥ T.points 0) (T.points 2 -ᵥ T.points 0)| = T.inradius * (dist (T.points 1) (T.points 2) + dist (T.points 2) (T.points 0) + dist (T.points 0) (T.points 1)) := by
    have j1 : ∀ P Q F I : EuclideanSpace ℝ (Fin 2), F ∈ line[ℝ, P, Q] → inner ℝ (Q -ᵥ P) (F -ᵥ I) = 0 → |o.areaForm (P -ᵥ I) (Q -ᵥ I)| = dist F I * dist P Q := by
      intro P Q F I k1 k2
      have k3 := AffineSubspace.vsub_mem_direction (left_mem_affineSpan_pair ℝ P Q) k1
      rw [direction_affineSpan, vectorSpan_pair, Submodule.mem_span_singleton] at k3
      obtain ⟨c, k4⟩ := k3
      have k5 : o.areaForm (P -ᵥ Q) (Q -ᵥ P) = 0 := by
        rw [← neg_vsub_eq_vsub_rev P Q, map_neg, o.areaForm_apply_self, neg_zero]
      rw [show Q -ᵥ I = (Q -ᵥ P) + (P -ᵥ I) by rw [vsub_add_vsub_cancel], map_add, o.areaForm_apply_self, add_zero, show P -ᵥ I = c • (P -ᵥ Q) + (F -ᵥ I) by rw [k4, vsub_add_vsub_cancel], map_add, LinearMap.add_apply, map_smul, LinearMap.smul_apply, k5, smul_zero, zero_add, o.abs_areaForm_of_orthogonal (by rw [real_inner_comm]; exact k2), dist_eq_norm_vsub, dist_comm P Q, dist_eq_norm_vsub]
    have j2 : ∀ i₁ i₂ i₃ : Fin 3, i₁ ≠ i₂ → i₁ ≠ i₃ → i₂ ≠ i₃ → |o.areaForm (T.points i₂ -ᵥ T.incenter) (T.points i₃ -ᵥ T.incenter)| = T.inradius * dist (T.points i₂) (T.points i₃) := by
      intro i₁ i₂ i₃ k1 k2 k3
      have k4 := T.affineSpan_pair_eq_orthRadius_insphere k1 k2 k3
      have k5 : T.points i₂ ∈ T.insphere.orthRadius (T.touchpoint ∅ i₁) := k4 ▸ left_mem_affineSpan_pair ℝ _ _
      have k6 : T.points i₃ ∈ T.insphere.orthRadius (T.touchpoint ∅ i₁) := k4 ▸ right_mem_affineSpan_pair ℝ _ _
      have k7 : T.insphere.center = T.incenter := rfl
      rw [EuclideanGeometry.Sphere.mem_orthRadius_iff_inner_left, k7] at k5 k6
      rw [j1 _ _ (T.touchpoint ∅ i₁) _ (k4 ▸ EuclideanGeometry.Sphere.self_mem_orthRadius _ _), dist_comm, T.dist_incenter]
      rw [← vsub_sub_vsub_cancel_right _ _ (T.touchpoint ∅ i₁), inner_sub_left, k6, k5, sub_zero]
    have j3 := T.excenterExists_empty.sum_excenterWeights_eq_one
    have j4 : T.incenter -ᵥ T.points 0 = T.excenterWeights ∅ 1 • (T.points 1 -ᵥ T.points 0) + T.excenterWeights ∅ 2 • (T.points 2 -ᵥ T.points 0) := by
      rw [Affine.Simplex.incenter_eq_affineCombination, Finset.affineCombination_eq_weightedVSubOfPoint_vadd_of_sum_eq_one _ _ _ j3 (T.points 0), vadd_vsub, Finset.weightedVSubOfPoint_apply, Fin.sum_univ_three, vsub_self, smul_zero, zero_add]
    rw [Fin.sum_univ_three] at j3
    have j5 := j2 0 1 2 (by decide +kernel) (by decide +kernel) (by decide +kernel)
    have j6 := j2 1 2 0 (by decide +kernel) (by decide +kernel) (by decide +kernel)
    have j7 := j2 2 0 1 (by decide +kernel) (by decide +kernel) (by decide +kernel)
    rw [← vsub_sub_vsub_cancel_right (T.points 1) T.incenter (T.points 0), ← vsub_sub_vsub_cancel_right (T.points 2) T.incenter (T.points 0), j4] at j5
    rw [← vsub_sub_vsub_cancel_right (T.points 2) T.incenter (T.points 0), ← neg_vsub_eq_vsub_rev T.incenter (T.points 0), j4] at j6
    rw [← vsub_sub_vsub_cancel_right (T.points 1) T.incenter (T.points 0), ← neg_vsub_eq_vsub_rev T.incenter (T.points 0), j4] at j7
    have j8 := T.excenterWeights_empty_pos 0
    have j9 := T.excenterWeights_empty_pos 1
    have j10 := T.excenterWeights_empty_pos 2
    generalize T.excenterWeights ∅ 0 = w0 at j3 j5 j6 j7 j8
    generalize T.excenterWeights ∅ 1 = w1 at j3 j5 j6 j7 j9
    generalize T.excenterWeights ∅ 2 = w2 at j3 j5 j6 j7 j10
    generalize T.points 1 -ᵥ T.points 0 = x at j5 j6 j7 ⊢
    generalize T.points 2 -ᵥ T.points 0 = y at j5 j6 j7 ⊢
    have j11 : o.areaForm (x - (w1 • x + w2 • y)) (y - (w1 • x + w2 • y)) = w0 * o.areaForm x y := by
      simp only [map_add, map_sub, map_smul, LinearMap.add_apply, LinearMap.sub_apply, LinearMap.smul_apply, o.areaForm_apply_self, smul_eq_mul]
      rw [o.areaForm_swap y x]
      linear_combination (-(o.areaForm x y)) * j3
    have j12 : o.areaForm (y - (w1 • x + w2 • y)) (-(w1 • x + w2 • y)) = w1 * o.areaForm x y := by
      simp only [map_add, map_sub, map_smul, map_neg, LinearMap.add_apply, LinearMap.sub_apply, LinearMap.smul_apply, o.areaForm_apply_self, smul_eq_mul]
      rw [o.areaForm_swap y x]
      ring
    have j13 : o.areaForm (-(w1 • x + w2 • y)) (x - (w1 • x + w2 • y)) = w2 * o.areaForm x y := by
      simp only [map_add, map_sub, map_smul, map_neg, LinearMap.add_apply, LinearMap.smul_apply, LinearMap.neg_apply, o.areaForm_apply_self, smul_eq_mul]
      rw [o.areaForm_swap y x]
      ring
    rw [j11, abs_mul, abs_of_pos j8] at j5
    rw [j12, abs_mul, abs_of_pos j9] at j6
    rw [j13, abs_mul, abs_of_pos j10] at j7
    linear_combination j5 + j6 + j7 - |o.areaForm x y| * j3
  refine ⟨by norm_num [h1, h2, h3], ?_⟩
  rw [h5, h1, h2, h3, h4]
  norm_num
<|/tool|>
<|A|>120<|/A|><|endoftext|>
```

**21.10 excenter lanes (beside).** The sibling names the excenter I_A
opposite A (`T.excenter {0}`) and the angle B I_A C. I_A bisects the exterior
angles at B and C (`oangle_excenter_singleton_eq_add_pi`), so
2·∡B I_A C = ∡BAC + π again, and I_A is across BC from A
(`sOppSide_excenter_singleton_point`): opposite signs give
|∡B I_A C| = π/2 − |∡BAC|/2.

```lane
stage: 21.10
lane: excenter_angle
tool: lean
kind: value
type: expr
hole-type: ℝ
op: synth_excenter_angle(n1)
```

```record
stage: 21.10
lane: excenter_angle
seed: 21
source: beside
tool: lean
kind: value
note: §8 B-5: the sibling names the excenter I_A opposite A and the angle B I_A C
tokens: 2079
---
In triangle ABC, angle(A)=100°, and I_A is the excenter opposite A. Find angle B I_A C.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (T : Affine.Triangle ℝ (EuclideanSpace ℝ (Fin 2))) (h1 : ∠ (T.points 1) (T.points 0) (T.points 2) = 100 * π / 180) : ∠ (T.points 1) (T.excenter {0}) (T.points 2) = 40 * π / 180 := by
  have i1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h2 := T.oangle_excenter_singleton_eq_add_pi (i₁ := 0) (i₂ := 1) (i₃ := 2) (by decide +kernel) (by decide +kernel) (by decide +kernel)
  have h3 := T.oangle_excenter_singleton_eq_add_pi (i₁ := 0) (i₂ := 2) (i₃ := 1) (by decide +kernel) (by decide +kernel) (by decide +kernel)
  have h4 : T.points 0 ≠ T.points 1 := T.independent.injective.ne (by decide +kernel)
  have h5 : T.points 0 ≠ T.points 2 := T.independent.injective.ne (by decide +kernel)
  have h6 : T.points 1 ≠ T.points 2 := T.independent.injective.ne (by decide +kernel)
  have h7 := (T.excenterExists_singleton 0).excenter_ne_point 1
  have h8 := (T.excenterExists_singleton 0).excenter_ne_point 2
  have h9 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h6 h7 h8.symm
  have h10 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h6 h4 h5.symm
  have h11 : (2 : ℤ) • ∡ (T.points 1) (T.excenter {0}) (T.points 2) = ∡ (T.points 1) (T.points 0) (T.points 2) + ↑π := by
    linear_combination (norm := module) (2 : ℤ) • h9 - h10 - EuclideanGeometry.oangle_add h6.symm h7 h4 - EuclideanGeometry.oangle_add h5 h8 h6 + h3 + EuclideanGeometry.oangle_rev (T.points 0) (T.points 1) (T.excenter {0}) - h2 - EuclideanGeometry.oangle_rev (T.points 2) (T.points 1) (T.excenter {0})
  have h12 := (T.sOppSide_excenter_singleton_point 0).oangle_sign_eq_neg (mem_affineSpan ℝ (by rw [Affine.Simplex.range_faceOpposite_points]; exact ⟨1, by decide +kernel, rfl⟩)) (mem_affineSpan ℝ (by rw [Affine.Simplex.range_faceOpposite_points]; exact ⟨2, by decide +kernel, rfl⟩))
  have h13 : (∡ (T.points 1) (T.points 0) (T.points 2)).sign ≠ 0 := by
    intro h14
    rcases Real.Angle.sign_eq_zero_iff.1 h14 with h15 | h15
    · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h15, Real.Angle.toReal_zero, abs_zero] at h1
      linarith [Real.pi_pos]
    · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h15, Real.Angle.toReal_pi, abs_of_pos Real.pi_pos] at h1
      linarith [Real.pi_pos]
  have h16 : ∀ ψ α : Real.Angle, (2 : ℤ) • ψ = α + ↑π → ψ.sign = -α.sign → α.sign ≠ 0 → |ψ.toReal| = π / 2 - |α.toReal| / 2 := by
    intro ψ α k1 k2 k3
    have k4 := Real.Angle.toReal_le_pi α
    have k5 := Real.Angle.neg_pi_lt_toReal α
    have k6 : α.toReal ≠ 0 := fun (k7 : α.toReal = 0) => k3 (by rw [← Real.Angle.coe_toReal α, k7]; simp)
    have k7 : α.toReal ≠ π := fun (k8 : α.toReal = π) => k3 (by rw [← Real.Angle.coe_toReal α, k8]; simp)
    rw [← Real.Angle.coe_toReal α, ← Real.Angle.coe_add, show α.toReal + π = (2 : ℤ) • ((α.toReal + π) / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at k1
    rcases Real.Angle.two_zsmul_eq_iff.1 k1 with k8 | k8
    · rcases lt_or_gt_of_ne k6 with k9 | k9
      · rw [k8, Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩, abs_of_pos (by linarith), abs_of_neg k9]
        ring
      · have k10 : ψ.sign = 1 := by
          rw [k8]
          apply Real.Angle.toReal_mem_Ioo_iff_sign_pos.1
          rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩]
          exact ⟨by linarith, by linarith [lt_of_le_of_ne k4 k7]⟩
        rw [k10, Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 ⟨k9, lt_of_le_of_ne k4 k7⟩] at k2
        exact absurd k2 (by decide +kernel)
    · rw [← Real.Angle.coe_add, show (α.toReal + π) / 2 + π = (α.toReal - π) / 2 + 2 * π by ring, Real.Angle.coe_add, Real.Angle.coe_two_pi, add_zero] at k8
      rcases lt_or_gt_of_ne k6 with k9 | k9
      · have k10 : ψ.sign = -1 := by
          rw [k8]
          apply Real.Angle.toReal_neg_iff_sign_neg.1
          rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩]
          linarith
        rw [k10, Real.Angle.toReal_neg_iff_sign_neg.1 k9] at k2
        exact absurd k2 (by decide +kernel)
      · rw [k8, Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩, abs_of_neg (by linarith [lt_of_le_of_ne k4 k7]), abs_of_pos k9]
        ring
  rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h7.symm h8.symm, h16 _ _ h11 (by rw [h12, neg_neg]) h13, ← EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h1]
  ring
<|/tool|>
<|A|>40°<|/A|><|endoftext|>
```

```lane
stage: 21.10
lane: excentral_supplement
tool: lean
kind: value
type: expr
hole-type: ℝ
op: synth_excenter_supplement(n1)
```

```record
stage: 21.10
lane: excentral_supplement
seed: 12
source: beside
tool: lean
kind: value
note: §8 B-5: the sibling names the excenter I_A opposite A and the angle B I_A C
tokens: 2084
---
In triangle ABC, angle(A)=60°, and I_A is the excenter opposite A. Find the supplement of angle B I_A C.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (T : Affine.Triangle ℝ (EuclideanSpace ℝ (Fin 2))) (h1 : ∠ (T.points 1) (T.points 0) (T.points 2) = 60 * π / 180) : π - ∠ (T.points 1) (T.excenter {0}) (T.points 2) = 120 * π / 180 := by
  have i1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h2 := T.oangle_excenter_singleton_eq_add_pi (i₁ := 0) (i₂ := 1) (i₃ := 2) (by decide +kernel) (by decide +kernel) (by decide +kernel)
  have h3 := T.oangle_excenter_singleton_eq_add_pi (i₁ := 0) (i₂ := 2) (i₃ := 1) (by decide +kernel) (by decide +kernel) (by decide +kernel)
  have h4 : T.points 0 ≠ T.points 1 := T.independent.injective.ne (by decide +kernel)
  have h5 : T.points 0 ≠ T.points 2 := T.independent.injective.ne (by decide +kernel)
  have h6 : T.points 1 ≠ T.points 2 := T.independent.injective.ne (by decide +kernel)
  have h7 := (T.excenterExists_singleton 0).excenter_ne_point 1
  have h8 := (T.excenterExists_singleton 0).excenter_ne_point 2
  have h9 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h6 h7 h8.symm
  have h10 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h6 h4 h5.symm
  have h11 : (2 : ℤ) • ∡ (T.points 1) (T.excenter {0}) (T.points 2) = ∡ (T.points 1) (T.points 0) (T.points 2) + ↑π := by
    linear_combination (norm := module) (2 : ℤ) • h9 - h10 - EuclideanGeometry.oangle_add h6.symm h7 h4 - EuclideanGeometry.oangle_add h5 h8 h6 + h3 + EuclideanGeometry.oangle_rev (T.points 0) (T.points 1) (T.excenter {0}) - h2 - EuclideanGeometry.oangle_rev (T.points 2) (T.points 1) (T.excenter {0})
  have h12 := (T.sOppSide_excenter_singleton_point 0).oangle_sign_eq_neg (mem_affineSpan ℝ (by rw [Affine.Simplex.range_faceOpposite_points]; exact ⟨1, by decide +kernel, rfl⟩)) (mem_affineSpan ℝ (by rw [Affine.Simplex.range_faceOpposite_points]; exact ⟨2, by decide +kernel, rfl⟩))
  have h13 : (∡ (T.points 1) (T.points 0) (T.points 2)).sign ≠ 0 := by
    intro h14
    rcases Real.Angle.sign_eq_zero_iff.1 h14 with h15 | h15
    · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h15, Real.Angle.toReal_zero, abs_zero] at h1
      linarith [Real.pi_pos]
    · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h15, Real.Angle.toReal_pi, abs_of_pos Real.pi_pos] at h1
      linarith [Real.pi_pos]
  have h16 : ∀ ψ α : Real.Angle, (2 : ℤ) • ψ = α + ↑π → ψ.sign = -α.sign → α.sign ≠ 0 → |ψ.toReal| = π / 2 - |α.toReal| / 2 := by
    intro ψ α k1 k2 k3
    have k4 := Real.Angle.toReal_le_pi α
    have k5 := Real.Angle.neg_pi_lt_toReal α
    have k6 : α.toReal ≠ 0 := fun (k7 : α.toReal = 0) => k3 (by rw [← Real.Angle.coe_toReal α, k7]; simp)
    have k7 : α.toReal ≠ π := fun (k8 : α.toReal = π) => k3 (by rw [← Real.Angle.coe_toReal α, k8]; simp)
    rw [← Real.Angle.coe_toReal α, ← Real.Angle.coe_add, show α.toReal + π = (2 : ℤ) • ((α.toReal + π) / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at k1
    rcases Real.Angle.two_zsmul_eq_iff.1 k1 with k8 | k8
    · rcases lt_or_gt_of_ne k6 with k9 | k9
      · rw [k8, Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩, abs_of_pos (by linarith), abs_of_neg k9]
        ring
      · have k10 : ψ.sign = 1 := by
          rw [k8]
          apply Real.Angle.toReal_mem_Ioo_iff_sign_pos.1
          rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩]
          exact ⟨by linarith, by linarith [lt_of_le_of_ne k4 k7]⟩
        rw [k10, Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 ⟨k9, lt_of_le_of_ne k4 k7⟩] at k2
        exact absurd k2 (by decide +kernel)
    · rw [← Real.Angle.coe_add, show (α.toReal + π) / 2 + π = (α.toReal - π) / 2 + 2 * π by ring, Real.Angle.coe_add, Real.Angle.coe_two_pi, add_zero] at k8
      rcases lt_or_gt_of_ne k6 with k9 | k9
      · have k10 : ψ.sign = -1 := by
          rw [k8]
          apply Real.Angle.toReal_neg_iff_sign_neg.1
          rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩]
          linarith
        rw [k10, Real.Angle.toReal_neg_iff_sign_neg.1 k9] at k2
        exact absurd k2 (by decide +kernel)
      · rw [k8, Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩, abs_of_neg (by linarith [lt_of_le_of_ne k4 k7]), abs_of_pos k9]
        ring
  rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h7.symm h8.symm, h16 _ _ h11 (by rw [h12, neg_neg]) h13, ← EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h1]
  ring
<|/tool|>
<|A|>120°<|/A|><|endoftext|>
```

**21.11 circle_not_through_center_to_circle statement.** Inversion in
(O, R) and a circle of radius r whose center Y is at distance d > r from O:
`∃ c, EuclideanGeometry.inversion O R '' Metric.sphere Y r = Metric.sphere c ?1`.
Mathlib states only the images of lines and of circles through O, so the
proof shows the general fact: for K·(a² − ρ²) = R², a point at distance ρ
from Z (|ZO| = a) goes to distance |K·ρ| from K·(Z − O) + O; with
⟨x − O, Z − O⟩ = (|x − O|² + a² − ρ²)/2 the 1/|x − O|² terms cancel. The
reverse inclusion is the same fact for the image circle and K⁻¹, with
`inversion_inversion`. `u` compares diameters (`Metric.diam_sphere_eq`).

```lane
stage: 21.11
lane: circle_not_through_center_to_circle
tool: lean
kind: value
type: rational
hole-type: ℝ
op: synth_inversion_circle_radius(n1, n2, n3)
```

```record
stage: 21.11
lane: circle_not_through_center_to_circle
seed: 5
source: sampler
tool: lean
kind: value
tokens: 1191
---
Choose a valid auxiliary construction to find the image radius of a circle avoiding the inversion center. Inputs: R=100, center distance=10, circle radius=5.
<|tool|>lean
import Mathlib
theorem t (O Y : EuclideanSpace ℝ (Fin 2)) (h1 : dist Y O = 10) : ∃ c : EuclideanSpace ℝ (Fin 2), EuclideanGeometry.inversion O 100 '' Metric.sphere Y 5 = Metric.sphere c (2000 / 3) := by
  have h2 : ∀ (Z x : EuclideanSpace ℝ (Fin 2)) (a ρ K : ℝ), dist Z O = a → dist x Z = ρ → K * (a ^ 2 - ρ ^ 2) = 100 ^ 2 → dist (EuclideanGeometry.inversion O 100 x) (K • (Z -ᵥ O) +ᵥ O) = |K * ρ| := by
    intro Z x a ρ K k1 k2 k3
    have k4 : ‖x -ᵥ O - (Z -ᵥ O)‖ = ρ := by rw [vsub_sub_vsub_cancel_right, ← dist_eq_norm_vsub, k2]
    have k5 : ‖Z -ᵥ O‖ = a := by rw [← dist_eq_norm_vsub, k1]
    have k6 : ‖x -ᵥ O‖ = dist x O := (dist_eq_norm_vsub _ x O).symm
    have k7 : dist x O ≠ 0 := by
      intro k8
      rw [dist_eq_zero] at k8
      rw [k8, dist_comm, k1] at k2
      rw [k2, sub_self, mul_zero] at k3
      norm_num at k3
    have k8 : inner ℝ (x -ᵥ O) (Z -ᵥ O) = (dist x O ^ 2 + a ^ 2 - ρ ^ 2) / 2 := by
      rw [← k4, ← k5, ← k6, norm_sub_sq_real]
      ring
    rw [dist_eq_norm_vsub _ (EuclideanGeometry.inversion O 100 x), vsub_vadd_eq_vsub_sub, EuclideanGeometry.inversion_vsub_center, ← sq_eq_sq₀ (norm_nonneg _) (abs_nonneg _), sq_abs, norm_sub_sq_real, norm_smul, norm_smul, inner_smul_left, inner_smul_right, k8, k5, k6, Real.norm_eq_abs, Real.norm_eq_abs, abs_of_nonneg (sq_nonneg _)]
    simp only [RCLike.conj_to_real]
    rw [mul_pow, mul_pow, sq_abs]
    field_simp
    linear_combination (K * dist x O ^ 2 - (100 : ℝ) ^ 2) * k3
  set K : ℝ := 100 ^ 2 / (10 ^ 2 - 5 ^ 2) with h3
  refine ⟨K • (Y -ᵥ O) +ᵥ O, ?_⟩
  ext y
  constructor
  · rintro ⟨x, h4, rfl⟩
    rw [Metric.mem_sphere, h2 Y x 10 5 K h1 (Metric.mem_sphere.1 h4) (by rw [h3]; norm_num)]
    norm_num [h3]
  · intro h4
    refine ⟨EuclideanGeometry.inversion O 100 y, ?_, EuclideanGeometry.inversion_inversion O (by norm_num) y⟩
    have h5 : dist (K • (Y -ᵥ O) +ᵥ O) O = K * 10 := by
      rw [dist_eq_norm_vsub _ _ O, vadd_vsub, norm_smul, ← dist_eq_norm_vsub, h1, Real.norm_eq_abs, abs_of_pos (by rw [h3]; norm_num)]
    have h6 := h2 _ y (K * 10) (K * 5) K⁻¹ h5 (by rw [Metric.mem_sphere.1 h4, h3]; norm_num) (by rw [h3]; norm_num)
    rw [vadd_vsub, smul_smul, inv_mul_cancel₀ (by rw [h3]; norm_num), one_smul, vsub_vadd] at h6
    rw [Metric.mem_sphere, h6, ← mul_assoc, inv_mul_cancel₀ (by rw [h3]; norm_num)]
    norm_num
<|/tool|>
<|A|>2,000/3<|/A|><|endoftext|>
```

**21.11 line and circle-through-O lanes (beside).** A line at distance d
from O is the perpendicular bisector of O and its reflection Y (OY = 2d,
`Metric.infDist`), and `image_inversion_perpBisector` sends it to the circle
through O of radius R²/(2d); a circle through O inverts to the perpendicular
bisector of O and the inverse of its center
(`image_inversion_sphere_dist_center`), at distance R²/(2·OY) from O. The
siblings draw d ≠ R/2 (§8 B-6).

```lane
stage: 21.11
lane: line_to_circle
tool: lean
kind: value
type: rational
hole-type: ℝ
op: synth_inversion_line_radius(n1, n2)
```

```record
stage: 21.11
lane: line_to_circle
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-6: dist(O,l)=5 is changed to 4, so the radius is not R
tokens: 515
---
Find the image circle radius under inversion. Facts: R=10, dist(O,l)=4.
<|tool|>lean
import Mathlib
theorem t (O Y : EuclideanSpace ℝ (Fin 2)) (h1 : Metric.infDist O (AffineSubspace.perpBisector O Y : Set (EuclideanSpace ℝ (Fin 2))) = 4) : EuclideanGeometry.inversion O 10 '' (AffineSubspace.perpBisector O Y : Set (EuclideanSpace ℝ (Fin 2))) = Metric.sphere (EuclideanGeometry.inversion O 10 Y) (25 / 2) \ {O} := by
  have h2 : Y ≠ O := by
    rintro rfl
    rw [AffineSubspace.perpBisector_self, Metric.infDist_zero_of_mem (by simp)] at h1
    norm_num at h1
  have h3 : ∀ O Y : EuclideanSpace ℝ (Fin 2), Metric.infDist O (AffineSubspace.perpBisector O Y : Set (EuclideanSpace ℝ (Fin 2))) = dist O Y / 2 := by
    intro O Y
    apply le_antisymm
    · refine (Metric.infDist_le_dist_of_mem (AffineSubspace.midpoint_mem_perpBisector O Y)).trans (le_of_eq ?_)
      rw [dist_left_midpoint]
      norm_num
      ring
    · rw [Metric.le_infDist ⟨_, AffineSubspace.midpoint_mem_perpBisector O Y⟩]
      intro p k1
      have k2 := AffineSubspace.mem_perpBisector_iff_dist_eq.1 k1
      linarith [dist_triangle O p Y, dist_comm p O]
  have h4 : dist Y O = 8 := by linarith [h3 O Y, dist_comm O Y]
  rw [EuclideanGeometry.image_inversion_perpBisector (by norm_num) h2, h4]
  norm_num
<|/tool|>
<|A|>25/2<|/A|><|endoftext|>
```

```lane
stage: 21.11
lane: circle_through_center_to_line
tool: lean
kind: value
type: rational
hole-type: ℝ
op: synth_inversion_circle_line_distance(n1, n2)
```

```record
stage: 21.11
lane: circle_through_center_to_line
seed: 7
source: beside
tool: lean
kind: value
note: §8 B-6: center distance=50 is changed to 40, so the distance is not R
tokens: 511
---
Find the image line distance under inversion. Data: R=100, center distance=40.
<|tool|>lean
import Mathlib
theorem t (O Y : EuclideanSpace ℝ (Fin 2)) (h1 : dist Y O = 40) : EuclideanGeometry.inversion O 100 '' Metric.sphere Y (dist Y O) = insert O (AffineSubspace.perpBisector O (EuclideanGeometry.inversion O 100 Y) : Set (EuclideanSpace ℝ (Fin 2))) ∧ Metric.infDist O (AffineSubspace.perpBisector O (EuclideanGeometry.inversion O 100 Y) : Set (EuclideanSpace ℝ (Fin 2))) = 125 := by
  have h2 : Y ≠ O := by
    rintro rfl
    rw [dist_self] at h1
    norm_num at h1
  have h3 : ∀ O Y : EuclideanSpace ℝ (Fin 2), Metric.infDist O (AffineSubspace.perpBisector O Y : Set (EuclideanSpace ℝ (Fin 2))) = dist O Y / 2 := by
    intro O Y
    apply le_antisymm
    · refine (Metric.infDist_le_dist_of_mem (AffineSubspace.midpoint_mem_perpBisector O Y)).trans (le_of_eq ?_)
      rw [dist_left_midpoint]
      norm_num
      ring
    · rw [Metric.le_infDist ⟨_, AffineSubspace.midpoint_mem_perpBisector O Y⟩]
      intro p k1
      have k2 := AffineSubspace.mem_perpBisector_iff_dist_eq.1 k1
      linarith [dist_triangle O p Y, dist_comm p O]
  refine ⟨EuclideanGeometry.image_inversion_sphere_dist_center (by norm_num) h2, ?_⟩
  rw [h3, EuclideanGeometry.dist_center_inversion, dist_comm, h1]
  norm_num
<|/tool|>
<|A|>125<|/A|><|endoftext|>
```

**21.12 statement.** The composite of the homotheties with ratios k1 and k2
has the linear part (k1·k2)·id:
`((AffineMap.homothety q k2).comp (AffineMap.homothety p k1)).linear = (?1 : ℝ) • LinearMap.id`
(`AffineMap.comp_linear`, `AffineMap.homothety_linear`, `smul_smul`). One op
per pair of number forms (integer or fraction); a form no op line names
(a signed denominator) is refused.

```lane
stage: 21.12
lane: signed_external_center two_step_chain
tool: lean
kind: value
type: rational
hole-type: ℝ
op: search(r'k1=−?\d+/\d+, k2=−?\d+/\d+', q) => synth_homothety_ff(n1, n2, n3, n4)
op: search(r'k1=−?\d+/\d+, k2=−?\d+\.', q) => synth_homothety_fi(n1, n2, n3)
op: search(r'k1=−?\d+, k2=−?\d+/\d+', q) => synth_homothety_if(n1, n2, n3)
op: search(r'k1=−?\d+, k2=−?\d+\.', q) => synth_homothety_ii(n1, n2)
```

```record
stage: 21.12
lane: signed_external_center
seed: 5
source: sampler
tool: lean
kind: value
tokens: 208
---
Verify incidence/angle legality before you find the composite homothety scale. Facts: k1=3/2, k2=−99/100.
<|tool|>lean
import Mathlib
theorem t (p q : EuclideanSpace ℝ (Fin 2)) : ((AffineMap.homothety q (-99 / 100 : ℝ)).comp (AffineMap.homothety p (3 / 2 : ℝ))).linear = (-297 / 200 : ℝ) • LinearMap.id := by
  rw [AffineMap.comp_linear, AffineMap.homothety_linear, AffineMap.homothety_linear, LinearMap.smul_comp, LinearMap.comp_smul, LinearMap.id_comp, smul_smul]
  norm_num
<|/tool|>
<|A|>−297/200<|/A|><|endoftext|>
```

```record
stage: 21.12
lane: two_step_chain
seed: 1
source: sampler
tool: lean
kind: value
tokens: 201
---
Construct the needed witness and find the composite homothety scale. Facts: k1=99/100, k2=1/2.
<|tool|>lean
import Mathlib
theorem t (p q : EuclideanSpace ℝ (Fin 2)) : ((AffineMap.homothety q (1 / 2 : ℝ)).comp (AffineMap.homothety p (99 / 100 : ℝ))).linear = (99 / 200 : ℝ) • LinearMap.id := by
  rw [AffineMap.comp_linear, AffineMap.homothety_linear, AffineMap.homothety_linear, LinearMap.smul_comp, LinearMap.comp_smul, LinearMap.id_comp, smul_smul]
  norm_num
<|/tool|>
<|A|>99/200<|/A|><|endoftext|>
```

**21.13 cevian_ratio statement.** Masses a, b, c: P is the center of mass,
`(a + b + c) • P = a • A + b • B + c • C`, and D the center of mass of B and C;
then `P -ᵥ A = ((b + c)/a) • (D -ᵥ P)`, one `linear_combination` of the two
hypotheses.

```lane
stage: 21.13
lane: cevian_ratio
tool: lean
kind: value
type: rational
hole-type: ℝ
op: synth_mass_point_ratio(n1, n2, n3)
```

```record
stage: 21.13
lane: cevian_ratio
seed: 1
source: sampler
tool: lean
kind: value
tokens: 212
---
Construct the needed witness and find AP/PD by mass points. Facts: masses A:B:C=1:1:1.
<|tool|>lean
import Mathlib
theorem t (A B C P D : EuclideanSpace ℝ (Fin 2)) (h1 : ((1 : ℝ) + 1 + 1) • P = (1 : ℝ) • A + (1 : ℝ) • B + (1 : ℝ) • C) (h2 : ((1 : ℝ) + 1) • D = (1 : ℝ) • B + (1 : ℝ) • C) : P -ᵥ A = (2 : ℝ) • (D -ᵥ P) := by
  rw [vsub_eq_sub, vsub_eq_sub]
  linear_combination (norm := module) h1 - h2
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

**21.13 signed_barycentric (beside).** The sibling's answer is the signed
ratio BP/PC = v/u of P = (0 : u : v): `(0 + u + v) • P = 0 • A + u • B + v • C`
gives `P -ᵥ B = (v/u) • (C -ᵥ P)`.

```lane
stage: 21.13
lane: signed_barycentric
tool: lean
kind: value
type: rational
hole-type: ℝ
op: synth_barycentric_ratio(n1, n2, n3)
```

```record
stage: 21.13
lane: signed_barycentric
seed: 7
source: beside
tool: lean
kind: value
note: §8 B-7: the sibling's answer is v/u; the old DSL answer −3/5 is u/v
tokens: 187
---
Point P=(0:3:−5) in barycentric coordinates lies on line BC. Find the signed ratio BP/PC.
<|tool|>lean
import Mathlib
theorem t (A B C P : EuclideanSpace ℝ (Fin 2)) (h1 : ((0 : ℝ) + 3 + -5) • P = (0 : ℝ) • A + (3 : ℝ) • B + (-5 : ℝ) • C) : P -ᵥ B = (-5 / 3 : ℝ) • (C -ᵥ P) := by
  rw [vsub_eq_sub, vsub_eq_sub]
  linear_combination (norm := module) (1 / 3 : ℝ) • h1
<|/tool|>
<|A|>−5/3<|/A|><|endoftext|>
```

**21.14 rotation_image statement.** `z = x + y * Complex.I` and the real and
imaginary parts of `Complex.I * z`.

```lane
stage: 21.14
lane: rotation_image
tool: lean
kind: value
type: record
read: ($0,$1) => ($0, $1)
hole-type: ℝ ; ℝ
op: synth_quarter_turn(n1, n2)
```

```record
stage: 21.14
lane: rotation_image
seed: 5
source: sampler
tool: lean
kind: value
tokens: 116
---
Verify incidence/angle legality before you rotate z by multiplying by i. Facts: z=9+10i.
<|tool|>lean
import Mathlib
theorem t (z : ℂ) (h1 : z = 9 + 10 * Complex.I) : (Complex.I * z).re = -10 ∧ (Complex.I * z).im = 9 := by
  rw [h1]
  constructor <;> simp
<|/tool|>
<|A|>(−10,9)<|/A|><|endoftext|>
```

**21.14 unit_circle_angle (beside).** The sibling gives arg(a) and arg(b);
b/a = e^{i(β − α)} (`Complex.exp_sub`), and the directed central angle is
β − α in [0°, 360°) (`Complex.arg_exp_mul_I`, `toIcoMod_eq_iff`).

```lane
stage: 21.14
lane: unit_circle_angle
tool: lean
kind: value
type: expr
hole-type: ℝ
op: synth_central_angle(n1, n2)
```

```record
stage: 21.14
lane: unit_circle_angle
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-8: the sibling gives arg(a) and arg(b), not arg(b/a)
tokens: 339
---
Points a and b lie on the unit circle with arg(a)=30° and arg(b)=150°. Find the directed central angle AOB.
<|tool|>lean
import Mathlib
open Real
theorem t (a b : ℂ) (h1 : a = Complex.exp (↑(30 * π / 180) * Complex.I)) (h2 : b = Complex.exp (↑(150 * π / 180) * Complex.I)) : toIcoMod Real.two_pi_pos 0 (Complex.arg (b / a)) = 120 * π / 180 := by
  rw [h1, h2, ← Complex.exp_sub, ← sub_mul, ← Complex.ofReal_sub, Complex.arg_exp_mul_I]
  obtain ⟨-, k, h3⟩ := (toIocMod_eq_iff Real.two_pi_pos (a := -π) (b := (150 * π / 180) - (30 * π / 180))).1 rfl
  rw [toIcoMod_eq_iff]
  refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, -k, ?_⟩
  push_cast [zsmul_eq_mul] at h3 ⊢
  linarith
<|/tool|>
<|A|>120°<|/A|><|endoftext|>
```

**21.15 statement.** W-G10's cyclic-quadrilateral op: A, B, C, D cospherical,
A and C on opposite sides of BD, ∠DAB given; ∠BCD = π − ∠DAB. The right
angle is dropped (§8 B-9).

```lane
stage: 21.15
lane: cyclic_then_tangent_angle parallel_then_cyclic_angle
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == 90
op: cyclic_a_to_c_deg(n1)
```

```record
stage: 21.15
lane: cyclic_then_tangent_angle
seed: 1
source: sampler
tool: lean
kind: value
tokens: 1008
---
find the opposite angle angle_C of the cyclic quadrilateral; first verify cyclic opposite-angle relation. Data: ABCD cyclic, angle_A=100°.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical ({A, B, C, D} : Set (EuclideanSpace ℝ (Fin 2)))) (h2 : line[ℝ, B, D].SOppSide A C) (h3 : ∠ D A B = 100 * π / 180) : ∠ B C D = 80 * π / 180 := by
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
<|A|>80<|/A|><|endoftext|>
```

```record
stage: 21.15
lane: parallel_then_cyclic_angle
seed: 5
source: sampler
tool: lean
kind: value
tokens: 1006
---
Close the theorem-precondition leaf for find the opposite angle angle_C of the cyclic quadrilateral. Facts: ABCD cyclic, angle_A=178°.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical ({A, B, C, D} : Set (EuclideanSpace ℝ (Fin 2)))) (h2 : line[ℝ, B, D].SOppSide A C) (h3 : ∠ D A B = 178 * π / 180) : ∠ B C D = 2 * π / 180 := by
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
<|A|>2<|/A|><|endoftext|>
```

## 6. Contract check

Each lane has one op, or one op per number form (21.1: the template that
writes "mod 180"; 21.12: integer or fraction ratios); the op line's predicate
reads the form from the question. The op reads the numbers in question order
and writes one proof text per op. The sign hypotheses of 21.2 are part of the
statement, so the proof shape does not depend on a hidden choice.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | 21.2 `equal_products` asks to prove A, B, C, D cyclic from PA, PB, PC, PD alone (191/191): the question never says that P is on the chords AB and CD, between their ends, so the four lengths do not decide "cyclic". It draws 4 instances (`(10,10,10,10)`, `(9,100,30,30)`, `(99,100,900,11)`, `(2,50,10,10)`), modal 49%. The sibling states the configuration and draws more instances. | census seeds 1-400 | blocks |
| B-2 | 21.3 `tangent_boundary` asks to prove PA tangent from PB and PC (209/209): tangency follows from PA² = PB·PC only when PA is known, and PA is the answer. The sibling states the tangency and asks PA. 6 instances. | census seeds 1-400 | blocks |
| B-3 | 21.6 `angle_from_pairs` gives `directed_angle(AB,CD)=θ` and answers θ on 191/191 draws. The sibling gives the two directions. | census seeds 1-400 | blocks |
| B-4 | 21.7 asks to construct the Miquel point (`complete_quadrilateral`), and to verify membership (`triangle_sides`). The DSL answer is the given angle reduced mod 180° (`225°` → `45°`) on 209/209 and 191/191 draws: a value the question does not ask for, and 115/209 and 96/191 draws answer the given number itself. A construction has no value to state (as W-G10 10.7 B-11). A sibling with a value (an angle at the Miquel point that the question asks for) needs Miquel's theorem, which Mathlib does not have. | census seeds 1-400 | blocks |
| B-5 | 21.10 `excenter_angle` and `excentral_supplement` ask for "the excenter angle" (100/100, 94/94): neither the excenter nor the angle is named, and the DSL goal line writes `angle(BI_C C)`, the excenter opposite C, where ∠B I_C C = A/2, while the answer is 90° − A/2 = ∠B I_A C. The sibling names I_A opposite A and the angle B I_A C. | census seeds 1-400; `sample_stage.py 21.10 --seeds 1` (§3) | blocks |
| B-6 | 21.11 `line_to_circle` and `circle_through_center_to_line` draw one of the pairs (R, d) = (10, 5), (100, 50), (100, 100), (1,000, 500): in three of them d = R/2, so the answer R²/(2d) is the given R (112/149 and 96/131 draws), and the lanes have 4 instances. Dropping them would drop more than half (STYLE §6.4). The siblings draw d ≠ R/2. | census seeds 1-400 | blocks |
| B-7 | 21.13 `signed_barycentric` answers −mb/mc for P = (0 : mb : −mc) (191/191), which is u/v. P = (0 : u : v) is (u·B + v·C)/(u + v), so BP/PC = v/u: the DSL answer is the reciprocal on 3 of the 4 instances (`(0:3:−5)` → DSL −3/5, true −5/3; `(0:100:−101)` → −100/101, true −101/100; `(0:99:−1)` → −99, true −1/99), and `(0:1:−1)` has u + v = 0, no point of BC (DSL −1). The sibling answers v/u and draws u + v ≠ 0. | census seeds 1-400; `synth_barycentric_ratio` refuses u + v = 0 | blocks |
| B-8 | 21.14 `unit_circle_angle` gives `arg(b/a)=θ` and answers θ on 209/209 draws. The sibling gives arg(a) and arg(b). | census seeds 1-400 | blocks |
| B-9 | Instance-level copies, dropped by `degenerate:`: a right angle is its own supplement (21.3 `parallel_boundary` 37/191, 21.5 `parallel_through_point` 34/209, 21.15 `cyclic_then_tangent_angle` 32/209, `parallel_then_cyclic_angle` 36/191); AB = 1 makes the scale the given CD (21.6 `scale_from_sides` 17/209); r = 1 makes the area the given s (21.10 `inradius_area` 17/97). Each predicate drops exactly the draws whose answer is that given number. Kept on purpose: draws whose answer equals a given number by arithmetic, not by a unit or a right angle (21.1 `178° − 89° = 89°`, 12/191; 21.13 `(99 + 1)/100 = 1`; 21.12 a ratio −1, which turns the other ratio's sign). The sibling draws no unit factor and no right angle where it is its own supplement. | census seeds 1-400 | does not block |
| B-10 | Small instance pools (distinct number tuples among the kept draws): 21.3 `parallel_boundary` 4, 21.5 `parallel_through_point` 6, 21.10 `incenter_angle` 5, 21.13 `cevian_ratio` 4, 21.14 `rotation_image` 5, 21.15 5 each. A lane of so few instances can be memorized (D-83). The sibling draws its numbers from a range. | census seeds 1-400 | does not block |
| B-11 | Every band-21 template wraps the task in a pipeline phrase ("Use the checked geometry lane to …", "Close the theorem-precondition leaf for find …", "Run the compact synthesis trace to …", "Choose a valid auxiliary construction to …"): it names no mathematics and is often ungrammatical. | census seeds 1-400 (every lane) | does not block |
| B-12 | 21.8 states A's coordinates, which the asked foot on BC does not use; the "Simson line" and "pedal" wording asks for one foot only. A = (0, 0) on every draw, so its numbers reach the statement only through B's or C's zero coordinate. | census seeds 1-400 | does not block |
| B-13 | 21.14 `rotation_image` writes `z=99+−100i` (seed 23 and 46 more of 191) and answers `(−999,1,000)`, a thousands comma inside a pair. | census seeds 1-400 | does not block |
| B-14 | 21.15 answers an angle without the degree sign (`80` for ∠C, 209/209 and 191/191) while the question gives degrees. | census seeds 1-400 | does not block |
| B-15 | 21.10 `inradius_area` states the sides, r and s, and the sides alone fix r and s. The statement uses the sides and r, and checks the question's s as a conjunct. | census seeds 1-400 | does not block |

## 9. Conventions

- A line is a direction vector, and the angle of two lines is the oriented angle of the vectors reduced mod π (`toIcoMod Real.pi_pos 0 (o.oangle l m).toReal`), so the two directions of a line give one value. Rejected: unoriented `∠` (it cannot state a directed angle mod 180°).
- An arc is the oriented central angle in [0, 2π) (`toIcoMod Real.two_pi_pos 0`), as in W-G10's circle-strategy.md §9.
- The orientation is a data binder `(o : Orientation …)`, not `[Module.Oriented …]`; a proof that needs `∡` sets `letI : Module.Oriented … := ⟨o⟩` or the standard orientation.
- `wording: 2` (21.2, 21.4): the 2 of `arc_AD=2*angle(ABD)`, `AX=AB/2` and `R=diameter/2` is the formula the question names; the statement states its result, not the factor.
- Triangles are `Affine.Triangle`, and the triangle centers are Mathlib's definitions, so a record proves the property of Mathlib's incenter or excenter, not of a point the statement defines.

## 10. Open questions for the maintainer

- 21.10 `inradius_area` keeps 7 instances after `degenerate:` (all right triangles). It stays a record (the area formula is real work); a ruling that a lane under 8 instances is `beside` would move it and the lanes of §8 B-10.
- 21.7: a Miquel sibling with a value needs Miquel's theorem in Lean (not in Mathlib). Worth a theorem of our own?

## 11. Not verified

- `lint_records.py` on this file: see the gate file EVIDENCE N5 (W-G21).
- Lean: every admitted draw's record and its `u`/`ht` were checked on the 3070 by admission; the beside records were checked as probes and by the linter.
- Review-only rules of STYLE §10: that the sign hypotheses of 21.2 are the faithful reading of "the same-chord converse" (B and C on the same side of AD) is read by a reviewer, not checked.
