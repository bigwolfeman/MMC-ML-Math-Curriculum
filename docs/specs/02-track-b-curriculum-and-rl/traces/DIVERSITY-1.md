# DIVERSITY-1: how diverse is the tool-record corpus?

Investigator: DIV, 2026-09-26. Status: measurement, not a ruling. No family
file, STYLE.md or script was changed. No Lean was run.

Question from the maintainer, after the two band-9 exemplars (9.1 valid, 908 record
tokens, about 680 of them a construction lemma; 9.1 reject, 224 tokens,
`rintro` and one `linarith`): "The 2nd trace is better. My concern now is
about diversity." This file puts numbers on that concern.

## 0. Summary

Terms used in this file:

- **Constant share** of a lane: the share of body tokens (SmolLM2 tokens)
  that align, token for token, with a token in every other record of the
  same lane (difflib alignment, no junk heuristic). A verdict lane is also
  split by verdict label, because its two verdicts have two different
  proofs.
- **Ceremony lane**: constant share of 0.80 or more. This is the root
  CLAUDE.md DSL threshold, applied to the tool body.
- **Skeleton**: the text with every number replaced by `#` and every
  instance name (1 to 4 capital letters, or one small letter) replaced by
  `@`.
- **Fixed-text lane**: all records of the lane have one body skeleton. Only
  the numbers and names change.
- **Instance**: the tuple of numbers in the spun question plus the DSL
  answer. A spin that changes only words is the same instance.

Headline numbers (1,056 records: 849 admissible `sampler` + 207 `beside`, in
400 lanes, 169 substages, 18 bands):

1. **The corpus is mostly fixed text.** 235 of 345 lanes with 2 or more
   records are ceremony lanes (constant share 0.80 or more). The
   token-weighted constant share is 0.80 overall, 0.87 for admissible
   records. 188 lanes are fixed-text lanes. In those lanes the numbers and
   names are 25% of the body tokens and fixed text is 75%.
2. **The tool channel is less diverse than the DSL channel at the same
   seeds.** Over the 283 admissible lanes with 2 or more records, the tool
   body is more constant than the DSL trace of the same seeds in 227 lanes
   (median constant share 0.89 against 0.77). The DSL trace has more
   distinct skeletons in 61 lanes, the tool body in 12, and they are equal
   in 210.
3. **Band 9 is the worst case for long fixed text.** Each "valid" verdict
   record carries 690 to 940 constant tokens (9.1, 9.2, 9.3, 9.5). The
   14-line construction block (629 tokens) is the same text in 9.1 and 9.3.
   The five 9.4 value lanes have one identical body skeleton, with a
   251-token proof that does not change. In the draw stream, about 68% of a
   band-9 tool body is proof text that is the same in every record of its
   lane (about 190 of 283 tokens per draw).
4. **Many lanes have a very small instance space.** 118 of 400 lanes have
   fewer than 50 distinct instances in seeds 1-4,000 (179 lanes in seeds
   1-400, but many of those have few draws only). 55 lanes have fewer than
   10. They are in bands 9 (19 lanes), 16 (22), 23 (26), 15 (15), 24-26 (20)
   and 8 (7).
5. **Bands 16 and 23 repeat each other.** 26 of the 41 band-23 lanes share
   a body skeleton with the band-16 lane of the same name. This is the known
   wrapper defect (band 23 stages are band 16 generators with a new stage
   id), now copied into the tool channel.
6. **The Lean vocabulary is narrow per band.** The whole corpus uses 46
   tactics and 336 distinct lemma or constant names. But band 13 uses 4
   lemma names (`sq_nonneg` in 40 of 60 records), band 24 uses 8, band 65
   uses 12, and 10 tactics make 71% of all tactic uses. Band 9 alone gives
   133 of the 336 names.
7. **Some techniques are absent or nearly absent.** `calc`: 0 records.
   `gcongr`: 4. `induction`: 13. Limits and filters: 7. `by_contra` and
   other contradiction forms: 30. One-line `decide +kernel` is the whole
   proof of 130 records (18% of Lean records; 40 of 89 in band 15).
8. **The question side is narrow in the middle bands.** Median question
   skeletons per lane (seeds 1-4,000): 3 in bands 8 and 15, 4 in band 16,
   5.5 in band 9, 8 in bands 23-26. 87 lanes have 3 question skeletons or
   fewer. The tool phrase (87 phrases, 2 positions) multiplies the surface
   about 10 times, but it carries no math.

