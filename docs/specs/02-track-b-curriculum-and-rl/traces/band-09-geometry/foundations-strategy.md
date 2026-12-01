# Trace family: geometry.foundations_strategy

Status: migrated to [STYLE.md](../STYLE.md) v2.1 (2026-09-26, W2B); the `lint_records.py` result is in §11.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Pilot author: Design-06-geometry (2026-09-25). Standardized by: Std-09 (2026-09-26). Migrated to v2 by: G2 (2026-09-26). Migrated to v2.1 by: W2B (2026-09-26, at `f80e82e`). Measured at `451bb92` (working tree), SmolLM2-135M tokenizer. Lean `v4.31.0` with Mathlib on the 3070 through `scripts/trace_design/lean_check.sh`.

Op lanes: migrated

59 lanes are Lean op lanes (Spec 03 T-604, W-GEO). The 43 value lanes use the
figure ops of `ops/lean_geometry.py`: each reads the numbers the question
states and writes the figure's statement, proof and `u`. The 16 verdict lanes
of 9.1-9.7 (coverage `beside`) use its verdict figures. The verdict ops (`VERDICTS` in `ops/lean_geometry.py`) state the decided proposition and its negation (`¬`, or `≠`/`∉`), so no refutation is written beside `t` (T-405 L-2). For every draw of
seeds 1-400 the body, the theorems checked beside `t` and the answer marks
are byte for byte the template lane's, except the 9.4 proofs, which state each
fact on its own `have` line (lean-recipes.md §4 F-3: one `nlinarith` line of
172 SmolLM2 tokens in the value lanes, 164 in the refutation). 9.7
`unit_short_boundary` (coverage `beside`) stays a template lane: the question
writes the short leg as the word "unit", so no question number can give the
figure its leg.

The 9.7 special-right-triangle statements state the right angle and `∠ A B C`,
not the angle at `A` that the angle sum fixes (§9 F-11, W-WARN 2026-10-05):
its hypothesis was never used, and the kernel's `unused variable` warning was
the trained response of every admitted 9.7 special-right row.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file.

**Result.** The module has 66 lanes (seeds 1-400). 43 value lanes have a faithful Lean record: the hypotheses state the configuration (points in the Euclidean plane, angles, distances, betweenness, parallelism, similarity, area), the conclusion states the value, and the proof uses the theorem the DSL trace names (angle sum, exterior angle, pons asinorum, Pythagoras, AA similarity, the intercept theorem, `Orientation.areaForm` for area, `cos`/`sin` of π/4 and π/6). Each of the 43 lanes has a lane block with a real uniqueness proof `u` (§5, §9 F-8). 114 sampler records are kernel-checked with their `u`; the largest is 474 tokens. 17 lanes are `beside`: one verdict or one instance in the old lane, and a corrected sibling whose 34 design exemplars (both polarities of every verdict pair) kernel-check (§6.3). 6 lanes stay `none` (§6.3). There are no controls: `u` replaces them (STYLE.md §5.4).

## 1. Substages covered

The module is `src/olympiad_data/generators/geometry/foundations_strategy.py`. Each substage is one generator class. The generator draws a `problem_type` (the lane) at random, and each lane has exactly one question template (measured over seeds 1-400: the only variation inside a lane is the numbers, the unit `°` or `π`, and the query verb). So the question wording fixes the lane, and the lane fixes the Lean template.

| id | name | generator | lanes | how it differs from the others |
|---|---|---|---:|---|
| 9.1 | triangle angle chase | `angle_chase_triangle_9_1` (`AngleChaseTriangleGenerator`) | 8 | angle sum, exterior angle, right-triangle complement |
| 9.2 | parallel-line angle chase | `parallel_angle_chase_9_2` (`ParallelAngleChaseGenerator`) | 12 | corresponding, alternate, same-side, vertical; parallelism as a signed vector (C-08) |
| 9.3 | isosceles angle chase | `isosceles_angle_chase_9_3` (`IsoscelesAngleChaseGenerator`) | 8 | pons asinorum plus angle sum |
| 9.4 | right-triangle altitude | `right_triangle_altitude_9_4` (`RightTriangleAltitudeGenerator`) | 8 | lengths, not angles; three Pythagoras instances |
| 9.5 | similar-triangle ratio | `similar_triangle_ratio_9_5` (`SimilarTriangleRatioGenerator`) | 8 | explicit-ratio similarity, AA similarity, the intercept theorem, the midline |
| 9.6 | area ratio, common height | `area_ratio_common_height_9_6` (`AreaRatioCommonHeightGenerator`) | 8 | triangle area through `Orientation.areaForm` (C-17) |
| 9.7 | special right triangles | `special_right_triangle_9_7` (`SpecialRightTriangleGenerator`) | 14 | `cos`/`sin` of π/4 and π/6; answers with `√2`, `√3` |

The module registers no other generators, and no substage goes to another family.

Coverage (every lane of the module over seeds 1-400):

```coverage
module: geometry/foundations_strategy.py
stage | lane | tool | status | note
9.1 | remote_from_exterior | lean | record |
9.1 | triangle_sum | lean | record |
9.1 | right_complement | lean | record |
9.1 | exterior_angle | lean | record |
9.1 | near_degenerate_angle | lean | record | two instances only (§8 B-5)
9.1 | validate_triangle_sum | lean | beside | §8 B-1, B-2: one verdict in the old lane; the sibling mixes verdicts under one template, both polarities kernel-checked (∃ / ¬ ∃); the valid polarity is a constructed triangle, over 512: an ∃ over a triangle with irrational coordinates needs the construction lemma in the body (law of sines, two angle evaluations, one vector identity; 866-867 tokens, the shortest faithful form found, §11); the real proof is maintainer ruling P1
9.1 | reject_triangle_sum | lean | beside | §8 B-1, B-2: one verdict in the old lane; same sibling as validate_triangle_sum; the valid polarity is a constructed triangle, over 512: an ∃ over a triangle with irrational coordinates needs the construction lemma in the body (law of sines, two angle evaluations, one vector identity; 866-867 tokens, the shortest faithful form found, §11); the real proof is maintainer ruling P1
9.1 | equiangular_check | lean | none | §8 B-3: one instance, answer `60°` fixed by the theorem; Lean states it (`∠ B A C = 60 * π / 180` from three equal angles checks, NONE-LANES-1 §3), but no sibling can vary the answer
9.2 | alternate_interior | lean | record | claim-echo (§6.4)
9.2 | corresponding | lean | record | claim-echo (§6.4)
9.2 | alternate_exterior | lean | record | claim-echo (§6.4)
9.2 | same_side | lean | record |
9.2 | near_right_same_side | lean | record | four instances only (§8 B-5)
9.2 | vertical_then_corresponding | lean | record | claim-echo (§6.4)
9.2 | same_side_converse | lean | beside | §8 B-1, B-15: one verdict in the old lane; the sibling states the conclusion as `AffineSubspace.Parallel` and its negation, over 512: the oriented-angle proof of the converse has no shorter Mathlib route found (A3 measured 892 tokens for the signed-scalar form)
9.2 | converse_parallel_check | lean | beside | §8 B-1, B-15: one verdict in the old lane; `AffineSubspace.Parallel` sibling, over 512: the oriented-angle proof of the converse has no shorter Mathlib route found
9.2 | reject_parallel_claim | lean | beside | §8 B-1, B-14, B-15: one verdict in the old lane; same sibling as converse_parallel_check, over 512: its positive polarity is the converse proof
9.2 | reject_same_side_sum | lean | beside | §8 B-1, B-14, B-15: one verdict in the old lane; same sibling as same_side_converse, over 512: its positive polarity is the converse proof
9.2 | perpendicular_transversal | lean | none | fold into alternate_interior (§8 B-3): its one instance is a right angle at `l` carried to `m`, which alternate_interior draws with ∠1 = 90° (3 draws in seeds 1-400)
9.2 | construct_parallel_copy | lean | none | §8 B-8: the answer is the label `parallel line` for all draws, not a value or a proposition; nothing to pin
9.3 | apex_from_exterior | lean | record |
9.3 | base_from_vertex | lean | record |
9.3 | base_from_other_base | lean | record | claim-echo (§6.4)
9.3 | vertex_from_base | lean | record |
9.3 | near_flat_vertex | lean | record | two instances only (§8 B-5)
9.3 | validate_isosceles_angles | lean | beside | §8 B-1, B-2, B-16: one verdict in the old lane; the sibling names the vertex of each angle; the valid polarity is a constructed triangle (apex construction, 507 tokens); the real proof is maintainer ruling P1
9.3 | reject_isosceles_angles | lean | beside | §8 B-1, B-16: one verdict in the old lane; same sibling as validate_isosceles_angles; the valid polarity is a constructed triangle (apex construction, 507 tokens); the real proof is maintainer ruling P1
9.3 | equilateral_boundary | lean | none | §8 B-3: one instance, answer `60°` fixed by the theorem; Lean states it (NONE-LANES-1 §3), but no sibling can vary the answer
9.4 | recover_hypotenuse_segment | lean | record | two answers only (§8 B-4)
9.4 | altitude_geometric_mean | lean | record | four answers only (§8 B-4)
9.4 | leg_projection | lean | record | four answers only (§8 B-4)
9.4 | solve_other_leg_projection | lean | record | four answers only (§8 B-4)
9.4 | equal_segment_boundary | lean | record | three answers only (§8 B-4)
9.4 | validate_altitude | lean | beside | §8 B-1, B-2, B-4: one verdict in the old lane; the valid polarity is a rational witness
9.4 | reject_altitude_claim | lean | beside | §8 B-1: one verdict in the old lane; same sibling as validate_altitude
9.4 | near_boundary_projection | lean | none | fold into altitude_geometric_mean (§8 B-3): its one instance, segments 1 and 100, altitude 10, is drawn by altitude_geometric_mean (7 of 53 draws in seeds 1-400)
9.5 | parallel_auxiliary_scale | lean | record |
9.5 | side_scale | lean | record |
9.5 | solve_scale_from_sides | lean | record | the question does not state the direction; the record states the DSL's (§8 B-18)
9.5 | aa_scale | lean | record |
9.5 | recover_reference_side | lean | record |
9.5 | construct_midline_similarity | lean | record |
9.5 | reject_correspondence | lean | beside | §8 B-1, B-17: one verdict in the old lane; the sibling asserts a nondegenerate triangle; the valid polarity proves ¬ Collinear for its witness (448 tokens); the real proof is maintainer ruling P1
9.5 | validate_similarity_ratios | lean | beside | §8 B-1, B-17: the old question states the verdict ("both equal"); the correspondence sibling covers it; the valid polarity as reject_correspondence
9.6 | find_other_area | lean | record |
9.6 | common_height | lean | record |
9.6 | common_base_height_ratio | lean | record |
9.6 | recover_base_ratio | lean | record | the question names no points (§8 B-10)
9.6 | equal_base_boundary | lean | record | three answers only (§8 B-5)
9.6 | total_area_partition | lean | record |
9.6 | validate_common_height | lean | beside | §8 B-1, B-2: the old question states the verdict (equal ratios); the sibling gives the base ratio and both areas
9.6 | reject_height_mismatch | lean | beside | §8 B-1, B-14: one verdict in the old lane; same sibling as validate_common_height
9.7 | fortyfive | lean | record |
9.7 | fortyfive_perimeter | lean | record |
9.7 | fortyfive_leg_from_hypotenuse | lean | record |
9.7 | inverse_scale_triangle | lean | record | "scale" read as the leg (§8 B-9)
9.7 | scale_ratio_table | lean | record |
9.7 | thirty_sixty | lean | record |
9.7 | thirty_sixty_short_from_hypotenuse | lean | record |
9.7 | thirty_sixty_long_from_short | lean | record |
9.7 | thirty_sixty_short_from_long | lean | record |
9.7 | construct_equilateral_altitude | lean | record |
9.7 | validate_special_ratio | lean | beside | §8 B-1, B-7: asks "the ratio" and answers a verdict; the sibling asks whether a hypotenuse claim holds
9.7 | reject_hypotenuse_claim | lean | beside | §8 B-1, B-14: one verdict in the old lane; same sibling as validate_special_ratio
9.7 | reject_non_special_angles | lean | none | §8 B-3: one instance (30°, 45°, 105°) and one answer; a sibling that asks which shortcut applies is a route choice, which belongs to RL
9.7 | unit_short_boundary | lean | beside | §8 B-3: one instance (unit short leg) in the old lane; the sibling draws the short leg
```

Counts: 66 lanes, 43 `record`, 17 `beside`, 6 `none`. Template groups (STYLE.md §6.1, M-9 pending): each lane has its own question template (NONE-LANES-1 §4: 0 templates shared between a `none` or `beside` lane and a `record` lane), so no template group mixes tool and `none` lanes.

## 2. Tool

`lean`. Band 9 is in bands 9-30, where STYLE.md §6.1 fixes Lean. No lane uses Python, and a lane Lean cannot state gets `none` (Spec O-3).

**Faithful** means the hypotheses state the configuration and the conclusion states the value, so the kernel checks a geometric fact. **Arithmetic shadow** means the Lean statement is only the DSL's arithmetic. Every `record` lane in this file is faithful; no shadow is recorded. Two encodings are less direct than the textbook, and both are fixed per lane: parallel lines as a signed vector (C-08) and area as `|o.areaForm (Y -ᵥ X) (Z -ᵥ X)| / 2` (C-17).

How 9.6 was settled (pilot finding, kept). Mathlib has no measure-theoretic triangle area. A grep for `area` in `Geometry/` found `Orientation.areaForm` (`Analysis/InnerProductSpace/TwoDim.lean`), the oriented area of the parallelogram two vectors span. Mathlib's docstring (`TwoDim.lean:24-26`) says it gives that area "morally", and that the construction of oriented area "should pass through `ω`". It is bilinear and alternating, so every common-height and common-base argument is `map_smul` / `map_add` / `areaForm_apply_self`. It costs two binders, because Mathlib has no global `Fact (finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)` instance (measured by the pilot: `#synth` fails). The arithmetic shadow `(990 : ℚ) / (99 / 100) = 1000` is rejected.

The 23 lanes without a sampler record, by group:

- **17 `beside` lanes.** 16 verdict lanes emit one label over seeds 1-400 (table in §6.3), so an old-stage tool guess is a copy (STYLE.md §6.2). Their corrected sibling draws both verdicts under one template (§8 B-1), and each verdict has a faithful Lean statement: an `∃` and its `¬ ∃` (9.1, 9.3, 9.4, 9.5, 9.6), or a `∀` with the conclusion and its negation (9.2, 9.7). `unit_short_boundary` has one instance; its sibling draws the short leg (§8 B-3). v1 said the valid polarity had no witness-free statement; NONE-LANES-1 showed that the construction lemma proves it, and STYLE.md §6.3 now makes these lanes `beside`.
- **6 `none` lanes.** `equiangular_check`, `equilateral_boundary` and `reject_non_special_angles` have one instance whose answer the theorem fixes; `perpendicular_transversal` and `near_boundary_projection` duplicate an instance a covered lane already draws; `construct_parallel_copy` answers a label. No sibling makes their answer vary (§8 B-3, B-8).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2 3 --payload` at difficulty 1.0, one run per substage. The pilot captured these at `48b16f2`; re-run at `451bb92` on 2026-09-26, the output is byte-identical. The printed text ends at `<|/A|>`. The printed counts do not include EOS. `cert_payload` is `None` for every draw.

### 3.1 Stage 9.1

```text
stage 9.1  generator angle_chase_triangle_9_1  class olympiad_data.generators.geometry.foundations_strategy.AngleChaseTriangleGenerator

===== seed 1  tokens 154  answer '87°'
In △ABC, exterior angle at $C$ is $89°$ and one remote interior angle is $2°$. Find the other remote angle.
<|S|>
<|0|> given: exterior_angle(C)=89°, remote_angle(A)=2°
<|1|> goal: remote_angle(B)
<|2|> use: exterior_angle_theorem(ABC)
<|3|> fact: exterior_angle(C)=angle(A)+angle(B)
<|4|> $x+A=exterior(C)$
<|5|> $x+2°=89°$
<|6|> $x=89°−2°$
<|7|> $x=87°$
<|/S|>
<|A|>
87°
<|/A|>
--- cert_payload: None
--- numeric_answer: 87.0  symbolic_answer: '87°'

===== seed 2  tokens 160  answer '69°'
In △ABC, $∠A=90°$ and $∠B=21°$. Give $∠C$.
<|S|>
<|0|> given: angle(A)=90°, angle(B)=21°
<|1|> goal: angle(C)
<|2|> use: triangle_angle_sum(ABC)
<|3|> fact: angle(A)+angle(B)+angle(C)=180°
<|4|> $A+B+C=180°$
<|5|> $90°+21°+C=180°$
<|6|> $C=180°−90°−21°$
<|7|> $C=69°$
<|/S|>
<|A|>
69°
<|/A|>
--- cert_payload: None
--- numeric_answer: 69.0  symbolic_answer: '69°'

===== seed 3  tokens 157  answer '12°'
In right △ABC with $∠C=90°$ and $∠A=78°$, determine $∠B$.
<|S|>
<|0|> given: right_triangle(ABC), angle(C)=90°, angle(A)=78°
<|1|> goal: angle(B)
<|2|> use: triangle_angle_sum(ABC)
<|3|> fact: acute_angles_in_right_triangle_sum_to_90°
<|4|> $A+B=90°$
<|5|> $78°+B=90°$
<|6|> $B=90°−78°$
<|7|> $B=12°$
<|/S|>
<|A|>
12°
<|/A|>
--- cert_payload: None
--- numeric_answer: 12.0  symbolic_answer: '12°'
```

### 3.2 Stage 9.2

```text
stage 9.2  generator parallel_angle_chase_9_2  class olympiad_data.generators.geometry.foundations_strategy.ParallelAngleChaseGenerator

===== seed 1  tokens 125  answer '31°'
Lines $l$ and $m$ are parallel. Alternate interior $∠1=31°$. Determine $∠2$.
<|S|>
<|0|> given: parallel(l,m), alternate_interior(angle1=31°,angle2)
<|1|> goal: angle2
<|2|> use: alternate_interior_angles
<|3|> fact: alternate_interior_angles_are_equal
<|4|> $l∥m⇒∠1=∠2$
<|5|> $∠2=31°$
<|/S|>
<|A|>
31°
<|/A|>
--- cert_payload: None
--- numeric_answer: 31.0  symbolic_answer: '31°'

===== seed 2  tokens 114  answer '120°'
With $l\parallel m$, corresponding $∠1=120°$. Give $∠2$.
<|S|>
<|0|> given: parallel(l,m), corresponding(angle1=120°,angle2)
<|1|> goal: angle2
<|2|> use: corresponding_angles
<|3|> fact: corresponding_angles_are_equal
<|4|> $l∥m⇒∠1=∠2$
<|5|> $∠2=120°$
<|/S|>
<|A|>
120°
<|/A|>
--- cert_payload: None
--- numeric_answer: 120.0  symbolic_answer: '120°'

===== seed 3  tokens 122  answer '30°'
Parallel lines cut by a transversal have alternate exterior $∠1=30°$. Find $∠2$.
<|S|>
<|0|> given: parallel(l,m), alternate_exterior(angle1=30°,angle2)
<|1|> goal: angle2
<|2|> use: alternate_exterior_angles
<|3|> fact: alternate_exterior_angles_are_equal
<|4|> $l∥m⇒∠1=∠2$
<|5|> $∠2=30°$
<|/S|>
<|A|>
30°
<|/A|>
--- cert_payload: None
--- numeric_answer: 30.0  symbolic_answer: '30°'
```

### 3.3 Stage 9.3

```text
stage 9.3  generator isosceles_angle_chase_9_3  class olympiad_data.generators.geometry.foundations_strategy.IsoscelesAngleChaseGenerator

===== seed 1  tokens 166  answer '162°'
In isosceles △ABC with $AB=AC$, exterior angle at $B$ is $171°$. Find $∠A$.
<|S|>
<|0|> given: isosceles(ABC,AB=AC), exterior_at_B=171°
<|1|> goal: angle(A)
<|2|> use: linear_pair and isosceles_base_angles
<|3|> fact: interior_base_angle_is_supplement_of_exterior_angle
<|4|> $B=180°−171°=9°$
<|5|> $B=C$
<|6|> $A=180°−2(9°)$
<|7|> $A=162°$
<|/S|>
<|A|>
162°
<|/A|>
--- cert_payload: None
--- numeric_answer: 162.0  symbolic_answer: '162°'

===== seed 2  tokens 166  answer '23°'
In isosceles △ABC with $AB=AC$, $∠A=134°$. Give the base angles.
<|S|>
<|0|> given: isosceles(ABC,AB=AC), angle(A)=134°
<|1|> goal: angle(B), angle(C)
<|2|> use: isosceles_base_angles and triangle_angle_sum(ABC)
<|3|> fact: angle(B)=angle(C)
<|4|> $AB=AC⇒B=C$
<|5|> $134°+B+C=180°$
<|6|> $2B=180°−134°$
<|7|> $B=C=23°$
<|/S|>
<|A|>
23°
<|/A|>
--- cert_payload: None
--- numeric_answer: 23.0  symbolic_answer: '23°'

===== seed 3  tokens 138  answer '78°'
In isosceles △ABC, $AB=AC$ and $∠C=78°$. Determine $∠B$.
<|S|>
<|0|> given: isosceles(ABC,AB=AC), angle(C)=78°
<|1|> goal: angle(B)
<|2|> use: isosceles_base_angles
<|3|> fact: opposite_equal_sides_have_equal_angles
<|4|> $AB=AC⇒B=C$
<|5|> $C=78°$
<|6|> $B=C$
<|7|> $B=78°$
<|/S|>
<|A|>
78°
<|/A|>
--- cert_payload: None
--- numeric_answer: 78.0  symbolic_answer: '78°'
```

### 3.4 Stage 9.4

```text
stage 9.4  generator right_triangle_altitude_9_4  class olympiad_data.generators.geometry.foundations_strategy.RightTriangleAltitudeGenerator

===== seed 1  tokens 134  answer '16'
A right-triangle altitude to the hypotenuse is $12$ and one hypotenuse segment is $9$. Find the other segment.
<|S|>
<|0|> given: right_triangle_altitude, altitude=12, segment_p=9
<|1|> goal: other_segment
<|2|> use: right_triangle_altitude_geometric_mean
<|3|> fact: h^2=pq
<|4|> $h²=pq$
<|5|> $12²=9q$
<|6|> $q=144÷9$
<|7|> $q=16$
<|/S|>
<|A|>
16
<|/A|>
--- cert_payload: None
--- numeric_answer: 16.0  symbolic_answer: '16'

===== seed 2  tokens 122  answer '12'
Right triangle altitude splits hypotenuse into $9$ and $16$. Give the altitude.
<|S|>
<|0|> given: right_triangle_altitude, hypotenuse_segments(9,16)
<|1|> goal: altitude
<|2|> use: right_triangle_altitude_geometric_mean
<|3|> fact: altitude^2=segment_product
<|4|> $h²=pq$
<|5|> $h²=9×16$
<|6|> $h²=144$
<|7|> $h=12$
<|/S|>
<|A|>
12
<|/A|>
--- cert_payload: None
--- numeric_answer: 12.0  symbolic_answer: '12'

===== seed 3  tokens 155  answer 'valid altitude'
Hypotenuse segments are $100$ and $100$; a proposed altitude is $100$. Find whether it fits.
<|S|>
<|0|> given: claimed_altitude=100, hypotenuse_segments(100,100)
<|1|> goal: accept_or_reject
<|2|> use: right_triangle_altitude_precondition
<|3|> fact: altitude^2=segment_product
<|4|> $h²=10,000$
<|5|> $pq=100×100=10,000$
<|6|> $h²=pq$
<|7|> $altitude_claim_valid$
<|/S|>
<|A|>
valid altitude
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'valid altitude'
```

### 3.5 Stage 9.5

```text
stage 9.5  generator similar_triangle_ratio_9_5  class olympiad_data.generators.geometry.foundations_strategy.SimilarTriangleRatioGenerator

===== seed 1  tokens 203  answer '3,500'
In $△ABC$, draw $DE\parallel BC$. If $AD/AB=99/100$ and $DE=3,465$, determine $BC$.
<|S|>
<|0|> given: construct(DE∥BC), AD/AB=99/100, DE=3,465
<|1|> goal: BC
<|2|> use: parallel_line_similarity
<|3|> fact: DE∥BC_gives_triangle_ADE_similar_triangle_ABC
<|4|> $construct_DE∥BC⇒△ADE∼△ABC$
<|5|> $AD/AB=DE/BC=99/100$
<|6|> $3,465/x=99/100$
<|7|> $x=3,465÷99/100=3,500$
<|/S|>
<|A|>
3,500
<|/A|>
--- cert_payload: None
--- numeric_answer: 3500.0  symbolic_answer: '3,500'

===== seed 2  tokens 143  answer '25'
If $△ABC\sim △DEF$ with scale $1$ and $EF=25$, give $BC$.
<|S|>
<|0|> given: similar(ABC,DEF), scale=1, EF=25
<|1|> goal: BC
<|2|> use: similar_triangle_side_ratio
<|3|> fact: corresponding_sides_are_proportional
<|4|> $△ABC∼△DEF⇒AB/DE=BC/EF$
<|5|> $AB/DE=1/1$
<|6|> $x/25=1$
<|7|> $x=1×25=25$
<|/S|>
<|A|>
25
<|/A|>
--- cert_payload: None
--- numeric_answer: 25.0  symbolic_answer: '25'

===== seed 3  tokens 209  answer 'reject correspondence'
A proposed similarity sends $AB\leftrightarrow DE$ and $BC\leftrightarrow EF$. If $AB/DE=99/100$, $BC=6,337$, and $EF=6,300$, find whether the correspondence is valid.
<|S|>
<|0|> given: claim(ABC~DEF), AB/DE=99/100, BC/EF=6,337/6,300
<|1|> goal: validate_correspondence
<|2|> use: similar_triangle_precondition
<|3|> fact: matching_side_ratios_must_be_equal
<|4|> $AB/DE=99/100$
<|5|> $BC/EF=6,337/6,300$
<|6|> $99/100≠6,337/6,300$
<|7|> $correspondence_invalid$
<|/S|>
<|A|>
reject correspondence
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'reject correspondence'
```

### 3.6 Stage 9.6

```text
stage 9.6  generator area_ratio_common_height_9_6  class olympiad_data.generators.geometry.foundations_strategy.AreaRatioCommonHeightGenerator

===== seed 1  tokens 187  answer '1,000'
Triangles $ABD$ and $CBD$ share their altitude to $AC$. If $AB/BC=99/100$ and $[ABD]=990$, determine $[CBD]$.
<|S|>
<|0|> given: triangles_share_height(ABD,CBD), AB/BC=99/100, area(ABD)=990
<|1|> goal: area(CBD)
<|2|> use: area_ratio_common_height
<|3|> fact: [ABD]/[CBD]=AB/BC
<|4|> $990/x=99/100$
<|5|> $x=990÷99/100$
<|6|> $x=990×100/99$
<|7|> $x=1,000$
<|/S|>
<|A|>
1,000
<|/A|>
--- cert_payload: None
--- numeric_answer: 1000.0  symbolic_answer: '1,000'

