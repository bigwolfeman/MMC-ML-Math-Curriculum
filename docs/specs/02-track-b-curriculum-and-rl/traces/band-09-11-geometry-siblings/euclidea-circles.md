# Trace family: geometry.euclidea_circles (Euclidea siblings, band 10)

Status: migrated to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, W-SIB); the `lint_records.py` result is in §11.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Design: [GEOMETRY-VARIANTS-1](../GEOMETRY-VARIANTS-1.md) families G1, G2, G3, G10, G11, G12. Author: SIB-GEO. Date: 2026-09-26.

Op lanes: migrated

The six lanes are Lean op lanes (Spec 03 T-604, W-GEO; figure and verdict ops
of `ops/lean_geometry.py`). For seeds 1-400 they write the template lanes'
records, except that 10.18 writes a negative vector element bare, `!₂[-6, 0]`
(lean-recipes.md §4 F-7). The verdict ops (`VERDICTS` in `ops/lean_geometry.py`) state the decided proposition and its negation (`¬`, or `≠`/`∉`), so no refutation is written beside `t` (T-405 L-2).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. These six substages are new sibling stages (new material, not
repairs of a defective old stage). Five state one circle configuration as
hypotheses and a length as the conclusion, and the proof applies one named
Mathlib theorem plus arithmetic. 10.18 is a verdict lane: it states the angle
`∠ACB` of three lattice points as `= π / 2` or `≠ π / 2` and proves it from the
inner product.

## 1. Substages covered

| id | name | generator | beside_of | how it differs from the others |
|---|---|---|---|---|
| 10.14 | tangent length from an external point (G1) | `tangent_length_power_10_14` (`TangentLengthPowerGenerator`) | none (new; placed after 10.5) | tangency as `Sphere.IsTangentAt`, power of a point |
| 10.15 | chord from its distance to the centre (G2) | `chord_midpoint_distance_10_15` (`ChordMidpointDistanceGenerator`) | none (new; placed after 10.13) | Apollonius at the centre |
| 10.16 | Thales: third side on a diameter (G3) | `thales_diameter_10_16` (`ThalesDiameterGenerator`) | none (new; placed after 10.1) | Apollonius at the point on the circle |
| 10.17 | incircle tangent length s − a (G10) | `incircle_tangent_length_10_17` (`IncircleTangentLengthGenerator`) | none (new; placed after 10.6) | three equal-tangent facts and three segment splits |
| 10.18 | right angle at C (G12) | `right_angle_dot_product_10_18` (`RightAngleDotProductGenerator`) | none (new; placed after 10.1) | verdict: `∠ACB = π / 2` iff `CA·CB = 0` |
| 10.19 | intersecting chords, faithful (G11) | `intersecting_chords_faithful_10_19` (`IntersectingChordsGenerator`) | none (new; placed beside 10.4) | `Cospherical` and two straight angles, `PA·PB = PC·PD` |

The module registers no other generators. Each substage has one lane.

```coverage
module: geometry/euclidea_circles.py
stage | lane | tool | status | note
10.14 | tangent_length_from_point | lean | record |
10.15 | chord_from_center_distance | lean | record |
10.16 | thales_third_side | lean | record |
10.17 | incircle_vertex_tangent | lean | record |
10.18 | right_angle_at_c | lean | record |
10.19 | chord_segment_product | lean | record |
```

## 2. Tool

`lean` (bands 9-30, STYLE.md §6.1). Every lane states the question's own
configuration with Mathlib objects (`Sphere.IsTangentAt`, `midpoint`, `Wbtw`),
not an arithmetic shadow.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2` (working tree on `37151f2`).

```text
stage 10.14  generator tangent_length_power_10_14  class olympiad_data.generators.geometry.euclidea_circles.TangentLengthPowerGenerator