The contract check (§7) found no lane where one question maps to two body
shapes by chance. In 22 lanes one question skeleton maps to two or more body
skeletons, and in every case the records have different answers (verdict,
or number of solutions), so the value decides the shape. That is
instance-determined, which the contract allows. It does mean that in verdict
lanes the first different token of the signature (`∃` or `¬ ∃`) is the
answer.

## 1. Method

- Corpus: every ` ```record ` and ` ```lane ` block of the 19 family files
  at `HEAD` (`b17c3f3`), read with `git show`, because A1b edits
  `scripts/trace_design/` in the working tree. Parsers are the committed
  `lint_records.py` and `lanes.py`. The phrase bank is the committed
  STYLE.md v2 bank (45 Python, 42 Lean).
- Check: all 849 sampler records match the live draw of their seed
  (question after the phrase is removed, and lane): 849/849.
- Draws: `generate(difficulty=1.0, _rng=Random(seed))`, spin, format, as
  `sample_stage.py` does, for all 169 substages. Seeds 1-400 keep the full
  text (question, DSL trace, answer). Seeds 1-4,000 keep counts only
  (instances, answers, question skeletons, DSL skeletons). Beside lanes use
  the draws of the old stage, because no sibling generator exists yet.
- Tokenizer: SmolLM2-135M with the formatter's special tokens and
  `<|tool|>`, `<|/tool|>`, built by `sample_stage.build_tokenizer`.
- All runs: `./.venv/bin/python`, CPU, `OMP_NUM_THREADS=1`, under
  `flock /tmp/olympiad-phaseB-local.lock` and the sampler lock. Total CPU
  time about 2 minutes.
- Tactics: the first word of each tactic segment (split on `;` and `<;>`,
  focus dots removed) and every word after `by`. Lemma or constant names:
  identifiers with a `.` or an inner `_`, tactic names removed, `hN.foo`
  counted as `.foo`. Single-word lemmas (`rfl`, `trivial`) are not counted.
- Scripts and pickles: `/tmp/claude-1000/div/` (scratch, not in the repo):
  `load.py`, `draws.py`, `draws4k.py`, `analyze.py`, `full.py`,
  `rep*.py`, `b9.py`.

## 2. Constant text per lane (item 1)

| scope | lanes | lanes with n≥2 | constant share (token-weighted) | ceremony lanes | fixed-text lanes | fixed text in fixed-text lanes |
|---|---:|---:|---:|---:|---:|---:|
| sampler, Lean | 232 | 211 | 0.88 | 174 | 109 | 0.80 |
| sampler, Python | 72 | 72 | 0.75 | 22 | 53 | 0.62 |
| beside, Lean | 74 | 40 | 0.53 | 21 | 13 | 0.79 |
| beside, Python | 22 | 22 | 0.85 | 18 | 13 | 0.71 |
| all | 400 | 345 | 0.80 | 235 | 188 | 0.75 |

Beside Lean looks more diverse only because its 40 lanes are mostly verdict
lanes with one record per verdict, and the two verdicts have different
proofs. Split by verdict label, the same records are 0.79 to 0.99 constant
(table below).

Verdict classes (records pooled per stage and verdict label):

| stage | verdict | records | constant tokens | mean body tokens |
|---|---|---:|---:|---:|
| 9.1 | valid triangle angles | 2 | 847 | 858 |
| 9.1 | reject triangle claim | 2 | 168 | 174 |
| 9.2 | parallel | 4 | 690 | 874 |
| 9.2 | not parallel | 4 | 524 | 561 |
| 9.3 | consistent isosceles angles | 2 | 937 | 948 |
| 9.3 | reject isosceles claim | 2 | 199 | 204 |
| 9.5 | valid correspondence | 2 | 694 | 718 |
| 9.6 | consistent equal heights | 2 | 382 | 398 |
| 27.15 | ¬cyclic(ABCD) ∧ ¬tangent(A,⊙O) | 2 | 314 | 324 |
| 15.5 | reachable | 2 | 179 | 188 |

The largest constant proofs of value lanes (proof lines only, signature
excluded):

| lane | records | proof tokens | constant proof tokens |
|---|---:|---:|---:|
| 66.2 cubic_convex_region | 2 | 330 | 290 |
| 16.14 next_solution | 2 | 311 | 286 |
| 66.2 concave_quadratic_not_convex | 2 | 298 | 283 |
| 65.4 cubic_boundary_interior_min | 2 | 265 | 260 |
| 66.5 box_projection | 2 | 256 | 252 |
| 9.4, five lanes, one text | 2-3 each | 251 | 251 |
| 9.7 construct_equilateral_altitude | 3 | 249 | 246 |
| 15.4 generating_function_two_coin_partitions | 3 | 248 | 240 |