===== seed 2  tokens 162  answer '10'
Triangles $ABD$ and $CBD$ share altitude to $AC$. If $AB/BC=1$ and $[CBD]=10$, give $[ABD]$.
<|S|>
<|0|> given: triangles_share_height(ABD,CBD), AB/BC=1, area(CBD)=10
<|1|> goal: area(ABD)
<|2|> use: area_ratio_common_height
<|3|> fact: areas_with_common_height_have_base_ratio
<|4|> $[ABD]/[CBD]=AB/BC$
<|5|> $[ABD]/10=1$
<|6|> $[ABD]=1×10$
<|7|> $[ABD]=10$
<|/S|>
<|A|>
10
<|/A|>
--- cert_payload: None
--- numeric_answer: 10.0  symbolic_answer: '10'

===== seed 3  tokens 186  answer '98,901'
Two triangles share a base. Their heights have ratio $99/100$, and the second area is $99,900$. Determine the first area.
<|S|>
<|0|> given: triangles_share_base, height_ratio=99/100, area_2=99,900
<|1|> goal: area_1
<|2|> use: area_ratio_common_base
<|3|> fact: areas_with_common_base_have_height_ratio
<|4|> $[1]/[2]=h₁/h₂$
<|5|> $[1]/99,900=99/100$
<|6|> $[1]=99/100×99,900$
<|7|> $[1]=98,901$
<|/S|>
<|A|>
98,901
<|/A|>
--- cert_payload: None
--- numeric_answer: 98901.0  symbolic_answer: '98,901'
```

### 3.7 Stage 9.7

```text
stage 9.7  generator special_right_triangle_9_7  class olympiad_data.generators.geometry.foundations_strategy.SpecialRightTriangleGenerator

===== seed 1  tokens 153  answer '150+75√2'
A $45°$-$45°$-$90°$ triangle has leg $75$. Determine its exact perimeter.
<|S|>
<|0|> given: triangle_type(45-45-90), leg=75
<|1|> goal: perimeter
<|2|> use: fortyfive_fortyfive_ninety_ratio
<|3|> fact: side_lengths=s,s,s√2
<|4|> $sides=75,75,75√2$
<|5|> $P=75+75+75√2$
<|6|> $P=150+75√2$
<|/S|>
<|A|>
150+75√2
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '150+75√2'

===== seed 2  tokens 141  answer '99'
A $45°$-$45°$-$90°$ triangle has hypotenuse $99√2$. Give its scale.
<|S|>
<|0|> given: 45-45-90 hypotenuse=99√2
<|1|> goal: scale
<|2|> use: fortyfive_fortyfive_ninety_ratio
<|3|> fact: hypotenuse_divided_by_√2_recovers_the_scale
<|4|> $scale√2=99√2$
<|5|> $scale=99$
<|6|> $legs_equal_the_scale$
<|/S|>
<|A|>
99
<|/A|>
--- cert_payload: None
--- numeric_answer: 99.0  symbolic_answer: '99'

===== seed 3  tokens 162  answer '144'
In a $30°$-$60°$-$90°$ triangle, the short leg is $72$. Determine the hypotenuse.
<|S|>
<|0|> given: triangle_type(30-60-90), short_leg=72
<|1|> goal: hypotenuse
<|2|> use: thirty_sixty_ninety_ratio
<|3|> fact: side_ratio=s:s√3:2s
<|4|> $30°-60°-90°⇒s:s√3:2s$
<|5|> $s=72$
<|6|> $c=2s=2×72$
<|7|> $c=144$
<|/S|>
<|A|>
144
<|/A|>
--- cert_payload: None
--- numeric_answer: 144.0  symbolic_answer: '144'
```


## 4. Instance and IR

### 4.1 Facts, relations and answer type, per lane

The IR is the arithmetic. The geometry lives in the Lean statement template of the lane. Angle facts are in degrees (integers) unless the question writes radians; the unit is visible in the question (C-03).

| stage / lane | facts | relation | answer_type |
|---|---|---|---|
| 9.1 triangle_sum, near_degenerate_angle | `A`, `B` | `C := 180 − A − B` | int (deg) |
| 9.1 exterior_angle | `A`, `B` | `X := A + B` | int (deg) |
| 9.1 remote_from_exterior | `X`, `A` | `B := X − A` | int (deg) |
| 9.1 right_complement | `A` | `B := 90 − A` | int (deg) |
| 9.2 alternate_interior, corresponding, alternate_exterior, vertical_then_corresponding | `θ` | `x := θ` | int (deg) |
| 9.2 same_side, near_right_same_side | `θ` | `x := 180 − θ` | int (deg) |
| 9.3 base_from_vertex, near_flat_vertex | `V` | `B := (180 − V) ÷ 2` | int (deg) |
| 9.3 vertex_from_base | `B` | `V := 180 − 2 × B` | int (deg) |
| 9.3 apex_from_exterior | `X` | `B := 180 − X`, `V := 180 − 2 × B` | int (deg) |
| 9.3 base_from_other_base | `C` | `B := C` | int (deg) |
| 9.4 altitude_geometric_mean, equal_segment_boundary | `p`, `q` | `h := √(p × q)` | int |
| 9.4 recover_hypotenuse_segment | `h`, `p` | `q := h ^ 2 ÷ p` | int |
| 9.4 leg_projection | `p`, `q` | `a := √((p + q) × p)` | int |
| 9.4 solve_other_leg_projection | `p`, `q` | `b := √((p + q) × q)` | int |
| 9.5 side_scale, aa_scale | `k`, `EF` | `BC := k × EF` | int |
| 9.5 recover_reference_side | `k`, `BC` | `EF := BC ÷ k` | int |
| 9.5 solve_scale_from_sides | `BC`, `EF` | `k := BC ÷ EF` | rational |
| 9.5 parallel_auxiliary_scale | `k`, `DE` | `BC := DE ÷ k` | int |
| 9.5 construct_midline_similarity | `DE` | `BC := 2 × DE` | int |
| 9.6 common_height, equal_base_boundary | `k = AB/BC`, `[CBD]` | `[ABD] := k × [CBD]` | int |
| 9.6 find_other_area | `k`, `[ABD]` | `[CBD] := [ABD] ÷ k` | int |
| 9.6 common_base_height_ratio | `k = h₁/h₂`, `[2]` | `[1] := k × [2]` | int |
| 9.6 recover_base_ratio | `k`, `BC` | `AB := k × BC` | int |
| 9.6 total_area_partition | `m`, `n`, `T` | `[first] := T × m ÷ (m + n)` | int |
| 9.7 fortyfive | `s` | `c := s·√2` | expr |
| 9.7 fortyfive_perimeter | `s` | `P := 2s + s·√2` | expr |
| 9.7 fortyfive_leg_from_hypotenuse, inverse_scale_triangle | `s` (given as `s√2`) | `a := s` | int |
| 9.7 scale_ratio_table | `k` | `(k, k, k·√2)` | tuple of expr |
| 9.7 thirty_sixty | `s` | `c := 2 × s` | int |
| 9.7 thirty_sixty_short_from_hypotenuse | `c` | `s := c ÷ 2` | int |
| 9.7 thirty_sixty_long_from_short | `s` | `b := s·√3` | expr |
| 9.7 thirty_sixty_short_from_long | `s` (given as `s√3`) | `a := s` | int |
| 9.7 construct_equilateral_altitude | `2s` | `m := s·√3` | expr |

The 23 `none` lanes have no IR row: nothing is compiled for them.

### 4.2 Where the values live today, and the migration

- Nothing is exported. `_GeometryBase.generate_reasoning` returns `()`. Every value is a local variable inside one `if problem_type == ...` branch of `generate()`, and it reaches the outside only through f-strings in `question`, `steps` and `answer`. `_problem` sets `numeric_answer` (a float, or `None` for `√` answers) and `symbolic_answer` (the answer string). `cert_payload` is never set.
- The angle unit is chosen in `_angle_surface` through `strategy_common.choose_angle_unit`, which returns formatters only. The IR must carry the unit as a fact, because the Lean statement mirrors it (C-03). Radian draws occur in 12 value lanes over seeds 1-400 (9.1 remote_from_exterior, right_complement, exterior_angle; 9.2 all six value lanes; 9.3 base_from_vertex, base_from_other_base, vertex_from_base).
- **What the generator must expose, per lane:** the facts and the relation of §4.1, the angle unit, the lane id (it selects the Lean template), and the template's **role map** (§9 F-1): which question quantity is which Lean name. Today the role map lives only in the DSL `given:` line, as prose.
- **IR grammar gaps.** `olympiad.ir.2` arithmetic has no `√`; the 9.4 relations and every 9.7 answer with `√2` or `√3` need a `sym` relation (`sqrt`) and `answer_type: expr`. The IR has no unit, so `87°` has no `answer_type` (§10 Q-3).
- **Proof slots that are not holes.** The answer appears only in the conclusion (C-13), but five lane proofs carry other instance values: the given ratio `k` (9.5 parallel_auxiliary_scale, aa_scale), the derived fraction `m / (m + n)` and its complement (9.6 total_area_partition), the given ratio as `|x| = k` (9.6 recover_base_ratio), and the half side (9.7 construct_equilateral_altitude). `IRRecord.lean_template` needs these as fact slots filled from the IR, beside the value hole.

## 5. Tool records

Every record below is rendered by `scripts/trace_design/make_record.py` from the live draw and checked by `scripts/trace_design/lint_records.py`: the question is the sampler's, the phrase and its position come from the seed (STYLE.md §2.1), the guess is the DSL answer, and the body is kernel-checked. The bodies were produced from each draw's question by one template per lane (a scratch generator, not the Spec 02 compiler); the linter proves each one.

Per lane: a lane block (STYLE.md §8.4) above the first record, then the first draw in seeds 1-400, a radian draw when the lane has one, and the record with the largest token count over the lane's draws in seeds 1-400 (STYLE.md §9). Records of lanes whose first draw is a radian draw (9.2 vertical_then_corresponding) also carry a degree record. There are no controls: the lane's uniqueness proof `u` (after `---` in the lane block) proves that no other hole value makes the statement true, which is what a wrong-value control tested one value at a time (STYLE.md §5.4). The `u` proofs are designed in §9 F-8.

Beside exemplars (STYLE.md §6.3) close each stage's subsection. They are design exemplars for the corrected sibling stages of §8, not admissible data.

Answer surfaces. A degree answer `87°` has hole `87` in `87 * π / 180` and `type: int` (the comparator strips `°`). A radian answer `5π/6` has hole `5 * π / 6` and `type: expr`. A length with a radical `40√3` has hole `40 * √3`, `type: expr`. Thousands commas stay in the guess (`3,500`) and never appear in the body (STYLE.md §3, §5.2).

### 5.1 Stage 9.1, triangle angle chase

**remote_from_exterior** (9.1). The exterior angle at `C` extends `AC` through `C` to `D` (`Sbtw ℝ A C D`); "one remote interior angle" is the angle at `A`, the other is at `B`. Proof: the exterior angle theorem. Conclusion template: `∠ A B C = ?v * π / 180`. A radian draw writes its angles as the question does (`π / 4`, `5 * π / 6`), and `?v * π / 180` becomes `?v`, the radian term; `type: expr`.

```lane
stage: 9.1
lane: remote_from_exterior
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('°', q) => remote_from_exterior(n1, n2)
op: search(r'\$π/\d+\$.*\$π/\d+\$', q) => remote_from_exterior_pi_pi(n1, n2)
op: search(r'\$\d+π/\d+\$.*\$π/\d+\$', q) => remote_from_exterior_kpi_pi(n1, n2, n3)
op: search(r'\$π/\d+\$.*\$\d+π/\d+\$', q) => remote_from_exterior_pi_kpi(n1, n2, n3)
```

```record
stage: 9.1
lane: remote_from_exterior
seed: 1
source: sampler
tool: lean
kind: value
tokens: 195
---
In △ABC, exterior angle at $C$ is $89°$ and one remote interior angle is $2°$. Solve for the other remote angle.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B C D = 89 * π / 180) (h3 : ∠ B A C = 2 * π / 180) : ∠ A B C = 87 * π / 180 := by
  linarith [EuclideanGeometry.exterior_angle_eq_angle_add_angle (p₃ := B) D h1.symm, EuclideanGeometry.angle_comm A B C]
<|/tool|>
<|A|>87°<|/A|><|endoftext|>
```

```record
stage: 9.1
lane: remote_from_exterior
seed: 312
source: sampler
tool: lean
kind: value
tokens: 179
---
In △ABC, exterior angle at $C$ is $π/2$ and one remote interior angle is $π/4$. Solve for the other remote angle.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B C D = π / 2) (h3 : ∠ B A C = π / 4) : ∠ A B C = π / 4 := by
  linarith [EuclideanGeometry.exterior_angle_eq_angle_add_angle (p₃ := B) D h1.symm, EuclideanGeometry.angle_comm A B C]
<|/tool|>
<|A|>π/4<|/A|><|endoftext|>
```

```record
stage: 9.1
lane: remote_from_exterior
seed: 229
source: sampler
tool: lean
kind: value
tokens: 200
---
In △ABC, exterior angle at $C$ is $166°$ and one remote interior angle is $102°$. Give the other remote angle.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B C D = 166 * π / 180) (h3 : ∠ B A C = 102 * π / 180) : ∠ A B C = 64 * π / 180 := by
  linarith [EuclideanGeometry.exterior_angle_eq_angle_add_angle (p₃ := B) D h1.symm, EuclideanGeometry.angle_comm A B C]
<|/tool|>
<|A|>64°<|/A|><|endoftext|>
```

```record
stage: 9.1
lane: remote_from_exterior
seed: 305
source: sampler
tool: lean
kind: value
tokens: 200
---
In △ABC, exterior angle at $C$ is $178°$ and one remote interior angle is $120°$. Calculate the other remote angle.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B C D = 178 * π / 180) (h3 : ∠ B A C = 120 * π / 180) : ∠ A B C = 58 * π / 180 := by
  linarith [EuclideanGeometry.exterior_angle_eq_angle_add_angle (p₃ := B) D h1.symm, EuclideanGeometry.angle_comm A B C]
<|/tool|>
<|A|>58°<|/A|><|endoftext|>
```

**triangle_sum** (9.1). Only `A ≠ B` is needed by the angle-sum lemma (C-16). Proof: the triangle angle sum. Conclusion template: `∠ A C B = ?v * π / 180`.

```lane
stage: 9.1
lane: triangle_sum
tool: lean
kind: value
type: int
hole-type: ℝ
op: triangle_angle_sum(n1, n2)
```

```record
stage: 9.1
lane: triangle_sum
seed: 2
source: sampler
tool: lean
kind: value
tokens: 191
---
In △ABC, $∠A=90°$ and $∠B=21°$. Recover $∠C$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : ∠ B A C = 90 * π / 180) (h3 : ∠ A B C = 21 * π / 180) : ∠ A C B = 69 * π / 180 := by
  linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>69°<|/A|><|endoftext|>
```

```record
stage: 9.1
lane: triangle_sum
seed: 69
source: sampler
tool: lean
kind: value
tokens: 192
---
In △ABC, $∠A=18°$ and $∠B=113°$. Compute $∠C$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : ∠ B A C = 18 * π / 180) (h3 : ∠ A B C = 113 * π / 180) : ∠ A C B = 49 * π / 180 := by
  linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>49°<|/A|><|endoftext|>
```

```record
stage: 9.1
lane: triangle_sum
seed: 287
source: sampler
tool: lean
kind: value
tokens: 193
---
In △ABC, $∠A=145°$ and $∠B=22°$. What is $∠C$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : ∠ B A C = 145 * π / 180) (h3 : ∠ A B C = 22 * π / 180) : ∠ A C B = 13 * π / 180 := by
  linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>13°<|/A|><|endoftext|>
```

**right_complement** (9.1). `∠C = 90°` is a stated number, so it is `90 * π / 180` (C-04); a radian draw states `π / 2`. Same proof as `triangle_sum`. Conclusion template: `∠ A B C = ?v * π / 180`. A radian draw writes its angles as the question does (`π / 4`, `5 * π / 6`), and `?v * π / 180` becomes `?v`, the radian term; `type: expr`.

```lane
stage: 9.1
lane: right_complement
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('°', q) => right_complement(n1, n2)
op: search('π', q) => right_complement_pi_pi(n1, n2)
```

```record
stage: 9.1
lane: right_complement
seed: 3
source: sampler
tool: lean
kind: value
tokens: 191
---
In right △ABC with $∠C=90°$ and $∠A=78°$, find $∠B$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : ∠ A C B = 90 * π / 180) (h3 : ∠ B A C = 78 * π / 180) : ∠ A B C = 12 * π / 180 := by
  linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>12°<|/A|><|endoftext|>
```

```record
stage: 9.1
lane: right_complement
seed: 26
source: sampler
tool: lean
kind: value
tokens: 173
---
In right △ABC with $∠C=π/2$ and $∠A=π/6$, give $∠B$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : ∠ A C B = π / 2) (h3 : ∠ B A C = π / 6) : ∠ A B C = π / 3 := by
  linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>π/3<|/A|><|endoftext|>
```

```record
stage: 9.1
lane: right_complement
seed: 59
source: sampler
tool: lean
kind: value
tokens: 191
---
In right △ABC with $∠C=90°$ and $∠A=39°$, recover $∠B$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : ∠ A C B = 90 * π / 180) (h3 : ∠ B A C = 39 * π / 180) : ∠ A B C = 51 * π / 180 := by
  linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>51°<|/A|><|endoftext|>
```

**exterior_angle** (9.1). Same configuration as `remote_from_exterior`; the two remote angles are at `A` and `B` in question order. The question's name `x` is the angle `∠ B C D`, not a binder. Conclusion template: `∠ B C D = ?v * π / 180`. A radian draw writes its angles as the question does (`π / 4`, `5 * π / 6`), and `?v * π / 180` becomes `?v`, the radian term; `type: expr`.

```lane
stage: 9.1
lane: exterior_angle
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('°', q) => exterior_angle(n1, n2)
op: search(r'\$π/\d+\$.*\$π/\d+\$', q) => exterior_angle_pi_pi(n1, n2)
op: search(r'\$\d+π/\d+\$.*\$π/\d+\$', q) => exterior_angle_kpi_pi(n1, n2, n3)
op: search(r'\$π/\d+\$.*\$\d+π/\d+\$', q) => exterior_angle_pi_kpi(n1, n2, n3)
```

```record
stage: 9.1
lane: exterior_angle
seed: 6
source: sampler
tool: lean
kind: value
tokens: 197
---
In △ABC, exterior angle $x$ at $C$ has remote interior angles $98°$ and $48°$. Compute $x$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B A C = 98 * π / 180) (h3 : ∠ A B C = 48 * π / 180) : ∠ B C D = 146 * π / 180 := by
  linarith [EuclideanGeometry.exterior_angle_eq_angle_add_angle (p₃ := B) D h1.symm, EuclideanGeometry.angle_comm A B C]
<|/tool|>
<|A|>146°<|/A|><|endoftext|>
```

```record
stage: 9.1
lane: exterior_angle
seed: 309
source: sampler
tool: lean
kind: value
tokens: 181
---
In △ABC, exterior angle $x$ at $C$ has remote interior angles $π/4$ and $π/2$. Give $x$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B A C = π / 4) (h3 : ∠ A B C = π / 2) : ∠ B C D = 3 * π / 4 := by
  linarith [EuclideanGeometry.exterior_angle_eq_angle_add_angle (p₃ := B) D h1.symm, EuclideanGeometry.angle_comm A B C]
<|/tool|>
<|A|>3π/4<|/A|><|endoftext|>
```

```record
stage: 9.1
lane: exterior_angle
seed: 74
source: sampler
tool: lean
kind: value
tokens: 199
---
In △ABC, exterior angle $x$ at $C$ has remote interior angles $24°$ and $120°$. Compute $x$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B A C = 24 * π / 180) (h3 : ∠ A B C = 120 * π / 180) : ∠ B C D = 144 * π / 180 := by
  linarith [EuclideanGeometry.exterior_angle_eq_angle_add_angle (p₃ := B) D h1.symm, EuclideanGeometry.angle_comm A B C]
<|/tool|>
<|A|>144°<|/A|><|endoftext|>
```

```record
stage: 9.1
lane: exterior_angle
seed: 372
source: sampler
tool: lean
kind: value
tokens: 199
---
In △ABC, exterior angle $x$ at $C$ has remote interior angles $120°$ and $28°$. Compute $x$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B A C = 120 * π / 180) (h3 : ∠ A B C = 28 * π / 180) : ∠ B C D = 148 * π / 180 := by
  linarith [EuclideanGeometry.exterior_angle_eq_angle_add_angle (p₃ := B) D h1.symm, EuclideanGeometry.angle_comm A B C]
<|/tool|>
<|A|>148°<|/A|><|endoftext|>
```

**near_degenerate_angle** (9.1). The question names no points: the two given angles are at `A` and `B`, the remaining one at `C`. Same template and proof as `triangle_sum`. Conclusion template: `∠ A C B = ?v * π / 180`.

```lane
stage: 9.1
lane: near_degenerate_angle
tool: lean
kind: value
type: int
hole-type: ℝ
op: triangle_angle_sum(n1, n2)
```

```record
stage: 9.1
lane: near_degenerate_angle
seed: 17
source: sampler
tool: lean
kind: value
tokens: 186
---
In a near-degenerate triangle, two angles are $2°$ and $177°$. Calculate the tiny remaining angle.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : ∠ B A C = 2 * π / 180) (h3 : ∠ A B C = 177 * π / 180) : ∠ A C B = 1 * π / 180 := by
  linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>1°<|/A|><|endoftext|>
```

```record
stage: 9.1
lane: near_degenerate_angle
seed: 205
source: sampler
tool: lean
kind: value
tokens: 186
---
In a near-degenerate triangle, two angles are $2°$ and $177°$. Obtain the tiny remaining angle.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : ∠ B A C = 2 * π / 180) (h3 : ∠ A B C = 177 * π / 180) : ∠ A C B = 1 * π / 180 := by
  linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>1°<|/A|><|endoftext|>
```

**Beside exemplars, stage 9.1** (STYLE.md §6.3). Design exemplars for the corrected sibling stage, not admissible data. Each lane block below is the verdict table of the sibling; §6.3 of this file gives the proof design.

```lane
stage: 9.1
lane: validate_triangle_sum
tool: lean
kind: verdict
type: reject triangle claim => label
type: valid triangle angles => label
op: triangle_angles_verdict(n1, n2, n3)
```

```record
stage: 9.1
lane: validate_triangle_sum
seed: 5
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-2: one template for both verdicts; the valid polarity is an ∃ proved by construction
tokens: 860
---
A triangle is claimed to have angles $46°$, $89°$, and $45°$. Work out whether the claim is valid.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = 46 * π / 180 ∧ ∠ A B C = 89 * π / 180 ∧ ∠ A C B = 45 * π / 180 := by
  have h1 : ∀ a s : ℝ, 0 < s → InnerProductGeometry.angle !₂[1, 0] (s • !₂[Real.cos a, Real.sin a]) = Real.arccos (Real.cos a) := by
    intro a s h2
    rw [InnerProductGeometry.angle_smul_right_of_pos _ _ h2, InnerProductGeometry.angle]
    simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
  have h2 : ∀ x y : ℝ, 0 < x → 0 < y → x + y < π → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = x ∧ ∠ A B C = y := by
    intro x y h3 h4 h5
    have h6 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h7 : (Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] - !₂[1, 0] = (Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i <;> simp <;> field_simp; rw [Real.sin_add]; ring
    refine ⟨0, !₂[1, 0], (Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], Ne.symm (by simp), ?_, ?_⟩
    · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ (div_pos (Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)) h6), Real.arccos_cos h3.le (by linarith)]
    · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, h7, zero_sub, InnerProductGeometry.angle_neg_left, h1 _ _ (div_pos (Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)) h6), Real.arccos_cos (by linarith) (by linarith), sub_sub_cancel]
  obtain ⟨A, B, C, h3, h4, h5⟩ := h2 (46 * π / 180) (89 * π / 180) (by positivity) (by positivity) (by linarith [Real.pi_pos])
  exact ⟨A, B, C, h3, h4, h5, by linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h3.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C]⟩
<|/tool|>
<|A|>valid triangle angles<|/A|><|endoftext|>
```

```record
stage: 9.1
lane: validate_triangle_sum
seed: 13
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane draws only valid instances, so 69° is changed to 70° to show the reject polarity
tokens: 218
---
A triangle is claimed to have angles $109°$, $2°$, and $70°$. Compute whether the claim is valid.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ¬ ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = 109 * π / 180 ∧ ∠ A B C = 2 * π / 180 ∧ ∠ A C B = 70 * π / 180 := by
  rintro ⟨A, B, C, h1, h2, h3, h4⟩
  linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C, Real.pi_pos]
<|/tool|>
<|A|>reject triangle claim<|/A|><|endoftext|>
```

```lane
stage: 9.1
lane: reject_triangle_sum
tool: lean
kind: verdict
type: reject triangle claim => label
type: valid triangle angles => label
op: triangle_angles_verdict(n1, n2, n3)
```

```record
stage: 9.1
lane: reject_triangle_sum
seed: 7
source: beside
tool: lean
kind: verdict
note: §8 B-1: one template for both verdicts
tokens: 218
---
A triangle is claimed to have angles $45°$, $45°$, and $91°$. Compute whether the claim is valid.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ¬ ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = 45 * π / 180 ∧ ∠ A B C = 45 * π / 180 ∧ ∠ A C B = 91 * π / 180 := by
  rintro ⟨A, B, C, h1, h2, h3, h4⟩
  linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C, Real.pi_pos]
<|/tool|>
<|A|>reject triangle claim<|/A|><|endoftext|>
```

```record
stage: 9.1
lane: reject_triangle_sum
seed: 16
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-2: the old lane draws only reject instances, so 121° is changed to 120° to show the valid polarity
tokens: 861
---
A triangle is claimed to have angles $30°$, $30°$, and $120°$. Compute whether the claim is valid.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = 30 * π / 180 ∧ ∠ A B C = 30 * π / 180 ∧ ∠ A C B = 120 * π / 180 := by
  have h1 : ∀ a s : ℝ, 0 < s → InnerProductGeometry.angle !₂[1, 0] (s • !₂[Real.cos a, Real.sin a]) = Real.arccos (Real.cos a) := by
    intro a s h2
    rw [InnerProductGeometry.angle_smul_right_of_pos _ _ h2, InnerProductGeometry.angle]
    simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
  have h2 : ∀ x y : ℝ, 0 < x → 0 < y → x + y < π → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = x ∧ ∠ A B C = y := by
    intro x y h3 h4 h5
    have h6 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h7 : (Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] - !₂[1, 0] = (Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i <;> simp <;> field_simp; rw [Real.sin_add]; ring
    refine ⟨0, !₂[1, 0], (Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], Ne.symm (by simp), ?_, ?_⟩
    · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ (div_pos (Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)) h6), Real.arccos_cos h3.le (by linarith)]
    · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, h7, zero_sub, InnerProductGeometry.angle_neg_left, h1 _ _ (div_pos (Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)) h6), Real.arccos_cos (by linarith) (by linarith), sub_sub_cancel]
  obtain ⟨A, B, C, h3, h4, h5⟩ := h2 (30 * π / 180) (30 * π / 180) (by positivity) (by positivity) (by linarith [Real.pi_pos])
  exact ⟨A, B, C, h3, h4, h5, by linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h3.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C]⟩
