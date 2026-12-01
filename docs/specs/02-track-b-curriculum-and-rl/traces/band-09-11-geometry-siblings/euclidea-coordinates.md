# Trace family: geometry.euclidea_coordinates (Euclidea siblings, band 11)

Status: migrated to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, W-SIB); the `lint_records.py` result is in §11.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Design: [GEOMETRY-VARIANTS-1](../GEOMETRY-VARIANTS-1.md) families G4, G4r, G6, G6v, G7, G7r, G8, G9. Author: SIB-GEO. Date: 2026-09-26.

Op lanes: migrated

The eight lanes are Lean op lanes (Spec 03 T-604, W-GEO; figure and verdict
ops of `ops/lean_geometry.py`). For seeds 1-400 they write the template
lanes' records, except that a negative vector element stands bare, `!₂[-4, 1]`
and not `!₂[(-4), 1]` (lean-recipes.md §4 F-7; kernel-checked on the 3070).
The verdict ops (`VERDICTS` in `ops/lean_geometry.py`) state the decided proposition and its negation (`¬`, or `≠`/`∉`), so no refutation is written beside `t` (T-405 L-2).

These five substages are new sibling stages (new material). Four of them state
a closed fact about lattice points (`perpBisector` membership, equal distances,
an `IsLeast` value) proved by arithmetic on coordinates; 11.23 states a
parallelogram as hypotheses and applies the parallelogram law.

## 1. Substages covered

| id | name | generator | beside_of | lanes |
|---|---|---|---|---|
| 11.20 | circumcentre and circumradius (G7, G7r) | `circumcentre_lattice_11_20` (`CircumcentreGenerator`) | none (new) | `circumcentre_point`, `circumradius` |
| 11.21 | perpendicular bisector (G6, G6v) | `perpendicular_bisector_11_21` (`PerpendicularBisectorGenerator`) | none (new; placed after 11.4) | `bisector_axis_point`, `bisector_membership` |
| 11.22 | reflection in a line (G9) | `reflection_in_line_11_22` (`ReflectionInLineGenerator`) | none (new; placed after 11.6) | `reflect_point_in_line` |
| 11.23 | parallelogram law (G4, G4r) | `parallelogram_law_11_23` (`ParallelogramLawGenerator`) | none (new; placed after 11.9) | `parallelogram_other_diagonal`, `rhombus_side` |
| 11.24 | Heron's shortest path (G8) | `heron_shortest_path_11_24` (`HeronShortestPathGenerator`) | none (new) | `shortest_path_via_axis` |

Every lane has its own question templates, so each lane is its own template group.

```coverage
module: geometry/euclidea_coordinates.py
stage | lane | tool | status | note
11.20 | circumcentre_point | lean | record |
11.20 | circumradius | lean | record |
11.21 | bisector_axis_point | lean | record |
11.21 | bisector_membership | lean | record |
11.22 | reflect_point_in_line | lean | record |
11.23 | parallelogram_other_diagonal | lean | record |
11.23 | rhombus_side | lean | record |
11.24 | shortest_path_via_axis | lean | record | over 512: 556-627 tokens over seeds 1-400; the witness needs two √ constants and the bound needs the reflected point and one dist_triangle; a Wbtw witness form measured 694-764, so no shorter faithful form was found
```

## 2. Tool

`lean` (bands 9-30, STYLE.md §6.1). The statements use Mathlib's objects:
`AffineSubspace.perpBisector` (11.21, 11.22), `dist` in `EuclideanSpace ℝ (Fin 2)` (11.20), `IsLeast` (11.24), and a parallelogram as `B -ᵥ A = C -ᵥ D` (11.23).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds …` (working tree on `37151f2`).

```text
stage 11.20  generator circumcentre_lattice_11_20  class olympiad_data.generators.geometry.euclidea_coordinates.CircumcentreGenerator

===== seed 1  tokens 389  answer '(−2, −5)'
A circle passes through $A=(2, −3)$, $B=(2, −7)$ and $C=(−4, −1)$. Compute its centre $O$.
<|S|>
<|0|> given: A=(2, −3), B=(2, −7), C=(−4, −1)
<|1|> goal: O=(x, y)
<|2|> use: circumcenter_perpendicular_bisectors
<|3|> fact: OA=OB=OC, OP^2=OQ^2⇔2(Q−P)·O=|Q|^2−|P|^2
<|4|> $2(2−2)x+2(−7−(−3))y=2^2+(−7)^2−2^2−(−3)^2$
<|5|> $0x−8y=40$
<|6|> $2(−4−2)x+2(−1−(−7))y=(−4)^2+(−1)^2−2^2−(−7)^2$
<|7|> $−12x+12y=−36$
<|8|> $Δ=0·12−(−8)·(−12)$
<|9|> $Δ=−96$
<|0|> $x=(40·12−(−8)·(−36))/(−96)$
<|1|> $x=192/(−96)$
<|2|> $x=−2$
<|3|> $y=(0·(−36)−40·(−12))/(−96)$
<|4|> $y=480/(−96)$
<|5|> $y=−5$
<|6|> $O=(−2, −5)$
<|/S|>
<|A|>
(−2, −5)
<|/A|>