97 Lean lane or verdict groups have 100 or more constant proof tokens; 22
have 200 or more (9 of them in band 9).

Lines that repeat across lanes (skeleton of a whole line, `import` and
`open` lines excluded): lines that occur in 3 or more lanes are 25.6% of all
body tokens; in 10 or more lanes, 7.1%. The most frequent are `decide
+kernel` (74 lanes), the band 65/66 `refine ⟨⟨⟨-#, by norm_num, by
norm_num⟩, ?_⟩, ?_⟩` frame (16 lanes) and its `rintro` line (14 lanes), the
quadratic `print(sympy.solve(...))` line (13 lanes), and the band-9
`nlinarith [...Pythagoras iff...]` line (5 lanes, 172 tokens each).

**Why the constant share is high, and when that matters.** STYLE §4.4 and
§8.4 give each lane one template. A lane whose proof is correct for every
instance is by design a fixed text with number slots. So a high constant
share is not a defect by itself: `print(967 * 921)` is 55% fixed and is the
right program. It matters when the fixed text is long, because then each
record spends hundreds of full-weight tokens on text the model sees in the
same form every time, and the part that depends on the question is a few
numbers in the signature. The band-9 valid records are the extreme case:
about 99% of 850-940 tokens is the same in every record of the class.

## 3. Skeleton diversity (item 2)

| scope | records | lanes | body skeletons | signature skeletons | proof skeletons |
|---|---:|---:|---:|---:|---:|
| all | 1,056 | 400 | 500 | 471 | 311 |
| sampler | 849 | 304 | 415 | 386 | 248 |
| beside | 207 | 96 | 98 | 98 | 78 |
| Lean | 739 | 306 | 428 | 414 | 239 |
| Python | 317 | 94 | 72 | 57 | 72 |

Per lane: 243 of 400 lanes show one body skeleton in all their records, 111
show 2, 46 show 3 or more. For Lean, "signature" is the `theorem t` line and
"proof" is the lines after it. For Python, "signature" is the `print` line.

Per family file: `band-02-arithmetic/multiplication.md` has 1 body skeleton
in 25 records and 10 lanes (`print(# * #)`). `band-04-decimals` has 7 in 60
records and 19 lanes (one per operation). `band-16-23/theorem-families.md`
has 3 proof skeletons in 54 records and 30 lanes. `band-32/linear-algebra-1.md`
has 2 proof skeletons in 36 records.

51 groups of lanes (142 lanes) have exactly the same set of body skeletons as
another lane: the 10 multiplication lanes, 7 quadratic lanes, 4 decimal
lanes per operation, the five 9.4 value lanes, the 16.x/23.x pairs, the three
8.4 threshold lanes and the three 23.3 lanes.

## 4. Vocabulary (item 3)

Lean (739 records, 4,519 tactic uses):

| scope | records | tactics | top-10 share | entropy (bits) | Gini | lemma names | lemma top-10 share | lemma entropy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 739 | 46 | 0.71 | 4.37 | 0.67 | 336 | 0.23 | 7.53 |
| sampler | 598 | 39 | 0.74 | 4.25 | 0.63 | 209 | 0.30 | 6.82 |
| beside | 141 | 41 | 0.69 | 4.38 | 0.61 | 187 | 0.24 | 7.02 |
| band 9 | 148 | 24 | 0.87 | 3.42 | 0.64 | 133 | 0.38 | 6.20 |
| band 13 | 60 | 12 | 0.98 | 3.03 | 0.47 | 4 | 1.00 | 0.73 |
| band 15 | 89 | 19 | 0.88 | 3.54 | 0.53 | 66 | 0.53 | 5.37 |
| band 16 | 56 | 23 | 0.74 | 4.13 | 0.41 | 12 | 0.93 | 3.47 |
| band 23 | 56 | 28 | 0.71 | 4.22 | 0.49 | 17 | 0.78 | 3.84 |
| band 24 | 41 | 15 | 0.89 | 3.50 | 0.41 | 8 | 1.00 | 2.60 |
| band 25 | 28 | 20 | 0.87 | 3.59 | 0.54 | 18 | 0.77 | 3.75 |
| band 26 | 23 | 24 | 0.75 | 4.13 | 0.44 | 16 | 0.77 | 3.83 |
| band 27 | 36 | 8 | 1.00 | 2.41 | 0.47 | 11 | 0.99 | 2.92 |
| band 32 | 69 | 12 | 0.96 | 3.38 | 0.28 | 21 | 0.72 | 4.14 |
| band 65 | 44 | 18 | 0.96 | 3.18 | 0.61 | 12 | 0.97 | 2.72 |
| band 66 | 47 | 17 | 0.88 | 3.62 | 0.44 | 39 | 0.63 | 4.63 |
| band 71 | 42 | 23 | 0.78 | 3.94 | 0.49 | 42 | 0.39 | 5.27 |