<|/tool|>
<|A|>valid triangle angles<|/A|><|endoftext|>
```

### 5.2 Stage 9.2, parallel lines

**alternate_interior** (9.2). `A`, `B` on `l`, `C`, `D` on `m`, transversal `BC`; alternate sides, so `x < 0` (C-08). Claim-echo: the answer equals the given. Conclusion template: `∠ B C D = ?v * π / 180`. A radian draw writes its angles as the question does (`π / 4`, `5 * π / 6`), and `?v * π / 180` becomes `?v`, the radian term; `type: expr`.

```lane
stage: 9.2
lane: alternate_interior
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search(r'\dπ', q) => alternate_interior_kpi(n2, n3)
op: search('π', q) => alternate_interior_pi(n2)
op: search('°', q) => alternate_interior(n2)
wording: 1 2
```

```record
stage: 9.2
lane: alternate_interior
seed: 1
source: sampler
tool: lean
kind: value
tokens: 224
---
Lines $l$ and $m$ are parallel. Alternate interior $∠1=31°$. What is $∠2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = 31 * π / 180) : ∠ B C D = 31 * π / 180 := by
  rw [← h3]
  unfold EuclideanGeometry.angle
  rw [h2, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_neg _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_neg]
<|/tool|>
<|A|>31°<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: alternate_interior
seed: 82
source: sampler
tool: lean
kind: value
tokens: 219
---
Lines $l$ and $m$ are parallel. Alternate interior $∠1=2π/3$. Determine $∠2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = 2 * π / 3) : ∠ B C D = 2 * π / 3 := by
  rw [← h3]
  unfold EuclideanGeometry.angle
  rw [h2, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_neg _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_neg]
<|/tool|>
<|A|>2π/3<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: alternate_interior
seed: 87
source: sampler
tool: lean
kind: value
tokens: 227
---
Lines $l$ and $m$ are parallel. Alternate interior $∠1=166°$. Calculate $∠2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = 166 * π / 180) : ∠ B C D = 166 * π / 180 := by
  rw [← h3]
  unfold EuclideanGeometry.angle
  rw [h2, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_neg _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_neg]
<|/tool|>
<|A|>166°<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: alternate_interior
seed: 305
source: sampler
tool: lean
kind: value
tokens: 227
---
Lines $l$ and $m$ are parallel. Alternate interior $∠1=170°$. Obtain $∠2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = 170 * π / 180) : ∠ B C D = 170 * π / 180 := by
  rw [← h3]
  unfold EuclideanGeometry.angle
  rw [h2, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_neg _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_neg]
<|/tool|>
<|A|>170°<|/A|><|endoftext|>
```

**corresponding** (9.2). Same side, so `0 < x`; `F` is beyond `C` on the transversal (`Sbtw ℝ B C F`), and `∠2` is `∠ D C F`. Claim-echo. Conclusion template: `∠ D C F = ?v * π / 180`. A radian draw writes its angles as the question does (`π / 4`, `5 * π / 6`), and `?v * π / 180` becomes `?v`, the radian term; `type: expr`.

```lane
stage: 9.2
lane: corresponding
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search(r'\dπ', q) => corresponding_angle_kpi(n2, n3)
op: search('π', q) => corresponding_angle_pi(n2)
op: search('°', q) => corresponding_angle(n2)
wording: 1 2
```

```record
stage: 9.2
lane: corresponding
seed: 2
source: sampler
tool: lean
kind: value
tokens: 281
---
With $l\parallel m$, corresponding $∠1=120°$. Recover $∠2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ B C F) (h4 : ∠ A B C = 120 * π / 180) : ∠ D C F = 120 * π / 180 := by
  have h5 : ∠ D C B = π - ∠ A B C := by
    unfold EuclideanGeometry.angle
    rw [h2, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
  linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h3.angle₁₂₃_eq_pi]
<|/tool|>
<|A|>120°<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: corresponding
seed: 57
source: sampler
tool: lean
kind: value
tokens: 272
---
With $l\parallel m$, corresponding $∠1=5π/6$. Compute $∠2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ B C F) (h4 : ∠ A B C = 5 * π / 6) : ∠ D C F = 5 * π / 6 := by
  have h5 : ∠ D C B = π - ∠ A B C := by
    unfold EuclideanGeometry.angle
    rw [h2, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
  linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h3.angle₁₂₃_eq_pi]
<|/tool|>
<|A|>5π/6<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: corresponding
seed: 127
source: sampler
tool: lean
kind: value
tokens: 280
---
With $l\parallel m$, corresponding $∠1=120°$. Give $∠2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ B C F) (h4 : ∠ A B C = 120 * π / 180) : ∠ D C F = 120 * π / 180 := by
  have h5 : ∠ D C B = π - ∠ A B C := by
    unfold EuclideanGeometry.angle
    rw [h2, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
  linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h3.angle₁₂₃_eq_pi]
<|/tool|>
<|A|>120°<|/A|><|endoftext|>
```

**alternate_exterior** (9.2). `E` beyond `B`, `F` beyond `C` on the transversal; alternate sides, so `x < 0`. `∠1` is `∠ A B E`, `∠2` is `∠ D C F`. Claim-echo. Conclusion template: `∠ D C F = ?v * π / 180`. A radian draw writes its angles as the question does (`π / 4`, `5 * π / 6`), and `?v * π / 180` becomes `?v`, the radian term; `type: expr`.

```lane
stage: 9.2
lane: alternate_exterior
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search(r'\dπ', q) => alternate_exterior_kpi(n2, n3)
op: search('π', q) => alternate_exterior_pi(n2)
op: search('°', q) => alternate_exterior(n2)
wording: 1 2
```

```record
stage: 9.2
lane: alternate_exterior
seed: 3
source: sampler
tool: lean
kind: value
tokens: 328
---
Parallel lines cut by a transversal have alternate exterior $∠1=30°$. Recover $∠2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ C B E) (h4 : Sbtw ℝ B C F) (h5 : ∠ A B E = 30 * π / 180) : ∠ D C F = 30 * π / 180 := by
  have h6 : ∠ D C B = ∠ A B C := by
    unfold EuclideanGeometry.angle
    rw [h2, InnerProductGeometry.angle_smul_left_of_neg _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_neg]
  linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h4.angle₁₂₃_eq_pi, EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h3.angle₁₂₃_eq_pi]
<|/tool|>
<|A|>30°<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: alternate_exterior
seed: 51
source: sampler
tool: lean
kind: value
tokens: 323
---
Parallel lines cut by a transversal have alternate exterior $∠1=2π/3$. Obtain $∠2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ C B E) (h4 : Sbtw ℝ B C F) (h5 : ∠ A B E = 2 * π / 3) : ∠ D C F = 2 * π / 3 := by
  have h6 : ∠ D C B = ∠ A B C := by
    unfold EuclideanGeometry.angle
    rw [h2, InnerProductGeometry.angle_smul_left_of_neg _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_neg]
  linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h4.angle₁₂₃_eq_pi, EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h3.angle₁₂₃_eq_pi]
<|/tool|>
<|A|>2π/3<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: alternate_exterior
seed: 85
source: sampler
tool: lean
kind: value
tokens: 331
---
Parallel lines cut by a transversal have alternate exterior $∠1=178°$. Calculate $∠2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ C B E) (h4 : Sbtw ℝ B C F) (h5 : ∠ A B E = 178 * π / 180) : ∠ D C F = 178 * π / 180 := by
  have h6 : ∠ D C B = ∠ A B C := by
    unfold EuclideanGeometry.angle
    rw [h2, InnerProductGeometry.angle_smul_left_of_neg _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_neg]
  linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h4.angle₁₂₃_eq_pi, EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h3.angle₁₂₃_eq_pi]
<|/tool|>
<|A|>178°<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: alternate_exterior
seed: 394
source: sampler
tool: lean
kind: value
tokens: 331
---
Parallel lines cut by a transversal have alternate exterior $∠1=178°$. Obtain $∠2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ C B E) (h4 : Sbtw ℝ B C F) (h5 : ∠ A B E = 178 * π / 180) : ∠ D C F = 178 * π / 180 := by
  have h6 : ∠ D C B = ∠ A B C := by
    unfold EuclideanGeometry.angle
    rw [h2, InnerProductGeometry.angle_smul_left_of_neg _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_neg]
  linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h4.angle₁₂₃_eq_pi, EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h3.angle₁₂₃_eq_pi]
<|/tool|>
<|A|>178°<|/A|><|endoftext|>
```

**same_side** (9.2). Same side, so `0 < x`; `∠1` is `∠ A B C`, `∠2` is `∠ B C D`. Conclusion template: `∠ B C D = ?v * π / 180`. A radian draw writes its angles as the question does (`π / 4`, `5 * π / 6`), and `?v * π / 180` becomes `?v`, the radian term; `type: expr`.

```lane
stage: 9.2
lane: same_side
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search(r'\dπ', q) => same_side_interior_kpi(n2, n3)
op: search('π', q) => same_side_interior_pi(n2)
op: search('°', q) => same_side_interior(n2)
wording: 1 2
```

```record
stage: 9.2
lane: same_side
seed: 14
source: sampler
tool: lean
kind: value
tokens: 236
---
With $l\parallel m$, same-side interior $∠1=135°$. Determine $∠2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = 135 * π / 180) : ∠ B C D = 45 * π / 180 := by
  have h4 : ∠ B C D = π - ∠ A B C := by
    unfold EuclideanGeometry.angle
    rw [h2, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
  linarith
<|/tool|>
<|A|>45°<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: same_side
seed: 55
source: sampler
tool: lean
kind: value
tokens: 226
---
With $l\parallel m$, same-side interior $∠1=π/6$. Compute $∠2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = π / 6) : ∠ B C D = 5 * π / 6 := by
  have h4 : ∠ B C D = π - ∠ A B C := by
    unfold EuclideanGeometry.angle
    rw [h2, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
  linarith
<|/tool|>
<|A|>5π/6<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: same_side
seed: 372
source: sampler
tool: lean
kind: value
tokens: 236
---
With $l\parallel m$, same-side interior $∠1=63°$. Compute $∠2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = 63 * π / 180) : ∠ B C D = 117 * π / 180 := by
  have h4 : ∠ B C D = π - ∠ A B C := by
    unfold EuclideanGeometry.angle
    rw [h2, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
  linarith
<|/tool|>
<|A|>117°<|/A|><|endoftext|>
```

**near_right_same_side** (9.2). The same template and proof as `same_side`; "its partner" is `∠ B C D`. Conclusion template: `∠ B C D = ?v * π / 180`. A radian draw writes its angles as the question does (`π / 4`, `5 * π / 6`), and `?v * π / 180` becomes `?v`, the radian term; `type: expr`.

```lane
stage: 9.2
lane: near_right_same_side
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('π', q) => same_side_interior_pi(n1)
op: search('°', q) => same_side_interior(n1)
```

```record
stage: 9.2
lane: near_right_same_side
seed: 9
source: sampler
tool: lean
kind: value
tokens: 229
---
Parallel lines give a near-right same-side interior angle $90°$. Give its partner.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = 90 * π / 180) : ∠ B C D = 90 * π / 180 := by
  have h4 : ∠ B C D = π - ∠ A B C := by
    unfold EuclideanGeometry.angle
    rw [h2, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
  linarith
<|/tool|>
<|A|>90°<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: near_right_same_side
seed: 93
source: sampler
tool: lean
kind: value
tokens: 217
---
Parallel lines give a near-right same-side interior angle $π/2$. Obtain its partner.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = π / 2) : ∠ B C D = π / 2 := by
  have h4 : ∠ B C D = π - ∠ A B C := by
    unfold EuclideanGeometry.angle
    rw [h2, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
  linarith
<|/tool|>
<|A|>π/2<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: near_right_same_side
seed: 286
source: sampler
tool: lean
kind: value
tokens: 230
---
Parallel lines give a near-right same-side interior angle $90°$. Recover its partner.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = 90 * π / 180) : ∠ B C D = 90 * π / 180 := by
  have h4 : ∠ B C D = π - ∠ A B C := by
    unfold EuclideanGeometry.angle
    rw [h2, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
  linarith
<|/tool|>
<|A|>90°<|/A|><|endoftext|>
```

**vertical_then_corresponding** (9.2). `G` beyond `B` on `l`, `E` beyond `B` on the transversal, `F` beyond `C`: `∠1 = ∠ G B E`, `∠3 = ∠ A B C` (vertical), `∠2 = ∠ D C F` (corresponding). Claim-echo. This lane's seed 25 is a radian draw, so a degree draw (seed 41) is recorded as well. Conclusion template: `∠ D C F = ?v * π / 180`. A radian draw writes its angles as the question does (`π / 4`, `5 * π / 6`), and `?v * π / 180` becomes `?v`, the radian term; `type: expr`.

```lane
stage: 9.2
lane: vertical_then_corresponding
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search(r'\dπ', q) => vertical_then_corresponding_kpi(n2, n3)
op: search('π', q) => vertical_then_corresponding_pi(n2)
op: search('°', q) => vertical_then_corresponding(n2)
wording: 1 2 3
```

```record
stage: 9.2
lane: vertical_then_corresponding
seed: 25
source: sampler
tool: lean
kind: value
tokens: 374
---
With $l\parallel m$, $∠1=2π/3$ is vertical to $∠3$, and $∠3$ corresponds to $∠2$. What is $∠2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D E F G : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ A B G) (h4 : Sbtw ℝ C B E) (h5 : Sbtw ℝ B C F) (h6 : ∠ G B E = 2 * π / 3) : ∠ D C F = 2 * π / 3 := by
  have h7 : ∠ D C B = π - ∠ A B C := by
    unfold EuclideanGeometry.angle
    rw [h2, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
  linarith [EuclideanGeometry.angle_eq_angle_of_angle_eq_pi_of_angle_eq_pi h3.angle₁₂₃_eq_pi h4.angle₁₂₃_eq_pi, EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h5.angle₁₂₃_eq_pi]
<|/tool|>
<|A|>2π/3<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: vertical_then_corresponding
seed: 41
source: sampler
tool: lean
kind: value
tokens: 381
---
With $l\parallel m$, $∠1=135°$ is vertical to $∠3$, and $∠3$ corresponds to $∠2$. Find $∠2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D E F G : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ A B G) (h4 : Sbtw ℝ C B E) (h5 : Sbtw ℝ B C F) (h6 : ∠ G B E = 135 * π / 180) : ∠ D C F = 135 * π / 180 := by
  have h7 : ∠ D C B = π - ∠ A B C := by
    unfold EuclideanGeometry.angle
    rw [h2, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
  linarith [EuclideanGeometry.angle_eq_angle_of_angle_eq_pi_of_angle_eq_pi h3.angle₁₂₃_eq_pi h4.angle₁₂₃_eq_pi, EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h5.angle₁₂₃_eq_pi]
<|/tool|>
<|A|>135°<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: vertical_then_corresponding
seed: 205
source: sampler
tool: lean
kind: value
tokens: 381
---
With $l\parallel m$, $∠1=120°$ is vertical to $∠3$, and $∠3$ corresponds to $∠2$. Obtain $∠2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D E F G : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ A B G) (h4 : Sbtw ℝ C B E) (h5 : Sbtw ℝ B C F) (h6 : ∠ G B E = 120 * π / 180) : ∠ D C F = 120 * π / 180 := by
  have h7 : ∠ D C B = π - ∠ A B C := by
    unfold EuclideanGeometry.angle
    rw [h2, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
  linarith [EuclideanGeometry.angle_eq_angle_of_angle_eq_pi_of_angle_eq_pi h3.angle₁₂₃_eq_pi h4.angle₁₂₃_eq_pi, EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h5.angle₁₂₃_eq_pi]
<|/tool|>
<|A|>120°<|/A|><|endoftext|>
```

**Beside exemplars, stage 9.2** (STYLE.md §6.3). Design exemplars for the corrected sibling stage, not admissible data. Each lane block below is the verdict table of the sibling; §6.3 of this file gives the proof design.

```lane
stage: 9.2
lane: converse_parallel_check
tool: lean
kind: verdict
type: not parallel => label
type: parallel => label
op: corresponding_parallel_verdict(n1, n2)
```

```record
stage: 9.2
lane: converse_parallel_check
seed: 13
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-15: the converse, stated as `AffineSubspace.Parallel`
tokens: 941
---
A transversal meets line $l$ at $B$ and line $m$ at $C$. The corresponding angles are $60°$ at $B$ and $60°$ at $C$. Compute whether $l$ and $m$ are parallel.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B C F) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = 60 * π / 180) (h4 : ∠ D C F = 60 * π / 180) : line[ℝ, A, B].Parallel line[ℝ, C, D] := by
  have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
  have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
  have h7 : A ≠ B := fun h8 => h2.left_notMem (h8 ▸ left_mem_affineSpan_pair ℝ B C)
  have h8 : D ≠ C := fun h9 => h2.right_notMem (h9 ▸ right_mem_affineSpan_pair ℝ B C)
  have h9 : ∡ D C B = ∡ D C F + π := h1.oangle_eq_add_pi_right h8
  have h10 : ∡ A B C = ∡ D C F := by
    refine EuclideanGeometry.oangle_eq_of_angle_eq_of_sign_eq (by rw [h3, h4]) ?_
    have h11 := h2.oangle_sign_eq (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C)
    rw [EuclideanGeometry.oangle_rotate_sign C A B, ← EuclideanGeometry.oangle_swap₁₃_sign B A C, ← h11, ← EuclideanGeometry.oangle_rotate_sign B D C, h9, Real.Angle.sign_add_pi, neg_neg]
  unfold EuclideanGeometry.oangle at h9 h10
  rw [← neg_vsub_eq_vsub_rev C B, Orientation.oangle_neg_right _ (vsub_ne_zero.2 h8) (vsub_ne_zero.2 h1.left_ne.symm), add_left_inj, ← h10] at h9
  have h11 := positiveOrientation.oangle_add (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h1.left_ne.symm) (vsub_ne_zero.2 h8)
  rw [Orientation.oangle_rev _ (D -ᵥ C) (C -ᵥ B), h9, add_neg_cancel, eq_comm, Orientation.oangle_eq_zero_iff_sameRay] at h11
  obtain ⟨x, h12, h13⟩ := h11.exists_pos_left (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h8)
  rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair, ← neg_vsub_eq_vsub_rev D C, ← h13, ← neg_smul, Submodule.span_singleton_smul_eq (isUnit_iff_ne_zero.2 (by linarith))]
<|/tool|>
<|A|>parallel<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: converse_parallel_check
seed: 23
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-15: the old lane draws only equal angles, so the second angle is changed from 109° to 110° to show the negative polarity
tokens: 651
---
A transversal meets line $l$ at $B$ and line $m$ at $C$. The corresponding angles are $109°$ at $B$ and $110°$ at $C$. Give whether $l$ and $m$ are parallel.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B C F) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = 109 * π / 180) (h4 : ∠ D C F = 110 * π / 180) : ¬ line[ℝ, A, B].Parallel line[ℝ, C, D] := by
  intro h5
  rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair] at h5
  obtain ⟨r, h6⟩ := Submodule.mem_span_singleton.1 (h5 ▸ Submodule.mem_span_singleton_self (C -ᵥ D))
  have h7 : D -ᵥ C = (-r) • (A -ᵥ B) := by rw [neg_smul, h6, neg_vsub_eq_vsub_rev]
  rcases lt_trichotomy (-r) 0 with h8 | h8 | h8
  · have h9 := AffineSubspace.sOppSide_smul_vsub_vadd_left h2.left_notMem (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C) h8
    rw [← h7, vsub_vadd] at h9
    exact h2.not_sOppSide h9.symm
  · rw [h8, zero_smul, vsub_eq_zero_iff_eq] at h7
    exact h2.right_notMem (h7 ▸ right_mem_affineSpan_pair ℝ B C)
  · have h9 : ∠ D C B = π - ∠ A B C := by
      unfold EuclideanGeometry.angle
      rw [h7, InnerProductGeometry.angle_smul_left_of_pos _ _ h8, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h1.angle₁₂₃_eq_pi, Real.pi_pos]
<|/tool|>
<|A|>not parallel<|/A|><|endoftext|>
```

```lane
stage: 9.2
lane: reject_parallel_claim
tool: lean
kind: verdict
type: not parallel => label
type: parallel => label
op: corresponding_parallel_verdict(n1, n2)
```

```record
stage: 9.2
lane: reject_parallel_claim
seed: 7
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-14, B-15: one template for both verdicts; "Compute the claim" is replaced by a verb that fits
tokens: 647
---
A transversal meets line $l$ at $B$ and line $m$ at $C$. The corresponding angles are $45°$ at $B$ and $46°$ at $C$. Compute whether $l$ and $m$ are parallel.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B C F) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = 45 * π / 180) (h4 : ∠ D C F = 46 * π / 180) : ¬ line[ℝ, A, B].Parallel line[ℝ, C, D] := by
  intro h5
  rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair] at h5
  obtain ⟨r, h6⟩ := Submodule.mem_span_singleton.1 (h5 ▸ Submodule.mem_span_singleton_self (C -ᵥ D))
  have h7 : D -ᵥ C = (-r) • (A -ᵥ B) := by rw [neg_smul, h6, neg_vsub_eq_vsub_rev]
  rcases lt_trichotomy (-r) 0 with h8 | h8 | h8
  · have h9 := AffineSubspace.sOppSide_smul_vsub_vadd_left h2.left_notMem (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C) h8
    rw [← h7, vsub_vadd] at h9
    exact h2.not_sOppSide h9.symm
  · rw [h8, zero_smul, vsub_eq_zero_iff_eq] at h7
    exact h2.right_notMem (h7 ▸ right_mem_affineSpan_pair ℝ B C)
  · have h9 : ∠ D C B = π - ∠ A B C := by
      unfold EuclideanGeometry.angle
      rw [h7, InnerProductGeometry.angle_smul_left_of_pos _ _ h8, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h1.angle₁₂₃_eq_pi, Real.pi_pos]
<|/tool|>
<|A|>not parallel<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: reject_parallel_claim
seed: 16
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-15: the old lane draws only unequal angles, so 2° is changed to 1° to show the positive polarity
tokens: 937
---
A transversal meets line $l$ at $B$ and line $m$ at $C$. The corresponding angles are $1°$ at $B$ and $1°$ at $C$. Compute whether $l$ and $m$ are parallel.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B C F) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = 1 * π / 180) (h4 : ∠ D C F = 1 * π / 180) : line[ℝ, A, B].Parallel line[ℝ, C, D] := by
  have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
  have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
  have h7 : A ≠ B := fun h8 => h2.left_notMem (h8 ▸ left_mem_affineSpan_pair ℝ B C)
  have h8 : D ≠ C := fun h9 => h2.right_notMem (h9 ▸ right_mem_affineSpan_pair ℝ B C)
  have h9 : ∡ D C B = ∡ D C F + π := h1.oangle_eq_add_pi_right h8
  have h10 : ∡ A B C = ∡ D C F := by
    refine EuclideanGeometry.oangle_eq_of_angle_eq_of_sign_eq (by rw [h3, h4]) ?_
    have h11 := h2.oangle_sign_eq (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C)
    rw [EuclideanGeometry.oangle_rotate_sign C A B, ← EuclideanGeometry.oangle_swap₁₃_sign B A C, ← h11, ← EuclideanGeometry.oangle_rotate_sign B D C, h9, Real.Angle.sign_add_pi, neg_neg]
  unfold EuclideanGeometry.oangle at h9 h10
  rw [← neg_vsub_eq_vsub_rev C B, Orientation.oangle_neg_right _ (vsub_ne_zero.2 h8) (vsub_ne_zero.2 h1.left_ne.symm), add_left_inj, ← h10] at h9
  have h11 := positiveOrientation.oangle_add (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h1.left_ne.symm) (vsub_ne_zero.2 h8)
  rw [Orientation.oangle_rev _ (D -ᵥ C) (C -ᵥ B), h9, add_neg_cancel, eq_comm, Orientation.oangle_eq_zero_iff_sameRay] at h11
  obtain ⟨x, h12, h13⟩ := h11.exists_pos_left (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h8)
  rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair, ← neg_vsub_eq_vsub_rev D C, ← h13, ← neg_smul, Submodule.span_singleton_smul_eq (isUnit_iff_ne_zero.2 (by linarith))]
<|/tool|>
<|A|>parallel<|/A|><|endoftext|>
```

```lane
stage: 9.2
lane: same_side_converse
tool: lean
kind: verdict
type: not parallel => label
type: parallel => label
op: same_side_parallel_verdict(n1, n2)
```

```record
stage: 9.2
lane: same_side_converse
seed: 5
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-15: the converse, stated as `AffineSubspace.Parallel`
tokens: 1291
---
A transversal meets line $l$ at $B$ and line $m$ at $C$. The same-side interior angles are $177°$ at $B$ and $3°$ at $C$. Work out whether $l$ and $m$ are parallel.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : line[ℝ, B, C].SSameSide A D) (h2 : ∠ A B C = 177 * π / 180) (h3 : ∠ B C D = 3 * π / 180) : line[ℝ, A, B].Parallel line[ℝ, C, D] := by
  rcases eq_or_ne B C with h4 | h4
  · subst h4
    have h5 : A ≠ B := fun h6 => h1.left_notMem (h6 ▸ left_mem_affineSpan_pair ℝ B B)
    have h6 : D ≠ B := fun h7 => h1.right_notMem (h7 ▸ right_mem_affineSpan_pair ℝ B B)
    obtain ⟨p, h7, h8⟩ := ((AffineSubspace.wSameSide_iff_exists_left (left_mem_affineSpan_pair ℝ B B)).1 h1.wSameSide).resolve_left h1.left_notMem
    rw [Set.pair_eq_singleton, AffineSubspace.mem_affineSpan_singleton] at h7
    subst h7
    obtain ⟨x, h9, h10⟩ := h8.exists_pos_left (vsub_ne_zero.2 h5) (vsub_ne_zero.2 h6)
    rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair, ← neg_vsub_eq_vsub_rev D p, ← h10, ← neg_smul, Submodule.span_singleton_smul_eq (isUnit_iff_ne_zero.2 (by linarith))]
  have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
  have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
  have h7 : A ≠ B := fun h8 => h1.left_notMem (h8 ▸ left_mem_affineSpan_pair ℝ B C)
  have h8 : D ≠ C := fun h9 => h1.right_notMem (h9 ▸ right_mem_affineSpan_pair ℝ B C)
  have h9 := h1.oangle_sign_eq (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C)
  rw [← EuclideanGeometry.oangle_rotate_sign B D C, ← EuclideanGeometry.oangle_rotate_sign B A C, ← EuclideanGeometry.oangle_rotate_sign A C B] at h9
  unfold EuclideanGeometry.oangle at h9
  unfold EuclideanGeometry.angle at h2 h3
  rw [← neg_vsub_eq_vsub_rev C B, Orientation.oangle_neg_right _ (vsub_ne_zero.2 h8) (vsub_ne_zero.2 h4.symm), Real.Angle.sign_add_pi, Orientation.oangle_rev _ (C -ᵥ B) (D -ᵥ C), Real.Angle.sign_neg, neg_neg] at h9
  rw [← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_left] at h3
  have h10 := positiveOrientation.oangle_eq_of_angle_eq_of_sign_eq (by rw [InnerProductGeometry.angle_comm] at h2; linarith) h9.symm
  have h11 := positiveOrientation.oangle_add (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h4.symm) (vsub_ne_zero.2 h8)
  rw [Orientation.oangle_rev _ (C -ᵥ B) (A -ᵥ B), h10, neg_add_cancel, eq_comm, Orientation.oangle_eq_zero_iff_sameRay] at h11
  obtain ⟨x, h12, h13⟩ := h11.exists_pos_left (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h8)
  rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair, ← neg_vsub_eq_vsub_rev D C, ← h13, ← neg_smul, Submodule.span_singleton_smul_eq (isUnit_iff_ne_zero.2 (by linarith))]
