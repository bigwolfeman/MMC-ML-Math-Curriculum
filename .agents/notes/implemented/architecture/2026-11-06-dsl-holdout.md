# Agent Note: the DSL holdout from the none ledger

Status: implemented

Date: 2026-11-06. Owner: the maintainer. Author: Claude (worker W-NONE, Spec 03, rounds 1-3). Ruling: the maintainer's none plan,
repair queue [Rulings 2026-11-06](../../proposed/bug-fix/2026-09-26-deferred-stage-repair-queue.md). Measurement:
[none-ledger.md](../../../../docs/specs/03-tool-program-compiler/none-ledger.md). Amends the rule of
[the SmolLM2 staged curriculum](../../proposed/architecture/2026-09-27-smollm2-staged-curriculum.md) that every
old stage trains in Phase A and Phase C; that note is not edited here.

## Problem

689 coverage rows say a lane gets no tool record (`none`). Many reasons are defects of the DSL trace as well: the
answer is printed in the question, one label answers every draw, the rule that picks the answer is not stated, the
answer carries a field the question does not ask for, the answer is wrong, or the answer is a method name. Training
those stages teaches a copy or a template-to-answer map at 10-15x answer weight. 26 trained stages draw the same
instance and answer as another stage, so they add steps and no signal. And 21 pairs of trained stages draw one
question with two targets (6.3.4 adds a split-middle line the other 6.3 stages do not print; 25.12 and 26.12 give
different answers): any phase that mixes them trains a non-unique target that no single-stage test sees.

The defect is in the DSL rows, so it applies to every phase that samples them, not only Phase A.

The Q-DSL audit (`ignored/spec03/audit/q-dsl/report.md`, 2026-11-06) found DSL defects that no none row names:
false equalities in trace lines (77.x Newton, 31.15), a wrong answer (6.16.2, D-56), in-stage conflicts, constant
data (one CRT pair in 28.7-30.12), copies (24.7), and 26.2/26.3 failing certification on every draw. It also found
that a `constant` class taken from a tool record's label can hold a stage whose DSL is sound (32.4).

## Decision

- `scripts/trace_design/none_ledger.py` classifies every none row into a closed class set and checks the class
  against a census of seeds 1-400 (training path, difficulty 1.0). Over every real stage of bands 2-84 it measures
  duplicate stages and cross-stage conflicts. It writes the ledger, its TSV, the census measurements
  (`none-ledger.census.json`) and `configs/runs/smollm2_dsl_holdout.yaml`.
- A trained stage (old or sibling) is held when a none row of it breaks the contract, when it is a duplicate that
  is not the kept member (the first in schedule order), or when a conflict reading holds it. Every connected part
  of the conflict graph has a hand reading (`CONFLICT_READINGS`: both DSL texts drawn and diffed). The stage whose
  trace differs from the others is held; where the reading cannot say which one is wrong, every member is held and
  marked unclear. A part with no reading makes `ledger` refuse.
- The holdout is curriculum level: `dsl_holdout:` in both SmolLM2 configs, read by
  `phase_compose.load_dsl_holdout`. Phase A drops held members (`hold_out`, which also shrinks an R-11 bundle),
  the Phase B replay pool is Phase A, the Phase B sibling stages drop held siblings, and Phase C drops every held
  stage. `_check_holdout` raises when any composed stage with `tool_fraction` below 1.0, or any replay window,
  holds a held stage. A phase-level `holdout:` key raises.
- A held old stage keeps its admitted tool rows in its band's tool stage (`tool_fraction` 1.0, tool rows only).
  Those rows come from its lanes that have records, which passed admission. In the W-D83 rebuilt pool no two stages
  share a question with another tool response. A stage held as `duplicate of <stage>` drops its tool rows too
  (`held_as_duplicate`; orchestrator ruling 2026-11-06: a duplicate adds weight, not signal, to the tool pool as
  well): 7 stages and 1,620 rows in that pool.
- Six measured DSL triggers (`TRIGGERS`), computed by the census itself: false_equality (exact-fraction check of
  every `=` between two pure-arithmetic pieces), wrong_answer (independent oracles, `ANSWER_ORACLES`),
  internal_conflict, constant_data (DSL instances below the instance floor 7 of maintainer ruling 1 with W-D83's
  instance definition, or a computed line every draw prints alike), dsl_copy (whole-token copy on half the draws,
  menus excluded), cert_fail (every certification of seeds 1-40 fails). Each fired trigger on a trained stage has a
  hand reading (`TRIGGER_READINGS`: hold, or not and why); an unread trigger makes `ledger` refuse; a stage is
  released when its trigger stops firing, and the test names the reading that is then unused.
- A row whose rule class is `constant` holds only when the DSL lane confirms it (`dsl_confirms_constant`: one DSL
  answer with a template or one instance, any `flags` break measure, the stage below the instance floor, or a hand
  reading of a constant part, `DSL_CONSTANT_READINGS`). Otherwise it is `tool_label`, lane-local.
- Band 85 is retired from both SmolLM2 schedules in `smollm2_retired_stages.yaml` (`retired_by_ruling`, 2026-08-21
  rulings 1 and 4); the composer drops a retired stage the old schedule lists from every phase.