Tactic counts, all records: `norm_num` 544, `have` 521, `rw` 352, `rintro`
325, `linarith` 311, `decide` 267, `refine` 266, `simp` 247, `nlinarith`
210, `omega` 175, `intro` 160, `subst` 158, `constructor` 156, `ext` 137,
`exact` 123. Used 3 times or fewer: `all_goals`, `rwa`, `split_ifs`, `zify`,
`left`, `right`, `convert`.

Most used lemma names: `sq_nonneg` 153, `EuclideanGeometry.angle_comm` 125,
`Set.mem_setOf_eq` 75, `.angle₁₂₃_eq_pi` 62, `Set.mem_singleton_iff` 57,
the Pythagoras iff lemma 54, `Fin.sum_univ_two` 45. Statement-side names: 37
in all (`Finset.range` 46, `o.areaForm` 41, `Module.finrank` 34).

Python (317 records): 20 distinct called names. `print` 317, `Fraction` 171,
`sympy.symbols` 75, `range` 72, `sympy.solve` 64, `sympy.Matrix` 47; the top
10 are 91% of calls. Per band: band 2 uses `print` only, bands 3 and 4 use
`Fraction` only, band 6 uses `sympy.solve` only, band 8 uses 12 names, band
32 uses 7. Constructs by record: conditional expression 74, comprehension 55
(generator 33, set 22), `%` 56, `//` 15. No loop, `def` or `lambda`
(STYLE §4.3 bans them). Python appears only in bands 2-8 and 32 (the band
tool rule gives bands 9-30 to Lean).

## 5. Technique coverage (item 4)

Multi-label count of Lean records per band (a record can have several
labels):

| technique | 9 | 13 | 15 | 16 | 23 | 24 | 25 | 26 | 27 | 32 | 65 | 66 | 71 | all |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| records | 148 | 60 | 89 | 56 | 56 | 41 | 28 | 23 | 36 | 69 | 44 | 47 | 42 | 739 |
| decide | 0 | 8 | 71 | 35 | 35 | 13 | 13 | 12 | 4 | 36 | 0 | 0 | 0 | 227 |
| omega | 0 | 0 | 35 | 12 | 18 | 12 | 17 | 2 | 0 | 0 | 0 | 0 | 21 | 117 |
| norm_num | 31 | 52 | 0 | 6 | 12 | 5 | 2 | 3 | 30 | 22 | 44 | 43 | 42 | 292 |
| linarith | 138 | 12 | 0 | 2 | 1 | 6 | 2 | 2 | 5 | 11 | 13 | 9 | 15 | 216 |
| nlinarith, positivity | 29 | 40 | 0 | 12 | 8 | 2 | 2 | 3 | 0 | 0 | 19 | 30 | 16 | 161 |
| simp family | 25 | 0 | 40 | 8 | 1 | 13 | 17 | 11 | 5 | 26 | 25 | 33 | 8 | 212 |
| ring, field_simp, linear_combination | 33 | 9 | 2 | 2 | 8 | 9 | 2 | 6 | 0 | 0 | 6 | 7 | 9 | 93 |
| rw chain (2+ rewrites) | 39 | 0 | 0 | 0 | 0 | 1 | 0 | 4 | 0 | 13 | 0 | 2 | 15 | 74 |
| witness, construction | 16 | 60 | 22 | 4 | 11 | 14 | 4 | 6 | 6 | 15 | 44 | 35 | 28 | 265 |
| destructure (rintro, obtain, rcases) | 32 | 60 | 22 | 15 | 17 | 17 | 20 | 9 | 5 | 12 | 44 | 31 | 8 | 292 |
| case split (interval_cases, fin_cases, by_cases) | 14 | 0 | 5 | 6 | 6 | 12 | 16 | 8 | 0 | 12 | 2 | 6 | 0 | 87 |
| induction | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 4 | 13 |
| contradiction (by_contra, absurd, exfalso) | 0 | 0 | 10 | 2 | 1 | 0 | 3 | 2 | 0 | 0 | 0 | 0 | 12 | 30 |
| calc | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| gcongr, mono | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 |
| ext, funext | 6 | 0 | 9 | 13 | 8 | 0 | 2 | 2 | 0 | 23 | 41 | 31 | 0 | 135 |
| subst | 0 | 0 | 0 | 6 | 3 | 1 | 0 | 0 | 22 | 29 | 44 | 45 | 4 | 154 |
| cast tactics (push_cast, zify, exact_mod_cast) | 0 | 0 | 0 | 2 | 3 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 19 | 26 |
| filter, limits | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 7 |
| Finset sum or product | 0 | 0 | 21 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 8 | 33 |

