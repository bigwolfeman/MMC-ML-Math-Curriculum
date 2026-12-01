# R-11: collapse the stages that only add digits

Status: IMPLEMENTED in the SmolLM2 ideal schedule, 2026-09-30 (S3-CO, Spec 03 T-011). Not trained.

Ruling R-11 (maintainer 2026-09-30, verbatim): "There are a lot of stages that are just progressive teaching
of more decimal places. We can collapse this down to fewer over all stages, do a few OOM at a time."

Generators do not change (R1). The from-scratch d512 schedules (`curriculum/stage1_joint_then_full*.yaml`)
do not change. The change is one new fragment, `configs/runs/smollm2_r11_dsl_bundles.yaml`, that Phase A of
`curriculum/smollm2_staged_ideal.yaml` reads through `bundles:`.

## 1. Result

| schedule | phase | stages before | stages after |
|---|---|---:|---:|
| `smollm2_staged_ideal` | A (DSL pass, per substage) | 1,075 | 1,025 |
| | B (tool pass, per band) | 43 | 43 |
| | C (recovery) | 1 | 1 |
| | total | 1,119 | 1,069 |
| `smollm2_staged_practical` | B only | 43 | 43 |

33 merged stages absorb 50 old stages: band 2 52 to 29, band 3 31 to 21, band 4 35 to 26, band 5 36 to 29,
band 6 84 to 83. Every old stage still trains exactly once in Phase A. Counts are from the dry run in §6
(production tool pool `data/tool_pool/smollm2_v2_2`).

**Why the practical schedule does not change.** The digit ladders are separate stages only in Phase A, which
runs every old stage per substage. Phase B already trains all old stages of a band that have tool rows as
ONE stage (`bundle.B.<band>.tool`), which is coarser than R-11 asks, and Phase C is one stage. The practical
run is Phase B only, so it has no ladder to collapse. See §7 for the one Phase B question this raises.

## 2. Measurement

Every old stage of bands 2-8 was drawn on the training path (`sample_draw.generate_sample`, difficulty 1.0,
`Random(seed)`, every registered generator, seeds 1-200: 62,400 draws). Bands 9-85 were drawn at seeds 1-20
(16,600 draws). Scripts and raw data are in `ignored/spec03/s3-co/`:

- `measure_ladders.py`: per draw, the question with every numeral replaced by `#`, the largest numeral in
  digits, and the trace: its step-op labels (`ReasoningStep.operation`) and its lines with numerals replaced
  by `#`.
- `pairs.py`: ladder candidates. Two stages of one band whose numeral-free trace lines and step ops match
  (Jaccard) while their operand sizes differ.
- `propose.py`: the grouping below, the evidence per group (`proposal.json`, `proposal.txt`).
- `write_fragment.py`: writes the bundle fragment from `proposal.json`.

**Bands 9-85 have no digit ladder.** `pairs.py` at line Jaccard >= 0.5 and question-shape Jaccard >= 0.5
finds no pair of stages that differ in operand size. The pairs it does find (58.1/58.2.1/58.6,
59.2.1/59.2.3/59.6, 59.3/59.7, 60.x, 61.1/61.7, 62.5/62.6, 38.2-38.6) draw the same question templates at
the same sizes; they are duplicate stages (the "redundant" defect class of the 2026-07-24 audit), not
ladders, and are out of R-11's scope. Bands 7 and 8 have no ladder.

## 3. Rules

**Size of a draw** = digits of the largest numeral in its question (integer digits plus decimal places).
**Span of a stage** = 5th to 95th percentile of its draw sizes.

1. **Family.** The candidates from `pairs.py` and the stage names, in old-schedule order (the `FAMILIES`
   table in `propose.py`).
2. **Different procedure.** A rung whose numeral-free trace lines (Jaccard < 0.6) or step ops (Jaccard < 0.8)
   differ from the previous rung writes a different trace. It is not a digit rung; it starts a new family.
3. **New step.** A rung of the same procedure that emits a step op that no earlier rung of its family emits
   teaches a new step. It keeps its own stage (the R-11 brief, as written), and the rung after it starts a
   new window.
4. **Window.** Otherwise a rung joins the open window when its op set matches the window (Jaccard >= 0.8)
   and the merged span stays at most 4 digits wide, or no wider than its widest member. "A few OOM" is read
   as 4 orders of magnitude.
5. **One trace function.** Every member of a merged stage writes its trace with the same code (the same
   reasoning class, or the same `*_steps` / `*_problem` helper). A question drawn by two members then has
   one target. Checked per group, and checked on the draws: in every group, 0 question strings drawn by two
   members carry two different traces (`same_question_collisions` in `proposal.txt`; 310 shared questions
   across 6 groups, all with identical traces).

