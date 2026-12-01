# Trace family: geometry.missing_topics, band 10 (exterior angles, line and circle, radian bridge)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-08, W-G10); the `lint_records.py` result is in §11.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-G10 (Spec 03 stage building, T-703). Date: 2026-10-08. Measured at `a5a25a8` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is a Lean op lane (STYLE v3.0 §8.5) over the ops
of `ops/lean_geometry.py`: the exterior-angle figures (a tangent and a secant,
two secants), the circle-and-line ops on `x²+y²=r²`, and the radian ops (exact
values, inverse values on a stated interval, conversions, the laws of sines and
cosines). The band-9 lanes of the same module are in
[band-09-geometry/missing-topics.md](../band-09-geometry/missing-topics.md).

**Result.** 39 lanes. 28 `record`, 5 `beside`, 6 `none`.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 10.8 | exterior angle | `external_secant_tangent_angle_10_8` (`ExternalSecantTangentAngleGenerator`) | the angle at an outside point is half the difference of the arcs |
| 10.9 | line and circle | `line_circle_strategy_10_9` (`LineCircleStrategyGenerator`) | a circle `x²+y²=r²` at the origin and a horizontal line |
| 10.10 | radian bridge | `radian_native_bridge_10_10` (`RadianNativeBridgeGenerator`) | conversions, exact values and triangle laws in radians |
| 10.11 | trig and radian triangles | `trig_radian_triangle_bridge_10_11` (`TrigRadianTriangleBridgeGenerator`) | exact values on [0, π/2] and the triangle laws |

```coverage
module: geometry/missing_topics.py
stages: 10.8 10.9 10.10 10.11
stage | lane | tool | status | note
10.8 | external_angle_from_arcs | lean | record | `degenerate:` drops arcs that sum to 360° or more (20/53, §8 B-1); 5 answers, modal 32%; over 512: Mathlib has no exterior-angle lemma; the proof is the tangent-chord step of 10.3 at T, the inscribed angle at A (`Sphere.oangle_center_eq_two_zsmul_oangle`), the triangle angle sum at P (`oangle_add_oangle_add_oangle_eq_pi`) and the half-angle step, and `u` builds the figure on the unit circle
10.8 | recover_far_arc | lean | record | `degenerate:` drops a far arc that would make the two arcs sum to 360° or more (27/56, §8 B-1); 6 answers, modal 25%; over 512: Mathlib has no exterior-angle lemma; the proof is the tangent-chord step of 10.3 at T, the inscribed angle at A (`Sphere.oangle_center_eq_two_zsmul_oangle`), the triangle angle sum at P (`oangle_add_oangle_add_oangle_eq_pi`) and the half-angle step, and `u` builds the figure on the unit circle
10.8 | recover_near_arc | lean | record | `degenerate:` as recover_far_arc (9/47, §8 B-1); 5 answers, modal 28%; over 512: Mathlib has no exterior-angle lemma; the proof is the tangent-chord step of 10.3 at T, the inscribed angle at A (`Sphere.oangle_center_eq_two_zsmul_oangle`), the triangle angle sum at P (`oangle_add_oangle_add_oangle_eq_pi`) and the half-angle step, and `u` builds the figure on the unit circle
10.8 | two_secants_external_angle | lean | record | `degenerate:` drops arcs that sum to 360° or more (20/55, §8 B-1); 5 answers, modal 31%; over 512: Mathlib has no exterior-angle lemma; the proof is two inscribed angles and the triangle angle sum, and `u` builds the figure
10.8 | semicircle_difference | lean | none | constant answer 50° on 47/47 draws (arcs 180° and 80°); fold into external_angle_from_arcs (§8 B-2)
10.8 | near_equal_arcs | lean | none | constant answer 1° on 47/47 draws, and its one instance (arcs 358° and 356°) has no figure (§8 B-1, B-2)
10.8 | validate_external_angle | lean | beside | one label on 53/53 draws; 21 of them have no figure (§8 B-1, B-3); over 512: Mathlib has no exterior-angle lemma; the proof is the tangent-chord step of 10.3 at T, the inscribed angle at A (`Sphere.oangle_center_eq_two_zsmul_oangle`), the triangle angle sum at P (`oangle_add_oangle_add_oangle_eq_pi`) and the half-angle step, and `u` builds the figure on the unit circle
10.8 | reject_external_angle | lean | beside | one label on 42/42 draws; 15 of them have no figure (§8 B-1, B-3); over 512: Mathlib has no exterior-angle lemma; the proof is the tangent-chord step of 10.3 at T, the inscribed angle at A (`Sphere.oangle_center_eq_two_zsmul_oangle`), the triangle angle sum at P (`oangle_add_oangle_add_oangle_eq_pi`) and the half-angle step, and `u` builds the figure on the unit circle
10.9 | circle_equation | lean | record | 3 answers, modal 43%
10.9 | recover_radius | lean | record | 3 answers, modal 38%
10.9 | line_circle_intersection | lean | record | 3 answers, modal 38%
10.9 | recover_y_coordinate | lean | record | 3 answers, modal 42%
10.9 | diameter_endpoints | lean | none | copy: the answer `(−r,0), (r,0)` restates the given radius on 47/47 draws (§8 B-4)
10.9 | validate_point_on_circle | lean | beside | one label on 47/47 draws; 17/47 write the point as `(800,600)`, which reads as one number (§8 B-3, B-5)
10.9 | tangent_line_check | lean | beside | one label on 47/47 draws (§8 B-3)
10.9 | reject_no_intersection | lean | beside | one label on 53/53 draws; the question states the answer (`is outside`) and never states the center (§8 B-3, B-6)
10.10 | angular_speed_from_revolutions | lean | record | 4 answers, modal 36%
10.10 | arc_length_radian | lean | record | 4 answers, modal 33%
10.10 | coterminal_mod_2pi | lean | record | 5 answers, modal 29%
10.10 | degree_to_radian | lean | record | 7 answers, modal 21%
10.10 | exact_cos_ratio_recovery | lean | record | 8 answers, modal 22%
10.10 | exact_sin_ratio_recovery | lean | record | 6 answers, modal 36%
10.10 | inverse_cos_exact_angle | lean | record | `degenerate:` drops `cos(t)=1` (answer 0, 5/27, §8 B-8); 5 answers, modal 36%
10.10 | inverse_sin_exact_angle | lean | record | `degenerate:` drops `sin(t)=0` (answer 0, 8/20, §8 B-8); 5 answers, modal 33%
10.10 | law_of_cosines_radian | lean | record | 3 answers, modal 33%
10.10 | law_of_sines_radian | lean | record | 3 answers, modal 38%
10.10 | mixed_degree_radian_sum | lean | record | 4 answers, modal 26%
10.10 | radian_to_degree | lean | record | 8 answers, modal 24%
10.10 | revolution_to_radian | lean | record | 5 answers, modal 38%
10.10 | sector_area_radian | lean | record | 4 answers, modal 36%
10.10 | reject_degree_angle_in_radian_formula | lean | none | label (STYLE §6.2): the answer names a unit-check verdict (`reject_degree_angle`, 21/21), not a value; the value content of the question (s = r·t with the angle converted) is the arc_length_radian record (§8 B-7)
10.10 | reject_mixed_degree_radian_law | lean | none | label (STYLE §6.2): a unit-check verdict (`reject_mixed_units`, 28/28); the value content is the law_of_cosines_radian record (§8 B-7)
10.11 | cos_exact_ratio | lean | record | 5 answers, modal 25%
10.11 | sin_exact_ratio | lean | record | 4 answers, modal 33%
10.11 | inverse_cos_exact | lean | record | `degenerate:` drops `cos(t)=1` (answer 0, 11/59, §8 B-8); 4 answers, modal 31%
10.11 | inverse_sin_exact | lean | record | 4 answers, modal 29%
10.11 | law_cosines_radian | lean | record | 3 answers, modal 34%
10.11 | law_sines_radian | lean | record | `degenerate:` drops A = B, where b is the given a (24/61, §8 B-8); 2 answers, modal 62% (§8 B-8)
10.11 | reject_deg_in_trig | lean | none | label (STYLE §6.2): a unit-check verdict (`reject_unit`, 57/57); the value content is the sin_exact_ratio record (§8 B-7)
```

## 2. Tool

`lean` for every lane (bands 9-30, STYLE.md §6.1).

**Mathlib faithfulness, 10.10 and 10.11, per lane.** Faithful means the
statement is the claim of the question in Mathlib's own terms, with no
hypothesis that the question does not give.

| lane | statement | faithful? |
|---|---|---|
| exact_cos_ratio_recovery, exact_sin_ratio_recovery, cos_exact_ratio, sin_exact_ratio | `Real.cos (Real.pi / 6) = √3 / 2` | yes |
| inverse_cos_exact_angle, inverse_cos_exact | `{t : ℝ \| Real.cos t = c ∧ 0 ≤ t ∧ t ≤ π} = {θ}` (the interval of the question) | yes: the solution set on the stated interval, which also says it is one value |
| inverse_sin_exact_angle, inverse_sin_exact | `{t \| Real.sin t = c ∧ \|t\| ≤ π / 2} = {θ}` | yes, as above |
| coterminal_mod_2pi | `toIcoMod Real.two_pi_pos 0 t = u` | yes: `toIcoMod` is the representative in [0, 2π) |
| law_of_cosines_radian, law_cosines_radian | `dist B C = a`, `dist A C = b`, `∠ A C B = θ` ⊢ `dist A B = c` (or `c ^ 2`) | yes: a Euclidean triangle; `u` builds it |
| law_of_sines_radian, law_sines_radian | `dist B C = a`, `∠ B A C = A`, `∠ A B C = B` ⊢ `dist A C = b` | yes, as above |
| degree_to_radian, radian_to_degree, mixed_degree_radian_sum | `360 * π / 180 = 2 * π`, `π / 4 * 180 / π = 45` | the conversion only: Mathlib has no degree type, so a degree is the factor `π / 180` written into the statement (STYLE §9) |
| revolution_to_radian, angular_speed_from_revolutions | `10 * (2 * π) = 20 * π`, `9 * (2 * π) / 3 = 6 * π` | the conversion only: a revolution is the factor `2 * π`; the unit `rad/min` is in the question and in `read:`, not in the statement |
| arc_length_radian, sector_area_radian | `s = r * t`, `r = 6`, `t = π / 3` ⊢ `s = 2 * π` | the formula the question states: Mathlib has no arc length or sector area of a circle in this form, so the record substitutes into the stated formula |
| reject_degree_angle_in_radian_formula, reject_mixed_degree_radian_law, reject_deg_in_trig | none | the answer is a unit-check label, not a value (row `none`, label) |

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1` (working tree on `a5a25a8`).

```text
stage 10.8  generator 0 external_secant_tangent_angle_10_8  class olympiad_data.generators.geometry.missing_topics.ExternalSecantTangentAngleGenerator

===== seed 1  generator 0 external_secant_tangent_angle_10_8  lane recover_near_arc  tokens 125  answer '356°'
A tangent-secant exterior angle is $1°$ and the far arc is $358°$. Solve for the near arc.
<|S|>
<|0|> given: exterior_angle, far_arc
<|1|> goal: near_arc
<|2|> use: external_angle_arc_difference
<|3|> fact: near_arc=far_arc-2*m_angle
<|4|> $near=far−2∠P$
<|5|> $near=358°−2×1°$
<|6|> $near=356°$
<|/S|>
<|A|>
356°
<|/A|>
```

```text
stage 10.10  generator 0 radian_native_bridge_10_10  class olympiad_data.generators.geometry.missing_topics.RadianNativeBridgeGenerator

