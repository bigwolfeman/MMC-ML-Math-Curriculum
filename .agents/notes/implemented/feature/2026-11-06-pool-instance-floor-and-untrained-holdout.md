# Agent Note: the pool's instance floor and the holdout of stages no schedule trains

Status: implemented

Date: 2026-11-06 (maintainer rulings 1 and 5 of that day). Author: W-D83 (Claude). Rulings:
[repair queue, "Rulings 2026-11-06"](../../proposed/bug-fix/2026-09-26-deferred-stage-repair-queue.md) and its D-83
entry. Measurement and the rule's statement: [pool-T609.md, "Pool rules"](../../../../docs/specs/03-tool-program-compiler/pool-T609.md).
Builds on [the tool program op compiler and admission](../architecture/2026-09-29-tool-program-op-compiler.md); it
supersedes nothing.

## Problem

Two kinds of admitted rows taught the wrong thing.

- Lanes that draw from a handful of fixed instances. D-83 found 29 lanes of 10.10-10.13 that draw 2-6 number
  tuples each (930 rows), and the same shape in 19.7, 21.x, 28.9 and others. A model can learn the table of
  (question, answer) pairs instead of the math, and the held-out rows (`seed % 10 == 0`) repeat training instances,
  so held-out loss measures memory. The maintainer's ruling 1: one admission rule, not hand-picked lanes.
- Stages no schedule trains. A parent stage split into sub-substages (50.2, 50.3, 51.2, 51.3, 51.5) still has a
  generator and lane blocks, so admission drew and admitted it, but no schedule names it. Ruling 5: held out, so the
  pool equals what is trained.

## Decision

Two reject codes in admission's gate, before any emission, both derived rather than listed by hand.

- `stage_untrained`: `admission.gate_lane` rejects every draw of a stage that
  `phase_compose.production_trained_stages` does not hold. That set is the old schedule's stages plus the sibling
  fragments' members of every production curriculum, as the composer expands them; a test checks it equals the
  stages `production_coverage` finds owned by its own path. `compose_phases` refuses a pool holding any other stage.
- `instance_floor`: `admission.gate` rejects the admissible draws of a lane with fewer than
  `instances.INSTANCE_FLOOR = 7` distinct instances over seeds 1-400. An instance is
  `instances.instance_key`: the draw's DSL scratchpad with step tokens removed and one-letter names renamed by first
  appearance, plus the answer as written. `cmd_admit` draws seeds 1-400 of each stage (reused when the run covers
  them) and counts before gating, so the rule does not depend on `--seeds`. The manifest's `pool_rules` names N, the
  held lanes with their counts, the untrained stages and every lane's count.

N = 7 is where the measured distribution has its first trough after the cluster of fixed-instance lanes at 2-6.

## Alternatives considered

- **The question's number tuple as the instance** (the gate's fallback). Rejected: it counts a reordering template
  twice (34.17: 40 tuples, 20 instances), counts template numerals (17.3 `1×n` against `length-n`: 26 tuples, 9
  instances) and misses data that is not a number (34.3 formulas: 1 tuple, 332 instances, so the floor would hold out
  a good lane).
- **`cert_payload` where a generator writes one, the question elsewhere.** Rejected as the rule: only 390 of 2,296
  lanes have a payload, payloads mix data with phrasing fields (24.22 stores the template index), and two
  definitions would answer the same question two ways. Kept as the cross-check: the scratchpad count equals the
  payload count on 357 of 363 payload lanes and is lower on 6 (element names that are data), never higher.
- **Rename the names in the answer too.** Rejected: 5.8.1's literal equations have one structure and 88 answers
  that differ only in the names they carry; renamed, every such lane counts 1 and is held out. With the answer as
  written, a lane never counts fewer instances than distinct answers.
- **Count instances over the admitted rows.** Rejected: that count depends on the run's seeds (a test run of seeds
  1-12 would hold out most lanes) and on execution and the kernel. The gate-passing count differs from the admitted
  count on a few lanes, none across N (W-D83 D1).
- **N = 11 to 13** (the second trough, after the small enumerated spaces at 8-12: Pell first solutions, 3x3 grids,
  the non-residues mod 8 and 9). Not applied: N >= 11 removes more than half of band 28 and N >= 12 more than half of
  band 40, which needs the maintainer (L66). Reported for his call.
- **A hand list of deprecated parents.** Rejected by the ruling ("and any other"): the composer's set also finds
  2.10, which `_get_deprecated_stages` misses because 2.10 has no stage config of its own.
- **Filter at the trainer's reader instead of admission.** Rejected: the pool on disk would still hold the rows, and
  every audit that reads the pool would count them.

## Consequences

- Measured at `7ffa52a` (bands 2-84, seeds 1-400; W-D83 BEFORE/AFTER): 253,733 admitted rows become 239,932. The
  floor holds out 10,755 rows of 173 lanes in 18 bands (largest share: band 11, 37%); the untrained rule 3,046 rows
  of 11 stages. Every other row is byte-identical, collisions stay 0, exemplars 3,450 match and 338 are `held`
  (exemplars of held lanes, listed apart from `rejected`).
- 28 old stages lose every tool row (2.29.1, 5.9.3, 9.4, 9.8, 9.9, 10.5, 10.8, 10.9, 10.11, 10.12, 10.13, 11.8, 11.9, 11.13, 11.16, 11.18, 16.13, 16.16, 21.3, 21.13, 21.14, 21.15, 23.5, 23.11, 25.1, 28.9, 39.15, 40.3). The ideal schedule still
  trains them in Phase A; the practical schedule (Phase B only) no longer trains them at all until their generators
  are widened (the D-83 repair). Both schedules keep their stage counts (practical 77, ideal 1,103).
- A lane at 6 or fewer instances is invisible to training until its generator is widened; its coverage row stays
  `record`, and admission reports it under `pool_rules.held_lanes`.
- The rule counts the draws the lane lets through, so a lane that its own `degenerate:` cap thins to a few draws
  is held out even when those draws are all distinct: one lane today, 2.29.1 `negative_addsub_4_5digit` (397 of
  400 draws dropped by the band-2 operand cap, 3 rows kept, 3 instances). 6.22.3 `large_formula_eval` keeps 7 of
  400 and stays, at exactly N.
- The pool must be rebuilt with this admission before the composer change reaches a run: `compose_phases` refuses
  the current pool (it holds 2.10, 2.11, 2.12, 2.16, 2.29 and 3.13).
- W-RC53's 55.5 (a parent whose fragment lists only 55.5.1-55.5.4) is held out by the same derivation: dry run with
  its patch applied, 400 of 400 draws `stage_untrained`.
