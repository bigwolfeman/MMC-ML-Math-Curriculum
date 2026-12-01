# Agent Note: Sibling stages give bands 71-84 questions that ask for their answer

Status: implemented

## Problem

Every question in bands 71-84 comes from `verified_goal._question`: twelve
generic frames ("Validate the ... gate from ...; return the exact result")
filled with the builder's `surface` data string. M71
(`docs/specs/02-track-b-curriculum-and-rl/traces/QUESTIONS-71-84.md`) measured
that 104 of the 121 stages never ask for the quantity their answer gives, 16
only print a closed term, and one asks. Under the pretraining contract the
question must fix the trace shape and the target; here a stage convention the
model never sees fixed both. The same questions block every Spec 02 tool record
of the band (G9 §8 B-10: band 71 had 0 admissible records).

Old stages are never edited (maintainer ruling R1), so the fix is new stages.

## Decision

One sibling framework builds a new stage beside each defective old stage:

- `generators/verified_goal_siblings_base.py`: the spec type. A spec is one
  function `ask(checks, old_answer) -> Ask(question, given, goal, answer, tail)`.
  The question may read only the check's input fields; the answer is in the
  canonical sibling notation (STYLE.md §3.1).
- `generators/verified_goal_siblings.py`: the generator. A question-only
  sibling calls the PARENT's certified builder (`_DATA_BUILDERS`) with the
  parent id, so the instance, the `checks` and the shared renderers are the
  parent's, unchanged. A NEW-instance sibling supplies `build(rng)` with a new
  op, a renderer beside it and an oracle op in
  `certification/oracles/_ops_siblings.py`.
- Spec modules, one per band cluster: `verified_goal_siblings_71.py` (SIB-71),
  `_72_73`, `_74_76`, `_77_80`, `_81_84` (SIB-71 workers).
- `curriculum/breadth_siblings.py`: the stage descriptors; `stages.py` adds one
  `SubStageConfig` per row, copying the parent's domain and step budget;
  `verified_goal_breadth._specs_for_root` skips these ids (otherwise the old
  builder would register a generator for them that dispatches to a wrong
  branch).
- `certification/oracles/_answer_bind_siblings.py`: a question-only sibling's
  answer binder is the PARENT's independent binder followed by the spec's
  notation map, so a wrong builder answer refutes the sibling as it refutes the
  parent.
- `configs/runs/stage71_84_siblings_bundled.yaml`: the schedule fragment. It
  is not appended to any curriculum variant (the sibling brief forbids editing
  run configs).
- Gates: `scripts/audit_sibling_gates.py` (seeds 1-400, difficulty 1.0:
  distinct questions, modal answer, label-stripped leak, exact-question
  collision, trace non-determinism, certification, StarCoder2 DSL tokens) and
  `tests/generators/test_verified_goal_siblings.py` (certify and bind, tamper,
  notation, leak, input-only question by poisoning every output field, D-16
  by answer class over question words, ceremony, determinism, fragment).

## Alternatives considered

- **New frames in `verified_goal._question`.** Rejected: that edits the
  question of every old stage (R1), and a frame cannot name 56 different
  quantities without per-stage slot text anyway.
- **Per-op objective strings (`verified_goal_steps._GOALS`) as the slot
  text.** Rejected: M71 found at least 27 stages whose goal line joins several
  objectives while the answer gives one, and 5 whose goal names another
  quantity (74.2, 81.6, 84.6, 78.2, 84.3).
- **Copy each parent builder into the sibling.** Rejected: 121 duplicated
  builders drift from the certified originals; importing them keeps one
  implementation.
- **Admission-time drop rules instead of redraws** (for 71.2's constant
  sequence). Rejected for siblings: a predicate that must fire on a
  generator's own output is avoided by redrawing in the generator (brief P2).
- **Declare the shape (VAL/VERD/VV) in the spec and test D-16 by it.**
  Rejected after a worker relabeled verdict stages as VAL to skip the check:
  the test now reads the answer class (numbers masked) from the answers.
- **Retire 72.18 and 82.16 (the two duplicate siblings, 2026-09-27).**
  Rejected. Each duplicated a sibling because its PARENT duplicates another
  parent: 72.8 draws 72.2's `limit_vs_value` instance with another weight,
  and 82.8 draws 82.5's f, g and declared F(g∘f) seed for seed. Both parents
  name content they never check (72.8 "Differentiable Implies Continuous"
  takes no derivative; 82.8 "objects plus identities plus compositions" tests
  no identity), so each sibling got that content as a NEW instance instead of
  leaving the gap. Retiring would have kept the parent defect and lost a slot.