===== seed 1  generator 0 radian_native_bridge_10_10  lane exact_cos_ratio_recovery  tokens 103  answer '√3/2'
Given $t=π/6$ rad, what is exact $cos(t)$.
<|S|>
<|0|> given: t_rad
<|1|> goal: cos(t)
<|2|> use: unit_circle_exact
<|3|> fact: cos(t)=x
<|4|> $t=π/6$
<|5|> $cos(π/6)=√3/2$
<|6|> $cos(t)=√3/2$
<|/S|>
<|A|>
√3/2
<|/A|>
```

## 4. Instance and IR

- 10.8: `near`, `far` arcs (degrees or multiples of π), the exterior angle `∠ T P B`. The generator draws 6 fixed instances per lane (`missing_topics.py`), which §8 quotes.
- 10.9: the radius is 5, 10, 100 or 1,000 over the census draws, and the points are the 3-4-5 point scaled: (4, 3), (80, 60), (800, 600).
- 10.10, 10.11: an angle from the exact table (multiples of π/6 and π/4) and small side lengths.
- `answer_type` is an exact real, a set of points or a set of reals (STYLE §7).

## 5. Tool records

**10.8 statement.** A tangent at T and a secant P-A-B (`Sbtw ℝ P A B`) from
the outside point P; the arcs are oriented central angles,
`o.oangle (A -ᵥ s.center) (T -ᵥ s.center)` (near) and
`o.oangle (T -ᵥ s.center) (B -ᵥ s.center)` (far); the sign hypothesis
`(o.oangle (T -ᵥ P) (B -ᵥ P)).sign = 1` fixes the orientation of the figure.
The answer is `∠ T P B`. Two secants P-A-B and P-C-D use the arcs `∡ A O C`
and `∡ D O B` (§9 of [circle-strategy.md](circle-strategy.md)).

```lane
stage: 10.8
lane: external_angle_from_arcs
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: search('°', q) and n[0] + n[1] >= 360
op: search('°', q) => exterior_ts_angle_deg_deg(n1, n2)
op: exterior_ts_angle_pi_pi_n(n1)
```

```record
stage: 10.8
lane: external_angle_from_arcs
seed: 2
source: sampler
tool: lean
kind: value
tokens: 1967
---
From exterior point $P$, a secant and tangent intercept arcs $π$ and $π/3$. Recover $m\angle P$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T A B : EuclideanSpace ℝ (Fin 2)) (h1 : T ∈ s) (h2 : A ∈ s) (h3 : B ∈ s) (h4 : s.IsTangentAt T line[ℝ, T, P]) (h5 : Sbtw ℝ P A B) (h6 : o.oangle (A -ᵥ s.center) (T -ᵥ s.center) = ↑(π / 3)) (h7 : o.oangle (T -ᵥ s.center) (B -ᵥ s.center) = ↑π) (h8 : (o.oangle (T -ᵥ P) (B -ᵥ P)).sign = 1) : ∠ T P B = π / 3 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h9 : P ≠ T := by
    intro h10
    rw [h10] at h5
    have h11 := h5.dist_lt_max_dist s.center
    rw [EuclideanGeometry.mem_sphere.1 h1, EuclideanGeometry.mem_sphere.1 h2, EuclideanGeometry.mem_sphere.1 h3, max_self] at h11
    exact lt_irrefl _ h11
  have h10 : A ≠ T := by
    intro h11
    rw [h11] at h5
    have h12 : o.oangle (T -ᵥ P) (B -ᵥ P) = 0 := h5.oangle₂₁₃_eq_zero
    rw [h12, Real.Angle.sign_zero] at h8
    exact absurd h8 (by decide +kernel)
  have h11 : s.center ≠ T := fun h12 => h10 (by rw [EuclideanGeometry.mem_sphere, ← h12, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h12] at h2)
  have h12 : (2 : ℤ) • ∡ P T s.center = ↑π := by
    have h13 := h4.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ T P)
    rw [← neg_vsub_eq_vsub_rev s.center T, inner_neg_right, neg_eq_zero] at h13
    rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h13 with h14 | h14 | h14 | h14
    · exact absurd (vsub_eq_zero_iff_eq.1 h14) h9
    · exact absurd (vsub_eq_zero_iff_eq.1 h14) h11
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h14)
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h14)
  have h13 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h10
  have h14 := EuclideanGeometry.oangle_add h9 h11 h10
  have h15 : ∡ T s.center A = (2 : ℤ) • ∡ P T A := by
    rw [← h14, smul_add, h12, show (2 : ℤ) • ∡ s.center T A = ↑π - ∡ A s.center T by rw [h13]; abel, EuclideanGeometry.oangle_rev T s.center A, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
  have h16 := EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h10 h5.2.2
  have h17 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h9 h5.2.1 h10.symm
  rw [EuclideanGeometry.oangle_rev T A P, EuclideanGeometry.oangle_rev P T A, h5.oangle_eq_add_pi_right h10.symm] at h17
  have h18 : ∡ T P B = ∡ T A B + ∡ P T A := by
    rw [← h5.oangle_eq_right]
    calc ∡ T P A = (∡ T P A + -(∡ T A B + ↑π) + -∡ P T A) + ∡ T A B + ∡ P T A + ↑π := by abel
      _ = ↑π + ∡ T A B + ∡ P T A + ↑π := by rw [h17]
      _ = ∡ T A B + ∡ P T A + (↑π + ↑π) := by abel
      _ = ∡ T A B + ∡ P T A := by rw [Real.Angle.coe_pi_add_coe_pi, add_zero]
  have h19 : ∡ T s.center B + ∡ T s.center A = (2 : ℤ) • ∡ T P B := by rw [h18, smul_add, ← h16, ← h15]
  have h20 : (↑(π - (π / 3)) : Real.Angle) = (2 : ℤ) • ∡ T P B := by
    rw [← h19, EuclideanGeometry.oangle_rev A s.center T, show ∡ A s.center T = ↑(π / 3) from h6, show ∡ T s.center B = ↑π from h7, Real.Angle.coe_sub, sub_eq_add_neg]
  rw [show ((π - (π / 3)) : ℝ) = (2 : ℤ) • ((π - (π / 3)) / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at h20
  have h21 : (↑((π - (π / 3)) / 2) : Real.Angle).sign = 1 := Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 (by rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]; exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
  rcases Real.Angle.two_zsmul_eq_iff.1 h20.symm with h22 | h22
  · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h9.symm h5.left_ne_right.symm, h22]
    exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩).trans (by ring)
  · have h23 : (∡ T P B).sign = 1 := h8
    rw [h22, Real.Angle.sign_add_pi, h21] at h23
    exact absurd h23 (by decide +kernel)
<|/tool|>
<|A|>π/3<|/A|><|endoftext|>
```

```record
stage: 10.8
lane: external_angle_from_arcs
seed: 43
source: sampler
tool: lean
kind: value
tokens: 2069
---
From exterior point $P$, a secant and tangent intercept arcs $178°$ and $90°$. What is $m\angle P$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T A B : EuclideanSpace ℝ (Fin 2)) (h1 : T ∈ s) (h2 : A ∈ s) (h3 : B ∈ s) (h4 : s.IsTangentAt T line[ℝ, T, P]) (h5 : Sbtw ℝ P A B) (h6 : o.oangle (A -ᵥ s.center) (T -ᵥ s.center) = ↑(90 * π / 180)) (h7 : o.oangle (T -ᵥ s.center) (B -ᵥ s.center) = ↑(178 * π / 180)) (h8 : (o.oangle (T -ᵥ P) (B -ᵥ P)).sign = 1) : ∠ T P B = 44 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h9 : P ≠ T := by
    intro h10
    rw [h10] at h5
    have h11 := h5.dist_lt_max_dist s.center
    rw [EuclideanGeometry.mem_sphere.1 h1, EuclideanGeometry.mem_sphere.1 h2, EuclideanGeometry.mem_sphere.1 h3, max_self] at h11
    exact lt_irrefl _ h11
  have h10 : A ≠ T := by
    intro h11
    rw [h11] at h5
    have h12 : o.oangle (T -ᵥ P) (B -ᵥ P) = 0 := h5.oangle₂₁₃_eq_zero
    rw [h12, Real.Angle.sign_zero] at h8
    exact absurd h8 (by decide +kernel)
  have h11 : s.center ≠ T := fun h12 => h10 (by rw [EuclideanGeometry.mem_sphere, ← h12, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h12] at h2)
  have h12 : (2 : ℤ) • ∡ P T s.center = ↑π := by
    have h13 := h4.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ T P)
    rw [← neg_vsub_eq_vsub_rev s.center T, inner_neg_right, neg_eq_zero] at h13
    rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h13 with h14 | h14 | h14 | h14
    · exact absurd (vsub_eq_zero_iff_eq.1 h14) h9
    · exact absurd (vsub_eq_zero_iff_eq.1 h14) h11
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h14)
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h14)
  have h13 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h10
  have h14 := EuclideanGeometry.oangle_add h9 h11 h10
  have h15 : ∡ T s.center A = (2 : ℤ) • ∡ P T A := by
    rw [← h14, smul_add, h12, show (2 : ℤ) • ∡ s.center T A = ↑π - ∡ A s.center T by rw [h13]; abel, EuclideanGeometry.oangle_rev T s.center A, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
  have h16 := EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h10 h5.2.2
  have h17 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h9 h5.2.1 h10.symm
  rw [EuclideanGeometry.oangle_rev T A P, EuclideanGeometry.oangle_rev P T A, h5.oangle_eq_add_pi_right h10.symm] at h17
  have h18 : ∡ T P B = ∡ T A B + ∡ P T A := by
    rw [← h5.oangle_eq_right]
    calc ∡ T P A = (∡ T P A + -(∡ T A B + ↑π) + -∡ P T A) + ∡ T A B + ∡ P T A + ↑π := by abel
      _ = ↑π + ∡ T A B + ∡ P T A + ↑π := by rw [h17]
      _ = ∡ T A B + ∡ P T A + (↑π + ↑π) := by abel
      _ = ∡ T A B + ∡ P T A := by rw [Real.Angle.coe_pi_add_coe_pi, add_zero]
  have h19 : ∡ T s.center B + ∡ T s.center A = (2 : ℤ) • ∡ T P B := by rw [h18, smul_add, ← h16, ← h15]
  have h20 : (↑((178 * π / 180) - (90 * π / 180)) : Real.Angle) = (2 : ℤ) • ∡ T P B := by
    rw [← h19, EuclideanGeometry.oangle_rev A s.center T, show ∡ A s.center T = ↑(90 * π / 180) from h6, show ∡ T s.center B = ↑(178 * π / 180) from h7, Real.Angle.coe_sub, sub_eq_add_neg]
  rw [show (((178 * π / 180) - (90 * π / 180)) : ℝ) = (2 : ℤ) • (((178 * π / 180) - (90 * π / 180)) / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at h20
  have h21 : (↑(((178 * π / 180) - (90 * π / 180)) / 2) : Real.Angle).sign = 1 := Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 (by rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]; exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
  rcases Real.Angle.two_zsmul_eq_iff.1 h20.symm with h22 | h22
  · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h9.symm h5.left_ne_right.symm, h22]
    exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩).trans (by ring)
  · have h23 : (∡ T P B).sign = 1 := h8
    rw [h22, Real.Angle.sign_add_pi, h21] at h23
    exact absurd h23 (by decide +kernel)
<|/tool|>
<|A|>44°<|/A|><|endoftext|>
```

```lane
stage: 10.8
lane: recover_far_arc
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: search('°', q) and n[0] + n[1] >= 180
op: search('°', q) => exterior_ts_far_deg_deg(n1, n2)
op: exterior_ts_far_pi_n_pi_n(n1, n2)
```

```record
stage: 10.8
lane: recover_far_arc
seed: 6
source: sampler
tool: lean
kind: value
tokens: 1889
---
An exterior tangent-secant angle is $50°$ and the near arc is $80°$. Determine the far arc.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T A B : EuclideanSpace ℝ (Fin 2)) (h1 : T ∈ s) (h2 : A ∈ s) (h3 : B ∈ s) (h4 : s.IsTangentAt T line[ℝ, T, P]) (h5 : Sbtw ℝ P A B) (h6 : ∠ T P B = 50 * π / 180) (h7 : o.oangle (A -ᵥ s.center) (T -ᵥ s.center) = ↑(80 * π / 180)) (h8 : (o.oangle (T -ᵥ P) (B -ᵥ P)).sign = 1) : toIcoMod Real.two_pi_pos 0 (o.oangle (T -ᵥ s.center) (B -ᵥ s.center)).toReal = 180 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h9 : P ≠ T := by
    intro h10
    rw [h10] at h5
    have h11 := h5.dist_lt_max_dist s.center
    rw [EuclideanGeometry.mem_sphere.1 h1, EuclideanGeometry.mem_sphere.1 h2, EuclideanGeometry.mem_sphere.1 h3, max_self] at h11
    exact lt_irrefl _ h11
  have h10 : A ≠ T := by
    intro h11
    rw [h11] at h5
    have h12 : o.oangle (T -ᵥ P) (B -ᵥ P) = 0 := h5.oangle₂₁₃_eq_zero
    rw [h12, Real.Angle.sign_zero] at h8
    exact absurd h8 (by decide +kernel)
  have h11 : s.center ≠ T := fun h12 => h10 (by rw [EuclideanGeometry.mem_sphere, ← h12, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h12] at h2)
  have h12 : (2 : ℤ) • ∡ P T s.center = ↑π := by
    have h13 := h4.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ T P)
    rw [← neg_vsub_eq_vsub_rev s.center T, inner_neg_right, neg_eq_zero] at h13
    rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h13 with h14 | h14 | h14 | h14
    · exact absurd (vsub_eq_zero_iff_eq.1 h14) h9
    · exact absurd (vsub_eq_zero_iff_eq.1 h14) h11
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h14)
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h14)
  have h13 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h10
  have h14 := EuclideanGeometry.oangle_add h9 h11 h10
  have h15 : ∡ T s.center A = (2 : ℤ) • ∡ P T A := by
    rw [← h14, smul_add, h12, show (2 : ℤ) • ∡ s.center T A = ↑π - ∡ A s.center T by rw [h13]; abel, EuclideanGeometry.oangle_rev T s.center A, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
  have h16 := EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h10 h5.2.2
  have h17 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h9 h5.2.1 h10.symm
  rw [EuclideanGeometry.oangle_rev T A P, EuclideanGeometry.oangle_rev P T A, h5.oangle_eq_add_pi_right h10.symm] at h17
  have h18 : ∡ T P B = ∡ T A B + ∡ P T A := by
    rw [← h5.oangle_eq_right]
    calc ∡ T P A = (∡ T P A + -(∡ T A B + ↑π) + -∡ P T A) + ∡ T A B + ∡ P T A + ↑π := by abel
      _ = ↑π + ∡ T A B + ∡ P T A + ↑π := by rw [h17]
      _ = ∡ T A B + ∡ P T A + (↑π + ↑π) := by abel
      _ = ∡ T A B + ∡ P T A := by rw [Real.Angle.coe_pi_add_coe_pi, add_zero]
  have h19 : ∡ T s.center B + ∡ T s.center A = (2 : ℤ) • ∡ T P B := by rw [h18, smul_add, ← h16, ← h15]
  have h20 : ∡ T P B = ↑(50 * π / 180) := by rw [EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h8, h6]
  have h21 : o.oangle (T -ᵥ s.center) (B -ᵥ s.center) = ↑((2 : ℤ) • (50 * π / 180) + (80 * π / 180)) := by
    have h22 := h19
    rw [EuclideanGeometry.oangle_rev A s.center T, show ∡ A s.center T = ↑(80 * π / 180) from h7, h20] at h22
    show ∡ T s.center B = _
    rw [Real.Angle.coe_add, Real.Angle.coe_zsmul, ← h22]
    abel
  rw [h21, toIcoMod_eq_iff]
  obtain ⟨k, h22⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (Real.Angle.coe_toReal (↑((2 : ℤ) • (50 * π / 180) + (80 * π / 180)) : Real.Angle))
  refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, k, ?_⟩
  simp only [zsmul_eq_mul] at h22 ⊢
  push_cast at h22 ⊢
  linarith
<|/tool|>
<|A|>180°<|/A|><|endoftext|>
```

```record
stage: 10.8
lane: recover_far_arc
seed: 49
source: sampler
tool: lean
kind: value
tokens: 1890
---
An exterior tangent-secant angle is $44°$ and the near arc is $90°$. Recover the far arc.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T A B : EuclideanSpace ℝ (Fin 2)) (h1 : T ∈ s) (h2 : A ∈ s) (h3 : B ∈ s) (h4 : s.IsTangentAt T line[ℝ, T, P]) (h5 : Sbtw ℝ P A B) (h6 : ∠ T P B = 44 * π / 180) (h7 : o.oangle (A -ᵥ s.center) (T -ᵥ s.center) = ↑(90 * π / 180)) (h8 : (o.oangle (T -ᵥ P) (B -ᵥ P)).sign = 1) : toIcoMod Real.two_pi_pos 0 (o.oangle (T -ᵥ s.center) (B -ᵥ s.center)).toReal = 178 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h9 : P ≠ T := by
    intro h10
    rw [h10] at h5
    have h11 := h5.dist_lt_max_dist s.center
    rw [EuclideanGeometry.mem_sphere.1 h1, EuclideanGeometry.mem_sphere.1 h2, EuclideanGeometry.mem_sphere.1 h3, max_self] at h11
    exact lt_irrefl _ h11
  have h10 : A ≠ T := by
    intro h11
    rw [h11] at h5
    have h12 : o.oangle (T -ᵥ P) (B -ᵥ P) = 0 := h5.oangle₂₁₃_eq_zero
    rw [h12, Real.Angle.sign_zero] at h8
    exact absurd h8 (by decide +kernel)
  have h11 : s.center ≠ T := fun h12 => h10 (by rw [EuclideanGeometry.mem_sphere, ← h12, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h12] at h2)
  have h12 : (2 : ℤ) • ∡ P T s.center = ↑π := by
    have h13 := h4.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ T P)
    rw [← neg_vsub_eq_vsub_rev s.center T, inner_neg_right, neg_eq_zero] at h13
    rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h13 with h14 | h14 | h14 | h14
    · exact absurd (vsub_eq_zero_iff_eq.1 h14) h9
    · exact absurd (vsub_eq_zero_iff_eq.1 h14) h11
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h14)
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h14)
  have h13 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h10
  have h14 := EuclideanGeometry.oangle_add h9 h11 h10
  have h15 : ∡ T s.center A = (2 : ℤ) • ∡ P T A := by
    rw [← h14, smul_add, h12, show (2 : ℤ) • ∡ s.center T A = ↑π - ∡ A s.center T by rw [h13]; abel, EuclideanGeometry.oangle_rev T s.center A, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
  have h16 := EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h10 h5.2.2
  have h17 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h9 h5.2.1 h10.symm
  rw [EuclideanGeometry.oangle_rev T A P, EuclideanGeometry.oangle_rev P T A, h5.oangle_eq_add_pi_right h10.symm] at h17
  have h18 : ∡ T P B = ∡ T A B + ∡ P T A := by
    rw [← h5.oangle_eq_right]
    calc ∡ T P A = (∡ T P A + -(∡ T A B + ↑π) + -∡ P T A) + ∡ T A B + ∡ P T A + ↑π := by abel
      _ = ↑π + ∡ T A B + ∡ P T A + ↑π := by rw [h17]
      _ = ∡ T A B + ∡ P T A + (↑π + ↑π) := by abel
      _ = ∡ T A B + ∡ P T A := by rw [Real.Angle.coe_pi_add_coe_pi, add_zero]
  have h19 : ∡ T s.center B + ∡ T s.center A = (2 : ℤ) • ∡ T P B := by rw [h18, smul_add, ← h16, ← h15]
  have h20 : ∡ T P B = ↑(44 * π / 180) := by rw [EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h8, h6]
  have h21 : o.oangle (T -ᵥ s.center) (B -ᵥ s.center) = ↑((2 : ℤ) • (44 * π / 180) + (90 * π / 180)) := by
    have h22 := h19
    rw [EuclideanGeometry.oangle_rev A s.center T, show ∡ A s.center T = ↑(90 * π / 180) from h7, h20] at h22
    show ∡ T s.center B = _
    rw [Real.Angle.coe_add, Real.Angle.coe_zsmul, ← h22]
    abel
  rw [h21, toIcoMod_eq_iff]
  obtain ⟨k, h22⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (Real.Angle.coe_toReal (↑((2 : ℤ) • (44 * π / 180) + (90 * π / 180)) : Real.Angle))
  refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, k, ?_⟩
  simp only [zsmul_eq_mul] at h22 ⊢
  push_cast at h22 ⊢
  linarith
<|/tool|>
<|A|>178°<|/A|><|endoftext|>
```

```lane
stage: 10.8
lane: recover_near_arc
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[1] - n[0] >= 180
op: exterior_ts_near_deg_deg(n1, n2)
```

```record
stage: 10.8
lane: recover_near_arc
seed: 18
source: sampler
tool: lean
kind: value
tokens: 1893
---
A tangent-secant exterior angle is $60°$ and the far arc is $180°$. Recover the near arc.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T A B : EuclideanSpace ℝ (Fin 2)) (h1 : T ∈ s) (h2 : A ∈ s) (h3 : B ∈ s) (h4 : s.IsTangentAt T line[ℝ, T, P]) (h5 : Sbtw ℝ P A B) (h6 : ∠ T P B = 60 * π / 180) (h7 : o.oangle (T -ᵥ s.center) (B -ᵥ s.center) = ↑(180 * π / 180)) (h8 : (o.oangle (T -ᵥ P) (B -ᵥ P)).sign = 1) : toIcoMod Real.two_pi_pos 0 (o.oangle (A -ᵥ s.center) (T -ᵥ s.center)).toReal = 60 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h9 : P ≠ T := by
    intro h10
    rw [h10] at h5
    have h11 := h5.dist_lt_max_dist s.center
    rw [EuclideanGeometry.mem_sphere.1 h1, EuclideanGeometry.mem_sphere.1 h2, EuclideanGeometry.mem_sphere.1 h3, max_self] at h11
    exact lt_irrefl _ h11
  have h10 : A ≠ T := by
    intro h11
    rw [h11] at h5
    have h12 : o.oangle (T -ᵥ P) (B -ᵥ P) = 0 := h5.oangle₂₁₃_eq_zero
    rw [h12, Real.Angle.sign_zero] at h8
    exact absurd h8 (by decide +kernel)
  have h11 : s.center ≠ T := fun h12 => h10 (by rw [EuclideanGeometry.mem_sphere, ← h12, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h12] at h2)
  have h12 : (2 : ℤ) • ∡ P T s.center = ↑π := by
    have h13 := h4.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ T P)
    rw [← neg_vsub_eq_vsub_rev s.center T, inner_neg_right, neg_eq_zero] at h13
    rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h13 with h14 | h14 | h14 | h14
    · exact absurd (vsub_eq_zero_iff_eq.1 h14) h9
    · exact absurd (vsub_eq_zero_iff_eq.1 h14) h11
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h14)
    · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h14)
  have h13 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h10
  have h14 := EuclideanGeometry.oangle_add h9 h11 h10
  have h15 : ∡ T s.center A = (2 : ℤ) • ∡ P T A := by
    rw [← h14, smul_add, h12, show (2 : ℤ) • ∡ s.center T A = ↑π - ∡ A s.center T by rw [h13]; abel, EuclideanGeometry.oangle_rev T s.center A, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
  have h16 := EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h10 h5.2.2
  have h17 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h9 h5.2.1 h10.symm
  rw [EuclideanGeometry.oangle_rev T A P, EuclideanGeometry.oangle_rev P T A, h5.oangle_eq_add_pi_right h10.symm] at h17
  have h18 : ∡ T P B = ∡ T A B + ∡ P T A := by
    rw [← h5.oangle_eq_right]
    calc ∡ T P A = (∡ T P A + -(∡ T A B + ↑π) + -∡ P T A) + ∡ T A B + ∡ P T A + ↑π := by abel
      _ = ↑π + ∡ T A B + ∡ P T A + ↑π := by rw [h17]
      _ = ∡ T A B + ∡ P T A + (↑π + ↑π) := by abel
      _ = ∡ T A B + ∡ P T A := by rw [Real.Angle.coe_pi_add_coe_pi, add_zero]
  have h19 : ∡ T s.center B + ∡ T s.center A = (2 : ℤ) • ∡ T P B := by rw [h18, smul_add, ← h16, ← h15]
  have h20 : ∡ T P B = ↑(60 * π / 180) := by rw [EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h8, h6]
  have h21 : o.oangle (A -ᵥ s.center) (T -ᵥ s.center) = ↑((180 * π / 180) - (2 : ℤ) • (60 * π / 180)) := by
    have h22 := h19
    rw [EuclideanGeometry.oangle_rev A s.center T, show ∡ T s.center B = ↑(180 * π / 180) from h7, h20] at h22
    show ∡ A s.center T = _
    rw [Real.Angle.coe_sub, Real.Angle.coe_zsmul, ← h22]
    abel
  rw [h21, toIcoMod_eq_iff]
  obtain ⟨k, h22⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (Real.Angle.coe_toReal (↑((180 * π / 180) - (2 : ℤ) • (60 * π / 180)) : Real.Angle))
  refine ⟨⟨by positivity, by linarith [Real.pi_pos]⟩, k, ?_⟩
  simp only [zsmul_eq_mul] at h22 ⊢
  push_cast at h22 ⊢
  linarith
<|/tool|>
<|A|>60°<|/A|><|endoftext|>
```


```lane
stage: 10.8
lane: two_secants_external_angle
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] + n[1] >= 360
op: exterior_ss_angle_deg_deg(n1, n2)
```

```record
stage: 10.8
lane: two_secants_external_angle
seed: 16
source: sampler
tool: lean
kind: value
tokens: 1465
---
Two secants from exterior point $P$ intercept arcs $180°$ and $80°$. What is $m\angle P$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : C ∈ s) (h4 : D ∈ s) (h5 : Sbtw ℝ P A B) (h6 : Sbtw ℝ P C D) (h7 : o.oangle (A -ᵥ s.center) (C -ᵥ s.center) = ↑(80 * π / 180)) (h8 : o.oangle (D -ᵥ s.center) (B -ᵥ s.center) = ↑(180 * π / 180)) (h9 : (o.oangle (D -ᵥ P) (B -ᵥ P)).sign = 1) : ∠ D P B = 50 * π / 180 := by
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  have h10 : D ≠ A := by
    intro h11
    rw [h11] at h9
    have h12 : o.oangle (A -ᵥ P) (B -ᵥ P) = 0 := h5.oangle₂₁₃_eq_zero
    rw [h12, Real.Angle.sign_zero] at h9
    exact absurd h9 (by decide +kernel)
  have h11 := EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h2 h1 h4 h5.2.2 h10.symm
  have h12 := EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h4 h3 h10 h6.2.2.symm
  have h13 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h6.left_ne_right h5.2.1 h10
  rw [EuclideanGeometry.oangle_rev D A P, h5.oangle_eq_add_pi_right h10, ← h6.symm.oangle_eq_right] at h13
  have h14 : ∡ D P B = ∡ D A B - ∡ A D C := by
    rw [← h5.oangle_eq_right]
    calc ∡ D P A = (∡ D P A + -(∡ D A B + ↑π) + ∡ A D C) + ∡ D A B - ∡ A D C + ↑π := by abel
      _ = ↑π + ∡ D A B - ∡ A D C + ↑π := by rw [h13]
      _ = ∡ D A B - ∡ A D C + (↑π + ↑π) := by abel
      _ = ∡ D A B - ∡ A D C := by rw [Real.Angle.coe_pi_add_coe_pi, add_zero]
  have h15 : (↑((180 * π / 180) - (80 * π / 180)) : Real.Angle) = (2 : ℤ) • ∡ D P B := by
    rw [h14, smul_sub, EuclideanGeometry.oangle_rev B A D, smul_neg, ← h11, ← h12, EuclideanGeometry.oangle_rev D s.center B, neg_neg, show ∡ D s.center B = ↑(180 * π / 180) from h8, show ∡ A s.center C = ↑(80 * π / 180) from h7, Real.Angle.coe_sub]
  rw [show (((180 * π / 180) - (80 * π / 180)) : ℝ) = (2 : ℤ) • (((180 * π / 180) - (80 * π / 180)) / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at h15
  have h16 : (↑(((180 * π / 180) - (80 * π / 180)) / 2) : Real.Angle).sign = 1 := Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 (by rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]; exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
  rcases Real.Angle.two_zsmul_eq_iff.1 h15.symm with h17 | h17
  · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h6.left_ne_right.symm h5.left_ne_right.symm, h17]
    exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩).trans (by ring)
  · have h18 : (∡ D P B).sign = 1 := h9
    rw [h17, Real.Angle.sign_add_pi, h16] at h18
    exact absurd h18 (by decide +kernel)
