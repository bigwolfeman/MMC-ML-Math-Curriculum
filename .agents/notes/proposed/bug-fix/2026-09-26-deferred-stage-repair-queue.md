# Agent Note: Deferred stage repair queue, live continuation (D-22 onward)

Status: proposed

Date: 2026-09-26. Author: Claude (agent RQ). vlt threads
`deferred-stage-repairs` (items) and `trace-design` (context).

## Problem

The deferred repair queue lives at
[`archived/ai-notes/07-29-2026/Deferred-Stage-Repairs/00-repair-queue.md`](../../archived/ai-notes/07-29-2026/Deferred-Stage-Repairs/00-repair-queue.md)
(D-1 to D-21). That file is under `.agents/notes/archived/`, and
[`archived/ai-notes/README.md`](../../archived/ai-notes/README.md) says the
imported files are frozen: "Do not edit them. If something here needs
correcting or superseding, write a new note in the normal
`.agents/notes/{proposed,implemented,...}/{class}/` tree that says so and
cross-links back."

The Spec 02 trace-design work (families G1 to G9, docs
`docs/specs/02-track-b-curriculum-and-rl/traces/band-*/`) found about 40
defects in old generators. The maintainer's ruling for Spec 02 is that old stages are
never edited (R1): each defect becomes a requirement on a corrected sibling
stage (the family files' §8 "Beside-stage requirements", ids like `B-11`,
`B-E3`). The 2026-07-29 policy says the same thing for the curriculum: run
first, repair later, file every defect. The defects need one filed record with
a real reproduction, so that a later repair pass does not start from agent
prose.

## Proposal

This note is the live queue. It continues the archived queue's numbering
(D-22 onward) and its entry format. The archived file stays the record for
D-1 to D-21 and for its "Rulings, do not re-raise" section, which still
applies. Read that section before filing here.