<|/tool|>
<|A|>parallel<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: same_side_converse
seed: 6
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-15: the old lane draws only supplementary pairs, so 170° is changed to 171° to show the negative polarity
tokens: 609
---
A transversal meets line $l$ at $B$ and line $m$ at $C$. The same-side interior angles are $10°$ at $B$ and $171°$ at $C$. Recover whether $l$ and $m$ are parallel.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : line[ℝ, B, C].SSameSide A D) (h2 : ∠ A B C = 10 * π / 180) (h3 : ∠ B C D = 171 * π / 180) : ¬ line[ℝ, A, B].Parallel line[ℝ, C, D] := by
  intro h4
  rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair] at h4
  obtain ⟨r, h5⟩ := Submodule.mem_span_singleton.1 (h4 ▸ Submodule.mem_span_singleton_self (C -ᵥ D))
  have h6 : D -ᵥ C = (-r) • (A -ᵥ B) := by rw [neg_smul, h5, neg_vsub_eq_vsub_rev]
  rcases lt_trichotomy (-r) 0 with h7 | h7 | h7
  · have h8 := AffineSubspace.sOppSide_smul_vsub_vadd_left h1.left_notMem (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C) h7
    rw [← h6, vsub_vadd] at h8
    exact h1.not_sOppSide h8.symm
  · rw [h7, zero_smul, vsub_eq_zero_iff_eq] at h6
    exact h1.right_notMem (h6 ▸ right_mem_affineSpan_pair ℝ B C)
  · have h8 : ∠ B C D = π - ∠ A B C := by
      unfold EuclideanGeometry.angle
      rw [h6, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_pos _ _ h7, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
    linarith [Real.pi_pos]
<|/tool|>
<|A|>not parallel<|/A|><|endoftext|>
```

```lane
stage: 9.2
lane: reject_same_side_sum
tool: lean
kind: verdict
type: not parallel => label
type: parallel => label
op: same_side_parallel_verdict(n1, n2)
```

```record
stage: 9.2
lane: reject_same_side_sum
seed: 19
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-14, B-15: one template for both verdicts
tokens: 607
---
A transversal meets line $l$ at $B$ and line $m$ at $C$. The same-side interior angles are $178°$ at $B$ and $1°$ at $C$. Work out whether $l$ and $m$ are parallel.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : line[ℝ, B, C].SSameSide A D) (h2 : ∠ A B C = 178 * π / 180) (h3 : ∠ B C D = 1 * π / 180) : ¬ line[ℝ, A, B].Parallel line[ℝ, C, D] := by
  intro h4
  rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair] at h4
  obtain ⟨r, h5⟩ := Submodule.mem_span_singleton.1 (h4 ▸ Submodule.mem_span_singleton_self (C -ᵥ D))
  have h6 : D -ᵥ C = (-r) • (A -ᵥ B) := by rw [neg_smul, h5, neg_vsub_eq_vsub_rev]
  rcases lt_trichotomy (-r) 0 with h7 | h7 | h7
  · have h8 := AffineSubspace.sOppSide_smul_vsub_vadd_left h1.left_notMem (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C) h7
    rw [← h6, vsub_vadd] at h8
    exact h1.not_sOppSide h8.symm
  · rw [h7, zero_smul, vsub_eq_zero_iff_eq] at h6
    exact h1.right_notMem (h6 ▸ right_mem_affineSpan_pair ℝ B C)
  · have h8 : ∠ B C D = π - ∠ A B C := by
      unfold EuclideanGeometry.angle
      rw [h6, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_pos _ _ h7, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
    linarith [Real.pi_pos]
<|/tool|>
<|A|>not parallel<|/A|><|endoftext|>
```

```record
stage: 9.2
lane: reject_same_side_sum
seed: 27
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-15: the old lane draws only non-supplementary pairs, so 59° is changed to 60° to show the positive polarity
tokens: 1293
---
A transversal meets line $l$ at $B$ and line $m$ at $C$. The same-side interior angles are $120°$ at $B$ and $60°$ at $C$. Work out whether $l$ and $m$ are parallel.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : line[ℝ, B, C].SSameSide A D) (h2 : ∠ A B C = 120 * π / 180) (h3 : ∠ B C D = 60 * π / 180) : line[ℝ, A, B].Parallel line[ℝ, C, D] := by
  rcases eq_or_ne B C with h4 | h4
  · subst h4
    have h5 : A ≠ B := fun h6 => h1.left_notMem (h6 ▸ left_mem_affineSpan_pair ℝ B B)
    have h6 : D ≠ B := fun h7 => h1.right_notMem (h7 ▸ right_mem_affineSpan_pair ℝ B B)
    obtain ⟨p, h7, h8⟩ := ((AffineSubspace.wSameSide_iff_exists_left (left_mem_affineSpan_pair ℝ B B)).1 h1.wSameSide).resolve_left h1.left_notMem
    rw [Set.pair_eq_singleton, AffineSubspace.mem_affineSpan_singleton] at h7
    subst h7
    obtain ⟨x, h9, h10⟩ := h8.exists_pos_left (vsub_ne_zero.2 h5) (vsub_ne_zero.2 h6)
    rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair, ← neg_vsub_eq_vsub_rev D p, ← h10, ← neg_smul, Submodule.span_singleton_smul_eq (isUnit_iff_ne_zero.2 (by linarith))]
  have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
  have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
  have h7 : A ≠ B := fun h8 => h1.left_notMem (h8 ▸ left_mem_affineSpan_pair ℝ B C)
  have h8 : D ≠ C := fun h9 => h1.right_notMem (h9 ▸ right_mem_affineSpan_pair ℝ B C)
  have h9 := h1.oangle_sign_eq (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C)
  rw [← EuclideanGeometry.oangle_rotate_sign B D C, ← EuclideanGeometry.oangle_rotate_sign B A C, ← EuclideanGeometry.oangle_rotate_sign A C B] at h9
  unfold EuclideanGeometry.oangle at h9
  unfold EuclideanGeometry.angle at h2 h3
  rw [← neg_vsub_eq_vsub_rev C B, Orientation.oangle_neg_right _ (vsub_ne_zero.2 h8) (vsub_ne_zero.2 h4.symm), Real.Angle.sign_add_pi, Orientation.oangle_rev _ (C -ᵥ B) (D -ᵥ C), Real.Angle.sign_neg, neg_neg] at h9
  rw [← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_left] at h3
  have h10 := positiveOrientation.oangle_eq_of_angle_eq_of_sign_eq (by rw [InnerProductGeometry.angle_comm] at h2; linarith) h9.symm
  have h11 := positiveOrientation.oangle_add (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h4.symm) (vsub_ne_zero.2 h8)
  rw [Orientation.oangle_rev _ (C -ᵥ B) (A -ᵥ B), h10, neg_add_cancel, eq_comm, Orientation.oangle_eq_zero_iff_sameRay] at h11
  obtain ⟨x, h12, h13⟩ := h11.exists_pos_left (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h8)
  rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair, ← neg_vsub_eq_vsub_rev D C, ← h13, ← neg_smul, Submodule.span_singleton_smul_eq (isUnit_iff_ne_zero.2 (by linarith))]
<|/tool|>
<|A|>parallel<|/A|><|endoftext|>
```

### 5.3 Stage 9.3, isosceles triangles

**apex_from_exterior** (9.3). The exterior angle at `B` extends `AB` through `B` to `D` (the same rule as 9.1). Proof: linear pair, pons asinorum, angle sum. Conclusion template: `∠ B A C = ?v * π / 180`.

```lane
stage: 9.3
lane: apex_from_exterior
tool: lean
kind: value
type: int
hole-type: ℝ
op: apex_from_exterior(n1)
```

```record
stage: 9.3
lane: apex_from_exterior
seed: 1
source: sampler
tool: lean
kind: value
tokens: 265
---
In isosceles △ABC with $AB=AC$, exterior angle at $B$ is $171°$. Solve for $∠A$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : Sbtw ℝ A B D) (h4 : ∠ C B D = 171 * π / 180) : ∠ B A C = 162 * π / 180 := by
  linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h3.angle₁₂₃_eq_pi, EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm C B A, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>162°<|/A|><|endoftext|>
```

```record
stage: 9.3
lane: apex_from_exterior
seed: 143
source: sampler
tool: lean
kind: value
tokens: 265
---
In isosceles △ABC with $AB=AC$, exterior angle at $B$ is $169°$. Recover $∠A$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : Sbtw ℝ A B D) (h4 : ∠ C B D = 169 * π / 180) : ∠ B A C = 158 * π / 180 := by
  linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h3.angle₁₂₃_eq_pi, EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm C B A, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>158°<|/A|><|endoftext|>
```

**base_from_vertex** (9.3). "The base angles" is plural, so the conclusion is the conjunction of both base angles with one hole value (C-15). Conclusion template: `∠ A B C = ?v * π / 180 ∧ ∠ A C B = ?v * π / 180`. A radian draw writes its angles as the question does (`π / 4`, `5 * π / 6`), and `?v * π / 180` becomes `?v`, the radian term; `type: expr`.

```lane
stage: 9.3
lane: base_from_vertex
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search(r'\dπ', q) => base_from_vertex_kpi(n1, n2)
op: search('π', q) => base_from_vertex_pi(n1)
op: search('°', q) => base_from_vertex(n1)
```

```record
stage: 9.3
lane: base_from_vertex
seed: 2
source: sampler
tool: lean
kind: value
tokens: 220
---
In isosceles △ABC with $AB=AC$, $∠A=134°$. Obtain the base angles.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ B A C = 134 * π / 180) : ∠ A B C = 23 * π / 180 ∧ ∠ A C B = 23 * π / 180 := by
  constructor <;> linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>23°<|/A|><|endoftext|>
```

```record
stage: 9.3
lane: base_from_vertex
seed: 364
source: sampler
tool: lean
kind: value
tokens: 205
---
In isosceles △ABC with $AB=AC$, $∠A=2π/3$. Work out the base angles.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ B A C = 2 * π / 3) : ∠ A B C = π / 6 ∧ ∠ A C B = π / 6 := by
  constructor <;> linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>π/6<|/A|><|endoftext|>
```

```record
stage: 9.3
lane: base_from_vertex
seed: 287
source: sampler
tool: lean
kind: value
tokens: 221
---
In isosceles △ABC with $AB=AC$, $∠A=160°$. Recover the base angles.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ B A C = 160 * π / 180) : ∠ A B C = 10 * π / 180 ∧ ∠ A C B = 10 * π / 180 := by
  constructor <;> linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>10°<|/A|><|endoftext|>
```

**base_from_other_base** (9.3). Claim-echo (the answer equals the given); no angle-sum step, so no `A ≠ B`. Conclusion template: `∠ A B C = ?v * π / 180`. A radian draw writes its angles as the question does (`π / 4`, `5 * π / 6`), and `?v * π / 180` becomes `?v`, the radian term; `type: expr`.

```lane
stage: 9.3
lane: base_from_other_base
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('π', q) => base_from_other_base_pi(n1)
op: search('°', q) => base_from_other_base(n1)
```

```record
stage: 9.3
lane: base_from_other_base
seed: 3
source: sampler
tool: lean
kind: value
tokens: 146
---
In isosceles △ABC, $AB=AC$ and $∠C=78°$. Find $∠B$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = dist A C) (h2 : ∠ A C B = 78 * π / 180) : ∠ A B C = 78 * π / 180 := by
  linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h1]
<|/tool|>
<|A|>78°<|/A|><|endoftext|>
```

```record
stage: 9.3
lane: base_from_other_base
seed: 26
source: sampler
tool: lean
kind: value
tokens: 134
---
In isosceles △ABC, $AB=AC$ and $∠C=π/6$. Give $∠B$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = dist A C) (h2 : ∠ A C B = π / 6) : ∠ A B C = π / 6 := by
  linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h1]
<|/tool|>
<|A|>π/6<|/A|><|endoftext|>
```

```record
stage: 9.3
lane: base_from_other_base
seed: 120
source: sampler
tool: lean
kind: value
tokens: 146
---
In isosceles △ABC, $AB=AC$ and $∠C=89°$. Find $∠B$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = dist A C) (h2 : ∠ A C B = 89 * π / 180) : ∠ A B C = 89 * π / 180 := by
  linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h1]
<|/tool|>
<|A|>89°<|/A|><|endoftext|>
```

**vertex_from_base** (9.3). Pons asinorum plus the angle sum. Conclusion template: `∠ B A C = ?v * π / 180`. A radian draw writes its angles as the question does (`π / 4`, `5 * π / 6`), and `?v * π / 180` becomes `?v`, the radian term; `type: expr`.

```lane
stage: 9.3
lane: vertex_from_base
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('π', q) => vertex_from_base_pi(n1)
op: search('°', q) => vertex_from_base(n1)
```

```record
stage: 9.3
lane: vertex_from_base
seed: 6
source: sampler
tool: lean
kind: value
tokens: 197
---
In isosceles △ABC with $AB=AC$, $∠B=1°$. Compute $∠A$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ A B C = 1 * π / 180) : ∠ B A C = 178 * π / 180 := by
  linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>178°<|/A|><|endoftext|>
```

```record
stage: 9.3
lane: vertex_from_base
seed: 70
source: sampler
tool: lean
kind: value
tokens: 189
---
In isosceles △ABC with $AB=AC$, $∠B=π/6$. Obtain $∠A$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ A B C = π / 6) : ∠ B A C = 2 * π / 3 := by
  linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>2π/3<|/A|><|endoftext|>
```

```record
stage: 9.3
lane: vertex_from_base
seed: 37
source: sampler
tool: lean
kind: value
tokens: 195
---
In isosceles △ABC with $AB=AC$, $∠B=89°$. Determine $∠A$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ A B C = 89 * π / 180) : ∠ B A C = 2 * π / 180 := by
  linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>2°<|/A|><|endoftext|>
```

```record
stage: 9.3
lane: vertex_from_base
seed: 241
source: sampler
tool: lean
kind: value
tokens: 199
---
In isosceles △ABC with $AB=AC$, $∠B=30°$. Obtain $∠A$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ A B C = 30 * π / 180) : ∠ B A C = 120 * π / 180 := by
  linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>120°<|/A|><|endoftext|>
```

**near_flat_vertex** (9.3). The question names no points: apex `A`, `AB = AC`. The same template and proof as `base_from_vertex`. Conclusion template: `∠ A B C = ?v * π / 180 ∧ ∠ A C B = ?v * π / 180`.

```lane
stage: 9.3
lane: near_flat_vertex
tool: lean
kind: value
type: int
hole-type: ℝ
op: base_from_vertex(n1)
```

```record
stage: 9.3
lane: near_flat_vertex
seed: 9
source: sampler
tool: lean
kind: value
tokens: 212
---
An isosceles triangle has a near-flat apex angle $4°$. Give the equal base angles.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ B A C = 4 * π / 180) : ∠ A B C = 88 * π / 180 ∧ ∠ A C B = 88 * π / 180 := by
  constructor <;> linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>88°<|/A|><|endoftext|>
```

```record
stage: 9.3
lane: near_flat_vertex
seed: 286
source: sampler
tool: lean
kind: value
tokens: 212
---
An isosceles triangle has a near-flat apex angle $2°$. Find the equal base angles.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ B A C = 2 * π / 180) : ∠ A B C = 89 * π / 180 ∧ ∠ A C B = 89 * π / 180 := by
  constructor <;> linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>89°<|/A|><|endoftext|>
```

**Beside exemplars, stage 9.3** (STYLE.md §6.3). Design exemplars for the corrected sibling stage, not admissible data. Each lane block below is the verdict table of the sibling; §6.3 of this file gives the proof design.

```lane
stage: 9.3
lane: validate_isosceles_angles
tool: lean
kind: verdict
type: consistent isosceles angles => label
type: reject isosceles claim => label
op: isosceles_angles_verdict(n1, n2, n3)
```

```record
stage: 9.3
lane: validate_isosceles_angles
seed: 23
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-2, B-16: the question names the vertex of each angle
tokens: 503
---
A triangle with $AB=AC$ is claimed to have $∠A=28°$, $∠B=76°$, and $∠C=76°$. Give whether the claim is consistent.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = 28 * π / 180 ∧ ∠ A B C = 76 * π / 180 ∧ ∠ A C B = 76 * π / 180 := by
  have h1 : ∀ x : ℝ, 0 < x → x < π → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = x := by
    intro x h2 h3
    refine ⟨0, !₂[1, 0], !₂[Real.cos x, Real.sin x], Ne.symm (by simp), by simp [EuclideanSpace.dist_eq, Fin.sum_univ_two], ?_⟩
    rw [EuclideanGeometry.angle, InnerProductGeometry.angle]
    simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two, Real.arccos_cos h2.le h3.le]
  obtain ⟨A, B, C, h4, h5, h6⟩ := h1 (28 * π / 180) (by positivity) (by linarith [Real.pi_pos])
  exact ⟨A, B, C, h4, h5, h6, by constructor <;> linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h5, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h4.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C]⟩
<|/tool|>
<|A|>consistent isosceles angles<|/A|><|endoftext|>
```

```record
stage: 9.3
lane: validate_isosceles_angles
seed: 13
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-16: the old lane draws only consistent instances, so the base angles 84°, 84° are changed to 83°, 85° to show the reject polarity
tokens: 267
---
A triangle with $AB=AC$ is claimed to have $∠A=12°$, $∠B=83°$, and $∠C=85°$. Compute whether the claim is consistent.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ¬ ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = 12 * π / 180 ∧ ∠ A B C = 83 * π / 180 ∧ ∠ A C B = 85 * π / 180 := by
  rintro ⟨A, B, C, h1, h2, h3, h4, h5⟩
  linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C, Real.pi_pos]
<|/tool|>
<|A|>reject isosceles claim<|/A|><|endoftext|>
```

```lane
stage: 9.3
lane: reject_isosceles_angles
tool: lean
kind: verdict
type: consistent isosceles angles => label
type: reject isosceles claim => label
op: isosceles_angles_verdict(n1, n2, n3)
```

```record
stage: 9.3
lane: reject_isosceles_angles
seed: 7
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-16: the old question gives only the base angles; the apex 119° is added so the sibling states all three
tokens: 269
---
A triangle with $AB=AC$ is claimed to have $∠A=119°$, $∠B=30°$, and $∠C=31°$. Compute whether the claim is consistent.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ¬ ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = 119 * π / 180 ∧ ∠ A B C = 30 * π / 180 ∧ ∠ A C B = 31 * π / 180 := by
  rintro ⟨A, B, C, h1, h2, h3, h4, h5⟩
  linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C, Real.pi_pos]
<|/tool|>
<|A|>reject isosceles claim<|/A|><|endoftext|>
```

```record
stage: 9.3
lane: reject_isosceles_angles
seed: 16
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-2, B-16: the old lane draws only reject instances, so the base angles 2°, 3° are changed to 2°, 2° and the apex 176° is added
tokens: 502
---
A triangle with $AB=AC$ is claimed to have $∠A=176°$, $∠B=2°$, and $∠C=2°$. Compute whether the claim is consistent.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = 176 * π / 180 ∧ ∠ A B C = 2 * π / 180 ∧ ∠ A C B = 2 * π / 180 := by
  have h1 : ∀ x : ℝ, 0 < x → x < π → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = x := by
    intro x h2 h3
    refine ⟨0, !₂[1, 0], !₂[Real.cos x, Real.sin x], Ne.symm (by simp), by simp [EuclideanSpace.dist_eq, Fin.sum_univ_two], ?_⟩
    rw [EuclideanGeometry.angle, InnerProductGeometry.angle]
    simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two, Real.arccos_cos h2.le h3.le]
  obtain ⟨A, B, C, h4, h5, h6⟩ := h1 (176 * π / 180) (by positivity) (by linarith [Real.pi_pos])
  exact ⟨A, B, C, h4, h5, h6, by constructor <;> linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h5, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h4.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C]⟩
<|/tool|>
<|A|>consistent isosceles angles<|/A|><|endoftext|>
```

### 5.4 Stage 9.4, right-triangle altitude

**recover_hypotenuse_segment** (9.4). Right angle at `C`, foot `D`, `Sbtw ℝ A D B`; "one hypotenuse segment" is `AD`, the other is `BD`. Proof: three Pythagoras instances and `AB = AD + DB`, closed by `nlinarith`. Conclusion template: `dist B D = ?v`.

```lane
stage: 9.4
lane: recover_hypotenuse_segment
tool: lean
kind: value
type: int
hole-type: ℝ
op: altitude_other_segment(n1, n2)
```

```record
stage: 9.4
lane: recover_hypotenuse_segment
seed: 1
source: sampler
tool: lean
kind: value
tokens: 432
---
A right-triangle altitude to the hypotenuse is $12$ and one hypotenuse segment is $9$. Solve for the other segment.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist C D = 12) (h5 : dist A D = 9) : dist B D = 16 := by
  have h6 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h10 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h7, h8, h9, h10, dist_nonneg (x := B) (y := D)]
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

```record
stage: 9.4
lane: recover_hypotenuse_segment
seed: 270
source: sampler
tool: lean
kind: value
tokens: 440
---
A right-triangle altitude to the hypotenuse is $100$ and one hypotenuse segment is $100$. Solve for the other segment.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist C D = 100) (h5 : dist A D = 100) : dist B D = 100 := by
  have h6 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h10 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h7, h8, h9, h10, dist_nonneg (x := B) (y := D)]
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 9.4
lane: recover_hypotenuse_segment
seed: 118
source: sampler
tool: lean
kind: value
tokens: 439
---
A right-triangle altitude to the hypotenuse is $100$ and one hypotenuse segment is $100$. Give the other segment.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist C D = 100) (h5 : dist A D = 100) : dist B D = 100 := by
  have h6 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h10 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h7, h8, h9, h10, dist_nonneg (x := B) (y := D)]
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

**altitude_geometric_mean** (9.4). The same configuration; the segments are `AD`, `BD` in question order; the altitude is `CD`. The `dist_nonneg` hint picks the positive root. Conclusion template: `dist C D = ?v`.

```lane
stage: 9.4
lane: altitude_geometric_mean
tool: lean
kind: value
type: int
hole-type: ℝ
op: altitude_geometric_mean(n1, n2)
```

```record
stage: 9.4
lane: altitude_geometric_mean
seed: 2
source: sampler
tool: lean
kind: value
tokens: 421
---
Right triangle altitude splits hypotenuse into $9$ and $16$. Recover the altitude.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = 9) (h5 : dist B D = 16) : dist C D = 12 := by
  have h6 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h10 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h7, h8, h9, h10, dist_nonneg (x := C) (y := D)]
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```record
stage: 9.4
lane: altitude_geometric_mean
seed: 19
source: sampler
tool: lean
kind: value
tokens: 429
---
Right triangle altitude splits hypotenuse into $10$ and $1,000$. Find the altitude.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = 10) (h5 : dist B D = 1000) : dist C D = 100 := by
  have h6 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h10 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h7, h8, h9, h10, dist_nonneg (x := C) (y := D)]
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 9.4
lane: altitude_geometric_mean
seed: 287
source: sampler
tool: lean
kind: value
tokens: 429
---
Right triangle altitude splits hypotenuse into $100$ and $100$. What is the altitude.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = 100) (h5 : dist B D = 100) : dist C D = 100 := by
  have h6 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h10 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h7, h8, h9, h10, dist_nonneg (x := C) (y := D)]
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

**leg_projection** (9.4). "The leg adjacent to" the first segment `AD` is `AC`. Conclusion template: `dist A C = ?v`.

```lane
stage: 9.4
lane: leg_projection
tool: lean
kind: value
type: int
hole-type: ℝ
op: altitude_leg_first(n1, n2)
```

```record
stage: 9.4
lane: leg_projection
seed: 6
source: sampler
tool: lean
kind: value
tokens: 434
---
Right triangle altitude splits hypotenuse into $250$ and $750$. Compute the leg adjacent to $250$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = 250) (h5 : dist B D = 750) : dist A C = 500 := by
  have h6 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h10 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h7, h8, h9, h10, dist_nonneg (x := A) (y := C)]
<|/tool|>
<|A|>500<|/A|><|endoftext|>
```

```record
stage: 9.4
lane: leg_projection
seed: 372
source: sampler
tool: lean
kind: value
tokens: 434
---
Right triangle altitude splits hypotenuse into $100$ and $300$. Compute the leg adjacent to $100$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = 100) (h5 : dist B D = 300) : dist A C = 200 := by
  have h6 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h10 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h7, h8, h9, h10, dist_nonneg (x := A) (y := C)]
<|/tool|>
<|A|>200<|/A|><|endoftext|>
```

**solve_other_leg_projection** (9.4). "The leg adjacent to the second segment" `BD` is `BC`. Conclusion template: `dist B C = ?v`.

```lane
stage: 9.4
lane: solve_other_leg_projection
tool: lean
kind: value
type: int
hole-type: ℝ
op: altitude_leg_second(n1, n2)
```

```record
stage: 9.4
lane: solve_other_leg_projection
seed: 7
source: sampler
tool: lean
kind: value
tokens: 426
---
Right triangle altitude cuts the hypotenuse into $16$ and $9$. Calculate the leg adjacent to the second segment.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = 16) (h5 : dist B D = 9) : dist B C = 15 := by
  have h6 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h10 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h7, h8, h9, h10, dist_nonneg (x := B) (y := C)]
<|/tool|>
<|A|>15<|/A|><|endoftext|>
```

```record
stage: 9.4
lane: solve_other_leg_projection
seed: 16
source: sampler
tool: lean
kind: value
tokens: 435
---
Right triangle altitude cuts the hypotenuse into $300$ and $100$. What is the leg adjacent to the second segment.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = 300) (h5 : dist B D = 100) : dist B C = 200 := by
  have h6 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h10 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h7, h8, h9, h10, dist_nonneg (x := B) (y := C)]