Whole proof is one kind of step: `decide +kernel` alone 130 records (band 15:
40, 32: 29, 23: 26, 16: 25), `subst` then evaluation 52, `linarith` alone 25
(band 9), `norm_num` alone 9. 523 records are multi-step.

Absent or near absent in the whole corpus: `calc` (0), `gcongr` (4), strong
or ordinary `induction` (13), limits (7), contradiction forms (30), `conv`,
`push_neg` (banned), `Finset.sum_*` rewriting outside band 15, and any
proof that uses a Mathlib inequality theorem by name (AM-GM,
Cauchy-Schwarz): band 13 proves every inequality with `nlinarith` and
`sq_nonneg` hints.

Per band, the technique profile is close to one shape: band 9 is `linarith`
angle arithmetic (138 of 148), band 13 is witness plus `nlinarith` (60 and
40 of 60), band 15 is `decide` (71 of 89), bands 65 and 66 are one witness frame (witness in 44 of 44 and 35 of
47 records).

## 6. Instance and question diversity (items 5 and 6)

Instance space per lane, seeds 1-4,000, difficulty 1.0:

| band | lanes | lanes <50 instances (1-4,000) | lanes <50 (1-400) | lanes <10 (1-4,000) |
|---|---:|---:|---:|---:|
| 2, 3, 4 | 34 | 0 | 0 | 0 |
| 6 | 21 | 0 | 3 | 0 |
| 8 | 31 | 7 | 15 | 4 |
| 9 | 60 | 19 | 57 | 14 |
| 13 | 16 | 4 | 4 | 0 |
| 15 | 28 | 15 | 16 | 6 |
| 16 | 33 | 22 | 25 | 11 |
| 23 | 41 | 26 | 31 | 18 |
| 24 | 14 | 8 | 8 | 0 |
| 25 | 13 | 7 | 7 | 0 |
| 26 | 14 | 5 | 6 | 1 |
| 27, 32, 71 | 47 | 0 | 0 | 0 |
| 65 | 23 | 1 | 1 | 0 |
| 66 | 25 | 4 | 6 | 1 |
| all | 400 | 118 (79 sampler, 39 beside) | 179 | 55 |

The 1-400 count overstates the problem for lanes with few draws (a lane that
gets 47 of 400 draws cannot show 50 instances). The 1-4,000 count is the
instance space. The smallest spaces: 9.7 unit_short_boundary 1, 23.3
incompatible_graph 1, 9.3 near_flat_vertex 2, 26.9 even_descent 2, 23.12
residue_then_descent 2; 9.1 near_degenerate_angle, 9.4 equal_segment_boundary,
9.4 validate_altitude and reject_altitude_claim, 9.6 equal_base_boundary 3
each; the five 9.4 value lanes 3 to 5 each. The proof-machinery `core`
lanes (24.1, 24.3, 24.4, 24.5, 24.7, 25.1, 25.3, 25.7, 25.9, 26.3) have 11 to
40 instances although every one of 4,000 draws lands on them. Many
`*_boundary` and `near_*` lanes are small by design (a degenerate edge case);
the `core` lanes and the 9.4 lanes are not.

Answers: 169 of 400 lanes have fewer than 10 distinct DSL answers. Most are
verdict or label lanes where the lane name fixes the label (for example 8.4
threshold_accept is always `yes`). That is a separate RL concern (answer
copyable from the lane) and is not measured further here.

Question skeletons per lane (seeds 1-4,000): median 8. 87 lanes have 3 or
fewer, 134 have 5 or fewer. Band medians: 2: 36, 3: 108, 4: 36, 6: 16, 8: 3,
9: 5.5, 13: 16.5, 15: 3, 16: 4, 23: 8, 24-26: 8, 27: 74, 32: 358, 65: 24,
66: 60, 71: 1,543 (71 writes varied formulas into the question). With the
tool phrase and its position (seeds 1-400) the median is 93 per lane, so the
phrase gives about 10 times the surface variety, all of it outside the math.

## 7. Contract check: diversity across questions, not within one