===== seed 1  tokens 182  answer '70'
$PT$ is tangent at $T$ to the circle with centre $O$ and radius $24$. If $OP=74$, how long is $PT$?
<|S|>
<|0|> given: circle(O,r=24), OP=74, tangent(PT,T)
<|1|> goal: PT
<|2|> use: tangent_radius_power
<|3|> fact: OT⊥PT, OT=r
<|4|> $PT^2=OP^2−OT^2$
<|5|> $PT^2=74^2−24^2$
<|6|> $PT^2=5,476−576$
<|7|> $PT^2=4,900$
<|8|> $PT=√4,900$
<|9|> $PT=70$
<|/S|>
<|A|>
70
<|/A|>

===== seed 2  tokens 188  answer '36'
From a point $P$ outside a circle with centre $O$ and radius $15$, $OP=39$. The tangent from $P$ touches the circle at $T$. Find $PT$.
<|S|>
<|0|> given: circle(O,r=15), OP=39, tangent(PT,T)
<|1|> goal: PT
<|2|> use: tangent_radius_power
<|3|> fact: OT⊥PT, OT=r
<|4|> $PT^2=OP^2−OT^2$
<|5|> $PT^2=39^2−15^2$
<|6|> $PT^2=1,521−225$
<|7|> $PT^2=1,296$
<|8|> $PT=√1,296$
<|9|> $PT=36$
<|/S|>
<|A|>
36
<|/A|>

stage 10.15  generator chord_midpoint_distance_10_15  class olympiad_data.generators.geometry.euclidea_circles.ChordMidpointDistanceGenerator

===== seed 1  tokens 215  answer '140'
In a circle of radius $74$ centred at $O$, the chord $AB$ has midpoint $M$ with $OM=24$. How long is $AB$?
<|S|>
<|0|> given: circle(O,r=74), chord(AB), midpoint(M,AB), OM=24
<|1|> goal: AB
<|2|> use: chord_midpoint_perpendicular
<|3|> fact: OM⊥AB, OA=r, AB=2AM
<|4|> $AM^2=OA^2−OM^2$
<|5|> $AM^2=74^2−24^2$
<|6|> $AM^2=5,476−576$
<|7|> $AM^2=4,900$
<|8|> $AM=√4,900$
<|9|> $AM=70$
<|0|> $AB=2×70$
<|1|> $AB=140$
<|/S|>
<|A|>
140
<|/A|>

===== seed 2  tokens 210  answer '72'
Chord $AB$ of a circle with centre $O$ and radius $39$ has midpoint $M$, and $OM=15$. Find $AB$.
<|S|>
<|0|> given: circle(O,r=39), chord(AB), midpoint(M,AB), OM=15
<|1|> goal: AB
<|2|> use: chord_midpoint_perpendicular
<|3|> fact: OM⊥AB, OA=r, AB=2AM
<|4|> $AM^2=OA^2−OM^2$
<|5|> $AM^2=39^2−15^2$
<|6|> $AM^2=1,521−225$
<|7|> $AM^2=1,296$
<|8|> $AM=√1,296$
<|9|> $AM=36$
<|0|> $AB=2×36$
<|1|> $AB=72$
<|/S|>
<|A|>
72
<|/A|>

stage 10.16  generator thales_diameter_10_16  class olympiad_data.generators.geometry.euclidea_circles.ThalesDiameterGenerator

===== seed 1  tokens 175  answer '70'
A circle has diameter $AB=74$. A point $C$ on the circle satisfies $CA=24$. How long is $CB$?
<|S|>
<|0|> given: diameter(AB)=74, C∈circle(AB), CA=24
<|1|> goal: CB
<|2|> use: thales_right_angle
<|3|> fact: ∠ACB=90°
<|4|> $CB^2=AB^2−CA^2$
<|5|> $CB^2=74^2−24^2$
<|6|> $CB^2=5,476−576$
<|7|> $CB^2=4,900$
<|8|> $CB=√4,900$
<|9|> $CB=70$
<|/S|>
<|A|>
70
<|/A|>