<|/tool|>
<|A|>200<|/A|><|endoftext|>
```

```record
stage: 9.4
lane: solve_other_leg_projection
seed: 389
source: sampler
tool: lean
kind: value
tokens: 434
---
Right triangle altitude cuts the hypotenuse into $300$ and $100$. Obtain the leg adjacent to the second segment.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = 300) (h5 : dist B D = 100) : dist B C = 200 := by
  have h6 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h10 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h7, h8, h9, h10, dist_nonneg (x := B) (y := C)]
<|/tool|>
<|A|>200<|/A|><|endoftext|>
```

**equal_segment_boundary** (9.4). "Bisects it into two segments of s" is `dist A D = s` and `dist B D = s`; the altitude is `CD`. Conclusion template: `dist C D = ?v`.

```lane
stage: 9.4
lane: equal_segment_boundary
tool: lean
kind: value
type: int
hole-type: ℝ
op: altitude_geometric_mean(n1, n1)
```

```record
stage: 9.4
lane: equal_segment_boundary
seed: 17
source: sampler
tool: lean
kind: value
tokens: 426
---
The altitude to a right triangle's hypotenuse bisects it into two segments of $25$. Calculate the altitude.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = 25) (h5 : dist B D = 25) : dist C D = 25 := by
  have h6 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h10 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h7, h8, h9, h10, dist_nonneg (x := C) (y := D)]
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

```record
stage: 9.4
lane: equal_segment_boundary
seed: 44
source: sampler
tool: lean
kind: value
tokens: 431
---
The altitude to a right triangle's hypotenuse bisects it into two segments of $100$. Calculate the altitude.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = 100) (h5 : dist B D = 100) : dist C D = 100 := by
  have h6 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h10 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h7, h8, h9, h10, dist_nonneg (x := C) (y := D)]
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 9.4
lane: equal_segment_boundary
seed: 202
source: sampler
tool: lean
kind: value
tokens: 431
---
The altitude to a right triangle's hypotenuse bisects it into two segments of $100$. Determine the altitude.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = 100) (h5 : dist B D = 100) : dist C D = 100 := by
  have h6 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h10 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h7, h8, h9, h10, dist_nonneg (x := C) (y := D)]
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

**Beside exemplars, stage 9.4** (STYLE.md §6.3). Design exemplars for the corrected sibling stage, not admissible data. Each lane block below is the verdict table of the sibling; §6.3 of this file gives the proof design.

```lane
stage: 9.4
lane: validate_altitude
tool: lean
kind: verdict
type: reject altitude claim => label
type: valid altitude => label
op: altitude_verdict(n1, n2, n3)
```

```record
stage: 9.4
lane: validate_altitude
seed: 3
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-2: the valid polarity is an ∃ proved by a rational witness
tokens: 415
---
The altitude to the hypotenuse of a right triangle cuts it into segments $100$ and $100$. Find whether an altitude of $100$ is possible.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = 100 ∧ dist B D = 100 ∧ dist C D = 100 := by
  refine ⟨!₂[-100, 0], !₂[100, 0], !₂[0, 100], 0, ?_, ⟨⟨100 / 200, ⟨by norm_num, by norm_num⟩, ?_⟩, ?_, ?_⟩, ?_, ?_, ?_, ?_⟩
  all_goals first
    | rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]; norm_num [PiLp.inner_apply, Fin.sum_univ_two]
    | ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]
    | intro h1; simpa using congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h1
    | rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]; norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>valid altitude<|/A|><|endoftext|>
```

```record
stage: 9.4
lane: validate_altitude
seed: 4
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane draws only valid instances, so the altitude 50 is changed to 51 to show the reject polarity
tokens: 458
---
The altitude to the hypotenuse of a right triangle cuts it into segments $25$ and $100$. Find whether an altitude of $51$ is possible.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = 25 ∧ dist B D = 100 ∧ dist C D = 51 := by
  rintro ⟨A, B, C, D, h1, h2, h3, h4, h5, h6⟩
  have h7 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h7
  have h10 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h11 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h8, h9, h10, h11, dist_comm D B]
<|/tool|>
<|A|>reject altitude claim<|/A|><|endoftext|>
```

```lane
stage: 9.4
lane: reject_altitude_claim
tool: lean
kind: verdict
type: reject altitude claim => label
type: valid altitude => label
op: altitude_verdict(n1, n2, n3)
```

```record
stage: 9.4
lane: reject_altitude_claim
seed: 5
source: beside
tool: lean
kind: verdict
note: §8 B-1: one template for both verdicts
tokens: 457
---
The altitude to the hypotenuse of a right triangle cuts it into segments $1$ and $100$. Work out whether an altitude of $11$ is possible.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = 1 ∧ dist B D = 100 ∧ dist C D = 11 := by
  rintro ⟨A, B, C, D, h1, h2, h3, h4, h5, h6⟩
  have h7 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h7
  have h10 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h11 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h8, h9, h10, h11, dist_comm D B]
<|/tool|>
<|A|>reject altitude claim<|/A|><|endoftext|>
```

```record
stage: 9.4
lane: reject_altitude_claim
seed: 13
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-2: the old lane draws only reject instances, so the altitude 51 is changed to 50 to show the valid polarity
tokens: 408
---
The altitude to the hypotenuse of a right triangle cuts it into segments $25$ and $100$. Compute whether an altitude of $50$ is possible.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = 25 ∧ dist B D = 100 ∧ dist C D = 50 := by
  refine ⟨!₂[-25, 0], !₂[100, 0], !₂[0, 50], 0, ?_, ⟨⟨25 / 125, ⟨by norm_num, by norm_num⟩, ?_⟩, ?_, ?_⟩, ?_, ?_, ?_, ?_⟩
  all_goals first
    | rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]; norm_num [PiLp.inner_apply, Fin.sum_univ_two]
    | ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]
    | intro h1; simpa using congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h1
    | rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]; norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>valid altitude<|/A|><|endoftext|>
```

### 5.5 Stage 9.5, similar triangles

**parallel_auxiliary_scale** (9.5). The intercept theorem: `D` on line `AB` with `AD/AB = k` as a vector equation, `E` on line `AC`, `DE ∥ BC`; the triangle is `LinearIndependent`. The proof repeats the given ratio `k` (C-13 allows givens). A ratio above 1 puts `D` beyond `B`; the statement covers it. Conclusion template: `dist B C = ?v`.

```lane
stage: 9.5
lane: parallel_auxiliary_scale
tool: lean
kind: value
type: int
hole-type: ℝ
op: search(r'\d/\d', q) => parallel_cut_side_frac(n1, n2, n3)
op: parallel_cut_side(n1, n2)
```

```record
stage: 9.5
lane: parallel_auxiliary_scale
seed: 1
source: sampler
tool: lean
kind: value
tokens: 466
---
In $△ABC$, draw $DE\parallel BC$. If $AD/AB=99/100$ and $DE=3,465$, what is $BC$.
<|tool|>lean
import Mathlib
theorem t (A B C D E : EuclideanSpace ℝ (Fin 2)) (h1 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A]) (h2 : ∃ x : ℝ, E -ᵥ D = x • (C -ᵥ B)) (h3 : ∃ y : ℝ, E -ᵥ A = y • (C -ᵥ A)) (h4 : D -ᵥ A = (99 / 100 : ℝ) • (B -ᵥ A)) (h5 : dist D E = 3465) : dist B C = 3500 := by
  obtain ⟨x, h6⟩ := h2
  obtain ⟨y, h7⟩ := h3
  have h8 : (x - 99 / 100) • (B -ᵥ A) + (y - x) • (C -ᵥ A) = 0 := by
    rw [← vsub_sub_vsub_cancel_right E D A, ← vsub_sub_vsub_cancel_right C B A, h7, h4] at h6
    linear_combination (norm := module) h6
  have h9 := (LinearIndependent.pair_iff.1 h1 _ _ h8).1
  rw [dist_comm D E, dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), h6, norm_smul, ← dist_eq_norm_vsub, show x = 99 / 100 by linarith, dist_comm C B] at h5
  norm_num at h5
  linarith
<|/tool|>
<|A|>3,500<|/A|><|endoftext|>
```

```record
stage: 9.5
lane: parallel_auxiliary_scale
seed: 102
source: sampler
tool: lean
kind: value
tokens: 469
---
In $△ABC$, draw $DE\parallel BC$. If $AD/AB=100/99$ and $DE=99,900$, find $BC$.
<|tool|>lean
import Mathlib
theorem t (A B C D E : EuclideanSpace ℝ (Fin 2)) (h1 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A]) (h2 : ∃ x : ℝ, E -ᵥ D = x • (C -ᵥ B)) (h3 : ∃ y : ℝ, E -ᵥ A = y • (C -ᵥ A)) (h4 : D -ᵥ A = (100 / 99 : ℝ) • (B -ᵥ A)) (h5 : dist D E = 99900) : dist B C = 98901 := by
  obtain ⟨x, h6⟩ := h2
  obtain ⟨y, h7⟩ := h3
  have h8 : (x - 100 / 99) • (B -ᵥ A) + (y - x) • (C -ᵥ A) = 0 := by
    rw [← vsub_sub_vsub_cancel_right E D A, ← vsub_sub_vsub_cancel_right C B A, h7, h4] at h6
    linear_combination (norm := module) h6
  have h9 := (LinearIndependent.pair_iff.1 h1 _ _ h8).1
  rw [dist_comm D E, dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), h6, norm_smul, ← dist_eq_norm_vsub, show x = 100 / 99 by linarith, dist_comm C B] at h5
  norm_num at h5
  linarith
<|/tool|>
<|A|>98,901<|/A|><|endoftext|>
```

**side_scale** (9.5). A stated scale is the explicit-ratio hypothesis (C-10). Conclusion template: `dist B C = ?v`.

```lane
stage: 9.5
lane: side_scale
tool: lean
kind: value
type: int
hole-type: ℝ
op: search(r'\d/\d', q) => similar_side_frac(n1, n2, n3)
op: similar_side(n1, n2)
```

```record
stage: 9.5
lane: side_scale
seed: 2
source: sampler
tool: lean
kind: value
tokens: 166
---
If $△ABC\sim △DEF$ with scale $1$ and $EF=25$, recover $BC$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = 1 * dist (![D, E, F] i) (![D, E, F] j)) (h2 : dist E F = 25) : dist B C = 25 := by
  have h3 := h1 1 2
  simp at h3
  linarith
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

```record
stage: 9.5
lane: side_scale
seed: 86
source: sampler
tool: lean
kind: value
tokens: 191
---
If $△ABC\sim △DEF$ with scale $99/100$ and $EF=99,900$, give $BC$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = 99 / 100 * dist (![D, E, F] i) (![D, E, F] j)) (h2 : dist E F = 99900) : dist B C = 98901 := by
  have h3 := h1 1 2
  simp at h3
  linarith
<|/tool|>
<|A|>98,901<|/A|><|endoftext|>
```

**solve_scale_from_sides** (9.5). The scale is the real binder `x` of the explicit-ratio hypothesis; the conclusion pins it (`dist E F ≠ 0`). Conclusion template: `x = ?v`.

```lane
stage: 9.5
lane: solve_scale_from_sides
tool: lean
kind: value
type: rational
hole-type: ℝ
op: similarity_scale(n1, n2)
```

```record
stage: 9.5
lane: solve_scale_from_sides
seed: 5
source: sampler
tool: lean
kind: value
tokens: 199
---
Similar triangles have corresponding sides $BC=200$ and $EF=198$. Recover the scale factor.
<|tool|>lean
import Mathlib
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j)) (h2 : dist B C = 200) (h3 : dist E F = 198) : x = 100 / 99 := by
  have h4 := h1 1 2
  simp [h2, h3] at h4
  linarith
<|/tool|>
<|A|>100/99<|/A|><|endoftext|>
```

```record
stage: 9.5
lane: solve_scale_from_sides
seed: 400
source: sampler
tool: lean
kind: value
tokens: 210
---
Similar triangles have corresponding sides $BC=99,000$ and $EF=100,000$. Give the scale factor.
<|tool|>lean
import Mathlib
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j)) (h2 : dist B C = 99000) (h3 : dist E F = 100000) : x = 99 / 100 := by
  have h4 := h1 1 2
  simp [h2, h3] at h4
  linarith
<|/tool|>
<|A|>99/100<|/A|><|endoftext|>
```

```record
stage: 9.5
lane: solve_scale_from_sides
seed: 289
source: sampler
tool: lean
kind: value
tokens: 209
---
Similar triangles have corresponding sides $BC=99,900$ and $EF=98,901$. Recover the scale factor.
<|tool|>lean
import Mathlib
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j)) (h2 : dist B C = 99900) (h3 : dist E F = 98901) : x = 100 / 99 := by
  have h4 := h1 1 2
  simp [h2, h3] at h4
  linarith
<|/tool|>
<|A|>100/99<|/A|><|endoftext|>
```

**aa_scale** (9.5). AA similarity through Mathlib `similar_of_angle_angle`; the scale is `dist A B = k * dist D E`. Nondegeneracy: `¬ Collinear ℝ {A, B, C}` and `D ≠ E` (C-16). Conclusion template: `dist B C = ?v`.

```lane
stage: 9.5
lane: aa_scale
tool: lean
kind: value
type: int
hole-type: ℝ
op: search(r'\d/\d', q) => aa_similar_side_frac(n1, n2, n3)
op: aa_similar_side(n1, n2)
```

```record
stage: 9.5
lane: aa_scale
seed: 6
source: sampler
tool: lean
kind: value
tokens: 366
---
Triangles have $∠A=∠D$ and $∠B=∠E$. If the similarity scale is $2/3$ and $EF=21$, determine $BC$.
<|tool|>lean
import Mathlib
open EuclideanGeometry
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ≠ E) (h3 : ∠ B A C = ∠ E D F) (h4 : ∠ A B C = ∠ D E F) (h5 : dist A B = 2 / 3 * dist D E) (h6 : dist E F = 21) : dist B C = 14 := by
  have h7 := EuclideanGeometry.similar_of_angle_angle (by rwa [Set.insert_comm, Set.pair_comm]) (by rw [EuclideanGeometry.angle_comm C A B, h3, EuclideanGeometry.angle_comm E D F]) h4
  obtain ⟨x, -, h8⟩ := similar_iff_exists_pos_dist_eq.1 h7
  have h9 := h8 1 2
  have h10 := h8 2 0
  simp at h9 h10
  have h11 : x = 2 / 3 := mul_right_cancel₀ (dist_ne_zero.2 h2) (by linarith)
  rw [h10, h11, h6]
  norm_num
<|/tool|>
<|A|>14<|/A|><|endoftext|>
```

```record
stage: 9.5
lane: aa_scale
seed: 89
source: sampler
tool: lean
kind: value
tokens: 391
---
Triangles have $∠A=∠D$ and $∠B=∠E$. If the similarity scale is $99/100$ and $EF=100,000$, calculate $BC$.
<|tool|>lean
import Mathlib
open EuclideanGeometry
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ≠ E) (h3 : ∠ B A C = ∠ E D F) (h4 : ∠ A B C = ∠ D E F) (h5 : dist A B = 99 / 100 * dist D E) (h6 : dist E F = 100000) : dist B C = 99000 := by
  have h7 := EuclideanGeometry.similar_of_angle_angle (by rwa [Set.insert_comm, Set.pair_comm]) (by rw [EuclideanGeometry.angle_comm C A B, h3, EuclideanGeometry.angle_comm E D F]) h4
  obtain ⟨x, -, h8⟩ := similar_iff_exists_pos_dist_eq.1 h7
  have h9 := h8 1 2
  have h10 := h8 2 0
  simp at h9 h10
  have h11 : x = 99 / 100 := mul_right_cancel₀ (dist_ne_zero.2 h2) (by linarith)
  rw [h10, h11, h6]
  norm_num
<|/tool|>
<|A|>99,000<|/A|><|endoftext|>
```

**recover_reference_side** (9.5). The explicit-ratio hypothesis with `BC` given; the conclusion is `dist E F`. Conclusion template: `dist E F = ?v`.

```lane
stage: 9.5
lane: recover_reference_side
tool: lean
kind: value
type: int
hole-type: ℝ
op: search(r'\d/\d', q) => similar_reference_side_frac(n1, n2, n3)
op: similar_reference_side(n1, n2)
```

```record
stage: 9.5
lane: recover_reference_side
seed: 7
source: sampler
tool: lean
kind: value
tokens: 166
---
If $ABC\sim DEF$ has scale $2$ and $BC=202$, compute $EF$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = 2 * dist (![D, E, F] i) (![D, E, F] j)) (h2 : dist B C = 202) : dist E F = 101 := by
  have h3 := h1 1 2
  simp at h3
  linarith
<|/tool|>
<|A|>101<|/A|><|endoftext|>
```

```record
stage: 9.5
lane: recover_reference_side
seed: 389
source: sampler
tool: lean
kind: value
tokens: 187
---
If $ABC\sim DEF$ has scale $99/100$ and $BC=98,901$, calculate $EF$.
<|tool|>lean
import Mathlib
theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = 99 / 100 * dist (![D, E, F] i) (![D, E, F] j)) (h2 : dist B C = 98901) : dist E F = 99900 := by
  have h3 := h1 1 2
  simp at h3
  linarith
<|/tool|>
<|A|>99,900<|/A|><|endoftext|>
```

**construct_midline_similarity** (9.5). `D`, `E` are named by the question and defined as midpoints. Each is used once in the statement, so it is written in place as `midpoint ℝ A B` and `midpoint ℝ A C`, with no binder and no `subst` (STYLE.md §5.2, L68). Conclusion template: `dist B C = ?1`.

```lane
stage: 9.5
lane: construct_midline_similarity
tool: lean
kind: value
type: int
hole-type: ℝ
op: midline_base(n1)
```

```record
stage: 9.5
lane: construct_midline_similarity
seed: 9
source: sampler
tool: lean
kind: value
tokens: 171
---
In $ABC$, $DE$ is the midline parallel to $BC$ and $DE=100$. Give $BC$.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist (midpoint ℝ A B) (midpoint ℝ A C) = 100) : dist B C = 200 := by
  rw [dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), midpoint_vsub_midpoint_same_left, norm_smul, ← dist_eq_norm_vsub] at h1
  norm_num at h1
  linarith
<|/tool|>
<|A|>200<|/A|><|endoftext|>
```

```record
stage: 9.5
lane: construct_midline_similarity
seed: 286
source: sampler
tool: lean
kind: value
tokens: 177
---
In $ABC$, $DE$ is the midline parallel to $BC$ and $DE=1,000$. Find $BC$.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist (midpoint ℝ A B) (midpoint ℝ A C) = 1000) : dist B C = 2000 := by
  rw [dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), midpoint_vsub_midpoint_same_left, norm_smul, ← dist_eq_norm_vsub] at h1
  norm_num at h1
  linarith
<|/tool|>
<|A|>2,000<|/A|><|endoftext|>
```

**Beside exemplars, stage 9.5** (STYLE.md §6.3). Design exemplars for the corrected sibling stage, not admissible data. Each lane block below is the verdict table of the sibling; §6.3 of this file gives the proof design.

```lane
stage: 9.5
lane: reject_correspondence
tool: lean
kind: verdict
type: reject correspondence => label
type: valid correspondence => label
op: search(r'\d/\d', q) => correspondence_ratio_verdict(n1, n2, n3, n4)
op: correspondence_scale_verdict(n1, n2, n3)
```

```record
stage: 9.5
lane: reject_correspondence
seed: 3
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-17: one template for both verdicts; the statement asserts a nondegenerate triangle
tokens: 382
---
A proposed similarity of triangles sends $A$, $B$, $C$ to $D$, $E$, $F$. If $AB/DE=99/100$, $BC=6,337$, and $EF=6,300$, find whether the correspondence is valid.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = 99 / 100 ∧ dist B C = 6337 ∧ dist E F = 6300 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j) := by
  rintro ⟨A, B, C, D, E, F, -, h1, h2, h3, x, h4⟩
  have h5 := h4 0 1
  have h6 := h4 1 2
  simp at h5 h6
  have h7 : dist D E ≠ 0 := fun h8 => by rw [h8, div_zero] at h1; norm_num at h1
  rw [h5, mul_div_assoc, div_self h7, mul_one] at h1
  rw [h1, h2, h3] at h6
  norm_num at h6
<|/tool|>
<|A|>reject correspondence<|/A|><|endoftext|>
```

```record
stage: 9.5
lane: reject_correspondence
seed: 4
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-17: the old lane draws only reject instances, so BC=29 is changed to 27 to show the valid polarity
tokens: 441
---
A proposed similarity of triangles sends $A$, $B$, $C$ to $D$, $E$, $F$. If $AB/DE=3/2$, $BC=27$, and $EF=18$, find whether the correspondence is valid.
<|tool|>lean
import Mathlib
theorem t : ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = 3 / 2 ∧ dist B C = 27 ∧ dist E F = 18 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j) := by
  refine ⟨(3 / 2 : ℝ) • !₂[0, 18], (3 / 2 : ℝ) • 0, (3 / 2 : ℝ) • !₂[18, 0], !₂[0, 18], 0, !₂[18, 0], ?_, ?_, ?_, ?_, 3 / 2, ?_⟩
  · rw [EuclideanGeometry.collinear_iff_eq_or_eq_or_sin_eq_zero, EuclideanGeometry.angle, (InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two _ _).1 (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
    norm_num
  all_goals norm_num [dist_smul₀, norm_smul, EuclideanSpace.norm_eq, Fin.sum_univ_two, Fin.forall_fin_succ]
<|/tool|>
<|A|>valid correspondence<|/A|><|endoftext|>
```

```lane
stage: 9.5
lane: validate_similarity_ratios
tool: lean
kind: verdict
type: reject correspondence => label
type: valid correspondence => label
op: search(r'\d/\d', q) => correspondence_ratio_verdict(n1, n2, n3, n4)
op: correspondence_scale_verdict(n1, n2, n3)
```

```record
stage: 9.5
lane: validate_similarity_ratios
seed: 17
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-17: the old question states the two ratios equal and gives no sides; the sides 30 and 20 are chosen
tokens: 442
---
A proposed similarity of triangles sends $A$, $B$, $C$ to $D$, $E$, $F$. If $AB/DE=3/2$, $BC=30$, and $EF=20$, work out whether the correspondence is valid.
<|tool|>lean
import Mathlib
theorem t : ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = 3 / 2 ∧ dist B C = 30 ∧ dist E F = 20 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j) := by
  refine ⟨(3 / 2 : ℝ) • !₂[0, 20], (3 / 2 : ℝ) • 0, (3 / 2 : ℝ) • !₂[20, 0], !₂[0, 20], 0, !₂[20, 0], ?_, ?_, ?_, ?_, 3 / 2, ?_⟩
  · rw [EuclideanGeometry.collinear_iff_eq_or_eq_or_sin_eq_zero, EuclideanGeometry.angle, (InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two _ _).1 (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
    norm_num
  all_goals norm_num [dist_smul₀, norm_smul, EuclideanSpace.norm_eq, Fin.sum_univ_two, Fin.forall_fin_succ]
<|/tool|>
<|A|>valid correspondence<|/A|><|endoftext|>
```

```record
stage: 9.5
lane: validate_similarity_ratios
seed: 24
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-17: the old question gives no sides; 991 and 1,000 are chosen to show the reject polarity
tokens: 379
---
A proposed similarity of triangles sends $A$, $B$, $C$ to $D$, $E$, $F$. If $AB/DE=99/100$, $BC=991$, and $EF=1,000$, obtain whether the correspondence is valid.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = 99 / 100 ∧ dist B C = 991 ∧ dist E F = 1000 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j) := by
  rintro ⟨A, B, C, D, E, F, -, h1, h2, h3, x, h4⟩
  have h5 := h4 0 1
  have h6 := h4 1 2
  simp at h5 h6
  have h7 : dist D E ≠ 0 := fun h8 => by rw [h8, div_zero] at h1; norm_num at h1
  rw [h5, mul_div_assoc, div_self h7, mul_one] at h1
  rw [h1, h2, h3] at h6
  norm_num at h6
<|/tool|>
<|A|>reject correspondence<|/A|><|endoftext|>
```

### 5.6 Stage 9.6, area ratios

**find_other_area** (9.6). `[XYZ]` is `|o.areaForm (Y -ᵥ X) (Z -ᵥ X)| / 2` with `X = B` (C-17); "share the altitude to `AC`, `AB/BC = k`" is `A -ᵥ B = (-k : ℝ) • (C -ᵥ B)`. Conclusion template: `|o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = ?v`.

```lane
stage: 9.6
lane: find_other_area
tool: lean
kind: value
type: int
hole-type: ℝ
op: search(r'\d/\d', q) => common_height_other_area_frac(n1, n2, n3)
op: common_height_other_area(n1, n2)
```

```record
stage: 9.6
lane: find_other_area
seed: 1
source: sampler
tool: lean
kind: value
tokens: 316
---
Triangles $ABD$ and $CBD$ share their altitude to $AC$. If $AB/BC=99/100$ and $[ABD]=990$, what is $[CBD]$.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-(99 / 100) : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 990) : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = 1000 := by
  rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul] at h2
  generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 ⊢
  norm_num at h2
  linarith
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

```record
stage: 9.6
lane: find_other_area
seed: 102
source: sampler
tool: lean
kind: value
tokens: 322
---
Triangles $ABD$ and $CBD$ share their altitude to $AC$. If $AB/BC=100/99$ and $[ABD]=99,900$, find $[CBD]$.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-(100 / 99) : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 99900) : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = 98901 := by
  rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul] at h2
  generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 ⊢
  norm_num at h2
  linarith
<|/tool|>
<|A|>98,901<|/A|><|endoftext|>
```

```record
stage: 9.6
lane: find_other_area
seed: 305
source: sampler
tool: lean
kind: value
tokens: 322
---
Triangles $ABD$ and $CBD$ share their altitude to $AC$. If $AB/BC=99/100$ and $[ABD]=98,901$, obtain $[CBD]$.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-(99 / 100) : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 98901) : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = 99900 := by
  rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul] at h2
  generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 ⊢
  norm_num at h2
  linarith
<|/tool|>
<|A|>99,900<|/A|><|endoftext|>
```

**common_height** (9.6). As `find_other_area` with the areas swapped. Conclusion template: `|o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = ?v`.

```lane
stage: 9.6
lane: common_height
tool: lean
kind: value
type: int
hole-type: ℝ
op: search(r'\d/\d', q) => common_height_area_frac(n1, n2, n3)
op: common_height_area(n1, n2)
```

```record
stage: 9.6
lane: common_height
seed: 2
source: sampler
tool: lean
kind: value
tokens: 288
---
Triangles $ABD$ and $CBD$ share altitude to $AC$. If $AB/BC=1$ and $[CBD]=10$, recover $[ABD]$.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-1 : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = 10) : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 10 := by
  rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul]
  generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 ⊢
  norm_num
  linarith
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 9.6
lane: common_height
seed: 327
source: sampler
tool: lean
kind: value
tokens: 313
---
Triangles $ABD$ and $CBD$ share altitude to $AC$. If $AB/BC=99/100$ and $[CBD]=10,000$, compute $[ABD]$.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-(99 / 100) : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = 10000) : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 9900 := by
  rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul]
  generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 ⊢
  norm_num
  linarith