**Mixing inside a merged stage**: uniform over the members, the existing bundle mechanism
(`CurriculumSampler._select_bundle_member` draws a member with `rng.choice` per row). Each old stage keeps an
equal share of rows. The token share follows the row length (§6).

**Graduation**: the phase's completion, unchanged: the mean token NLL of the last 3 held-out batches <=
0.001, where a held-out batch draws fresh-seed DSL rows uniformly over the members
(`get_heldout_batch` -> `get_evaluation_batch_for_stages`). `timeout_steps` stays 20,000 per stage, and
`on_timeout: advance`.

## 4. Merged stages (33)

"size" is the merged span in digits. "trace" is the code that writes every member's trace.

| merged stage | members | size | trace | one draw per member |
|---|---|---|---|---|
| `bundle.r11.2.1` int add | 2.1, 2.6, 2.8 | 1-4 | `BinaryOpGenerator` | 18 + 82; 967 + 682; 2033 + 361 |
| `bundle.r11.2.2` int sub | 2.2, 2.7, 2.9 | 1-4 | `BinaryOpGenerator` | 82 - 18; 967 - 682; 2033 - 361 |
| `bundle.r11.2.10.1` int mul | 2.10.1, 2.10.2, 2.10.3, 2.12.1, 2.12.2, 2.12.3, 2.12.4 | 3-4 | `BinaryOpGenerator` | 682 × 2; 967 × 18; 967 × 921; 2033 × 5; 2033 × 42; 2033 × 361; 2033 × 5179 |
| `bundle.r11.2.11.1` int div | 2.11.1, 2.11.2, 2.11.3, 2.13 | 3-4 | `BinaryOpGenerator` | 492 ÷ 3; 396 ÷ 18; 982 ÷ 491; 9548 ÷ 682 |
| `bundle.r11.2.14` int mixed ops | 2.14, 2.15 | 3-6 | `MixedOpsGenerator` | 9,425 + 1,133; 5,179 - 2,033 |
| `bundle.r11.2.18.1` PEMDAS a+b×c | 2.18.1, 2.18.2 | 5-6 | `PEMDASGenerator` | 47,303 + 50 × 6; 159,213 + 50 × 6 |
| `bundle.r11.2.16.2` PEMDAS with ÷ | 2.16.2, 2.17.2 | 1-4 | `PEMDASGenerator` | 11 × 3 + 17; 20 × 29 + 1,743 |
| `bundle.r11.2.16.3` PEMDAS parentheses | 2.16.3, 2.17.3 | 2-4 | `PEMDASGenerator` | 11 × 15 + 98; 20 × 29 + 1,743 |
| `bundle.r11.2.17.4` PEMDAS 3-op | 2.17.4, 2.18.3 | 3-6 | `PEMDASGenerator` | 29 × 27 + 1,664; 606,853 + 50 × 6 |
| `bundle.r11.2.20` int compare | 2.20, 2.21 | 2-4 | `ComparisonGenerator` | 25 > 73; 220 > 9,117 |
| `bundle.r11.2.22` int compare | 2.22, 2.23 | 5-8 | `ComparisonGenerator` | 25,455 > 619,501; 2,978,347 > 76,496,171 |
| `bundle.r11.2.29.1` negative add/sub | 2.29.1, 2.30.1 | 5-7 | `_make_negative_addsub_steps` | 16,455 + −65,937; 2,078,347 + −8,412,021 |
| `bundle.r11.2.29.2` negative mul | 2.29.2, 2.30.2 | 4-6 | `_make_negative_mul_steps` | −74 × 3,201; −74 × 240,891 |
| `bundle.r11.2.31` PEMDAS negatives | 2.31, 2.32 | 4-6 | `PemdasNegative2zf` | (9,425 + (−1,133)) × 34; (42,075 + (−33,406)) * 5 |
| `bundle.r11.3.1.1` fraction simplify | 3.1.1, 3.1.2, 3.1.3 | 2-4 | `FractionSimplificationGenerator` | 18/92; 138/722; 4404/13732 |
| `bundle.r11.3.7.2` unlike denominators | 3.7.2, 3.8, 3.10.1, 3.10.2, 3.10.3 | 2-3 | `ScaledDenomAddSubGenerator` | 8/12 + 7/18; 13/18 + 121/63; 8/164 + 8/574; 64/164 + 61/574; 127/164 + 484/574 |
| `bundle.r11.3.11.1` fraction mul/div | 3.11.1, 3.11.2, 3.11.3, 3.11.4 | 3 | `ScaledDenomMulDivGenerator` | 2/82 × 2/361; 2/682 × 2/361; 98/682 × 33/164; 868/682 × 783/921 |
| `bundle.r11.3.15.3.1` negative fraction 2-op | 3.15.3.1, 3.15.3.2 | 1-2 | `NegativeFractionMixedGenerator` | (−3/3) + (−8/9) ÷ (−7/5); 5/20 − (−3/10) + 15/17 |
| `bundle.r11.4.6.1` decimal add | 4.6.1, 4.7.1 | 4-6 | `DecimalBinaryOpGenerator` | 879.67 + 220.8; 2,931.8 + 879.67 |
| `bundle.r11.4.6.2` decimal sub | 4.6.2, 4.7.2 | 4-6 | `DecimalBinaryOpGenerator` | 196.8 − 129.59; 2,931.8 − 879.67 |
| `bundle.r11.4.4.3` decimal mul | 4.4.3, 4.4.4, 4.5.3, 4.5.4 | 2-4 | `DecimalBinaryOpGenerator` | 82.2 × 5; 2.8 × 2.5; 2.8 × 2.42; 2.73 × 2.42 |
| `bundle.r11.4.6.3` decimal mul | 4.6.3, 4.7.3 | 5-6 | `DecimalBinaryOpGenerator` | 5.25 × 682.18; 2.73 × 2,033.42 |
| `bundle.r11.4.4.6` decimal div (shift) | 4.4.6, 4.5.5 | 2-5 | `DecimalBinaryOpGenerator` | 42.9 ÷ 3.3; 27.28 ÷ 6.82 |
| `bundle.r11.4.6.4` decimal div (shift) | 4.6.4, 4.7.4 | 3-6 | `DecimalBinaryOpGenerator` | 31.1 / 6.22; 27.28 ÷ 6.82 |
| `bundle.r11.4.9.1` decimal compare | 4.9.1, 4.9.2 | 3-7 | `_build_comparison_problem` | 42.508 ? 42.9 (both; 66 of 200 seeds draw the same question in both) |
| `bundle.r11.5.1.1` substitution linear | 5.1.1, 5.1.2 | 1-2 | `_sub_linear_steps` | 8x + 6, x = 7; 17x + 16, x = −96 |
| `bundle.r11.5.1.3` substitution quadratic | 5.1.3, 5.1.4 | 1-3 | `_sub_quad_steps` | 2x^2, x = 0; 3x^2, x = 0 |
| `bundle.r11.5.2.1` one-step add/sub | 5.2.1, 5.2.2 | 2-5 | `_addsub_steps` | x − 262 = 382; x − 7,365 = −16,636 |
| `bundle.r11.5.3.1` two-step | 5.3.1, 5.3.2 | 2-5 | `_two_step_steps` | −5x − 10 = −3,230; −98x − 100 = −98,100 |
| `bundle.r11.5.4.1` both sides | 5.4.1, 5.4.2 | 2-5 | `_both_sides_steps` | 2x − 10 = 7x − 3,230; 37x − 222 = 40x − 3,222 |
| `bundle.r11.5.5.1` distribution | 5.5.1, 5.5.2 | 2-5 | `_distrib_steps` | −5(x − 10) = −3,170; −49(x − 1) = −94,031 |
| `bundle.r11.5.6.1` multi-dist single | 5.6.1, 5.6.2 | 3-6 | `_mdist_single_steps` | 3(x − 4) − 35 = 2,161; 38(x) + 736 = 989,762 |
| `bundle.r11.6.2.3` FOIL general | 6.2.3, 6.2.5 | 1-3 | `_foil_steps` + the shared diversity generator | (3x − 1)(2x − 6); (9x + 27)(9x − 18) |