<|/tool|>
<|A|>50°<|/A|><|endoftext|>
```


```lane
stage: 10.8
lane: validate_external_angle
tool: lean
kind: verdict
type: valid external angle => label
type: reject exterior angle => label
degenerate: not search('°', q) or n[0] + n[1] >= 360
op: exterior_ts_verdict_deg_deg_deg(n1, n2, n3)
```

```record
stage: 10.8
lane: validate_external_angle
seed: 4
source: beside
tool: lean
kind: verdict
note: §8 B-3: the old lane never draws a reject; the angle 44° is changed to 45°
tokens: 2155
---
Arcs $178°$ and $90°$ give exterior angle $45°$. Determine whether this fits.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ¬ ∃ (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T A B : EuclideanSpace ℝ (Fin 2)), T ∈ s ∧ A ∈ s ∧ B ∈ s ∧ s.IsTangentAt T line[ℝ, T, P] ∧ Sbtw ℝ P A B ∧ o.oangle (A -ᵥ s.center) (T -ᵥ s.center) = ↑(90 * π / 180) ∧ o.oangle (T -ᵥ s.center) (B -ᵥ s.center) = ↑(178 * π / 180) ∧ (o.oangle (T -ᵥ P) (B -ᵥ P)).sign = 1 ∧ ∠ T P B = 45 * π / 180 := by
  rintro ⟨s, P, T, A, B, h1, h2, h3, h4, h5, h6, h7, h8, h9⟩
  have h10 : ∠ T P B = ((178 * π / 180) - (90 * π / 180)) / 2 := by
    letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
    have h11 : P ≠ T := by
      intro h12
      rw [h12] at h5
      have h13 := h5.dist_lt_max_dist s.center
      rw [EuclideanGeometry.mem_sphere.1 h1, EuclideanGeometry.mem_sphere.1 h2, EuclideanGeometry.mem_sphere.1 h3, max_self] at h13
      exact lt_irrefl _ h13
    have h12 : A ≠ T := by
      intro h13
      rw [h13] at h5
      have h14 : o.oangle (T -ᵥ P) (B -ᵥ P) = 0 := h5.oangle₂₁₃_eq_zero
      rw [h14, Real.Angle.sign_zero] at h8
      exact absurd h8 (by decide +kernel)
    have h13 : s.center ≠ T := fun h14 => h12 (by rw [EuclideanGeometry.mem_sphere, ← h14, dist_self] at h1; rwa [EuclideanGeometry.mem_sphere, ← h1, dist_eq_zero, h14] at h2)
    have h14 : (2 : ℤ) • ∡ P T s.center = ↑π := by
      have h15 := h4.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ T P)
      rw [← neg_vsub_eq_vsub_rev s.center T, inner_neg_right, neg_eq_zero] at h15
      rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 h15 with h16 | h16 | h16 | h16
      · exact absurd (vsub_eq_zero_iff_eq.1 h16) h11
      · exact absurd (vsub_eq_zero_iff_eq.1 h16) h13
      · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl h16)
      · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr h16)
    have h15 := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left h2 h1 h12
    have h16 := EuclideanGeometry.oangle_add h11 h13 h12
    have h17 : ∡ T s.center A = (2 : ℤ) • ∡ P T A := by
      rw [← h16, smul_add, h14, show (2 : ℤ) • ∡ s.center T A = ↑π - ∡ A s.center T by rw [h15]; abel, EuclideanGeometry.oangle_rev T s.center A, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]
    have h18 := EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h12 h5.2.2
    have h19 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h11 h5.2.1 h12.symm
    rw [EuclideanGeometry.oangle_rev T A P, EuclideanGeometry.oangle_rev P T A, h5.oangle_eq_add_pi_right h12.symm] at h19
    have h20 : ∡ T P B = ∡ T A B + ∡ P T A := by
      rw [← h5.oangle_eq_right]
      calc ∡ T P A = (∡ T P A + -(∡ T A B + ↑π) + -∡ P T A) + ∡ T A B + ∡ P T A + ↑π := by abel
        _ = ↑π + ∡ T A B + ∡ P T A + ↑π := by rw [h19]
        _ = ∡ T A B + ∡ P T A + (↑π + ↑π) := by abel
        _ = ∡ T A B + ∡ P T A := by rw [Real.Angle.coe_pi_add_coe_pi, add_zero]
    have h21 : ∡ T s.center B + ∡ T s.center A = (2 : ℤ) • ∡ T P B := by rw [h20, smul_add, ← h18, ← h17]
    have h22 : (↑((178 * π / 180) - (90 * π / 180)) : Real.Angle) = (2 : ℤ) • ∡ T P B := by
      rw [← h21, EuclideanGeometry.oangle_rev A s.center T, show ∡ A s.center T = ↑(90 * π / 180) from h6, show ∡ T s.center B = ↑(178 * π / 180) from h7, Real.Angle.coe_sub, sub_eq_add_neg]
    rw [show (((178 * π / 180) - (90 * π / 180)) : ℝ) = (2 : ℤ) • (((178 * π / 180) - (90 * π / 180)) / 2) by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at h22
    have h23 : (↑(((178 * π / 180) - (90 * π / 180)) / 2) : Real.Angle).sign = 1 := Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 (by rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]; exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
    rcases Real.Angle.two_zsmul_eq_iff.1 h22.symm with h24 | h24
    · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h11.symm h5.left_ne_right.symm, h24]
      exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩)
    · have h25 : (∡ T P B).sign = 1 := h8
      rw [h24, Real.Angle.sign_add_pi, h23] at h25
      exact absurd h25 (by decide +kernel)
  rw [h10] at h9
  linarith [Real.pi_pos]
