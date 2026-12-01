# None lanes in bands 9-30: can Lean state them? (NONE-LANES-1)

Investigator: A3, 2026-09-26. Question from the maintainer: "Why can't they be stated
in Lean? This needs more eyes on." Scope: every `none` and `beside` lane in the
bands 9-30 family files, with the 36 `none` lanes of the 15 mixed stages
(record lanes next to `none` lanes) in depth. Answers REVIEW-1 M-9.

Scratch evidence (not in the repo): `/tmp/claude-1000/a3/` (draw dump
`draws.json`, seeds 1-400 of every affected stage; Lean files and `.out` logs
under `lean/`, `nt/`, `b1616/`).

## 0. Summary

1. The band-9 claim "the valid polarity needs an ∃ witness, so no Lean
   statement" is wrong. A faithful existence statement in
   `EuclideanSpace ℝ (Fin 2)` with angles `d * π / 180` kernel-checks on every
   drawn instance, with one proof text per lane. The witness does not need to
   be rational. The cost is length: about 1,100 SmolLM2 tokens per record for
   the triangle-angle and isosceles lanes, about 890 for the parallel
   converse. The kernel time is under 1 s above the `import Mathlib` floor.
2. Every band-9 verdict pair (valid and reject) has a Lean statement for both
   polarities: 9.1, 9.2 (corresponding and same-side), 9.3, 9.4, 9.5, 9.6,
   9.7. 16 of the 23 band-9 `none` lanes therefore meet STYLE §6.3 for
   `beside`, not `none`. The other 7 are curriculum defects (constant
   instance, duplicate, label answer) that no tool record fixes.
3. M-9 is real, but it sits in a different place than the coverage notes and
   the review say. A tool phrase can only carry answer information that the
   question does not already carry. The band-9 `none` lanes have private
   question templates (0 shared templates with a record lane), so the phrase
   adds nothing there. The groups where a `none`/`beside` lane shares a
   question template with a `record` lane are 16.12/23.4, 16.16/23.11 and
   16.17/23.6 (44 shared templates). Of these, only 16.17/23.6 is a real gap
   after correction.
4. Coverage notes that are wrong: 9.1 validate/reject, 9.2 both converse
   lanes, 9.3 validate, 9.4 validate, band-9 §6.3 and §8 B-2 text, 16.16/23.11
   reject lanes (they can be `record` on the old question), and the lane
   results of §3 below.

## 1. Method

- Draws: seeds 1-400 at difficulty 1.0 through the training path
  (registry generator, spinner, formatter), the same path as
  `scripts/trace_design/dump_lanes.py`, but every draw kept.
- Per lane: draws, distinct DSL answers, modal share, answer string in the
  question (after dropping a `name=` label), distinct questions.
- Lean: `scripts/trace_design/lean_check.sh` on the 3070 (Lean v4.31.0,
  pinned Mathlib). A check passes on exit 0 and `#print axioms` without
  `sorryAx`. Batch files hold one `theorem t<i>` per drawn instance. Every
  batch has a control batch: the positive template at a wrong value, and the
  negative template on the positive instances. A control counts only when
  Lean rejects it with a proof error (`linarith failed`, `unsolved goals`,
  `omega could not prove`, type mismatch at the changed value), never a
  parse or name error.
- Tokens: the SmolLM2-135M tokenizer as `sample_stage.py` builds it, on the
  full record bytes (question, phrase, body, guess, EOS).
- Wall time: `lean_check.sh` `lean_ms`. The `import Mathlib` floor is
  3.39 s (a one-line `rfl` theorem).

## 2. The key experiment: the valid polarity of geometric existence

Statement (9.1 sibling, valid draw 46°, 89°, 45°):

```text
∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = 46 * π / 180 ∧ ∠ A B C = 89 * π / 180 ∧ ∠ A C B = 45 * π / 180
```