Diversity that the contract allows comes from different questions. Two
bodies for one question is a non-unique target. I tested the second case in
the exemplars: 22 lanes (26 cases) have one question skeleton with two or
more body skeletons. In all 26 cases the records have different answers
(verdict labels, a different number of solutions, a sign case), so the body
shape follows from the instance values. None shows two shapes for the same
answer. With a median of 2 records per lane this is weak evidence: it
cannot show that a lane is free of a hidden choice, only that the exemplars
do not show one. The detector that Spec 02 asks for (same question, different
trace shape, over the full stream) still does not exist.

Consequence for the levers in §9: a lever may add a lane, a statement
framing or an instance-determined branch. It may not give one lane two
proofs to choose from at random.

## 8. Tool channel against the DSL channel (item 7)

| measure | tool body | DSL trace |
|---|---:|---:|
| median constant share, same seeds (283 admissible lanes, n≥2) | 0.89 | 0.77 |
| lanes where this channel is more constant | 227 | 56 |
| distinct skeletons, same seeds, summed over the 283 lanes | 478 | 552 |
| lanes with more skeletons in this channel | 12 | 61 |
| median body or trace tokens | 104 (Lean 162, Python 34) | 108 |

The DSL constant share over 20 seeds has median 0.76. Over only 2 seeds it
is 0.10 higher (median of the per-lane difference). The tool numbers are
from a median of 2 records, so they carry the same upward bias; the paired
comparison above uses the same seeds in both channels and is fair.

Median constant share per band, same seeds in both channels (admissible
lanes with 2 or more records):

| band | 2 | 3 | 4 | 6 | 8 | 9 | 13 | 15 | 16 | 23 | 24 | 25 | 26 | 27 | 32 | 65 | 66 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| tool | 0.56 | 0.81 | 0.71 | 0.85 | 0.74 | 0.97 | 0.88 | 0.94 | 0.88 | 0.87 | 0.88 | 0.90 | 0.99 | 0.88 | 0.69 | 0.95 | 0.94 |
| DSL | 0.61 | 0.16 | 0.48 | 0.76 | 0.65 | 0.87 | 0.72 | 0.77 | 0.74 | 0.88 | 0.92 | 0.90 | 0.96 | 0.86 | 0.54 | 0.82 | 0.81 |

The tool body is more constant than the DSL trace in 11 bands, about equal in
bands 23-27, and less constant only in band 2 (an 11-token body). Band 9 is
narrow in both channels (DSL 0.87). Band 71 has no admissible records.

## 9. Hot spots and levers (item 8)

Each lever respects the contract: it adds questions, lanes or instance
values; it does not randomize a proof for a fixed question. R1 applies: an
old stage is never edited, so a change to a generator's instance range is a
new sibling stage, not an edit. Token figures are body tokens per record,
from this corpus. Work estimates assume the lane-block workflow of STYLE §8
(sibling generator where needed, lane block, 2 or more records, `u`
uniqueness proof, lint, Lean check on the 3070).