===== seed 2  tokens 177  answer '36'
$AB=39$ is a diameter of a circle, and $C$ is a point of the circle with $CA=15$. Find $CB$.
<|S|>
<|0|> given: diameter(AB)=39, C∈circle(AB), CA=15
<|1|> goal: CB
<|2|> use: thales_right_angle
<|3|> fact: ∠ACB=90°
<|4|> $CB^2=AB^2−CA^2$
<|5|> $CB^2=39^2−15^2$
<|6|> $CB^2=1,521−225$
<|7|> $CB^2=1,296$
<|8|> $CB=√1,296$
<|9|> $CB=36$
<|/S|>
<|A|>
36
<|/A|>

stage 10.17  generator incircle_tangent_length_10_17  class olympiad_data.generators.geometry.euclidea_circles.IncircleTangentLengthGenerator

===== seed 1  tokens 250  answer '12'
$△ABC$ has sides $BC=13$, $CA=13$ and $AB=24$. The inscribed circle touches $BC$ at $D$, $CA$ at $E$ and $AB$ at $F$. How long is $AF$?
<|S|>
<|0|> given: incircle(△ABC), touch(D∈BC,E∈CA,F∈AB), BC=13, CA=13, AB=24
<|1|> goal: AF
<|2|> use: incircle_equal_tangents
<|3|> fact: AF=AE=x, BF=BD=y, CD=CE=z
<|4|> $y+z=13$
<|5|> $z+x=13$
<|6|> $x+y=24$
<|7|> $2(x+y+z)=13+13+24$
<|8|> $2(x+y+z)=50$
<|9|> $x+y+z=25$
<|0|> $AF=x=25−13$
<|1|> $AF=12$
<|/S|>
<|A|>
12
<|/A|>

===== seed 2  tokens 248  answer '10'
The incircle of $△ABC$ touches $BC$, $CA$ and $AB$ at $D$, $E$ and $F$. If $BC=50$, $CA=40$ and $AB=30$, find $AF$.
<|S|>
<|0|> given: incircle(△ABC), touch(D∈BC,E∈CA,F∈AB), BC=50, CA=40, AB=30
<|1|> goal: AF
<|2|> use: incircle_equal_tangents
<|3|> fact: AF=AE=x, BF=BD=y, CD=CE=z
<|4|> $y+z=50$
<|5|> $z+x=40$
<|6|> $x+y=30$
<|7|> $2(x+y+z)=50+40+30$
<|8|> $2(x+y+z)=120$
<|9|> $x+y+z=60$
<|0|> $AF=x=60−50$
<|1|> $AF=10$
<|/S|>
<|A|>
10
<|/A|>

stage 10.18  generator right_angle_dot_product_10_18  class olympiad_data.generators.geometry.euclidea_circles.RightAngleDotProductGenerator

===== seed 1  tokens 232  answer 'right angle'
Is $∠ACB$ a right angle for $A=(−6, 0)$, $B=(−5, 7)$ and $C=(−3, 6)$? Decide.
<|S|>
<|0|> given: A=(−6, 0), B=(−5, 7), C=(−3, 6)
<|1|> goal: ∠ACB=90°
<|2|> use: right_angle_dot_product
<|3|> fact: ∠ACB=90°⇔CA·CB=0
<|4|> $CA=(−6−(−3), 0−6)$
<|5|> $CA=(−3, −6)$
<|6|> $CB=(−5−(−3), 7−6)$
<|7|> $CB=(−2, 1)$
<|8|> $CA·CB=(−3)·(−2)+(−6)·1$
<|9|> $CA·CB=6+(−6)$
<|0|> $CA·CB=0$
<|1|> check: 0=0
<|/S|>
<|A|>
right angle
<|/A|>