Every entry below was reproduced on 2026-09-26 at `71a871c` (working tree
clean for `src/`), through the training path (`generator.generate(difficulty=1.0,
_rng=random.Random(seed))` then `create_spinner(seed).spin_problem` then
`ProblemFormatter.format`), seeds 1-400 unless the entry says otherwise.
Harness: `/tmp/claude-1000/rq/harvest.py` (not committed; it is 40 lines and
copies `scripts/trace_design/dump_lanes.py`'s loop but keeps every record).
"Share" is draws out of 400 at difficulty 1.0. `B-*` ids point to the §8 row
of the named family file, which holds the sibling requirement.

Severity words: WRONG-ANSWER, CRASH, LEAK (the question or a pre-answer token
decides the answer), NON-UNIQUE (the question admits another correct answer
or trace), UNGROUNDED (the trace or answer uses something the question does
not state), DEGENERATE (a draw with no work, or a constant or tiny pool),
COSMETIC.

### Rulings 2026-11-06 (the maintainer; do not re-raise)

The maintainer: "if I do not name it, use your best judgment." Rulings 1, 2, 4 and 6
are the orchestrator's recommendations under that instruction; 3, 5 and the
none plan the maintainer named.

- **The none plan.** A `none` coverage row adds no training row (measured: 0
  pool rows come from a none lane). The defect behind it does reach training:
  the same question is in the old DSL corpus, and the ideal schedule's Phase A
  trains every old stage once. So: (a) one ledger of every none row with a
  checked defect class; (b) a stage whose none reason breaks the pretraining
  contract (a copy, an unstated rule, an unasked field, a constant label) is
  held out of Phase A until its generator is fixed; (c) fix those generators.
  The maintainer: "that's a good resolution to none." This is the go-ahead to edit the
  old generators for those defects; each fix is verified like a stage change.
- **1. Small instance pools (D-83).** One admission rule, not hand-picked
  lanes: a lane with fewer than N distinct instances over seeds 1-400 is held
  out of the pool. N is measured and stated where the rule lives.
- **2. `1x`, `+0`, `y^1` the question writes.** Keep N-58: the record keeps a
  step the question writes.
- **3. Path answers (68.2 `5 via S-A-T`).** The comparator's
  ambiguous-hyphen gate stays strict. The 68.2 generator changes its path
  separator so the answer does not use hyphens.
- **4. Answers that append unasked fields (39.8, 39.12, 39.14, 40.1, 40.4,
  40.8) and unstated witness rules (39.6, 39.7, 40.11).** Fix the answer: the
  verdict only. The question fixes the procedure; it does not grow to match a
  padded answer.
- **5. Deprecated parent stages (50.2, 50.3, 51.2, 51.3, 51.5; no schedule
  trains them).** Held out of the pool, so the pool equals what is trained.
- **6. Python lanes for library calls in Lean-only bands.** Yes, for number
  theory, counting and linear algebra (band 33 teaches no `sympy.Matrix`
  method today).

## Alternatives considered

- **Append to the archived queue file.** Rejected: the archived subtree is
  frozen by its own README, and editing it would break the rule that makes
  the imported history trustworthy.
- **One note per defect.** Rejected: about 40 small items, most in six files.
  One queue note keeps the "check the queue before filing" step to one read,
  as the archived queue did.
- **Only the family files' §8 tables.** Rejected as the only record: those
  tables are sibling requirements for Spec 02 tool records, keyed by family,
  and some rows are tool-format limits, not generator defects. The queue is
  keyed by generator file and carries the reproduction.
- **Put the pointer into the archived queue.** Not done, for the same frozen
  rule. The root `CLAUDE.md` still names the archived path; a one-line pointer
  there to this note is the maintainer's call, not RQ's (RQ may edit only the queue).

## Acceptance criteria

- Every entry names file:line, seed, observed and expected output, share, and
  severity, measured on real draws.
- No entry duplicates the archived queue, the 07-24 ledger, or the root
  `CLAUDE.md` known-defects list without saying so.
- A repair pass closes an entry only with a gate test that fails on the old
  generator, per the archived queue's "Before repairing anything" rules.

## Risks

- Line numbers drift. Every entry gives a function or a quoted string next to
  the line.
- Old stages are frozen (R1). "Fix" below describes the corrected sibling or a
  post-run repair; it is not a request to edit the old generator now.
- Band 71 has not been trained (the composed run stopped at 70.6), so D-28 has
  not reached training data. The other entries have.

---

# Queue

### D-22 — 32.12 zero-matrix redraw guard never fires; a zero draw raises `AssertionError`
Stages:   32.12 (both lanes)
Files:    generators/linear_algebra.py:1333 (`if a != [[0, 0], [0, 0]]`), :1342 (`assert rank == ...`); `_rmat` at :131 returns a tuple of tuples
Status:   QUEUED
Severity: CRASH, low rate, not reachable as a run kill today.
Evidence: `_rmat` returns `((0, 0), (0, 0))`, and a tuple never equals a list, so
          the loop exits on the first draw. Scan of seeds 1-100,827: 5 raises,
          at seeds 10129, 23791, 41432, 53915, 100827, each
          `AssertionError: (((0, 0), (0, 0)), 0, 0)`. Rate 5.0e-5 per draw
          ((1/13)^4 = 3.5e-5 expected from `_rmat(rng, 2, 2, -6, 6)`); 0 of
          seeds 1-400. Expected: the guard redraws, or the stage answers
          `det=0,rank=0`.
Reachability (read from code, not run end to end):
          - `ShardManager._generate_shard` (datasets/shard_manager.py:1011-1027):
            catches every exception per sample. With `require_certification`
            (set in `configs/morph_seed_512_stage1.yaml:99`) the sample is
            quarantined and redrawn. Without it the slot becomes a 1-token pad
            sample of type `error` with a logged warning. The overlong redraw
            path (:1091) catches too. No worker or run dies.
          - `datasets/synthetic.py:359` and `curriculum/sampler.py:348` catch.
            `curriculum/mixer.py:505` does not, but its caller
            (synthetic.py:381) is inside the catch.
          - `rl/source.py:60` → `_generate_problem` (:216) has NO catch. A
            stage-bundle RL source that includes 32.12 and draws one of these
            seeds aborts `compile_source_tasks`, and it aborts the same way on
            every retry because the seed is derived from the recipe. No file in
            `configs/rl/` names band 32 today.
Fix:      compare against a tuple (or `any(any(r) for r in a)`), and keep the
          assert. Sibling requirement B-3 in
          `band-32-linear-algebra/linear-algebra-1-rank.md`.
Gate:     a test that forces `_rmat` to return zeros once and asserts a nonzero
          matrix comes back; a catch in `rl/source.py` is a separate decision.

### D-23 — band 32 `_spin` and builders: dropped target, lane-only wording, lane-dependent `q_core`, non-unique certificate, copy draws
Stages:   32.1-32.12 (the `_spin` items also reach band 33, which shares `_spin`; not measured there)
Files:    generators/linear_algebra.py
Status:   QUEUED
Evidence (seeds 1-400 per stage):

| item | file:line | severity | share | seed: observed → expected |
|---|---|---|---|---|
| a. `Solve this {subject}. Values: {surface}.` drops `q_core`, so the question does not say what to compute | :140 | UNGROUNDED | 35-51/400 per stage (32.1 49, 32.4 47, 32.12 41, 32.9 35) | 32.12 seed 2: `Solve this computational Linear Algebra Assembly. Values: A=[[−6,−5],[−5,−1]].` → `det=−19,rank=2`; expected: the question asks for det and rank |
| b. subject case: `title[:1].lower() + title[1:]` | :136 | COSMETIC | same draws as (a) plus every `Degenerate {subject}` draw | 32.5 seed 28: `Degenerate linear Systems:` |
| c. `Edge case —` / `Degenerate {subject}:` templates are appended only when `lane == "edge"` | :147-151 | LEAK in 32.4, 32.5 (the edge lane is exactly the reject lane); false wording elsewhere | 32.4 14/400, 32.5 12/400, every one `rejected:…`; 12-18/400 in the other stages | 32.4 seed 66: `Edge case — Compute the matrix product AB. …` → `rejected:incompatible_dimensions` |
| d. 32.8 singular lane `q_core` is `Compute the inverse A⁻¹.`, invertible lane `… A⁻¹ of the 2×2 matrix.` | :498, :535 | LEAK | 352/400 (63/63 short → reject, 289/289 long → matrix) | seed 1 short → `rejected:singular_matrix`; seed 3 long → `[[3/29,5/58],[−1/29,4/29]]` |
| e. 32.11 certificate is not unique when c1 ∥ c2 and the answer is yes | builder :638-700 | NON-UNIQUE | 108/400 (95 standard, 13 edge); 315/400 draws have c1 ∥ c2 | seed 7: `c1=[−4,3], c2=[12,−9], target=[4,−3]` → `yes,c=(−1,0)`; `(0,−1/3)` is also correct. Seed 10: target 0 → `(0,0)`; `(3,1)` also correct |
| f. 32.1 / 32.3 draw `c = 0`, so the answer is `v` or `A` as printed | :162 `_ri(rng,-5,6)`, :206 `_ri(rng,-4,5)` | DEGENERATE | 32.1 29/400, 32.3 48/400 | 32.3 seed 3: `A=[[8,−5],[2,6]], …, c=0` → `[[8,−5],[2,6]]` |
| g. 32.6 rational divisor not bracketed | :405 `R2←R2÷{_par(e)}` | COSMETIC (trace) | 52/400 | seed 1: `R2←R2÷48/7=[0,1]` reads as `(R2÷48)/7` |

Fix:      one template set for both lanes with `q_core` in every template; one
          `q_core` per stage; 32.11 states the certificate convention or asks
          yes/no; `c ≠ 0`; `_grp` at :405. Sibling requirements B-1, B-2, B-7,
          B-8, B-11, B-12 in `band-32-linear-algebra/`.
Gate:     per stage, the rendered question contains `q_core`; the answer is
          not predictable from the template id (collision over lanes).
Not duplicate: the 07-24 audit §0(b) named 32.1/32.3 only for fused
          arithmetic, a different defect.

### D-24 — 15.5 domino lane answers `possible` from equal colour counts
Stages:   15.5 `domino_coloring_obstruction`
Files:    generators/combinatorics/strategy.py:617 (`possible = black == white`)
Status:   QUEUED
Severity: WRONG-ANSWER (unsound inference). Equal counts are necessary, not
          sufficient: the region {(0,0),(0,3)} has one square of each colour
          and no tiling (kernel-checked, `traces/NONE-LANES-1.md` §3).
Evidence: 17/400 draws answer `possible` (114 `not possible`). Seed 11:
          "Using a coloring invariant, decide whether 32 black and 32 white
          squares admit a domino tiling." → `possible`. Expected: the question
          states the region, or `possible` is not an answer the counts can give.
          Counts are drawn independently from 8 values, so the verdicts are
          unbalanced (B-3).
Fix:      sibling B-1 in `band-15-combinatorics/strategy.md` (state the region;
          `possible` only with a canonical tiling).

### D-25 — number theory `theorem_families.py`: false bound, non-unique witness, copy lanes, questions that ask for the wrong quantity
Stages:   16.14, 16.15, 23.7, 23.8, 23.10, 23.12
Files:    generators/number_theory/theorem_families.py
Status:   QUEUED

| item | file:line | severity | share | seed: observed → expected |
|---|---|---|---|---|
| a. 16.14 `negative_d_reject` trace: `bound: y>0 → x²+ky²≥k+1>1 ✗`. `≥k+1` is false for every k (x = 0 gives k); `>1` is false at D=−1, where (0,1) solves x²+y²=1 | :892 | WRONG-ANSWER (trace line; the verdict label is not re-checked here) | 94/400 draws print the line; 14/400 have D=−1 | seed 25 (D=−1) prints the line; expected `x²+ky² ≥ k`, and a D=−1 case that is not "✗" |
| a2. (found here) 16.14 `given:` prints `x^2--10y^2=1` | same lane | COSMETIC | 94/400 | seed 9 |
| b. 16.15 `construct` returns the first pair found; 25 and 65 have two representations; order (x ≤ y) and sign are not stated | :1045 (`_sum_two_squares(n)`) | NON-UNIQUE | 35/400 two representations; order/sign convention unstated on all 137 construct draws | seed 7: n=25 → `(0, 5)`, `(3, 4)` also; seed 8: n=65 → `(1, 8)`, `(4, 7)` also |
| c. 23.7 every premise `x²=m·y²` with y > 0 has m ∈ {2,3,5,7}, so no pair exists; any y' is provable ex falso | descent lanes | NON-UNIQUE (vacuous premise) | 400/400 | seed 1: `x^2=2y^2, assume minimal y=10` → `5` |
| d. 23.8 template "Given one root of … produce the smaller second root." gives no root | :1681 | COSMETIC (the answer is still the smaller root) | 53/400 | seed 5: `t^2−207t+10,692=0` → `99` |
| e. 23.10 `prime_3_mod4_obstruct` and `residue_sum_obstruct` print the answer | lanes at :1733, :1765 | LEAK | 100/400 + 94/400, every draw of both lanes | seed 1: `(prime p=43)` → `43`; seed 9: `x^2+y^2==6 mod 8` → `6` |
| f. 23.12 `lte_then_residue` asks for a "target residue mod 4" and answers v₂(bᵉ−1) (3, 4, 5, 6) | :1854 | UNGROUNDED | 97/400 | seed 5: `prime=2, base=9, exponent=2, target residue mod 4` → `4`; expected the question names v₂(b^e−1) |
| g. 23.12 `pell_then_modular` asks for a "y-parity target" and answers the fundamental solution | :1869 | UNGROUNDED | 94/400 | seed 9: `x^2-5y^2=1, y-parity target` → `(9, 4)` |
| h. 23.12 `crt_then_euler` CRT pair is a literal | :1892 (reported as :1882; the file moved 10 lines) | DEGENERATE | 109/400, one pair `x==2 mod 5, x==3 mod 7` in 109/109 | seed 2 |
| i. (found here) 23.12 `residue_then_descent` answer is constant | lane | DEGENERATE | 100/400 all `no positive-integer solutions` | seed 1 |

Fix:      sibling requirements B-E1, B-E3, B-E5, B-E8, B-E10 (`diophantine.md`)
          and B-R2, B-R4 to B-R7 (`recognition-descent-assembly.md`).
Not duplicate: the CLAUDE.md "wrapper that wraps nothing" item covers the
          band-23 subclasses of band-16 (:1327+), not these lanes.

### D-26 — 27.2 verdict read off point names; 27.8 secant length 1 prints the answer; 27.6 wording
Stages:   27.2, 27.6, 27.8
Files:    generators/proof_machinery_b3b.py (27.2 builder from :380; 27.6 template :733); generators/proof_machinery.py:1166 (`pc = rng.choice(divisors)`, divisors include 1)
Status:   QUEUED

| item | severity | share | seed: observed → expected |
|---|---|---|---|
| a. 27.2 `on_circle`, `foot`, `midpoint` lanes: one answer per lane, and the lane is visible from which points the question names (O, r² / Q, F / M). The trace computes nothing: `claim`, `prove_leaf: L_inc`, `check: recompute L_inc` | LEAK | 232/400 (81 + 79 + 72) | seed 1: `O=[9, -7], r²=29, P=[14, -5]` → `on_circle(P,O)`; expected a question that asks one relation and draws both outcomes |
| b. 27.8: when one secant length is 1, the other is PA·PB and the question prints it | DEGENERATE (copy) | 102/400 answers equal a printed length (92/400 have a length 1). The family file reports 114/400; not reconciled | seed 4: `PA=11, PB=5, PC=55, PD=1 … report PA*PB` → `55` |
| c. 27.6 gives O and r² and asks "cyclic via a common circumcircle"; three of A-D are on ⊙(O, r²) in every draw, so the answer is right but the question names a different test | COSMETIC | 400/400 | seed 1 → `not_cyclic(ABCD)` |

Related, not a duplicate: 07-24 ledger P2-5 recorded the 27.2 verdict in the
trace's `family=` token. That carrier is gone (2026-09-04 metadata sweep); the
question carrier in (a) is what remains.
Fix:      sibling B-30 to B-32, B-35, B-36 in `band-24-27-proof-machinery/proof-machinery.md`.

### D-27 — optimization `foundations_convex.py`: double minus, word hyphens folded to U+2212, `1/(x)`, set-builder variable, objective-free question
Stages:   65.1, 65.3, 65.4, 65.6, 66.1, 66.3, 66.4, 66.6
Files:    generators/optimization/foundations_convex.py
Status:   QUEUED

| item | file:line | severity | share | seed: observed |
|---|---|---|---|---|
| a. `-(x-{c})^2` / `^4` with negative c | :1329, :1383 | COSMETIC | 65.4 77/400 | seed 4: `−(x−−1)^2−3` |
| b. `_glyph` folds every ASCII minus, including word hyphens | :199 | COSMETIC | 66.3 129/400 `first−order`; 66.1 54/400 `convex−combination`; 66.4 31/400 `max−affine`; 65.3 25/400 `quadratic−degenerate` | 66.3 any |
| c. pole at 0 printed `1/(x)` | :910, :931, :1563, :1585 (`1/({_shift_expr(p)})`) | COSMETIC | 65.1 22/400, 65.6 21/400 | 65.1 seed 8: `optimize $1/(x)$` |
| d. `D=\{z:4x+4y\le9\}` binds z and uses x, y | :1752 | COSMETIC | 66.1 42/400 | seed 12: `D=\{z:x+2y\le1\}` |
| e. 66.6 template never states the objective; trace line 0 is `obj=f(x)=x^2` in all 32 draws | :2559 | UNGROUNDED (constant line; the answer `no feasible x` does not need f) | 32/400 | seed 12 |

Fix:      sibling C-7, C-9 (`convex-sets-functions.md`) and B-2, B-3, B-4,
          B-11 (`foundations-convex.md`).

### D-28 — band 71 `verified_goal_breadth.py`: wrong witness, self-contradicting 71.1 trace, 71.6 is 71.4
Stages:   71.1, 71.6, 71.7 (not trained yet)
Files:    generators/verified_goal_breadth.py
Status:   QUEUED

| item | file:line | severity | share | seed: observed → expected |
|---|---|---|---|---|
| a. 71.7 diverging geometric witness is `r−1`, not `\|r\|−1` | :314 | WRONG-ANSWER | 54/400 (every r < −1 draw; 113 draws diverge) | seed 1: trace `eval: 17/16−1=1/16`, answer `diverges,r−1=-33/16`; expected `1/16` |
| b. 71.1 `bound_pair` terms are hard-coded `[b+1/2, b+1/3]` (always decreasing) and do not belong to the sequence the monotone check uses | :192 | WRONG-ANSWER (trace values contradict each other; the verdict label follows the sign and is not wrong) | 394/400 print `a₂−a₁` ≠ printed `a₂ − a₁`; 203 of them also claim `a_n↑` next to a₁ > a₂ | seed 1: `a₂−a₁=1/3`, then `a₁=5/2`, `a₂=7/3`; seed 5: `a₂−a₁=−3/4` vs `3/2`, `4/3` |
| c. 71.6 draws 71.4's instance | :228 `stage in {"71.4", "71.6"}` | DEGENERATE (duplicate stage) | 400/400 identical trace and answer; only the question sentence differs | seed 1 both: `even_limit=8/2, odd_limit=0/1` |

Fix:      sibling B-1, B-3, B-6 in `band-71-real-analysis/verified-goal-71.md`.
Note:     the archived queue's D-16 remainder says numeral-only flags on 71.7
          and 71.9 are "the computation reading back, not a tell". That is a
          different claim; (a) is a wrong value, not a tell.

### D-29 — degenerate operands: multiply by 1, divide by 1, a ÷ a, tiny pools
Stages:   2.3, 2.10.x, 2.12.x, 3.5, 4.4.3, 4.4.5, 4.4.6, 8.7
Status:   QUEUED
Severity: DEGENERATE. The value is correct; the answer is a copy of an operand
          or `1`, so the draw teaches no computation.

| stage | file:line | share | seed: observed |
|---|---|---|---|
| multiplication (operand 1) | generators/arithmetic/binary_op.py:145 `rng.randint(1, 9)` | 2.3 43, 2.10 11, 2.10.1 40, 2.10.2 8, 2.10.3 8, 2.12 11, 2.12.1 47, 2.12.2 7, 2.12.3 7, 2.12.4 4 (of 400; 1%-12%) | 2.10.2 seed 2: `1 \times 969` |
| 4.4.5 divisor 1 | generators/decimals/arithmetic.py:98 (`randint(1, 9)`) with the accept-first loop :818-827 (`a_int % 1 == 0` always passes) | 116/400 (29%) | seed 3: `8.2 ÷ 1` → `8.2` |
| 4.4.3 factor 1 | arithmetic.py:98 | 22/400 | seed 6: `1 \times 8.5` |
| 4.4.6 a ÷ a | arithmetic.py:862-873 (the Dec÷Dec loop; the reported :818-827 is the Dec÷int loop and does not serve 4.4.6) | 54/400, modal answer `1` | seed 19: `4.2 / 4.2` → `1` |
| 3.5 a/b ÷ a/b | generators/fractions/core_v2.py (division builder; line not pinned) | 16/400 | seed 13: `\frac{2}{6} / \frac{2}{6}` → `1` |
| 8.7 `boundary_gap_generate` | generators/number_theory/strategy.py:1171 | 52/400 draws, 5 distinct instances | `(5, 12, 13)` 14, `(199, 19,800, 19,801)` 13, `(3, 4, 5)` 10 |

Fix:      sibling B-5 (`band-02-arithmetic/multiplication.md`), B-3, B-8
          (`band-04-decimals/arithmetic.md`), B-7 (`band-03-fractions/core.md`),
          B-16 (`band-08-number-theory/strategy.md`).
Side observation, not filed: 2.10.3 and 2.12.3 also draw 1×3 / 2×3 (and 1×4 /
2×4) shapes, 110/400, and on the same seed they repeat 2.10.2's / 2.12.2's
question (85/400). This reads as the deliberate shape-variety mix; not
diagnosed further.

### D-30 — band 9 verdict lanes: template decides the verdict; scale direction unstated
Stages:   9.2, 9.3, 9.5, 9.6
Files:    generators/geometry/foundations_strategy.py
Status:   QUEUED

| item | file:line | severity | share | seed: observed → expected |
|---|---|---|---|---|
| a. 9.5 `solve_scale_from_sides` does not say which way the scale factor goes; the DSL divides the first side by the second | :873 | NON-UNIQUE | 42/400 | seed 5: `BC=200 and EF=198` → `100/99`; `99/100` is the other reading |
| b. 9.3 `validate_isosceles_angles` always answers `consistent`, and names no vertex for any angle | :567 | LEAK (constant per template) | 42/400, 42/42 one answer | seed 13: `AB=AC has angles 12°, 84°, 84°` → `consistent isosceles angles` |
| c. 9.2 converse lanes: one answer per lane; the question does not say which angle is at which line | :302-442 | LEAK | `converse_parallel_check` 30/30 `parallel`, `same_side_converse` 36/36 `parallel`, `reject_parallel_claim` 35/35 `reject` | seed 13: `both measure $60°$` → `parallel` |
| d. 9.5 `validate_similarity_ratios`, 9.6 `validate_common_height` state that the two ratios are equal | :911, :1106 | LEAK | 47/400 and 42/400, one answer each | 9.5 seed 17: `both equal $3/2$` → `consistent ratios` |
| e. `{{GEOMETRY_DETERMINE_QUERY}} the claim.` gives "Compute the claim." | :362, :442, :602, :1141, :1269 | COSMETIC | 28/400 each in 9.2, 9.3, 9.6 | 9.2 seed 7 |

Rulings checked: the archived rulings mark 9.2 as a deliberate claim-echo.
That ruling is about the value lanes (`alternate_interior ∠1=31°` → `31°`), not
the verdict lanes in (b)-(d), so it does not cover them. Item (e) is one more
instance of the root `CLAUDE.md` defect "the shared query banks are not
position-aware" (`language/banks/queries.py`, curriculum-wide sweep); file it
with that sweep, not as a band-9 repair.
Fix:      sibling B-1, B-15, B-16, B-17, B-18, B-14 in `band-09-geometry/foundations-strategy.md`.

### D-31 — wrong DSL answers found by COVERAGE-2 (bands 6 and 11)
Stages:   6.16.2, 6.13.4, 6.21.2, 11.19
Status:   QUEUED
Severity: WRONG. The certified answer is false on a share of draws.
Found by: COV-A (COVERAGE-2, 2026-09-27; `docs/specs/02-track-b-curriculum-and-rl/traces/COVERAGE-2.md`).

| stage | file | share | seed: observed → expected |
|---|---|---|---|
| 6.16.2 `piecewise_solve` | generators/algebra/piecewise.py | 67/300 | `{4x − 2, x < 0; −3x, x ≥ 0} = −22` → `x = −5`; the valid non-integer solution `22/3` is dropped (sympy check) |
| 6.13.4 `literal_formula_rearrange` | generators/algebra/literal_equations_advanced.py | 8/400 | `χ = Z + z + h for h` → `χ − Z + z`; expected `χ − Z − z` |
| 6.21.2 `exponential_modeling_6_21_2` | generators/algebra/modeling_scale.py:717 | rounded power on every draw | `P=5.326×10^5, r=1%, t=11` → `594,402.00`; `P(1+r)^t = 594,204.96`; the rounding is never stated |
| 11.19 `vector_matrix_geometry_bridge_11_19` | generators/geometry/vector_matrix_bridge.py | the sgn lane | `What is sgn(det(M)) for M=(1,2;3,4)?` → `−2` (the determinant); expected `−1` |

The certification oracle passed all four, so each stage also needs an oracle
that recomputes the answer by an independent route. Old stages are frozen:
the fix is a sibling per stage (maintainer R1).

Measured again 2026-11-07 (W-NONE none-ledger census, seeds 1-400): 6.21.2 is
wrong by more than rounding to the cent. The trace rounds intermediate powers
and writes each rounding with `=` (`$(1.01)^2 = 1.02$`, `$(1.01)^5 = 1.02 ×
1.02 × 1.01 = 1.051$`, `$(1.01)^11 = 1.051^2 × 1.01 = 1.116$`), and the error
reaches the answer: 172 of 288 parsed draws are off from P(1+r)^t by more than
0.5 (seed 2: 594,402.00 against 594,204.96). So D-51's fix (state "to the
nearest cent") is not enough: the generator must compute the power exactly and
round once. 6.21.2 is held from every DSL phase (none ledger, trigger
`false_equality`) until then.

### D-32 — bands 2-3 arithmetic: truncated left-to-right quotient, constant `≠` verdict, ±100 operand pool, two-fraction fallback
Stages:   2.16.2, 2.16.3, 2.17.2, 2.17.4, 2.17.5 (a); 2.20-2.23, 2.26 (b); 2.27 (c); 3.13.4 (d)
Status:   QUEUED
Severity: WRONG (a); CONSTANT-VERDICT (b); DEGENERATE (c); OFF-SPEC SHAPE (d).
Found by: leaf L2 of the bands 2-6 tool-form build (2026-09-27); reproduced
by the orchestrator from fresh draws, seeds 1-400, difficulty 1.0.

(a) `generators/arithmetic/pemdas_v2.py:525-536`, lane `left_to_right`. The
generator draws `product = quotient * c` and then walks `a` down until it
divides `product`, but stops at `a = 2` when `product` is odd, so `b =
product // 2` truncates and `a × b ÷ c` is not the stated quotient. Seed 211
of 2.16.2: `2 × 10 / 7` → `3` (true value 20/7). Seed 34 of 2.17.2:
`2 × 981 ÷ 13` → `151` (true 1962/13). Orchestrator count (a regex that parses
most, not all, question forms): 2.16.2 2/48, 2.16.3 5/42, 2.17.2 6/54, 2.17.4
2/37; 2.17.5 0/61 in seeds 1-400 but 2 in seeds 401-1200 (445, 1061). L2 counted 22 over 2.16.2-2.17.4 with its full parser.

(b) `generators/arithmetic/comparison_v2.py:192` and `negative_v2.py:626`: the
`≠` templates never draw an equal pair, so the answer is `1` on every `≠`
draw (orchestrator: 2.20 31/31, 2.21 27/27, 2.22 30/30, 2.23 31/31, 2.26
30/30). The wording decides the verdict.

(c) `generators/arithmetic/substage_basic.py:546,559`, 2.27: one operand is
±100 on 99/400 draws (L2: the factor on 97, the quotient on 94). Same class as
D-29.

(d) `generators/fractions/advanced_v2.py:1188-1197`, 3.13.4
`fraction_multistep_parens`. When the bracketed part of the four-fraction
expression is zero and is then a divisor, `ZeroDivisionError` is caught and the
attempt is replaced by a two-fraction `a + b` problem, a shape the stage does
not teach; the ranking loop can then pick it. Seed 944: `$\frac{1}{2} \+
\frac{2}{5}$` → `9/10`; seed 1093: `$3/4 + 2/6$` → `13/12`. 0 of seeds 1-400,
2 of seeds 401-1200 (found by the orchestrator's held-out admission). 3.13
drew 0 in seeds 1-3000. The `except` swallows the error path silently.

### D-33 — band 5: unstated rounding in 5.9.3, unstated dependent variable in 5.10.2
Stages:   5.9.3 (a); 5.10.2 (b)
Status:   QUEUED
Severity: WRONG (a); UNGROUNDED (b).
Found by: leaf L5 of the bands 2-6 tool-form build (2026-09-27); reproduced
by the orchestrator, seeds 1-400, difficulty 1.0.

(a) `generators/algebra/formula_substitution.py:478`, lane
`formula_constant_sqrt3_half_decimal`. The question states `√3 = 1.73` and
asks for `(r/2)√3`; the answer is rounded to two places, and the question
never says so. Seed 9: `$I = (r/2)√3$, $r = 99, √3 = 1.73$` → `85.64`; the
value is 85.635 = 17127/200. L5: 27 of 47 lane draws. Orchestrator: at least
21 of the 37 draws its parser read (Greek letter names not parsed).

(b) 5.10.2: `Change $9G + 3p = −16$ to slope-intercept form?` → `p = −3G −
16/3`. The question does not say which letter is the dependent variable, so
`G = …` is an equally valid answer.

Tool lanes (traces/band-05-algebra/): both lanes `beside`, with sibling
requests (WRONG-ANSWER, UNGROUNDED). Old stages stay frozen (maintainer R1).

### D-34 — band 6 `algebra_advanced.py`: a pole answered as a solution; fixed single-instance lanes
Stages:   6.8.2 (a); 6.1.5 (b)
Status:   QUEUED
Severity: WRONG (a); DEGENERATE (b).
Found by: leaf L6A of the bands 2-6 tool-form build (2026-09-27); reproduced
by the orchestrator, difficulty 1.0.

(a) `generators/algebra/algebra_advanced.py:808-817`, 6.8.2 `shift` lanes
(`a/(x+c) = b`). The generator draws `x` and `c` independently, so `x = −c`
happens; then `a = b(x + c) = 0` and the question is `\frac{0}{x + c} = b`,
which has no solution. The DSL answers the pole. Seed 34: `\frac{0}{x + 1} =
7` → `−1`; seed 196: `\frac{0}{x − 10} = 1` → `10`. Orchestrator: 20 of 593
shift draws in seeds 1-1200 (L6A: 3 of 186 in 1-400). The tool lane drops them
(`degenerate: search(r'\\frac\{0\}', q)`).

(b) `algebra_advanced.py:2449-2457`, 6.1.5 lanes `boundary_cancel`,
`zero_middle`, `negative_lead`: each lane is one fixed polynomial pair, so the
question and answer never change. Same class as D-29. Tool lanes `beside`.

Old stages stay frozen; the fix is a sibling per stage (maintainer R1).

### D-35 — band 6: two holes asked as "the hole", an unstated sign, unstated significant figures
Stages:   6.17.3 (a); 6.15.3 (b); 6.22.1 (c); 6.22.2 (d)
Status:   QUEUED
Severity: UNGROUNDED (a, b, c); NOT-A-VALUE (d).
Found by: leaf L6B of the bands 2-6 tool-form build (2026-09-27); (a) and (b)
reproduced by the orchestrator.

(a) `generators/algebra/function_behavior.py:535-536`, 6.17.3
`rational_function_features`: the second factors of numerator and
denominator are drawn independently, so they can be proportional, and then
r(x) has two holes while the question asks for "the hole". Seed 106:
`r(x) = (x − 1)(−x + 1,000)/(x − 1)(2x − 2,000)` → `(1, −1/2)`; x = 1,000 is
a hole too. L6B: 5 of 400 draws (26 of 8,000). The same question also prints
the denominator without brackets, so read as written it is `(x − 1)(−x +
1,000)/(x − 1) · (2x − 2,000)`. The tool lane drops the two-hole draws
(`degenerate:`).

(b) 6.15.3 `geom_find_ratio`: `a_1` and `a_k` are given and `r` is asked;
when k − 1 is even both r and −r fit and the question does not fix the sign.
L6B: 37 of 72 draws. Seed 7 (`a_4`, odd power) is sound. Tool lane `beside`.

(c) 6.22.1 `sci_product`, `sci_power`, `sci_quotient`: the answer is rounded to
3 significant figures, which the question never states (84/149, 85/120,
82/131 draws differ from the exact value). Tool lanes `none`, sibling
request.

(d) 6.22.2 (6 lanes): the written precision is the answer (`100.00` vs `100`),
which no comparator type reads. Tool lanes `none`; a sibling needs a
significant-figure answer type first.

Old stages stay frozen; the fix is a sibling per stage (maintainer R1).

### D-36 — 5.11.3: "excluded inputs" answered with the allowed set
Stages:   5.11.3 (`func_domain_sqrt_*` lanes)
Status:   QUEUED
Severity: WRONG.
Found by: tool leaf LET (2026-09-27); reproduced by the orchestrator, seeds
1-400, difficulty 1.0.

The sqrt lanes share a question template that asks for the inputs the
function excludes, but the answer is the domain. Seed 24: `Identify excluded
inputs for $G(y) = √(y + 4)$?` → `y ≥ −4` (the excluded inputs are `y < −4`);
seed 96: `… h(t) = √(t − 4)` → `t ≥ 4`. 24 of 149 sqrt-lane draws. The tool
lanes of 5.11.3 are `none` (no comparator type reads a condition), with a
sibling request.

Tool lanes (bands 2-6 build, traces/band-02-arithmetic/): (a) is `exclude:`d
where under the half floor and `beside` on 2.16.2/2.16.3 (sibling request);
(b) the `≠` templates are `exclude:`d; (c) is `degenerate:`d. The old stages
stay frozen; the fix is a sibling per stage (maintainer R1).

### D-37 — Band 20: the questions name a topic, not a problem; 8 stages draw a given the answer never reads
Stages:   20.1-20.6, 20.8-20.15 (every lane: `boundary`, `case_split`, `core`, `edge`, `precondition`, `witness`); 20.1 was the first found
Files:    generators/combinatorics/deep_strategy.py
Status:   QUEUED
Severity: LEAK (irrelevant given) and UNGROUNDED (question asks for a proof shape, answer is a count).
Found by: API-surface leaf B4 (2026-09-29); measured by the orchestrator, seeds 1-200 of every 20.1
generator, difficulty 1.0.

The Rook Polynomials questions state `(n=…, colors=…)`, and the answer is `n!` on every draw
whatever `colors` is (all six lanes, colors 1-4, 9, 10; 0 mismatches). So `colors` is noise the
model must learn to ignore. The question also asks for something else: seed 1 `Choose a deep
combinatorics proof shape for Rook Polynomials and Board IE (n=8, colors=1).` → `40320`. A tool
program that prints `math.factorial(8)` is right and teaches nothing about the question. The API
leaves moved their `factorial`/`perm` shapes to sibling requests (design/B4.md S-9..S-11). This is
one more instance of the ungrounded meta-prose class in root `CLAUDE.md` ("meta stages use generic
prose that never states the data").
Fix:      sibling: a Rook question that asks for the count and draws a board where the colors
          change it, or drop `colors` from the question.

Widened 2026-09-29 (orchestrator, `deep_strategy.py::_stage20_builder`, seeds 1-200 x 6 lanes =
1,200 draws per stage, difficulty 1.0). 14 of the 15 stages share the same 10 meta-prose templates
(`Audit the {title} leaf with n=# and colors=#.`, `Choose a deep combinatorics proof shape for
{title} (n=#, colors=#).`, `Close the {title} proof leaf (n=#, colors=#) without a tactic label.`
...). No template says what to count; the title is the only content. 20.7 is the exception: it asks
for R(#,#) and is not in this entry.

A given is "unread" when the answer is constant for every fixed value of the other given:

| unread | stages |
|---|---|
| `colors` | 20.1, 20.6, 20.9, 20.10, 20.12, 20.13, 20.15 |
| `n` | 20.11 |

The other six stages (20.2, 20.3, 20.4, 20.5, 20.8, 20.14) read both givens, but the question
still does not say which count is wanted. So no tool program can be grounded on these questions:
every record would be a formula chosen from the title. Spec 02 treats every band-20 lane as
`beside` (design exemplar, not admitted); the formulas move to sibling requests with real questions
(W2-B4).
Fix:      one sibling per stage with a question that states the object and the count (e.g. "How
          many ways can 5 non-attacking rooks sit on a 5x5 board?"); draw only the givens the
          count reads.

---

### D-38 — band 6: the DSL answer has the right value in a form the question did not ask for
Stages:   6.3.1 `factor_gcf`, 6.7.3 `same_den_subtract` `same_den_add` `same_den_unit_coefficients`, 6.13.4 `literal_formula_rearrange`
Files:    generators/algebra (the band-6 factoring, rational and literal-equation generators)
Status:   QUEUED
Severity: FORM (value right, form wrong); the tool channel rejects these draws (STYLE v2.5 L95, admission `answer_form_mismatch`).
Found by: orchestrator, 2026-09-29: form scan of the bands 2-6 admission snapshot (`scan26`), then band-6 admission
with L95, seeds 1-400 (24 draws rejected `answer_form_mismatch`).

| stage lane | seeds (1-400) | example | what is wrong |
|---|---|---|---|
| 6.3.1 factor_gcf | 8 39 76 258 317 326 394 | `Factor fully $15x^3 + 20x^2 + 5x$` → `5x(3x^2 + 4x + 1)` | only the GCF is taken out; the cofactor factors again, `5x(x + 1)(3x + 1)` |
| 6.7.3 same_den_subtract | 85 337 | `(2x − 2)/(x + 2) − (4x + 2)/(x + 2)` → `\frac{-2x − 4}{x + 2}` | the result is the constant −2, left unreduced |
| 6.7.3 same_den_add | 266 | `(2x + 8)/(x + 2) + (4x + 4)/(x + 2)` → `\frac{6x + 12}{x + 2}` | the constant 6, unreduced |
| 6.7.3 same_den_unit_coefficients | 69 | `(1x − 1)/(x − 1) + (1x − 1)/(x − 1)` → `\frac{2x − 2}{x − 1}` | the constant 2, unreduced (and `1x` in the question) |
| 6.13.4 literal_formula_rearrange, `(1/2)` formulas | 13 19 77 127 184 200 215 321 | `χ = (1/2)(p + υ)z` for z → `χ/(1/2×(p + υ))` | a nested fraction, `2χ/(p + υ)` |
| 6.13.4 literal_formula_rearrange, `(X − 1)Y` formulas | 95 241 253 268 302 | `υ = q + (ρ − 1)d` for q → `υ − (ρ − 1)×d` | NOT a generator defect: the DSL form is fine and `solve` prints it expanded. The tool lane can print it with `sympy.collect` / `sympy.apart` bind variants (B2 work); until then these seeds are declared too |

Fix:      the generators reduce to the asked form (factor the cofactor when the question says factor, reduce a
          constant quotient, clear the nested 1/2). The tool lanes keep `form-reject: D-38 ...` until a sibling
          or a repaired generator ships; L96 fails the moment the declared seeds and the measured ones differ.

---

### D-39 — 14.3: onto and bijective tables that state no carrier, and a bijection the answer never uses
Stages:   14.3 `surjective_missing_preimage`, `bijective_inverse_lookup`
Files:    generators/.../functional_equation_strategy.py (the 14.3 builder)
Status:   QUEUED
Severity: UNGROUNDED + LEAK
Found by: H4 survey, 2026-09-29, seeds 1-400 at difficulty 1.0 (H4-1..H4-5).

| lane | defect | class | evidence |
|---|---|---|---|
| surjective | "Complete the finite onto table" states no codomain, so "onto" does not fix the missing value | ungrounded data | 32/131 draws; the tool lane excludes the template |
| surjective | 3 answers, modal 38.2% | guessable | seeds 1-400 |
| bijective | the answer is a lookup of a pair the question states (`f(1)=2` answers "the input mapped to 2"); the bijection is never used | answer leak (lookup) | 120/120 draws; the Lean record does not use its `BijOn` hypothesis |
| bijective | 3 of 4 templates state no carrier | ungrounded data | 95/120 draws |
| bijective | 3 answers, modal 36.7% | guessable | seeds 1-400 |

Fix:      state the codomain in every onto/bijective template; ask for a value the table does not state
          (for example f^{-1} of a value whose pair is missing, forced by bijectivity).

---

### D-40 — 34.3: the answer reports a witness in an unstated order, and the variant name decides the verdict
Stages:   34.3 `implication_variants`
Files:    generators/boolean_logic.py (`_b_equiv_implication`, lines 158-229)
Status:   FIXED 2026-10-05 (W-R2, ruling R-2 "one answer, not 2"). The variant name is a claim and the verdict is
          drawn first (about 50/50 per claimed form). The question asks for the true-row count, or the mismatch
          count and the first mismatching row in P-then-Q order, false before true. The builder draws the count
          first and rejects a constant subformula, an idempotent connective or a one-letter φ. Guessed from the
          name 388/400 -> 198/362 (prior 188); degenerate draws 256 -> 0; hidden choice 138 -> 20, all in the
          shared `_spin` "Decide this" frame, which the lane excludes (open: ignored/spec03/w-r2/needs/01-decide-frame.md).
Severity: HIDDEN CHOICE (pretraining contract) + GUESSABLE
Found by: H4 survey and hand read, 2026-09-29, seeds 1-400 (H4-6..H4-10, H4-17).

| defect | class | evidence |
|---|---|---|
| the witness is the first mismatching row in the order PQ=00, 01, 10, 11; the question does not say so | hidden choice | 138 of 184 `not_equivalent` draws have 2 or more mismatching rows |
| the question asks one bit ("is it equivalent"); the answer also holds `trues=N` or `mismatches=M` and a witness | answer asks more than the question | every template |
| "Decide this implication variants. Values: …" asks nothing | ungrounded question | 54/400; the tool lane excludes it |
| the variant name decides the verdict: contrapositive and material always equivalent, converse 7/103, inverse 5/93 | guessable (claim-echo) | 388/400 (97%) guessed from the name |
| "Is ψ the V of φ" is answered by the `(V)` label the question states | claim-echo | every template |
| φ is a tautology or a contradiction on 147/400 draws (`(!Q&Q)`, `(P&!P)` subformulas), both φ and ψ on 79 | degenerate instance | `core.boolean_expr.truth_vector` |

Fix:      state what the answer holds and the row order ("report the count of mismatching rows and the first one
          in the order PQ=00, 01, 10, 11"); balance the verdict per variant; reject degenerate formulas.

---

### D-41 — 38.2-38.6: the failed axiom and its witness follow an unstated order; every group is Z_n addition
Stages:   38.3 (lanes `abstract_group_38_3`, `abstract_group_38_3_edge`); the same builder draws 38.2, 38.4-38.6
Files:    generators/abstract_algebra/groups.py (`_b_axiom_audit` lines 204-298, `_audit` line 105, line 236)
Status:   FIXED 2026-10-05 (W-R2, ruling R-2). The question states the check order (closure, identity, inverses,
          associativity) and asks for the least witness in lexicographic order. Groups are cyclic with shuffled
          labels or Klein four; a broken table edits one cell in one of four modes (new `fails:identity`). The
          trace lists the failing sets C, E, N and drops the old inverse line that contradicted the eval line on
          17 of 34 inverse draws. Group share 62.5% -> 51%; hidden choice 123 -> 0; distinct group tables 3 -> 45.
Severity: HIDDEN CHOICE (pretraining contract) + GUESSABLE
Found by: H4 survey, 2026-09-29, seeds 1-400 (H4-11..H4-14).

| defect | class | evidence |
|---|---|---|
| the reported axiom is the first failure in the order closure, identity, inverse, associativity; the question does not state it | hidden choice | all 33 `fails:inverse` draws also fail associativity |
| the witness is the lexicographically least one, unstated | hidden choice | 90 `fails:assoc` draws have 4-14 failing triples; 30/33 `fails:inverse` draws have 2 elements without an inverse |
| every `group` draw is the addition table of Z_n (3 tables) | guessable (62.5%) | `groups.py:236` |
| the question asks one bit; the answer holds the axiom, the witness and `n=` (a copy of `Z_n`) | answer asks more than the question | every template |

Fix:      state the check order and the witness rule in the question; draw groups that are not the
          addition table (other Cayley tables, relabelled Z_n, Klein four).

---

### D-42 — 74.5: the question never asks for the MST weight
Stages:   74.5 `verified_goal_74_5`; sibling 74.15 exists
Files:    generators/verified_goal_breadth.py (74.5 builder, lines 339-360); verified_goal_siblings_74_76.py:209
Status:   QUEUED
Severity: UNGROUNDED QUESTION (GENERIC)
Found by: H4 survey, 2026-09-29, seeds 1-400 (H4-15, H4-16).

| defect | class | evidence |
|---|---|---|
| no question asks for the MST weight or says `u-v:w` is an edge of weight w ("weight", "minimum", "spanning", "tree" occur in 0 of 400) | ungrounded question | 320 frames; QUESTIONS-71-84 row 74.5 |
| the sibling 74.15 asks correctly, but its edge list is glued (`u-v:w;`), which no tool slot binds; `E=[(2,3,9),…]` would bind with `&1=d1:list` | tool-record blocker | 74.15 seed 1 |

Fix:      74.5 stays `none` in the tool channel; a 74.15 sibling that writes the edges as a bracket list gets
          the Python lane (min over spanning trees, designed in traces/HARD-4-DESIGN.md).

### D-43 — 2.16.2-2.17.4: `2 × a ÷ b` answered with the quotient of a dividend the question does not state
Stages:   2.16.2, 2.16.3, 2.17.2, 2.17.3, 2.17.4 (`pemdas_1_2digit_2` and siblings)
Files:    generators/arithmetic/pemdas_v2.py (registered at line 691 and near it)
Status:   QUEUED
Severity: WRONG ANSWER
Found by: S3-2B transcriber gate (Spec 03 T-222), 2026-09-30, seeds 1-400; the answer check of 54,510 comparable spans.

| defect | class | evidence |
|---|---|---|
| when b does not divide 2a, the trace swaps 2·a for the next multiple of b and divides that: `Evaluate $2 × 10 / 7$?` answers `3` (21/7), where the value is 20/7 | wrong answer, magic jump | 2.16.2 seed 211 (orchestrator reproduced with `Drawer.draws_at`); 22 keys in `tests/tool_records/ops/known_answer_defects.json` (2.17.2 6, 2.17.3 6, 2.16.3 5, 2.16.2 3, 2.17.4 2) |

Fix:      draw b from the divisors of 2·a (the stage teaches integer PEMDAS), or answer the exact
          quotient. Tool channel: none of the 22 keys is admitted in the T-101 baseline (14
          `status_beside`, 8 `degenerate_instance`); the DSL channel trains on the wrong value.

### D-44 — 5.8.2: the letter pool spells a keyword (`$or = N$`)
Stages:   5.8.2 (seed 323)
Status:   QUEUED
Severity: AMBIGUOUS QUESTION (one draw)
Found by: S3-2B transcriber gate, 2026-09-30.

The question writes `$or = N$`: two letters `o`, `r` juxtaposed, which read as the word `or`.
Fix: exclude keyword spellings (`or`, `and`, `mod`, `in`) from the drawn letter pairs. Related
tool-channel bug (not a generator defect): `lane_spec.question_letters` counts the letters of a
keyword inside a span (`$3y − 5 < −8 or 3y − 5 > 22$` gives [y, o, r, y]); fixed in Spec 03 wave 2.

### D-45 — band 6: the question prints the generator's case slug (`Factor the minus-one-root polynomial`)
Stages:   6.2.1-6.2.5, 6.3.1-6.3.6, 6.9.1-6.9.4, 6.11.3, 6.12.1-6.12.3 (and the DSL questions of the same draws)
Files:    generators/algebra/polynomials.py:1124, 1236, 1313, 1391; inequalities.py, roots.py, exponents.py
          (each `problem_type.replace('_', '-')` in a question template; 9 sites)
Status:   QUEUED
Severity: ANSWER HINT + NOISE (generic)
Found by: orchestrator hand-read of the Spec 03 §3.1 render, 2026-09-30; measured on the T-101 baseline pool.

| defect | class | evidence |
|---|---|---|
| the internal lane name is printed into the question as a kebab-case word | noise, not English | 6.12.1 800 of 1,200 admitted rows (`Solve inequality-divide-positive $\frac{x}{34} < -69$`), 6.12.2 582/807, 6.12.3 531/931, 6.3.x 200 each, 6.9.x ~194 each, 6.2.x 100 each, 6.11.3 191 |
| several slugs state part of the answer | answer hint | `minus-one-root` says x = −1 is a root of the polynomial to factor; `multiply-to-integer` says the product is an integer; `zero-constant`, `zero-root` likewise |

Fix:      drop the slug from the question (the lane stays in `cert_payload`); where the case is a real
          instruction ("by completing the square"), say it in words. Not flagged: `one-to-one`,
          `change-of-base`, `lifting-the-exponent`, `sum-of-two-squares`, `power-of-power` (math terms).
Addendum (S3-3M, op-table.md §5 Q-j): 6.11.4 also prints a slug (`Rationalize conjugate-denominator $\frac{13}{11 + \sqrt{61}}$`).
Addendum (S3-2T, 2026-09-30): 6.10.1-6.10.3 (generator 2) and 6.10.6 (generators 1 and 2) print slugs that
hold a NUMBER: "Evaluate log-boundary-1000 $\log_{11}1331$", "Solve natural-boundary-1000 $e^{96x}=6874$".
The 1000 is a question number to every reader, so the 6.10.6 lane fills `#q1` with 1000 and its program solves
another equation (197 draws of seeds 1-400; none admitted, L85 rejects them). Severity for these: WRONG PROGRAM
INPUT, not only noise.

### D-46 — 6.17.2 scale and shift lanes: the answer is a literal of the question
Stages:   6.17.2 (3 lanes, 9 templates)
Status:   QUEUED
Severity: ANSWER LEAK
Found by: S3-3M op-table design (Spec 03 T-301), 2026-09-30; detail and measured outputs in `docs/specs/03-tool-program-compiler/op-table.md` §5 Q-a.

"Find $a$ in $g(x)=−10f(x − 999) − 170=a f(x-h)+k$" answers −10, a copy of the question; the tool programs invent a quadratic f the question never states.
Fix: ask for a value that needs the transformation (the image of a stated point), or state f.

### D-47 — 8.4 threshold questions: unbraced exponents and a lost `\cdot`
Stages:   8.4 threshold lanes
Status:   QUEUED
Severity: UNREADABLE QUESTION
Found by: S3-3M op-table design (Spec 03 T-301), 2026-09-30; detail and measured outputs in `docs/specs/03-tool-program-compiler/op-table.md` §5 Q-b.

"test $5^11\mid 1,250^120^4$" renders 5 to the 1 then 1, and `1,250^120^4` drops the product sign (4 of 8 sampled threshold draws).
Fix: brace every exponent (`5^{11}`) and keep `\cdot` between factors.

### D-48 — 8.7 triples use the comma as both thousands mark and separator
Stages:   8.7 validate_primitive, reject_nonprimitive, recover_params, recover_from_even_leg
Status:   QUEUED
Severity: AMBIGUOUS QUESTION
Found by: S3-3M op-table design (Spec 03 T-301), 2026-09-30; detail and measured outputs in `docs/specs/03-tool-program-compiler/op-table.md` §5 Q-c.

`(2,600,9,831,10,169)` and `(369,800,881)` cannot be split into numbers.
Fix: write the legs as `$a=2600$, $b=9831$, $c=10169$`, or print numbers without thousands commas inside tuples.

### D-49 — band 16/23: mathematics outside `$...$`, and `=` written for `≡`
Stages:   16.7, 16.9, 16.10, 16.19, 16.20, 23.13, 23.14
Status:   QUEUED
Severity: NOTATION
Found by: S3-3M op-table design (Spec 03 T-301), 2026-09-30; detail and measured outputs in `docs/specs/03-tool-program-compiler/op-table.md` §5 Q-d, Q-e.

"Decide whether x^2 can hit 7 modulo 23", "(22 mod 40, 15 mod 100)", "$99x=1$ mod 25", "x=0 mod 6": the modulus is positional prose, and an equation sign stands for a congruence.
Fix: put each congruence in one math span with `\equiv` and `\pmod{}`.

### D-50 — 8.2 and 8.5: the question wording states the verdict
Stages:   8.2 (four lanes), 8.5 candidate_reject / candidate_accept
Status:   QUEUED
Severity: ANSWER LEAK (WORDING)
Found by: S3-3M op-table design (Spec 03 T-301), 2026-09-30; detail and measured outputs in `docs/specs/03-tool-program-compiler/op-table.md` §5 Q-f.

8.5 reject questions say "Show that ... fails" / "Reject residue ..." and answer `no` (12 of 12 sampled); accept questions say "Verify that ... satisfies" and answer `yes` (13 of 13); all four 8.2 lanes answer one verdict on 32 of 32 sampled draws. The D-16 class (question wording predicts the verdict).
Fix: one neutral frame per lane ("Decide whether ...") for both verdicts.

### D-51 — 6.21.2: the answer is rounded to 2 decimals the question does not ask for
Stages:   6.21.2
Status:   QUEUED
Severity: UNSTATED STEP
Found by: S3-3M op-table design (Spec 03 T-301), 2026-09-30; detail and measured outputs in `docs/specs/03-tool-program-compiler/op-table.md` §5 Q-g.

"$A = P(1 + r)^t$, $P=5.326 × 10^5$, $r=1%$, $t=11$. Find $A$." answers 594,402.00; the exact value is a fraction.
Fix: say "to the nearest cent" in the question, or answer the exact value.

### D-52 — 16.5: the given root is always the larger one
Stages:   16.5 (parked advanced-strategy.md)
Status:   QUEUED
Severity: GUESSABLE
Found by: S3-3M op-table design (Spec 03 T-301), 2026-09-30; detail and measured outputs in `docs/specs/03-tool-program-compiler/op-table.md` §5 Q-h.

on 10 of 10 draws the answer is the smaller root, so `sympy.solve(q, t)[0]` answers without reading the given root.
Fix: draw which root is given.

### D-53 — 6.1.4 `mono_mult_negative` draws a number as the monomial
Stages:   6.1.4
Status:   QUEUED
Severity: DEGENERATE OPERAND (D-29 class)
Found by: S3-3M op-table design (Spec 03 T-301), 2026-09-30; detail and measured outputs in `docs/specs/03-tool-program-compiler/op-table.md` §5 Q-i.

4 of 12 sampled questions are `−10(10t^2 − 9t + 1)`: sympy distributes a number on construction, so `expand` does nothing on those draws.
Fix: draw a monomial with a variable part.

### D-54 — 6.13.4: the answer drops the parentheses of a subtracted sum (WRONG ANSWER)
Stages:   6.13.4
Status:   QUEUED
Severity: WRONG ANSWER
Found by: S3-3A (Spec 03 T-303), 2026-09-30, 28 of 400 draws; reproduced by the orchestrator.

`Find the root of $i = G + p + ρ$ for $ρ$?` answers `i − G + p`; the solution is `i − G − p`
(seeds 1, 146, 304 reproduced against `sympy.solve`). The renderer prints `lhs − (a + b)` without
the parentheses. Every such draw teaches a wrong DSL answer; the tool record refuses it at L85.
Fix: parenthesize a subtracted sum in the answer renderer (or distribute the minus).

### D-55 — 4.1 `decimal_place_value`: the question does not ask for a digit
Stages:   4.1
Status:   QUEUED
Severity: UNGROUNDED QUESTION (reads as a different task)
Found by: S3-3N (Spec 03 T-304), 2026-09-30; reproduced by the orchestrator (seeds 1-59, every draw).

`Work out $29.417$ $10^{-2}$?` answers `1`, the digit in the 10^-2 place. The template is
`{{QUERY}} $number$ $10^{k}$?`: nothing says "digit" or "place", and the natural reading is the
product 0.29417. Fix: state the task ("the digit in the $10^{-2}$ place of $29.417$").

### D-56 — 6.16.2 `piecewise_solve`: the answer drops a valid second solution
Stages:   6.16.2
Status:   QUEUED
Severity: WRONG ANSWER (incomplete solution set)
Found by: S3-3A (Spec 03 T-303), 2026-09-30, 90 of 400 draws; reproduced by the orchestrator.

Seed 12: `f(y) = {5y − 5, y < −1; -4y + 2, y ≥ −1}`, `f(y) = −40` answers `y = −7`; y = 21/2 also
solves it (21/2 ≥ −1). Seed 14: `x = −2` answered, x = 16/3 also solves it. The question asks for
"the value" / "all solutions" either way. Fix: answer the full solution set, or draw pieces so
that exactly one branch has a solution in its domain.

### D-57 — 6.3.1, 6.7.3, 5.3.1, 6.17.3: smaller answer and notation defects (S3-3A, not reproduced)
Stages:   6.3.1, 6.7.3, 5.3.1, 6.17.3
Status:   QUEUED
Severity: NOTATION / ANSWER FORM
Found by: S3-3A (Spec 03 T-302/T-303), 2026-09-30. Counts are S3-3A's over seeds 1-400; the
orchestrator did not reproduce them.

- 6.3.1: 7 "Factor fully" answers that are not fully factored.
- 6.7.3: 3 answers not in lowest terms.
- 5.3.1: 7 questions write `99 + −x`.
- 6.17.3: 4 draws with two holes (two shared factors); the question asks for "the hole".

### D-58 — 6.2 main lanes: 80% of the questions never say to expand (HIDDEN CHOICE)
Stages:   6.2.1-6.2.5 (`alg_foil_*`, `generators/algebra/algebra_core.py:854-1029`)
Status:   QUEUED
Severity: HIDDEN CHOICE (the pretraining contract: the question must fix the trace shape)
Found by: S3-PL (Spec 03 T-504 hand read), 2026-09-30; measured over 6,000 draws of seeds 1-400.

1,600 of the 2,000 main-lane draws ask "What is the value of $(x + 3)(x − 2)$?", "Evaluate",
"Determine", "Work out", ... : a free letter has no value, and the product as written already
answers "evaluate". Only 400 say `Expand`, `Multiply out`, `Distribute and combine` or
`standard polynomial form`. Both channels (DSL and tool) inherit the hidden choice.
Fix: draw the frame from an expand bank. The general form of this defect (a rewrite stage whose
frame names no operation) is measurable by the op's `words` (Spec 03 registry); proposed as a lint
report in `ignored/spec03/s3-pl/needs/05`. Expect the same defect in other rewrite stages that use
the generic value bank.

### D-59 — 6.2.2, 6.2.3, 6.2.5 DSL answers write a unit coefficient as `1x`
Stages:   6.2.2 (49 draws), 6.2.3 (9), 6.2.5 (1) of seeds 1-400
Status:   QUEUED
Severity: NOTATION (DSL channel; the tool response is sympy's `x`)
Found by: S3-PL, 2026-09-30. Seed 1 of 6.2.2: `Work out $(x + 3)(x − 2)$?` answers `x^2 + 1x − 6`.
Same class as algebra-core.md §8 B-2 (6.3.1).

### D-60 — bands 6, 8, 15: degenerate instances (empty ranges, 0 objects, 0% change)
Stages:   15.1, 15.3, 15.4, 15.8, 15.9, 8.5, 6.21.1
Status:   QUEUED
Severity: DEGENERATE OPERAND (D-29 class)
Found by: S3-PC (Spec 03 T-309, static checks over real draws of seeds 1-400), 2026-09-30.

- 15.9 three_divisibility_sets "among the integers 1 to 0" (10 draws); 15.9 derangements "0 labelled objects" (20).
- 15.1 not_divisible_count "Count the integers from 1 to 0" (7); at_least_one_fixed_point "permutations of 0 objects" (20).
- 15.4 monomer_domino_tilings "a length-0 board" (13).
- 15.8 complete_graph_edges "the complete graph on 0 vertices" (11), "a round-robin tournament with 1 players" (14; grammar too).
- 15.3 lattice_paths "1 right and 0 up steps" (36).
- 8.5 linear_factor_constraint "$6\mid 4(n-0)$" (2).
- 6.21.1 model_percent "A value 1 increases by 99%" (5), "A value 1,000 increases by 0%" (2).
Whether one of these is a deliberate boundary case is the lane's question; the tool programs are honest
after the no-op fold, but the questions teach little. Fix: floor the draw ranges (n >= 2 objects, a
non-empty range, a nonzero percent) unless the stage names the boundary as its lesson.

### D-61 — bands 2-6: an imperative question frame ends in "?" (query banks, root CLAUDE.md known item)
Stages:   bands 2-6 (every stage that draws the generic value/find banks)
Status:   QUEUED
Severity: SURFACE GRAMMAR (both channels; the tool question inherits it)
Found by: orchestrator, T-506 read of the 6.2 pilot, 2026-09-30; measured over the 107,705 admitted Python
rows of `data/tool_pool/spec03_b2-6` (seeds 1-400): 34,190 (32%) are an imperative frame that ends in `?`
(`Evaluate $(3x + 23)(3x − 23)$?`, `Find the root of $x − 262 = 382$?`, `Find the value of $…$?`).
This is the measured size of the root CLAUDE.md item "the shared query banks are not position-aware"
(`language/banks/queries.py`, unfixed). Fix with that sweep: an imperative frame ends in `.`, a question
frame (`What is …`) in `?`.

### D-62 — 4.9.1/4.9.2 sizes swapped; duplicate stage pairs in bands 58-62
Stages:   4.9.1, 4.9.2; 58.1/58.2.1/58.6, 59.2.1/59.2.3/59.6, 59.3/59.7, 60.x, 61.1/61.7, 62.5/62.6, 38.2-38.6
Status:   QUEUED (not reproduced by the orchestrator)
Severity: CURRICULUM STRUCTURE
Found by: S3-CO (R-11 measurement, 2026-09-30; `ignored/spec03/s3-co/`). 4.9.1 ("small") draws larger numerals
than 4.9.2 ("large"), and 66 of 200 seeds draw the same question in both. The band 38 and 58-62 pairs draw the
same question templates at the same sizes (the "redundant" class of the 2026-07-24 audit).

### D-63 — band 35 "Decide this" frames ask nothing; 35.3 cod check never decides; 34.3 one-letter formulas; 74.15 glued edges
Stages:   35.1, 35.3, 35.11, 34.3, 74.15
Status:   QUEUED
Severity: QUESTION (35.x: no question asked; 34.3: answer fields for letters the question lacks)
Found by: W-DS, 2026-10-01 (seeds 1-400; `ignored/spec03/w-ds/read10_records.md`). "Decide this set operations.
Values: …" 47/400 (35.1, seed 10), "Decide this functions as finite maps. Values: …" 51/400 (35.3, seed 11),
"Decide this graph basics. Values: …" 39/400 (35.11, seed 19): the frame asks nothing (tool lanes now exclude it).
35.3: the answer equals (|f| == |dom|) on 400/400 draws; no value is ever outside cod, so the cod check never
decides. 34.3: 40/400 draws write one-letter formulas while the answer's rows and witness use P and Q (N-74).
74.15: 400/400 draws write glued edges (`2-3:9;…`) that no reader reads.

### D-64 — bands 5-6 question surface: `1x`, zero terms, double signs, decimal π/φ, `/−y`
Stages:   bands 5-6 (W-56 counts, seeds 1-400)
Status:   QUEUED
Severity: QUESTION SURFACE
Found by: W-56, 2026-10-01. `1x` for a unit coefficient: 964 draws. A zero term in the question: 302; in the
answer: 232. Double signs in 6.15.x: 131. π or φ given a decimal value (5.9.3): 298 (a ruling: is π then a
letter with that value?). 6.4.1 divides by a bare negative (`/−y`, no brackets): 100. 6.13.4 answers that hold
the unknown: 2. The case slug in the question (D-45) covers 12,800 draws in 16 stages of these bands.

### D-65 — bands 14 and 24-27 question surface: claims outside `$…$`, a comma run, a stated lookup
Stages:   24.7, 24.21, 25.12, 14.3
Status:   QUEUED
Severity: QUESTION SURFACE
Found by: S3-LQ, 2026-10-01 (admitted rows, seeds 1-400). 24.21 writes its claim outside `$…$` on 400/400 admitted
rows and 24.7 on 302/302, so the bound letter has no `vN` reference (each letter needs its own op, N-92). 25.12 writes
the origin as `(418,112)`, which reads as one comma run: 47/400 draws. 14.3 bijective states the asked pair in its own
table on 120/120 rows, so the answer is a lookup (same defect as D-39).
### D-66 — bands 2-3 question surface: `\+`/`\-` in math spans, bare double signs, no verb, mixed-number form
Stages:   bands 2-3 (W-23 counts over seeds 1-400, 37,200 draws)
Status:   QUEUED
Severity: QUESTION SURFACE
Found by: W-23, 2026-10-01. An escaped `\+` or `\-` inside a math span: 2,711 draws in 16 lanes (2.2 seed 1,
`Work out $82 \- 18$?`). A bare double sign `a − −b` / `a + −b`: 882 draws in 6 lanes (2.27, 2.29, 2.29.1, 2.29.3,
2.30.1, 2.30.4). No verb before the math: 525 draws (2.20-2.23, 2.26; ` $25 \gt 73$?`). A bracketed double sign
`a + (−b)`: 1,386 draws in 8 lanes: deliberate, keep (ruling maintainer 2026-10-06: "I approve of everything but starting the pilot."; the sign rule is the lesson). An imperative that
ends in `?`: 25,747 draws (family §8 B-1/B-3). 3.6 and 3.7.1 answer a mixed number (`16 47/90`) to a question that
names no form, while the tool prints `1487/90` (628 rows): the question must state the form (related to N-61).

### D-67 — bands 15, 20, 31 question surface: topic-only frames, `undefined` answers, ties, transcriber residue
Stages:   31.3, 31.4, 31.7, 31.8, 31.9, 31.11, 31.13, 31.14, 15.14, band 20
Status:   QUEUED
Severity: QUESTION (topic-only frames ask nothing) / SURFACE
Found by: W-CP, 2026-10-01 (seeds 1-400). Answer `undefined`: 31.3 57, 31.4 57, 31.11 57. Topic-only frames with no
question core (`Solve this variance. Values: …`: population or sample?): 31.4 101, 31.7 91, 31.8 102, 31.9 91, 31.14
108 (tool lanes exclude them). 31.13 p = α on 9 draws with no stated tie rule. 31.11 μ = 0 on 22 draws (`x − 0`).
Band 31 lower-case title start (`binomial distribution. Compute …`): 432/4,400. 15.14 `[x^k]\,` residue: 142.
Band 20: every real question is meta prose (D-37).

### D-68 — bands 8, 16, 23 question surface: congruences as equations, math outside `$`, small pools
Stages:   16.7, 16.10, 16.19, 16.20, 23.13, 23.14, 16.5, 8.1, 8.7
Status:   QUEUED
Severity: QUESTION SURFACE / POOL SIZE
Found by: W-NT, 2026-10-01 (seeds 1-400). A congruence written as an equation in `$` with the modulus in prose
(`Solve or reject the modular equation $99x=1$ mod 25.`): 16.10 103, 16.7 58. Math outside `$` (D-49): 16.19 120
(`v_5(1250)`), 16.20 400, 23.13 196, 23.14 109. 16.5 the given root is larger than the answer (D-52):
second_root_jump 85/109. Small pools: 8.1 square_residue_set 21 distinct questions of 109, the 8.1 "Normalize"
template 17 of 29, 8.7 boundary_gap_generate 14 of 52. Known and counted: D-47 8.4 lost `\cdot` (103, excluded),
D-48 8.7 comma triples (97, held raw), D-50 8.2/8.5 beside (591).
### D-69 — bands 9-13 question surface: a question ending in ".", `x^2/1`, objectives only in words, `<=` beside `≤`
Stages:   band 9 (23 lanes), 13.2, 13.4, 13.5, 13.7
Status:   QUEUED
Severity: QUESTION SURFACE
Found by: W-GEO, 2026-10-01 (11,622 admitted records). "What is …." a question ending in ".": 133 (band 9, 23
lanes). Denominator 1 (`x^2/1`): 109 (13.2). The objective given only in words ("square-sum minimum"): 92 (13.5).
ASCII `<=` beside `≤`: 80 (13.4, 13.7).
### D-70 — bands 4-6 question surface: `\+`/`\-` escapes, double signs, lane slugs, a hidden root
Stages:   4.4.1-4.8.1, 4.10.1, 4.11.1, 4.11.3, 6.15.2, 6.15.4, 6.13.2, 27 band-6 stages
Status:   QUEUED
Severity: QUESTION SURFACE / CONTRACT (6.13.2)
Found by: W-RES, 2026-10-01 (AFTER pool). `\+`/`\-` LaTeX escapes: 1,929 rows in 11 stages. Double signs
(`+ -94.8`): 63 in 4.11.3, 131 in 6.15.2/6.15.4. A lane slug in the question (the D-45 family): 19,411 rows in
27 band-6 stages and 59 in one band-5 stage. 6.13.2: 306 of 306 draws do not say which root to take (the answer is
the principal root), and 55 of them ask for every solution while the answer is one root: a contract defect.

### D-71 — bands 32, 65-66, 71 question surface: zero and unit coefficients, `x−−1`, undefined products
Stages:   32.4, 32.5, 65.1, 65.4, 66.6, 71.14, 71.17
Status:   QUEUED
Severity: QUESTION SURFACE
Found by: W-LA, 2026-10-01 (seeds 1-400). 32.5: `0x`/`0y` terms 111, `1x`/`1y` 177, `+0y` 58. 32.4 edge: an undefined
product, 55 admitted (75 with the excluded draws; the lane is now `none`). 65.4: `x−−1` 68, `x−0` 27. 65.1: `1/(x)` 21.
71.17: `1/n^1` 1. 71.14: unreduced limit fractions in 359 of 400 admitted. 66.6: `$R$` for the reals in 39 of 242.

### D-72 — bands 15 and 24-27: hidden relations, a constant multiplier, number-agreement errors
Stages:   26.9, 27.2, 27.3, 27.14, 15.2, 15.3, 15.5, 15.6, 15.7, 15.8, 15.9, 15.13, 15.19
Status:   PARTLY FIXED 2026-10-05 (W-F1, maintainer go-ahead): 27.2, 27.3 (both relations named), 27.14 (16 directions).
          Open: 26.9 (no go-ahead), band 15 items.
Severity: CONTRACT (27.2/27.3 hidden relation) / GUESSABLE (26.9, 27.14) / SURFACE
Found by: W-VD, 2026-10-02 (admitted Lean rows, seeds 1-400). 27.2 and 27.3 do not name the relation the statement
claims, a hidden choice: 27.2 `on_line` 89/89, `between` 79/79; 27.3 `perpendicular` 94/149, `parallel` 80/131.
26.9 `even_descent`: the multiplier is 2 in 177/177. 27.14: 400/400 draws are horizontal lines. 15.13: 61/201 say
"n-step mountain ranges (… semilength n)" (semilength n has 2n steps). "an 5-element set" 22/63 (15.3); "an 7×7"
30/90 (15.9); "1" before a plural noun: 15.9 17/90, 15.2 25/60, 15.6 2/111, 15.7 4/51. 15.7 modulus 1: 9/68. 15.8
"0 labelled": 5/35. 15.5 `domino_coloring_obstruction`: no question states a region (131 beside rows). 15.19: 400
rows over 512 trained tokens (unchanged by W-VD). 25.13 "Is the multiplier N squarefree?" (49/277) names the test
that decides the verdict: allowed by THE PRETRAINING CONTRACT (the question may fix the procedure), not a defect.

---

### D-73 — 23.12 `crt_then_euler`: the CRT premise is decoration
Stages:   23.12
Status:   FIXED 2026-10-06 (W-GEN; maintainer 2026-10-06: "I approve of everything but starting the pilot."): the question asks for x^e mod M with x the least CRT solution; DSL L_crt -> L_euler on the residue -> check; Lean op `least_crt_power`; distinct answers 5 -> 52, modal 45% -> 19% (seeds 1-400). See D-77.
Severity: SURFACE (an unused premise; the answer is still computed)
Found by: W-L2, 2026-10-05; reproduced by the orchestrator on the admitted rows (109/109 rows are `crt_then_euler`).
The question states `x==2 mod 5, x==3 mod 7` and then asks for `b^e mod 35`, which does not depend on x
("Assemble a two-lemma number-theory proof for x==2 mod 5, x==3 mod 7, compute 3^99 mod 35." → 27). The CRT step is
never used, so the "two-lemma assembly" teaches one lemma beside a premise that does nothing. Some surfaces also read
"Assemble valuation, residue, descent, or CRT leaves", which names four techniques and uses one. Fix: ask for
`x^e mod 35` (the CRT residue feeds the power), or drop the premise.

### D-74 — band 15: tiny question spaces, one question repeated up to 12 times in 100 rows
Stages:   15.1, 15.3, 15.4, 15.6, 15.7, 15.8, 15.9, 15.10, 15.11, 15.13
Status:   PARTLY FIXED 2026-10-06 (W-GEN): 6 of 20 listed lanes reach distinct questions >= 50% of rows (15.3, 15.6, 15.7, 15.8 x2, 15.13); 15.1, 15.9, 15.11 x4 stop at the 512-token ceiling of the d512 seed; 15.1 not_adjacent, 15.4 tilings, 15.10 x4 stop at the Lean `decide` kernel caps (permutations n <= 7, subsets n <= 14, cut sets n <= 11, STYLE §6.4 lets an exclude drop at most half a lane); 15.4 compositions (Lean-only, n <= 11) has at most 36 questions. Next step for the Lean-capped lanes: a statement that does not check every case.
Severity: LOW DIVERSITY (not a contract break: each question has one answer and one tool after T-012)
Found by: W-ID, 2026-10-05; measured by the orchestrator on W-ID's admission with the T-012 identifier
(`ignored/spec03/w-id/final-after`, seeds 1-400). Lanes where distinct bare questions are at most a quarter of the
admitted rows (rows / distinct / most repeats):
15.1 at_least_one_fixed_point 98/18/10, named_people_not_adjacent 99/15/12; 15.3 subsets_containing_marked_element
117/24/10; 15.4 compositions_1_2_3 110/26/8, monomer_domino_tilings 117/26/10; 15.6 turan_triangle_free_edges
99/23/8; 15.7 duplicate_residue 131/24/10; 15.8 complete_graph_edges 69/15/9, perfect_matchings 81/15/10;
15.9 derangements_inclusion_exclusion 98/18/10; 15.10 edge, formula, small_oracle, witness 94-109/19-20/10; 15.11
the same four lanes 94-109/19-20/10; 15.13 formula 109/26/8. Before T-012 most repeats were collision rejects; now
they are admitted as repeated rows, which weighs the few instances several times. Fix: widen the instance range
where the 512-token budget allows, or cap repeats per question at pool build (T-609).

### D-75 — 8.4 `PrimeValuationGenerator`: two templates glue the two factors, so the question states another number
Stages:   8.4
Status:   FIXED 2026-10-06 (W-GEN): every 8.4 template writes `\cdot` between factors and `^{...}` on exponents; a test parses each template back at seeds 1-400; trace and answer digests unchanged.
Severity: UNGROUNDED QUESTION (the visible number is not the number the answer is about)
Found by: W-TR's transcriber gate over bands 2-84, 2026-10-06; cause read in the source by the orchestrator.
`number_theory/strategy.py` (`PrimeValuationGenerator.generate`): the templates "Use valuations to test
${p}^{target}\mid {n1}^{a}{n2}^{b}$." and "Compute the {p}-adic valuation of ${n1}^{a}{n2}^{b}$." write the two
factors with no product sign. Seed 6: n1 = 26,411, a = 1, n2 = 9, b = 1 renders `$26,411^19^1$` (answer 4 =
v_7(26,411 · 9)); seed 230 renders `$5^6\mid 7^2140,625^1$` (7^2 · 140,625^1). The sibling templates write
`\cdot` and are fine. Also, LaTeX exponents have no braces, so a two-digit `target` (up to 3·10 + 4·6 + 3 = 57) prints `5^10`, which
renders as 5^1 followed by 0. About 1 draw in 3 of 8.4 uses a glued template (the gate counts 12 answer disagreements
and 4 nested-relation spans in 400 draws). Fix: `\cdot` between the factors and `^{...}` braces in all six
templates.

### D-76 — 8.4 threshold lanes: each lane's verdict is constant, and the three share one question surface
Stages:   8.4
Status:   FIXED 2026-10-06 (W-D76; maintainer 2026-10-06 "Yeah that has go be changed"): one lane `divisibility_threshold` (accept/reject merged); target = first v_p + offset in [-3, 4], then a fair coin picks the side and the exponents are redrawn inside it, verdict v_p >= t. Seeds 1-400: yes 149 / no 142 (0.512); the target alone predicts the verdict 51.1% (constant 49.8%, before 65.7%) over seeds 1-20,000. The fix this entry first suggested (below, equal, above with equal weight) was wrong: below and equal both answer yes, so it is 2 in 3 again.
Severity: GUESSABLE (stage-level modal answer 2/3)
Found by: W-GEN 2026-10-06; measured by the orchestrator (`PrimeValuationGenerator.generate(problem_type=…,
difficulty=1.0)`, seeds 1-400): `divisibility_threshold` yes 400/400 (target = total), `threshold_accept` yes 400/400
(target below total), `threshold_reject` no 400/400 (target above total). The three draw from the same three
templates, so the question does not name the lane and the answer is still computed (compare v_p with the target),
but "yes" is right 2 times in 3 without computing. Fix: draw target around total in one lane (below, equal, above
with equal weight), so the verdict is balanced and only the comparison decides it.

### D-77 — 23.12 `crt_then_euler` and 23.14 `crt_then_euler` now teach the same composition
Stages:   23.12, 23.14
Status:   OPEN (redundancy check, after D-73)
Severity: REDUNDANT (possible)
Found by: W-GEN 2026-10-06. After D-73, 23.12's question (least x of a CRT pair, then x^e mod M) uses the same op
(`least_crt_power`) as 23.14's lane of the same name. Measure the duplicate share of the two stages' questions and
traces (the redundancy detector of the 07-24 audit, >= 90% = redundant) before choosing to merge or to differentiate.

### D-78 — 3.13 `fraction_multistep`: 18 rows over the one-step response cap, no question-only predicate
Stages:   3.13
Status:   OPEN (W2 cap exempt by measurement; the stage is in no SmolLM2 schedule group)
Severity: CAP GAP
Found by: W-CAP 2026-10-06. 3.13's questions hold about a hundred operator and parenthesis structures, so no
`degenerate:` predicate over the question's numbers states the response's size; 18 of its 400 admitted rows answer
with a numeral over 5 digits. Options: a cap that evaluates the question (it reads the answer, against N-134), a
generator range that bounds the result, or leave 3.13 out of the tool pass.

### D-79 — 23.10 `obstruct`: the modulus 4 fixes the answer; `factor_3mod4_obstruct` sometimes asks about the prime itself
Stages:   23.10
Status:   OPEN (found W-B3 2026-10-08; the Python lane of `obstruct` is `none` for it)
Severity: GUESSABLE / COPY
Found by: W-B3. `obstruct` answers n mod m; 56 of its 109 draws (seeds 1-400) have m = 4 and all answer 3 ("...forbidden
residue mod 4 for n=15." -> 3). `factor_3mod4_obstruct`: in 7 of 97 draws n is the blocking prime itself, so the answer
is a copy (seed 232, n = 3). Options: draw m from more than one modulus; draw n composite.

### D-80 — small instance pools and a modal answer (16.11, 16.12, 16.13, 14.10)
Stages:   16.11, 16.12, 16.13, 14.10
Status:   OPEN (records kept: correct and not copyable; the pool is small)
Severity: LOW DIVERSITY
Found by: W-B3 and W-I13 2026-10-08. 16.11 `fermat_prime` answers `1` on 40 of 97 draws; 16.13 `full_residue_table`
draws 6 moduli (5 answers); 16.12 `coprime_product` 5 instances, `noncoprime_product_gate` 4; 14.10 26 tables and 102
(table, target) instances over 400 draws, the six permutations of {0,1,2} in 338 (the oracle hardcodes the domain,
`algebra.py:949-953`). A model can memorize these lanes. Options: widen the instance ranges.
### D-81 — bands 13-14 new stages: question defects found while building their Lean lanes
Stages:   13.9, 13.12, 13.13, 14.11, 14.12, 14.13, 14.14, 14.15
Status:   OPEN (records built where the question still fixes the answer; the excluded templates name their §8 B-n)
Severity: MIXED (two targets, missing domain, ambiguous branch, wording)
Found by: W-I13 2026-10-08, counts over seeds 1-400.
- 13.9, 68 draws: the question asks two things ("where ... and what is its value"), the answer gives the value only
  (excluded from the tool lane, §8 B-1). 37 draws say "Use weighted AM-GM" for an instance a plain AM-GM settles.
- 13.13, 181 draws: "using its sum-of-squares form" names a method the value does not need.
- 13.12, 96 draws: the point has no coordinate names ("at $(7,3,4)$").
- 14.11, 400 draws: the surviving candidate is always the first one listed (the selection is guessable).
- 14.12 and 14.14, 400 each: the domain of f is not stated (the ℤ reading and the ℝ reading give the same values).
- 14.13 (278) and 14.15 (140): number sets written `R`, `Z`, not `\mathbb{R}`, `\mathbb{Z}`.
- 14.15, 122 draws: "$f(n)=n/2$ or $3n+1$ by parity" does not say which branch is for even n.
- 13.14, 13.16, 14.16: the answer is fixed by the printed shape or is a route name (tool lanes `none`).

### D-82 — bands 17-18: copies, hidden choices and unreadable points found while building their Lean lanes
Stages:   17.1-17.4, 17.7, 17.10-17.14, 18.1-18.5, 18.7, 18.8, 18.10-18.13, 18.16
Status:   OPEN (affected draws dropped by q-only predicates citing §8 B-n, or lanes beside/none)
Severity: MIXED (copy, hidden choice, two targets, unreadable question)
Found by: W-M17 2026-10-08, counts over seeds 1-400.
- Copies: 17.1 `exact_solve` writes (x − r)² = 0 (209/209, beside); 17.7 `ptolemy` draws only rectangles, BD = AC
  (149/149, beside); 17.2 cyclic ∠A = 90° (9/191); 17.13 PA = PB (41), PA·PB = PC² (48), PC = PA or PB (113);
  18.1 affine and 18.3 answer a given (17/97, 57/400); 18.7, 18.10, 18.16 answer {0, …, m − 1} of the stated m
  (400/400, 4 instances; none).
- Hidden choices: 18.2 `diamond`/`branch_merge` build orders tie-break by a rule the question does not state
  (100/100, 97/97); `cycle_reject` copies the proposed edge (94/94); the DSL's first line is the answer order.
- Two targets: 18.12 asks two things, answers the gap only (400/400; a = b in 205/400).
- Degenerate instances: 17.4/17.7 `crt` equal residues (15/149, 13/120); 17.10 a·x ≡ 0 with gcd 1 (49/400); 17.12
  f(0) = 0 with step 1 (21/400); 18.1 `extract_product_sum` s² < 4p, no real a, b, yet the DSL answers (15/94);
  18.1 `diff_of_squares` a − b = 1 (11/109); 18.4 `verify_equality_gap_leaf` a = b (100/100).
- Modal answers: 17.2 coordinate count 2 (114/209); 17.4 `modular_table` count 0 (59/120).
- Unreadable: points written `(35,120)` with no space read as the number 35,120 (17.14 19, 18.5 70, 18.13 93 of 400).
- Wording: 18.4, 18.8, 18.11 templates that do not state the gap expression; 17.3/17.11 boards over 11 (62/191,
  86/400) are past the kernel budget (excluded).

### D-83 — 10.10-10.13 trig bridges draw from 2-6 fixed instances per lane; bands 9-10 copies and impossible figures
Stages:   9.9, 10.2, 10.4-10.13
Status:   OPEN (records admitted for 10.10-10.13: correct but memorizable; ask the maintainer: keep or hold out until widened)
Severity: FIXTURE (10.10-10.13), IMPOSSIBLE FIGURE, COPY, QUERY-BANK GRAMMAR
Found by: W-G10 and the orchestrator 2026-10-08, counts over seeds 1-400.
- Instance pools: 29 lanes of 10.10-10.13 draw 2-6 distinct number tuples each (930 of the 1,072 admitted rows);
  10.12 `tan_defined_ratio` 2 tuples, 65% one answer; 10.13 `angle_between_lines` 6 tuples, 70% `π/4`; 10.11
  `law_sines_radian` 2 answers, 62%. A model can learn the table instead of the trig. Widen the instance draws.
- Impossible figures: 10.8 arcs summing to 360° or more (9-47 per lane, near_equal_arcs 47/47); 10.5 PA = PB, no
  secant (6-15 per lane); 10.6 AB >= 2·PA and perimeters no figure has (equal_tangents 28/53); 9.9 non-triangles
  (split_opposite_side 53, recover_ab 47, recover_side 56, bisector_check 42, reject_bad_split 55).
- Copies (answer is a question number): 10.4 intersecting_chords 16/53, solve_first_segment 13/56; 10.7
  equal_powers 16/53, same_point_two_secants 17/47; 10.11 law_sines_radian A = B 24/61; 10.13 17/36; constant lanes
  10.1 diameter_right_angle 47/47, 10.5 unit_near_segment 55/55, 10.8 semicircle_difference 47/47, 10.12
  sin_zero_axis 38/38. Dropped by q-only predicates or none/beside.
- Wording: "What is whether ..." (22), "<verb> the claim." (389), "What is ...." with a period (312), "<verb>
  whether" (275); 10.12 "Determine whether tan(t) is defined" appears only in tan_undefined_pi_half (the verb names
  the lane); 10.9 validate_point_on_circle writes "(800,600)" (17/47); reject_no_intersection states "is outside"
  with no center (53/53); 9.8 integer_area's DSL trace jumps.
- Mathlib: Real.tan (π/2) = 0, so "undefined" lanes (10.12 tan_undefined_pi_half, 10.13 slope_angle_vertical) and
  10.12 identity_tan_sec are none.
### D-84 — bands 7 and 12: zero and unit coefficients written as-is, imperative "?", case-split answers
Stages:   7.1, 7.2, 7.4, 7.6, 7.7, 12.3, 12.5, 12.11, 12.15
Status:   OPEN (records follow N-45/N-58: a step the question writes stays; 7.6 and 12.5 none)
Severity: WORDING / FORM
Found by: W-B7 2026-10-08 (band-7 §8 B-8, band-12 §8 B-2).
- The generators write zero and unit coefficients as-is (`0n−17`, `+0xy`, `3f(n)+0`, `−1xy`, `1x²`, `1/(α + 0)`,
  `(x−10)²+0`, `−1(x+99)`); the programs state them (116 of 2,134 band-7 Python rows). Whether such draws stay is
  open for the maintainer (pool-wide 2,179 of 107,656 Python rows copy a `1x`, `+0` or `y^1` their question writes).
- Imperative questions that end in "?" ("Determine ...?", "Figure out ...?": band-7 spin banks).
- 7.1 square_reject asks "for which value" when there are two roots.
- 12.3 mixes `\alpha,\beta` with `α+1`.
- 12.11 `a=0` and 12.15 `blocked` wording decides the verdict (excluded).
- 7.6 malformed answers `x = 7(m)`, `0 + 99/(m)`; 7.6 and 12.5 answer a case split on m that no comparator type
  reads (needs/cases-comparator.md in ignored/spec03/w-b7/).

### D-85 — band 22: ten of twelve stages omit the data their answer needs
Stages:   22.1, 22.4-22.12 (22.2, 22.3 admitted)
Status:   OPEN (tool lanes none with §8 B-1..B-13; a real repair is a generator redesign)
Severity: UNGROUNDED / WRONG TARGET / DUPLICATE INSTANCES
Found by: W-I22 2026-10-08, counts over seeds 1-400.
- 22.1: the answer (a−b)² is twice the gap of the stated inequality a²+b² ≥ s²/2 (327/400; the kernel accepts 1/2).
- 22.4, 22.7, 22.10, 22.11: the inequality, functional equation or theorem is never stated (400/400).
- 22.5: asks "the gap and its witness", answers the gap (400/400).
- 22.6: "additive with the sampled slope": no slope is stated; the candidate ax+b with b >= 1 is not additive.
- 22.8: the start a lies outside the domain {0,1,2} on 377/400; the generator uses a mod 3 silently.
- 22.9: the candidate f is never written (ax+b and a+bx both read; seed 2: 287 or 265); "classify" is not answered.
- 22.12: m = 2 + a mod 3 and t = 1 + b mod m are hidden formulas (400/400).
- 22.2, 22.3: name methods no step uses (p=a+b, q=ab; the tangent-line trick); the frames "Proof-leaf task (...)" and
  "(checked leaf)" are pipeline words; eleven stages draw the same (a, b) per seed, and 22.2 and 22.3 are the same
  400 instances.
- DSL: the reject (73/400) and equality (66/400) lanes print another trace shape for the same question template in
  the gap stages, and reject does in 22.6, 22.7, 22.9: a non-unique DSL target (pretraining contract).
### D-86 — bands 28-29: frames with no operation, unnamed quantities, fixture labels
Stages:   28.1-28.15, 29.1-29.10
Status:   OPEN (band 28: 30 record lanes with q-only exclude/degenerate, 42 beside, 9 none; band 29: all none)
Severity: UNGROUNDED / COPY / FIXTURE / WRONG ANSWER
Found by: W-P28 2026-10-08, counts over seeds 1-400.
- 28.1-28.13: five frames name no operation ("Use the compact certificate for X to finish"; 132-155/400 per
  stage, excluded); "Complete ... by recompute ..." grammar (17-23/400 per stage); DSL `prove_leaf: ... value=`
  states the value with no step that computes it (a magic jump).
- 28.1: the target is a + b = f(1) in 393/400.
- 28.2, 28.5-28.8, 28.11: the question names no quantity (beside); 28.2 also asks two targets; 28.7/28.8 the CRT
  pair is constant 400/400 and the answer never reads it; 28.6 d = 2 copies V (174/400); 28.11 copies R or d
  (155/400), 12 distinct (R, d).
- 28.3: the answer copies the stated codomain (400/400).
- 28.9: prints `lane=<name>` (96/400); only 6 pairs of moduli (400 admitted rows from 6 instances; see D-83).
- 28.10: "quadratic residues" counted with 0 (400/400): wrong for the usual meaning; the answer depends on M only.
- 28.12 `edge` 2 instances; 28.13 `edge` 6 instances, a coordinate of 1 copies the other (70/400), `(0,100)` read
  as one number (23).
- 28.14, 28.15: two fixed targets each with a kernel-status label; 28.15 prints `lane=core` but is `formal`.
- Band 29: each stage draws 1-2 fixtures; the printed theorem name decides the label (400/400); in 29.1-29.3
  "refuted" sits on statements the kernel proves true; 29.7, 29.9, 29.10 claim things about the pipeline.

### D-87 — band 19: unreadable points, unstated targets, constant verdicts, memorizable moduli
Stages:   19.3, 19.5, 19.7, 19.8, 19.10-19.18
Status:   OPEN (records keep the clean draws via q-only predicates; 19.5, 19.8, 19.17 beside; 19.11-19.13, 19.15,
          19.16 none)
Severity: UNREADABLE / UNGROUNDED / CONSTANT / COPY
Found by: W-P19 2026-10-08, counts over seeds 1-400.
- Points with no space after the comma read as one number (`(101,999)`, `C=(0,100)`): 19.3 (5/100, 19/94, 34/109;
  large_offset 71/97), 19.5, 19.17.
- 19.5 and 19.17: A is not stated in some templates; 19.5 asks "their sum modulo nothing (exact)"; 19.17 prints
  `lane=core` and never defines area2 (sibling 24.16 has the corrected form).
- 19.8: the verdict is `unreachable` on 400/400.
- 19.10, 19.14, 19.18: five frames name no operation (33-37% per lane, excluded); 19.10 the target is the slope + 1
  (209/209 core, 172/191 edge); `target=k` is never said to mean f(k).
- 19.11, 19.13, 19.16: the target is not named; 19.16 also has a constant, unused CRT premise.
- 19.12, 19.15: the answer copies the question (codomain; the range of the stated m).
- 19.7: the mod3 lane draws 3 (m, t) instances (modal 54%), mod4 4 instances (52%): memorizable (see D-83).
- Degenerate instances dropped: 19.4 n = 2, 19.1 `1x+0` at 1, 19.9 ∠A = 90°, 19.2 equal residues.
- Open for the maintainer: partial copies in CRT answers `R mod M` (19.2 states M; 19.14 equal-residue draws 60/209, 42/191
  have R equal to a stated residue); kept.
### D-88 — band 21: wrong DSL answers, copies of givens, small instance pools
Stages:   21.2, 21.3, 21.6-21.8, 21.10, 21.11, 21.13-21.15
Status:   OPEN (affected lanes beside/none; 26 record lanes admitted)
Severity: WRONG ANSWER / COPY / UNGROUNDED / FIXTURE
Found by: W-G21 2026-10-08, counts over seeds 1-400.
- Wrong DSL answers: 21.13 `signed_barycentric` answers u/v, the reciprocal of BP/PC, on 3 of 4 instances, and
  P=(0:1:−1) names no point of BC; 21.10 excenter: the goal writes the angle at the excenter opposite C (A/2) but
  the answer is 90 − A/2, and the question names no angle.
- Copies of givens: 21.6 `angle_from_pairs` 191/191, 21.14 `unit_circle_angle` 209/209, 21.7 the given angle mod 180
  (209/209, 191/191; the question asks for a Miquel construction), 21.11 d = R/2 in 3 of 4 fixed (R, d) pairs so
  the answer equals R (112/149, 96/131).
- Ungrounded: 21.2 `equal_products` never puts P on the chords; 21.3 asks to prove tangency from PB and PC alone.
- Form: 21.14 writes `z=99+−100i` and a thousands comma inside a tuple; 21.15 answers have no ° sign; 21.8 gives A,
  which the answer never uses; 21.10 `inradius_area` r and s are redundant with the sides; every template carries
  a pipeline prefix ("Verify incidence/angle legality before you ...").
- Small instance pools (see D-83): 21.3 parallel_boundary 4, 21.5 parallel_through_point 6, 21.10 incenter_angle 5,
  21.13 cevian_ratio 4, 21.14 rotation_image 5, 21.15 two lanes 5 each.

### D-89 — 16.9: the CRT reject gate tests divisibility in the wrong direction
Stages:   16.9 (`non_coprime_crt_16_9`, reject branch)
Status:   OPEN
Severity: WRONG STEP (the trace states a false fact)
Found by: README sample pass, 2026-11-30, counts over seeds 0-399 (structured format, difficulty 1.0).
- `number_theory/theorem_families.py` (NonCoprimeCrtGenerator, reject branch) prints `t.gate(f"{b - a} ∤ {modulus} ✗")`.
  The CRT test is gcd ∣ gap, so the line must read `{modulus} ∤ {b - a}`. With equal moduli the verdict
  (`no solution`) is still right, but the stated reason is the wrong relation.
- 55 of 400 draws take the reject branch. 38 of those 55 print a false statement, e.g. seed 2:
  `gate: 1 ∤ 6 ✗`; seed 0 prints `5 ∤ 18`, which is true but is not the test.
Fix: swap the operands, and gate on `gcd=… ∤ gap=…` to match the `gate: gcd=…, gap=…` line above it.

## Reported and reproduced, but not filed as generator defects

- **25.2 hypothesis-list shape.** Reproduced: 3-5 hypotheses, any order, per-draw
  names (seeds 1-3). The answer (which pair clashes) is computed from the
  question, and the trace shape follows from it. The problem is that one
  Spec 02 tool template cannot state a variable binder list. That is a STYLE
  format limit, not an old-generator defect (family file B-33 says so too).
- **25.6 solvable and unsolvable systems in one lane.** Reproduced: 193/400
  answer `no solution`, same template. The verdict is computed from the moduli
  (seed 1: `x==2 mod 8, x==3 mod 12` → `no solution`; seed 3 → `23 mod 24`).
  This is correct under the pretraining contract. Only the tool-lane format
  needs two lanes (B-34).