<|/tool|>
<|A|>reject exterior angle<|/A|><|endoftext|>
```

```lane
stage: 10.8
lane: reject_external_angle
tool: lean
kind: verdict
type: valid external angle => label
type: reject exterior angle => label
degenerate: n[0] + n[1] >= 360
op: exterior_ts_verdict_deg_deg_deg(n1, n2, n3)
```

```record
stage: 10.8
lane: reject_external_angle
seed: 13
source: beside
tool: lean
kind: verdict
note: §8 B-3: the old lane never draws a valid angle; the angle 45° is changed to 44°
tokens: 4319
---
Arcs $178°$ and $90°$ are paired with exterior angle $44°$. Determine the claim.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ∃ (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T A B : EuclideanSpace ℝ (Fin 2)), T ∈ s ∧ A ∈ s ∧ B ∈ s ∧ s.IsTangentAt T line[ℝ, T, P] ∧ Sbtw ℝ P A B ∧ o.oangle (A -ᵥ s.center) (T -ᵥ s.center) = ↑(90 * π / 180) ∧ o.oangle (T -ᵥ s.center) (B -ᵥ s.center) = ↑(178 * π / 180) ∧ (o.oangle (T -ᵥ P) (B -ᵥ P)).sign = 1 ∧ ∠ T P B = 44 * π / 180 := by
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
  obtain ⟨f, ef⟩ : ∃ f : ℝ, f = ((178 * π / 180) - (90 * π / 180)) / 2 := ⟨_, rfl⟩
  obtain ⟨g, eg⟩ : ∃ g : ℝ, g = ((178 * π / 180) + (90 * π / 180)) / 2 := ⟨_, rfl⟩
  have n1 : 0 < f := by rw [ef]; linarith [Real.pi_pos]
  have n2 : f < g := by rw [ef, eg]; linarith [Real.pi_pos]
  have n3 : g < π := by rw [eg]; linarith [Real.pi_pos]
  have sf : 0 < Real.sin f := S f n1 (by linarith)
  have sg : 0 < Real.sin g := S g (by linarith) n3
  obtain ⟨l, el⟩ : ∃ l : ℝ, l * Real.sin f = Real.cos g - Real.cos f := ⟨(Real.cos g - Real.cos f) / Real.sin f, div_mul_cancel₀ _ sf.ne'⟩
  have n4 : l < 0 := by
    have n5 : Real.cos g < Real.cos f := Real.cos_lt_cos_of_nonneg_of_le_pi n1.le n3.le n2
    nlinarith
  have C1 : ∀ x : ℝ, 0 < x → x < 2 * π → Real.cos x < 1 := by
    intro x c1 c2
    have c3 := S (x / 2) (by linarith) (by linarith)
    have c4 := Real.sin_sq_add_cos_sq (x / 2)
    rw [show x = 2 * (x / 2) by ring, Real.cos_two_mul]
    nlinarith
  have R : ∀ x : ℝ, o.rotation (↑x) v = Real.cos x • v + Real.sin x • o.rightAngleRotation v := fun x : ℝ => by
    rw [o.rotation_apply, Real.Angle.cos_coe, Real.Angle.sin_coe]
  have Q : ∀ x : ℝ, Real.cos x = Real.cos g → o.rotation (↑x) v - (o.rotation (↑(-f)) v + l • o.rightAngleRotation (o.rotation (↑(-f)) v)) = (Real.sin x + Real.sin f - l * Real.cos f) • o.rightAngleRotation v := by
    intro x q1
    have q2 : Real.cos x - Real.cos f - l * Real.sin f = 0 := by rw [q1, el]; ring
    simp only [R, map_add, map_smul, o.rightAngleRotation_rightAngleRotation, Real.cos_neg, Real.sin_neg]
    linear_combination (norm := module) q2 • v
  have q3 := Q (-g) (Real.cos_neg g)
  have q4 := Q g rfl
  rw [Real.sin_neg] at q3
  have q5 : 0 < Real.sin g + Real.sin f - l * Real.cos f := by
    have q6 : (Real.sin g + Real.sin f - l * Real.cos f) * Real.sin f = 1 - Real.cos (g + f) := by
      rw [Real.cos_add]
      linear_combination (-Real.cos f) * el + Real.sin_sq_add_cos_sq f
    have q7 := C1 (g + f) (by linarith) (by linarith)
    exact (pos_iff_pos_of_mul_pos (by rw [q6]; linarith)).2 sf
  have q8 : 0 < -Real.sin g + Real.sin f - l * Real.cos f := by
    have q6 : (-Real.sin g + Real.sin f - l * Real.cos f) * Real.sin f = 1 - Real.cos (g - f) := by
      rw [Real.cos_sub]
      linear_combination (-Real.cos f) * el + Real.sin_sq_add_cos_sq f
    have q7 := C1 (g - f) (by linarith) (by linarith)
    exact (pos_iff_pos_of_mul_pos (by rw [q6]; linarith)).2 sf
  have m1 := K3 (-f)
  have m2 := K3 (-g)
  have m3 := K3 g
  have m4 : (EuclideanGeometry.Sphere.mk (0 : EuclideanSpace ℝ (Fin 2)) 1).IsTangentAt (o.rotation (↑(-f)) v) line[ℝ, o.rotation (↑(-f)) v, (o.rotation (↑(-f)) v + l • o.rightAngleRotation (o.rotation (↑(-f)) v))] := by
    refine EuclideanGeometry.Sphere.IsTangentAt_of_angle_eq_pi_div_two ?_ m1
    rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
    simp only [vsub_eq_sub, add_sub_cancel_left, zero_sub, inner_neg_right, inner_smul_left, o.inner_rightAngleRotation_left, o.areaForm_apply_self, mul_zero, neg_zero]
  have m5 : Sbtw ℝ ((o.rotation (↑(-f)) v + l • o.rightAngleRotation (o.rotation (↑(-f)) v))) (o.rotation (↑(-g)) v) (o.rotation (↑g) v) := by
    have q9 : o.rotation (↑(-g)) v = AffineMap.lineMap ((o.rotation (↑(-f)) v + l • o.rightAngleRotation (o.rotation (↑(-f)) v))) (o.rotation (↑g) v) ((-Real.sin g + Real.sin f - l * Real.cos f) / (Real.sin g + Real.sin f - l * Real.cos f)) := by
      rw [AffineMap.lineMap_apply, vsub_eq_sub, q4, smul_smul, div_mul_cancel₀ _ q5.ne', ← q3, vadd_eq_add, sub_add_cancel]
    rw [q9]
    refine sbtw_lineMap_iff.2 ⟨?_, div_pos q8 q5, (div_lt_one q5).2 (by linarith)⟩
    intro q10
    rw [q10, sub_self, eq_comm, smul_eq_zero] at q4
    rcases q4 with q4 | q4
    · linarith
    · exact k1 ((LinearIsometryEquiv.map_eq_zero_iff _).1 q4)
  have m6 : o.oangle (o.rotation (↑(-g)) v -ᵥ (EuclideanGeometry.Sphere.mk (0 : EuclideanSpace ℝ (Fin 2)) 1).center) (o.rotation (↑(-f)) v -ᵥ (EuclideanGeometry.Sphere.mk (0 : EuclideanSpace ℝ (Fin 2)) 1).center) = ↑(90 * π / 180) := by
    simp only [vsub_eq_sub, sub_zero]
    rw [K2]
    congr 1
    rw [ef, eg]
    ring
  have m7 : o.oangle (o.rotation (↑(-f)) v -ᵥ (EuclideanGeometry.Sphere.mk (0 : EuclideanSpace ℝ (Fin 2)) 1).center) (o.rotation (↑g) v -ᵥ (EuclideanGeometry.Sphere.mk (0 : EuclideanSpace ℝ (Fin 2)) 1).center) = ↑(178 * π / 180) := by
    simp only [vsub_eq_sub, sub_zero]
    rw [K2]
    congr 1
    rw [ef, eg]
    ring
  have m8 : o.oangle (o.rotation (↑(-f)) v -ᵥ (o.rotation (↑(-f)) v + l • o.rightAngleRotation (o.rotation (↑(-f)) v))) (o.rotation (↑g) v -ᵥ (o.rotation (↑(-f)) v + l • o.rightAngleRotation (o.rotation (↑(-f)) v))) = ↑f := by
    rw [vsub_eq_sub, vsub_eq_sub, q4, sub_add_cancel_left, ← neg_smul, o.oangle_smul_left_of_pos _ _ (by linarith), o.oangle_smul_right_of_pos _ _ q5, ← o.rotation_pi_div_two, o.oangle_rotation, o.oangle_rotation_left (by simpa using k1) k1, o.oangle_self, zero_sub, ← Real.Angle.coe_neg, neg_neg]
  have m9 : (o.oangle (o.rotation (↑(-f)) v -ᵥ (o.rotation (↑(-f)) v + l • o.rightAngleRotation (o.rotation (↑(-f)) v))) (o.rotation (↑g) v -ᵥ (o.rotation (↑(-f)) v + l • o.rightAngleRotation (o.rotation (↑(-f)) v)))).sign = 1 := by
    rw [m8]
    exact SG f n1 (by linarith)
  have m10 : ∠ (o.rotation (↑(-f)) v) ((o.rotation (↑(-f)) v + l • o.rightAngleRotation (o.rotation (↑(-f)) v))) (o.rotation (↑g) v) = f := by
    have q11 : o.rotation (↑(-f)) v ≠ (o.rotation (↑(-f)) v + l • o.rightAngleRotation (o.rotation (↑(-f)) v)) := by
      intro q12
      have q13 := sub_eq_zero.2 q12
      rw [sub_add_cancel_left, neg_eq_zero, smul_eq_zero] at q13
      rcases q13 with q13 | q13
      · linarith
      · exact k1 ((LinearIsometryEquiv.map_eq_zero_iff _).1 ((LinearIsometryEquiv.map_eq_zero_iff _).1 q13))
    have q12 : o.rotation (↑g) v ≠ (o.rotation (↑(-f)) v + l • o.rightAngleRotation (o.rotation (↑(-f)) v)) := by
      intro q13
      rw [q13, sub_self, eq_comm, smul_eq_zero] at q4
      rcases q4 with q4 | q4
      · linarith
      · exact k1 ((LinearIsometryEquiv.map_eq_zero_iff _).1 q4)
    rw [EuclideanGeometry.angle_eq_abs_oangle_toReal q11 q12, show ∡ (o.rotation (↑(-f)) v) ((o.rotation (↑(-f)) v + l • o.rightAngleRotation (o.rotation (↑(-f)) v))) (o.rotation (↑g) v) = ↑f from m8, Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨n1.le, by linarith⟩]
  exact ⟨EuclideanGeometry.Sphere.mk 0 1, _, _, _, _, m1, m2, m3, m4, m5, m6, m7, m9, m10.trans (by rw [ef]; ring)⟩
<|/tool|>
<|A|>valid external angle<|/A|><|endoftext|>
```

**10.9 statement.** The circle is `Metric.sphere 0 r` in
`EuclideanSpace ℝ (Fin 2)` (equation lanes) or the set
`{p : ℝ × ℝ | p.1 ^ 2 + p.2 ^ 2 = r²}` (intersection lanes). A set answer is
the exact solution set; a tangent line is `∃!` common point.

```lane
stage: 10.9
lane: circle_equation
tool: lean
kind: value
type: expr
read: x²+y²=$0 => $0
hole-type: ℝ
op: circle_equation_origin(n1)
```

```record
stage: 10.9
lane: circle_equation
seed: 6
source: sampler
tool: lean
kind: value
tokens: 190
---
A circle is centered at the origin with radius $100$. Compute its equation.
<|tool|>lean
import Mathlib
theorem t : Metric.sphere (0 : EuclideanSpace ℝ (Fin 2)) 100 = {p | p.ofLp 0 ^ 2 + p.ofLp 1 ^ 2 = 10000} := by
  ext p
  rw [mem_sphere_zero_iff_norm, EuclideanSpace.norm_eq, Fin.sum_univ_two, Set.mem_setOf_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]
  simp [sq_abs]
  constructor <;> intro h <;> linarith
<|/tool|>
<|A|>x²+y²=10,000<|/A|><|endoftext|>
```

```record
stage: 10.9
lane: circle_equation
seed: 89
source: sampler
tool: lean
kind: value
tokens: 199
---
A circle is centered at the origin with radius $1,000$. Work out its equation.
<|tool|>lean
import Mathlib
theorem t : Metric.sphere (0 : EuclideanSpace ℝ (Fin 2)) 1000 = {p | p.ofLp 0 ^ 2 + p.ofLp 1 ^ 2 = 1000000} := by
  ext p
  rw [mem_sphere_zero_iff_norm, EuclideanSpace.norm_eq, Fin.sum_univ_two, Set.mem_setOf_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]
  simp [sq_abs]
  constructor <;> intro h <;> linarith
<|/tool|>
<|A|>x²+y²=1,000,000<|/A|><|endoftext|>
```

```lane
stage: 10.9
lane: recover_radius
tool: lean
kind: value
type: expr
hole-type: ℝ
op: circle_radius_origin(n1)
```

```record
stage: 10.9
lane: recover_radius
seed: 5
source: sampler
tool: lean
kind: value
tokens: 194
---
A circle has equation $x²+y²=1,000,000$. Recover its radius.
<|tool|>lean
import Mathlib
theorem t : Metric.sphere (0 : EuclideanSpace ℝ (Fin 2)) 1000 = {p | p.ofLp 0 ^ 2 + p.ofLp 1 ^ 2 = 1000000} := by
  ext p
  rw [mem_sphere_zero_iff_norm, EuclideanSpace.norm_eq, Fin.sum_univ_two, Set.mem_setOf_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]
  simp [sq_abs]
  constructor <;> intro h <;> linarith
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```


```lane
stage: 10.9
lane: line_circle_intersection
tool: lean
kind: value
type: set
hole-type: Set (ℝ × ℝ)
op: circle_line_points(n1, n2)
```

```record
stage: 10.9
lane: line_circle_intersection
seed: 2
source: sampler
tool: lean
kind: value
tokens: 288
---
Recover the intersections of $x²+y²=25$ and $y=3$.
<|tool|>lean
import Mathlib
theorem t : {p : ℝ × ℝ | p.1 ^ 2 + p.2 ^ 2 = 25 ∧ p.2 = 3} = {(-4, 3), (4, 3)} := by
  ext ⟨x, y⟩
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff, Prod.mk.injEq]
  constructor
  · rintro ⟨h1, rfl⟩
    have h2 : (x + 4) * (x - 4) = 0 := by linarith
    rcases mul_eq_zero.1 h2 with h3 | h3
    · left; exact ⟨by linarith, rfl⟩
    · right; exact ⟨by linarith, rfl⟩
  · rintro (⟨rfl, rfl⟩ | ⟨rfl, rfl⟩) <;> norm_num