===== seed 2  tokens 234  answer 'right angle'
Decide whether $C=(3, −6)$ lies on the circle with diameter $AB$, where $A=(−6, −6)$ and $B=(3, −3)$, that is, whether $∠ACB$ is right.
<|S|>
<|0|> given: A=(−6, −6), B=(3, −3), C=(3, −6)
<|1|> goal: ∠ACB=90°
<|2|> use: right_angle_dot_product
<|3|> fact: ∠ACB=90°⇔CA·CB=0
<|4|> $CA=(−6−3, −6−(−6))$
<|5|> $CA=(−9, 0)$
<|6|> $CB=(3−3, −3−(−6))$
<|7|> $CB=(0, 3)$
<|8|> $CA·CB=(−9)·0+0·3$
<|9|> $CA·CB=0+0$
<|0|> $CA·CB=0$
<|1|> check: 0=0
<|/S|>
<|A|>
right angle
<|/A|>

stage 10.19  generator intersecting_chords_faithful_10_19  class olympiad_data.generators.geometry.euclidea_circles.IntersectingChordsGenerator

===== seed 1  tokens 150  answer '45'
Chords $AB$ and $CD$ of a circle meet at $P$. If $PA=18$, $PB=10$ and $PC=4$, find $PD$.
<|S|>
<|0|> given: chords_intersect(AB,CD,P), PA=18, PB=10, PC=4
<|1|> goal: PD
<|2|> use: intersecting_chords_product
<|3|> fact: PA·PB=PC·PD
<|4|> $18·10=4·PD$
<|5|> $180=4·PD$
<|6|> $PD=180/4$
<|7|> $PD=45$
<|/S|>
<|A|>
45
<|/A|>

===== seed 2  tokens 145  answer '18'
Chords $AB$ and $CD$ of a circle meet at $P$. If $PA=3$, $PB=12$ and $PC=2$, find $PD$.
<|S|>
<|0|> given: chords_intersect(AB,CD,P), PA=3, PB=12, PC=2
<|1|> goal: PD
<|2|> use: intersecting_chords_product
<|3|> fact: PA·PB=PC·PD
<|4|> $3·12=2·PD$
<|5|> $36=2·PD$
<|6|> $PD=36/2$
<|7|> $PD=18$
<|/S|>
<|A|>
18
<|/A|>
```

The DSL trace grammar is the stage 9-11 one (`traces/geometry.py`): `given:`,
`goal:`, `use:`, `fact:`, then one `$…$` equation per transformation. The
checker `traces/geometry_euclidea.py` reads the `given:` line, solves the
configuration itself, and fails the trace when any numeric part of a line
whose left side it knows is wrong, or when the last line is not the answer.

## 4. Instance and IR

- 10.14: `r`, `OP` given; `PT := √(OP² − r²)`; `(r, PT, OP)` a Pythagorean triple with hypotenuse ≤ 250, legs in either order. `answer_type` int.
- 10.15: `r`, `OM` given; `AB := 2√(r² − OM²)`; same pool. int.
- 10.16: `AB`, `CA` given; `CB := √(AB² − CA²)`; same pool. int.
- 10.18: `A, B ∈ [−8, 8]²`; 50/50 a lattice `C ∈ [−10, 10]²` with `CA·CB = 0` (on the circle with diameter `AB`) or a lattice `C` with `CA·CB ≠ 0`; `C ∉ {A, B}`. `answer_type` label (`right angle`, `not a right angle`).
- 10.19: `(PA, PB, PC) ∈ [1, 20]³` with `PC | PA·PB`; `PD := PA·PB/PC`; triples where `PD` equals a given are dropped. The sampler draws `PD` uniformly from its 148 values, then a triple with that `PD`: a uniform draw over triples put 5.3% of the draws on `PD = 2`. int.
- 10.17: `BC`, `CA`, `AB` given; `AF := (CA + AB − BC)/2`; ordered Heronian triangles with sides ≤ 50 (integer sides, integer area), without the orderings whose answer equals a given side. int.

Heronian, because the uniqueness proof places the triangle in the plane; with
integer area every coordinate of the incircle configuration is rational
(GEOMETRY-VARIANTS-1 §9). The `u` below does not need that: it works with
`y = √(AB² − x²)` symbolically, so it would also serve non-Heronian sides.

## 5. Tool records

Measured over seeds 1-400 at difficulty 1.0 (make_record.py on every seed):
10.14 records 209-228 tokens, 10.15 201-220, 10.16 200-218, 10.17 478-496;
10.18 172-201 and 10.19 229-242 (seeds 1-80).
Each lane shows seed 1 and its largest record; 10.18 also shows a `not a right angle` draw.

**10.14** (G1). The circle is an unnamed binder `s`: the question names its
centre `O`, the statement reads it as `s.center` (GEOMETRY-VARIANTS-1 §9, a
STYLE item for S22). `u` places the circle at `(0, r)` through the origin and
`P` at `(PT, 0)`.

```lane
stage: 10.14
lane: tangent_length_from_point
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^Point', q) => tangent_length(n2, n1)
op: tangent_length(n1, n2)
```

```record
stage: 10.14
lane: tangent_length_from_point
seed: 1
source: sampler
tool: lean
kind: value
tokens: 206
---
$PT$ is tangent at $T$ to the circle with centre $O$ and radius $24$. If $OP=74$, how long is $PT$?
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T : EuclideanSpace ℝ (Fin 2)) (h1 : s.radius = 24) (h2 : dist P s.center = 74) (h3 : s.IsTangentAt T line[ℝ, P, T]) : dist P T = 70 := by
  have h4 := h3.power_eq_dist_sq
  rw [EuclideanGeometry.Sphere.power, h1, h2] at h4
  nlinarith [dist_nonneg (x := P) (y := T)]