The band-5 pairs are the "Small"/"Large" stages: each pair's two classes call the same `*_steps` helper and
differ only in the ranges they draw from (read from `algebra/pre_algebra.py`, `algebra/algebra_core.py`).

## 5. Ladder-looking stages that keep their own stage

| stage | why it is not merged | evidence |
|---|---|---|
| 2.3 (mul 1-2 digit) | different procedure from 2.10.x: decomposes the left factor, no `tally` line | lines Jaccard 0.31 to 2.10.1; `$= (70 + 9) × 85$` vs `$657 × 6 = 3,942$ … tally` |
| 2.4 (div 1-2 digit) | different procedure: `factor`, not long `divide` | ops Jaccard 0.50 to 2.11.1 |
| 2.16.1 (PEMDAS 1-2) | its next rung 2.17.1 teaches a new step | — |
| 2.17.1 (PEMDAS a+b×c, 3 digit) | new step `tally` (multi-digit product) relative to 2.16.1 | ops 2.16.1 ⊂ 2.17.1 |
| 2.17.5, 2.19 (PEMDAS full) | 2.19 is 7-8 digits (span 3-8); lines Jaccard 0.57 | width |
| 2.24 (negative add/sub, 3 digit) | different procedure from 2.29.1 (`simplify` vs carry/borrow + `sign_simplify`) | lines 0.10 |
| 2.27, 2.29.3, 2.30.4 (negative mixed) | 2.29.3 adds `borrow`, `sign_simplify` to 2.27; 2.30.4 alone is 6-8 digits and would widen 2.29.3 past 4 | ops, width |
| 2.28 (PEMDAS negatives 1-2) | different procedure from 2.31 | lines 0.47, ops 0.31 |
| 3.3 (unlike denominators, 1-digit) | 3.7.2 adds `gcd_denom`, `multipliers` (a different LCD procedure) | lines 0.57 |
| 3.9 (2-digit denominator mul/div) | 3.11.x add `compute_product` and carried products | lines 0.56, ops 0.73 |
| 4.4.1, 4.4.2 (decimal add/sub, 1 dp) | their next rungs teach a new step | — |
| 4.5.1, 4.5.2 (decimal add/sub, unequal dp) | new step `align` (pad the shorter decimal) | ops 4.4.1 ⊂ 4.5.1 |
| 4.4.5 (decimal ÷ integer) | different procedure from 4.4.6: no `shift` (the decimal shift rule) | lines 0.40, ops 0.40 |
| 5.2.3 / 5.2.4 (one-step mul/div) | span 1-3 and 4-7: merged 1-7 is wider than "a few OOM" | width |
| 5.6.3 / 5.6.4 (multi-dist double) | span 2-5 and 5-6: merged 2-6 is 5 digits wide | width |
| 6.1.5, 6.5.5, 6.6.4, 6.9.4 ("Large" in band 6) | different trace ops from their small stages (e.g. 6.6.4 `eliminate_x` vs 6.6.3 `scale_eq`) | ops |