<|/tool|>
<|A|>(−4, 3), (4, 3)<|/A|><|endoftext|>
```

```record
stage: 10.9
lane: line_circle_intersection
seed: 139
source: sampler
tool: lean
kind: value
tokens: 324
---
Obtain the intersections of $x²+y²=1,000,000$ and $y=600$.
<|tool|>lean
import Mathlib
theorem t : {p : ℝ × ℝ | p.1 ^ 2 + p.2 ^ 2 = 1000000 ∧ p.2 = 600} = {(-800, 600), (800, 600)} := by
  ext ⟨x, y⟩
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff, Prod.mk.injEq]
  constructor
  · rintro ⟨h1, rfl⟩
    have h2 : (x + 800) * (x - 800) = 0 := by linarith
    rcases mul_eq_zero.1 h2 with h3 | h3
    · left; exact ⟨by linarith, rfl⟩
    · right; exact ⟨by linarith, rfl⟩
  · rintro (⟨rfl, rfl⟩ | ⟨rfl, rfl⟩) <;> norm_num
<|/tool|>
<|A|>(−800, 600), (800, 600)<|/A|><|endoftext|>
```

```lane
stage: 10.9
lane: recover_y_coordinate
tool: lean
kind: value
type: set
read: ±$0 => {-$0, $0}
hole-type: Set ℝ
op: circle_y_values(n1, n2)
```

```record
stage: 10.9
lane: recover_y_coordinate
seed: 7
source: sampler
tool: lean
kind: value
tokens: 198
---
On $x²+y²=25$, a point has $x=4$. Calculate possible $y$ values.
<|tool|>lean
import Mathlib
theorem t : {y : ℝ | (4 : ℝ) ^ 2 + y ^ 2 = 25} = {-3, 3} := by
  ext y
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (y + 3) * (y - 3) = 0 := by linarith
    rcases mul_eq_zero.1 h2 with h3 | h3
    · left; linarith
    · right; linarith
  · rintro (rfl | rfl) <;> norm_num