<|/tool|>
<|A|>70<|/A|><|endoftext|>
```

```record
stage: 10.14
lane: tangent_length_from_point
seed: 197
source: sampler
tool: lean
kind: value
tokens: 219
---
A circle has centre $O$ and radius $120$. Point $P$ satisfies $OP=218$, and $PT$ is tangent to the circle at $T$. Compute the tangent length $PT$.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T : EuclideanSpace ℝ (Fin 2)) (h1 : s.radius = 120) (h2 : dist P s.center = 218) (h3 : s.IsTangentAt T line[ℝ, P, T]) : dist P T = 182 := by
  have h4 := h3.power_eq_dist_sq
  rw [EuclideanGeometry.Sphere.power, h1, h2] at h4
  nlinarith [dist_nonneg (x := P) (y := T)]
<|/tool|>
<|A|>182<|/A|><|endoftext|>
```

**10.15** (G2). `u` puts the chord at height `OM` symmetric about the y-axis.

```lane
stage: 10.15
lane: chord_from_center_distance
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^The midpoint', q) => chord_from_center_distance(n2, n1)
op: chord_from_center_distance(n1, n2)
```

```record
stage: 10.15
lane: chord_from_center_distance
seed: 1
source: sampler
tool: lean
kind: value
tokens: 206
---
In a circle of radius $74$ centred at $O$, the chord $AB$ has midpoint $M$ with $OM=24$. How long is $AB$?
<|tool|>lean
import Mathlib
theorem t (O A B : EuclideanSpace ℝ (Fin 2)) (h1 : dist O A = 74) (h2 : dist O B = 74) (h3 : dist O (midpoint ℝ A B) = 24) : dist A B = 140 := by
  have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq O A B
  rw [h1, h2, h3] at h4
  nlinarith [dist_nonneg (x := A) (y := B)]
<|/tool|>
<|A|>140<|/A|><|endoftext|>
```

```record
stage: 10.15
lane: chord_from_center_distance
seed: 197
source: sampler
tool: lean
kind: value
tokens: 211
---
A circle has centre $O$ and radius $218$. The midpoint $M$ of its chord $AB$ satisfies $OM=120$. Compute the chord length $AB$.
<|tool|>lean
import Mathlib
theorem t (O A B : EuclideanSpace ℝ (Fin 2)) (h1 : dist O A = 218) (h2 : dist O B = 218) (h3 : dist O (midpoint ℝ A B) = 120) : dist A B = 364 := by
  have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq O A B
  rw [h1, h2, h3] at h4
  nlinarith [dist_nonneg (x := A) (y := B)]