Stages 4.10.3/4.10.4/4.10.5 and 2.16.x/2.17.x within one size differ by expression structure, not by size;
R-11 does not merge them.

## 6. Dry run (CO-4)

`ignored/spec03/s3-co/dry_run.py` composes both schedules through Hydra and `build_run_config` on the
production tool pool: `dry_run_{before,after}_smollm2_staged_{ideal,practical}.txt`. Token shares:
`ignored/spec03/s3-co/token_share.py` (100 seeds per generator, SmolLM2-135M tokenizer, think_boxed DSL
record), `token_share.json`.

Stage counts (the table in §1): ideal 1,119 to 1,069 stages (A 1,075 to 1,025, B 43, C 1); practical
43 to 43. Phase A trains 1,075 real stages, 1,075 distinct, in 33 bundles and 992 single stages. Phase B
and C are line-for-line the same before and after, and the practical stage list is byte-identical.

A bundle stands at its first member's place, so its later members train earlier than before: for example
`bundle.r11.2.17.4` (2.17.4 + 2.18.3) now comes before 2.17.5, and `bundle.r11.2.29.1` (2.29.1 + 2.30.1)
before 2.29.2.

Token share inside each merged stage. Rows are uniform over members; a member's token share is its mean
record length over the members' sum. Longer operands give longer traces, so the largest member takes the
largest share (int mul: 11% for 3x1 to 19% for 4x4).