===== seed 5  tokens 447  answer '2√29'
Find the radius of the circle through $A=(−4, 1)$, $B=(16, 1)$ and $C=(2, 15)$.
<|S|>
<|0|> given: A=(−4, 1), B=(16, 1), C=(2, 15)
<|1|> goal: R
<|2|> use: circumcenter_perpendicular_bisectors
<|3|> fact: OA=OB=OC, OP^2=OQ^2⇔2(Q−P)·O=|Q|^2−|P|^2
<|4|> $2(16−(−4))x+2(1−1)y=16^2+1^2−(−4)^2−1^2$
<|5|> $40x+0y=240$
<|6|> $2(2−16)x+2(15−1)y=2^2+15^2−16^2−1^2$
<|7|> $−28x+28y=−28$
<|8|> $Δ=40·28−0·(−28)$
<|9|> $Δ=1,120$
<|0|> $x=(240·28−0·(−28))/1,120$
<|1|> $x=6,720/1,120$
<|2|> $x=6$
<|3|> $y=(40·(−28)−240·(−28))/1,120$
<|4|> $y=5,600/1,120$
<|5|> $y=5$
<|6|> $R^2=(−4−6)^2+(1−5)^2$
<|7|> $R^2=100+16$
<|8|> $R^2=116$
<|9|> $R=√116$
<|0|> $R=2√29$
<|/S|>
<|A|>
2√29
<|/A|>

stage 11.21  generator perpendicular_bisector_11_21  class olympiad_data.generators.geometry.euclidea_coordinates.PerpendicularBisectorGenerator

===== seed 1  tokens 217  answer '93/20'
The point $P=(x, 0)$ on the $x$-axis is equidistant from $A=(9, −7)$ and $B=(−1, −6)$. Find $x$.
<|S|>
<|0|> given: A=(9, −7), B=(−1, −6), P=(x, 0)
<|1|> goal: x
<|2|> use: perpendicular_bisector_locus
<|3|> fact: P∈⊥AB⇔PA^2=PB^2
<|4|> $(x−9)^2+(−7)^2=(x−(−1))^2+(−6)^2$
<|5|> $x^2−18x+130=x^2+2x+37$
<|6|> $−18x+130=2x+37$
<|7|> $−20x=−93$
<|8|> $x=93/20$
<|/S|>
<|A|>
93/20
<|/A|>

===== seed 5  tokens 242  answer 'not on perpendicular bisector'
Decide whether the point $P=(−10, 1)$ lies on the perpendicular bisector of $AB$, where $A=(−8, −4)$ and $B=(−6, 2)$.
<|S|>
<|0|> given: A=(−8, −4), B=(−6, 2), P=(−10, 1)
<|1|> goal: P∈⊥AB
<|2|> use: perpendicular_bisector_locus
<|3|> fact: P∈⊥AB⇔PA^2=PB^2
<|4|> $PA^2=(−10−(−8))^2+(1−(−4))^2$
<|5|> $PA^2=4+25$
<|6|> $PA^2=29$
<|7|> $PB^2=(−10−(−6))^2+(1−2)^2$
<|8|> $PB^2=16+1$
<|9|> $PB^2=17$
<|0|> check: 29≠17
<|/S|>
<|A|>
not on perpendicular bisector
<|/A|>

stage 11.22  generator reflection_in_line_11_22  class olympiad_data.generators.geometry.euclidea_coordinates.ReflectionInLineGenerator

===== seed 1  tokens 286  answer '(9, −13)'
Find the mirror image $P'$ of the point $P=(−5, 1)$ in the line $AB$, where $A=(4, −4)$ and $B=(6, −2)$.
<|S|>
<|0|> given: P=(−5, 1), A=(4, −4), B=(6, −2)
<|1|> goal: P'
<|2|> use: reflection_perpendicular_bisector
<|3|> fact: AB⊥PP', H=A+t(B−A), t=(P−A)·(B−A)/|B−A|^2, P'=2H−P
<|4|> $B−A=(2, 2)$
<|5|> $P−A=(−9, 5)$
<|6|> $t=((−9)·2+5·2)/(2^2+2^2)$
<|7|> $t=−8/8$
<|8|> $t=−1$
<|9|> $H=(4+(−1)·2, −4+(−1)·2)$
<|0|> $H=(2, −6)$
<|1|> $P'=(2·2−(−5), 2·(−6)−1)$
<|2|> $P'=(9, −13)$
<|/S|>
<|A|>
(9, −13)
<|/A|>

===== seed 5  tokens 309  answer '(31/5, 2/5)'
The line through $A=(−1, 0)$ and $B=(8, 3)$ is a mirror. Compute the reflection $P'$ of $P=(5, 4)$.
<|S|>
<|0|> given: P=(5, 4), A=(−1, 0), B=(8, 3)
<|1|> goal: P'
<|2|> use: reflection_perpendicular_bisector
<|3|> fact: AB⊥PP', H=A+t(B−A), t=(P−A)·(B−A)/|B−A|^2, P'=2H−P
<|4|> $B−A=(9, 3)$
<|5|> $P−A=(6, 4)$
<|6|> $t=(6·9+4·3)/(9^2+3^2)$
<|7|> $t=66/90$
<|8|> $t=11/15$
<|9|> $H=(−1+(11/15)·9, 0+(11/15)·3)$
<|0|> $H=(28/5, 11/5)$
<|1|> $P'=(2·(28/5)−5, 2·(11/5)−4)$
<|2|> $P'=(31/5, 2/5)$
<|/S|>
<|A|>
(31/5, 2/5)
<|/A|>