<|/tool|>
<|A|>9,900<|/A|><|endoftext|>
```

```record
stage: 9.6
lane: common_height
seed: 127
source: sampler
tool: lean
kind: value
tokens: 315
---
Triangles $ABD$ and $CBD$ share altitude to $AC$. If $AB/BC=99/100$ and $[CBD]=99,900$, give $[ABD]$.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-(99 / 100) : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = 99900) : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 98901 := by
  rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul]
  generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 ⊢
  norm_num
  linarith
<|/tool|>
<|A|>98,901<|/A|><|endoftext|>
```

**common_base_height_ratio** (9.6). No points in the question: shared base `AB`, first apex `C`, second apex `D`; "heights in ratio k" is `C -ᵥ A = k • (D -ᵥ A) + x • (B -ᵥ A)` with `x : ℝ` a binder. Conclusion template: `|o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2 = ?v`.

```lane
stage: 9.6
lane: common_base_height_ratio
tool: lean
kind: value
type: int
hole-type: ℝ
op: search(r'\d/\d', q) => common_base_area_frac(n1, n2, n3)
op: common_base_area(n1, n2)
```

```record
stage: 9.6
lane: common_base_height_ratio
seed: 3
source: sampler
tool: lean
kind: value
tokens: 338
---
Two triangles share a base. Their heights have ratio $99/100$, and the second area is $99,900$. Find the first area.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : C -ᵥ A = (99 / 100 : ℝ) • (D -ᵥ A) + x • (B -ᵥ A)) (h2 : |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = 99900) : |o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2 = 98901 := by
  rw [h1, map_add, map_smul, map_smul, o.areaForm_apply_self, smul_zero, add_zero, smul_eq_mul, abs_mul]
  generalize |o.areaForm (B -ᵥ A) (D -ᵥ A)| = y at h2 ⊢
  norm_num
  linarith
<|/tool|>
<|A|>98,901<|/A|><|endoftext|>
```

```record
stage: 9.6
lane: common_base_height_ratio
seed: 51
source: sampler
tool: lean
kind: value
tokens: 339
---
Two triangles share a base. Their heights have ratio $99/100$, and the second area is $99,900$. Recover the first area.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : C -ᵥ A = (99 / 100 : ℝ) • (D -ᵥ A) + x • (B -ᵥ A)) (h2 : |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = 99900) : |o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2 = 98901 := by
  rw [h1, map_add, map_smul, map_smul, o.areaForm_apply_self, smul_zero, add_zero, smul_eq_mul, abs_mul]
  generalize |o.areaForm (B -ᵥ A) (D -ᵥ A)| = y at h2 ⊢
  norm_num
  linarith
<|/tool|>
<|A|>98,901<|/A|><|endoftext|>
```

**recover_base_ratio** (9.6). No points in the question: bases `AB` (first) and `BC` (second) on one line, shared apex `D`, collinearity as `A -ᵥ B = x • (C -ᵥ B)`; the area ratio is a hypothesis; the nonzero area is the nondegeneracy (C-16). Conclusion template: `dist A B = ?v`.

```lane
stage: 9.6
lane: recover_base_ratio
tool: lean
kind: value
type: int
hole-type: ℝ
op: search(r'\d/\d', q) => common_height_base_frac(n1, n2, n3)
op: common_height_base(n1, n2)
```

```record
stage: 9.6
lane: recover_base_ratio
seed: 6
source: sampler
tool: lean
kind: value
tokens: 403
---
Two triangles share a height. Their areas are in ratio $3/5$, and the second base is $505$. Determine the first base.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : o.areaForm (C -ᵥ B) (D -ᵥ B) ≠ 0) (h2 : A -ᵥ B = x • (C -ᵥ B)) (h3 : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 3 / 5 * (|o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2)) (h4 : dist B C = 505) : dist A B = 303 := by
  rw [h2, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul] at h3
  have h5 : |x| = 3 / 5 := mul_right_cancel₀ (abs_ne_zero.2 h1) (by linarith)
  rw [dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), h2, norm_smul, ← dist_eq_norm_vsub, dist_comm C B, h4, Real.norm_eq_abs, h5]
  norm_num
<|/tool|>
<|A|>303<|/A|><|endoftext|>
```

```record
stage: 9.6
lane: recover_base_ratio
seed: 89
source: sampler
tool: lean
kind: value
tokens: 420
---
Two triangles share a height. Their areas are in ratio $99/100$, and the second base is $10,000$. Calculate the first base.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : o.areaForm (C -ᵥ B) (D -ᵥ B) ≠ 0) (h2 : A -ᵥ B = x • (C -ᵥ B)) (h3 : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 99 / 100 * (|o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2)) (h4 : dist B C = 10000) : dist A B = 9900 := by
  rw [h2, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul] at h3
  have h5 : |x| = 99 / 100 := mul_right_cancel₀ (abs_ne_zero.2 h1) (by linarith)
  rw [dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), h2, norm_smul, ← dist_eq_norm_vsub, dist_comm C B, h4, Real.norm_eq_abs, h5]
  norm_num
<|/tool|>
<|A|>9,900<|/A|><|endoftext|>
```

```record
stage: 9.6
lane: recover_base_ratio
seed: 372
source: sampler
tool: lean
kind: value
tokens: 424
---
Two triangles share a height. Their areas are in ratio $100/99$, and the second base is $99,000$. Determine the first base.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : o.areaForm (C -ᵥ B) (D -ᵥ B) ≠ 0) (h2 : A -ᵥ B = x • (C -ᵥ B)) (h3 : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 100 / 99 * (|o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2)) (h4 : dist B C = 99000) : dist A B = 100000 := by
  rw [h2, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul] at h3
  have h5 : |x| = 100 / 99 := mul_right_cancel₀ (abs_ne_zero.2 h1) (by linarith)
  rw [dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), h2, norm_smul, ← dist_eq_norm_vsub, dist_comm C B, h4, Real.norm_eq_abs, h5]
  norm_num
<|/tool|>
<|A|>100,000<|/A|><|endoftext|>
```

**equal_base_boundary** (9.6). "Equal bases `AB = BC`" sharing the height is `A -ᵥ B = (-1 : ℝ) • (C -ᵥ B)`, the `common_height` template at ratio 1 (§9 F-5). Conclusion template: `|o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = ?v`.

```lane
stage: 9.6
lane: equal_base_boundary
tool: lean
kind: value
type: int
hole-type: ℝ
op: equal_base_area(n1)
```

```record
stage: 9.6
lane: equal_base_boundary
seed: 9
source: sampler
tool: lean
kind: value
tokens: 282
---
Two triangles share a height and have equal bases $AB=BC$. If $[CBD]=100$, give $[ABD]$.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-1 : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = 100) : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 100 := by
  rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul]
  generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 ⊢
  norm_num
  linarith
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 9.6
lane: equal_base_boundary
seed: 286
source: sampler
tool: lean
kind: value
tokens: 282
---
Two triangles share a height and have equal bases $AB=BC$. If $[CBD]=999$, find $[ABD]$.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-1 : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = 999) : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 999 := by
  rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul]
  generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 ⊢
  norm_num
  linarith
<|/tool|>
<|A|>999<|/A|><|endoftext|>
```

**total_area_partition** (9.6). Triangle `ACD`, cevian `DB` with `B` on `AC`, bases `AB : BC = m : n`; the proof derives `B -ᵥ A = (m / (m + n)) • (C -ᵥ A)`. Conclusion template: `|o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = ?v`.

```lane
stage: 9.6
lane: total_area_partition
tool: lean
kind: value
type: int
hole-type: ℝ
op: cevian_subarea(n1, n2, n3)
```

```record
stage: 9.6
lane: total_area_partition
seed: 17
source: sampler
tool: lean
kind: value
tokens: 423
---
A triangle is split by a cevian into bases in ratio $99:100$ and total area $1,990$. Calculate the first subarea.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-(99 / 100) : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (C -ᵥ A) (D -ᵥ A)| / 2 = 1990) : |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = 990 := by
  have h3 : B -ᵥ A = (99 / 199 : ℝ) • (C -ᵥ A) := by
    rw [← vsub_sub_vsub_cancel_right C B A, ← neg_vsub_eq_vsub_rev A B] at h1
    rw [← neg_vsub_eq_vsub_rev A B]
    linear_combination (norm := module) (-(100 / 199) : ℝ) • h1
  rw [h3, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul]
  generalize |o.areaForm (C -ᵥ A) (D -ᵥ A)| = x at h2 ⊢
  norm_num
  linarith
<|/tool|>
<|A|>990<|/A|><|endoftext|>
```

```record
stage: 9.6
lane: total_area_partition
seed: 205
source: sampler
tool: lean
kind: value
tokens: 426
---
A triangle is split by a cevian into bases in ratio $100:99$ and total area $4,975$. Obtain the first subarea.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-(100 / 99) : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (C -ᵥ A) (D -ᵥ A)| / 2 = 4975) : |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = 2500 := by
  have h3 : B -ᵥ A = (100 / 199 : ℝ) • (C -ᵥ A) := by
    rw [← vsub_sub_vsub_cancel_right C B A, ← neg_vsub_eq_vsub_rev A B] at h1
    rw [← neg_vsub_eq_vsub_rev A B]
    linear_combination (norm := module) (-(99 / 199) : ℝ) • h1
  rw [h3, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul]
  generalize |o.areaForm (C -ᵥ A) (D -ᵥ A)| = x at h2 ⊢
  norm_num
  linarith
<|/tool|>
<|A|>2,500<|/A|><|endoftext|>
```

**Beside exemplars, stage 9.6** (STYLE.md §6.3). Design exemplars for the corrected sibling stage, not admissible data. Each lane block below is the verdict table of the sibling; §6.3 of this file gives the proof design.

```lane
stage: 9.6
lane: validate_common_height
tool: lean
kind: verdict
type: consistent equal heights => label
type: reject common-height claim => label
op: search(r'\d/\d', q) => common_height_ratio_verdict(n1, n2, n3, n4)
op: common_height_scale_verdict(n1, n2, n3)
```

```record
stage: 9.6
lane: validate_common_height
seed: 5
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-2: the question gives the areas; they are chosen for the valid polarity
tokens: 474
---
Triangles $ABD$ and $CBD$ share vertex $D$, and $B$ lies on segment $AC$ with $AB/BC=100/99$. Work out whether their areas can be $1,000$ and $990$.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (100 / 99 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 1000 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = 990 := by
  have h1 : ∀ x : ℝ, |o.areaForm !₂[x, 0] !₂[0, 1980]| = |x| * 1980 := by
    intro x
    rw [o.abs_areaForm_of_orthogonal (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
    simp [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_sq_eq_abs]
  refine ⟨!₂[100 / 99, 0], 0, !₂[-1, 0], !₂[0, 1980], by ext i; fin_cases i <;> simp, ?_, ?_⟩
  · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
  · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
<|/tool|>
<|A|>consistent equal heights<|/A|><|endoftext|>
```

```record
stage: 9.6
lane: validate_common_height
seed: 13
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old question gives no areas; 51 and 100 are chosen to show the reject polarity
tokens: 368
---
Triangles $ABD$ and $CBD$ share vertex $D$, and $B$ lies on segment $AC$ with $AB/BC=1/2$. Compute whether their areas can be $51$ and $100$.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (1 / 2 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 51 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = 100 := by
  rintro ⟨A, B, C, D, h1, h2, h3⟩
  rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul, ← neg_vsub_eq_vsub_rev C B, map_neg, LinearMap.neg_apply, abs_neg] at h2
  generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 h3
  norm_num at h2
  linarith
<|/tool|>
<|A|>reject common-height claim<|/A|><|endoftext|>
```

```lane
stage: 9.6
lane: reject_height_mismatch
tool: lean
kind: verdict
type: consistent equal heights => label
type: reject common-height claim => label
op: search(r'\d/\d', q) => common_height_ratio_verdict(n1, n2, n3, n4)
op: common_height_scale_verdict(n1, n2, n3)
```

```record
stage: 9.6
lane: reject_height_mismatch
seed: 7
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-14: one template for both verdicts
tokens: 365
---
Triangles $ABD$ and $CBD$ share vertex $D$, and $B$ lies on segment $AC$ with $AB/BC=2$. Compute whether their areas can be $201$ and $100$.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (2 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 201 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = 100 := by
  rintro ⟨A, B, C, D, h1, h2, h3⟩
  rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul, ← neg_vsub_eq_vsub_rev C B, map_neg, LinearMap.neg_apply, abs_neg] at h2
  generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 h3
  norm_num at h2
  linarith
<|/tool|>
<|A|>reject common-height claim<|/A|><|endoftext|>
```

```record
stage: 9.6
lane: reject_height_mismatch
seed: 16
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-2: the old lane draws only reject instances, so the area 301 is changed to 300 to show the valid polarity
tokens: 461
---
Triangles $ABD$ and $CBD$ share vertex $D$, and $B$ lies on segment $AC$ with $AB/BC=3/5$. Compute whether their areas can be $300$ and $500$.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (3 / 5 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 300 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = 500 := by
  have h1 : ∀ x : ℝ, |o.areaForm !₂[x, 0] !₂[0, 1000]| = |x| * 1000 := by
    intro x
    rw [o.abs_areaForm_of_orthogonal (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
    simp [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_sq_eq_abs]
  refine ⟨!₂[3 / 5, 0], 0, !₂[-1, 0], !₂[0, 1000], by ext i; fin_cases i <;> simp, ?_, ?_⟩
  · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
  · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
<|/tool|>
<|A|>consistent equal heights<|/A|><|endoftext|>
```

### 5.7 Stage 9.7, special right triangles

**fortyfive** (9.7). Vertices in the question's angle order (`A` = 45°, `B` = 45°, `C` = 90°); "a leg" is `AC`. The statement states `∠ A B C` and the right angle, the two angles the proof uses; `∠ B A C` follows from them and is not a hypothesis (§9 F-11: a hypothesis no proof uses makes the kernel print `unused variable`, and that warning was the trained response, W-WARN 2026-10-05). The op still reads the question's first 45° and refuses a draw that states another value. Conclusion template: `dist A B = ?v`.

```lane
stage: 9.7
lane: fortyfive
tool: lean
kind: value
type: expr
hole-type: ℝ
op: fortyfive_hypotenuse(n4, n1, n2, n3)
```

```record
stage: 9.7
lane: fortyfive
seed: 31
source: sampler
tool: lean
kind: value
tokens: 288
---
In a $45°$-$45°$-$90°$ triangle, a leg is $11$. Determine the hypotenuse.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 45 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist A C = 11) : dist A B = 11 * √2 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (45 : ℝ) * π / 180 = π / 4 by ring, Real.sin_pi_div_four, h3] at h5
  have h6 := Real.mul_self_sqrt zero_le_two
  linear_combination √2 * h5 - dist A B / 2 * h6
<|/tool|>
<|A|>11√2<|/A|><|endoftext|>
```

```record
stage: 9.7
lane: fortyfive
seed: 378
source: sampler
tool: lean
kind: value
tokens: 298
---
In a $45°$-$45°$-$90°$ triangle, a leg is $1,000$. Obtain the hypotenuse.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 45 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist A C = 1000) : dist A B = 1000 * √2 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (45 : ℝ) * π / 180 = π / 4 by ring, Real.sin_pi_div_four, h3] at h5
  have h6 := Real.mul_self_sqrt zero_le_two
  linear_combination √2 * h5 - dist A B / 2 * h6
<|/tool|>
<|A|>1,000√2<|/A|><|endoftext|>
```

**fortyfive_perimeter** (9.7). The same triangle; the hole is the whole value `a + b * √2`. Conclusion template: `dist A B + dist A C + dist B C = ?v`.

```lane
stage: 9.7
lane: fortyfive_perimeter
tool: lean
kind: value
type: expr
hole-type: ℝ
op: fortyfive_perimeter(n4, n1, n2, n3)
```

```record
stage: 9.7
lane: fortyfive_perimeter
seed: 1
source: sampler
tool: lean
kind: value
tokens: 374
---
A $45°$-$45°$-$90°$ triangle has leg $75$. What is its exact perimeter.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 45 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist A C = 75) : dist A B + dist A C + dist B C = 150 + 75 * √2 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  have h6 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (45 : ℝ) * π / 180 = π / 4 by ring] at h5 h6
  rw [Real.sin_pi_div_four] at h5
  rw [Real.cos_pi_div_four] at h6
  have h7 := Real.mul_self_sqrt zero_le_two
  linear_combination (√2 + 1) * h5 - h6 - dist A B / 2 * h7 + (√2 + 2) * h3
<|/tool|>
<|A|>150+75√2<|/A|><|endoftext|>
```

```record
stage: 9.7
lane: fortyfive_perimeter
seed: 100
source: sampler
tool: lean
kind: value
tokens: 387
---
A $45°$-$45°$-$90°$ triangle has leg $1,000$. What is its exact perimeter.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 45 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist A C = 1000) : dist A B + dist A C + dist B C = 2000 + 1000 * √2 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  have h6 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (45 : ℝ) * π / 180 = π / 4 by ring] at h5 h6
  rw [Real.sin_pi_div_four] at h5
  rw [Real.cos_pi_div_four] at h6
  have h7 := Real.mul_self_sqrt zero_le_two
  linear_combination (√2 + 1) * h5 - h6 - dist A B / 2 * h7 + (√2 + 2) * h3
<|/tool|>
<|A|>2,000+1,000√2<|/A|><|endoftext|>
```

**fortyfive_leg_from_hypotenuse** (9.7). Hypotenuse `AB` as the question writes it (`s * √2`); "a leg" is `AC`. Conclusion template: `dist A C = ?v`.

```lane
stage: 9.7
lane: fortyfive_leg_from_hypotenuse
tool: lean
kind: value
type: int
hole-type: ℝ
op: fortyfive_leg(n4, n1, n2, n3)
```

```record
stage: 9.7
lane: fortyfive_leg_from_hypotenuse
seed: 14
source: sampler
tool: lean
kind: value
tokens: 267
---
In a $45°$-$45°$-$90°$ triangle, the hypotenuse is $9√2$. Find a leg.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 45 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist A B = 9 * √2) : dist A C = 9 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (45 : ℝ) * π / 180 = π / 4 by ring, Real.sin_pi_div_four, h3] at h5
  have h6 := Real.mul_self_sqrt zero_le_two
  nlinarith
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 9.7
lane: fortyfive_leg_from_hypotenuse
seed: 67
source: sampler
tool: lean
kind: value
tokens: 282
---
In a $45°$-$45°$-$90°$ triangle, the hypotenuse is $1,000√2$. Solve for a leg.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 45 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist A B = 1000 * √2) : dist A C = 1000 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (45 : ℝ) * π / 180 = π / 4 by ring, Real.sin_pi_div_four, h3] at h5
  have h6 := Real.mul_self_sqrt zero_le_two
  nlinarith
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

**inverse_scale_triangle** (9.7). The same statement as `fortyfive_leg_from_hypotenuse`: "its scale" is read as the leg `AC`, the multiplier of the primitive ratio `1 : 1 : √2` (§8 B-9). Conclusion template: `dist A C = ?v`.

```lane
stage: 9.7
lane: inverse_scale_triangle
tool: lean
kind: value
type: int
hole-type: ℝ
op: fortyfive_leg(n4, n1, n2, n3)
```

```record
stage: 9.7
lane: inverse_scale_triangle
seed: 2
source: sampler
tool: lean
kind: value
tokens: 268
---
A $45°$-$45°$-$90°$ triangle has hypotenuse $99√2$. Obtain its scale.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 45 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist A B = 99 * √2) : dist A C = 99 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (45 : ℝ) * π / 180 = π / 4 by ring, Real.sin_pi_div_four, h3] at h5
  have h6 := Real.mul_self_sqrt zero_le_two
  nlinarith
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

```record
stage: 9.7
lane: inverse_scale_triangle
seed: 111
source: sampler
tool: lean
kind: value
tokens: 278
---
A $45°$-$45°$-$90°$ triangle has hypotenuse $1,000√2$. Find its scale.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 45 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist A B = 1000 * √2) : dist A C = 1000 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (45 : ℝ) * π / 180 = π / 4 by ring, Real.sin_pi_div_four, h3] at h5
  have h6 := Real.mul_self_sqrt zero_le_two
  nlinarith
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

**scale_ratio_table** (9.7). "Scale by k" is the leg `dist A C = k`; the table is the conjunction leg, leg, hypotenuse in the DSL answer's order, three holes, `type: record` with `read:`. Conclusion template: `dist A C = ?a ∧ dist B C = ?b ∧ dist A B = ?c`.

```lane
stage: 9.7
lane: scale_ratio_table
tool: lean
kind: value
type: record
read: $0, $1, $2 => ($0, $1, $2)
hole-type: ℝ ; ℝ ; ℝ
op: fortyfive_sides(n4, n1, n2, n3)
```

```record
stage: 9.7
lane: scale_ratio_table
seed: 6
source: sampler
tool: lean
kind: value
tokens: 389
---
Scale the primitive $45°$-$45°$-$90°$ ratio by $1$. Compute the side table.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 45 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist A C = 1) : dist A C = 1 ∧ dist B C = 1 ∧ dist A B = √2 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  have h6 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (45 : ℝ) * π / 180 = π / 4 by ring] at h5 h6
  rw [Real.sin_pi_div_four] at h5
  rw [Real.cos_pi_div_four] at h6
  have h7 := Real.mul_self_sqrt zero_le_two
  refine ⟨h3, ?_, ?_⟩
  · linear_combination h5 - h6 + h3
  · linear_combination √2 * h5 - dist A B / 2 * h7 + √2 * h3
<|/tool|>
<|A|>1, 1, 1√2<|/A|><|endoftext|>
```

```record
stage: 9.7
lane: scale_ratio_table
seed: 369
source: sampler
tool: lean
kind: value
tokens: 421
---
Scale the primitive $45°$-$45°$-$90°$ ratio by $1,000$. Work out the side table.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 45 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist A C = 1000) : dist A C = 1000 ∧ dist B C = 1000 ∧ dist A B = 1000 * √2 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  have h6 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (45 : ℝ) * π / 180 = π / 4 by ring] at h5 h6
  rw [Real.sin_pi_div_four] at h5
  rw [Real.cos_pi_div_four] at h6
  have h7 := Real.mul_self_sqrt zero_le_two
  refine ⟨h3, ?_, ?_⟩
  · linear_combination h5 - h6 + h3
  · linear_combination √2 * h5 - dist A B / 2 * h7 + √2 * h3
<|/tool|>
<|A|>1,000, 1,000, 1,000√2<|/A|><|endoftext|>
```

**thirty_sixty** (9.7). Vertices in the question's angle order (`A` = 30°, `B` = 60°, `C` = 90°), so the short leg is `BC` and the long leg `AC`. The statement states `∠ A B C = 60°` and the right angle; the 30° at `A` is `wording: 30` (§9 F-11), as in every 30°-60°-90° lane of this file. Conclusion template: `dist A B = ?v`.

```lane
stage: 9.7
lane: thirty_sixty
tool: lean
kind: value
type: int
hole-type: ℝ
op: thirty_sixty_hypotenuse(n4, n1, n2, n3)
wording: 30
```

```record
stage: 9.7
lane: thirty_sixty
seed: 3
source: sampler
tool: lean
kind: value
tokens: 249
---
In a $30°$-$60°$-$90°$ triangle, the short leg is $72$. Find the hypotenuse.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = 72) : dist A B = 144 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h3] at h5
  linarith
<|/tool|>
<|A|>144<|/A|><|endoftext|>
```

```record
stage: 9.7
lane: thirty_sixty
seed: 107
source: sampler
tool: lean
kind: value
tokens: 257
---
In a $30°$-$60°$-$90°$ triangle, the short leg is $1,000$. Obtain the hypotenuse.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = 1000) : dist A B = 2000 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h3] at h5
  linarith
<|/tool|>
<|A|>2,000<|/A|><|endoftext|>
```

**thirty_sixty_short_from_hypotenuse** (9.7). The same triangle; hypotenuse `AB` given. Conclusion template: `dist B C = ?v`.

```lane
stage: 9.7
lane: thirty_sixty_short_from_hypotenuse
tool: lean
kind: value
type: int
hole-type: ℝ
op: thirty_sixty_short_from_hypotenuse(n4, n1, n2, n3)
wording: 30
```

```record
stage: 9.7
lane: thirty_sixty_short_from_hypotenuse
seed: 13
source: sampler
tool: lean
kind: value
tokens: 247
---
In a $30°$-$60°$-$90°$ triangle, the hypotenuse is $48$. Find the short leg.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist A B = 48) : dist B C = 24 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h3] at h5
  linarith
<|/tool|>
<|A|>24<|/A|><|endoftext|>
```

```record
stage: 9.7
lane: thirty_sixty_short_from_hypotenuse
seed: 45
source: sampler
tool: lean
kind: value
tokens: 251
---
In a $30°$-$60°$-$90°$ triangle, the hypotenuse is $200$. Give the short leg.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist A B = 200) : dist B C = 100 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h3] at h5
  linarith
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 9.7
lane: thirty_sixty_short_from_hypotenuse
seed: 371
source: sampler
tool: lean
kind: value
tokens: 251
---
In a $30°$-$60°$-$90°$ triangle, the hypotenuse is $200$. Determine the short leg.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist A B = 200) : dist B C = 100 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h3] at h5
  linarith
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

**thirty_sixty_long_from_short** (9.7). The same triangle; the long leg through `cos (π / 6)`. Conclusion template: `dist A C = ?v`.

```lane
stage: 9.7
lane: thirty_sixty_long_from_short
tool: lean
kind: value
type: expr
hole-type: ℝ
op: thirty_sixty_long_leg(n4, n1, n2, n3)
wording: 30
```

```record
stage: 9.7
lane: thirty_sixty_long_from_short
seed: 7
source: sampler
tool: lean
kind: value
tokens: 317
---
A $30°$-$60°$-$90°$ triangle has short leg $10$. Calculate the long leg.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = 10) : dist A C = 10 * √3 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  have h6 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring] at h5 h6
  rw [Real.cos_pi_div_three, h3] at h5
  rw [Real.sin_pi_div_three] at h6
  linear_combination -h6 + √3 * h5
<|/tool|>
<|A|>10√3<|/A|><|endoftext|>
```

```record
stage: 9.7
lane: thirty_sixty_long_from_short
seed: 76
source: sampler
tool: lean
kind: value
tokens: 328
---
A $30°$-$60°$-$90°$ triangle has short leg $1,000$. Recover the long leg.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = 1000) : dist A C = 1000 * √3 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  have h6 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring] at h5 h6
  rw [Real.cos_pi_div_three, h3] at h5
  rw [Real.sin_pi_div_three] at h6
  linear_combination -h6 + √3 * h5