The reject polarity is the same text with `¬` in front (the pilot's form).

Construction: `A = 0`, `B = (1, 0)`, `C = (sin y / sin (x + y)) • (cos x, sin x)`.
Then `C - B = (sin x / sin (x + y)) • (cos (π - y), sin (π - y))`, one ring
identity after `sin (x + y) = sin x cos y + cos x sin y`. Both angles follow
from one helper, `angle (r • u θ) (s • u φ) = arccos (cos (θ - φ))` for
`r, s > 0` (`angle_smul_left_of_pos`, `angle_smul_right_of_pos`, then the
inner product and norms of unit vectors). The third angle comes from
`angle_add_angle_add_angle_eq_pi`.

| variant | what it is | instances passing | controls rejected | record tokens | lean_ms (floor 3,390) |
|---|---|---:|---:|---:|---:|
| (a) per-instance | `generalize` the two angle literals, then the construction | 40/41 | not run | 1,197 | 4,064 |
| (a0) per-instance, literals inline | the construction with `46 * π / 180` written in place of `x` | 0/1 | n/a | 1,933 | n/a |
| (b) lemma in the body | `have h2 : ∀ x y : ℝ, 0 < x → 0 < y → x + y < π → ∃ A B C, …` proved once, then instantiated | **41/41** | **41/41** | **1,091** | 4,109 |
| (c) arithmetic shadow | `(0:ℝ) < 46 ∧ (0:ℝ) < 89 ∧ (0:ℝ) < 45 ∧ (46:ℝ) + 89 + 45 = 180`, `norm_num` | 41/41 (by arithmetic) | n/a | 128 | 3,373 |
| reject, `¬ ∃` | `rintro`, then `linarith` with the angle sum | 50/50 | 41/41 (reject stated on valid draws) | 228 | 3,497 |

Failure evidence for the brittle variants:

- (a0): `simp` normalizes `sin (46 * π / 180 + 89 * π / 180)` to
  `sin (π * (46 + 89) / 180)`, and the positivity fact no longer matches.
  Error: `Tactic 'rewrite' failed: Did not find an occurrence of the pattern
  sin (?x + ?y)`. Fixing it needs instance-dependent text.
- (a): fails on the draw 89°, 89°, 2°. `generalize` captures both equal
  literals, so `h9 : ∠ A B C = y` meets the goal `∠ A B C = x`
  (`Application type mismatch`). A proof whose success depends on the
  instance breaks STYLE §5.5 (one proof text per lane).
- (b) is robust: the instance numbers enter only in the statement and one
  `obtain` line. It is one declaration (`theorem t`) with a `have` over `∀`,
  so it keeps STYLE §5.1.

The same construction also proves the other existence lanes:

| sibling (both polarities) | valid form | draws valid / reject | controls | tokens valid / reject |
|---|---|---:|---:|---:|
| 9.3 isosceles angles | (b) plus `dist_eq_of_angle_eq_angle_of_angle_ne_pi`; radian draws included | 26/26, 29/29 | 26 + 26 | 1,136 / 260 |
| 9.4 altitude fits | rational witness `A=(−p,0)`, `B=(q,0)`, `C=(0,h)`, `D=0` | 3/3, 3/3 | 6 + 3 | 425 / 434 |
| 9.5 correspondence valid | witness `DEF` right isosceles with leg `EF`, `ABC = r • DEF`; similarity as `∃ x, ∀ i j, dist … = x * dist …` (the records' encoding) | 6/6, 44/44 | 6 + 6 | 554 / 338 |
| 9.6 equal heights consistent | orientation `o` as binder (9.6 records); `abs_areaForm_of_orthogonal` for the witness | 6/6, 25/25 | 6 + 6 | 446 / 331 |

What the pilot got wrong (§6.3 of `band-09-geometry/foundations-strategy.md`):

- "For most valid lanes no rational witness exists at all": true and
  irrelevant. A real witness built from `Real.sin` and `Real.cos` is a valid
  Lean term.
- "Any rotation or translation is an equally valid proof, which is a
  non-unique target": the proof text is a lane convention, as combinatorics
  K-11 (canonical witnesses, adopted) already rules. The statement is unique;
  the witness is fixed by the lane (A at the origin, B on the positive x-axis).

Verdict for the valid polarity: **S** (faithful, both polarities, pinned).
The polarity is pinned by logic: exactly one of `P` and `¬ P` is true, and on
every draw the correct one proves and the other fails.

The shadow (c) is **H**. Note one subtlety: the old 9.1 valid template asks
whether the angles "pass the angle-sum check". That check is the arithmetic
itself, so for that wording the shadow is the question's own claim. A
sibling that asks "does a triangle with these angles exist" needs (b).

## 3. Per-lane classification

S: statable faithfully, both polarities, pinned. H: only the arithmetic
shadow. N: not statable (reason given). D: curriculum defect that no tool
record fixes (constant, copy, duplicate, label), independent of Lean. "Old"
is the old lane, "sib" the corrected sibling. Tokens are for the sibling's
record at a typical draw (valid / reject).

### 3.1 Band 9 (23 `none` lanes)

Stats over seeds 1-400: every lane has 1 distinct answer (modal share 1.00).

| lane | old reason (short) | draws | verdict | evidence | tokens |
|---|---|---:|---|---|---:|
| 9.1 validate_triangle_sum | one verdict; valid needs an ∃ witness | 42 | old D, sib **S** | §2: 41/41 + 50/50, 82 controls | 1,091 / 228 |
| 9.1 reject_triangle_sum | one verdict; sibling has no witness-free valid statement | 55 | old D, sib **S** | same sibling as above | same |
| 9.1 equiangular_check | answer fixed by the theorem | 47 | **D** (Lean S) | `∠BAC=∠ABC ∧ ∠ABC=∠ACB → ∠BAC = 60 * π / 180` kernel-checks; 61° control rejected. 5 distinct questions, answer `60°` always | n/a |
| 9.2 same_side_converse | converse not stated | 36 | old D, sib **S** | same-side sibling: `line[ℝ, B, C].SSameSide A D`, `B ≠ C`, angles → `∃ x : ℝ, 0 < x ∧ D -ᵥ C = x • (A -ᵥ B)`. Oriented-angle proof. 27/27 pos, 14/14 neg, 54 controls | 892 / 307 |
| 9.2 converse_parallel_check | converse not stated | 30 | old D, sib **S** | corresponding sibling: `Sbtw ℝ B C F`, same side, equal angles → same form. 26/26 pos, 19/19 neg, 52 controls | 881 / 346 |
| 9.2 reject_parallel_claim | one verdict | 35 | old D, sib **S** | neg of the corresponding sibling | 346 |
| 9.2 reject_same_side_sum | one verdict | 23 | old D, sib **S** | neg of the same-side sibling | 307 |
| 9.2 perpendicular_transversal | fold into alternate_interior | 37 | **D** (duplicate) | alternate_interior draws ∠1 = 90° in 3/31 draws; answer `90°` always, 3 questions | n/a |
| 9.2 construct_parallel_copy | label `parallel line` | 24 | **D** (label) | nothing to pin; the value version is the corresponding lane | n/a |
| 9.3 validate_isosceles_angles | valid needs an ∃ witness | 42 | old D, sib **S** | §2 table: 26/26 + 29/29 | 1,136 / 260 |
| 9.3 reject_isosceles_angles | one verdict | 55 | old D, sib **S** | same sibling | same |
| 9.3 equilateral_boundary | answer fixed by the theorem | 47 | **D** (Lean S) | three equal sides → `∠BAC = 60 * π / 180` kernel-checks; control rejected | n/a |
| 9.4 validate_altitude | valid needs an ∃ witness | 53 | old D, sib **S** | rational witness, 3/3; the lane has only 3 instances (B-4) | 425 / 434 |
| 9.4 reject_altitude_claim | one verdict | 42 | old D, sib **S** | 3/3 | same |
| 9.4 near_boundary_projection | fold into altitude_geometric_mean | 47 | **D** (duplicate) | altitude_geometric_mean draws (1, 100) in 7/53 draws | n/a |
| 9.5 reject_correspondence | one verdict | 53 | old D, sib **S** | 44/44 neg, 6/6 pos | 554 / 338 |
| 9.5 validate_similarity_ratios | verdict in the wording | 47 | old D (copy), sib **S** | "both equal 3/2" states the verdict; the correspondence sibling covers it | same |
| 9.6 validate_common_height | verdict in the wording | 42 | old D (copy), sib **S** | 6/6 pos, 25/25 neg | 446 / 331 |
| 9.6 reject_height_mismatch | one verdict | 55 | old D, sib **S** | same sibling | same |
| 9.7 validate_special_ratio | asks "the ratio", answers a verdict | 30 | old D, sib **S** | ∀-form verdict: 30°-60°-90° with short leg `s` → `dist A B = 2s` (pos) or `≠ h` (neg). 18/18 pos, 15/15 neg, 36 controls | 308 / 321 |
| 9.7 reject_hypotenuse_claim | one verdict | 22 | old D, sib **S** | same sibling | same |
| 9.7 reject_non_special_angles | one instance (30°, 45°, 105°) | 33 | **D** | 2 distinct questions; the sibling asks which shortcut applies, a route choice (RL, CLAUDE.md) | n/a |
| 9.7 unit_short_boundary | no same-substage side-table lane | 19 | old D, sib **S** | drawn short leg, all three sides: `dist B C = 7 ∧ dist A C = 7 * √3 ∧ dist A B = 14` kernel-checks (`cos_angle_mul_dist_of_angle_eq_pi_div_two`, `Real.cos_pi_div_six`); control `8 * √3` rejected | n/a |

Consequence under STYLE §6.3 (a constant lane is `beside` when a mixing
sibling has a pinning statement for every outcome): 17 band-9 lanes should be
`beside`, not `none` (the 16 verdict lanes and unit_short_boundary). The 6
lanes that stay `none` are equiangular_check, equilateral_boundary,
perpendicular_transversal, near_boundary_projection, construct_parallel_copy
and reject_non_special_angles.

### 3.2 Other bands (13 `none` lanes in mixed stages)

Worker A3b ran these checks; I re-ran three of them myself (`z_top`,
`dom_bal`, `lte_formula_shadow`: exit 0 each). Files: `/tmp/claude-1000/a3/nt/`.
Each sibling was checked on 1-2 instances, not on a 20-draw probe.

| lane | old reason | draws (seeds 1-400) | verdict | evidence | tokens |
|---|---|---|---|---|---:|
| 15.5 domino_coloring_obstruction | "possible" unpinned: equal colour counts are necessary, not sufficient; no region | 131 draws, 2 answers, modal 0.87 (`not possible`), 3 templates; the generator sets `possible = (b == w)` from two drawn counts | old **D**, and worse than the note says: the DSL answer `possible` is wrong in general. `dom_bal.lean` proves the region {(0,0),(0,3)} (1 black, 1 white) has no domino tiling (exit 0). Sib **S** with an explicit region: tiling as a `Finset ((ℤ × ℤ) × Bool)` of anchors, pairwise disjoint, `biUnion` = region. pos 4×4 minus two cells (witness + `decide +kernel`), neg 8×8 minus opposite corners (colour count via `card_biUnion`); flips and a wrong count rejected. Limit: a "not possible" draw must be colour-imbalanced | 418 / 1,017 |
| 16.12, 23.4 n_equals_one | fold into phi_tau_sigma | 100/100 constant; its 6 templates are exactly phi_tau_sigma's | **D** (duplicate slice), note right. The phi_tau_sigma template at n = 1 checks (`n1.lean`); controls φ=0, τ=2, σ=2 rejected. The fold needs an n = 1 trace line in the phi_tau_sigma shape | 99 |
| 16.17, 23.6 lte_invalid | the "applies" outcome has no DSL answer to pin | 97/97 constant, 3 templates, all draws have p ∤ b − 1 | old **D**, sib **S** as a hypothesis-check polarity: neg `¬ (Nat.Prime 7 ∧ Odd 7 ∧ 7 ∣ 10 - 1 ∧ ¬ 7 ∣ 10)`, pos the same hypotheses plus the LTE value; `decide +kernel`, flips rejected. Warning: the formula-value form is NOT equivalent to the verdict: the LTE equation still holds numerically in 33/97 invalid draws (`lte_formula_shadow.lean`, 0 = 0 + 0, exit 0). The blocker is a label ruling (may the sibling emit a positive label; STYLE A.1 C-13), not Lean | 165 / 128 |
| 16.17, 23.6 zero_reject | only value-bearing form is the junk value `padicValNat p 0 = 0` | 100/100 `undefined`, 8 templates, p ∈ {2, 3, 5} | **old reason false.** `emultiplicity 5 (0 : ℕ) = ⊤ := by exact emultiplicity_zero 5` exits 0 (also p = 2, 3); hole ⊤ in pinning position 1; controls 0 and 1 rejected. The finite outcome of a mixing sibling pins too: `emultiplicity 5 (200 : ℕ) = 2` via `emultiplicity_eq_coe` and `decide +kernel`; controls 1 and 3 rejected. Avoid `multiplicity p 0` (junk value 1). Two proof texts, so one template per verdict (STYLE §5.3); the comparator must read `undefined` as ⊤. Old **D** (constant), sib **S** | 87 / 107 |
| 23.10 prime_3_mod4_obstruct | answer is the stated prime | 100 draws, 6 answers (modal 0.20), answer in question 100/100 | **D** (real copy: the question says "prime p=43", the answer is 43). The honest version exists as the record lane factor_3mod4_obstruct (`f43.lean` exit 0, control {19} rejected); fold in, keeping prime n a minority | 124 |
| 23.10 residue_sum_obstruct | answer is the stated residue | 94 draws, 3 answers (modal 0.66), answer in question 94/94 | **D** (real copy). In-lane Lean cannot pin it: `¬ ∃ x y : ZMod 8, x^2 + y^2 = 6` exits 0 and so does 7. Fold into the record lane obstruct | n/a |
| 27.2 on_circle | label fixed by point names O, r² | 81 draws, 1 answer, 81 questions, every cert `expected:true` | old **D**, sib **S** (polarity, truth drawn): `dist P O ^ 2 = 29` and `≠`; both exit 0, flips rejected. Could fold into 27.6 | 171 / 173 |
| 27.2 foot | label fixed by names Q, F | 79 draws, 1 answer | old **D**, sib **S**: coordinate dot/cross form as the on_line records; both polarities exit 0, flips rejected | 261 / 265 |
| 27.2 midpoint | label fixed by name M | 72 draws, 1 answer | old **D**, sib **S**: `M = midpoint ℝ A B` and `≠`; both exit 0. Do not merge into the A, B, P template (a midpoint is also "between": hidden precedence) | 176 / 203 |
| 27.3 angle_invariance | label fixed by u2, v2 | 120 draws, 1 answer, all `expected:true` | old **D**; sib pos **S** (`(2:ℤ) • Complex.orientation.oangle u2 v2 = (2:ℤ) • … u v`, 390 tokens; flip and wrong scale rejected; needs a `[Fact (Module.finrank ℝ ℂ = 2)]` binder, a STYLE question); sib neg **H**: only a special case proved; general fallback is the shadow cross(u,v)·dot(u2,v2) = dot(u,v)·cross(u2,v2), whose equivalence to the angle claim is not proved | 390 / n/a |


### 3.3 Scan of every other `none`/`beside` note in bands 9-30 that claims Lean cannot state the lane

| lane | note claim | my verdict |
|---|---|---|
| 16.18 choose_* (4 lanes) | route name, no statement pins it | correct. **D**: the task word fixes the route in 100% of draws; route choice is RL |
| 23.7 *_descent (4 lanes) | premise `x² = p y²` has no positive solution, so every statement of `y'` is vacuous | correct. Seed 1: "Apply the even descent gate to y=10 (multiplier 2) and give the smaller y'." The object does not exist. **N** (mathematical reason) and D |
| 24.9 core | answer is the negated target, false under the hypothesis | correct. **D**: the answer is a proof-step declaration, not a claim |
| 25.4 core | NNF spelling not pinned (`raw ↔ P` proves for any P of the same truth value) | correct. **N**: Lean propositions are compared by truth, not by spelling |
| 27.9 ptolemy, stewart | route name | correct. **D** (1 answer per lane) |
| 27.10 core | theorem name fixes the sign | correct. **D** (copy: "menelaus" gives −1) |
| 16.16/23.11 parity_reject, mod3_reject, mod4_reject (beside) | constant verdict; a find-all sibling pins both outcomes | **status wrong, not the Lean claim.** These lanes share all 8 question templates with `bounded_unique` (a record lane). The old question is already a find-all question. The beside bodies (`{…} = ∅`) kernel-check on all 14 distinct old instances (`b1616/sweep.lean`, 14/14; 3 solvable controls rejected by `omega`). They can be `record` on the old question. The remaining curriculum defect (the bases name the verdict, B-E7) does not block the record |
| 16.17/23.6 p2_odd_exponent_invalid (beside) | constant verdict; DSL answer wrong for the valuation template | correct: seed 11 asks the finite valuation `v₂(25⁹ − 1) = 3` and the DSL answers `LTE invalid`. D in the old lane |
| other beside rows (16.9-16.15, 23.1-23.3, 23.5, 23.9, 23.12, 24-26) | defects in the old question | not re-derived one by one; none claims Lean cannot state the sibling |

## 4. M-9

### 4.1 When the phrase can carry answer information

A record is `Q + phrase → body → guess`. The phrase can predict the answer
beyond the question only when the answer is not already a function of the
question surface. The contract requires that it is. So the only way a `none`
lane can create a label leak is when it shares a question template with a
`record` lane, and the lane is decided by a computed property of the numbers.
Where the question template alone names the lane, the phrase adds nothing: the
effect is a gap in the question distribution of the Lean channel (a Lean
question never comes from that template), not a leak of the answer.

Template scan (numbers and query verbs masked, point names kept), seeds 1-400:

| stage | none/beside lanes | templates shared with a record lane |
|---|---|---:|
| 9.1-9.7 | 23 none | 0 |
| 15.5, 23.10, 27.2 (on_circle, foot, midpoint), 27.3 | 5 none | 0 |
| 16.12, 23.4 | n_equals_one (none) | 6 each, with phi_tau_sigma |
| 16.16, 23.11 | parity/mod3/mod4_reject (beside) | 8 each, with bounded_unique |
| 16.17, 23.6 | p2_odd_exponent_invalid (beside) | 8 each, with p2_lte |
| 16.17, 23.6 | lte_invalid, zero_reject (none) | 0 |

(27.2 on_line and between share 12 templates with each other; both are
records, so no gap.)

### 4.2 After the siblings

- Band 9: the siblings carry both verdicts under one template with Lean for
  both (§3.1). No gap in any sibling group. The old lanes stay without tool
  records, but their templates are private.
- 16.12/23.4: n_equals_one is the n = 1 slice of phi_tau_sigma's templates.
  Folding it in closes the gap (see §3.2 for the Lean check at n = 1).
- 16.16/23.11: make the three reject lanes `record` on the old question
  (14/14 bodies check). The gap disappears with no curriculum change.
- 16.17/23.6: p2_odd_exponent_invalid shares all 8 templates with p2_lte,
  and every p2_lte draw (109/400) sits on those templates. In the DSL channel
  the odd-exponent share on those templates is 94/203 = 46%. In the Lean
  channel it is 0%. The deciding property is the exponent's parity, which the
  model must compute. This is the one group where a Lean phrase is a shortcut
  feature ("Lean phrase → compute the value, skip the parity gate"). The B-A3
  sibling (value at every parity) fixes it in the sibling stage, not in the
  old stage.

So after the siblings, one group in bands 9-30 keeps a lane with no tool
while a template-mate has one: 16.17/23.6 in the old stage.

### 4.3 Options

| option | what it costs | what it fixes |
|---|---|---|
| A. Accept and measure at eval | nothing now. Add an eval probe: Lean-phrased copies of the gap lanes' questions (16.17/23.6 odd exponents; band-9 old verdict templates), `answer_acc` versus the DSL phrasing | measures the shortcut instead of guessing |
| B. Whole-stage rule (the bands 31-84 rule applied per stage) | removes 59 record lanes, 3,625 of 6,000 draws in the 15 mixed stages | removes every gap, but mostly gaps that carry no information (§4.1) |
| B'. Group = shared template (recommended form of the rule) | 16.17/23.6: p2_lte loses its old-stage Lean variant (109/400 draws each); the sibling keeps both parities under Lean | removes the one real gap |
| C. Shadow for the gap lanes | for constant lanes a shadow is a copy of the template (STYLE §6.2 theater) | nothing |

Recommendation: B' plus A. Define the §6.1 group as "lanes that share a
question template", measured by the template scan above, in bands 9-30 as in
31-84. Apply it to 16.17/23.6 only. Turn 16.16/23.11 reject lanes into
`record`, fold n_equals_one, and move the 17 band-9 lanes to `beside` with
the siblings of §3.1. Keep the eval probe (option A) for the old band-9
templates, which cost nothing to measure.

## 5. Which coverage notes were wrong

- `band-09-geometry/foundations-strategy.md`: rows 9.1 validate_triangle_sum,
  reject_triangle_sum, 9.2 same_side_converse, converse_parallel_check, 9.3
  validate_isosceles_angles, 9.4 validate_altitude (the Lean claim); the
  status `none` for all 16 verdict lanes and unit_short_boundary (should be
  `beside`); §6.3 "Valid polarity" and "Converse" paragraphs; §8 B-2
  ("Without one, the sibling's tool channel carries only the reject label");
  §11 "no rational witness" (true, irrelevant).
- `band-16-23-number-theory/diophantine.md`: 16.16/23.11 parity_reject,
  mod3_reject, mod4_reject (can be `record` on the old question).
- `band-16-23-number-theory/arithmetic-functions.md`: 16.17/23.6 zero_reject
  ("the only value-bearing Lean form states the junk value"; false,
  `emultiplicity p 0 = ⊤`). lte_invalid: the reason is a label ruling, not a
  Lean limit.
- `band-15-combinatorics/strategy.md`: 15.5 note is right that the old lane
  is unpinnable, but it misses that the DSL answer `possible` is wrong in
  general, and that an explicit-region sibling is statable both ways.
- Notes confirmed right: 16.12/23.4 n_equals_one (fold), 23.10 both lanes
  (copies), 27.2 and 27.3 (label fixed by names), and the §3.3 rows marked
  correct.
- STYLE §6.1 "It is not a tell, because no other tool carries the missing
  verdict": wrong as a general rule (16.17/23.6), right for private templates.
  STYLE §6.3 "Band 9 single-verdict lanes are `none` on this rule": wrong,
  the rule gives `beside`.

## 6. Not verified

- Seeds above 400 and difficulties other than 1.0.
- The band-9 sibling questions are my wording; no sibling generator exists.
  The instances are the old draws (valid draws for the positive polarity,
  reject draws for the negative), except 9.4-9.6 valid draws, where the old
  question gives no areas or sides and I chose them (9.5: `EF = 100·den`,
  `BC = r·EF`; 9.6: `S2 = 100·den`, `S1 = b·S2`).
- No record was run through `lint_records.py`. Hypothesis numbering and the
  `haveI` lines in the 9.2 converse proof are not reviewed against STYLE §5.2.
- The ∀-form verdicts (9.7, the ¬∃ forms) are non-vacuous because the
  premises are satisfiable. I argued this from the construction of §2; I did
  not prove the scaled 30°-60°-90° existence in Lean, and I wrote no
  uniqueness proof `∀ v, S v → v = v₀` for any value lane.
- The 9.5 and 9.4 existence statements do not assert nondegeneracy
  (`AffineIndependent`) for the witnessed triangles. The witnesses are
  nondegenerate, but the statement does not say so.
- The 9.2 parallel encoding is the signed scalar (`x > 0`) of geometry C-08,
  not `AffineSubspace.Parallel`. With the same-side hypothesis the two are
  equivalent; I did not prove that equivalence.
- Token counts are single representative records, not the lane maximum.
- The 3,625-draw cost of option B counts draws, not records or tokens.