stage 11.23  generator parallelogram_law_11_23  class olympiad_data.generators.geometry.euclidea_coordinates.ParallelogramLawGenerator

===== seed 1  tokens 211  answer '√643'
In parallelogram $ABCD$, $AB=11$, $BC=15$ and $AC=7$. Compute the other diagonal $BD$.
<|S|>
<|0|> given: parallelogram(ABCD), AB=11, BC=15, AC=7
<|1|> goal: BD
<|2|> use: parallelogram_law
<|3|> fact: AC^2+BD^2=2(AB^2+BC^2)
<|4|> $7^2+BD^2=2(11^2+15^2)$
<|5|> $49+BD^2=2(121+225)$
<|6|> $49+BD^2=692$
<|7|> $BD^2=692−49$
<|8|> $BD^2=643$
<|9|> $BD=√643$
<|0|> $BD=√643$
<|/S|>
<|A|>
√643
<|/A|>

===== seed 5  tokens 180  answer '6√5'
In rhombus $ABCD$, $AC=24$ and $BD=12$. How long is the side $AB$?
<|S|>
<|0|> given: rhombus(ABCD), AC=24, BD=12
<|1|> goal: AB
<|2|> use: parallelogram_law
<|3|> fact: AC^2+BD^2=2(AB^2+BC^2), AB=BC
<|4|> $24^2+12^2=4AB^2$
<|5|> $576+144=4AB^2$
<|6|> $720=4AB^2$
<|7|> $AB^2=180$
<|8|> $AB=√180$
<|9|> $AB=6√5$
<|/S|>
<|A|>
6√5
<|/A|>

stage 11.24  generator heron_shortest_path_11_24  class olympiad_data.generators.geometry.euclidea_coordinates.HeronShortestPathGenerator

===== seed 1  tokens 259  answer '26'
For $P=(−5, 9)$ and $Q=(5, 15)$, compute the minimum of $PX+XQ$ over all points $X$ of the $x$-axis.
<|S|>
<|0|> given: P=(−5, 9), Q=(5, 15), X∈x-axis
<|1|> goal: min(PX+XQ)
<|2|> use: reflection_shortest_path
<|3|> fact: Q'=(5, −15), XQ=XQ', PX+XQ'≥PQ'
<|4|> $PQ'^2=(5−(−5))^2+(−15−9)^2$
<|5|> $PQ'^2=100+576$
<|6|> $PQ'^2=676$
<|7|> $PQ'=√676$
<|8|> $PQ'=26$
<|9|> $X=(−5+(5−(−5))·9/24, 0)$
<|0|> $X=(−5/4, 0)$
<|1|> $min=PQ'=26$
<|/S|>
<|A|>
26
<|/A|>

===== seed 5  tokens 269  answer '82'
For $P=(6, 12)$ and $Q=(−74, 6)$, compute the minimum of $PX+XQ$ over all points $X$ of the $x$-axis.
<|S|>
<|0|> given: P=(6, 12), Q=(−74, 6), X∈x-axis
<|1|> goal: min(PX+XQ)
<|2|> use: reflection_shortest_path
<|3|> fact: Q'=(−74, −6), XQ=XQ', PX+XQ'≥PQ'
<|4|> $PQ'^2=(−74−6)^2+(−6−12)^2$
<|5|> $PQ'^2=6,400+324$
<|6|> $PQ'^2=6,724$
<|7|> $PQ'=√6,724$
<|8|> $PQ'=82$
<|9|> $X=(6+(−74−6)·12/18, 0)$
<|0|> $X=(−142/3, 0)$
<|1|> $min=PQ'=82$
<|/S|>
<|A|>
82
<|/A|>
```

A trace writes each coefficient (`0x`, `1x`) and each signed operand in
parentheses (`3−(−2)`), so the lines of one lane have one structure whatever
the signs. The checker `traces/geometry_euclidea.py` recomputes the answer from
the `given:` line and substitutes the known quantities (`x`, `y`, `Δ`, `t`,
`H`, `PQ'`, `X`, ...) into every equation line.

## 4. Instance and IR

- 11.20: a centre `O ∈ [−6, 6]²`, a squared radius `m ∈ [5, 170]` that is a sum of two squares, and three distinct lattice points of the circle (three distinct points of a circle are never collinear). `circumcentre_point` answers the tuple `O`; `circumradius` answers `√m` in simplest form; an integer radius equal to a stated coordinate is redrawn.
- 11.21: `A, B ∈ [−9, 9]²`. `bisector_axis_point`: `x = (|B|² − |A|²)/(2(x_B − x_A))`, `x_B ≠ x_A`, redrawn when `x` is a stated number (the `0` of `P = (x, 0)` included). `bisector_membership`: 50/50 a lattice point of the bisector or a point moved one unit off it.
- 11.22: a line through `A ∈ [−5, 5]²` with one of 14 directions (horizontal and vertical included), `B = A + k·d`, `P ∈ [−6, 6]²` off the line; `P′ = 2H − P`.
- 11.23: `parallelogram_other_diagonal`: `AB, BC ∈ [2, 15]`, `AC` strictly between `|AB − BC|` and `AB + BC`, `BD² = 2AB² + 2BC² − AC²`; rectangles (`BD = AC`) and an integer `BD` equal to a side are redrawn. `rhombus_side`: `AC = 2p`, `BD = 2q`, `p ≠ q ∈ [1, 15]`, `AB = √(p² + q²)`.
- 11.24: a Pythagorean triple with hypotenuse ≤ 100 gives the horizontal gap and `y_P + y_Q`; `P, Q` above the axis; the answer (the hypotenuse) is redrawn when it is a stated coordinate.