<|/tool|>
<|A|>±3<|/A|><|endoftext|>
```

```record
stage: 10.9
lane: recover_y_coordinate
seed: 71
source: sampler
tool: lean
kind: value
tokens: 225
---
On $x²+y²=1,000,000$, a point has $x=800$. Recover possible $y$ values.
<|tool|>lean
import Mathlib
theorem t : {y : ℝ | (800 : ℝ) ^ 2 + y ^ 2 = 1000000} = {-600, 600} := by
  ext y
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (y + 600) * (y - 600) = 0 := by linarith
    rcases mul_eq_zero.1 h2 with h3 | h3
    · left; linarith
    · right; linarith
  · rintro (rfl | rfl) <;> norm_num
<|/tool|>
<|A|>±600<|/A|><|endoftext|>
```

```lane
stage: 10.9
lane: validate_point_on_circle
tool: lean
kind: verdict
type: point lies on circle => label
type: point not on circle => label
op: point_on_circle_verdict(n1, n2, n3)
```

```record
stage: 10.9
lane: validate_point_on_circle
seed: 61
source: beside
tool: lean
kind: verdict
note: §8 B-3: the old lane never draws a point off the circle; (4,3) is changed to (4,2)
tokens: 97
---
Point $(4,2)$ is tested against $x²+y²=25$. Determine membership.
<|tool|>lean
import Mathlib
theorem t : ((4, 2) : ℝ × ℝ) ∉ {p : ℝ × ℝ | p.1 ^ 2 + p.2 ^ 2 = 25} := by
  norm_num
<|/tool|>
<|A|>point not on circle<|/A|><|endoftext|>
```

```lane
stage: 10.9
lane: tangent_line_check
tool: lean
kind: verdict
type: tangent line => label
type: not tangent => label
op: tangent_line_verdict(n1, n2)
```

```record
stage: 10.9
lane: tangent_line_check
seed: 18
source: beside
tool: lean
kind: verdict
note: §8 B-3: the old lane never draws a secant or an outside line; y=10 is changed to y=8
tokens: 276
---
For $x²+y²=100$, determine whether $y=8$ is tangent.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃! p : ℝ × ℝ, p.1 ^ 2 + p.2 ^ 2 = 100 ∧ p.2 = 8 := by
  rintro ⟨p, -, h1⟩
  have h2 := h1 (√(100 - 8 ^ 2), 8) ⟨by rw [Real.sq_sqrt (by norm_num)]; ring, rfl⟩
  have h3 := h1 (-√(100 - 8 ^ 2), 8) ⟨by rw [neg_sq, Real.sq_sqrt (by norm_num)]; ring, rfl⟩
  rw [← h3, Prod.mk.injEq] at h2
  have h4 : (0 : ℝ) < √(100 - 8 ^ 2) := Real.sqrt_pos.2 (by norm_num)
  linarith [h2.1]
<|/tool|>
<|A|>not tangent<|/A|><|endoftext|>
```

```lane
stage: 10.9
lane: reject_no_intersection
tool: lean
kind: verdict
type: real intersections => label
type: no real intersections => label
op: line_meets_circle_verdict(n1, n2)
```

```record
stage: 10.9
lane: reject_no_intersection
seed: 15
source: beside
tool: lean
kind: verdict
note: §8 B-3, B-6: the old question states the answer (`is outside`) and not the center; the sibling states the circle by its equation and drops `is outside`; y=11 is changed to y=6
tokens: 139
---
For circle $x²+y²=100$, line $y=6$ is drawn. Determine real intersections.
<|tool|>lean
import Mathlib
theorem t : ∃ p : ℝ × ℝ, p.1 ^ 2 + p.2 ^ 2 = 100 ^ 2 ∧ p.2 = 6 := by
  refine ⟨(√(100 ^ 2 - 6 ^ 2), 6), ?_, rfl⟩
  rw [Real.sq_sqrt (by norm_num)]
  ring
<|/tool|>
<|A|>real intersections<|/A|><|endoftext|>
```

**10.10 and 10.11 statements.** See the table in §2.

```lane
stage: 10.10
lane: angular_speed_from_revolutions
tool: lean
kind: value
type: expr
read: $0 rad/min => $0
hole-type: ℝ
op: revolutions_per_time(n1, n2)
```

```record
stage: 10.10
lane: angular_speed_from_revolutions
seed: 16
source: sampler
tool: lean
kind: value
tokens: 71
---
What is $w$ in rad/min for $n=9$ rev, $t=3$ min.
<|tool|>lean
import Mathlib
open Real
theorem t : 9 * (2 * π) / 3 = 6 * π := by
  ring
<|/tool|>
<|A|>6π rad/min<|/A|><|endoftext|>
```

```record
stage: 10.10
lane: angular_speed_from_revolutions
seed: 96
source: sampler
tool: lean
kind: value
tokens: 76
---
Obtain $w$ in rad/min for $n=7$ rev, $t=4$ min.
<|tool|>lean
import Mathlib
open Real
theorem t : 7 * (2 * π) / 4 = 7 * π / 2 := by
  ring
<|/tool|>
<|A|>7π/2 rad/min<|/A|><|endoftext|>
```

```lane
stage: 10.10
lane: arc_length_radian
tool: lean
kind: value
type: expr
hole-type: ℝ
op: given_formula(m2, m3, m4)
```

```record
stage: 10.10
lane: arc_length_radian
seed: 23
source: sampler
tool: lean
kind: value
tokens: 66
---
Compute $s$ when $s=rt$, $r=6$, $t=π/3$ rad.
<|tool|>lean
import Mathlib
open Real
theorem t : 6 * (π / 3) = 2 * π := by
  ring
<|/tool|>
<|A|>2π<|/A|><|endoftext|>
```

```record
stage: 10.10
lane: arc_length_radian
seed: 155
source: sampler
tool: lean
kind: value
tokens: 74
---
Obtain $s$ when $s=rt$, $r=18$, $t=2π/3$ rad.
<|tool|>lean
import Mathlib
open Real
theorem t : 18 * (2 * π / 3) = 12 * π := by
  ring
<|/tool|>
<|A|>12π<|/A|><|endoftext|>
```

```lane
stage: 10.10
lane: coterminal_mod_2pi
tool: lean
kind: value
type: expr
hole-type: ℝ
wording: 2
op: coterminal_m(m3)
```

```record
stage: 10.10
lane: coterminal_mod_2pi
seed: 6
source: sampler
tool: lean
kind: value
tokens: 133
---
Compute $u$ with $0≤u<2π$ for $t=7π/2$.
<|tool|>lean
import Mathlib
open Real
theorem t : toIcoMod Real.two_pi_pos 0 (7 * π / 2) = 3 * π / 2 := by
  rw [toIcoMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, 1, by ring⟩
<|/tool|>
<|A|>3π/2<|/A|><|endoftext|>
```

```record
stage: 10.10
lane: coterminal_mod_2pi
seed: 366
source: sampler
tool: lean
kind: value
tokens: 134
---
What is $u$ with $0≤u<2π$ for $t=7π/2$.
<|tool|>lean
import Mathlib
open Real
theorem t : toIcoMod Real.two_pi_pos 0 (7 * π / 2) = 3 * π / 2 := by
  rw [toIcoMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, 1, by ring⟩
<|/tool|>
<|A|>3π/2<|/A|><|endoftext|>
```

```lane
stage: 10.10
lane: degree_to_radian
tool: lean
kind: value
type: expr
hole-type: ℝ
op: degrees_to_radians(n1)
```

```record
stage: 10.10
lane: degree_to_radian
seed: 31
source: sampler
tool: lean
kind: value
tokens: 59
---
Determine $t$ in rad for $D=360°$.
<|tool|>lean
import Mathlib
open Real
theorem t : 360 * π / 180 = 2 * π := by
  ring
<|/tool|>
<|A|>2π<|/A|><|endoftext|>
```

```record
stage: 10.10
lane: degree_to_radian
seed: 139
source: sampler
tool: lean
kind: value
tokens: 65
---
Obtain $t$ in rad for $D=120°$.
<|tool|>lean
import Mathlib
open Real
theorem t : 120 * π / 180 = 2 * π / 3 := by
  ring
<|/tool|>
<|A|>2π/3<|/A|><|endoftext|>
```

```lane
stage: 10.10
lane: exact_cos_ratio_recovery
tool: lean
kind: value
type: expr
hole-type: ℝ
op: cos_value_m(m1)
```

```record
stage: 10.10
lane: exact_cos_ratio_recovery
seed: 1
source: sampler
tool: lean
kind: value
tokens: 77
---
Given $t=π/6$ rad, what is exact $cos(t)$.
<|tool|>lean
import Mathlib
theorem t : Real.cos (Real.pi / 6) = √3 / 2 := by
  rw [Real.cos_pi_div_six]
<|/tool|>
<|A|>√3/2<|/A|><|endoftext|>
```

```record
stage: 10.10
lane: exact_cos_ratio_recovery
seed: 312
source: sampler
tool: lean
kind: value
tokens: 116
---
Given $t=3π/4$ rad, what is exact $cos(t)$.
<|tool|>lean
import Mathlib
theorem t : Real.cos (3 * Real.pi / 4) = -√2 / 2 := by
  rw [show 3 * Real.pi / 4 = Real.pi - Real.pi / 4 by ring, Real.cos_pi_sub, Real.cos_pi_div_four]
  ring
<|/tool|>
<|A|>−√2/2<|/A|><|endoftext|>
```

```lane
stage: 10.10
lane: exact_sin_ratio_recovery
tool: lean
kind: value
type: expr
hole-type: ℝ
op: sin_value_m(m1)
```

```record
stage: 10.10
lane: exact_sin_ratio_recovery
seed: 14
source: sampler
tool: lean
kind: value
tokens: 68
---
For $t=π/2$ rad, find exact $sin(t)$.
<|tool|>lean
import Mathlib
theorem t : Real.sin (Real.pi / 2) = 1 := by
  rw [Real.sin_pi_div_two]
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 10.10
lane: exact_sin_ratio_recovery
seed: 70
source: sampler
tool: lean
kind: value
tokens: 111
---
For $t=2π/3$ rad, calculate exact $sin(t)$.
<|tool|>lean
import Mathlib
theorem t : Real.sin (2 * Real.pi / 3) = √3 / 2 := by
  rw [show 2 * Real.pi / 3 = Real.pi - Real.pi / 3 by ring, Real.sin_pi_sub, Real.sin_pi_div_three]
<|/tool|>
<|A|>√3/2<|/A|><|endoftext|>
```

```lane
stage: 10.10
lane: inverse_cos_exact_angle
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: search('cos\\(t\\)=1(?![0-9/])', q)
op: search(r'cos\(t\)=−√', q) => cos_solve_negsqrt(m2, n1, n2)
op: search(r'cos\(t\)=√', q) => cos_solve_sqrt(m2, n1, n2)
op: search(r'cos\(t\)=−?\d+/\d+', q) => cos_solve_frac(m2, n1, n2)
op: search(r'cos\(t\)=−?\d+\$', q) => cos_solve_int(m2, n1)
```

```record
stage: 10.10
lane: inverse_cos_exact_angle
seed: 26
source: sampler
tool: lean
kind: value
tokens: 316
---
If $cos(t)=−1/2$ and $0≤t≤π$, give $t$ in rad.
<|tool|>lean
import Mathlib
open Real
theorem t : {t : ℝ | Real.cos t = -1 / 2 ∧ 0 ≤ t ∧ t ≤ π} = {2 * π / 3} := by
  have h1 : Real.cos (2 * π / 3) = -1 / 2 := by
    rw [show 2 * π / 3 = π - π / 3 by ring, Real.cos_pi_sub, Real.cos_pi_div_three]
    ring
  ext t
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h4, h2, h3⟩
    exact Real.injOn_cos ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ (h4.trans h1.symm)
  · rintro rfl
    exact ⟨h1, by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
<|/tool|>
<|A|>2π/3<|/A|><|endoftext|>
```

```record
stage: 10.10
lane: inverse_cos_exact_angle
seed: 216
source: sampler
tool: lean
kind: value
tokens: 317
---
If $cos(t)=−1/2$ and $0≤t≤π$, solve for $t$ in rad.
<|tool|>lean
import Mathlib
open Real
theorem t : {t : ℝ | Real.cos t = -1 / 2 ∧ 0 ≤ t ∧ t ≤ π} = {2 * π / 3} := by
  have h1 : Real.cos (2 * π / 3) = -1 / 2 := by
    rw [show 2 * π / 3 = π - π / 3 by ring, Real.cos_pi_sub, Real.cos_pi_div_three]
    ring
  ext t
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h4, h2, h3⟩
    exact Real.injOn_cos ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ (h4.trans h1.symm)
  · rintro rfl
    exact ⟨h1, by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
<|/tool|>
<|A|>2π/3<|/A|><|endoftext|>
```

```lane
stage: 10.10
lane: inverse_sin_exact_angle
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: search('sin\\(t\\)=0(?![0-9/])', q)
op: search(r'sin\(t\)=−√', q) => sin_solve_negsqrt(m2, n1, n2)
op: search(r'sin\(t\)=√', q) => sin_solve_sqrt(m2, n1, n2)
op: search(r'sin\(t\)=−?\d+/\d+', q) => sin_solve_frac(m2, n1, n2)
```

```record
stage: 10.10
lane: inverse_sin_exact_angle
seed: 21
source: sampler
tool: lean
kind: value
tokens: 315
---
If $sin(t)=√3/2$ and $|t|≤π/2$, compute $t$ in rad.
<|tool|>lean
import Mathlib
open Real
theorem t : {t : ℝ | Real.sin t = √3 / 2 ∧ |t| ≤ π / 2} = {π / 3} := by
  have h1 : Real.sin (π / 3) = √3 / 2 := by
    rw [Real.sin_pi_div_three]
  ext t
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h4, h2⟩
    obtain ⟨h2, h3⟩ := abs_le.1 h2
    exact Real.injOn_sin ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ (h4.trans h1.symm)
  · rintro rfl
    exact ⟨h1, abs_le.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩⟩
<|/tool|>
<|A|>π/3<|/A|><|endoftext|>
```

```record
stage: 10.10
lane: inverse_sin_exact_angle
seed: 33
source: sampler
tool: lean
kind: value
tokens: 345
---
If $sin(t)=−√2/2$ and $|t|≤π/2$, compute $t$ in rad.
<|tool|>lean
import Mathlib
open Real
theorem t : {t : ℝ | Real.sin t = -√2 / 2 ∧ |t| ≤ π / 2} = {-π / 4} := by
  have h1 : Real.sin (-π / 4) = -√2 / 2 := by
    rw [show -π / 4 = -(π / 4) by ring, Real.sin_neg, Real.sin_pi_div_four]
    ring
  ext t
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h4, h2⟩
    obtain ⟨h2, h3⟩ := abs_le.1 h2
    exact Real.injOn_sin ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ (h4.trans h1.symm)
  · rintro rfl
    exact ⟨h1, abs_le.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩⟩
<|/tool|>
<|A|>−π/4<|/A|><|endoftext|>
```

```lane
stage: 10.10
lane: law_of_cosines_radian
tool: lean
kind: value
type: expr
hole-type: ℝ
op: law_cosines_m(n1, n2, m4)
```

```record
stage: 10.10
lane: law_of_cosines_radian
seed: 5
source: sampler
tool: lean
kind: value
tokens: 214
---
In triangle $ABC$, $a=7$, $b=8$, $C=π/2$ rad. Find $c$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 7) (h2 : dist A C = 8) (h3 : ∠ A C B = π / 2) : dist A B = √113 := by
  have h4 := EuclideanGeometry.law_cos A C B
  rw [h1, h2, h3, Real.cos_pi_div_two] at h4
  nlinarith [dist_nonneg (x := A) (y := B), Real.sq_sqrt (show (0 : ℝ) ≤ 113 by norm_num), Real.sqrt_nonneg 113]
<|/tool|>
<|A|>√113<|/A|><|endoftext|>
```

```record
stage: 10.10
lane: law_of_cosines_radian
seed: 13
source: sampler
tool: lean
kind: value
tokens: 240
---
In triangle $ABC$, $a=5$, $b=5$, $C=2π/3$ rad. Determine $c$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 5) (h2 : dist A C = 5) (h3 : ∠ A C B = 2 * π / 3) : dist A B = 5 * √3 := by
  have h4 := EuclideanGeometry.law_cos A C B
  rw [h1, h2, h3, show 2 * π / 3 = π - π / 3 by ring, Real.cos_pi_sub, Real.cos_pi_div_three] at h4
  nlinarith [dist_nonneg (x := A) (y := B), Real.sq_sqrt (show (0 : ℝ) ≤ 3 by norm_num), Real.sqrt_nonneg 3]