<|/tool|>
<|A|>1,000√3<|/A|><|endoftext|>
```

**thirty_sixty_short_from_long** (9.7). The same triangle; the long leg is given as `s * √3`. Conclusion template: `dist B C = ?v`.

```lane
stage: 9.7
lane: thirty_sixty_short_from_long
tool: lean
kind: value
type: int
hole-type: ℝ
op: thirty_sixty_short_from_long(n4, n1, n2, n3)
wording: 30
```

```record
stage: 9.7
lane: thirty_sixty_short_from_long
seed: 25
source: sampler
tool: lean
kind: value
tokens: 329
---
In a $30°$-$60°$-$90°$ triangle, the long leg is $50√3$. Solve for the short leg.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist A C = 50 * √3) : dist B C = 50 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  have h6 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring] at h5 h6
  rw [Real.cos_pi_div_three] at h5
  rw [Real.sin_pi_div_three, h3] at h6
  have h7 : (0 : ℝ) < √3 := by positivity
  nlinarith
<|/tool|>
<|A|>50<|/A|><|endoftext|>
```

```record
stage: 9.7
lane: thirty_sixty_short_from_long
seed: 227
source: sampler
tool: lean
kind: value
tokens: 338
---
In a $30°$-$60°$-$90°$ triangle, the long leg is $1,000√3$. Determine the short leg.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist A C = 1000 * √3) : dist B C = 1000 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  have h6 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring] at h5 h6
  rw [Real.cos_pi_div_three] at h5
  rw [Real.sin_pi_div_three, h3] at h6
  have h7 : (0 : ℝ) < √3 := by positivity
  nlinarith
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

**construct_equilateral_altitude** (9.7). The altitude is the perpendicular from `A` to `BC` with foot `D` (`Sbtw ℝ B D C`, `∠ A D B = π / 2`), not the midpoint (§9 F-6). The proof computes the half side `dist B D` in a typed `have` (a constant of the DSL trace, not the answer). Conclusion template: `dist A D = ?v`.

```lane
stage: 9.7
lane: construct_equilateral_altitude
tool: lean
kind: value
type: expr
hole-type: ℝ
op: equilateral_altitude(n1)
```

```record
stage: 9.7
lane: construct_equilateral_altitude
seed: 17
source: sampler
tool: lean
kind: value
tokens: 389
---
An equilateral triangle has side $80$. Drop an altitude. Calculate the altitude.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = 80) (h2 : dist A C = 80) (h3 : dist B C = 80) (h4 : Sbtw ℝ B D C) (h5 : ∠ A D B = π / 2) : dist A D = 40 * √3 := by
  have h6 : ∠ A D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h4.angle₁₂₃_eq_pi]
  have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D B).2 h5
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h6
  have h9 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h4.angle₁₂₃_eq_pi
  have h10 : dist B D = 40 := by nlinarith
  have h11 := Real.mul_self_sqrt zero_le_three
  nlinarith [dist_nonneg (x := A) (y := D), Real.sqrt_nonneg 3]
<|/tool|>
<|A|>40√3<|/A|><|endoftext|>
```

```record
stage: 9.7
lane: construct_equilateral_altitude
seed: 30
source: sampler
tool: lean
kind: value
tokens: 401
---
An equilateral triangle has side $1,998$. Drop an altitude. Determine the altitude.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = 1998) (h2 : dist A C = 1998) (h3 : dist B C = 1998) (h4 : Sbtw ℝ B D C) (h5 : ∠ A D B = π / 2) : dist A D = 999 * √3 := by
  have h6 : ∠ A D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h4.angle₁₂₃_eq_pi]
  have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D B).2 h5
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h6
  have h9 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h4.angle₁₂₃_eq_pi
  have h10 : dist B D = 999 := by nlinarith
  have h11 := Real.mul_self_sqrt zero_le_three
  nlinarith [dist_nonneg (x := A) (y := D), Real.sqrt_nonneg 3]
<|/tool|>
<|A|>999√3<|/A|><|endoftext|>
```

```record
stage: 9.7
lane: construct_equilateral_altitude
seed: 287
source: sampler
tool: lean
kind: value
tokens: 406
---
An equilateral triangle has side $2,000$. Drop an altitude. What is the altitude.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = 2000) (h2 : dist A C = 2000) (h3 : dist B C = 2000) (h4 : Sbtw ℝ B D C) (h5 : ∠ A D B = π / 2) : dist A D = 1000 * √3 := by
  have h6 : ∠ A D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h4.angle₁₂₃_eq_pi]
  have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D B).2 h5
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h6
  have h9 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h4.angle₁₂₃_eq_pi
  have h10 : dist B D = 1000 := by nlinarith
  have h11 := Real.mul_self_sqrt zero_le_three
  nlinarith [dist_nonneg (x := A) (y := D), Real.sqrt_nonneg 3]
<|/tool|>
<|A|>1,000√3<|/A|><|endoftext|>
```

**Beside exemplars, stage 9.7** (STYLE.md §6.3). Design exemplars for the corrected sibling stage, not admissible data. Each lane block below is the verdict table of the sibling; §6.3 of this file gives the proof design.

```lane
stage: 9.7
lane: validate_special_ratio
tool: lean
kind: verdict
type: reject hypotenuse claim => label
type: valid hypotenuse claim => label
op: thirty_sixty_hypotenuse_verdict(n1, n2, n3, n4, n5)
wording: 30
```

```record
stage: 9.7
lane: validate_special_ratio
seed: 5
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-7: the question asks for a verdict, not a ratio
tokens: 264
---
In a $30°$-$60°$-$90°$ triangle, the short leg is $49$ and the hypotenuse is claimed to be $98$. Work out whether the claim holds.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = 49) : dist A B = 98 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h3] at h5
  linarith
<|/tool|>
<|A|>valid hypotenuse claim<|/A|><|endoftext|>
```

```record
stage: 9.7
lane: validate_special_ratio
seed: 10
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-7: the old lane draws only valid instances, so the hypotenuse 50 is changed to 51 to show the reject polarity
tokens: 271
---
In a $30°$-$60°$-$90°$ triangle, the short leg is $25$ and the hypotenuse is claimed to be $51$. Work out whether the claim holds.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = 25) : ¬ dist A B = 51 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h3] at h5
  intro h6
  linarith
<|/tool|>
<|A|>reject hypotenuse claim<|/A|><|endoftext|>
```

```lane
stage: 9.7
lane: reject_hypotenuse_claim
tool: lean
kind: verdict
type: reject hypotenuse claim => label
type: valid hypotenuse claim => label
op: thirty_sixty_hypotenuse_verdict(n1, n2, n3, n4, n5)
wording: 30
```

```record
stage: 9.7
lane: reject_hypotenuse_claim
seed: 19
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-14: one template for both verdicts
tokens: 278
---
In a $30°$-$60°$-$90°$ triangle, the short leg is $999$ and the hypotenuse is claimed to be $1,999$. Work out whether the claim holds.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = 999) : ¬ dist A B = 1999 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h3] at h5
  intro h6
  linarith
<|/tool|>
<|A|>reject hypotenuse claim<|/A|><|endoftext|>
```

```record
stage: 9.7
lane: reject_hypotenuse_claim
seed: 27
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane draws only reject instances, so the hypotenuse 19 is changed to 18 to show the valid polarity
tokens: 262
---
In a $30°$-$60°$-$90°$ triangle, the short leg is $9$ and the hypotenuse is claimed to be $18$. Work out whether the claim holds.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = 9) : dist A B = 18 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h3] at h5
  linarith
<|/tool|>
<|A|>valid hypotenuse claim<|/A|><|endoftext|>
```

```lane
stage: 9.7
lane: unit_short_boundary
tool: lean
kind: value
type: record
read: ($0, $1, $2) => ($0, $1, $2)
hole-type: ℝ ; ℝ ; ℝ
wording: 30
bind: #1=s4
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = #1) : dist B C = ?1 ∧ dist A C = ?2 ∧ dist A B = ?3 := by
proof: (value) => have h4 : ∠ A C B = π / 2 := by linarith
proof: (value) => have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
proof: (value) => have h6 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
proof: (value) => rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring] at h5 h6
proof: (value) => rw [Real.cos_pi_div_three, h3] at h5
proof: (value) => rw [Real.sin_pi_div_three] at h6
proof: (value) => exact ⟨h3, by linear_combination -h6 + √3 * h5, by linarith⟩
---
  intro v1 v2 v3 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ x y c a z1 z2 z3 w1 w2 w3 : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist B C = a → dist B C = z1 ∧ dist A C = z2 ∧ dist A B = z3) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist B C = a → dist B C = w1 ∧ dist A C = w2 ∧ dist A B = w3) → z1 = w1 ∧ z2 = w2 ∧ z3 = w3 := by
    intro x y c a z1 z2 z3 w1 w2 w3 h3 h4 h5 h6 h7 h18 h19
    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)
    obtain ⟨A, B, C, -, -, -, -, h12, h13, h14, h15, h16⟩ := h1 x y (a * Real.sin (x + y) / Real.sin x) h3 h4 (by linarith) (by positivity)
    replace h13 : ∠ A C B = c := by rw [h13]; linarith
    have h17 : dist B C = a := by
      rw [h16]
      field_simp
    exact ⟨(h18 A B C h12 h13 h17).1.symm.trans (h19 A B C h12 h13 h17).1, (h18 A B C h12 h13 h17).2.1.symm.trans (h19 A B C h12 h13 h17).2.1, (h18 A B C h12 h13 h17).2.2.symm.trans (h19 A B C h12 h13 h17).2.2⟩
  exact h2 (30 * π / 180) _ _ _ _ _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t
```

```record
stage: 9.7
lane: unit_short_boundary
seed: 20
source: beside
tool: lean
kind: value
note: §8 B-3: the short leg is drawn; the old lane has the one instance 1
tokens: 354
---
A $30°$-$60°$-$90°$ triangle has short leg $7$. Give all side lengths.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = 7) : dist B C = 7 ∧ dist A C = 7 * √3 ∧ dist A B = 14 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  have h6 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring] at h5 h6
  rw [Real.cos_pi_div_three, h3] at h5
  rw [Real.sin_pi_div_three] at h6
  exact ⟨h3, by linear_combination -h6 + √3 * h5, by linarith⟩
<|/tool|>
<|A|>(7, 7√3, 14)<|/A|><|endoftext|>
```

```record
stage: 9.7
lane: unit_short_boundary
seed: 24
source: beside
tool: lean
kind: value
note: §8 B-3: the short leg is drawn; the old lane has the one instance 1
tokens: 361
---
A $30°$-$60°$-$90°$ triangle has short leg $12$. Recover all side lengths.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = 12) : dist B C = 12 ∧ dist A C = 12 * √3 ∧ dist A B = 24 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  have h6 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring] at h5 h6
  rw [Real.cos_pi_div_three, h3] at h5
  rw [Real.sin_pi_div_three] at h6
  exact ⟨h3, by linear_combination -h6 + √3 * h5, by linarith⟩
<|/tool|>
<|A|>(12, 12√3, 24)<|/A|><|endoftext|>
```

### 5.8 Token budget

Worst-case record tokens per value lane (SmolLM2, EOS included), over every draw of the lane in seeds 1-400; no lane has an admission predicate, so every draw is admitted. "Before" is the v1 body with the v2 phrase (after `recanon.py`); "after" is the v2 body. Measured by rendering each draw with `make_record.py`'s rules (scratch script `sweep_tokens.py`).

| stage | lane | draws | before | after | worst seed |
|---|---|---:|---:|---:|---:|
| 9.1 | remote_from_exterior | 47 | 208 | 208 | 305 |
| 9.1 | triangle_sum | 53 | 201 | 201 | 287 |
| 9.1 | right_complement | 53 | 200 | 200 | 59 |
| 9.1 | exterior_angle | 56 | 209 | 209 | 372 |
| 9.1 | near_degenerate_angle | 47 | 196 | 196 | 205 |
| 9.2 | alternate_interior | 31 | 235 | 235 | 305 |
| 9.2 | corresponding | 37 | 295 | 288 | 127 |
| 9.2 | alternate_exterior | 39 | 353 | 339 | 394 |
| 9.2 | near_right_same_side | 35 | 238 | 238 | 286 |
| 9.2 | same_side | 42 | 246 | 246 | 372 |
| 9.2 | vertical_then_corresponding | 31 | 413 | 391 | 205 |
| 9.3 | apex_from_exterior | 47 | 280 | 273 | 143 |
| 9.3 | base_from_vertex | 53 | 230 | 230 | 287 |
| 9.3 | base_from_other_base | 53 | 156 | 156 | 120 |
| 9.3 | vertex_from_base | 56 | 208 | 208 | 241 |
| 9.3 | near_flat_vertex | 47 | 221 | 221 | 286 |
| 9.4 | recover_hypotenuse_segment | 47 | 431 | 417 | 118 |
| 9.4 | altitude_geometric_mean | 53 | 420 | 406 | 287 |
| 9.4 | leg_projection | 56 | 427 | 413 | 372 |
| 9.4 | solve_other_leg_projection | 55 | 426 | 412 | 389 |
| 9.4 | equal_segment_boundary | 47 | 424 | 410 | 202 |
| 9.5 | parallel_auxiliary_scale | 47 | 474 | 474 | 102 |
| 9.5 | side_scale | 53 | 198 | 198 | 86 |
| 9.5 | solve_scale_from_sides | 42 | 219 | 219 | 289 |
| 9.5 | aa_scale | 56 | 481 | 398 | 266 |
| 9.5 | recover_reference_side | 55 | 195 | 195 | 389 |
| 9.5 | construct_midline_similarity | 47 | 206 | 186 | 286 |
| 9.6 | find_other_area | 47 | 330 | 330 | 305 |
| 9.6 | common_height | 53 | 323 | 323 | 127 |
| 9.6 | common_base_height_ratio | 53 | 345 | 345 | 51 |
| 9.6 | recover_base_ratio | 56 | 454 | 435 | 372 |
| 9.6 | equal_base_boundary | 47 | 291 | 291 | 286 |
| 9.6 | total_area_partition | 47 | 436 | 436 | 205 |
| 9.7 | fortyfive_perimeter | 28 | 445 | 412 | 213 |
| 9.7 | inverse_scale_triangle | 28 | 339 | 306 | 111 |
| 9.7 | thirty_sixty | 33 | 303 | 282 | 107 |
| 9.7 | scale_ratio_table | 29 | 483 | 450 | 369 |
| 9.7 | thirty_sixty_long_from_short | 29 | 376 | 355 | 173 |
| 9.7 | thirty_sixty_short_from_hypotenuse | 23 | 302 | 281 | 371 |
| 9.7 | fortyfive_leg_from_hypotenuse | 38 | 342 | 309 | 67 |
| 9.7 | construct_equilateral_altitude | 31 | 441 | 414 | 287 |
| 9.7 | thirty_sixty_short_from_long | 26 | 389 | 368 | 227 |
| 9.7 | fortyfive | 31 | 360 | 327 | 378 |