| # | hot spot | numbers | lever | cost |
|---|---|---|---|---|
| H1 | Band-9 valid verdict constructions (9.1, 9.2, 9.3, 9.5) | 690-940 constant tokens per valid record; one 629-token block shared by 9.1 and 9.3 | (a) the maintainer's P1 ruling (shorten the lemma in wave 2) lowers the tokens, not the sameness. (b) Add verdict lanes whose existence proof is instance-determined and short: a triangle that is right-angled or isosceles by its given numbers uses a different, shorter witness (the question states the angles, so the case is a function of the question). (c) Move volume to value lanes with different theorems (GEO, `GEOMETRY-VARIANTS-1.md`, in progress). | (a) about −300 to −500 tokens per valid record. (b) 2-4 new lanes, about 200-400 tokens each, about 1 agent day. (c) per GEO. |
| H2 | 9.4: five value lanes, one text | same 251-token proof and same body skeleton in all five lanes; 3-5 instances per lane | New statement framings that need a different proof (Stewart, power of a point, similar-triangle ratio chain), as new sibling lanes; a wider sibling generator (more Pythagorean-triple families) for the instance count. | 3-5 lanes, 150-350 tokens each; sibling generator about 0.5 day. |
| H3 | Bands 16 and 23 duplicate | 26 of 41 band-23 lanes repeat a band-16 body skeleton; 48 of 74 lanes have <50 instances, 29 have <10 | Give the tool variant to one of each 16.x/23.x pair only (an admission choice, no new text). For 23.x, write lanes that do what the band-23 stage adds (composition: `crt_then_euler`, `pell_then_modular`), not the band-16 step again. Widen the instance space in sibling generators (more moduli, more Pell `d`). | dedupe: no tokens, a coverage-table change. Composition lanes: 5-8 lanes, 150-300 tokens. |
| H4 | Proof-machinery `core` lanes, bands 24-26 | 11-40 instances over 4,000 draws, 8 question skeletons, every draw lands on them | Sibling generators with wider parameter ranges; more question frames per lane (question side only). | 1-2 agent days for 10 generators; no new proof text. |
| H5 | Band 13 inequality monoculture | 4 lemma names; `nlinarith` with `sq_nonneg` hints in 40 of 60 records; 0 `calc`, 0 `gcongr` | New lanes whose question names the inequality (naming the method is allowed by the contract): AM-GM by the Mathlib theorem, Cauchy-Schwarz via `inner_mul_le_norm_mul_norm` or its sum form, `gcongr` monotonicity, and a `calc` chain lane where the question lists the steps. | 4-6 lanes, 150-300 tokens each, about 1-2 agent days (Mathlib names must be checked on the 3070). |
| H6 | Bands 65 and 66, one frame | constant share 0.94 and 0.93; lemma top-10 share 0.97 in 65; the `refine ⟨⟨⟨…⟩⟩⟩` frame and `rintro` line in 16 and 14 lanes; long proofs (median 12 tactics) that barely change | Lanes with a different certificate shape: KKT or Lagrange multiplier certificate for a constrained optimum, LP vertex by dual certificate, convexity by `ConvexOn` lemmas instead of a hand frame. | 3-5 lanes, 200-400 tokens. |
| H7 | One-line `decide +kernel` | 130 records (band 15: 40 of 89; 32: 29; 23: 26; 16: 25) | Keep it where the question is a small finite check. Add sibling lanes where the question gives a symbolic `n` or an instance too large to enumerate, so the proof must use a structural fact (`Nat.choose` identities, `Finset.card` lemmas, induction). The size is a property of the question, so the proof shape stays determined. | 4-8 lanes, 100-300 tokens. |
| H8 | Techniques absent corpus-wide | `calc` 0, `gcongr` 4, `induction` 13, limits 7, contradiction 30 | Covered by H5 and H7 for `calc`, `gcongr` and induction. Band 71 (limits) is 42 beside records in 8 lanes; more real-analysis lanes are the lever for filters. | as H5, H7; band 71 about 4 lanes. |
| H9 | Python channel is transcription | 20 call names; bands 2-4 use `print` and `Fraction` only; 10 multiplication lanes have 1 skeleton | No lever needed for diversity: the program is meant to transcribe the question (STYLE §4.3), and a record costs 11-44 tokens. The DSL trace carries the method here. Note it so that a Python body count is not quoted as coverage. | none |
| H10 | Narrow question side | median 3 question skeletons in bands 8 and 15, 4 in 16 | More question frames in sibling stages. A shared spinner bank edit would also change old stages (R1), so the frames go into the sibling generators. | about 0.5 day per band, no body tokens. |

Priority by stream weight: H1 and H2 (band 9 is the largest tool band, 148
records, 44,330 of 153,046 body tokens, and has the longest fixed text),
then H3 and H4 (memorization risk from small instance spaces in 68 lanes of
bands 16, 23 and 24-26), then H5-H7 (technique breadth).

## 10. Per-band table

`const share` is the token-weighted constant share of lanes with 2 or more
records. `ceremony` counts lanes at 0.80 or more over lanes with 2 or more
records. `tactics` and `lemmas` are distinct counts (Python bands: distinct
called names in the `lemmas` column). `q-skel` is the median question
skeleton count per lane in seeds 1-4,000. `DSL const` is the median DSL
constant share per lane over 20 seeds.

