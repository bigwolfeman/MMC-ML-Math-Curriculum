# GEOMETRY-VARIANTS-1: Euclidea-inspired geometry question families

Investigator: GEO, 2026-09-26. Branch `feature/new`. Status: design and
measurement. No generator, STYLE, script or family file was changed. Nothing
here is admissible data: every record below is a design exemplar for a sibling
stage that does not exist yet (STYLE.md §6.3).

The maintainer's request: more question variants for geometry, with Euclidea as the
source of ideas. The problem it answers: the band-9 verdict siblings repeat one
fixed construction lemma per lane (about 680 body tokens, the same text in
every "valid triangle" record), while short records where each line does work
(`rintro` and one `linarith` on the angle-sum theorem, 224 tokens) teach more
per token.

Scratch evidence (not in the repo): `/tmp/claude-1000/geo/` (`fam.py` holds
every template and instance, `gen/*.lean` the 30 checked files, `neg/*.lean`
the 17 controls, `div.py` the diversity samplers, `tokens.json` the rendered
records and counts, `final_pass.txt`, `neg_result.txt`).

## 0. Summary

1. **15 lanes in 12 families, all kernel-checked.** 30 instance files (2 per
   lane, both labels for the 2 verdict lanes) pass `lean_check.sh` on the 3070
   with `theorem t` and, for the 13 value lanes, the uniqueness theorem `u`
   (STYLE §5.4) in the same run. Exit 0, no warning, axioms only `propext`,
   `Classical.choice`, `Quot.sound`. Kernel wall time 3.4 to 6.7 s per file
   (import floor about 3.3 s).