## 5. Tool records

Measured over seeds 1-400 at difficulty 1.0 (make_record.py on every seed):
11.20 `circumcentre_point` 201-226 tokens, `circumradius` 193-287; 11.21
`bisector_axis_point` 170-197, `bisector_membership` 171-187; 11.22 303-363;
11.23 `parallelogram_other_diagonal` 336-363, `rhombus_side` 335-354; 11.24
556-627 (over the 512 soft cap, see §10). Each lane shows its first seed and
its largest record; `bisector_membership` also shows an `on perpendicular bisector` draw (seed 7).

**11.20** (G7, G7r). `circumcentre_point` states the centre as two equal-distance facts; `circumradius` states `∃ O` at distance `?1` from all three points, with the centre as the witness (computed slots, STYLE.md §8.4.4: Cramer's rule on the three points); each distance goal becomes `?1 * ?1 = <squared distance>` by `Real.sqrt_eq_iff_mul_self_eq_of_pos`, and `norm_num` with `mul_mul_mul_comm` closes it for every radius shape (`k√m`, `√m`, an integer) with one proof text (v2.2, W-SIB; v2.1 added a `√(k²m) = k√m` line only when `k > 1`, a second proof text). The centre's `u` subtracts the squared-distance equations (two linear equations). The radius `u` solves the centre from the three squared distances (Cramer), rewrites `v1²` with it, and takes the nonnegative root.

```lane
stage: 11.20
lane: circumcentre_point
tool: lean
kind: value
type: tuple
hole-type: ℝ ; ℝ
op: circumcentre(n1, n2, n3, n4, n5, n6)
```

```record
stage: 11.20
lane: circumcentre_point
seed: 1
source: sampler
tool: lean
kind: value
tokens: 203
---
A circle passes through $A=(2, −3)$, $B=(2, −7)$ and $C=(−4, −1)$. Compute its centre $O$.
<|tool|>lean
import Mathlib
theorem t : dist !₂[-2, -5] !₂[(2 : ℝ), -3] = dist (!₂[-2, -5] : EuclideanSpace ℝ (Fin 2)) !₂[2, -7] ∧ dist !₂[-2, -5] !₂[(2 : ℝ), -7] = dist (!₂[-2, -5] : EuclideanSpace ℝ (Fin 2)) !₂[-4, -1] := by
  norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
<|/tool|>
<|A|>(−2, −5)<|/A|><|endoftext|>
```

```record
stage: 11.20
lane: circumcentre_point
seed: 118
source: sampler
tool: lean
kind: value
tokens: 215
---
A circle passes through $A=(−5, −5)$, $B=(−11, 13)$ and $C=(−15, 5)$. Compute its centre $O$.
<|tool|>lean
import Mathlib
theorem t : dist !₂[-5, 5] !₂[(-5 : ℝ), -5] = dist (!₂[-5, 5] : EuclideanSpace ℝ (Fin 2)) !₂[-11, 13] ∧ dist !₂[-5, 5] !₂[(-11 : ℝ), 13] = dist (!₂[-5, 5] : EuclideanSpace ℝ (Fin 2)) !₂[-15, 5] := by
  norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
<|/tool|>
<|A|>(−5, 5)<|/A|><|endoftext|>
```

```lane
stage: 11.20
lane: circumradius
tool: lean
kind: value
type: expr
hole-type: ℝ
op: circumradius(n1, n2, n3, n4, n5, n6)
```

```record
stage: 11.20
lane: circumradius
seed: 5
source: sampler
tool: lean
kind: value
tokens: 229
---
Find the radius of the circle through $A=(−4, 1)$, $B=(16, 1)$ and $C=(2, 15)$.
<|tool|>lean
import Mathlib
theorem t : ∃ O : EuclideanSpace ℝ (Fin 2), dist O !₂[-4, 1] = 2 * √29 ∧ dist O !₂[16, 1] = 2 * √29 ∧ dist O !₂[2, 15] = 2 * √29 := by
  refine ⟨!₂[6, 5], ?_, ?_, ?_⟩ <;> rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by positivity)] <;> norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs, mul_mul_mul_comm]
<|/tool|>
<|A|>2√29<|/A|><|endoftext|>
```

```record
stage: 11.20
lane: circumradius
seed: 288
source: sampler
tool: lean
kind: value
tokens: 237
---
Find the circumradius $R$ of the triangle with vertices $A=(16, 13)$, $B=(−2, 15)$ and $C=(−4, −3)$.
<|tool|>lean
import Mathlib
theorem t : ∃ O : EuclideanSpace ℝ (Fin 2), dist O !₂[16, 13] = 2 * √41 ∧ dist O !₂[-2, 15] = 2 * √41 ∧ dist O !₂[-4, -3] = 2 * √41 := by
  refine ⟨!₂[6, 5], ?_, ?_, ?_⟩ <;> rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by positivity)] <;> norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs, mul_mul_mul_comm]
<|/tool|>
<|A|>2√41<|/A|><|endoftext|>
```

**11.21** (G6, G6v). `AffineSubspace.perpBisector` is the statement object in both lanes.

```lane
stage: 11.21
lane: bisector_axis_point
tool: lean
kind: value
type: rational
hole-type: ℝ
op: search('on the', q) => bisector_axis_point(n2, n3, n4, n5)
op: bisector_axis_point(n1, n2, n3, n4)
```

```record
stage: 11.21
lane: bisector_axis_point
seed: 1
source: sampler
tool: lean
kind: value
tokens: 180
---
The point $P=(x, 0)$ on the $x$-axis is equidistant from $A=(9, −7)$ and $B=(−1, −6)$. Find $x$.
<|tool|>lean
import Mathlib
theorem t : !₂[93 / 20, 0] ∈ AffineSubspace.perpBisector (!₂[9, -7] : EuclideanSpace ℝ (Fin 2)) !₂[-1, -6] := by
  rw [AffineSubspace.mem_perpBisector_iff_dist_eq]
  norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
<|/tool|>
<|A|>93/20<|/A|><|endoftext|>
```

```record
stage: 11.21
lane: bisector_axis_point
seed: 303
source: sampler
tool: lean
kind: value
tokens: 188
---
The perpendicular bisector of $AB$, where $A=(−2, −3)$ and $B=(−7, 9)$, meets the $x$-axis at $P=(x, 0)$. Compute $x$.
<|tool|>lean
import Mathlib
theorem t : !₂[-117 / 10, 0] ∈ AffineSubspace.perpBisector (!₂[-2, -3] : EuclideanSpace ℝ (Fin 2)) !₂[-7, 9] := by
  rw [AffineSubspace.mem_perpBisector_iff_dist_eq]
  norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
<|/tool|>
<|A|>−117/10<|/A|><|endoftext|>
```

```lane
stage: 11.21
lane: bisector_membership
tool: lean
kind: verdict
type: not on perpendicular bisector => label
type: on perpendicular bisector => label
op: search('^[$]A', q) => perp_bisector_verdict(n1, n2, n3, n4, n5, n6)
op: perp_bisector_verdict(n3, n4, n5, n6, n1, n2)
```

```record
stage: 11.21
lane: bisector_membership
seed: 5
source: sampler
tool: lean
kind: verdict
tokens: 195
---
Decide whether the point $P=(−10, 1)$ lies on the perpendicular bisector of $AB$, where $A=(−8, −4)$ and $B=(−6, 2)$.
<|tool|>lean
import Mathlib
theorem t : !₂[-10, 1] ∉ AffineSubspace.perpBisector (!₂[-8, -4] : EuclideanSpace ℝ (Fin 2)) !₂[-6, 2] := by
  rw [AffineSubspace.mem_perpBisector_iff_dist_eq, EuclideanSpace.dist_eq, EuclideanSpace.dist_eq, Real.sqrt_inj (by positivity) (by positivity)]
  norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]
<|/tool|>
<|A|>not on perpendicular bisector<|/A|><|endoftext|>
```

```record
stage: 11.21
lane: bisector_membership
seed: 7
source: sampler
tool: lean
kind: verdict
tokens: 192
---
$A=(−7, −2)$, $B=(−7, 8)$ and $P=(−8, 3)$. Decide whether $P$ lies on the perpendicular bisector of $AB$.
<|tool|>lean
import Mathlib
theorem t : !₂[-8, 3] ∈ AffineSubspace.perpBisector (!₂[-7, -2] : EuclideanSpace ℝ (Fin 2)) !₂[-7, 8] := by
  rw [AffineSubspace.mem_perpBisector_iff_dist_eq, EuclideanSpace.dist_eq, EuclideanSpace.dist_eq, Real.sqrt_inj (by positivity) (by positivity)]
  norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]
<|/tool|>
<|A|>on perpendicular bisector<|/A|><|endoftext|>
```

```record
stage: 11.21
lane: bisector_membership
seed: 99
source: sampler
tool: lean
kind: verdict
tokens: 195
---
$A=(−5, −7)$, $B=(−1, 3)$ and $P=(−13, 3)$. Decide whether $P$ lies on the perpendicular bisector of $AB$.
<|tool|>lean
import Mathlib
theorem t : !₂[-13, 3] ∉ AffineSubspace.perpBisector (!₂[-5, -7] : EuclideanSpace ℝ (Fin 2)) !₂[-1, 3] := by
  rw [AffineSubspace.mem_perpBisector_iff_dist_eq, EuclideanSpace.dist_eq, EuclideanSpace.dist_eq, Real.sqrt_inj (by positivity) (by positivity)]
  norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]
<|/tool|>
<|A|>not on perpendicular bisector<|/A|><|endoftext|>
```

**11.22** (G9). `P′` is the reflection when `A` and `B` both lie on the perpendicular bisector of `PP′` and `P′ ≠ P`. The `u` separates `P′` from `P` by `s = (P′ − P)·n` with `n` the normal of `AB` (§6).

```lane
stage: 11.22
lane: reflect_point_in_line
tool: lean
kind: value
type: tuple
hole-type: ℝ ; ℝ
op: search('^The line', q) => reflect_point_in_line(n5, n6, n1, n2, n3, n4)
op: reflect_point_in_line(n1, n2, n3, n4, n5, n6)
```

```record
stage: 11.22
lane: reflect_point_in_line
seed: 1
source: sampler
tool: lean
kind: value
tokens: 308
---
Find the mirror image $P'$ of the point $P=(−5, 1)$ in the line $AB$, where $A=(4, −4)$ and $B=(6, −2)$.
<|tool|>lean
import Mathlib
theorem t : !₂[4, -4] ∈ AffineSubspace.perpBisector (!₂[-5, 1] : EuclideanSpace ℝ (Fin 2)) !₂[9, -13] ∧ !₂[6, -2] ∈ AffineSubspace.perpBisector (!₂[-5, 1] : EuclideanSpace ℝ (Fin 2)) !₂[9, -13] ∧ (!₂[9, -13] : EuclideanSpace ℝ (Fin 2)) ≠ !₂[-5, 1] := by
  simp only [AffineSubspace.mem_perpBisector_iff_dist_eq]
  refine ⟨by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs], by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs], by norm_num⟩
<|/tool|>
<|A|>(9, −13)<|/A|><|endoftext|>
```

```record
stage: 11.22
lane: reflect_point_in_line
seed: 228
source: sampler
tool: lean
kind: value
tokens: 354
---
Find the mirror image $P'$ of the point $P=(−3, −3)$ in the line $AB$, where $A=(5, −2)$ and $B=(14, 10)$.
<|tool|>lean
import Mathlib
theorem t : !₂[5, -2] ∈ AffineSubspace.perpBisector (!₂[-3, -3] : EuclideanSpace ℝ (Fin 2)) !₂[157 / 25, -249 / 25] ∧ !₂[14, 10] ∈ AffineSubspace.perpBisector (!₂[-3, -3] : EuclideanSpace ℝ (Fin 2)) !₂[157 / 25, -249 / 25] ∧ (!₂[157 / 25, -249 / 25] : EuclideanSpace ℝ (Fin 2)) ≠ !₂[-3, -3] := by
  simp only [AffineSubspace.mem_perpBisector_iff_dist_eq]
  refine ⟨by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs], by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs], by norm_num⟩
<|/tool|>
<|A|>(157/25, −249/25)<|/A|><|endoftext|>
```

**11.23** (G4, G4r). The parallelogram is `B -ᵥ A = C -ᵥ D`; the record applies `parallelogram_law_with_norm` to `C − B` and `B − A` and rewrites the four norms as distances. The `nlinarith` hints name the radicand `m` of the answer `k√m`, a computed slot (the square-free part of `2(AB² + BC²) − AC²`, or of `(AC² + BD²)/4` for `rhombus_side`; `m = 1` for an integer answer), so one proof text serves every answer shape (v2.2, W-SIB). `u` builds the parallelogram with `A = (AB, 0)`, `B = 0` and `C` placed by the projection of `BC` on `BA`.

```lane
stage: 11.23
lane: parallelogram_other_diagonal
tool: lean
kind: value
type: expr
hole-type: ℝ
op: parallelogram_other_diagonal(n1, n2, n3)
```

```record
stage: 11.23
lane: parallelogram_other_diagonal
seed: 1
source: sampler
tool: lean
kind: value
tokens: 344
---
In parallelogram $ABCD$, $AB=11$, $BC=15$ and $AC=7$. Compute the other diagonal $BD$.
<|tool|>lean
import Mathlib
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : B -ᵥ A = C -ᵥ D) (h2 : dist A B = 11) (h3 : dist B C = 15) (h4 : dist A C = 7) : dist B D = √643 := by
  rw [vsub_eq_sub, vsub_eq_sub] at h1
  have h5 := parallelogram_law_with_norm ℝ (C - B) (B - A)
  rw [sub_add_sub_cancel, show C - B - (B - A) = -(B - D) by rw [h1]; abel, norm_neg, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, dist_comm C B, dist_comm B A, dist_comm C A, h2, h3, h4] at h5
  nlinarith [dist_nonneg (x := B) (y := D), Real.sq_sqrt (show (0 : ℝ) ≤ 643 by norm_num), Real.sqrt_nonneg 643]
<|/tool|>
<|A|>√643<|/A|><|endoftext|>
```

```record
stage: 11.23
lane: parallelogram_other_diagonal
seed: 370
source: sampler
tool: lean
kind: value
tokens: 354
---
The sides of parallelogram $ABCD$ are $AB=12$ and $BC=15$, and its diagonal $AC$ is $13$. How long is $BD$?
<|tool|>lean
import Mathlib
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : B -ᵥ A = C -ᵥ D) (h2 : dist A B = 12) (h3 : dist B C = 15) (h4 : dist A C = 13) : dist B D = √569 := by
  rw [vsub_eq_sub, vsub_eq_sub] at h1
  have h5 := parallelogram_law_with_norm ℝ (C - B) (B - A)
  rw [sub_add_sub_cancel, show C - B - (B - A) = -(B - D) by rw [h1]; abel, norm_neg, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, dist_comm C B, dist_comm B A, dist_comm C A, h2, h3, h4] at h5
  nlinarith [dist_nonneg (x := B) (y := D), Real.sq_sqrt (show (0 : ℝ) ≤ 569 by norm_num), Real.sqrt_nonneg 569]
<|/tool|>
<|A|>√569<|/A|><|endoftext|>
```

```lane
stage: 11.23
lane: rhombus_side
tool: lean
kind: value
type: expr
hole-type: ℝ
op: rhombus_side(n1, n2)
```

```record
stage: 11.23
lane: rhombus_side
seed: 5
source: sampler
tool: lean
kind: value
tokens: 340
---
In rhombus $ABCD$, $AC=24$ and $BD=12$. How long is the side $AB$?
<|tool|>lean
import Mathlib
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : B -ᵥ A = C -ᵥ D) (h2 : dist A B = dist B C) (h3 : dist A C = 24) (h4 : dist B D = 12) : dist A B = 6 * √5 := by
  rw [vsub_eq_sub, vsub_eq_sub] at h1
  have h5 := parallelogram_law_with_norm ℝ (C - B) (B - A)
  rw [sub_add_sub_cancel, show C - B - (B - A) = -(B - D) by rw [h1]; abel, norm_neg, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, dist_comm C B, dist_comm B A, dist_comm C A, ← h2, h3, h4] at h5
  nlinarith [dist_nonneg (x := A) (y := B), Real.sq_sqrt (show (0 : ℝ) ≤ 5 by norm_num), Real.sqrt_nonneg 5]
<|/tool|>
<|A|>6√5<|/A|><|endoftext|>
```

```record
stage: 11.23
lane: rhombus_side
seed: 202
source: sampler
tool: lean
kind: value
tokens: 345
---
The diagonals of rhombus $ABCD$ are $AC=22$ and $BD=16$. Compute its side $AB$.
<|tool|>lean
import Mathlib
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : B -ᵥ A = C -ᵥ D) (h2 : dist A B = dist B C) (h3 : dist A C = 22) (h4 : dist B D = 16) : dist A B = √185 := by
  rw [vsub_eq_sub, vsub_eq_sub] at h1
  have h5 := parallelogram_law_with_norm ℝ (C - B) (B - A)
  rw [sub_add_sub_cancel, show C - B - (B - A) = -(B - D) by rw [h1]; abel, norm_neg, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, dist_comm C B, dist_comm B A, dist_comm C A, ← h2, h3, h4] at h5
  nlinarith [dist_nonneg (x := A) (y := B), Real.sq_sqrt (show (0 : ℝ) ≤ 185 by norm_num), Real.sqrt_nonneg 185]
<|/tool|>
<|A|>√185<|/A|><|endoftext|>
```

**11.24** (G8). `IsLeast` over the axis points; the witness `X` is where `PQ′` meets the axis, and the bound is one `dist_triangle` through `Q′ = (x_Q, −y_Q)`. The witness `x`, the two squared lengths `PX²`, `XQ²` and their roots are computed slots from `P`, `Q` and the answer (v2.2, W-SIB).

```lane
stage: 11.24
lane: shortest_path_via_axis
tool: lean
kind: value
type: int
hole-type: ℝ
op: shortest_path_via_axis(n1, n2, n3, n4)
```

```record
stage: 11.24
lane: shortest_path_via_axis
seed: 1
source: sampler
tool: lean
kind: value
tokens: 575
---
For $P=(−5, 9)$ and $Q=(5, 15)$, compute the minimum of $PX+XQ$ over all points $X$ of the $x$-axis.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, v = dist (!₂[-5, 9] : EuclideanSpace ℝ (Fin 2)) !₂[x, 0] + dist (!₂[x, 0] : EuclideanSpace ℝ (Fin 2)) !₂[5, 15]} 26 := by
  refine ⟨⟨-5 / 4, ?_⟩, ?_⟩
  · have h1 : √(1521 / 16) = 39 / 4 := by rw [Real.sqrt_eq_iff_mul_self_eq_of_pos] <;> norm_num
    have h2 : √(4225 / 16) = 65 / 4 := by rw [Real.sqrt_eq_iff_mul_self_eq_of_pos] <;> norm_num
    norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, h1, h2]
  · rintro v ⟨x, rfl⟩
    have h1 : dist (!₂[x, 0] : EuclideanSpace ℝ (Fin 2)) !₂[5, 15] = dist (!₂[x, 0] : EuclideanSpace ℝ (Fin 2)) !₂[5, -15] := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
    have h2 : dist (!₂[-5, 9] : EuclideanSpace ℝ (Fin 2)) !₂[5, -15] = 26 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
    linarith [dist_triangle (!₂[-5, 9] : EuclideanSpace ℝ (Fin 2)) !₂[x, 0] !₂[5, -15]]
<|/tool|>
<|A|>26<|/A|><|endoftext|>
```

```record
stage: 11.24
lane: shortest_path_via_axis
seed: 161
source: sampler
tool: lean
kind: value
tokens: 611
---
A path runs from $P=(−4, 36)$ to a point $X$ on the $x$-axis and then to $Q=(−52, 19)$. Find the shortest possible length $PX+XQ$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, v = dist (!₂[-4, 36] : EuclideanSpace ℝ (Fin 2)) !₂[x, 0] + dist (!₂[x, 0] : EuclideanSpace ℝ (Fin 2)) !₂[-52, 19]} 73 := by
  refine ⟨⟨-1948 / 55, ?_⟩, ?_⟩
  · have h1 : √(6906384 / 3025) = 2628 / 55 := by rw [Real.sqrt_eq_iff_mul_self_eq_of_pos] <;> norm_num
    have h2 : √(1923769 / 3025) = 1387 / 55 := by rw [Real.sqrt_eq_iff_mul_self_eq_of_pos] <;> norm_num
    norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, h1, h2]
  · rintro v ⟨x, rfl⟩
    have h1 : dist (!₂[x, 0] : EuclideanSpace ℝ (Fin 2)) !₂[-52, 19] = dist (!₂[x, 0] : EuclideanSpace ℝ (Fin 2)) !₂[-52, -19] := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
    have h2 : dist (!₂[-4, 36] : EuclideanSpace ℝ (Fin 2)) !₂[-52, -19] = 73 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
    linarith [dist_triangle (!₂[-4, 36] : EuclideanSpace ℝ (Fin 2)) !₂[x, 0] !₂[-52, -19]]
<|/tool|>
<|A|>73<|/A|><|endoftext|>
```

## 6. Contract check

- The question fixes the procedure (the circle through three points, the point of the axis with `PA = PB`, the membership decision, the reflection in `AB`, the parallelogram law, the least `PX + XQ` on the axis); the numbers fix the values. Measured over seeds 1-400: one trace structure per question template in every lane (numbers, signs and radical forms masked; the verdict relation of 11.21's `check:` line is the computed answer).
- The answer is not in the question: numeric answers are redrawn when they equal a stated number; tuples never occur as a stated point (measured 0/400 per lane).
- Verdict lane `bisector_membership` draws both labels under every template (`on` and `not on`, near 50/50), so the label is computed, not copied.
- 11.22 keeps horizontal mirror lines. GEOMETRY-VARIANTS-1 §4.2 (c) found that its `u` separated `P` from `P′` by the x-coordinate, which fails there. This `u` separates them by `s = (P′ − P)·n` with `n` the normal of `AB`: `s(s + 2n·(P − A)) = 0` follows from the two equal distances by one `linear_combination`, so one proof text covers every line.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

None: these are new stages.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|

## 9. Conventions

- A tuple hole is written as two holes (`?1`, `?2`) inside `!₂[?1, ?2]`, read from the guess `(a, b)` (`type: tuple`).

## 10. Open questions for the maintainer

1. 11.24's tool record is 556-627 tokens, over the 512 soft cap (GEOMETRY-VARIANTS-1 measured 570 on its two instances). I found no shorter faithful form: the `Wbtw` witness form is 694-764. The DSL trace is 292 tokens at most (seeds 1-400), so the stage can train on the DSL lane with any context. Keep the Lean lane as is, or drop it until the tool context is longer?

## 11. Not verified

**v2.2 migration (W-SIB, 2026-09-27).** `lint_records.py --jobs 2` with the other files of W-SIB's set (seven sibling files and band-09-geometry/beside-claims.md), STYLE v2.2 linter, Lean on the 3070: this file lean 17/17 pass, and every L86 probe passes. Hand fixes: the 11.20 `circumradius`, 11.23 and 11.24 proof constants are computed slots (§5); new bind lines for the question templates that state the points in another order (11.21 `bisector_membership` `$A=…` first, 11.22 "The line through … is a mirror"), which the L86 probes found false; the 11.21 membership proofs compare squared distances (`Real.sqrt_inj`), because `norm_num` left `¬ 1 = √5` open at seed 16. Not verified: `u` and the fill on every admitted draw in Lean (L86 checks one draw per outcome, bind line and question template); kernel time under a loaded 3070. The older lint notes below refer to the v2.1 file and are kept as history.

Linted 2026-09-26 with the STYLE v2.1 linter (the `lint_records.py` of HEAD `d231276`; the working-tree linter is S22's v2.2 draft), all three Euclidea files in one run, `--jobs 2`, Lean on the 3070:

```text
SUMMARY PASS (v2 rules): admissible records 32 (32 pass, 0 fail; python 0/0, lean 32/32), beside design exemplars (NOT admissible) 0/0, controls 0/0, violations 0
```

This file: lean 17/17 pass. The linter warns once: 11.24 has a 627-token record (seed 161), over the 512 soft cap; the coverage row carries the `over 512:` note and §10 asks the maintainer. Not verified: the STYLE v2.2 migration of this file (S22 owns it); the tool_records emitter on these lanes (11.24 uses √ constants computed from the instance, not slots); `u` on every seed (only the records shown here are kernel-checked); kernel time under a loaded 3070.