<|/tool|>
<|A|>364<|/A|><|endoftext|>
```

**10.16** (G3). "C on the circle with diameter AB" is `dist C (midpoint ℝ A B) = dist A B / 2`; the `2` is a lane constant. `u` places `C` by the projection of `CA` on the diameter.

```lane
stage: 10.16
lane: thales_third_side
tool: lean
kind: value
type: int
hole-type: ℝ
op: thales_third_side(n1, n2)
```

```record
stage: 10.16
lane: thales_third_side
seed: 1
source: sampler
tool: lean
kind: value
tokens: 200
---
A circle has diameter $AB=74$. A point $C$ on the circle satisfies $CA=24$. How long is $CB$?
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = 74) (h2 : dist C (midpoint ℝ A B) = dist A B / 2) (h3 : dist C A = 24) : dist C B = 70 := by
  have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq C A B
  rw [h2, h1, h3] at h4
  nlinarith [dist_nonneg (x := C) (y := B)]
<|/tool|>
<|A|>70<|/A|><|endoftext|>
```

```record
stage: 10.16
lane: thales_third_side
seed: 37
source: sampler
tool: lean
kind: value
tokens: 208
---
$AB=238$ is a diameter of a circle, and $C$ is a point of the circle with $CA=112$. Find $CB$.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = 238) (h2 : dist C (midpoint ℝ A B) = dist A B / 2) (h3 : dist C A = 112) : dist C B = 210 := by
  have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq C A B
  rw [h2, h1, h3] at h4
  nlinarith [dist_nonneg (x := C) (y := B)]
<|/tool|>
<|A|>210<|/A|><|endoftext|>
```

**10.17** (G10). The record applies the equal-tangents theorem once per pair of touch points and adds the three segment splits. `u` builds the triangle with `B = 0`, `C = (BC, 0)`, `A = (x, y)`, `y = √(AB² − x²)` obtained as a real with `y² = AB² − x²`, the incentre `((BC + AB − CA)/2, BC·y/(BC + CA + AB))` and the three touch points, and proves every distance and every tangency by `nlinarith [y² = …]`.

```lane
stage: 10.17
lane: incircle_vertex_tangent
tool: lean
kind: value
type: int
hole-type: ℝ
op: incircle_tangent_length(n1, n2, n3)
```

```record
stage: 10.17
lane: incircle_vertex_tangent
seed: 1
source: sampler
tool: lean
kind: value
tokens: 486
---
$△ABC$ has sides $BC=13$, $CA=13$ and $AB=24$. The inscribed circle touches $BC$ at $D$, $CA$ at $E$ and $AB$ at $F$. How long is $AF$?
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : Wbtw ℝ B D C) (h2 : Wbtw ℝ C E A) (h3 : Wbtw ℝ A F B) (h4 : s.IsTangentAt D line[ℝ, B, C]) (h5 : s.IsTangentAt E line[ℝ, C, A]) (h6 : s.IsTangentAt F line[ℝ, A, B]) (h7 : dist B C = 13) (h8 : dist C A = 13) (h9 : dist A B = 24) : dist A F = 12 := by
  have h10 := h5.dist_eq_of_mem_of_mem h6 (right_mem_affineSpan_pair ℝ C A) (left_mem_affineSpan_pair ℝ A B)
  have h11 := h4.dist_eq_of_mem_of_mem h6 (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ A B)
  have h12 := h4.dist_eq_of_mem_of_mem h5 (right_mem_affineSpan_pair ℝ B C) (left_mem_affineSpan_pair ℝ C A)
  linarith [h1.dist_add_dist, h2.dist_add_dist, h3.dist_add_dist, dist_comm D C, dist_comm E A, dist_comm F B]
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```record
stage: 10.17
lane: incircle_vertex_tangent
seed: 372
source: sampler
tool: lean
kind: value
tokens: 486
---
$△ABC$ has sides $BC=12$, $CA=39$ and $AB=45$. The inscribed circle touches $BC$ at $D$, $CA$ at $E$ and $AB$ at $F$. How long is $AF$?
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : Wbtw ℝ B D C) (h2 : Wbtw ℝ C E A) (h3 : Wbtw ℝ A F B) (h4 : s.IsTangentAt D line[ℝ, B, C]) (h5 : s.IsTangentAt E line[ℝ, C, A]) (h6 : s.IsTangentAt F line[ℝ, A, B]) (h7 : dist B C = 12) (h8 : dist C A = 39) (h9 : dist A B = 45) : dist A F = 36 := by
  have h10 := h5.dist_eq_of_mem_of_mem h6 (right_mem_affineSpan_pair ℝ C A) (left_mem_affineSpan_pair ℝ A B)
  have h11 := h4.dist_eq_of_mem_of_mem h6 (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ A B)
  have h12 := h4.dist_eq_of_mem_of_mem h5 (right_mem_affineSpan_pair ℝ B C) (left_mem_affineSpan_pair ℝ C A)
  linarith [h1.dist_add_dist, h2.dist_add_dist, h3.dist_add_dist, dist_comm D C, dist_comm E A, dist_comm F B]
<|/tool|>
<|A|>36<|/A|><|endoftext|>
```