- The staleness gate in `tests/curriculum/test_none_ledger.py` (about 2 s): the written files must equal what the
  tool computes from the current family files and the committed census measurements, and the census must record the
  sha256 of its current inputs (generators, spinner, formatter, vocab, certification, traces, sampler, stage
  registry, every other source file the census imported, seeds).

Dry composition at `3f2124b` against the W-D83 rebuilt pool (band 85 retired in both columns): Phase A 1,020
stages (1,070 members) before, 714 (762) after; Phase B replay pool 1,070 to 762, sibling members 180 to 171, tool
members 576 to 569; Phase C 1,250 to 933 members; the practical schedule changes by the 9 held siblings and the 7
duplicate-held tool members. After the eleven-wave integration on `b9d7fa6` (ledger §7): Phase A 656 stages (704
members), replay pool 704, sibling members 161, tool members 569, Phase C 865.

## Alternatives considered

- **Hold lanes, not stages.** Drop only the breaking lanes' draws. Rejected: a lane is internal to a generator, the
  trainer samples stages, and a lane filter would be a generator change, which this work may not make. The ledger's
  share column shows how much of each held stage breaks.
- **A hand-written list.** Rejected: it would drift from the ledger. The fragment is generated and the staleness
  test fails when it is stale.
- **Remove the stages from the old schedule config.** Rejected: `stage1_joint_then_full.yaml` also drives the d512
  schedules, and the list changes as generators are fixed.
- **A phase-level `holdout:` key per phase.** Round 1 did this for Phase A. Rejected in round 2: one list per phase
  can be forgotten on a phase (Phase C was), and the defect does not depend on the phase.
- **Drop every held stage from the Phase B tool stages.** Not done: tool rows are records with their own admission,
  and none conflict. Only duplicates drop, by ruling.
- **Keep the tool rows of every held stage, duplicates too.** Rejected by the ruling. Measured caveat: 1,061 of the
  1,620 dropped rows appear in no kept stage (23.1 is the only Lean form of 16.11's questions; 38.7 and 38.16 have no
  tool rows). A row-level filter would keep them, but the composer samples stages, not rows.
- **Hold conflicts by the degree heuristic alone** (the stage with the most conflict edges). Rejected: it held 6.5.1
  where no majority exists (each 6.5 stage has its own method), and it would have held 2.14 for 2.6's missing
  thousands comma. The heuristic is kept only as the proposal printed for an unread part.
- **Run the census inside the test.** Rejected: about 2 min of CPU per pytest run. The digest of the inputs pins
  the committed measurements instead.
- **Hold the claim-echo rows.** Not done: the archived rulings keep 9.2's claim-echo as deliberate.
- **Hold every fired trigger.** Rejected for bands 2-4: the floor quotient `22 ÷ 7 = 3` fires on 30 core stages, and
  holding them removes division from the DSL with no replacement (the auditor's own finding). Read as not held; the
  renderer fix owns it. The other not-held readings are false alarms of a measure (Boolean `^`, Z_3 addition, a
  contradiction derived on purpose, a design constant the varying lines use).
- **The auditor's literal reading of `/`.** Rejected: it flags `5/6 ÷ 1/2 = 5/6 × 2`, the band-3 form. A slash
  fraction binds tighter than ÷ and ×, except right after a `/`, which keeps every parentheses case the auditor
  named but 9.5.
- **Constant data from the question's numerals** (one numeral tuple, or a pool exhausted by seed 100). Tried and
  rejected: 5.8.1 varies by letters only and counted as one instance; pools of 24 fired. W-D83's instance
  definition and floor are the maintainer's ruling and are reused.
- **Release a `constant` row whenever the DSL lane has several answers.** Tried and rejected: it released 38.17
  (`orbit=n;stab=1`) and 40.7 (`6=1+3+2`), whose DSL answers are constant on a part. The hand readings keep them.
- **Band 85 under `retired_parent_stages`.** Rejected: that key is band-level in the old config, which also drives
  the d512 schedules (`test_hydra_stage1_runtime.py` pins 85.5 as their last stage).

## Consequences

- 385 trained stages (366 old, 19 siblings) train no DSL rows until fixed (round 2: 259; round 3: 317; the
  integration released 51 and added 119, ledger §8 round 4 and §9 findings 13-16). To return a stage, fix its generator,
  rerun the census if a census input moved, change its row, rule or conflict reading, and rerun
  `none_ledger.py ledger`; the fragment updates itself.
- A wave that changes a generator or a none row cannot land without regenerating: the staleness test fails and
  prints the command. The commands are in the tool's docstring ("BEFORE A WAVE LANDS") and
  `src/olympiad_data/curriculum/CLAUDE.md`.
- `tests/curriculum/test_dsl_holdout.py` fails when a held stage is in any list a DSL row is drawn from, when a
  phase does not fall by exactly the held stages, when a tool stage changes, or when the fragment and the ledger
  disagree.
- The holdout comes from none rows and the cross-stage measures only. Bands 72-84 now have none rows for their
  old GENERIC stages (W-VB72, W-VB76, W-VB80), and those stages are held (ledger §9, finding 1).