What the shortening pass changed (each change kernel-checked on the lane's largest draws, and the lint checks every record):

- `EuclideanGeometry.angle_eq_pi_iff_sbtw.2 hN` became `hN.angle₁₂₃_eq_pi` (Mathlib's `Sbtw.angle₁₂₃_eq_pi`): 7-14 tokens per use, in 9.1, 9.2, 9.3, 9.4 and 9.7 construct_equilateral_altitude.
- 9.7: the right angle is `∠ A C B = π / 2` by `linarith` from the stated `90 * π / 180`, and the `sin`/`cos` lemmas read the angle at `B`. This removes the `angle_comm` rewrite of the right angle and the `dist_comm B A` rewrite. `√2 * √2 = 2` is `Real.mul_self_sqrt zero_le_two` with no stated type. The savings are 21-33 tokens per lane.
- 9.5 aa_scale: the six named arguments of `similar_of_angle_angle` are dropped (the hypothesis `h4` fixes the points by unification), and the scale is recovered by `mul_right_cancel₀ (dist_ne_zero.2 h2) (by linarith)` in place of a five-line case split. 481 to 398.
- 9.6 recover_base_ratio: `|x|` by `mul_right_cancel₀ (abs_ne_zero.2 h1) (by linarith)` in place of an `nlinarith` block. 454 to 435.
- 9.5 construct_midline_similarity: L68 (the midpoints are used once, so `midpoint ℝ A B` is written in place). 206 to 186.

No sampler record exceeds 512; the largest are 9.5 parallel_auxiliary_scale (474), 9.7 scale_ratio_table (450, three holes) and 9.6 total_area_partition (436). Fixed costs of the conventions: `EuclideanSpace ℝ (Fin 2)` is 12 tokens, and each qualified `EuclideanGeometry.` prefix is about 4 (STYLE.md §5.1 requires qualified names). The 9.6 records pay for the point type three times (the `Fact` binder, the `Orientation` binder and the points).

Beside exemplars (design exemplars, not admissible; "first" is the first version of this migration, "after" the shortened one):

| stage | lane | first max | after min | after max (v2) | after max (v2.1, W2B) |
|---|---|---:|---:|---:|---:|
| 9.1 | validate_triangle_sum | 1089 | 224 | 908 | 867 |
| 9.1 | reject_triangle_sum | 1088 | 225 | 907 | 866 |
| 9.2 | converse_parallel_check | 975 | 655 | 947 | 947 |
| 9.2 | reject_parallel_claim | 970 | 654 | 942 | 942 |
| 9.2 | same_side_converse | 983 | 625 | 955 | 955 |
| 9.2 | reject_same_side_sum | 984 | 621 | 956 | 956 |
| 9.3 | validate_isosceles_angles | 1198 | 273 | 1017 | 507 |
| 9.3 | reject_isosceles_angles | 1196 | 276 | 1015 | 507 |
| 9.4 | validate_altitude | 446 | 421 | 432 | 432 |
| 9.4 | reject_altitude_claim | 445 | 414 | 431 | 431 |
| 9.5 | reject_correspondence | 836 | 388 | 792 | 448 |
| 9.5 | validate_similarity_ratios | 835 | 385 | 791 | 447 |
| 9.6 | validate_common_height | 481 | 374 | 481 | 481 |
| 9.6 | reject_height_mismatch | 466 | 372 | 466 | 466 |
| 9.7 | validate_special_ratio | 316 | 292 | 295 | 295 |
| 9.7 | reject_hypotenuse_claim | 325 | 289 | 304 | 304 |
| 9.7 | unit_short_boundary | 397 | 368 | 376 | 376 |

v2.2 (REVIEW-2 B-4): the answer of `unit_short_boundary` is the triple (short leg, long leg, hypotenuse), and the v2.1 statement compared only the last two. Its `read:` template dropped `$0`. The statement now also concludes `dist B C = ?1`, so the tool compares all three parts of the answer. The re-rendered exemplars are 379 and 388 tokens (seeds 20 and 24).

The construction lemma is shorter in the shortened version. The first vertex is `0`, the second is `!₂[1, 0]`, and the angle lemma is stated only for the vector `!₂[1, 0]` against a scaled unit vector. The angle at `B` then comes from `InnerProductGeometry.angle_neg_left` in place of a second vector identity, and the sine facts used once are inlined. The 9.5 witness distances share one `have`. The 9.2 converse drops a type ascription on `positiveOrientation`.

Wave 2 (W2B, v2.1) shortened the valid polarities again, each change kernel-checked on both exemplars. 9.3: the apex construction `A = 0`, `B = (1, 0)`, `C = (cos a, sin a)` gives `AB = AC` by `simp` and the apex angle by one `arccos_cos`; pons asinorum and the angle sum give both base angles. The law-of-sines lemma is gone from 9.3 (1,017 to 507). 9.5: `¬ Collinear` is `collinear_iff_eq_or_eq_or_sin_eq_zero` with the right angle from `inner_eq_zero_iff_angle_eq_pi_div_two`, closed by `norm_num`; the distances and the similarity close with one `all_goals norm_num [dist_smul₀, norm_smul, EuclideanSpace.norm_eq, Fin.sum_univ_two, Fin.forall_fin_succ]` (792 to 448). 9.1: the vector identity closes by `ext i; fin_cases i <;> simp <;> field_simp; rw [Real.sin_add]; ring`, and `A ≠ B` is `Ne.symm (by simp)` (908 to 867). The same 9.1 lemma is not shared with 9.3: the apex construction is 360 tokens shorter than instantiating it there.

The beside records over 512 are the valid polarity of 9.1 and both polarities of the 9.2 converse. The reasons are in the coverage notes (STYLE.md §9, L91): an `∃` over a triangle with two prescribed angles needs the construction lemma in the body (9.1), and the 9.2 converse needs the oriented-angle argument (the negative polarity reuses the scalar extraction). Length never rejects a tool record (STYLE.md §9).

## 6. Contract check

### 6.1 What the question fixes

Each lane has one question template, so the wording fixes the lane ("alternate interior", "exterior angle at C", "hypotenuse segments", "45°-45°-90°"). The lane fixes the Lean template: which points exist, which hypotheses in which order, which conclusion, and which proof. The draw fills the values, and the question shows the unit. So a question maps to exactly one body, given STYLE.md and the role map of §9 F-1.

### 6.2 Choices the question does not disclose, and how each is made canonical

| choice | where | resolution |
|---|---|---|
| Point names for unnamed objects (∠1, ∠2, lines `l`, `m`, the extension point, the foot of the altitude) | 9.1 exterior, 9.2 all, 9.3 apex_from_exterior, 9.4 all, 9.7 construct_equilateral_altitude | Fixed role map per lane (§9 F-1). |
| Which vertex holds "one remote interior angle" | 9.1 remote_from_exterior | `A`, as in the DSL's `given: … remote_angle(A)`. |
| Which side is extended for "exterior angle at X" | 9.1, 9.3 | The side from the alphabetically first other vertex, through X, to `D` (§9 F-1). Both extensions give equal angles, so without a rule the target is non-unique. |
| Which segment is "one hypotenuse segment", which leg is "adjacent" | 9.4 | `AD` is the first or the named segment; the adjacent leg of `AD` is `AC`, of `BD` is `BC`. |
| Point names when the question names no triangle | 9.1 near_degenerate_angle, 9.3 near_flat_vertex, 9.6 common_base_height_ratio, recover_base_ratio, total_area_partition, 9.7 all | §9 F-1. |
| Orientation and the sign of the area | 9.6 all | Area is `\|o.areaForm …\| / 2` for an arbitrary `o`, so the orientation is universally quantified, never chosen (C-17). |
| Degrees or radians in the statement | every angle lane | Mirror the question (C-03, §9 F-3). |
| Unused givens | 9.7, 9.13 (the angle at `A`: the first 45°, or the 30°) | Not stated: the right angle and `∠ A B C` fix it, and a hypothesis no proof uses is a kernel warning, which R-1 would train as the response (§9 F-11, W-WARN 2026-10-05; until then always stated and the warning accepted). The op reads the number and checks it. |
| Hint order, `have` names, lemma arguments | all | Fixed per lane; `h1..hn` in introduction order (STYLE.md §5.2); `angle_comm` and `dist_comm` take explicit points (C-12). |
| Nondegeneracy hypotheses | all triangles | Only the one the proof needs, in the first position (C-16). |
| Plural answers ("the base angles", "the side table") | 9.3 base_from_vertex, near_flat_vertex, 9.7 scale_ratio_table | A conjunction in the question's or the DSL answer's order (C-15). |

Generator choices that the question does not disclose: none that change the answer. The unit choice is visible, and the 9.4 table draws are printed.

### 6.3 Verdict lanes and constant lanes

| stage | lane | draws | distinct answers | answer | distinct questions |
|---|---|---:|---:|---|---:|
| 9.1 | validate_triangle_sum | 42 | 1 | `valid triangle angles` | 42 |
| 9.1 | reject_triangle_sum | 55 | 1 | `reject triangle claim` | 53 |
| 9.1 | equiangular_check | 47 | 1 | `60°` | 5 |
| 9.2 | same_side_converse | 36 | 1 | `parallel` | 32 |
| 9.2 | reject_parallel_claim | 35 | 1 | `reject parallel claim` | 24 |
| 9.2 | converse_parallel_check | 30 | 1 | `parallel` | 29 |
| 9.2 | perpendicular_transversal | 37 | 1 | `90°` | 3 |
| 9.2 | reject_same_side_sum | 23 | 1 | `reject parallel claim` | 15 |
| 9.2 | construct_parallel_copy | 24 | 1 | `parallel line` | 22 |
| 9.3 | validate_isosceles_angles | 42 | 1 | `consistent isosceles angles` | 37 |
| 9.3 | reject_isosceles_angles | 55 | 1 | `reject isosceles claim` | 40 |
| 9.3 | equilateral_boundary | 47 | 1 | `60°` | 5 |
| 9.4 | validate_altitude | 53 | 1 | `valid altitude` | 14 |
| 9.4 | reject_altitude_claim | 42 | 1 | `reject altitude claim` | 14 |
| 9.4 | near_boundary_projection | 47 | 1 | `10` | 5 |
| 9.5 | reject_correspondence | 53 | 1 | `reject correspondence` | 49 |
| 9.5 | validate_similarity_ratios | 47 | 1 | `consistent ratios` | 23 |
| 9.6 | validate_common_height | 42 | 1 | `consistent equal heights` | 18 |
| 9.6 | reject_height_mismatch | 55 | 1 | `reject common-height claim` | 44 |
| 9.7 | validate_special_ratio | 30 | 1 | `valid special-right ratio` | 20 |
| 9.7 | reject_non_special_angles | 33 | 1 | `reject special-right shortcut` | 2 |
| 9.7 | reject_hypotenuse_claim | 22 | 1 | `reject hypotenuse claim` | 15 |
| 9.7 | unit_short_boundary | 19 | 1 | `1, √3, 2` | 2 |

Counts are from `dump_lanes.py --stages 9.1 … 9.7 --seeds 400`. Every lane in the table has exactly one answer.

The old lanes stay as they are (R1). What Lean states for the corrected siblings, each kernel-checked on the two exemplars of every lane (34 bodies, 2026-09-26, on the 3070):

| sibling | valid polarity | negative polarity | notes |
|---|---|---|---|
| 9.1 angle triple | `∃ A B C, A ≠ B ∧` three angles, proved by the construction lemma (NONE-LANES-1 §2 variant b): `A = 0`, `B` on the x-axis, `C` at angle `x` with length from the law of sines | `¬ ∃ …`, by the angle sum | the three angles need no nondegeneracy beyond `A ≠ B`: positive angles that sum to π force a real triangle |
| 9.2 corresponding, same-side | `∀` configuration: `line[ℝ, A, B].Parallel line[ℝ, C, D]` from the oriented angles (A3's proof, then `vectorSpan_pair`) | `¬ line[ℝ, A, B].Parallel line[ℝ, C, D]`: a parallel gives `D -ᵥ C = r • (A -ᵥ B)`; `r < 0` puts `D` on the opposite side, `r = 0` puts `D` on the line, `r > 0` forces equal (or supplementary) angles | replaces A3's signed scalar, which was not proved equal to `Parallel` (§8 B-15) |
| 9.3 isosceles triple | `∃` with `dist A B = dist A C` and the three angles, by the apex construction `A = 0`, `B = (1, 0)`, `C = (cos a, sin a)`, then pons asinorum and the angle sum | `¬ ∃ …`, by pons asinorum and the angle sum | the question names the vertex of each angle (§8 B-16) |
| 9.4 altitude | `∃ A B C D` with the right angle, `Sbtw ℝ A D B`, the right angle at `D` and the three lengths, by the rational witness `A = (−p, 0)`, `B = (q, 0)`, `C = (0, h)`, `D = 0` | `¬ ∃ …`, by three Pythagoras instances and the betweenness sum | the right angle at `C` and `Sbtw` already exclude a degenerate triangle, so no `AffineIndependent` is added |
| 9.5 correspondence | `∃ A B C D E F, ¬ Collinear ℝ {A, B, C} ∧` the ratio and the two sides `∧` the similarity `∃ x, ∀ i j, dist … = x * dist …` | `¬ ∃ …`: the similarity scale equals the ratio, so `BC = ratio · EF` | `¬ Collinear ℝ {A, B, C}` is the triangle condition A3's form lacked; it is equivalent to `AffineIndependent ℝ ![A, B, C]` and shorter (§8 B-17) |
| 9.6 common height | `∃ A B C D` with `A -ᵥ B = (k : ℝ) • (B -ᵥ C)` (so `B` lies on `AC` and `AB/BC = k`) and the two areas, for every orientation `o` | `¬ ∃ …`: the area of `ABD` is `k` times the area of `CBD` | the ratio is one slot `(##1 : ℝ)`, so an integer ratio and a fraction share one template |
| 9.7 hypotenuse claim | `∀` 30°-60°-90° triangle with short leg `s`: `dist A B = h` | `¬ dist A B = h` | both by `sin_angle_mul_dist_of_angle_eq_pi_div_two` |
| 9.7 side table | value lane: `dist A C = s * √3 ∧ dist A B = 2 * s` from the drawn short leg `s` | | its `u` reuses the construction lemma |

**Exclusivity of the `∀` forms.** A `P` / `¬ P` table under hypothesis binders is exclusive only when the hypotheses are satisfiable at the instance (STYLE.md §5.3, v2.1 non-vacuity). The lanes carry `witness:` lines, and the linter builds `theorem w : ∃ <data binders>, <hypotheses>` at every exemplar and kernel-checks it (L56). 9.2 corresponding and same-side (4 lanes): a general lemma, `B = 0`, `C = (1, 0)`, `F = (2, 0)`, `A` at angle `a`, `D = C + (cos θ, sin θ)`, same side by `sSameSide_smul_vsub_vadd_left` (G2's scratch proof, cleaned of linter warnings; the same-side lanes take `θ = π − #2`). 9.7 hypotenuse claim (2 lanes): the construction lemma of the 9.1 `u` proofs with `r = 2s`. 9.6 common height (2 lanes): the only hypothesis is `[Fact (finrank = 2)]`, witnessed by the standard basis orientation and `simp`. The `∃` forms of 9.1, 9.3, 9.4 and 9.5 need no witness: `¬ ∃ …` is the negation of `∃ …` with no binders.

**Why a sibling and not the old lane.** Every old verdict lane draws one label, so an old-stage tool guess is a copy of its template (STYLE.md §6.2). The sibling draws both labels under one template (§8 B-1). The exemplars change the old instance's numbers only where the old lane never draws the other polarity; each record's `note:` says which values changed (STYLE.md §6.3). The six `none` lanes have one instance or a label answer; no sibling makes their answer vary.

**Ruled (P1, maintainer 2026-09-26).** The valid polarities of 9.1, 9.3 and 9.5 keep the real Lean construction proof, not the arithmetic shadow (about 130 tokens). Wave 2 (W2B) shortened them: 9.3 uses an apex construction (`A = 0`, `B = (1, 0)`, `C = (cos a, sin a)`, so only the apex angle is computed and pons asinorum plus the angle sum give the base angles); 9.5 proves `¬ Collinear` by `collinear_iff_eq_or_eq_or_sin_eq_zero` and a right angle; 9.1 keeps the law-of-sines construction with a shorter vector identity. §5.8 has the counts.

### 6.4 Answer-in-question cases

9.2 alternate_interior, corresponding, alternate_exterior, vertical_then_corresponding and 9.3 base_from_other_base answer with a value the question gives (claim-echo; the root `CLAUDE.md` marks 9.2 as deliberate: the theorem is an equality). In the Lean record the value appears twice, in a hypothesis and in the conclusion. What the model learns there is the statement and the proof shape. The records stay `record`.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies (`lean` class). Family-specific exclusions:

- A phrase that names a method: "using coordinates", "with vectors", "by the law of sines". The proofs are synthetic with a fixed lemma set; a coordinate proof is a different body, and the vector encoding of 9.2 (C-08) is not what "with vectors" suggests.
- A phrase that restates a value ("Prove that ∠C = …"): it leaks the answer.
- A phrase that implies a verdict ("Check in Lean whether …"): it pairs a value question with a verdict shape.

A suffix phrase after an imperative that ends in `.` reads correctly; after `What is $x$.` (a question that ends in `.`, §8 B-14) it reads oddly but does not block the record.

## 8. Beside-stage requirements

Each pilot defect, restated as a requirement for a corrected sibling stage (R1). The old stages are not edited. "Blocks" says whether the defect blocks the tool record of the old lane.

| id | requirement for the sibling stage | evidence | blocks |
|---|---|---|---|
| B-1 | A verdict check has one question template for both verdicts, and the verdict is drawn independently of the template. No template word decides the verdict ("both equal", "but", "claimed … but"). The beside exemplars of §5 are the templates, one per sibling, with these label pairs: 9.1 `valid triangle angles` / `reject triangle claim`; 9.2 `parallel` / `not parallel`; 9.3 `consistent isosceles angles` / `reject isosceles claim`; 9.4 `valid altitude` / `reject altitude claim`; 9.5 `valid correspondence` / `reject correspondence`; 9.6 `consistent equal heights` / `reject common-height claim`; 9.7 `valid hypotenuse claim` / `reject hypotenuse claim`. | Every verdict lane has one answer over seeds 1-400 (§6.3). `validate_similarity_ratios` says the two ratios "both equal $3/2$"; `validate_common_height` states equal base and area ratios; `reject_*` templates say "but". | yes: the 16 verdict lanes are `beside` |
| B-2 | The valid polarity of a check is an existence statement proved in the body: the construction lemma (NONE-LANES-1 §2 variant b) for angle triples, a rational witness where one exists (9.4, 9.5, 9.6). The question states every value the statement needs (both areas in 9.6, both sides in 9.5), so the sibling never asks the model to invent a witness value. | NONE-LANES-1 §2 and §3.1: both polarities of every band-9 verdict pair kernel-check; the exemplars of §5 re-check them. v1's claim that the valid polarity had no statement was wrong. | yes (with B-1) |
| B-3 | No constant instance. `near_boundary_projection` folds into `altitude_geometric_mean` and `perpendicular_transversal` into `alternate_interior` (both already draw the instance). `unit_short_boundary` becomes a 30°-60°-90° side-table lane with a drawn short leg. `equiangular_check` and `equilateral_boundary` state a theorem whose value is fixed (60°); they stay DSL-only or are dropped. | `equiangular_check`, `equilateral_boundary` (`60°`), `perpendicular_transversal` (`90°`), `near_boundary_projection` (`10`), `unit_short_boundary` (`1, √3, 2`), `reject_non_special_angles` (30°, 45°, 105°): one instance each (§6.3). | yes: `none` |
| B-4 | 9.4 values come from a generated family of Pythagorean configurations, not from tables of 4-5 fixed triples. | 9.4 value lanes have 2-4 distinct answers over seeds 1-400 (`recover_hypotenuse_segment`: `100`, `16`). | no |
| B-5 | A "near" or "boundary" lane has more than a handful of instances. | `near_degenerate_angle` answers `1°` or `2°`; `near_flat_vertex` `88°` or `89°`; `near_right_same_side` 4 answers; `equal_base_boundary` 3 answers. | no |
| B-6 | No fused computation in one trace line. | `x=3,465÷99/100=3,500` (9.5 seed 1), `[1]=99/100×99,900` then `98,901` (9.6 seed 3). | no (DSL only) |
| B-7 | A question that asks for "the ratio" is answered with a ratio, or the question asks for the verdict. | 9.7 `validate_special_ratio`: "Work out the ratio." → `valid special-right ratio`. | yes (with B-1) |
| B-8 | A construction task has a checkable answer (a value or a proposition), not a fixed label. | 9.2 `construct_parallel_copy`: "Give the constructed line." → `parallel line` for every draw. | yes: `none` |
| B-9 | "Scale" is defined in the question ("the multiplier of the ratio 1 : 1 : √2"), or the question asks for a leg. | 9.7 `inverse_scale_triangle`: "Give its scale." The record reads the scale as the leg `AC`, the same statement as `fortyfive_leg_from_hypotenuse`. | no |
| B-10 | A question whose trace names points names them too. | 9.6 `recover_base_ratio`, `common_base_height_ratio`, `total_area_partition`: the question names no points; the trace writes `[ABD]/[CBD]=AB/BC`. The Lean role map (§9 F-1) fixes the names. | no |
| B-11 | The equilateral altitude shows its Pythagoras step. | 9.7 `construct_equilateral_altitude`: `short_leg=s` then `altitude=s√3`. | no (DSL only) |
| B-12 | No prose inside math mode as the last trace line. | `$altitude_claim_valid$`, `$corresponding_ratios_fixed$`, `$legs_equal_the_scale$`. | no (DSL only) |
| B-13 | A label answer carries no `numeric_answer`. | 9.3 `reject_isosceles_angles` sets `numeric_answer=float(vertex)`. | no |
| B-14 | The query bank is position-aware: an imperative ends in `.`, a `What is` ends in `?`, and "Compute the claim" / "Obtain whether" do not occur. | `What is $x$.` (9.1 seed 6), `Compute the claim.` (9.2 seed 7). Same class as the root `CLAUDE.md` query-bank defect. | no |
| B-15 | The parallel-line converse concludes `line[ℝ, A, B].Parallel line[ℝ, C, D]` (or its negation), the Mathlib notion of parallel lines. The transversal meets `l` at `B` and `m` at `C`, and the question says at which point each angle sits. | A3's sibling concluded the signed scalar `∃ x, 0 < x ∧ D -ᵥ C = x • (A -ᵥ B)`, which is not proved equal to `Parallel` (NONE-LANES-1 §6). The exemplars of §5.2 prove `Parallel` and `¬ Parallel` directly. The old converse questions do not say which angle is at which line. | yes (with B-1) |
| B-16 | An angle-triple question names the vertex of each angle (`∠A`, `∠B`, `∠C`) and states all three. Verdict siblings draw angles in one unit per template (degrees in the exemplars). | 9.3 `validate_isosceles_angles` lists three angles with no vertex, so which is the apex is a hidden choice; `reject_isosceles_angles` states only the two base angles. A lane block's verdict table holds one template per label, so a sibling that mixed degree and radian surfaces would need two tables (§11). | yes (with B-1) |
| B-17 | A similarity-correspondence check states the ratio and both corresponding sides, and asserts that `ABC` is a triangle. | `validate_similarity_ratios` gives only "both ratios equal"; A3's sibling statement had no nondegeneracy, so a degenerate `ABC` met it. The exemplars add `¬ Collinear ℝ {A, B, C}`. | yes (with B-1) |
| B-18 | A scale-factor question states its direction ("the scale factor from `DEF` to `ABC`", or "`BC/EF`"). | REVIEW-1 m-13: 9.5 `solve_scale_from_sides` asks "Calculate the scale factor" with sides `BC=200`, `EF=198` → `100/99`; the DSL always divides the first side by the second (42/42 draws), but the question does not say so. The Lean record states the scale `x` with `dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j)`, the DSL's direction. | no: the lane stays `record` |

## 9. Conventions decided

The pilot's conventions are resolved in [STYLE.md Appendix A.2](../STYLE.md#a2-lean-bands-9-30) (geometry C-01 to C-17). Superseded there: C-02 (`open EuclideanGeometry in`; now line 2 `open EuclideanGeometry Real`), C-06 (`e1..en` intermediates; now `h` numbers continue), C-11 (guess without commas; now the DSL answer), C-12's `open Nat` trap (gone), C-14 (verdict types; §6.3 here). Untyped `have hN := <lemma> <args>` for a lemma instance follows STYLE.md §5.1 as amended on 2026-09-26.

Family-specific conventions beyond STYLE.md:

| id | convention | reason | rejected |
|---|---|---|---|
| F-1 | **Role map per lane.** Triangle vertices keep the question's letters. The exterior angle at X extends the side from the alphabetically first other vertex through X to `D` (9.1 `Sbtw ℝ A C D`; 9.3 `Sbtw ℝ A B D`). Parallel lines: `A`, `B` on `l`, `C`, `D` on `m`, transversal `BC`, `E` beyond `B`, `F` beyond `C`, `G` beyond `B` on `l`; `∠1` is at `B`. Altitude: right angle at `C`, foot `D`, `Sbtw ℝ A D B`, the first segment is `AD`. Special right triangles: vertices in the question's angle order (`A` = 30° or 45°, `B` = 60° or 45°, `C` = 90°); "a leg" is `AC`. Equilateral altitude: foot `D` on `BC`. Unnamed area pairs: base `AB`, apexes `C` then `D`; a cevian from `D` meets `AC` at `B`. Distances and angles use alphabetical names (`dist B D`, `∠ A C B`; C-05). | Without a rule, one question admits several true statements. | Per-instance names from the IR (the name would depend on something invisible). The pilot's `E` for the 9.3 extension point and `dist D B` in 9.4 (not alphabetical). |
| F-2 | **Real binders** are `x`, then `y` (STYLE.md §5.2): the parallel scalar (`D -ᵥ C = x • (A -ᵥ B)`), the height decomposition coefficient, the unknown scale, the `generalize` atom in 9.6, the `∃` scalars of the intercept theorem. The orientation binder is `o`, Mathlib's own name. | STYLE.md fixes `x y z` for unnamed reals. | The pilot's `r`, `s`, `u`, `w`. |
| F-3 | **Radian surface.** A radian question writes its angles as it shows them (`π / 4`, `5 * π / 6`, a right angle as `π / 2`), the hole is the radian term, and `type: expr`. The proof text is the degree lane's proof. | The statement mirrors the question (C-03); one proof per lane. | Converting to degrees (hidden work). |
| F-4 | **Ratio literals.** `AD/AB=99/100` is `(99 / 100 : ℝ)` in a scalar multiplication, a shared-altitude ratio `k` is `(-(p / q) : ℝ)` or `(-k : ℝ)`, a base ratio `m:n` is `m / n`. | The question's form (STYLE.md §5.2); the ascription sits on the literal whose type no binder fixes. | Reduced or decimal ratios. |
| F-5 | **Equal bases** "`AB=BC`, sharing a height" is `A -ᵥ B = (-1 : ℝ) • (C -ᵥ B)`, the `common_height` template at ratio 1. | One encoding for the common-height family. | `dist A B = dist B C` plus collinearity: a longer proof for the same fact. |
| F-6 | **Altitude of the equilateral triangle** is the perpendicular foot: `Sbtw ℝ B D C` and `∠ A D B = π / 2`, conclusion `dist A D`. | "Drop an altitude" defines the foot by perpendicularity. | The pilot's `midpoint ℝ B C` (a consequence, stated as the definition). |
| F-8 | **Uniqueness proofs `u` (STYLE.md §5.4).** Each lane has one proof text for all its templates (degree and radian). It proves a key lemma over the lane's parameters: any two values that satisfy the statement for every configuration are equal. The proof builds one configuration with the construction lemma (a triangle with angles `x`, `y` and side `r`: `A = 0`, `B = r • (cos 0, sin 0)`, `C` at angle `x` with length from the law of sines; NONE-LANES-1 §2 variant b) or with coordinates (9.4, 9.5 parallel_auxiliary_scale, 9.6, 9.7 equilateral), applies both hypotheses to it, and closes with `linarith`. The instance numbers enter only by unification (`key _ _ … h t`), so the text has no slots. 9.6 builds its configuration for an orientation `o` from `EuclideanSpace.basisFun`. | A proof per template or per instance would be a hidden choice (STYLE.md §5.5). The `u` of a claim-echo lane (9.2 alternate_interior) still needs a configuration: without one, every value satisfies a statement whose hypotheses fail. | A `u` that only rewrites the hypotheses: it proves nothing when the hypotheses are unsatisfiable. |
| F-9 | **Sibling statement forms.** An `∃` verdict states the configuration and its values (9.1, 9.3-9.6); a `∀` verdict states the configuration as binders and the property as the conclusion (9.2, 9.7). The 9.6 ratio is `A -ᵥ B = (k : ℝ) • (B -ᵥ C)`, not the value lanes' `(-(p / q) : ℝ) • (C -ᵥ B)`, so one slot covers integer and fraction ratios under one verdict template. | A verdict table has one template per label (STYLE.md §5.3). | The value lanes' two ratio templates (F-4): they need two verdict templates per label. |
| F-10 | **Wording numbers** (STYLE.md §8.4.1). 9.2 alternate_interior, corresponding, alternate_exterior, same_side: `1` and `2`, the labels of `∠1` and `∠2`. 9.2 vertical_then_corresponding: `1`, `2` and `3`, the labels of `∠1`, `∠2` and `∠3`. v2 did not declare `2`, because L31 found the numeral in the statement's `Fin 2`; STYLE.md v2.1 (G2, L31) no longer counts the carrier dimension, so the label is declared like the others. Consequence: in these five lanes a given equal to 1, 2 or 3 is not checked by L31 (a drawn angle of 1°, 2° or 3° is still written in the statement by the lane template). | The labels name angles; they are not givens. | Encoding the labels in point names only (the question still prints them). |
| F-11 | **The third angle of a special right triangle** (W-WARN, 2026-10-05). A 45°-45°-90° or 30°-60°-90° statement (9.7, 9.13) states the right angle `∠ A C B` and the angle the proof uses, `∠ A B C` (45° or 60°); it does not state `∠ B A C`. The op still reads that number and refuses a draw that states another value (`fixed`), and `u` builds its configuration with it. In the 30°-60°-90° lanes the question's 30 then reaches no statement, so the lanes declare `wording: 30` (STYLE.md §8.4.1). Consequence: in those lanes a given equal to 30 is not checked by L31; the leg reaches the statement through the op in every draw, so no given is dropped by it. A 45°-45°-90° statement keeps the number 45 in `∠ A B C`. | The angle sum fixes the third angle, so its hypothesis is never used: the kernel printed `Variable name h1 is not explicitly referenced` for all 665 admitted rows of 9.7 and 9.13 (seeds 1-400), and R-1 made that warning the trained response. maintainer 2026-10-05: no record trains a kernel warning; resolve the cause. Dropping a hypothesis makes the theorem stronger, not weaker: it still implies the question's claim. | (a) Keep the hypothesis and accept the warning (the v2 rule; ruled out). (b) Name it `_h1`: the linter goes quiet, but the statement still carries a hypothesis no proof uses, and Mathlib's `unusedArguments` linter refuses such a lemma. (c) Join the three angles in one conjunction hypothesis: the same unused fact, hidden from the linter. (d) A proof line that touches `h1` without need: a no-op step (lean-recipes.md §4). (e) State the two acute angles and derive the right angle from the angle sum: it drops the 90 instead, adds the distinctness proofs the angle sum needs, and Mathlib's right-triangle lemmas take `∠ = π / 2`. |
| F-7 | **9.4 proof shape.** One typed `have` for the second right angle at `D`, then `nlinarith` with the three Pythagoras instances, the betweenness sum and `dist_nonneg` of the goal distance as hints. | One proof text for all five 9.4 lanes; only the goal pair changes. | Untyped `have` per lemma (the pilot's `e1..e4`): more lines for the same hints. |

## 10. Open questions for the maintainer

- **Q-1 (9.6 faithfulness):** 9.6 uses `Orientation.areaForm` as area (C-17). Mathlib's docstring says it is area "morally", not by a proved measure. The recommendation stays: accept it; it is the form Mathlib says area should be built on.
- **Q-2 (9.2 faithfulness):** the value lanes state parallelism as `D -ᵥ C = x • (A -ᵥ B)` with a sign (C-08). The kernel checks real direction and angle facts, but "alternate interior" becomes the sign of `x`, a Lean idiom the model must learn. The converse siblings now conclude `AffineSubspace.Parallel` (§8 B-15), so the file has two encodings of "parallel". Should the value lanes move to `Parallel` too? That would need `Parallel` plus a same-side hypothesis, and the proofs would first extract the scalar.
- **Q-3 (IR units):** an angle answer needs a unit. Add `unit: deg | rad` to `olympiad.ir.2`, or type angle answers `expr`?
- **Q-4 (ruling P1): resolved 2026-09-26.** The real construction proof stays (§6.3). An open follow-up is in §11: a `∀` reframing of the 9.1 and 9.3 siblings that moves the construction into `witness:` (not applied; it changes what the statement asserts).
- **Q-5 (B-9):** is "scale" of a 45°-45°-90° triangle the leg? The records assume so.

## 11. Not verified

- **Lint.** `flock /tmp/olympiad-phaseB-local.lock ./.venv/bin/python scripts/trace_design/lint_records.py --jobs 2 docs/specs/02-track-b-curriculum-and-rl/traces/band-09-geometry/foundations-strategy.md` (2026-09-26, W2B, working tree on `f80e82e`, STYLE.md v2.1, Lean on the 3070, 22 of 258 Lean bodies run fresh, the rest cached) printed `SUMMARY PASS (v2 rules): admissible records 114 (114 pass, 0 fail; python 0/0, lean 114/114), beside design exemplars (NOT admissible) 34/34, controls 0/0, violations 0`, exit 0. It warned about the 6 beside lanes over 512 tokens (§5.8). The v2 lint of G2 (on `3aecfb7`) is superseded; under v2.1 the file first failed 32 violations (16 L31 on the `∠2` label, 16 L56 missing `witness:`).
- **What the linter does not check.** L56 draw checks run only for `record` lanes, so the beside verdict tables are checked on their exemplars only. Non-vacuity is now checked (`witness:`, L56), but only at the exemplar instances; a sibling draw whose hypotheses cannot hold (for example a 9.2 angle of 180°) is not covered.
- **Draws outside the sweep.** Each value lane's `u` and body were kernel-checked on up to 25 distinct bodies per lane (the largest by token count first), 0 errors, axioms clean (scratch harness, 2026-09-26). Lanes with fewer distinct bodies were checked on all of them. Draws beyond those 25 are covered by the template only.
- **Beside exemplars.** The 34 bodies and the 16 `witness` theorems kernel-check (lint above). No sibling generator exists; the questions are G2's wording.
- **Shortening.** The pass is recorded in §5.8. It is a search by hand, not a proof of minimality: the remaining bodies may have shorter faithful forms that were not found. Attempts that failed in Lean (2026-09-26): dropping `dist_nonneg (x := B) (y := D)` from the 9.4 `nlinarith` and `dist_nonneg (x := A) (y := D)` from 9.7 construct_equilateral_altitude (`linarith failed to find a contradiction` in both); proving the witness's `A ≠ B` by `simp` (unsolved goals) and by `norm_num [EuclideanSpace.ext_iff]` (unknown constant). `ne_of_apply_ne (· 0) (by simp)` checks but its binder carries no type (STYLE.md §5.2), so the typed `fun v : EuclideanSpace ℝ (Fin 2) => v 0` is kept.
- **Wave-2 shortening attempts (W2B, 2026-09-26), each run on the 3070.** Kept: the 9.3 apex construction, the 9.5 `sin` collinearity route, the 9.1 identity and `A ≠ B` (§5.8). Failed or not kept: (a) 9.1 with the scaled base `B = sin (x + y) • (1, 0)` and `A ≠ B` by `fun h => by simpa [h8.ne'] using congrArg (· 0) h`: `Type mismatch: After simplification, term ... has type 0 = sin (x + y) but is expected to have type False`; fixed with `smul_ne_zero`, it checks at 845 body tokens, 24 more than the kept form. (b) `A ≠ B` by `simp [EuclideanSpace.ext_iff]`: `Unknown constant EuclideanSpace.ext_iff`; by `simp [h8.ne', funext_iff]`: `unsolved goals ⊢ ¬0 = r • !₂[1, 0]`. (c) The vector identity `ext i; fin_cases i <;> simp <;> field_simp <;> simp [Real.sin_add] <;> ring` checks but warns `Used tac1 <;> tac2 where (tac1; tac2) would suffice` (fails §5.5). (d) 9.4 by Stewart's theorem (`EuclideanGeometry.dist_sq_mul_dist_add_dist_sq_mul_dist C A B D h2.angle₁₂₃_eq_pi`) in place of the second right angle: `linarith failed to find a contradiction` on all 6 test instances of the 5 lanes, both with `dist_comm C A, dist_comm C B` as hints and with a `rw [dist_comm C A, dist_comm C B] at h6`; the second form is also one line longer than the kept proof. (e) An unoriented 9.2 converse: `exact?` finds no lemma for `line[ℝ, A, B].Parallel line[ℝ, C, D]` or `SameRay ℝ (A -ᵥ B) (D -ᵥ C)` from `Sbtw ℝ B C F`, `SSameSide` and equal angles (`exact? could not close the goal`). Equal unoriented angles fix a ray only up to reflection in the transversal, and only an orientation (or a basis) tells the two sides apart, so the oriented proof stays. (f) 9.5 `¬ Collinear` by `affineIndependent_iff_not_collinear_set` and `affineIndependent_iff_linearIndependent_vsub`: `unsolved goals ⊢ LinearIndependent ℝ ...`. (g) 9.5 distances by `norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two]`: `unsolved goals ⊢ ‖!₂[0, 20]‖ = 20`.
- **A `∀` reframing (evaluated, not applied).** The valid polarity could state a `∀` form whose hypotheses carry part of the claim and whose conclusion the rest, with the construction moved into `witness:` (0 training tokens). Kernel-checked prototypes (bodies incl. `import` and `open`): 9.1 `(A B C) (h1 : A ≠ B) (h2 : ∠ B A C = 46°) (h3 : ∠ A B C = 89°) : ∠ A C B = 45°` 147 tokens, its negation 159; 9.3 `(h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ B A C = 28°) : ∠ A B C = 76° ∧ ∠ A C B = 76°` 177, its negation 165 (whole records about 50 tokens more). 9.1 cannot use it: 17 of the 55 old reject draws have `∠A + ∠B ≥ 180°` (seed 47: 90°, 108°, 1°), where the hypotheses are unsatisfiable, so `witness:` fails and both labels are provable. 9.3 can: the apex angle is below 180° on every draw (97 of 97). But the `∀` form asserts "any isosceles triangle with this apex has these base angles", not "this triangle exists": the two agree only because the witness holds, which the kernel checks in lint, not in the record. That is a change to the statement kind of a P1 lane; it needs the maintainer's ruling.
- **Radian verdict siblings.** A verdict table holds one template per label, so the exemplars use degree draws only (§8 B-16). The 9.2 same-side converse proof was also checked on a radian instance (`2 * π / 3`, `π / 3`) in scratch Lean.
- **The 9.4 lanes.** `nlinarith` closes every recorded draw, but its success is a search; a draw with larger numbers (outside the fixed tables) might need other hints.
- **Learnability** is untested: the 9.4, 9.5 and 9.7 bodies are 300-480 tokens of tactic script, and the beside valid polarities up to 956 tokens (9.2 converse) and 867 (9.1).
- **Kernel time** per record is measured by the linter (L52); the sweep's per-file times were 2-3 s per instance beyond the import floor.