| band | tool | lanes | records S/B | med body tok | const share | ceremony | fixed-text lanes | body skel / records | tactics | lemmas | lanes <50 inst | med q-skel | DSL const |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | python | 10 | 25/0 | 11 | 0.55 | 0/10 | 10 | 1/25 | - | 1 | 0 | 36 | 0.20 |
| 3 | python | 5 | 29/0 | 27 | 0.65 | 3/5 | 3 | 7/29 | - | 2 | 0 | 108 | 0.11 |
| 4 | python | 19 | 60/0 | 26 | 0.70 | 1/19 | 18 | 7/60 | - | 2 | 0 | 36 | 0.25 |
| 6 | python | 21 | 26/38 | 39 | 0.84 | 18/21 | 7 | 9/64 | - | 3 | 0 | 16 | 0.71 |
| 8 | python | 31 | 85/28 | 44 | 0.77 | 13/31 | 27 | 27/113 | - | 12 | 7 | 3 | 0.70 |
| 9 | lean | 60 | 114/34 | 252 | 0.74 | 46/60 | 33 | 57/148 | 24 | 133 | 19 | 5.5 | 0.87 |
| 13 | lean | 16 | 60/0 | 128 | 0.86 | 13/16 | 4 | 37/60 | 12 | 4 | 4 | 16.5 | 0.61 |
| 15 | lean | 28 | 87/2 | 98 | 0.87 | 25/28 | 25 | 31/89 | 19 | 66 | 15 | 3 | 0.76 |
| 16 | lean | 33 | 38/18 | 66 | 0.89 | 19/22 | 16 | 30/56 | 23 | 12 | 22 | 4 | 0.82 |
| 23 | lean | 41 | 30/26 | 65 | 0.89 | 12/14 | 10 | 31/56 | 28 | 17 | 26 | 8 | 0.84 |
| 24 | lean | 14 | 39/2 | 111 | 0.79 | 10/12 | 8 | 27/41 | 15 | 8 | 8 | 8 | 0.90 |
| 25 | lean | 13 | 27/1 | 184 | 0.78 | 8/12 | 6 | 20/28 | 20 | 18 | 7 | 8 | 0.90 |
| 26 | lean | 14 | 15/8 | 93 | 0.93 | 5/8 | 5 | 18/23 | 24 | 16 | 5 | 8 | 0.85 |
| 27 | lean | 15 | 33/3 | 165 | 0.84 | 8/12 | 4 | 31/36 | 8 | 11 | 0 | 74 | 0.81 |
| 32 | lean/python | 24 | 95/0 | 77 | 0.64 | 7/24 | 1 | 87/95 | 12 | 21 | 0 | 357.5 | 0.44 |
| 65 | lean | 23 | 42/2 | 275 | 0.94 | 21/21 | 5 | 39/44 | 18 | 12 | 1 | 24 | 0.62 |
| 66 | lean | 25 | 44/3 | 291 | 0.93 | 21/22 | 2 | 42/47 | 17 | 39 | 4 | 60 | 0.69 |
| 71 | lean | 8 | 0/42 | 250 | 0.71 | 5/8 | 4 | 25/42 | 23 | 42 | 0 | 1,542.5 | 0.75 |

Stream-weighted share of the tool body that is proof or program text
constant within its lane (lane weight = its share of the stage's draws,
stages equal, verdict classes 50/50 as an assumption): band 9 0.68 (about
283 body tokens per draw), 13 0.49, 15 0.59, 16 0.44, 23 0.38, 24 0.44, 25
0.57, 26 0.54, 27 0.75, 32 0.39, 65 0.54, 66 0.56, 71 0.43; Python bands
0.57-0.84 of 11-44 tokens.

## 11. What this does not show

- **The corpus is exemplars, not the admitted stream.** The admission code
  that emits one record per draw does not exist. Each lane has a median of 2
  records (55 lanes have 1). Consequences per metric:
  - Constant share (§2): with 2 records it is an upper bound. The DSL
    calibration says 2 records overstate it by about 0.10. Lanes with 1
    record (55) have no value.
  - Skeleton counts (§3): floors. A lane with 2 records shows at most 2
    skeletons.
  - Vocabulary and technique counts (§4, §5): weighted by how many
    exemplars a family author wrote, not by draw frequency. Only §10's
    stream-weighted row uses draw weights, and it assumes one template
    per lane (STYLE §4.4) so that the exemplar's fixed text is the fixed
    text of every draw.
  - Instance and question counts (§6) come from the live generators and do
    not depend on the exemplars. For the 96 beside lanes they come from the
    old stage's generator, because the sibling generators do not exist.
- **Masking is a heuristic.** Instance names are 1-4 capital letters or one
  small letter; numbers are digit runs. A name like `AB` in a Lean lemma
  argument and a real constant `2` in `x ^ 2` are both masked. This can
  merge skeletons that a reader would call different.
- **Tactic and lemma parsing is a regex, not the Lean parser.** Single-word
  lemma names are not counted. A tactic inside a term (`by norm_num`) is
  counted; `h1` appears once as a false tactic.
- **Instance key.** Question numbers plus the DSL answer. Two instances that
  differ only in point letters or words count as one. That is the right
  unit for memorization risk, but it undercounts surface variety.
- **Not run.** No Lean, no `lint_records.py`, no test that a proof works on
  every instance of its lane. The contract check (§7) covers only exemplars.
- **Not measured.** Lanes with `none` coverage status (they have no tool
  record), the NL curriculum, and the Python-vs-Lean choice in band 32.