**10.18** (G12). The two labels have two statement texts; both proofs rewrite the angle to the inner product and let `norm_num` evaluate it. `≠` needs `Ne` in the rewrite (GEOMETRY-VARIANTS-1 §9).

```lane
stage: 10.18
lane: right_angle_at_c
tool: lean
kind: verdict
type: not a right angle => label
type: right angle => label
op: search('on the', q) => right_angle_verdict(n3, n4, n5, n6, n1, n2)
op: right_angle_verdict(n1, n2, n3, n4, n5, n6)
```

```record
stage: 10.18
lane: right_angle_at_c
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 171
---
Is $∠ACB$ a right angle for $A=(−6, 0)$, $B=(−5, 7)$ and $C=(−3, 6)$? Decide.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ∠ (!₂[-6, 0] : EuclideanSpace ℝ (Fin 2)) !₂[-3, 6] !₂[-5, 7] = π / 2 := by
  rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
  norm_num [PiLp.inner_apply, Fin.sum_univ_two]
<|/tool|>
<|A|>right angle<|/A|><|endoftext|>
```

```record
stage: 10.18
lane: right_angle_at_c
seed: 5
source: sampler
tool: lean
kind: verdict
tokens: 177
---
$A=(3, 8)$, $B=(−8, 6)$ and $C=(−3, 10)$. Decide whether $∠ACB$ is a right angle.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ∠ (!₂[3, 8] : EuclideanSpace ℝ (Fin 2)) !₂[-3, 10] !₂[-8, 6] ≠ π / 2 := by
  rw [EuclideanGeometry.angle, Ne, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
  norm_num [PiLp.inner_apply, Fin.sum_univ_two]
<|/tool|>
<|A|>not a right angle<|/A|><|endoftext|>
```

```record
stage: 10.18
lane: right_angle_at_c
seed: 36
source: sampler
tool: lean
kind: verdict
tokens: 189
---
Decide whether $C=(−10, 6)$ lies on the circle with diameter $AB$, where $A=(−7, −8)$ and $B=(1, −6)$, that is, whether $∠ACB$ is right.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ∠ (!₂[-7, -8] : EuclideanSpace ℝ (Fin 2)) !₂[-10, 6] !₂[1, -6] ≠ π / 2 := by
  rw [EuclideanGeometry.angle, Ne, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
  norm_num [PiLp.inner_apply, Fin.sum_univ_two]
<|/tool|>
<|A|>not a right angle<|/A|><|endoftext|>
```

**10.19** (G11). The statement is the faithful one for 10.4's question: the four points are `Cospherical` and `P` lies between `A, B` and between `C, D` (`∠ A P B = π`, `∠ C P D = π`). `u` places the chords on the two axes, `A = (−PA, 0)`, `B = (PB, 0)`, `C = (0, −PC)`, `D = (0, PD)`, with the centre `((PB − PA)/2, (PD − PC)/2)`.

