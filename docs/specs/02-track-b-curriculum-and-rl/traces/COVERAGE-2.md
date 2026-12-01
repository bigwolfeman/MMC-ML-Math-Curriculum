# COVERAGE-2: why most stages have no tool form

Date: 2026-09-27. Orchestrator: Claude. Classifiers: COV-A (bands 2-12),
COV-B (bands 13-39), COV-C (bands 40-84). vlt thread `trace-design`
(entries 337-347). Data: [coverage-2/stages.csv](coverage-2/stages.csv), one
row per registered stage (1,287).

The maintainer asked for it: "our coverage is still quite poor. We are very far from
being able to train on this at all. Let's start by taking everything we
didn't recreate and putting it into buckets of why we didn't."

## 1. Where the 1,287 registered stages stand

Measured from the stage registry, the family files' coverage rows, and the
production pool `data/tool_pool/smollm2_v2_2` (seeds 1-400, 72,077 admitted
records) at commit 561f787.

| bucket | old stages | sibling stages |
|---|---:|---:|
| has tool records | 135 | 70 |
| **never attempted** (no lane was ever designed) | **912** | **110** |
| tried; old stage defective, lanes `beside` | 33 | 0 |
| tried; lanes `none` (not statable as designed) | 14 | 0 |
| retired (band 57, band 85) | 12 | 0 |
| held (78.12) | 0 | 1 |

Only 135 of 1,106 old stages (12%) produce tool records today. The trace
design work built 19 pilot family files; they cover parts of 20 bands. Even
the bands that have a family file are partly done (band 6: 79 stages never
attempted; band 2: 50).

## 2. The 47 stages that were tried and rejected

All 47 fail on a defect of the old stage, not on a limit of Python or Lean.
The reasons are in each lane note (`notes` column of the CSV).

| why | stages |
|---|---|
| the question does not fix the answer or trace (hidden choice, undefined object, nothing asked) | 16.15, 24.2, 24.3, 24.8, 24.12, 24.13, 24.15, 25.2, 25.4, 25.5, 25.12, 26.2, 26.5, 26.12, 71.2, 71.3, 71.4, 71.5, 71.7, 71.8, 71.10 |
| the answer is printed in the question | 24.1, 25.11, 25.14, 26.3, 26.6, 26.8, 26.11, 26.14, 71.9 |
| the wording tells the verdict, or the verdict is constant | 8.2, 23.3, 26.4, 26.10, 26.13, 27.7, 27.10, 32.8, 32.11 |
| the answer is a route name | 16.18, 27.9 |
| one question, different answers | 6.5.1, 6.5.3 |
| false or vacuous premise | 23.7, 24.9 |
| broken instance, or a duplicate stage | 71.1, 71.6 |

Most of these now have a sibling stage that removes the cause (half-drop
siblings, SIB-BESIDE, SIB-71).

## 3. The 1,022 never-attempted stages, bucketed

Method: 3 draws per stage (seeds 1-3, difficulty 1.0) from `dump_never.py`,
the generator source, and 80-400 extra draws per generator where a claim
needed a count. Each stage has one PRIMARY bucket, an optional SECONDARY, and
one line of evidence. Bucket definitions: [coverage-2/classifier-brief.md](coverage-2/classifier-brief.md).
READY means "ready on reading"; no Python or Lean record was written or run.

| bucket | old | sibling | 0-8 (Python) | 9-30 (Lean) | 31-84 (probe) |
|---|---:|---:|---:|---:|---:|
| **READY, clean** | 422 | 99 | 164 | 66 | 291 |
| READY, with a secondary defect | 116 | 2 | 36 | 29 | 53 |
| READY, with a secondary LEAN-HARD | 14 | 2 | 0 | 1 | 15 |
| UNGROUNDED | 202 | 3 | 5 | 43 | 157 |
| LEAK | 58 | 0 | 8 | 32 | 18 |
| DUPLICATE | 49 | 2 | 0 | 8 | 43 |
| VERDICT-TELL | 17 | 0 | 0 | 14 | 3 |
| NOT-A-VALUE | 16 | 0 | 0 | 14 | 2 |
| LEAN-HARD | 13 | 2 | 0 | 12 | 3 |
| OTHER | 5 | 0 | 5 | 0 | 0 |

Secondary defects on the 118 READY-with-defect rows: LEAK 55, UNGROUNDED 27,
VERDICT-TELL 14, DUPLICATE 12, COLLISION 4, NOT-A-VALUE 3, OTHER 3. Many can be
removed with a `degenerate:`/`exclude:` predicate (under the 50% floor) instead
of a sibling.

### What the buckets mean for the work