| merged stage | tokens per row (mean) | token share per member (row share is uniform) |
|---|---:|---|
| `bundle.r11.2.1` | 51 | 2.1 29%, 2.6 34%, 2.8 38% |
| `bundle.r11.2.2` | 50 | 2.2 28%, 2.7 34%, 2.9 38% |
| `bundle.r11.2.10.1` | 192 | 2.10.1 11%, 2.10.2 11%, 2.10.3 13%, 2.12.1 14%, 2.12.2 14%, 2.12.3 17%, 2.12.4 19% |
| `bundle.r11.2.11.1` | 109 | 2.11.1 27%, 2.11.2 23%, 2.11.3 21%, 2.13 30% |
| `bundle.r11.2.14` | 101 | 2.14 39%, 2.15 61% |
| `bundle.r11.2.18.1` | 160 | 2.18.1 50%, 2.18.2 50% |
| `bundle.r11.2.16.2` | 129 | 2.16.2 37%, 2.17.2 63% |
| `bundle.r11.2.16.3` | 144 | 2.16.3 42%, 2.17.3 58% |
| `bundle.r11.2.17.4` | 172 | 2.17.4 48%, 2.18.3 52% |
| `bundle.r11.2.20` | 42 | 2.20 45%, 2.21 55% |
| `bundle.r11.2.22` | 62 | 2.22 45%, 2.23 55% |
| `bundle.r11.2.29.1` | 89 | 2.29.1 44%, 2.30.1 56% |
| `bundle.r11.2.29.2` | 267 | 2.29.2 42%, 2.30.2 58% |
| `bundle.r11.2.31` | 233 | 2.31 46%, 2.32 54% |
| `bundle.r11.3.1.1` | 182 | 3.1.1 24%, 3.1.2 32%, 3.1.3 43% |
| `bundle.r11.3.7.2` | 262 | 3.7.2 17%, 3.8 19%, 3.10.1 20%, 3.10.2 21%, 3.10.3 22% |
| `bundle.r11.3.11.1` | 173 | 3.11.1 20%, 3.11.2 22%, 3.11.3 26%, 3.11.4 31% |
| `bundle.r11.3.15.3.1` | 205 | 3.15.3.1 47%, 3.15.3.2 53% |
| `bundle.r11.4.6.1` | 97 | 4.6.1 47%, 4.7.1 53% |
| `bundle.r11.4.6.2` | 95 | 4.6.2 47%, 4.7.2 53% |
| `bundle.r11.4.4.3` | 200 | 4.4.3 19%, 4.4.4 22%, 4.5.3 27%, 4.5.4 32% |
| `bundle.r11.4.6.3` | 254 | 4.6.3 48%, 4.7.3 52% |
| `bundle.r11.4.4.6` | 102 | 4.4.6 47%, 4.5.5 53% |
| `bundle.r11.4.6.4` | 121 | 4.6.4 50%, 4.7.4 50% |
| `bundle.r11.4.9.1` | 88 | 4.9.1 56%, 4.9.2 44% |
| `bundle.r11.5.1.1` | 67 | 5.1.1 44%, 5.1.2 56% |
| `bundle.r11.5.1.3` | 72 | 5.1.3 42%, 5.1.4 58% |
| `bundle.r11.5.2.1` | 93 | 5.2.1 43%, 5.2.2 57% |
| `bundle.r11.5.3.1` | 115 | 5.3.1 44%, 5.3.2 56% |
| `bundle.r11.5.4.1` | 122 | 5.4.1 44%, 5.4.2 56% |
| `bundle.r11.5.5.1` | 144 | 5.5.1 45%, 5.5.2 55% |
| `bundle.r11.5.6.1` | 188 | 5.6.1 45%, 5.6.2 55% |
| `bundle.r11.6.2.3` | 146 | 6.2.3 47%, 6.2.5 53% |

4.9.1 ("small") draws longer records than 4.9.2 ("large"): its largest numeral spans 3-8 digits against
3-6, and 66 of 200 seeds draw the same question in both. The stage names do not match the generator ranges.

## 7. Open questions for the maintainer

1. **New-step rungs.** The brief says a rung that teaches a new step keeps its own stage. Read that way, 2.17.1,
   4.5.1 and 4.5.2 train alone. If a new-step rung may instead head a window with the rungs after it (they
   carry the same step, so it is never diluted), three more stages fold: 2.17.1+2.18.1+2.18.2 (3-6 digits),
   4.5.1+4.6.1+4.7.1 and 4.5.2+4.6.2+4.7.2 (3-6): 1,022 Phase A stages instead of 1,025
   (`propose.py --new-step-heads-window`).
2. **"A few OOM" = 4 digits.** At 3, 2.22+2.23, 2.14+2.15, 2.17.4+2.18.3 and the band-5 pairs at 2-5 digits
   stay split. At 5, 5.6.3+5.6.4 and 4.4.6+4.5.5+… merge further.
3. **Timeout.** A merged stage keeps the per-stage 20,000-step timeout; the 7-member int mul stage had 7 ×
   20,000 before. Loss graduation should need the steps of the hardest member, not the sum, but this is not
   measured.
4. **Phase B tool bundles are wider than "a few OOM".** `bundle.B.4.tool` mixes 19 decimal stages (1-6
   digits), and when the pool covers band 2, `bundle.B.2.tool` would mix 1-8 digits. R-11 does not split
   them (that adds stages); say if it should.