2. **Controls fail as they must.** 17 control files (the value lane body at
   `hole + 1`, or the other verdict label's statement at the same instance) are
   all rejected by Lean.
3. **Short records.** Median record 217 SmolLM2 tokens (30 records) (question, phrase,
   body, guess, EOS). 12 of 15 lanes are under 310. Over 512: one lane (G8,
   Heron's problem, 570). The band-9 valid-polarity construction records are 907 to 1,017.
4. **The one pattern that makes them short.** Every value lane states the
   configuration as hypotheses and the value as the conclusion (a `∀` over
   configurations), so the record proof is one named theorem plus arithmetic.
   The witness that makes the statement non-vacuous goes in `u`, which is a
   lint artifact and costs no training tokens. Coordinate lanes state a closed
   fact, so they need no witness at all. No selected lane needs an `∃` over
   irrational points in the record body, which is what makes the band-9
   verdict siblings long.
5. **New facts for the curriculum.** Faithful tangency (`Sphere.IsTangentAt`,
   which the band-10 and 27.14 records only shadow with arithmetic), the
   perpendicular bisector as a Mathlib object, the circumcentre, the incircle
   tangent lengths, the parallelogram law, Apollonius's theorem, Heron's
   reflection argument and reflection in a line. These cover four items of the
   root CLAUDE.md geometry blind-spot list: incidence (perpendicular
   bisector, tangency), power of a point (faithful), cyclic configurations
   (circumcentre, Thales, chords) and a transformation (reflection).
6. **Euclidea has 15 packs and 148 levels**, not 24 packs. The catalog (§2)
   maps 43 level clusters to facts, Mathlib support and question templates.

## 1. Sources and method

### 1.1 Euclidea level list

A research subagent collected the level list. Only level names and one-line
paraphrases enter this file.

- https://huggingface.co/datasets/BlazeLlama/EuclideaGame (`data/EuclideaGame.csv`): per-level task text for packs Alpha to Kappa and Lambda 1-3 (105 levels).
- https://github.com/mirefek/py_euclidea: one directory per pack, `01_alpha` to `15_omicron`, with one file per level. This is the level-slot list for all 15 packs.
- https://github.com/MathsFans/Euclidea: an older solution set (13 packs, older pack boundaries), used as a cross-check.
- https://castux.github.io/dilcue/ (packs 1-5) and https://fsy-juruo.github.io/2020/07/19/Euclidea解法与证明/ (level counts per pack).
- euclidea.fandom.com wiki titles, read through search-engine snippets only: the wiki and euclidea.xyz did not load directly (HTTP 402, and a JavaScript-only page).

Limits of the list: about 6 of the 148 level names in Lambda, Nu and Omicron
are inferred from code identifiers, and the order inside packs Lambda to
Omicron follows the repository directory order, not the app.

### 1.2 Method

- Existing coverage: the registry was sampled with 60 seeds per generator for stages 9.8, 9.9, 10.1-10.13, 11.1-11.19 (not 11.2, 11.5), 21.5, 21.9, 21.10 and 64.4, and read with the band-9 and band-24-27 family files (§3).
- Lemma names: grep of the Mathlib checkout on the 3070 (`/mnt/bigdata/olympiad/lean/.lake/packages/mathlib`, the pinned Spec 02 environment).
- Lean: every file through `scripts/trace_design/lean_check.sh`, 2 at a time. A file holds the record body, then `u` (value lanes), exactly as `lint_records.py` would append it.
- Tokens: the SmolLM2-135M tokenizer built by `sample_stage.build_tokenizer`, on the full record `<Q>\n<|tool|>lean\n<B>\n<|/tool|>\n<|A|><G><|/A|><|endoftext|>`. The phrase and its position come from the STYLE §2.1 bank at seed 1 (instance 1) and seed 2 (instance 2).
- Diversity: a sketch sampler per lane (`div.py`), seeds 1-400, counts distinct instances, distinct answers and the modal answer share. The samplers are proposals for the sibling generators, not generator code.

## 2. Catalog: Euclidea level clusters

"Selected" names the family in §4. "Candidate" means the fact and a question
exist but no Lean was run. Level numbers are pack.level in the current app.

| # | Euclidea levels | fact | Mathlib support | checkable question (answer type) | status |
|---|---|---|---|---|---|
| 1 | 1.1 Equilateral Triangle, 1.2 and 4.2 Angle of 60°, 10.5 Rotation 60° | law of cosines at 60° | `EuclideanGeometry.law_cos`, `Real.cos_pi_div_three` | ∠BAC = 60°, AB, AC: find BC (int, Eisenstein triples) | selected G5 |
| 2 | 1.3 Perpendicular Bisector, 1.4 Midpoint, 5.4 and 5.5 Line Equidistant from Two Points | perpendicular bisector = locus PA = PB | `AffineSubspace.perpBisector`, `mem_perpBisector_iff_dist_eq` | point on the x-axis with PA = PB (rational); is P on the bisector (label) | selected G6, G6v |
| 3 | 1.7 Circle Center, 3.3 Intersection of Perpendicular Bisectors, 7.6 Circumscribed Circle | circumcentre = meet of two bisectors | `dist`, `EuclideanSpace.dist_eq` | centre of the circle through 3 lattice points (tuple); its radius (int or k√m) | selected G7, G7r |
| 4 | 1.8 Inscribed Square, 4.4 Equilateral Triangle in Circle, 5.12 Regular Hexagon, 8.4 Regular Octagon, 11.8 Regular Pentagon | side of an inscribed regular n-gon = 2R sin(180°/n) | `law_cos` at the centre with cos 60°, 90°, 120° | regular n-gon in a circle of radius R: side (R, R√2, R√3) | catalogued: the answer is R times a lane constant, a thin formula |
| 5 | 1.5 Circle in Square, 2.11 Circle in Rhombus, 5.9 Circumscribed Square | inradius = distance from centre to side; rhombus r = d₁d₂/(4a) | `IsTangentAt`, `parallelogram_law_with_norm`, `Orientation.areaForm` | rhombus with diagonals d₁, d₂: inradius (rational) | candidate; its first step is G4r |
| 6 | 1.6 Rhombus in Rectangle | the rhombus side on the diagonal's perpendicular bisector: s = (a² + b²)/(2a) | `mem_perpBisector_iff_dist_eq`, Pythagoras | rectangle a × b: side of the rhombus sharing its diagonal (rational) | candidate |
| 7 | 2.1 Angle Bisector, 2.2 Intersection of Angle Bisectors, 7.7 Inscribed Circle, 12.4 Triangle by Tangent Points, 14.3 | equal tangent lengths: AF = s − a | `Sphere.IsTangentAt.dist_eq_of_mem_of_mem`, `Wbtw.dist_add_dist`; `Affine.Simplex.incenter`, `inradius`, `isTangentAt_insphere_touchpoint` exist | incircle touch points, sides: find AF (int) | selected G10 |
| 8 | 2.3, 3.7, 4.8, 7.3, 11.4 angles of 30°, 45°, 15°, 75°, 54° | special angle values | `Real.cos_pi_div_*` | special-triangle sides | not selected: 9.7 and 10.11 cover it |
| 9 | 2.4 Double Angle | central angle = 2 × inscribed angle | `EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle` (oriented) | central angle from inscribed angle | not selected: overlaps 10.1 |
| 10 | 2.5 Cut Rectangle, 4.5 Cut Two Rectangles | a line through the centre halves a centrally symmetric figure | `Orientation.areaForm` | line through P and the centre: its slope (rational) | candidate, mostly arithmetic |
| 11 | 2.6 Drop a Perpendicular, 2.7 Erect a Perpendicular, 9.4 | right angle ⇔ zero inner product; foot of the perpendicular | `InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two` | is ∠ACB right (label); foot of the perpendicular (tuple) | selected G12; foot is a candidate |
| 12 | 2.9 Tangent to Circle at Point, 10.1 Tangent of Circle, 15.5 | tangent ⟂ radius; PT² = power of P | `Sphere.IsTangentAt`, `IsTangentAt.power_eq_dist_sq`, `isTangentAt_iff_dist_sq_eq_power` | r, OP: find PT (int) | selected G1 |
| 13 | 2.10 Circle Tangent to Line, 3.5 Circle through Point Tangent to Line, 5.11 Circle Tangent to Square Side | tangency to a line; r = 5a/8 for 5.11 | `Sphere.IsTangentAt` with a line | square of side a, circle through two corners tangent to the opposite side: radius (rational) | candidate |
| 14 | 3.1 Chord Midpoint | the centre-to-midpoint segment is perpendicular to the chord | Apollonius (`dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq`) | r, OM: find AB (int) | selected G2 |
| 15 | 3.2 Triangle by Angle and Orthocenter, 6.10 Nine Point Circle | orthocentre; nine-point radius R/2 | `Affine.Simplex.orthocenter` (not checked) | orthocentre of a lattice triangle (tuple) | candidate; 21.9 has nine-point radius as a number |
| 16 | 3.6 Midpoints of Trapezoid Bases, 3.9 Center of Quadrilateral, 6.12 Parallelogram by Three Midpoints | Varignon, midpoint arithmetic | `midpoint` | centre of a quadrilateral (tuple) | not selected: arithmetic only |
| 17 | 4.1 Double Segment, 6.3 Copy Segment, 6.7 Translate Segment | vector addition | | | not selected: trivial |
| 18 | 4.6 Square Root of 2, 4.7 Square Root of 3 | Pythagoras chains | | | not selected: 9.7 covers |
| 19 | 4.9 and 4.10 Square by Opposite / Adjacent Midpoints | side from the midpoint distance (s, or s√2) | Pythagoras | midpoints M, N: side of the square (int or k√2) | candidate |
| 20 | 5.1 Parallel Line, 5.7 Shift Angle | corresponding angles | | | not selected: 9.2 covers |
| 21 | 5.3 Parallelogram by Three Vertices, 6.9 Parallelogram | parallelogram law | `parallelogram_law_with_norm` | two sides and a diagonal: other diagonal (k√m); rhombus side from diagonals | selected G4, G4r |
| 22 | 5.8 Line Equidistant from Two Lines, 7.4 Line Equidistant from Three Points | midline of two parallels | | distance of the midline (rational) | candidate, low value |
| 23 | 6.1 Point Reflection, 6.2 Reflection, 13.8 Line Reflection | the mirror line is the perpendicular bisector of PP′ | `mem_perpBisector_iff_dist_eq` | image of P in the line AB (tuple) | selected G9 |
| 24 | 6.8 Triangle by Three Sides | triangle inequality | | can a, b, c form a triangle (label) | not selected: 9.8 `validate_sides` covers |
| 25 | 7.1 Sum of Areas of Squares | Pythagoras | | | not selected: 9.4 covers |
| 26 | 7.2 Annulus | radius halving the disk area: R/√2 | `EuclideanSpace.volume_ball` (not checked) | R: radius of the halving circle (k√2 or fraction) | candidate; Lean needs measure theory |
| 27 | 7.5 Heron's Problem, 9.1 and 9.7 Minimum Perimeter | reflection gives the shortest path | `IsLeast`, `dist_triangle` | least PX + XQ with X on the x-axis (int) | selected G8 |
| 28 | 7.8 Circle Tangent to Three Lines, 7.11 Excircle, 8.1 Perimeter Bisector, 8.5 Triangle Cleaver | excircle tangent lengths: from A the tangent length is s; the perimeter bisector from A ends at BD = s − c | `Affine.Simplex.exsphere`, `ExcenterExists.isTangentAt_touchpoint` | perimeter bisector from A meets BC at D: BD (int) | candidate; the G10 extension |
| 29 | 7.9 Segment by Midpoint, 7.10 Angle Isosceles | point reflection in the midpoint | | | candidate, low value |
| 30 | 8.6 Torricelli Point | 120° point minimizes the distance sum | | | not selected: no short proof |
| 31 | 9.2 Third Proportional, 11.1 Fourth Proportional, 11.2 Geometric Mean | intercept theorem, altitude on the hypotenuse | | | not selected: 9.4, 9.5 cover |
| 32 | 9.3 and 9.8 Harmonic Mean of Trapezoid Bases, 11.7 Geometric Mean of Trapezoid Bases | the segment through the diagonal intersection has length 2ab/(a + b) | similar triangles | trapezoid bases a, b: length of that segment (rational) | candidate, new fact |
| 33 | 10.2 Outer Tangent, 10.3 Inner Tangent | common tangent length √(d² − (r₁ ∓ r₂)²) | two `IsTangentAt` on one line | d, r₁, r₂: common tangent length (int) | candidate; proof longer than G1 |
| 34 | 10.4 Rotation 90°, 10.12 Center of Rotation | rotation about a centre that is not the origin | `Orientation.rotation` | image of P under 90° about C (tuple) | candidate; 11.6 covers the origin only |
| 35 | 10.6 and 10.7 Segment Trisection | section point | | | not selected: 11.5 covers |
| 36 | 10.8 Chord Trisection, 10.10 Secant Bisection | power of a point | `mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi` | chords through P: missing segment (int) | selected G11 (faithful sibling of 10.4) |
| 37 | 10.9 and 10.11 Three Circles | mutually tangent circles on centres A, B, C: r_A = s − a | `dist` | centre distances: radius at A (int) | candidate; same arithmetic as G10 |
| 38 | 11.3 Golden Section | x² + ax − a² = 0 | | a: the longer part (expr) | candidate |
| 39 | 11.6 Circle in Angle, 13.1, 13.6, 14.2, 14.5 Arbelos, 15.9, 15.11 | Apollonius tangency problems | | | not selected: no short proof |
| 40 | 12.1 to 12.3 Triangle by Midpoints / Altitude Base Points / Centroid | medial triangle scaling | | | not selected: 9.5 midline covers |
| 41 | 12.8 and 12.9 Hypotenuse and Altitude / Leg | right-triangle metric relations | | | not selected: 9.4 covers |
| 42 | 13.4 Square in Triangle, 14.1 Rhombus in Triangle | square side ah/(a + h); rhombus side bc/(b + c) | intercept theorem | base a, height h: side of the inscribed square (rational) | candidate, new fact |
| 43 | 15.1 to 15.8 (compass only or straightedge only) | a tool restriction, not a value | | | not applicable |

## 3. Overlap with existing stages

Sampled lanes (60 seeds per generator, §1.2) and the family files. A family is
kept when its fact or its Lean statement is new, and its overlap is named here.

| family | nearest existing lanes | what is new |
|---|---|---|
| G1 tangent length | 10.5 `tangent_from_secant` (PT from a secant), 10.6 (equal tangents, a copy lane), 27.14 (tangency as a discriminant sign, an arithmetic shadow) | PT from r and OP; tangency stated with `Sphere.IsTangentAt`, not arithmetic |
| G2 chord midpoint | 10.13 `chord_length` (from r and the central angle) | chord from the centre distance; Apollonius |
| G3 Thales | 10.1 `diameter_right_angle` (constant answer 90°) | a length answer that varies; Apollonius at C |
| G4, G4r parallelogram law | 11.9 Stewart median (isosceles only) | the parallelogram law, radical answers |
| G5 60° law of cosines | 10.11 `law_cosines_radian` (asks c², radians, `a = b` in the sample) | degrees, the side itself, a synthetic statement with `law_cos` |
| G6, G6v perpendicular bisector | 11.17 `midpoint`, `distance`; 27.2 `on_line` (an arithmetic shadow) | the locus as a Mathlib object |
| G7, G7r circumcentre | 21.9 (circumradius as a given number) | the centre and radius computed from 3 points |
| G8 Heron's problem | none found | reflection plus the triangle inequality, an `IsLeast` value |
| G9 reflection | 11.6 (reflections in the axes and y = x only) | any line through two lattice points |
| G10 incircle | 10.6 `equal_tangents` (a one-step copy), 21.10 `inradius_area` | three equal-tangent facts combined, s − a |
| G11 chords | 10.4 (the same question), 27.8 (an arithmetic shadow `20 * 4 = 80 ∧ 8 * 10 = 80`) | no new question: the faithful Lean statement for the 10.4 shape |
| G12 right angle | 11.19 `dot_perpendicular`, 27.3 `perpendicular` (dot product shadow) | the angle ∠ACB as the statement; Thales framing in the question |

No family duplicates an existing lane's question and answer. G11 duplicates
10.4's question on purpose: it is the faithful tool record that 10.4 and 27.8
lack.

## 4. Selected families

### 4.1 Table

Tokens: the full record (question, phrase, body, guess, EOS), instance 1 and
instance 2. Instances: distinct instances and distinct answers in seeds 1-400
under the `div.py` sampler; modal share is the most common answer's share.
Lean: t and u (value lanes) or both labels (verdict lanes), 2 instances.

| id | fact | question (short) | answer type | Lean statement (short) | record tokens | Lean result | instances / answers / modal (400 seeds) | placement |
|---|---|---|---|---|---:|---|---|---|
| G1 | tangent ⟂ radius, PT² = power | r, OP: find PT | int | `s.IsTangentAt T line[ℝ, P, T] → dist P T = v` | 216, 218 | 2/2 t+u pass | 102 / 51 / 5% | new 10.x beside 10.5 |
| G2 | chord bisected by the perpendicular from the centre | r, OM: find AB | int | `dist O A = r → dist O B = r → dist O (midpoint ℝ A B) = d → dist A B = v` | 205, 205 | 2/2 pass | 102 / 51 / 5% | new 10.x beside 10.13 |
| G3 | Thales | diameter AB, CA: find CB | int | `dist C (midpoint ℝ A B) = dist A B / 2 → … → dist C B = v` | 204, 208 | 2/2 pass | 102 / 51 / 5% | new 10.x beside 10.1 |
| G4 | parallelogram law | AB, BC, AC: find BD | k√m | `B -ᵥ A = C -ᵥ D → … → dist B D = v` | 346, 346 | 2/2 pass | 353 / 213 / 1% | new 11.x beside 11.9 |
| G4r | rhombus diagonals | AC, BD: find AB | k√m | as G4 with `dist A B = dist B C` | 303, 309 | 2/2 pass | 183 / 93 / 4% | same substage as G4 |
| G5 | law of cosines at 60° | ∠A = 60°, AB, AC: find BC | int | `∠ B A C = 60 * π / 180 → … → dist B C = v` | 218, 222 | 2/2 pass | 106 / 26 / 6% | new 9.x beside 9.7 |
| G6 | perpendicular bisector locus | A, B: x with (x, 0) equidistant | rational | `!₂[v, 0] ∈ AffineSubspace.perpBisector A B` | 182, 175 | 2/2 pass | 399 / 277 / 2% | new 11.x beside 11.4 |
| G6v | same, verdict | A, B, P: on the bisector? | label | `P ∈ perpBisector A B` / `P ∉ …` | 177, 178 | both labels pass | 400 / 2 / 54% | same substage as G6 |
| G7 | circumcentre | 3 lattice points: centre | tuple | `dist O A = dist O B ∧ dist O B = dist O C` at O = hole | 204, 206 | 2/2 pass | 400 / 115 / 2% | new 11.x |
| G7r | circumradius | 3 lattice points: radius | int or k√m | `∃ O, dist O A = v ∧ dist O B = v ∧ dist O C = v` | 194, 196 | 2/2 pass | 400 / 15 / 9% | same substage as G7 |
| G8 | Heron's reflection | P, Q: least PX + XQ, X on the x-axis | int | `IsLeast {v | ∃ x, v = dist P (x, 0) + dist (x, 0) Q} m` | 569, 572 | 2/2 pass | 375 / 15 / 13% | new 11.x or band 13 |
| G9 | reflection in a line | P, A, B: image of P | tuple | `A ∈ perpBisector P P′ ∧ B ∈ perpBisector P P′ ∧ P′ ≠ P` | 303, 305 | 2/2 pass | 400 / 379 / 1% | new 11.x beside 11.6 |
| G10 | equal tangents, s − a | incircle, 3 sides: find AF | int | three `s.IsTangentAt`, three `Wbtw`, sides → `dist A F = v` | 487, 487 | 2/2 pass | 238 / 28 / 8% | new 10.x beside 10.6 |
| G11 | intersecting chords | PA, PB, PC: find PD | int | `Cospherical {A, B, C, D} → ∠ A P B = π → ∠ C P D = π → … → dist D P = v` | 227, 227 | 2/2 pass | 351 / 99 / 4% | faithful sibling of 10.4 |
| G12 | right angle ⇔ zero inner product | A, B, C: is ∠ACB right? | label | `∠ A C B = π / 2` / `≠` | 176, 181 | both labels pass | 400 / 2 / 53% | new 10.x beside 10.1 |

Every value lane has more than 50 distinct instances over seeds 1-400. G7r
(15 answers) and G8 (15 answers) have narrow answer sets under the sketch
samplers; widening the radius list (G7r) and the triple pool to c ≤ 100 (G8)
fixes that. No lane puts its answer in the question by construction. The
"leak" column of `div.py` found coincidences only (an answer equal to a given
number on 2 to 33 of 400 draws: G4 2, G6 15, G7r 18, G8 13, G10 33, G11 4);
each needs a `degenerate:` predicate (STYLE §6.4) that compares the
answer with each given number, or a sampler that redraws such instances.

### 4.2 Contract check (root CLAUDE.md, the pretraining contract)

- **The question fixes the trace shape.** Each lane has one question template and one proof text. The Lean statement is a function of the template and the numbers.
- **The answer is not in the question.** Checked by construction and by the coincidence count above.
- **Hidden choices.** Three were found and removed in design: (a) G5 at 120° needs a different rewrite (`Real.cos_pi_sub`), so a mixed 60°/120° lane would have two proof texts under one template; G5 is 60° only, and a 120° lane needs its own wording. (b) G5 "find AC from AB, BC and the angle" has two roots (AB = 8, BC = 7 gives AC = 3 or 5), so only "find the side opposite the angle" is a lane. (c) G9's `u` separates P from P′ by their x-coordinates; the sampler rejects lines where P and P′ share x (a horizontal mirror line). A generator that keeps them needs a second `u` text keyed on y.
- **Verdict lanes** (G6v, G12) draw both labels under one template (54% and 53% modal share), so the label is a computed property, not a copy (STYLE §5.3, L53).

## 5. Rank by value per token

Value: 3 = a fact or technique no stage teaches, 2 = a new question shape for a
taught fact, 1 = a faithfulness fix only. Score = value × 1000 / median record
tokens.

| rank | family | value | median tokens | score | reason |
|---:|---|---:|---:|---:|---|
| 1 | G1 tangent length | 3 | 217 | 13.8 | first faithful tangency; one lemma |
| 2 | G2 chord midpoint | 3 | 205 | 14.6 | Apollonius, new question |
| 3 | G3 Thales | 3 | 206 | 14.6 | varying answer where 10.1 is constant |
| 4 | G7 / G7r circumcentre | 3 | 200 | 15.0 | new object; short closed statement |
| 5 | G6 / G6v perpendicular bisector | 3 | 178 | 16.9 | the locus as a Mathlib object; cheapest records |
| 6 | G9 reflection | 3 | 304 | 9.9 | the Euclidea two-circle construction as the statement |
| 7 | G10 incircle | 3 | 487 | 6.2 | three facts, each line does work |
| 8 | G4 / G4r parallelogram law | 3 | 328 | 9.1 | new theorem, radical answers |
| 9 | G8 Heron's problem | 3 | 570 | 5.3 | new technique (reflection); the only lane over 512 |
| 10 | G5 60° law of cosines | 2 | 220 | 9.1 | partial overlap with 10.11 |
| 11 | G12 right angle | 2 | 178 | 11.2 | overlaps 11.19 and 27.3 computation |
| 12 | G11 chords | 1 | 227 | 4.4 | fixes 10.4's missing faithful record |

The score ranks G6 first, but the ranks above put the circle facts first: they
fill the tangency and power-of-a-point blind spots, which the cheap coordinate
lanes do not. Recommended build order: G1, G2, G3, G10, G7, G6, G9, G4, G8, G5,
G12, G11.

## 6. What failed (and what fixed it)

Every failure was fixed and re-run; nothing below is open except where marked.

| file | error | cause | fix |
|---|---|---|---|
| G6 value and verdict, first draft | `unsolved goals ⊢ False` | my instances were wrong (PA² = 40, PB² = 32; 19/8 not 7/2). Lean caught arithmetic I did by hand | recomputed instances |
| coordinate `dist` lanes | `√(dist 3 1 ^ 2 + …)` left unsolved | `norm_num` needs `Real.dist_eq`, `sq_abs` for the coordinate distances, as 27.5 does | simp set `EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs` |
| G7r record | `√(…) = 5` unsolved | no `√` evaluation | `Real.sqrt_eq_iff_mul_self_eq_of_pos` |
| G4 record | `rewrite` failed | `h1` rewrote inside the parallelogram law | work in the vector space (`vsub_eq_sub`), `show C - B - (B - A) = -(B - D)` |
| G12 `≠` label | `rewrite` failed | `≠` hides the equation | `rw [EuclideanGeometry.angle, Ne, ← …]` |
| G10 record | `linarith failed` | distance argument order | add `dist_comm D C`, `dist_comm E A`, `dist_comm F B` |
| G1 `u` | `(deterministic) timeout at whnf` | unifying an anonymous `Sphere` with `dist P s.center` | name the witness `EuclideanGeometry.Sphere.mk` and pass it explicitly |
| G5 `u` | `rewrite` failed on `?a - 0` | witness vertex written `!₂[0, 0]`, not `0` | vertex `0`; `field_simp` for the cosine ratio |
| G4r `u` | `VSub … (Fin 2 → ℕ)` | a literal point without a type ascription | ascribe both sides |
| G7r `u` | `failed to prove positivity` | simp normal form `O 1 + 3` did not match `O 1 - -3` | square first: `rw [← h1, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]` then `simp` |
| G9 `u`, instance 2 | `linarith failed` | `simp` turned `√25` into `5`, so `Real.sqrt_inj` did not fire; the quadratic needed the linear relation first | square both hypotheses, derive `(v1 - x_P)(x_B - x_A) + (v2 - y_P)(y_B - y_A) = 0`, then the quadratic |
| G10 `u` | warning "this tactic is never executed" | `simp … <;> norm_num` after simp closed the goal | one `norm_num [...]` |
| G10 `u` instance 2 | `HDiv (Sphere …) ℕ` | the radius `7 / 2` in argument position without parentheses | `#(8)` slot (STYLE §5.2) |

Open: G8 is 570 tokens. Its two `√` evaluations and the repeated point
ascriptions cost about 200 tokens; a shorter faithful form was not found in
this pass (STYLE §9: over 512 is a warning with a reason, not a failure).

## 7. Per-family templates and results

`#k` is the k-th question number or a proof constant from the DSL trace (the
witness `x`, the `√` values of G8, the radicand of G4, the incircle data of
G10), `?k` the k-th hole; `#(k)` is parenthesized when the value is negative or
a fraction. In G4 the slot `#4` is unused (listed as `0`). "wrong-value /
other-label control": the record body at hole + 1 (value lanes) or the other
label's statement at the same instance (verdict lanes), which Lean must reject.

### G1. tangent length from an external point

- Euclidea source: Kappa 10.1 Tangent of Circle; Beta 2.9 Tangent at Point.
- Fact: tangent ⟂ radius, so PT² = OP² − r² (the power of P).
- Mathlib: `EuclideanGeometry.Sphere.IsTangentAt`, `IsTangentAt.power_eq_dist_sq`, `Sphere.power`.
- Answer type: int.
- Question template: `From a point $P$ outside a circle with centre $O$ and radius $#1$, $OP=#2$. The tangent from $P$ touches the circle at $T$. Find $PT$.`
- Open line: `(none)`

Record body template (`#k` question slot or proof constant, `?k` hole):

```lean
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T : EuclideanSpace ℝ (Fin 2)) (h1 : s.radius = #1) (h2 : dist P s.center = #2) (h3 : s.IsTangentAt T line[ℝ, P, T]) : dist P T = ?1 := by
  have h4 := h3.power_eq_dist_sq
  rw [EuclideanGeometry.Sphere.power, h1, h2] at h4
  nlinarith [dist_nonneg (x := P) (y := T)]
```

Uniqueness theorem `u` template:

```lean
theorem u : ∀ v1 : ℝ, (∀ (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T : EuclideanSpace ℝ (Fin 2)), s.radius = #1 → dist P s.center = #2 → s.IsTangentAt T line[ℝ, P, T] → dist P T = v1) → v1 = ?1 := by
  intro v1 h
  have h1 : dist (!₂[?1, 0] : EuclideanSpace ℝ (Fin 2)) (EuclideanGeometry.Sphere.mk (!₂[0, #1] : EuclideanSpace ℝ (Fin 2)) #1).center = #2 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have h2 : (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) ∈ EuclideanGeometry.Sphere.mk (!₂[0, #1] : EuclideanSpace ℝ (Fin 2)) #1 := by
    rw [EuclideanGeometry.mem_sphere]
    norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h3 : (EuclideanGeometry.Sphere.mk (!₂[0, #1] : EuclideanSpace ℝ (Fin 2)) #1).IsTangentAt !₂[0, 0] line[ℝ, !₂[?1, 0], !₂[0, 0]] := by
    rw [EuclideanGeometry.Sphere.isTangentAt_iff_dist_sq_eq_power h2, EuclideanGeometry.Sphere.power]
    norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  exact (h (EuclideanGeometry.Sphere.mk !₂[0, #1] #1) !₂[?1, 0] !₂[0, 0] rfl h1 h3).symm.trans (t (EuclideanGeometry.Sphere.mk !₂[0, #1] #1) !₂[?1, 0] !₂[0, 0] rfl h1 h3)
```

| instance | slots | answer | Lean (t + u) | wrong-value / other-label control | record tokens | body tokens |
|---|---|---|---|---|---:|---:|
| 1 | `5, 13` | `12` | PASS | rejected | 216 | 156 |
| 2 | `20, 29` | `21` | PASS | not run | 218 | 157 |

### G2. chord from its distance to the centre

- Euclidea source: Gamma 3.1 Chord Midpoint; Alpha 1.7 Circle Center.
- Fact: the centre-to-midpoint segment is perpendicular to the chord; AB = 2√(r² − OM²).
- Mathlib: `EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq` (Apollonius).
- Answer type: int.
- Question template: `Chord $AB$ of a circle with centre $O$ and radius $#1$ has midpoint $M$, and $OM=#2$. Find $AB$.`
- Open line: `(none)`

Record body template (`#k` question slot or proof constant, `?k` hole):

```lean
theorem t (O A B : EuclideanSpace ℝ (Fin 2)) (h1 : dist O A = #1) (h2 : dist O B = #1) (h3 : dist O (midpoint ℝ A B) = #2) : dist A B = ?1 := by
  have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq O A B
  rw [h1, h2, h3] at h4
  nlinarith [dist_nonneg (x := A) (y := B)]
```

Uniqueness theorem `u` template:

```lean
theorem u : ∀ v1 : ℝ, (∀ O A B : EuclideanSpace ℝ (Fin 2), dist O A = #1 → dist O B = #1 → dist O (midpoint ℝ A B) = #2 → dist A B = v1) → v1 = ?1 := by
  intro v1 h
  have h1 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[-?1 / 2, #2] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have h2 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[?1 / 2, #2] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have h3 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) (midpoint ℝ !₂[-?1 / 2, #2] !₂[?1 / 2, #2]) = #2 := by norm_num [midpoint_eq_smul_add, EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  exact (h _ _ _ h1 h2 h3).symm.trans (t _ _ _ h1 h2 h3)
```

| instance | slots | answer | Lean (t + u) | wrong-value / other-label control | record tokens | body tokens |
|---|---|---|---|---|---:|---:|
| 1 | `13, 5` | `24` | PASS | rejected | 205 | 152 |
| 2 | `25, 7` | `48` | PASS | not run | 205 | 152 |

### G3. Thales: complete a triangle on a diameter

- Euclidea source: Alpha 1.8 Inscribed Square; Thales construction of right angles.
- Fact: angle in a semicircle is right, so CA² + CB² = AB².
- Mathlib: Apollonius at C with the centre as midpoint of AB.
- Answer type: int.
- Question template: `$AB=#1$ is a diameter of a circle, and $C$ is a point of the circle with $CA=#2$. Find $CB$.`
- Open line: `(none)`

Record body template (`#k` question slot or proof constant, `?k` hole):

```lean
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = #1) (h2 : dist C (midpoint ℝ A B) = dist A B / 2) (h3 : dist C A = #2) : dist C B = ?1 := by
  have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq C A B
  rw [h2, h1, h3] at h4
  nlinarith [dist_nonneg (x := C) (y := B)]
```

Uniqueness theorem `u` template:

```lean
theorem u : ∀ v1 : ℝ, (∀ A B C : EuclideanSpace ℝ (Fin 2), dist A B = #1 → dist C (midpoint ℝ A B) = dist A B / 2 → dist C A = #2 → dist C B = v1) → v1 = ?1 := by
  intro v1 h
  have h1 : dist (!₂[-#1 / 2, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#1 / 2, 0] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h2 : dist (!₂[#2 ^ 2 / #1 - #1 / 2, #2 * ?1 / #1] : EuclideanSpace ℝ (Fin 2)) (midpoint ℝ !₂[-#1 / 2, 0] !₂[#1 / 2, 0]) = dist (!₂[-#1 / 2, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#1 / 2, 0] / 2 := by norm_num [midpoint_eq_smul_add, EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have h3 : dist (!₂[#2 ^ 2 / #1 - #1 / 2, #2 * ?1 / #1] : EuclideanSpace ℝ (Fin 2)) !₂[-#1 / 2, 0] = #2 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  exact (h _ _ _ h1 h2 h3).symm.trans (t _ _ _ h1 h2 h3)
```

| instance | slots | answer | Lean (t + u) | wrong-value / other-label control | record tokens | body tokens |
|---|---|---|---|---|---:|---:|
| 1 | `10, 6` | `8` | PASS | rejected | 204 | 154 |
| 2 | `26, 10` | `24` | PASS | not run | 208 | 156 |

### G4. parallelogram law: the other diagonal

- Euclidea source: Epsilon 5.3 Parallelogram by Three Vertices; Zeta 6.9 Parallelogram.
- Fact: parallelogram law AC² + BD² = 2(AB² + BC²).
- Mathlib: `parallelogram_law_with_norm`.
- Answer type: expr (k√m).
- Question template: `Parallelogram $ABCD$ has $AB=#1$, $BC=#2$ and diagonal $AC=#3$. Find diagonal $BD$.`
- Open line: `(none)`

Record body template (`#k` question slot or proof constant, `?k` hole):

```lean
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : B -ᵥ A = C -ᵥ D) (h2 : dist A B = #1) (h3 : dist B C = #2) (h4 : dist A C = #3) : dist B D = ?1 := by
  rw [vsub_eq_sub, vsub_eq_sub] at h1
  have h5 := parallelogram_law_with_norm ℝ (C - B) (B - A)
  rw [sub_add_sub_cancel, show C - B - (B - A) = -(B - D) by rw [h1]; abel, norm_neg, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, dist_comm C B, dist_comm B A, dist_comm C A, h2, h3, h4] at h5
  nlinarith [dist_nonneg (x := B) (y := D), Real.sq_sqrt (show (0 : ℝ) ≤ #5 by norm_num), Real.sqrt_nonneg #5]
```

Uniqueness theorem `u` template:

```lean
theorem u : ∀ v1 : ℝ, (∀ A B C D : EuclideanSpace ℝ (Fin 2), B -ᵥ A = C -ᵥ D → dist A B = #1 → dist B C = #2 → dist A C = #3 → dist B D = v1) → v1 = ?1 := by
  intro v1 h
  have h0 : (0 : ℝ) ≤ #2 ^ 2 - ((#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1)) ^ 2 := by norm_num
  have h1 : (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) -ᵥ !₂[#1, 0] = !₂[(#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1), √(#2 ^ 2 - ((#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1)) ^ 2)] -ᵥ !₂[(#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1) + #1, √(#2 ^ 2 - ((#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1)) ^ 2)] := by
    ext i; fin_cases i <;> simp
  have h2 : dist (!₂[#1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 0] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h3 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[(#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1), √(#2 ^ 2 - ((#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1)) ^ 2)] = #2 := by
    norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sq_sqrt h0, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have h4 : dist (!₂[#1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[(#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1), √(#2 ^ 2 - ((#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1)) ^ 2)] = #3 := by
    norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sq_sqrt h0, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  exact (h _ _ _ _ h1 h2 h3 h4).symm.trans (t _ _ _ _ h1 h2 h3 h4)
```

| instance | slots | answer | Lean (t + u) | wrong-value / other-label control | record tokens | body tokens |
|---|---|---|---|---|---:|---:|
| 1 | `5, 7, 8, 0, 21` | `2√21` | PASS | rejected | 346 | 294 |
| 2 | `3, 5, 4, 0, 13` | `2√13` | PASS | not run | 346 | 294 |

### G4r. rhombus side from its diagonals

- Euclidea source: Beta 2.11 Circle in Rhombus; Alpha 1.6 Rhombus in Rectangle.
- Fact: rhombus: AC² + BD² = 4·AB².
- Mathlib: `parallelogram_law_with_norm`.
- Answer type: expr (k√m).
- Question template: `Rhombus $ABCD$ has diagonals $AC=#1$ and $BD=#2$. Find the side $AB$.`
- Open line: `(none)`

Record body template (`#k` question slot or proof constant, `?k` hole):

```lean
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : B -ᵥ A = C -ᵥ D) (h2 : dist A B = dist B C) (h3 : dist A C = #1) (h4 : dist B D = #2) : dist A B = ?1 := by
  rw [vsub_eq_sub, vsub_eq_sub] at h1
  have h5 := parallelogram_law_with_norm ℝ (C - B) (B - A)
  rw [sub_add_sub_cancel, show C - B - (B - A) = -(B - D) by rw [h1]; abel, norm_neg, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, dist_comm C B, dist_comm B A, dist_comm C A, ← h2, h3, h4] at h5
  nlinarith [dist_nonneg (x := A) (y := B)]
```

Uniqueness theorem `u` template:

```lean
theorem u : ∀ v1 : ℝ, (∀ A B C D : EuclideanSpace ℝ (Fin 2), B -ᵥ A = C -ᵥ D → dist A B = dist B C → dist A C = #1 → dist B D = #2 → dist A B = v1) → v1 = ?1 := by
  intro v1 h
  have h1 : (!₂[0, -#2 / 2] : EuclideanSpace ℝ (Fin 2)) -ᵥ !₂[-#1 / 2, 0] = (!₂[#1 / 2, 0] : EuclideanSpace ℝ (Fin 2)) -ᵥ !₂[0, #2 / 2] := by
    ext i; fin_cases i <;> norm_num
  have h2 : dist (!₂[-#1 / 2, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, -#2 / 2] = dist (!₂[0, -#2 / 2] : EuclideanSpace ℝ (Fin 2)) !₂[#1 / 2, 0] := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h3 : dist (!₂[-#1 / 2, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#1 / 2, 0] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h4 : dist (!₂[0, -#2 / 2] : EuclideanSpace ℝ (Fin 2)) !₂[0, #2 / 2] = #2 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  exact (h _ _ _ _ h1 h2 h3 h4).symm.trans (t _ _ _ _ h1 h2 h3 h4)
```

| instance | slots | answer | Lean (t + u) | wrong-value / other-label control | record tokens | body tokens |
|---|---|---|---|---|---:|---:|
| 1 | `6, 8` | `5` | PASS | rejected | 303 | 259 |
| 2 | `10, 24` | `13` | PASS | not run | 309 | 262 |

### G5. 60° law of cosines (third side)

- Euclidea source: Alpha 1.1 Equilateral Triangle; Alpha 1.2 / Delta 4.2 Angle of 60°; Kappa 10.5 Rotation 60°.
- Fact: law of cosines at 60°: BC² = AB² + AC² − AB·AC.
- Mathlib: `EuclideanGeometry.law_cos`, `Real.cos_pi_div_three`.
- Answer type: int.
- Question template: `In $△ABC$, $∠BAC=60°$, $AB=#1$ and $AC=#2$. Find $BC$.`
- Open line: `open EuclideanGeometry Real`

Record body template (`#k` question slot or proof constant, `?k` hole):

```lean
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 60 * π / 180) (h2 : dist A B = #1) (h3 : dist A C = #2) : dist B C = ?1 := by
  have h4 := EuclideanGeometry.law_cos B A C
  rw [h1, show 60 * π / 180 = π / 3 by ring, Real.cos_pi_div_three, dist_comm B A, dist_comm C A, h2, h3] at h4
  nlinarith [dist_nonneg (x := B) (y := C)]
```

Uniqueness theorem `u` template:

```lean
theorem u : ∀ v1 : ℝ, (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = 60 * π / 180 → dist A B = #1 → dist A C = #2 → dist B C = v1) → v1 = ?1 := by
  intro v1 h
  have h1 : ∠ (!₂[#1, 0] : EuclideanSpace ℝ (Fin 2)) 0 !₂[#2 * Real.cos (60 * π / 180), #2 * Real.sin (60 * π / 180)] = 60 * π / 180 := by
    rw [EuclideanGeometry.angle, InnerProductGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, EuclideanSpace.norm_eq, EuclideanSpace.norm_eq]
    have h2 : (#2 * Real.cos (60 * π / 180)) ^ 2 + (#2 * Real.sin (60 * π / 180)) ^ 2 = #2 ^ 2 := by nlinarith [Real.cos_sq_add_sin_sq (60 * π / 180)]
    simp [Fin.sum_univ_two, PiLp.inner_apply, h2]
    rw [show #2 * Real.cos (60 * π / 180) * #1 / (#1 * #2) = Real.cos (60 * π / 180) by field_simp]
    exact Real.arccos_cos (by positivity) (by nlinarith [Real.pi_pos])
  have h3 : dist (0 : EuclideanSpace ℝ (Fin 2)) !₂[#1, 0] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h4 : dist (0 : EuclideanSpace ℝ (Fin 2)) !₂[#2 * Real.cos (60 * π / 180), #2 * Real.sin (60 * π / 180)] = #2 := by
    have h2 : (#2 * Real.cos (60 * π / 180)) ^ 2 + (#2 * Real.sin (60 * π / 180)) ^ 2 = #2 ^ 2 := by nlinarith [Real.cos_sq_add_sin_sq (60 * π / 180)]
    simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, h2]
  exact (h _ _ _ h1 h3 h4).symm.trans (t _ _ _ h1 h3 h4)
```

| instance | slots | answer | Lean (t + u) | wrong-value / other-label control | record tokens | body tokens |
|---|---|---|---|---|---:|---:|
| 1 | `5, 8` | `7` | PASS | rejected | 218 | 170 |
| 2 | `15, 7` | `13` | PASS | not run | 222 | 172 |

### G6. point on a line equidistant from two points (perpendicular bisector)

- Euclidea source: Alpha 1.3 Perpendicular Bisector; Alpha 1.4 Midpoint; Epsilon 5.4 Line Equidistant from Two Points.
- Fact: P on the perpendicular bisector of AB iff PA = PB.
- Mathlib: `AffineSubspace.perpBisector`, `AffineSubspace.mem_perpBisector_iff_dist_eq`.
- Answer type: rational.
- Question template: `$A=(#1, #2)$ and $B=(#3, #4)$. Find $x$ such that $P=(x, 0)$ satisfies $PA=PB$.`
- Open line: `(none)`

Record body template (`#k` question slot or proof constant, `?k` hole):

```lean
theorem t : !₂[?1, 0] ∈ AffineSubspace.perpBisector (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), #(4)] := by
  rw [AffineSubspace.mem_perpBisector_iff_dist_eq]
  norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
```

Uniqueness theorem `u` template:

```lean
theorem u : ∀ v1 : ℝ, !₂[v1, 0] ∈ AffineSubspace.perpBisector (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), #(4)] → v1 = ?1 := by
  intro v1 h
  rw [AffineSubspace.mem_perpBisector_iff_dist_eq] at h
  simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_inj, add_nonneg, sq_nonneg] at h
  nlinarith [h]
```

| instance | slots | answer | Lean (t + u) | wrong-value / other-label control | record tokens | body tokens |
|---|---|---|---|---|---:|---:|
| 1 | `1, 3, 5, 2` | `19/8` | PASS | rejected | 182 | 123 |
| 2 | `2, 5, 6, 1` | `1` | PASS | not run | 175 | 119 |

### G6v. perpendicular-bisector membership (verdict)

- Euclidea source: Alpha 1.3 Perpendicular Bisector.
- Fact: P on the perpendicular bisector of AB iff PA = PB.
- Mathlib: as G6.
- Answer type: label.
- Question template: `$A=(#1, #2)$, $B=(#3, #4)$ and $P=(#5, #6)$. Decide whether $P$ lies on the perpendicular bisector of $AB$.`
- Open line: `(none)`

Verdict `on perpendicular bisector`:

```lean
theorem t : !₂[#(5), #(6)] ∈ AffineSubspace.perpBisector (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), #(4)] := by
  rw [AffineSubspace.mem_perpBisector_iff_dist_eq]
  norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
```

Verdict `not on perpendicular bisector`:

```lean
theorem t : !₂[#(5), #(6)] ∉ AffineSubspace.perpBisector (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), #(4)] := by
  rw [AffineSubspace.mem_perpBisector_iff_dist_eq]
  norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
```

No `u` (a verdict pair `P` / `¬ P` is exclusive by construction, and the statement has no hypotheses, so it is not vacuous).

| instance | slots | answer | Lean (t + u) | wrong-value / other-label control | record tokens | body tokens |
|---|---|---|---|---|---:|---:|
| 1 | `1, 2, 7, 4, 3, 6` | `on perpendicular bisector` | PASS | rejected | 177 | 115 |
| 2 | `1, 2, 7, 4, 3, 7` | `not on perpendicular bisector` | PASS | rejected | 178 | 115 |

### G7. circumcentre of three lattice points

- Euclidea source: Eta 7.6 Circumscribed Circle; Gamma 3.3 Intersection of Perpendicular Bisectors; Alpha 1.7 Circle Center.
- Fact: the circumcentre is the common point of two perpendicular bisectors.
- Mathlib: `dist`, `EuclideanSpace.dist_eq`, `Real.sqrt_inj`.
- Answer type: tuple.
- Question template: `Find the centre of the circle through $A=(#1, #2)$, $B=(#3, #4)$ and $C=(#5, #6)$.`
- Open line: `(none)`

Record body template (`#k` question slot or proof constant, `?k` hole):

```lean
theorem t : dist !₂[?1, ?2] !₂[(#1 : ℝ), #(2)] = dist (!₂[?1, ?2] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), #(4)] ∧ dist !₂[?1, ?2] !₂[(#3 : ℝ), #(4)] = dist (!₂[?1, ?2] : EuclideanSpace ℝ (Fin 2)) !₂[#(5), #(6)] := by
  norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
```

Uniqueness theorem `u` template:

```lean
theorem u : ∀ v1 v2 : ℝ, (dist !₂[v1, v2] !₂[(#1 : ℝ), #(2)] = dist (!₂[v1, v2] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), #(4)] ∧ dist !₂[v1, v2] !₂[(#3 : ℝ), #(4)] = dist (!₂[v1, v2] : EuclideanSpace ℝ (Fin 2)) !₂[#(5), #(6)]) → v1 = ?1 ∧ v2 = ?2 := by
  intro v1 v2 h
  simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_inj, add_nonneg, sq_nonneg] at h
  constructor <;> nlinarith [h.1, h.2]
```

| instance | slots | answer | Lean (t + u) | wrong-value / other-label control | record tokens | body tokens |
|---|---|---|---|---|---:|---:|
| 1 | `1, 5, 8, 4, 1, -3` | `(4, 1)` | PASS | rejected | 204 | 148 |
| 2 | `2, 3, 8, 3, 2, 11` | `(5, 7)` | PASS | not run | 206 | 149 |

### G7r. circumradius of three lattice points

- Euclidea source: Eta 7.6 Circumscribed Circle.
- Fact: the circumradius is the distance from the circumcentre to a vertex.
- Mathlib: `dist`, `EuclideanSpace.dist_eq`.
- Answer type: int or expr.
- Question template: `Find the radius of the circle through $A=(#1, #2)$, $B=(#3, #4)$ and $C=(#5, #6)$.`
- Open line: `(none)`

Record body template (`#k` question slot or proof constant, `?k` hole):

```lean
theorem t : ∃ O : EuclideanSpace ℝ (Fin 2), dist O !₂[#(1), #(2)] = ?1 ∧ dist O !₂[#(3), #(4)] = ?1 ∧ dist O !₂[#(5), #(6)] = ?1 := by
  refine ⟨!₂[#7, #8], ?_, ?_, ?_⟩ <;> norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
```

Uniqueness theorem `u` template:

```lean
theorem u : ∀ v1 : ℝ, (∃ O : EuclideanSpace ℝ (Fin 2), dist O !₂[#(1), #(2)] = v1 ∧ dist O !₂[#(3), #(4)] = v1 ∧ dist O !₂[#(5), #(6)] = v1) → v1 = ?1 := by
  rintro v1 ⟨O, h1, h2, h3⟩
  have h4 : v1 ^ 2 = (O.ofLp 0 - #1) ^ 2 + (O.ofLp 1 - #2) ^ 2 := by
    rw [← h1, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
    simp [Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h5 : v1 ^ 2 = (O.ofLp 0 - #3) ^ 2 + (O.ofLp 1 - #4) ^ 2 := by
    rw [← h2, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
    simp [Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h6 : v1 ^ 2 = (O.ofLp 0 - #5) ^ 2 + (O.ofLp 1 - #6) ^ 2 := by
    rw [← h3, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
    simp [Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h7 : 0 ≤ v1 := by rw [← h1]; exact dist_nonneg
  have h8 : O.ofLp 1 = #8 := by nlinarith
  have h9 : O.ofLp 0 = #7 := by nlinarith
  rw [h8, h9] at h4
  nlinarith
```

| instance | slots | answer | Lean (t + u) | wrong-value / other-label control | record tokens | body tokens |
|---|---|---|---|---|---:|---:|
| 1 | `1, 5, 8, 4, 1, -3, 4, 1` | `5` | PASS | rejected | 194 | 143 |
| 2 | `2, 3, 8, 3, 2, 11, 5, 7` | `5` | PASS | not run | 196 | 144 |

### G8. Heron's shortest path (reflection)

- Euclidea source: Eta 7.5 Heron's Problem; Iota 9.1 / 9.7 Minimum Perimeter.
- Fact: reflect Q in the line: PX + XQ = PX + XQ′ ≥ PQ′, equality on segment PQ′.
- Mathlib: `IsLeast`, `dist_triangle`.
- Answer type: int.
- Question template: `Point $X$ moves on the $x$-axis. For $P=(#1, #2)$ and $Q=(#3, #4)$, find the least value of $PX+XQ$.`
- Open line: `(none)`

Record body template (`#k` question slot or proof constant, `?k` hole):

```lean
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, v = dist (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[x, 0] + dist (!₂[x, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), #(4)]} ?1 := by
  refine ⟨⟨#5, ?_⟩, ?_⟩
  · have h1 : √(#6) = #7 := by rw [Real.sqrt_eq_iff_mul_self_eq_of_pos] <;> norm_num
    have h2 : √(#8) = #9 := by rw [Real.sqrt_eq_iff_mul_self_eq_of_pos] <;> norm_num
    norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, h1, h2]
  · rintro v ⟨x, rfl⟩
    have h1 : dist (!₂[x, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), #(4)] = dist (!₂[x, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), -#4] := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
    have h2 : dist (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), -#4] = ?1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
    linarith [dist_triangle (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[x, 0] !₂[#(3), -#4]]
```

Uniqueness theorem `u` template:

```lean
theorem u : ∀ v1 : ℝ, IsLeast {v : ℝ | ∃ x : ℝ, v = dist (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[x, 0] + dist (!₂[x, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), #(4)]} v1 → v1 = ?1 := by
  intro v1 h
  exact h.unique t
```

| instance | slots | answer | Lean (t + u) | wrong-value / other-label control | record tokens | body tokens |
|---|---|---|---|---|---:|---:|
| 1 | `0, 2, 8, 4, 8 / 3, 100 / 9, 10 / 3, 400 / 9, 20 / 3` | `10` | PASS | rejected | 569 | 507 |
| 2 | `1, 3, 7, 5, 13 / 4, 225 / 16, 15 / 4, 625 / 16, 25 / 4` | `10` | PASS | not run | 572 | 510 |

### G9. reflection of a point in a line (two-circle construction)

- Euclidea source: Zeta 6.2 Reflection; Zeta 6.1 Point Reflection; Nu 13.8 Line Reflection.
- Fact: the mirror line is the perpendicular bisector of PP′ (the two-circle construction).
- Mathlib: `AffineSubspace.mem_perpBisector_iff_dist_eq`.
- Answer type: tuple.
- Question template: `Reflect $P=(#1, #2)$ in the line through $A=(#3, #4)$ and $B=(#5, #6)$. Find the image $P'$.`
- Open line: `(none)`

Record body template (`#k` question slot or proof constant, `?k` hole):

```lean
theorem t : !₂[#(3), #(4)] ∈ AffineSubspace.perpBisector (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[?1, ?2] ∧ !₂[#(5), #(6)] ∈ AffineSubspace.perpBisector (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[?1, ?2] ∧ (!₂[?1, ?2] : EuclideanSpace ℝ (Fin 2)) ≠ !₂[#(1), #(2)] := by
  simp only [AffineSubspace.mem_perpBisector_iff_dist_eq]
  refine ⟨by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs], by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs], by norm_num⟩
```

Uniqueness theorem `u` template:

```lean
theorem u : ∀ v1 v2 : ℝ, (!₂[#(3), #(4)] ∈ AffineSubspace.perpBisector (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[v1, v2] ∧ !₂[#(5), #(6)] ∈ AffineSubspace.perpBisector (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[v1, v2] ∧ (!₂[v1, v2] : EuclideanSpace ℝ (Fin 2)) ≠ !₂[#(1), #(2)]) → v1 = ?1 ∧ v2 = ?2 := by
  rintro v1 v2 ⟨h1, h2, h3⟩
  rw [AffineSubspace.mem_perpBisector_iff_dist_eq] at h1 h2
  have h4 := congrArg (fun r : ℝ => r ^ 2) h1
  have h5 := congrArg (fun r : ℝ => r ^ 2) h2
  simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sq_sqrt, add_nonneg, sq_nonneg] at h4 h5
  have h8 : (v1 - #1) * (#5 - #3) + (v2 - #2) * (#6 - #4) = 0 := by nlinarith
  have h9 : (v1 - ?1) * (v1 - #1) = 0 := by nlinarith [h8, sq_nonneg (v2 - #2), sq_nonneg (v1 - #1)]
  rcases mul_eq_zero.1 h9 with h6 | h6
  · constructor <;> nlinarith
  · exfalso
    apply h3
    have h6 : v1 = #1 := by linarith
    have h7 : v2 = #2 := by nlinarith
    rw [h6, h7]
```

| instance | slots | answer | Lean (t + u) | wrong-value / other-label control | record tokens | body tokens |
|---|---|---|---|---|---:|---:|
| 1 | `3, 1, 0, 0, 4, 4` | `(1, 3)` | PASS | rejected | 303 | 243 |
| 2 | `5, 0, 0, 0, 1, 2` | `(−3, 4)` | PASS | not run | 305 | 243 |

### G10. incircle tangent lengths (s − a)

- Euclidea source: Eta 7.7 Inscribed Circle; Beta 2.2 Intersection of Angle Bisectors; Mu 12.4; Xi 14.3.
- Fact: tangent segments from a vertex to the incircle are equal, so AF = s − a.
- Mathlib: `Sphere.IsTangentAt.dist_eq_of_mem_of_mem`, `Wbtw.dist_add_dist`.
- Answer type: int.
- Question template: `The incircle of $△ABC$ touches $BC$, $CA$ and $AB$ at $D$, $E$ and $F$. If $BC=#1$, $CA=#2$ and $AB=#3$, find $AF$.`
- Open line: `(none)`

Record body template (`#k` question slot or proof constant, `?k` hole):

```lean
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : Wbtw ℝ B D C) (h2 : Wbtw ℝ C E A) (h3 : Wbtw ℝ A F B) (h4 : s.IsTangentAt D line[ℝ, B, C]) (h5 : s.IsTangentAt E line[ℝ, C, A]) (h6 : s.IsTangentAt F line[ℝ, A, B]) (h7 : dist B C = #1) (h8 : dist C A = #2) (h9 : dist A B = #3) : dist A F = ?1 := by
  have h10 := h5.dist_eq_of_mem_of_mem h6 (right_mem_affineSpan_pair ℝ C A) (left_mem_affineSpan_pair ℝ A B)
  have h11 := h4.dist_eq_of_mem_of_mem h6 (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ A B)
  have h12 := h4.dist_eq_of_mem_of_mem h5 (right_mem_affineSpan_pair ℝ B C) (left_mem_affineSpan_pair ℝ C A)
  linarith [h1.dist_add_dist, h2.dist_add_dist, h3.dist_add_dist, dist_comm D C, dist_comm E A, dist_comm F B]
```

Uniqueness theorem `u` template:

```lean
theorem u : ∀ v1 : ℝ, (∀ (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C D E F : EuclideanSpace ℝ (Fin 2)), Wbtw ℝ B D C → Wbtw ℝ C E A → Wbtw ℝ A F B → s.IsTangentAt D line[ℝ, B, C] → s.IsTangentAt E line[ℝ, C, A] → s.IsTangentAt F line[ℝ, A, B] → dist B C = #1 → dist C A = #2 → dist A B = #3 → dist A F = v1) → v1 = ?1 := by
  intro v1 h
  have w1 : Wbtw ℝ (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#9, 0] !₂[#1, 0] := ⟨#10, ⟨by norm_num, by norm_num⟩, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩
  have w2 : Wbtw ℝ (!₂[#1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#11, #12] !₂[#4, #5] := ⟨#13, ⟨by norm_num, by norm_num⟩, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩
  have w3 : Wbtw ℝ (!₂[#4, #5] : EuclideanSpace ℝ (Fin 2)) !₂[#14, #15] !₂[0, 0] := ⟨#16, ⟨by norm_num, by norm_num⟩, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩
  have k1 : (EuclideanGeometry.Sphere.mk (!₂[#6, #7] : EuclideanSpace ℝ (Fin 2)) #(8)).IsTangentAt !₂[#9, 0] line[ℝ, !₂[0, 0], !₂[#1, 0]] := ⟨by rw [EuclideanGeometry.mem_sphere]; norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos], w1.mem_affineSpan, affineSpan_le.2 (by rintro p (rfl | rfl) <;> norm_num [EuclideanGeometry.Sphere.mem_orthRadius_iff_inner_left, PiLp.inner_apply, Fin.sum_univ_two])⟩
  have k2 : (EuclideanGeometry.Sphere.mk (!₂[#6, #7] : EuclideanSpace ℝ (Fin 2)) #(8)).IsTangentAt !₂[#11, #12] line[ℝ, !₂[#1, 0], !₂[#4, #5]] := ⟨by rw [EuclideanGeometry.mem_sphere]; norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos], w2.mem_affineSpan, affineSpan_le.2 (by rintro p (rfl | rfl) <;> norm_num [EuclideanGeometry.Sphere.mem_orthRadius_iff_inner_left, PiLp.inner_apply, Fin.sum_univ_two])⟩
  have k3 : (EuclideanGeometry.Sphere.mk (!₂[#6, #7] : EuclideanSpace ℝ (Fin 2)) #(8)).IsTangentAt !₂[#14, #15] line[ℝ, !₂[#4, #5], !₂[0, 0]] := ⟨by rw [EuclideanGeometry.mem_sphere]; norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos], w3.mem_affineSpan, affineSpan_le.2 (by rintro p (rfl | rfl) <;> norm_num [EuclideanGeometry.Sphere.mem_orthRadius_iff_inner_left, PiLp.inner_apply, Fin.sum_univ_two])⟩
  have d1 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#1, 0] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have d2 : dist (!₂[#1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#4, #5] = #2 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have d3 : dist (!₂[#4, #5] : EuclideanSpace ℝ (Fin 2)) !₂[0, 0] = #3 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  exact (h _ _ _ _ _ _ _ w1 w2 w3 k1 k2 k3 d1 d2 d3).symm.trans (t _ _ _ _ _ _ _ w1 w2 w3 k1 k2 k3 d1 d2 d3)
```

| instance | slots | answer | Lean (t + u) | wrong-value / other-label control | record tokens | body tokens |
|---|---|---|---|---|---:|---:|
| 1 | `14, 15, 13, 5, 12, 6, 4, 4, 6, 6 / 14, 46 / 5, 32 / 5, 8 / 15, 30 / 13, 72 / 13, 7 / 13` | `7` | PASS | rejected | 487 | 414 |
| 2 | `21, 17, 10, 6, 8, 7, 7 / 2, 7 / 2, 7, 7 / 21, 147 / 17, 112 / 17, 14 / 17, 21 / 5, 28 / 5, 3 / 10` | `3` | PASS | not run | 487 | 414 |

### G11. intersecting chords, faithful (sibling of 10.4)

- Euclidea source: Kappa 10.8 Chord Trisection; Kappa 10.10 Secant Bisection.
- Fact: intersecting chords PA·PB = PC·PD.
- Mathlib: `EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi`, `Cospherical`.
- Answer type: int.
- Question template: `Chords $AB$ and $CD$ of a circle meet at $P$. If $PA=#1$, $PB=#2$ and $PC=#3$, find $PD$.`
- Open line: `open EuclideanGeometry Real`

Record body template (`#k` question slot or proof constant, `?k` hole):

```lean
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : ∠ A P B = π) (h3 : ∠ C P D = π) (h4 : dist A P = #1) (h5 : dist B P = #2) (h6 : dist C P = #3) : dist D P = ?1 := by
  have h7 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi h1 h2 h3
  rw [h4, h5, h6] at h7
  linarith
```

Uniqueness theorem `u` template:

```lean
theorem u : ∀ v1 : ℝ, (∀ A B C D P : EuclideanSpace ℝ (Fin 2), EuclideanGeometry.Cospherical {A, B, C, D} → ∠ A P B = π → ∠ C P D = π → dist A P = #1 → dist B P = #2 → dist C P = #3 → dist D P = v1) → v1 = ?1 := by
  intro v1 h
  have c1 : EuclideanGeometry.Cospherical {(!₂[-#1, 0] : EuclideanSpace ℝ (Fin 2)), !₂[#2, 0], !₂[0, -#3], !₂[0, ?1]} := by
    refine ⟨!₂[(#2 - #1) / 2, (?1 - #3) / 2], dist (!₂[-#1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[(#2 - #1) / 2, (?1 - #3) / 2], ?_⟩
    simp only [Set.mem_insert_iff, Set.mem_singleton_iff]
    rintro p (rfl | rfl | rfl | rfl) <;> norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have a1 : ∠ (!₂[-#1, 0] : EuclideanSpace ℝ (Fin 2)) 0 !₂[#2, 0] = π := by
    rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, InnerProductGeometry.angle_eq_pi_iff]
    refine ⟨by simp, -(#2 / #1), by norm_num, by ext i; fin_cases i <;> norm_num⟩
  have a2 : ∠ (!₂[0, -#3] : EuclideanSpace ℝ (Fin 2)) 0 !₂[0, ?1] = π := by
    rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, InnerProductGeometry.angle_eq_pi_iff]
    refine ⟨by simp, -(?1 / #3), by norm_num, by ext i; fin_cases i <;> norm_num⟩
  have d1 : dist (!₂[-#1, 0] : EuclideanSpace ℝ (Fin 2)) 0 = #1 := by norm_num [dist_zero_right, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have d2 : dist (!₂[#2, 0] : EuclideanSpace ℝ (Fin 2)) 0 = #2 := by norm_num [dist_zero_right, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have d3 : dist (!₂[0, -#3] : EuclideanSpace ℝ (Fin 2)) 0 = #3 := by norm_num [dist_zero_right, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  exact (h _ _ _ _ _ c1 a1 a2 d1 d2 d3).symm.trans (t _ _ _ _ _ c1 a1 a2 d1 d2 d3)
```

| instance | slots | answer | Lean (t + u) | wrong-value / other-label control | record tokens | body tokens |
|---|---|---|---|---|---:|---:|
| 1 | `4, 6, 3` | `8` | PASS | rejected | 227 | 171 |
| 2 | `2, 9, 3` | `6` | PASS | not run | 227 | 171 |

### G12. right angle at C (Thales, verdict)

- Euclidea source: Beta 2.6 / 2.7 Drop / Erect a Perpendicular; Thales.
- Fact: ∠ACB = 90° iff (A − C)·(B − C) = 0.
- Mathlib: `InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two`.
- Answer type: label.
- Question template: `$A=(#1, #2)$, $B=(#3, #4)$ and $C=(#5, #6)$. Decide whether $∠ACB$ is a right angle.`
- Open line: `open EuclideanGeometry Real`

Verdict `right angle`:

```lean
theorem t : ∠ (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[#(5), #(6)] !₂[#(3), #(4)] = π / 2 := by
  rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
  norm_num [PiLp.inner_apply, Fin.sum_univ_two]
```

Verdict `not a right angle`:

```lean
theorem t : ∠ (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[#(5), #(6)] !₂[#(3), #(4)] ≠ π / 2 := by
  rw [EuclideanGeometry.angle, Ne, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
  norm_num [PiLp.inner_apply, Fin.sum_univ_two]
```

No `u` (a verdict pair `P` / `¬ P` is exclusive by construction, and the statement has no hypotheses, so it is not vacuous).

| instance | slots | answer | Lean (t + u) | wrong-value / other-label control | record tokens | body tokens |
|---|---|---|---|---|---:|---:|
| 1 | `0, 0, 10, 0, 1, 3` | `right angle` | PASS | rejected | 176 | 117 |
| 2 | `0, 0, 10, 0, 2, 3` | `not a right angle` | PASS | rejected | 181 | 120 |

## 8. Example records (rendered, kernel-checked)

G1, instance 1 (216 tokens):

```text
Prove it in Lean. From a point $P$ outside a circle with centre $O$ and radius $5$, $OP=13$. The tangent from $P$ touches the circle at $T$. Find $PT$.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T : EuclideanSpace ℝ (Fin 2)) (h1 : s.radius = 5) (h2 : dist P s.center = 13) (h3 : s.IsTangentAt T line[ℝ, P, T]) : dist P T = 12 := by
  have h4 := h3.power_eq_dist_sq
  rw [EuclideanGeometry.Sphere.power, h1, h2] at h4
  nlinarith [dist_nonneg (x := P) (y := T)]
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

G10, instance 1 (487 tokens). Each `have` is one application of the equal
tangents theorem at one vertex; the last line adds the three segment splits:

```text
Prove it in Lean. The incircle of $△ABC$ touches $BC$, $CA$ and $AB$ at $D$, $E$ and $F$. If $BC=14$, $CA=15$ and $AB=13$, find $AF$.
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : Wbtw ℝ B D C) (h2 : Wbtw ℝ C E A) (h3 : Wbtw ℝ A F B) (h4 : s.IsTangentAt D line[ℝ, B, C]) (h5 : s.IsTangentAt E line[ℝ, C, A]) (h6 : s.IsTangentAt F line[ℝ, A, B]) (h7 : dist B C = 14) (h8 : dist C A = 15) (h9 : dist A B = 13) : dist A F = 7 := by
  have h10 := h5.dist_eq_of_mem_of_mem h6 (right_mem_affineSpan_pair ℝ C A) (left_mem_affineSpan_pair ℝ A B)
  have h11 := h4.dist_eq_of_mem_of_mem h6 (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ A B)
  have h12 := h4.dist_eq_of_mem_of_mem h5 (right_mem_affineSpan_pair ℝ B C) (left_mem_affineSpan_pair ℝ C A)
  linarith [h1.dist_add_dist, h2.dist_add_dist, h3.dist_add_dist, dist_comm D C, dist_comm E A, dist_comm F B]
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

G6v, instance 2, the `not on perpendicular bisector` label (178 tokens):

```text
$A=(1, 2)$, $B=(7, 4)$ and $P=(3, 7)$. Decide whether $P$ lies on the perpendicular bisector of $AB$. Prove this in Lean.
<|tool|>lean
import Mathlib
theorem t : !₂[3, 7] ∉ AffineSubspace.perpBisector (!₂[1, 2] : EuclideanSpace ℝ (Fin 2)) !₂[7, 4] := by
  rw [AffineSubspace.mem_perpBisector_iff_dist_eq]
  norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
<|/tool|>
<|A|>not on perpendicular bisector<|/A|><|endoftext|>
```

## 9. Notes for the family agent and STYLE

- **G10 instances must be Heronian triangles.** Its `u` builds the incircle with rational coordinates (B at the origin, C on the x-axis, A = (x, 2K/a), incentre, three touch points), which exist exactly when the area K is rational. There are 68 Heronian triangles with sides at most 40; with the 6 orderings the sampler gives 238 distinct instances. A lane over all integer triangles would need `√` coordinates in `u`.
- **G1, G10 bind a circle `s` that the question does not name.** The question names the centre `O`; the statement reads it as `s.center`. STYLE §5.2 has no rule for an unnamed circle. Proposal: `s` for a circle, beside `x y z`, `p q`. [review]
- **Coordinate facts versus geometry.** G6, G7, G9 and G12 are closed statements over lattice points, proved by `norm_num` on distances or inner products. They are faithful (the Mathlib object is the statement: `perpBisector`, `∠`), but the proof is arithmetic. The circle families (G1, G2, G3, G10, G11) and G4, G5 are the ones whose proof applies a geometry theorem. Both kinds are cheap; a stage should mix them.
- **G8's `u` is one line** (`h.unique t`, pinning form 2), and its record proves the least value by a witness (the crossing point of PQ′) and the reflection bound. The witness constants (`8 / 3`, `√(100 / 9) = 10 / 3`) come from the DSL trace, as STYLE §5.5 requires.
- **New hint and lemma vocabulary** that lane blocks would declare: `Sphere.IsTangentAt.power_eq_dist_sq`, `IsTangentAt.dist_eq_of_mem_of_mem`, `left_mem_affineSpan_pair`, `right_mem_affineSpan_pair`, `AffineSubspace.mem_perpBisector_iff_dist_eq`, `EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq`, `parallelogram_law_with_norm`, `EuclideanGeometry.law_cos`, `EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi`, `InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two`. All exist at the pinned Mathlib (grep and kernel runs on the 3070).
- **`line[ℝ, P, T]` needs no `open`.** It is global notation, so the STYLE §5.1 open table is unchanged.

## 10. Not verified

- **`lint_records.py` was not run.** These families have no lane blocks in a family file and no generator, so the linter's L-rules (L31 grounding, L46 binder types, L48 open line, L53 template groups, L59 hint templates, L17 counts) were checked by reading, not by the tool. The `t` + `u` Lean runs are the same text the linter would build, but that equality is by construction in `fam.py`, not by the linter.
- **`u` was checked at 2 instances per lane, not at 20 draws** (the STYLE §6.1 probe). A slot expression that `norm_num` fails on at some other instance (a zero coordinate, a negative slot without parentheses, G9's shared-x case) would show only on a wider run.
- **No DSL trace was designed** for any family. The Lean proof constants that STYLE §5.5 says come from the trace (G8's crossing point and `√` values, G10's incircle data for `u`, G4's radicand) have no trace line yet.
- **The diversity numbers come from sketch samplers** in `/tmp/claude-1000/geo/div.py`, not from generators. The counts show that the fact supports enough instances; they do not measure a real generator's distribution, its spun questions, or the token range of its largest draw (STYLE §9 m-2).
- **Question wording is a template draft.** It was not spun through the WordSpinner, and it has not been checked against the query banks (the known position-unaware bank defect).
- **Candidate families in §2** (rows 5, 6, 10, 13, 15, 19, 26, 28, 32, 33, 34, 37, 38, 42) have no Lean run. Their Mathlib support is from lemma names only.
- **Kernel budget under load** was not measured: all runs were at most 2 concurrent. The slowest file (G9 t + u) took 6.7 s wall, about 3.4 s over the import floor, inside the 10 s budget.
- **The Euclidea list** was not read from the app. See §1.1 for its limits.