<|/tool|>
<|A|>5√3<|/A|><|endoftext|>
```

```lane
stage: 10.10
lane: law_of_sines_radian
tool: lean
kind: value
type: expr
hole-type: ℝ
op: law_sines(n1, m3, m4)
```

```record
stage: 10.10
lane: law_of_sines_radian
seed: 3
source: sampler
tool: lean
kind: value
tokens: 242
---
In triangle $ABC$, $a=12$, $A=π/3$ rad, $B=π/6$ rad. Find $b$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 12) (h2 : ∠ B A C = π / 3) (h3 : ∠ A B C = π / 6) : dist A C = 4 * √3 := by
  have h4 := EuclideanGeometry.law_sin A B C
  rw [h3, h1, EuclideanGeometry.angle_comm C A B, h2, dist_comm C A, Real.sin_pi_div_six, Real.sin_pi_div_three] at h4
  have h5 : √3 * √3 = 3 := Real.mul_self_sqrt (by norm_num)
  nlinarith [h5, Real.sqrt_nonneg 3]
<|/tool|>
<|A|>4√3<|/A|><|endoftext|>
```

```record
stage: 10.10
lane: law_of_sines_radian
seed: 59
source: sampler
tool: lean
kind: value
tokens: 245
---
In triangle $ABC$, $a=10$, $A=π/6$ rad, $B=π/3$ rad. Recover $b$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 10) (h2 : ∠ B A C = π / 6) (h3 : ∠ A B C = π / 3) : dist A C = 10 * √3 := by
  have h4 := EuclideanGeometry.law_sin A B C
  rw [h3, h1, EuclideanGeometry.angle_comm C A B, h2, dist_comm C A, Real.sin_pi_div_three, Real.sin_pi_div_six] at h4
  have h5 : √3 * √3 = 3 := Real.mul_self_sqrt (by norm_num)
  nlinarith [h5, Real.sqrt_nonneg 3]
<|/tool|>
<|A|>10√3<|/A|><|endoftext|>
```

```lane
stage: 10.10
lane: mixed_degree_radian_sum
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search(r'A=\d+π', q) => radian_degree_sum(m1, n3, m3)
op: radian_degree_sum(m1, n2, m3)
```

```record
stage: 10.10
lane: mixed_degree_radian_sum
seed: 9
source: sampler
tool: lean
kind: value
tokens: 74
---
Angle $A=π/6$ rad and $D=150°$. Give $t=A+D$ in rad.
<|tool|>lean
import Mathlib
open Real
theorem t : π / 6 + 150 * π / 180 = π := by
  ring
<|/tool|>
<|A|>π<|/A|><|endoftext|>
```

```record
stage: 10.10
lane: mixed_degree_radian_sum
seed: 11
source: sampler
tool: lean
kind: value
tokens: 88
---
Angle $A=2π/3$ rad and $D=120°$. What is $t=A+D$ in rad.
<|tool|>lean
import Mathlib
open Real
theorem t : 2 * π / 3 + 120 * π / 180 = 4 * π / 3 := by
  ring
<|/tool|>
<|A|>4π/3<|/A|><|endoftext|>
```

```lane
stage: 10.10
lane: radian_to_degree
tool: lean
kind: value
type: int
hole-type: ℝ
op: radians_to_degrees_m(m2)
```

```record
stage: 10.10
lane: radian_to_degree
seed: 2
source: sampler
tool: lean
kind: value
tokens: 78
---
Obtain $D$ in deg for $t=π/4$ rad.
<|tool|>lean
import Mathlib
open Real
theorem t : π / 4 * 180 / π = 45 := by
  rw [div_eq_iff Real.pi_ne_zero]
  ring
<|/tool|>
<|A|>45°<|/A|><|endoftext|>
```

```record
stage: 10.10
lane: radian_to_degree
seed: 43
source: sampler
tool: lean
kind: value
tokens: 85
---
Solve for $D$ in deg for $t=2π/3$ rad.
<|tool|>lean
import Mathlib
open Real
theorem t : 2 * π / 3 * 180 / π = 120 := by
  rw [div_eq_iff Real.pi_ne_zero]
  ring
<|/tool|>
<|A|>120°<|/A|><|endoftext|>
```

```lane
stage: 10.10
lane: revolution_to_radian
tool: lean
kind: value
type: expr
read: $0 rad => $0
hole-type: ℝ
op: revolutions_to_radians(n1)
```

```record
stage: 10.10
lane: revolution_to_radian
seed: 24
source: sampler
tool: lean
kind: value
tokens: 60
---
Calculate $x$ in rad for $n=10$ rev.
<|tool|>lean
import Mathlib
open Real
theorem t : 10 * (2 * π) = 20 * π := by
  ring
<|/tool|>
<|A|>20π rad<|/A|><|endoftext|>
```

```record
stage: 10.10
lane: revolution_to_radian
seed: 212
source: sampler
tool: lean
kind: value
tokens: 62
---
Solve for $x$ in rad for $n=10$ rev.
<|tool|>lean
import Mathlib
open Real
theorem t : 10 * (2 * π) = 20 * π := by
  ring
<|/tool|>
<|A|>20π rad<|/A|><|endoftext|>
```

```lane
stage: 10.10
lane: sector_area_radian
tool: lean
kind: value
type: expr
hole-type: ℝ
op: given_formula(m2, m3, m4)
```

```record
stage: 10.10
lane: sector_area_radian
seed: 7
source: sampler
tool: lean
kind: value
tokens: 76
---
Calculate $A$ when $A=r²t/2$, $r=6$, $t=π/3$ rad.
<|tool|>lean
import Mathlib
open Real
theorem t : 6 ^ 2 * (π / 3) / 2 = 6 * π := by
  ring
<|/tool|>
<|A|>6π<|/A|><|endoftext|>
```

```record
stage: 10.10
lane: sector_area_radian
seed: 173
source: sampler
tool: lean
kind: value
tokens: 91
---
Obtain $A$ when $A=r²t/2$, $r=10$, $t=2π/3$ rad.
<|tool|>lean
import Mathlib
open Real
theorem t : 10 ^ 2 * (2 * π / 3) / 2 = 100 * π / 3 := by
  ring
<|/tool|>
<|A|>100π/3<|/A|><|endoftext|>
```

```lane
stage: 10.11
lane: cos_exact_ratio
tool: lean
kind: value
type: expr
hole-type: ℝ
op: cos_value_m(m2)
```

```record
stage: 10.11
lane: cos_exact_ratio
seed: 1
source: sampler
tool: lean
kind: value
tokens: 65
---
What is $cos(t)$ for $t=π/2$.
<|tool|>lean
import Mathlib
theorem t : Real.cos (Real.pi / 2) = 0 := by
  rw [Real.cos_pi_div_two]
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 10.11
lane: cos_exact_ratio
seed: 4
source: sampler
tool: lean
kind: value
tokens: 73
---
Recover $cos(t)$ for $t=π/4$.
<|tool|>lean
import Mathlib
theorem t : Real.cos (Real.pi / 4) = √2 / 2 := by
  rw [Real.cos_pi_div_four]
<|/tool|>
<|A|>√2/2<|/A|><|endoftext|>
```

```lane
stage: 10.11
lane: sin_exact_ratio
tool: lean
kind: value
type: expr
hole-type: ℝ
op: sin_value_m(m2)
```

```record
stage: 10.11
lane: sin_exact_ratio
seed: 14
source: sampler
tool: lean
kind: value
tokens: 72
---
Determine $sin(t)$ for $t=π/4$.
<|tool|>lean
import Mathlib
theorem t : Real.sin (Real.pi / 4) = √2 / 2 := by
  rw [Real.sin_pi_div_four]