| kind of work | stages | what it takes |
|---|---:|---|
| **lane work only** | 521 | Lane blocks at STYLE v2.2, records, admission. Nothing in the old stage blocks it. |
| lane work plus a predicate, or a sibling | 118 | Decide per stage from the secondary evidence. |
| **a sibling stage first** (old stage defective) | 296 | UNGROUNDED 205, LEAK 58, VERDICT-TELL 17, NOT-A-VALUE 16. Same kind of work as the half-drop siblings. |
| none (a duplicate of another stage) | 51 | The original stage carries the content. |
| a maintainer ruling | 31 | LEAN-HARD in bands 9-30 has no Python fallback under Spec 02 C-10 (13 of the 31). |
| not a stage | 4 | 2.30, 3.1, 3.15, 3.15.3 are parent ids with no generator. |

If the 521 lane-only stages are done, old-stage coverage goes from 135 to
about 557 of 1,106 (50%); the rest needs siblings or rulings.

## 4. The concrete reasons, by bucket

**UNGROUNDED (205).** 102 are the old 72-84 stages and 69.1-70.6, whose
templates never ask for the quantity that is the answer (the GENERIC,
LABEL-ONLY and MISLEADING classes of [QUESTIONS-71-84.md](QUESTIONS-71-84.md));
their SIB-71 siblings are the fix and are 103/110 READY. Other patterns: a
generic "Complete the target proof state for {title}" template (19.10-19.18,
band 28, band 20, 30.7/30.8/30.12); a hidden convention that decides the
answer (18.2 tie-break, 33.15 eigenvector sign, 38.2-38.6 which axiom to
report, 50.3.4 exponent mod phi, 83.9 eigenvalue order); undefined symbols
(64.8-64.13 models D/H/K/L, 67.4-67.6 constraints, 21.13 D and P); 15 TERM
stages that depend on the pending TERM ruling.

**LEAK (58).** Canned instance banks of 1-5 instances (most of bands 9-11,
30.5, 37.3); copy lanes (answer = a printed operand, ×1, t=0, the isolated
variable); constant 0/1 lanes; the printed angle returned (21.6, 21.7, 21.14);
answers one step from a printed number (40.7, 50.3.3, 59.4, 60.2.x, 61.2.3).

**VERDICT-TELL (17).** Bands 9-11 and 11.19: every lane has private
templates, so each verdict lane is constant and the wording decides it.

**NOT-A-VALUE (16).** Band 29 (10 stages): the answer is a fixture status
("artifact: claim verified/refuted"); band 11 route answers.

**DUPLICATE (51).** Band 22 (22.2-22.5 and 22.10 are 22.1), bands 58-62, 40,
38 (38.8 = 38.7; 38.11, 38.16, 38.18 = 38.10), cross-band (37.8 = 33.9, 39.8 =
38.9). Root CLAUDE.md already names the band 22/23/34 wrappers.

**LEAN-HARD (15 primary, 31 with secondary).** Mathlib (grep of the 3070
checkout; nothing compiled) has no arc measure, no unoriented inscribed-angle
or tangent-chord theorem, no triangle area or Heron, no angle-bisector ratio,
no Menelaus, no hyperbolic models; counts that need a long bijection
(Catalan, ballot, necklaces, Mantel); rank/eigen/diagonalizability predicates
with no `decide` path; `Real.log 0 = 0` against an infinite KL value. Mathlib
does have law of sines and cosines, Ptolemy, affine Ceva, power of a point,
`IsTangentAt` and inversion.

## 5. Wrong answers found on the way

Old stages (frozen; filed as D-31 in the live repair queue):
6.16.2 drops a valid solution on 67/300 draws; 6.13.4 is wrong on 8/400;
6.21.2 uses an unstated rounded power; 11.19 answers `sgn(det(M))` with the
determinant.

Sibling stages built in commit 1fef56f (ours, being fixed by W-SIBFIX): 81.15
answers "possible" for a non-homeomorphic pair on 57/200 draws; 80.13 has a
verdict tell; 81.10 answers a different quantity than it asks; 82.16 duplicates
82.13; 72.18 half-duplicates 72.12.

## 6. Limits of this report

- READY is a reading of the question and the code. No record was written,
  no Lean was compiled, no Python program was run for a READY stage.
- Mathlib availability comes from grep, not from compiling a statement.
- Samples: seeds 1-3 for every stage, 80-400 seeds where a count was needed,
  difficulty 1.0 only.
- The LEAK threshold for small answer spaces (3-6 values) and the
  LEAK-vs-VERDICT-TELL choice in bands 10-11 are judgement calls; the
  classifiers estimate 10-20 rows could move.
- `coverage_buckets.py` and `dump_never.py` read the registry at 561f787 and
  write to /tmp paths; they are kept here to reproduce the numbers.