- **Fix 81.15 by filtering the parent's pairs to those where the count
  invariant is decisive.** Rejected: that keeps "possible" meaning "not ruled
  out by counting", a verdict the question does not ask, and throws away
  every equal-count pair, which is exactly where homeomorphism is decided.

## Consequences

- The old stages are byte-identical to HEAD `61d66d2`: for 121 old stages x
  seeds 1-400 (48,400 draws), a sha256 over question, steps, answer,
  symbolic answer, cert payload, problem_type and the certification verdict
  is the same in `git archive HEAD src` and in the working tree (0 differ;
  `/tmp/claude-1000/sib/SIB-71/inv/dump_old.py`, 2026-09-27).
- 120 of the 121 siblings pass their gates and are in the fragment. 78.12 is
  held (`breadth_siblings.HELD_SIBLINGS`): every 3x3 table is 573 DSL tokens,
  and its answer is a function of the table size. The fragment test pins the
  held set, so a held stage cannot enter the schedule by accident.
- A sibling may write `given: P0` in place of the given echo (`Ask.given=None`)
  when the echo would pass the 512 ceiling, as the parents do with
  `restate_surface: False`: 83.9 (544 -> 506) and 79.16 (529 -> 463). The
  test allows it only for the stages in `NO_GIVEN_ECHO`.
- A sibling whose instances state different theorems splits into tool lanes
  by an input field (`Sibling.lanes`, `lane_of`; `problem_type` carries the
  lane): 71.17 `_geometric` and `_pseries`. The lane never reads the answer.
- The siblings are registered and certified but not scheduled. Appending the
  fragment makes `tests/curriculum/test_schedule_compose.py` and
  `tests/training/test_hydra_stage1_runtime.py` equal again; until then both
  fail on the unscheduled ids, which is their purpose.
- Band 71's ten siblings carry Spec 02 Lean tool lanes at STYLE v2.2
  (`traces/band-71-84-siblings/band-71-siblings.md`, 11 lanes, 76 records,
  lint SUMMARY PASS with Lean). Bands 72-84 have no tool lanes yet.
- The linter's L32 check now matches a pattern-outcome value record against
  its pattern's `verdict:` templates (`lint_records.py`, one branch); before,
  it looked only at `signature:` and failed every pattern record.
- Every package import registers the siblings and raises when a spec has no
  descriptor or a descriptor has no spec. A half-wired edit breaks every
  import on the machine (it happened once on 2026-09-26), so wiring edits go
  in one shared-lock window with an import check.
- COV-C repairs (W-SIBFIX, 2026-09-27). Four siblings became NEW-instance
  stages, each with a sibling-owned op, a renderer beside its spec and an
  independent oracle in `_ops_siblings.py` that recomputes every certified
  field:
  - 81.15 (`finite_homeomorphism`): the key was `|T_X|=|T_Y|` only and said
    "possible" for 57/200 non-homeomorphic pairs. It now draws two topologies
    on {0,1,2} (1/2 homeomorphic, 7/20 equal counts but not homeomorphic,
    3/20 different counts); the trace gates on the counts, then tests the six
    bijections in lexicographic order; the oracle brute-forces all six.
  - 80.13 (`poly_density_window`): the parent keeps its query window only in
    the density lane, so the sibling printed the support as the "window" in
    the rejection lanes and window≠support meant `density` 115/115. The
    window [0,v] is now drawn in every lane and the lane is computed from g
    (integer coefficients in [-3,3], h in {2,3}). The zero-mass lane has only
    20 distinct g in that box, so it is memorisable; a wider box passed the
    512 ceiling.
  - 72.18 (`piecewise_diff_class`): p left of a, q from a; continuity gate,
    then one-sided derivatives; `discontinuous`, `continuous_not_differentiable`
    or `differentiable, f′(a)=v`, 1/3 each.
  - 82.16 (`functor_laws`): declared F(id_A) and F(g∘f), each corrupted with
    probability 1/2; answer `id_law=…, comp_law=…`, four outcomes 1/4 each.
  81.10 stays question-only: it asks |B∩P| and answers the bare count (it
  answered `inside=k/n`). Over the whole instance space (not a seed sample),
  the longest StarCoder2 record is 506 (72.18), 481 (80.13) and 462 (81.15).
  `test_no_sibling_is_a_duplicate_of_another_sibling` now fails when two
  siblings state the same instance seed for seed and their answers are equal
  or a 1:1 relabelling; it flagged exactly 72.12/72.18 and 82.13/82.16 before
  the repair. It does not flag 80.10/80.11 (same instance, ∫f dμ vs E[X]) or
  72.13/72.14 (same interval about half the time, attainment vs compactness):
  different questions over one instance distribution, by design.
