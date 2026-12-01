# Trace family: combinatorics.deep_strategy (band 20 portion)

Status: REWRITTEN to [STYLE.md](../STYLE.md) v2.4 (2026-09-29, W2-B4 second
pass). The first pass (3,383 lines, every lane `record`) is REJECTED by the
orchestrator; this file replaces it. The lint result is in §11.

Op lanes: migrated (Spec 03 T-605, W-CP, 2026-10-01). Nine of the fourteen
`beside` Python lane blocks are op lanes (STYLE §8.5) over the counting ops
of `tool_records/ops/counting.py` (`orderings`, `necklaces`,
`cycle_colorings`, `multisets`, `distinct_partitions`, `choose`,
`count_in_range`) and `catalan` (`ops/arith.py`); 20.5, 20.6, 20.11, 20.12
and 20.13 stay raw lanes with `why-raw:`. Every lane is still `beside`: the
real questions ask for nothing (D-37), so admission rejects every real draw by
status, before and after. The review of the parked pass is in §5.0.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Author: W2-B4
(2026-09-29). Measured at the working tree, SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape
up to parameters. One family, one file.

`src/olympiad_data/generators/combinatorics/deep_strategy.py` is ONE module
that registers two disjoint units (STYLE.md L77): its band-15 substages
(15.10-15.18, `_stage15_builder`, covered in
`../band-15-combinatorics/deep-strategy.md`) and its band-20 substages
(20.1-20.15, `_stage20_builder`). This file is the band-20 half, and it alone
covers all fifteen of its substages (L77 full-module completeness).

## 0. Why every lane here is `beside`, not `record` (D-37)

The first pass read the six `problem_type` labels (`core`, `edge`,
`precondition`, `case_split`, `witness`, `boundary`) as six question shapes
sharing one formula, wrote a Lean and a Python record for each, and marked
every lane `record`. That is wrong, and the defect is in the question, not
in the formula:

- **The question never says what to count.** `_stage20_builder` draws every
  substage from the SAME ten meta-prose templates ("Audit the {title} leaf
  with n=#, colors=#.", "Choose a deep combinatorics proof shape for {title}
  (n=#, colors=#).", "Close the {title} proof leaf (n=#, colors=#) without a
  tactic label.", ...). Measured by the orchestrator over seeds 1-200 of
  every one of the six lanes per stage (1,200 draws/stage, difficulty 1.0):
  14 of the 15 stages share these templates, and none of them asks for a
  count, a value, or a proof of anything specific — the `{title}` is a topic
  name ("Burnside Fixed-Point Counting"), not a problem statement. A Python
  program that prints the right closed-form number for `(n, colors)` is
  numerically correct and teaches nothing about the question, which never
  asked for that number (or for any number).
- **Eight of the fourteen stages also draw a given the closed form never
  reads.** `colors` is unread in 20.1, 20.6, 20.9, 20.10, 20.12, 20.13, 20.15;
  `n` is unread in 20.11. (The other six — 20.2, 20.3, 20.4, 20.5, 20.8, 20.14
  — do read both givens; they still fail the first bullet.) Confirmed
  independently on `deep_strategy.py::_stage20_builder`'s source (§1 table)
  and by re-running each stage's closed form against the printed DSL answer
  at seeds 1-400.
- **20.7 is the one exception and is unaffected by this rewrite.** It asks
  for `R(3,3)` and answers the constant 6 on every draw, with no numeral bind
  in any of its eight question templates. It was already `none` in the first
  pass, with real evidence (59 draws, 1 distinct answer), and stays `none`
  here unchanged (§8 B-0).

Filed as [D-37](../../../../../.agents/notes/proposed/bug-fix/2026-09-26-deferred-stage-repair-queue.md)
in the repair queue (widened 2026-09-29 to all of band 20's formula-bearing
stages). Per STYLE.md §6.3, a lane whose defect blocks a correct tool record
gets no tool variant, and the family file designs the corrected sibling: one
row per stage in the coverage block below, one sibling request per stage in
`/tmp/claude-1000/api/sibreq/B4.csv` (real question, real givens, 3 verified
samples each), and — for a small, representative subset, not all fourteen —
a worked `beside` lane block and record demonstrating the corrected shape
(§5). The full set of fourteen sibling requests is in the CSV, not repeated
here; §5 exists to prove the CSV's formulas are real, checkable programs, not
to re-litigate them fourteen times over.

## 1. Substages covered

Generator module: `src/olympiad_data/generators/combinatorics/deep_strategy.py`.
Every substage in this file shares the same six `problem_type` labels and the
same builder function, `_stage20_builder`; the builder branches on
`problem_type` only for a `branch_step` prose line the DSL trace needs and the
tool record never reproduces.

| id | name | generator (registry name) | closed form | unread given |
|---|---|---|---|---|
| 20.1 | Rook Polynomials and Board IE | `rook_polynomials_board_ie_20_1` | `n!` | `colors` |
| 20.2 | Burnside Fixed-Point Counting | `burnside_fixed_point_20_2` | Burnside average `(Σ_{r<n} colors^gcd(n,r)) / n` | — |
| 20.3 | Polya-Lite Color Orbits | `polya_lite_color_orbits_20_3` | same Burnside average, n ≤ 6 | — |
| 20.4 | Graph Coloring with Constraints | `graph_coloring_constraints_20_4` | chromatic polynomial of `C_n`: `(colors−1)^n + (colors−1)·(−1)^n` | — |
| 20.5 | Matchings and Hall-Lite | `matchings_hall_lite_20_5` | Hall existence indicator `1 if n ≤ colors else 0` | — |
| 20.6 | Trees, Prufer-Lite, Degree Sequences | `trees_prufer_degree_20_6` | handshake sum `2·(v−1)`, `v = max(1,n)` | `colors` |
| 20.7 | Ramsey / Turan Seeds | `ramsey_turan_seeds_20_7` | constant `6` | n/a — stays `none`, §8 B-0 |
| 20.8 | Generating Functions II | `generating_functions_ii_20_8` | stars and bars `C(n+colors−1, colors−1)` | — |
| 20.9 | Partitions and q-lite Products | `partitions_q_lite_20_9` | `q(n)`, partitions of `n` into distinct parts | `colors` |
| 20.10 | Catalan II and Reflection | `catalan_reflection_ii_20_10` | Catalan `C(2n,n)/(n+1)` | `colors` |
| 20.11 | Probabilistic Method Seeds | `probabilistic_method_seeds_20_11` | `max(0, colors−1)` | `n` |
| 20.12 | Extremal Combinatorics Proofs | `extremal_combinatorics_proofs_20_12` | `max(0, v−1)`, `v = max(1,n)` | `colors` |
| 20.13 | Invariant + Coloring Proofs | `invariant_coloring_proofs_20_13` | `n mod 2` | `colors` |
| 20.14 | Bijection Construction Proofs | `bijection_construction_proofs_20_14` | gated binomial `C(n,colors)` if `colors ≤ n` else `0` | — |
| 20.15 | Combinatorics Multi-Lemma Assembly | `combinatorics_multi_lemma_assembly_20_15` | `|[1,n]| = n` (post-clip `n = max(1, min(n,10))`) | `colors` |

No substage of this half of the module goes to another family.

```coverage
stages: 20.1 20.2 20.3 20.4 20.5 20.6 20.7 20.8 20.9 20.10 20.11 20.12 20.13 20.14 20.15
stage | lane | tool | status | note
20.1 | core | none | none | fold into edge (§8 B-1); §8 B-1: no template of the stage's 10 shared meta-prose templates asks for a count (D-37); colors unread; sibreq/B4.csv row 20.1; worked exemplar below (§5); W-READ2: not a reader gap: `eN` reads n on 341/400 draws (59 runs `n=5 and colors=10` are `prose-word` residue), and the answer is n! over 5 to 6 values of n per lane (18-22 instances; edge modal `40,320` 46%), ignored/spec03/w-read2/census.md
20.1 | edge | python | beside | §8 B-1: no template of the stage's 10 shared meta-prose templates asks for a count (D-37); colors unread; sibreq/B4.csv row 20.1; worked exemplar below (§5); W-READ2: not a reader gap: `eN` reads n on 341/400 draws (59 runs `n=5 and colors=10` are `prose-word` residue), and the answer is n! over 5 to 6 values of n per lane (18-22 instances; edge modal `40,320` 46%), ignored/spec03/w-read2/census.md
20.1 | precondition | none | none | fold into edge (§8 B-1); §8 B-1: no template of the stage's 10 shared meta-prose templates asks for a count (D-37); colors unread; sibreq/B4.csv row 20.1; worked exemplar below (§5); W-READ2: not a reader gap: `eN` reads n on 341/400 draws (59 runs `n=5 and colors=10` are `prose-word` residue), and the answer is n! over 5 to 6 values of n per lane (18-22 instances; edge modal `40,320` 46%), ignored/spec03/w-read2/census.md
20.1 | case_split | none | none | fold into edge (§8 B-1); §8 B-1: no template of the stage's 10 shared meta-prose templates asks for a count (D-37); colors unread; sibreq/B4.csv row 20.1; worked exemplar below (§5); W-READ2: not a reader gap: `eN` reads n on 341/400 draws (59 runs `n=5 and colors=10` are `prose-word` residue), and the answer is n! over 5 to 6 values of n per lane (18-22 instances; edge modal `40,320` 46%), ignored/spec03/w-read2/census.md
20.1 | witness | none | none | fold into edge (§8 B-1); §8 B-1: no template of the stage's 10 shared meta-prose templates asks for a count (D-37); colors unread; sibreq/B4.csv row 20.1; worked exemplar below (§5); W-READ2: not a reader gap: `eN` reads n on 341/400 draws (59 runs `n=5 and colors=10` are `prose-word` residue), and the answer is n! over 5 to 6 values of n per lane (18-22 instances; edge modal `40,320` 46%), ignored/spec03/w-read2/census.md
20.1 | boundary | none | none | fold into edge (§8 B-1); §8 B-1: no template of the stage's 10 shared meta-prose templates asks for a count (D-37); colors unread; sibreq/B4.csv row 20.1; worked exemplar below (§5); W-READ2: not a reader gap: `eN` reads n on 341/400 draws (59 runs `n=5 and colors=10` are `prose-word` residue), and the answer is n! over 5 to 6 values of n per lane (18-22 instances; edge modal `40,320` 46%), ignored/spec03/w-read2/census.md
20.2 | core | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read but the question still never asks for a count; sibreq/B4.csv row 20.2; worked exemplar below (§5)
20.2 | edge | python | beside | §8 B-1: same defect (D-37); both givens read but the question still never asks for a count; sibreq/B4.csv row 20.2; worked exemplar below (§5)
20.2 | precondition | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read but the question still never asks for a count; sibreq/B4.csv row 20.2; worked exemplar below (§5)
20.2 | case_split | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read but the question still never asks for a count; sibreq/B4.csv row 20.2; worked exemplar below (§5)
20.2 | witness | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read but the question still never asks for a count; sibreq/B4.csv row 20.2; worked exemplar below (§5)
20.2 | boundary | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read but the question still never asks for a count; sibreq/B4.csv row 20.2; worked exemplar below (§5)
20.3 | core | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.3; worked exemplar below (§5)
20.3 | edge | python | beside | §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.3; worked exemplar below (§5)
20.3 | precondition | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.3; worked exemplar below (§5)
20.3 | case_split | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.3; worked exemplar below (§5)
20.3 | witness | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.3; worked exemplar below (§5)
20.3 | boundary | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.3; worked exemplar below (§5)
20.4 | core | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.4; worked exemplar below (§5)
20.4 | edge | python | beside | §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.4; worked exemplar below (§5)
20.4 | precondition | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.4; worked exemplar below (§5)
20.4 | case_split | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.4; worked exemplar below (§5)
20.4 | witness | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.4; worked exemplar below (§5)
20.4 | boundary | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.4; worked exemplar below (§5)
20.5 | core | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.5; worked exemplar below (§5)
20.5 | edge | python | beside | §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.5; worked exemplar below (§5)
20.5 | precondition | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.5; worked exemplar below (§5)
20.5 | case_split | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.5; worked exemplar below (§5)
20.5 | witness | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.5; worked exemplar below (§5)
20.5 | boundary | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.5; worked exemplar below (§5)
20.6 | core | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; sibreq/B4.csv row 20.6; worked exemplar below (§5)
20.6 | edge | python | beside | §8 B-1: same defect (D-37); colors unread; sibreq/B4.csv row 20.6; worked exemplar below (§5)
20.6 | precondition | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; sibreq/B4.csv row 20.6; worked exemplar below (§5)
20.6 | case_split | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; sibreq/B4.csv row 20.6; worked exemplar below (§5)
20.6 | witness | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; sibreq/B4.csv row 20.6; worked exemplar below (§5)
20.6 | boundary | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; sibreq/B4.csv row 20.6; worked exemplar below (§5)
20.7 | core | none | none | §8 B-0: unchanged from the first pass — every draw answers the constant 6 (R(3,3)); no numeral bind in any of the stage's 8 question templates (59 draws, 1 distinct answer)
20.7 | edge | none | none | §8 B-0: unchanged from the first pass — every draw answers the constant 6 (R(3,3)); no numeral bind in any of the stage's 8 question templates (59 draws, 1 distinct answer)
20.7 | precondition | none | none | §8 B-0: unchanged from the first pass — every draw answers the constant 6 (R(3,3)); no numeral bind in any of the stage's 8 question templates (59 draws, 1 distinct answer)
20.7 | case_split | none | none | §8 B-0: unchanged from the first pass — every draw answers the constant 6 (R(3,3)); no numeral bind in any of the stage's 8 question templates (59 draws, 1 distinct answer)
20.7 | witness | none | none | §8 B-0: unchanged from the first pass — every draw answers the constant 6 (R(3,3)); no numeral bind in any of the stage's 8 question templates (59 draws, 1 distinct answer)
20.7 | boundary | none | none | §8 B-0: unchanged from the first pass — every draw answers the constant 6 (R(3,3)); no numeral bind in any of the stage's 8 question templates (59 draws, 1 distinct answer)
20.8 | core | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.8; worked exemplar below (§5)
20.8 | edge | python | beside | §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.8; worked exemplar below (§5)
20.8 | precondition | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.8; worked exemplar below (§5)
20.8 | case_split | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.8; worked exemplar below (§5)
20.8 | witness | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.8; worked exemplar below (§5)
20.8 | boundary | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.8; worked exemplar below (§5)
20.9 | core | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; the closed form is distinct-part partitions, not sympy's ordinary `partition(n)` (verified `_distinct_partitions(4)=2` vs `sympy.partition(4)=5`); sibreq/B4.csv row 20.9; worked exemplar below (§5)
20.9 | edge | python | beside | §8 B-1: same defect (D-37); colors unread; the closed form is distinct-part partitions, not sympy's ordinary `partition(n)` (verified `_distinct_partitions(4)=2` vs `sympy.partition(4)=5`); sibreq/B4.csv row 20.9; worked exemplar below (§5)
20.9 | precondition | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; the closed form is distinct-part partitions, not sympy's ordinary `partition(n)` (verified `_distinct_partitions(4)=2` vs `sympy.partition(4)=5`); sibreq/B4.csv row 20.9; worked exemplar below (§5)
20.9 | case_split | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; the closed form is distinct-part partitions, not sympy's ordinary `partition(n)` (verified `_distinct_partitions(4)=2` vs `sympy.partition(4)=5`); sibreq/B4.csv row 20.9; worked exemplar below (§5)
20.9 | witness | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; the closed form is distinct-part partitions, not sympy's ordinary `partition(n)` (verified `_distinct_partitions(4)=2` vs `sympy.partition(4)=5`); sibreq/B4.csv row 20.9; worked exemplar below (§5)
20.9 | boundary | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; the closed form is distinct-part partitions, not sympy's ordinary `partition(n)` (verified `_distinct_partitions(4)=2` vs `sympy.partition(4)=5`); sibreq/B4.csv row 20.9; worked exemplar below (§5)
20.10 | core | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; sibreq/B4.csv row 20.10; worked exemplar below (§5)
20.10 | edge | python | beside | §8 B-1: same defect (D-37); colors unread; sibreq/B4.csv row 20.10; worked exemplar below (§5)
20.10 | precondition | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; sibreq/B4.csv row 20.10; worked exemplar below (§5)
20.10 | case_split | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; sibreq/B4.csv row 20.10; worked exemplar below (§5)
20.10 | witness | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; sibreq/B4.csv row 20.10; worked exemplar below (§5)
20.10 | boundary | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; sibreq/B4.csv row 20.10; worked exemplar below (§5)
20.11 | core | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); n unread; "Probabilistic Method Seeds" does not naturally produce colors−1 from an averaging argument, so the sibreq reframes it as a spanning-tree edge count (judgment call, flagged in the CSV); sibreq/B4.csv row 20.11; worked exemplar below (§5)
20.11 | edge | python | beside | §8 B-1: same defect (D-37); n unread; "Probabilistic Method Seeds" does not naturally produce colors−1 from an averaging argument, so the sibreq reframes it as a spanning-tree edge count (judgment call, flagged in the CSV); sibreq/B4.csv row 20.11; worked exemplar below (§5)
20.11 | precondition | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); n unread; "Probabilistic Method Seeds" does not naturally produce colors−1 from an averaging argument, so the sibreq reframes it as a spanning-tree edge count (judgment call, flagged in the CSV); sibreq/B4.csv row 20.11; worked exemplar below (§5)
20.11 | case_split | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); n unread; "Probabilistic Method Seeds" does not naturally produce colors−1 from an averaging argument, so the sibreq reframes it as a spanning-tree edge count (judgment call, flagged in the CSV); sibreq/B4.csv row 20.11; worked exemplar below (§5)
20.11 | witness | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); n unread; "Probabilistic Method Seeds" does not naturally produce colors−1 from an averaging argument, so the sibreq reframes it as a spanning-tree edge count (judgment call, flagged in the CSV); sibreq/B4.csv row 20.11; worked exemplar below (§5)
20.11 | boundary | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); n unread; "Probabilistic Method Seeds" does not naturally produce colors−1 from an averaging argument, so the sibreq reframes it as a spanning-tree edge count (judgment call, flagged in the CSV); sibreq/B4.csv row 20.11; worked exemplar below (§5)
20.12 | core | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; same numeric shape as 20.11's sibling (both `v−1`), kept as a distinct question surface per the orchestrator's numbering call; sibreq/B4.csv row 20.12; worked exemplar below (§5)
20.12 | edge | python | beside | §8 B-1: same defect (D-37); colors unread; same numeric shape as 20.11's sibling (both `v−1`), kept as a distinct question surface per the orchestrator's numbering call; sibreq/B4.csv row 20.12; worked exemplar below (§5)
20.12 | precondition | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; same numeric shape as 20.11's sibling (both `v−1`), kept as a distinct question surface per the orchestrator's numbering call; sibreq/B4.csv row 20.12; worked exemplar below (§5)
20.12 | case_split | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; same numeric shape as 20.11's sibling (both `v−1`), kept as a distinct question surface per the orchestrator's numbering call; sibreq/B4.csv row 20.12; worked exemplar below (§5)
20.12 | witness | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; same numeric shape as 20.11's sibling (both `v−1`), kept as a distinct question surface per the orchestrator's numbering call; sibreq/B4.csv row 20.12; worked exemplar below (§5)
20.12 | boundary | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; same numeric shape as 20.11's sibling (both `v−1`), kept as a distinct question surface per the orchestrator's numbering call; sibreq/B4.csv row 20.12; worked exemplar below (§5)
20.13 | core | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread (re-checked directly against `deep_strategy.py:569`: the `20.13` branch never reads `colors`); sibreq/B4.csv row 20.13; worked exemplar below (§5)
20.13 | edge | python | beside | §8 B-1: same defect (D-37); colors unread (re-checked directly against `deep_strategy.py:569`: the `20.13` branch never reads `colors`); sibreq/B4.csv row 20.13; worked exemplar below (§5)
20.13 | precondition | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread (re-checked directly against `deep_strategy.py:569`: the `20.13` branch never reads `colors`); sibreq/B4.csv row 20.13; worked exemplar below (§5)
20.13 | case_split | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread (re-checked directly against `deep_strategy.py:569`: the `20.13` branch never reads `colors`); sibreq/B4.csv row 20.13; worked exemplar below (§5)
20.13 | witness | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread (re-checked directly against `deep_strategy.py:569`: the `20.13` branch never reads `colors`); sibreq/B4.csv row 20.13; worked exemplar below (§5)
20.13 | boundary | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread (re-checked directly against `deep_strategy.py:569`: the `20.13` branch never reads `colors`); sibreq/B4.csv row 20.13; worked exemplar below (§5)
20.14 | core | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.14; worked exemplar below (§5)
20.14 | edge | python | beside | §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.14; worked exemplar below (§5)
20.14 | precondition | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.14; worked exemplar below (§5)
20.14 | case_split | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.14; worked exemplar below (§5)
20.14 | witness | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.14; worked exemplar below (§5)
20.14 | boundary | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); both givens read; sibreq/B4.csv row 20.14; worked exemplar below (§5)
20.15 | core | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; the closed form is close to a restated given (`n`), flagged in the CSV; sibreq/B4.csv row 20.15; worked exemplar below (§5)
20.15 | edge | python | beside | §8 B-1: same defect (D-37); colors unread; the closed form is close to a restated given (`n`), flagged in the CSV; sibreq/B4.csv row 20.15; worked exemplar below (§5)
20.15 | precondition | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; the closed form is close to a restated given (`n`), flagged in the CSV; sibreq/B4.csv row 20.15; worked exemplar below (§5)
20.15 | case_split | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; the closed form is close to a restated given (`n`), flagged in the CSV; sibreq/B4.csv row 20.15; worked exemplar below (§5)
20.15 | witness | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; the closed form is close to a restated given (`n`), flagged in the CSV; sibreq/B4.csv row 20.15; worked exemplar below (§5)
20.15 | boundary | none | none | fold into edge (§8 B-1); §8 B-1: same defect (D-37); colors unread; the closed form is close to a restated given (`n`), flagged in the CSV; sibreq/B4.csv row 20.15; worked exemplar below (§5)
```

## 2. Tool

`python` design exemplars only, per STYLE.md §6.1 v2.4 R-C (band 20 may carry
a Python lane). No Lean block is attempted this wave: the defect is in the
question, which blocks either tool equally, and building a second tool's
worked exemplar for a stage that is not going to keep this generator's
numbers is not worth the 3070's kernel time before a sibling generator exists
to check against. If a future wave wants a Lean exemplar too, the same
corrected questions in §5 and the CSV are the starting point.

## 3. Current DSL record (evidence for §0)

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 20.1 --seeds 1`
and `20.2 --seeds 1 2 3` (2026-09-29):

```text
===== seed 1  generator 0 rook_polynomials_board_ie_20_1  lane edge  tokens 139  answer '40,320'
Choose a deep combinatorics proof shape for Rook Polynomials and Board IE (n=8, colors=1).
<|S|>
<|0|> given: n=8, colors=1
<|1|> goal: n!
<|2|> route: inclusion_exclusion_audit
<|3|> construct: witness_ledger=board_forbidden_positions; equality_case=not_forced
<|4|> check_overcount: rook_placements(n=8)=n!=40,320
<|5|> check: final value=40,320
<|6|> answer: 40,320
<|/S|>
<|A|>
40,320
<|/A|>

===== seed 3  generator 0 burnside_fixed_point_20_2  lane edge  tokens 178  answer '36'
Close the Burnside Fixed-Point Counting proof leaf (n=8, colors=2) without a tactic label.
```

Neither question states what to count; both are read correctly by the closed
form anyway, which is exactly the theater STYLE.md §6.2 rules out ("no tool
record is filled by a trivial statement to keep the lane covered").

## 4. Sibling requests

Fourteen rows, one per formula-bearing stage, in
`/tmp/claude-1000/api/sibreq/B4.csv` (cause codes `UNGROUNDED_META_PROSE` and,
where D-37 applies, `UNREAD_GIVEN`): a real question that states the object
and the count, drawing only the givens the closed form reads, with 3
hand-verified sample instances each. Not repeated here (§0).

## 5. Worked exemplars

Fourteen `beside` lane blocks, one per formula-bearing stage, each with one
design-exemplar record. Per STYLE.md §6.3 a beside record is not admissible
data: no generator produces its question, so the linter checks its form, its
guess against its own program, and its notation, but not that a sibling
generator will emit it. Each record keeps its origin stage, seed and lane
(the real DSL draw that supplied the `(n, colors)` values) and replaces only
the question text and the answer. Rendered by
`scripts/trace_design/make_record.py` from these lane blocks, so no byte is
hand-typed; the tokens are the real SmolLM2 count.

### 5.0 Review of the parked pass (T-605, W-CP, 2026-10-01)

The W2-B4 pass was parked unreviewed. The review found:

- Every sibling question carried the retired tool phrase (`Solve this in
  Python.`, Spec 03 R-10). Removed; the records are rendered again.
- 20.5's sibling told the solver what to print (`Print 1 if a matching ...
  exists, else 0.`), a tool instruction in the question. It now asks
  `Answer 1 if it has a matching that saturates the first side, and 0 if it
  does not.`
- 20.14's template held a dead branch (`math.comb(#q1, #q2) if #q2 <= #q1
  else 0`): the sibling never asks for a subset larger than the set, so the
  `else 0` never runs (DESIGN-GUIDE N-35). The op `choose` refuses that
  instance instead.
- op-table §5 Q-k: four templates print a value that is not the real draw's
  answer. The real questions ask for nothing (§0), so those values were
  never admitted: every lane is `beside`, and admission rejects all of its
  real draws by status before any program runs. Measured over the `edge`
  draws of seeds 1-400 (the template, and now the op, run on the real
  question's `n`, `colors`):

  | stage | real `edge` draws | parked template prints the answer | after |
  |---|---:|---:|---|
  | 20.10 | 70 | 19 (`math.comb(n + colors, n) // (n + 1)` is Catalan only when colors = n or n = 0, measured) | op `catalan(n1)`: every variant prints the answer on 70 of 70 |
  | 20.11 | 70 | 7 (`n − 1`; the answer is `colors − 1`) | raw lane; on the real question no program prints an asked value, because it asks none |
  | 20.13 | 70 | 34 (`n mod colors`; the answer is `n mod 2`) | raw lane; same reason |
  | 20.15 | 70 | 4 (`colors − n + 1`; the answer is `n`) | op `count_in_range(n1, n2)`: right on 4, wrong on 37, no emitter on 29 (an empty range); same reason |

  So the fix for 20.10 is the op; 20.11, 20.13 and 20.15 stay excluded by
  their `beside` status (reason: D-37, the question names no quantity), and
  their programs serve the sibling question only. Admitted real draws with a
  wrong print: 0 before, 0 after.

  Measured by `ignored/spec03/w-cp/qk.py` (W-CP, seeds 1-400).

```lane
stage: 20.1
lane: edge
tool: python
type: int
op: orderings(n1)
```

```lane
stage: 20.2
lane: edge
tool: python
type: int
op: necklaces(n1, n2)
```

```lane
stage: 20.3
lane: edge
tool: python
type: int
op: necklaces(n1, n2)
```

```lane
stage: 20.4
lane: edge
tool: python
type: int
op: cycle_colorings(n1, n2)
```

```lane
stage: 20.5
lane: edge
tool: python
type: int
why-raw: not an op: Hall's condition on K(a,b) is the comparison a ≤ b, printed as the sibling's 1/0 answer; a closed form over the sibling question's numbers with no library call to teach (the op-table §4 rule)
---
print(1 if #q1 <= #q2 else 0)
```

```lane
stage: 20.6
lane: edge
tool: python
type: int
why-raw: not an op: the degree sum of a tree on n vertices is 2(n − 1); a closed form over the sibling question's numbers with no library call to teach (the op-table §4 rule)
---
print(2 * (#q1 - 1))
```

```lane
stage: 20.8
lane: edge
tool: python
type: int
op: multisets(n1, n2)
```

```lane
stage: 20.9
lane: edge
tool: python
type: int
op: distinct_partitions(n1)
```

```lane
stage: 20.10
lane: edge
tool: python
type: int
op: catalan(n1)
```

```lane
stage: 20.11
lane: edge
tool: python
type: int
why-raw: not an op: a spanning tree of a connected graph on n vertices has n − 1 edges; a closed form over the sibling question's numbers with no library call to teach (the op-table §4 rule)
---
print(#q1 - 1)
```

```lane
stage: 20.12
lane: edge
tool: python
type: int
why-raw: not an op: a forest on n vertices has at most n − 1 edges; a closed form over the sibling question's numbers with no library call to teach (the op-table §4 rule)
---
print(#q1 - 1)
```

```lane
stage: 20.13
lane: edge
tool: python
type: int
why-raw: not an op: the remainder a mod b of two stated numbers; no registered op prints a plain remainder (`powmod` and `residue_at_class` take more), and `a % b` is the operator itself, with no library call to teach (the op-table §4 rule)
---
print(#q1 % #q2)
```

```lane
stage: 20.14
lane: edge
tool: python
type: int
op: choose(n1, n2)
```

```lane
stage: 20.15
lane: edge
tool: python
type: int
op: count_in_range(n1, n2)
```
```record
stage: 20.1
lane: edge
seed: 1
source: beside
tool: python
kind: value
note: §8 B-1: sibling question states the object and the count; drops colors (unread, D-37); origin seed's (n) kept, colors dropped
tokens: 57
---
A square chessboard has side length 8. In how many ways can that many non-attacking rooks be placed on the board?
<|tool|>python
import math
print(math.factorial(8))
<|/tool|>
<|A|>40,320<|/A|><|endoftext|>
```

```record
stage: 20.2
lane: edge
seed: 3
source: beside
tool: python
kind: value
note: §8 B-1: sibling states the object and the count; both givens read, matching D-37's table
tokens: 80
---
8 beads are arranged in a circle and each is painted with one of 2 colors. How many color patterns are there, counting two patterns the same when one is a rotation of the other?
<|tool|>python
import math
print(sum(2 ** math.gcd(8, r) for r in range(8)) // 8)
<|/tool|>
<|A|>36<|/A|><|endoftext|>
```

```record
stage: 20.3
lane: edge
seed: 3
source: beside
tool: python
kind: value
note: §8 B-1: sibling states the object and the count; same Burnside formula as 20.2's sibling at a smaller n, kept as a distinct question surface
tokens: 93
---
6 keys hang on a circular keyring and each is painted with one of 2 colors. How many color patterns are there, counting two patterns the same when one is a rotation of the other?
<|tool|>python
import itertools
print(len({min(s[i:] + s[:i] for i in range(6)) for s in itertools.product(range(2), repeat=6)}))
<|/tool|>
<|A|>14<|/A|><|endoftext|>
```

```record
stage: 20.4
lane: edge
seed: 3
source: beside
tool: python
kind: value
note: §8 B-1: sibling states the object and the count; both givens read
tokens: 89
---
A cycle graph has 12 vertices. In how many ways can they be colored using 2 colors so that no two adjacent vertices share a color?
<|tool|>python
import itertools
print(sum(1 for s in itertools.product(range(2), repeat=12) if all(s[i] != s[i - 1] for i in range(12))))
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 20.5
lane: edge
seed: 3
source: beside
tool: python
kind: value
note: §8 B-1: sibling states the object and the count; both givens read; kept the DSL's own bare 0/1 existence indicator
tokens: 67
---
A complete bipartite graph has 5 vertices on one side and 4 on the other. Answer 1 if it has a matching that saturates the first side, and 0 if it does not.
<|tool|>python
print(1 if 5 <= 4 else 0)
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 20.6
lane: edge
seed: 1
source: beside
tool: python
kind: value
note: §8 B-1: sibling states the object and the count; drops colors (unread, D-37)
tokens: 44
---
A tree has 99 vertices. What is the sum of the degrees of all its vertices?
<|tool|>python
print(2 * (99 - 1))
<|/tool|>
<|A|>196<|/A|><|endoftext|>
```

```record
stage: 20.8
lane: edge
seed: 3
source: beside
tool: python
kind: value
note: §8 B-1: sibling states the object and the count; both givens read
tokens: 58
---
20 identical balls are placed into 2 distinct boxes. In how many ways can this be done?
<|tool|>python
import sympy
print(sympy.binomial(20 + 2 - 1, 20))
<|/tool|>
<|A|>21<|/A|><|endoftext|>
```

```record
stage: 20.9
lane: edge
seed: 1
source: beside
tool: python
kind: value
note: §8 B-1: sibling states the object and the count; drops colors (unread, D-37); the closed form is distinct-part partitions, not the ordinary partition function
tokens: 90
---
20 is written as a sum of distinct positive integers, disregarding order. In how many ways can this be done?
<|tool|>python
import itertools
print(sum(1 for k in range(1, 20 + 1) for c in itertools.combinations(range(1, 20 + 1), k) if sum(c) == 20))
<|/tool|>
<|A|>64<|/A|><|endoftext|>
```

```record
stage: 20.10
lane: edge
seed: 1
source: beside
tool: python
kind: value
note: §8 B-1: sibling states the object and the count; drops colors (unread, D-37); both step counts read (a Dyck path needs them equal by construction)
tokens: 77
---
A path takes 10 up-steps and 10 down-steps in some order. In how many orders does the path never dip below its starting height?
<|tool|>python
import math
print(math.comb(2 * 10, 10) // (10 + 1))
<|/tool|>
<|A|>16,796<|/A|><|endoftext|>
```

```record
stage: 20.11
lane: edge
seed: 3
source: beside
tool: python
kind: value
note: §8 B-1: sibling states the object and the count; drops n (unread, D-37); reframed as a spanning-tree edge count (judgment call, see sibreq/B4.csv)
tokens: 50
---
A connected graph on 2 vertices is trimmed to a spanning tree by removing edges until none remain in any cycle. How many edges does the spanning tree have?
<|tool|>python
print(2 - 1)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 20.12
lane: edge
seed: 1
source: beside
tool: python
kind: value
note: §8 B-1: sibling states the object and the count; drops colors (unread, D-37)
tokens: 44
---
A simple graph has 99 vertices. What is the maximum number of edges it can have while containing no cycle?
<|tool|>python
print(99 - 1)
<|/tool|>
<|A|>98<|/A|><|endoftext|>
```

```record
stage: 20.13
lane: edge
seed: 1
source: beside
tool: python
kind: value
note: §8 B-1: sibling states the object and the count; drops colors (unread, D-37); rewritten after a first draft ("1x99 strip...") put a spurious "1" first in the question, which bound #q1 to the wrong number -- caught by reading the render, not by lint
tokens: 33
---
What is the remainder when 99 is divided by 2?
<|tool|>python
print(99 % 2)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 20.14
lane: edge
seed: 3
source: beside
tool: python
kind: value
note: §8 B-1: sibling states the object and the count; both givens read
tokens: 68
---
A set has 99 elements. How many 2-element subsets does it have?
<|tool|>python
import math
print(math.factorial(99) // (math.factorial(2) * math.factorial(99 - 2)))
<|/tool|>
<|A|>4,851<|/A|><|endoftext|>
```

```record
stage: 20.15
lane: edge
seed: 1
source: beside
tool: python
kind: value
note: §8 B-1: sibling states the object and the count; drops colors (unread, D-37); computed from the stated interval bounds, not copied from a single given
tokens: 40
---
How many integers lie in the range from 1 to 10, inclusive?
<|tool|>python
print(10 - 1 + 1)
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-0 | 20.7 stays `none`, unchanged from the first pass. | every draw answers the constant 6 (R(3,3)); no numeral bind in any of the stage's 8 question templates; 59 draws, 1 distinct answer | not this file's defect; carried forward |
| B-1 | The question states the object being counted and asks for that count (or that verdict), drawing only the givens the closed form reads. | D-37 (§0): 1,200 draws/stage, seeds 1-200 x 6 lanes; 14/15 stages share 10 meta-prose templates that never ask for a count; 8 of the 14 also draw an unread given | blocks: `beside` on every lane of 20.1-20.6, 20.8-20.15 |

## 9. Conventions

- Every worked exemplar in §5 keeps its origin's `(n, colors)` values (STYLE.md
  §6.3: "a beside record may change the instance's numbers only when the
  sibling requirement is about the instance distribution"); none of these
  fourteen requirements is about the distribution, so none of the fourteen
  changed a number.
- 20.11's and 20.12's siblings compute the same shape, `k − 1`, on two
  different objects (a spanning tree's edge count, a forest's maximum edge
  count). That is a real mathematical coincidence in the old generator's two
  closed forms, not a copy-paste in this file: `deep_strategy.py:562-567`
  gives `colors − 1` for 20.11 and `v − 1` for 20.12 independently.
- 20.9's sibling computes `q(n)` (distinct-part partitions) by a brute-force
  subset-sum search, not a hand algorithm: STYLE.md §4.3 requires the
  definition, not the method, and there is no single sympy or math top-level
  call for this function (checked: `sympy.npartitions`/`sympy.partition` is
  the ORDINARY partition function, a different sequence — see the `## Contract
  notes` of `/tmp/claude-1000/api/design/B4.md`). Measured at `n = 20`: 0.06 s.
- 20.13's first draft asked about a "1x99 strip" and answered `n mod 2`; the
  program used `#q1` on the assumption that `99` was the question's first
  number, but `1` (from "1x99") was. `make_record.py`'s render caught it —
  the rendered body printed `1 % 2` instead of `99 % 2` — before lint ever
  ran. Rewritten to a plain remainder question with two real numbers, both
  read (§5). Recorded here because it is exactly the class of mistake this
  file exists to keep out of a shipped record.

## 10. Lint

T-605 (W-CP, 2026-10-01), in a worktree at HEAD `29984ba` with only the
T-605 files changed, linted with bands 15 and 31:

```text
  band-20-combinatorics/deep-strategy.md: python 0/0 pass, lean 0/0 pass, beside exemplars 14/14 pass, controls 0/0 pass
== raw-template Python lanes per band (L100): band 15 13/13, band 20 5/5, band 31 1/1
SUMMARY PASS (v2 rules): admissible records 203 (203 pass, 0 fail; python 86/86, lean 117/117), beside design exemplars (NOT admissible) 18/18, controls 24/24, violations 0
```

The W2-B4 lint of this file (2026-09-29) also passed 14/14 beside
exemplars; the phrase was then still the rule.

## 11. Not verified

- No Lean exemplar was attempted for any of the fourteen stages (§2): the
  defect blocks either tool, and a kernel-checked Lean statement for a
  sibling that does not exist yet was judged not worth the 3070's time this
  wave. A future wave building the real sibling generators should re-open
  this.
- The fourteen sibreq/B4.csv rows are real, verified questions (3 hand-
  checked samples each), but their `lane`/`problem_type` names and exact
  parent-stage slotting are illustrative, matching the convention already
  declared for S-1..S-11 in `/tmp/claude-1000/api/design/B4.md`.
- 20.11's reframing (spanning-tree edges instead of a probabilistic-method
  argument) is my judgment call, flagged in both the CSV and here; I did not
  find a probabilistic-method question that naturally produces `colors − 1`
  and did not spend further time searching for one.
- I did not scan bands 17-19, 28, 78, 84 (or any band outside 20) for an
  existing sibling that might already cover one of these fourteen shapes;
  each sibreq row is written as if no such stage exists.
- The token counts in §5 are the real SmolLM2 count from `make_record.py`
  (not hand-counted); I did not separately verify them against a second
  tokenizer run.
- T-605 (W-CP): the op lanes are checked on the fourteen sibling questions
  only, by the lint (beside exemplars) and by
  `tests/tool_records/ops/test_counting_ops.py`; no generator draws a
  sibling question, so no admission exercises them. The parity generators
  of the band-20 ops draw the old generator's `n` and `colors` ranges, not
  the ranges of a sibling generator, which does not exist.
- 20.11 keeps a degenerate sibling instance from its origin draw (a
  spanning tree on 2 vertices, `print(2 - 1)`); a sibling generator should
  draw larger graphs.