```lane
stage: 10.19
lane: chord_segment_product
tool: lean
kind: value
type: int
hole-type: ℝ
op: intersecting_chords(n1, n2, n3)
```

```record
stage: 10.19
lane: chord_segment_product
seed: 1
source: sampler
tool: lean
kind: value
tokens: 227
---
Chords $AB$ and $CD$ of a circle meet at $P$. If $PA=18$, $PB=10$ and $PC=4$, find $PD$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : ∠ A P B = π) (h3 : ∠ C P D = π) (h4 : dist A P = 18) (h5 : dist B P = 10) (h6 : dist C P = 4) : dist D P = 45 := by
  have h7 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi h1 h2 h3
  rw [h4, h5, h6] at h7
  linarith
<|/tool|>
<|A|>45<|/A|><|endoftext|>
```

```record
stage: 10.19
lane: chord_segment_product
seed: 37
source: sampler
tool: lean
kind: value
tokens: 232
---
In a circle the chords $AB$ and $CD$ intersect at $P$. Given $PA=18$, $PB=20$ and $PC=12$, how long is $PD$?
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : ∠ A P B = π) (h3 : ∠ C P D = π) (h4 : dist A P = 18) (h5 : dist B P = 20) (h6 : dist C P = 12) : dist D P = 30 := by
  have h7 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi h1 h2 h3
  rw [h4, h5, h6] at h7
  linarith
<|/tool|>
<|A|>30<|/A|><|endoftext|>
```

## 6. Contract check

- One question template shape per lane with 3-4 wordings (`spin_question`), every wording stating the same givens; the trace and the Lean statement are functions of the numbers only. Measured: 1 trace shape per question template in every lane (seeds 1-400, numbers masked).
- The answer is not in the question: 0 of 400 draws per lane state the answer as a number (label stripped). 10.17 drops the orderings where `s − BC` equals a side (GEOMETRY-VARIANTS-1 §4.1 asked to design it out).
- 10.18 draws both labels under every wording (the 50/50 draw is independent of the wording), so the label is computed, not copied. Its `check:` line compares the computed dot product with 0.
- No hidden choice: the root taken is the positive one (a length), the only one.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

None: these are new stages, not siblings of a defective lane.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|

## 9. Conventions

- An unnamed circle is the binder `s : EuclideanGeometry.Sphere …` (as GEOMETRY-VARIANTS-1 §9 proposed; for STYLE v2.2).

## 10. Open questions for the maintainer

None.

## 11. Not verified

**v2.2 migration (W-SIB, 2026-09-27).** `lint_records.py --jobs 2` with the other files of W-SIB's set (seven sibling files and band-09-geometry/beside-claims.md), STYLE v2.2 linter, Lean on the 3070: this file lean 13/13 pass, and every L86 probe passes. Hand fixes: 10.14 and 10.15 get a bind line for the template that states the distance before the radius ("Point $P$ is at distance …", "The midpoint $M$ … lies at distance …"); without it the L86 probe of seed 6 stated a false configuration. Not verified: Lean on every admitted draw (L86 checks one per outcome, bind line and template). The older lint notes below refer to the v2.1 file and are kept as history.

Linted 2026-09-26 with the STYLE v2.1 linter (the `lint_records.py` of HEAD `d231276`; the working-tree linter is S22's v2.2 draft), all three Euclidea files in one run, `--jobs 2`, Lean on the 3070:

```text
SUMMARY PASS (v2 rules): admissible records 32 (32 pass, 0 fail; python 0/0, lean 32/32), beside design exemplars (NOT admissible) 0/0, controls 0/0, violations 0
```

This file: lean 13/13 pass (8 value records with their `u`, 3 verdict records of 10.18 with the `refute:` theorems, 2 records of 10.19). Not verified: the STYLE v2.2 migration of this file (S22 owns it); the tool_records emitter on these lanes; kernel time under a loaded 3070.