<|/tool|>
<|A|>√2/2<|/A|><|endoftext|>
```

```record
stage: 10.11
lane: sin_exact_ratio
seed: 28
source: sampler
tool: lean
kind: value
tokens: 73
---
Recover $sin(t)$ for $t=π/4$.
<|tool|>lean
import Mathlib
theorem t : Real.sin (Real.pi / 4) = √2 / 2 := by
  rw [Real.sin_pi_div_four]
<|/tool|>
<|A|>√2/2<|/A|><|endoftext|>
```

```lane
stage: 10.11
lane: inverse_cos_exact
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: search('cos\\(t\\)=1(?![0-9/])', q)
op: search(r'cos\(t\)=√', q) => cos_solve_sqrt(m2, n3, n4)
op: search(r'cos\(t\)=\d+/\d+', q) => cos_solve_frac(m2, n3, n4)
op: search(r'cos\(t\)=\d+\$', q) => cos_solve_int(m2, n3)
```

```record
stage: 10.11
lane: inverse_cos_exact
seed: 9
source: sampler
tool: lean
kind: value
tokens: 275
---
Give $t$ if $0≤t≤π/2$ and $cos(t)=0$.
<|tool|>lean
import Mathlib
open Real
theorem t : {t : ℝ | 0 ≤ t ∧ t ≤ π / 2 ∧ Real.cos t = 0} = {π / 2} := by
  have h1 : Real.cos (π / 2) = 0 := by
    rw [Real.cos_pi_div_two]
  ext t
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h2, h3, h4⟩
    exact Real.injOn_cos ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ (h4.trans h1.symm)
  · rintro rfl
    exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos], h1⟩
<|/tool|>
<|A|>π/2<|/A|><|endoftext|>
```

```record
stage: 10.11
lane: inverse_cos_exact
seed: 132
source: sampler
tool: lean
kind: value
tokens: 289
---
Solve for $t$ if $0≤t≤π/2$ and $cos(t)=√3/2$.
<|tool|>lean
import Mathlib
open Real
theorem t : {t : ℝ | 0 ≤ t ∧ t ≤ π / 2 ∧ Real.cos t = √3 / 2} = {π / 6} := by
  have h1 : Real.cos (π / 6) = √3 / 2 := by
    rw [Real.cos_pi_div_six]
  ext t
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h2, h3, h4⟩
    exact Real.injOn_cos ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ (h4.trans h1.symm)
  · rintro rfl
    exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos], h1⟩
<|/tool|>
<|A|>π/6<|/A|><|endoftext|>
```

```lane
stage: 10.11
lane: inverse_sin_exact
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search(r'sin\(t\)=√', q) => sin_solve_sqrt(m2, n3, n4)
op: search(r'sin\(t\)=\d+/\d+', q) => sin_solve_frac(m2, n3, n4)
op: search(r'sin\(t\)=\d+\$', q) => sin_solve_int(m2, n3)
```

```record
stage: 10.11
lane: inverse_sin_exact
seed: 7
source: sampler
tool: lean
kind: value
tokens: 287
---
Compute $t$ if $0≤t≤π/2$ and $sin(t)=√2/2$.
<|tool|>lean
import Mathlib
open Real
theorem t : {t : ℝ | 0 ≤ t ∧ t ≤ π / 2 ∧ Real.sin t = √2 / 2} = {π / 4} := by
  have h1 : Real.sin (π / 4) = √2 / 2 := by
    rw [Real.sin_pi_div_four]
  ext t
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h2, h3, h4⟩
    exact Real.injOn_sin ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ (h4.trans h1.symm)
  · rintro rfl
    exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos], h1⟩
<|/tool|>
<|A|>π/4<|/A|><|endoftext|>
```

```record
stage: 10.11
lane: inverse_sin_exact
seed: 192
source: sampler
tool: lean
kind: value
tokens: 289
---
Solve for $t$ if $0≤t≤π/2$ and $sin(t)=√3/2$.
<|tool|>lean
import Mathlib
open Real
theorem t : {t : ℝ | 0 ≤ t ∧ t ≤ π / 2 ∧ Real.sin t = √3 / 2} = {π / 3} := by
  have h1 : Real.sin (π / 3) = √3 / 2 := by
    rw [Real.sin_pi_div_three]
  ext t
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h2, h3, h4⟩
    exact Real.injOn_sin ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ (h4.trans h1.symm)
  · rintro rfl
    exact ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos], h1⟩
<|/tool|>
<|A|>π/3<|/A|><|endoftext|>
```

```lane
stage: 10.11
lane: law_cosines_radian
tool: lean
kind: value
type: expr
hole-type: ℝ
op: law_cosines_sq_m(n1, n2, m4)
```

```record
stage: 10.11
lane: law_cosines_radian
seed: 19
source: sampler
tool: lean
kind: value
tokens: 162
---
Find $c²$ if $a=5$, $b=5$, $C=π/3$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 5) (h2 : dist A C = 5) (h3 : ∠ A C B = π / 3) : dist A B ^ 2 = 25 := by
  have h4 := EuclideanGeometry.law_cos A C B
  rw [h1, h2, h3, Real.cos_pi_div_three] at h4
  rw [sq]
  linarith
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

```record
stage: 10.11
lane: law_cosines_radian
seed: 20
source: sampler
tool: lean
kind: value
tokens: 163
---
Obtain $c²$ if $a=6$, $b=8$, $C=π/3$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 6) (h2 : dist A C = 8) (h3 : ∠ A C B = π / 3) : dist A B ^ 2 = 52 := by
  have h4 := EuclideanGeometry.law_cos A C B
  rw [h1, h2, h3, Real.cos_pi_div_three] at h4
  rw [sq]
  linarith
<|/tool|>
<|A|>52<|/A|><|endoftext|>
```

```lane
stage: 10.11
lane: law_sines_radian
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[1] == n[2]
op: law_sines(n1, m3, m4)
```

```record
stage: 10.11
lane: law_sines_radian
seed: 10
source: sampler
tool: lean
kind: value
tokens: 232
---
Calculate $b$ if $a=6$, $A=π/6$, $B=π/3$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 6) (h2 : ∠ B A C = π / 6) (h3 : ∠ A B C = π / 3) : dist A C = 6 * √3 := by
  have h4 := EuclideanGeometry.law_sin A B C
  rw [h3, h1, EuclideanGeometry.angle_comm C A B, h2, dist_comm C A, Real.sin_pi_div_three, Real.sin_pi_div_six] at h4
  have h5 : √3 * √3 = 3 := Real.mul_self_sqrt (by norm_num)
  nlinarith [h5, Real.sqrt_nonneg 3]
<|/tool|>
<|A|>6√3<|/A|><|endoftext|>
```

```record
stage: 10.11
lane: law_sines_radian
seed: 122
source: sampler
tool: lean
kind: value
tokens: 233
---
Recover $b$ if $a=6$, $A=π/6$, $B=π/3$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 6) (h2 : ∠ B A C = π / 6) (h3 : ∠ A B C = π / 3) : dist A C = 6 * √3 := by
  have h4 := EuclideanGeometry.law_sin A B C
  rw [h3, h1, EuclideanGeometry.angle_comm C A B, h2, dist_comm C A, Real.sin_pi_div_three, Real.sin_pi_div_six] at h4
  have h5 : √3 * √3 = 3 := Real.mul_self_sqrt (by norm_num)
  nlinarith [h5, Real.sqrt_nonneg 3]
<|/tool|>
<|A|>6√3<|/A|><|endoftext|>
```

## 6. Contract check

Each op line reads the numbers in question order. Where a lane has more than
one template, the op line's `search(...)` picks the form (degrees or π, a
fraction or a surd); the proof shape is a function of the op.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | 10.8 draws arcs that sum to 360° or more, which no tangent-secant or two-secant figure has (the two arcs are disjoint): 358°+356° and 270°+90° in `external_angle_from_arcs` (20/53) and `two_secants_external_angle` (20/55); far arcs 270° and 358° from `recover_far_arc` (27/56) and `recover_near_arc` (9/47); `near_equal_arcs` draws only 358°+356° (47/47). The record lanes drop them (`degenerate:`), the op refuses them. The sibling draws arcs with sum < 360°. | census seeds 1-400; the op refuses the sum ≥ 360° | blocks for `near_equal_arcs`, not for the record lanes |
| B-2 | 10.8 `semicircle_difference` answers 50° on 47/47 draws (far 180°, near 80°); `near_equal_arcs` answers 1° on 47/47. Fold into `external_angle_from_arcs`. | census seeds 1-400 | blocks |
| B-3 | Single-label verdict lanes: 10.8 `validate_external_angle` (53/53), `reject_external_angle` (42/42); 10.9 `validate_point_on_circle` (47/47), `tangent_line_check` (47/47), `reject_no_intersection` (53/53). The sibling draws both labels under one template. 10.8 `validate_external_angle` also draws arcs 358°+356° (13) and 3π/2+π/2 (8), and `reject_external_angle` 358°+356° (9) and 270°+90° (6): no figure (B-1). | census seeds 1-400 | blocks |
| B-4 | 10.9 `diameter_endpoints` asks the endpoints of the x-axis diameter after it states the radius: the answer is `(−r,0), (r,0)`, a copy of the given number. | census seeds 1-400 | blocks |
| B-5 | 10.9 `validate_point_on_circle` writes the point `(800,600)` on 17/47 draws: with the thousands separator of STYLE §3 this reads as the one number 800,600. The sibling writes `(800, 600)`. | census seeds 1-400 | blocks |
| B-6 | 10.9 `reject_no_intersection` says "line y=r+1 is outside" (the answer) and never says where the center is. | census seeds 1-400 | blocks |
| B-7 | 10.10 `reject_degree_angle_in_radian_formula` (21/21), `reject_mixed_degree_radian_law` (28/28) and 10.11 `reject_deg_in_trig` (57/57) answer a unit-gate label. The label is a DSL convention (a degree number may not enter a radian formula), not a mathematical claim: in a Lean statement a degree is the factor `π / 180`, so the converted value is what the record lanes state. | census seeds 1-400 | blocks |
| B-8 | Instance-level copies in record lanes, dropped by `degenerate:`: 10.11 `law_sines_radian` a=8, A=B=π/4 answers b=8 (the given a) on 24/61 draws (seed 5); 10.10 `inverse_cos_exact_angle` `cos(t)=1` (5/27) and 10.11 `inverse_cos_exact` (11/59) answer 0, the lower end of the stated interval; 10.10 `inverse_sin_exact_angle` `sin(t)=0` answers 0 (8/20, seed 18). Each predicate drops exactly the draws whose answer is written in the question except the interval-end draws below. Kept on purpose: 10.11 `inverse_cos_exact` `cos(t)=0` on `0≤t≤π/2` and `inverse_sin_exact` `sin(t)=1` answer π/2, the upper end of the interval (15/59, 15/52). The answer needs the inverse value and is not a trivial instance, as 26.1 in CLAUDE.md. Also kept: 10.8 `external_angle_from_arcs` (arcs π and π/3, angle π/3, 10/33, seed 2), `recover_near_arc` (angle 60°, far 180°, near 60°, 10/38, seed 18) and `two_secants_external_angle` (arcs 180° and 60°, angle 60°, 6/35, seed 36): the half-difference of the arcs still has to be computed. After the drop 10.11 `law_sines_radian` has 2 answers (modal 62%), and 10.10 `mixed_degree_radian_sum` and `law_of_sines_radian` draw few instances (3-4 answers). The sibling draws more instances. | census seeds 1-400; the leak scan in the gate file | does not block |
| B-9 | Query-bank grammar: "What is possible y values." (10.9 seed 16), "What is $w$ in rad/min for …" (10.10 seed 16), "Recover membership." (10.9 seed 11). | the seeds named | does not block |

## 9. Conventions

- Degrees in a statement are the factor `π / 180` (`30 * π / 180`), never a separate unit; a degree answer is `?1 * π / 180` and the hole is the number of degrees.
- The circle of 10.9 is at the origin because the question writes `x²+y²=r²`.
- The trig value ops write `Real.pi`, not `π`: 10.10 `exact_cos_ratio_recovery` and 10.11 `cos_exact_ratio` draw the angle 0 next to multiples of π, and with `π` the `open Real` line would differ between records of one lane (L48, STYLE §5.1). The other ops of this file keep `π` and `open Real` on every record of their lanes.

## 10. Open questions for the maintainer

- None beyond the gate file.

## 11. Not verified

- `lint_records.py` on this file: see the gate file EVIDENCE N5 (W-G10).
- Review-only rules of STYLE §10: the faithfulness column of §2 is a reading, not a check.
